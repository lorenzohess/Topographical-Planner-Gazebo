"""Debug viewer server: python -m ssp serve  ->  http://127.0.0.1:8770

GET  /api/scenarios                        scenario names + current config defaults
POST /api/run      {scenario, overrides}   run a simulation; returns the record (without traces)
GET  /api/trace?run=&plan=                 A* expansions of one plan
GET  /api/edge?run=&i=&j=&k=&prim=&parent_prim=   cost breakdown of one edge
GET  /api/layer?run=&name=&psi=            PNG overlay (world +y up)
POST /api/prmmviz?run=                     send the executed path to prmmviz (terrain scenarios only)
"""

from __future__ import annotations

import ctypes
import gc
import json
import threading
from collections import OrderedDict
import traceback
import urllib.request
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import numpy as np

from . import render, vehicle
from .config import ROOT, SECTIONS, digest, load, scenario_names
from .lattice import trace_cells
from .sim import build_world, run, shadow_plans

WEB = ROOT / "web"
# Bounded caches: a terrain world holds ~100 MB of arrays, and every map source / lambda builds
# its own. Unbounded, a long viewer session ran the machine out of memory.
MAX_RUNS, MAX_WORLDS = 6, 4   # 4 worlds: dual pane (web/dual.html) runs two, each with its lambda = 0 comparison
RUNS: OrderedDict[str, dict] = OrderedDict()      # run id -> {"record", "world"}
WORLDS: OrderedDict[str, object] = OrderedDict()  # world cache: building one (heuristic Dijkstra) is slow
LOCK = threading.Lock()


def _release_memory() -> None:
    """Hand freed heap back to the OS (glibc keeps the heuristic graph's temporaries otherwise)."""
    gc.collect()
    try:
        ctypes.CDLL("libc.so.6").malloc_trim(0)
    except OSError:
        pass


def _remember(cache: OrderedDict, key, value, cap: int) -> None:
    cache[key] = value
    cache.move_to_end(key)
    while len(cache) > cap:
        _, old = cache.popitem(last=False)
        if cache is WORLDS:
            # Runs keep a reference to their world; drop them too, or the world stays in memory.
            for rid in [r for r, v in RUNS.items() if v["world"] is old]:
                del RUNS[rid]


def _world_key(cfg):
    return digest({k: v for k, v in cfg.items() if k not in ("sim", "planner")})


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=str(WEB), **kw)

    def log_message(self, fmt, *args):
        if self.path.startswith("/api/"):
            super().log_message(fmt, *args)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def _send(self, body: bytes, ctype: str, status=HTTPStatus.OK):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _json(self, obj, status=HTTPStatus.OK):
        self._send(json.dumps(obj, separators=(",", ":")).encode(), "application/json", status)

    def _run_of(self, q):
        rid = q.get("run", [""])[0]
        if rid not in RUNS:
            raise KeyError(f"run {rid!r} is no longer cached (the server keeps the last {MAX_RUNS}); press Run again")
        return RUNS[rid]

    def do_GET(self):
        url = urlparse(self.path)
        q = parse_qs(url.query)
        try:
            if url.path == "/api/scenarios":
                cfg = load(scenario_names()[0])
                return self._json({"scenarios": scenario_names(),
                                   "defaults": {s: cfg[s] for s in SECTIONS}, "layers": render.LAYERS,
                                   "vehicle": vehicle.summary(cfg["vehicle"], cfg["lattice"]["design_mu"])})
            if url.path == "/api/trace":
                r = self._run_of(q)
                p = int(q["plan"][0])
                return self._json({"plan": p, "expansions": r["record"]["_traces"][p]})
            if url.path == "/api/edge":
                return self._json(self._edge(q))
            if url.path == "/api/layer":
                r = self._run_of(q)
                rgba = render.layer_rgba(r["world"].cf, q["name"][0], float(q.get("psi", ["0"])[0]))
                return self._send(render.png(rgba), "image/png")
        except Exception as e:  # report, don't crash the viewer
            traceback.print_exc()
            return self._json({"error": f"{type(e).__name__}: {e}"}, HTTPStatus.BAD_REQUEST)
        return super().do_GET()

    def do_POST(self):
        url = urlparse(self.path)
        q = parse_qs(url.query)
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
            if url.path == "/api/run":
                return self._json(self._run(body))
            if url.path == "/api/prmmviz":
                return self._json(self._prmmviz(self._run_of(q)))
        except Exception as e:
            traceback.print_exc()
            return self._json({"error": f"{type(e).__name__}: {e}"}, HTTPStatus.BAD_REQUEST)
        return self._json({"error": "not found"}, HTTPStatus.NOT_FOUND)

    # ---- handlers ------------------------------------------------------------------------
    def _world(self, cfg):
        key = _world_key(cfg)
        if key not in WORLDS:
            _remember(WORLDS, key, build_world(cfg), MAX_WORLDS)
            _release_memory()
        world = WORLDS[key]
        WORLDS.move_to_end(key)
        world.cfg = cfg
        return world

    def _run(self, body):
        overrides = dict(body.get("overrides") or {})
        cfg = load(body["scenario"], overrides)
        with LOCK:
            world = self._world(cfg)
            rec = run(cfg, world=world)
            if body.get("compare_zero") and cfg["costfield"]["risk_lambda"] > 0:
                # Same settings at lambda = 0: the full no-risk run, and at every replan of this
                # run the plan lambda = 0 would make from the same node.
                cfg0 = load(body["scenario"], {**overrides, "costfield.risk_lambda": 0.0})
                world0 = self._world(cfg0)
                base = run(cfg0, world=world0, keep_traces=False)
                rec["compare"] = {"lambda": 0.0, "steps": base["steps"], "metrics": base["metrics"],
                                  "outcome": base["outcome"], "shadow": shadow_plans(world0, rec)}
                world.cfg = cfg
        m = world.motion
        rec["world"]["prims"] = {pid: [[round(x, 3), round(y, 3), round(t, 5)] for x, y, t in p.pts]
                                 for pid, p in m.prims.items()}
        _remember(RUNS, rec["id"], {"record": rec, "world": world}, MAX_RUNS)
        return {k: v for k, v in rec.items() if not k.startswith("_")}

    def _edge(self, q):
        r = self._run_of(q)
        w = r["world"]
        i, j, k, pid = (int(q[x][0]) for x in ("i", "j", "k", "prim"))
        rev = q.get("rev", ["0"])[0] == "1"
        prim = w.motion.prims[pid]
        src_bin = (k + w.motion.N // 2) % w.motion.N if rev else k   # reverse uses the opposite bin
        if prim.sk != src_bin:
            raise ValueError(f"primitive {pid} starts at bin {prim.sk}, not {src_bin}")
        batch = (w.motion.rev_bins if rev else w.motion.bins)[src_bin]
        rows = w.cf.edge_detail(i, j, prim, batch)
        valid, cost = w.cf.evaluate(i, j, batch)
        n = batch.prims.index(prim)
        pc = r["record"]["config"]["planner"]
        parent_pid = int(q.get("parent_prim", ["-1"])[0])
        par = w.motion.prims.get(parent_pid)
        mult = 1.0
        if prim.is_arc:
            turn_back = par is not None and par.is_arc and par.left_turn != prim.left_turn
            mult = pc["non_straight_penalty"] + (pc["change_penalty"] if turn_back else 0.0)
        if rev:
            mult *= pc["reverse_penalty"]
        return {"rows": rows, "valid": bool(valid[n]), "raw_cost": float(cost[n]), "turn_multiplier": mult,
                "reverse": rev,
                "edge_cost": float(cost[n]) * mult, "prim": {"id": pid, "is_arc": prim.is_arc,
                "left_turn": prim.left_turn, "radius_m": prim.radius_m, "length_m": prim.length_m},
                "tau_lethal": w.cf.tau_lethal, "tau_safe": w.cf.tau_safe, "risk_weight": w.cf.w,
                "checks": w.cf.checks()}

    def _prmmviz(self, r):
        rec, w = r["record"], r["world"]
        sc = rec["config"]["scenario"]
        if sc["map"]["kind"] != "prmm":
            raise ValueError("prmmviz only has the real terrain datasets; synthetic maps stay in this viewer")
        url = rec["config"]["sim"]["prmmviz_url"].rstrip("/")
        steps = np.array(rec["steps"])
        res = w.cf.cell_m
        pts = np.c_[steps[:, 0] / res, steps[:, 1] / res, np.zeros(len(steps))]
        ci, cj, *_ = trace_cells(pts, res, rec["config"]["lattice"]["check_step_m"])
        cells = [[int(b), int(a)] for a, b in zip(ci, cj)]          # [row, col]
        name = f"ssp_{sc['name']}_{rec['config']['costfield']['map_source']}"
        req = urllib.request.Request(f"{url}/api/path/{name}", method="PUT",
                                     data=json.dumps({"cells": cells}).encode(),
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=5) as resp:
            return {"sent": len(cells), "name": name, "prmmviz": json.loads(resp.read() or b"{}")}


def serve(port: int = 8770) -> None:
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"Static simulation planner viewer: http://127.0.0.1:{port}")
    srv.serve_forever()
