"""Parameter sweeps (python -m ssp sweep fixed|random|report).

  fixed   every combination of the grid on the scenario's own start and goal
  random  candidate parameter sets on random start-goal pairs (start and goal in different
          quadrants of the map); every candidate drives the same pairs, so they compare pair by pair
  report  summary.md and figures for a sweep directory (fixed and random write them too)

One row per run in results.csv: the swept parameters, then the run's metrics (sim.metrics), which
are scored on the heading-aware ground truth and on every lateral limit, whatever the planner used.
Executed paths go to paths.npz, one (n, 3) array of x_m, y_m, psi_deg per run.

With the geometric check off, the lattice uses lattice.free_turning_radius_m and no turning-radius
model, so the model is swept only with the check on (and recorded as "free" with it off). The
metrics still give the length driven tighter than either model.

mu sets the scenario's background friction and the lattice's design friction together, so the
control set has turns that neither slide nor roll over on that ground (lattice.turning_radii).
"""

from __future__ import annotations

import argparse
import csv
import itertools
import json
import math
import os
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from typing import Any

import numpy as np

from .config import ROOT, _pairs, load

# name: (config key or keys, default values). Values are written to results.csv as given here.
GRID: dict[str, tuple[str | tuple[str, ...], list[Any]]] = {
    "allow_reverse": ("planner.allow_reverse", [False, True]),
    "risk_lambda": ("costfield.risk_lambda", [0.0, 0.5, 1.0]),
    "window_m": ("planner.window_m", [10.0, 30.0, 60.0]),
    "geometric_check": ("costfield.geometric_check", [False, True]),
    "radius_model": ("costfield.geometric_model", ["1a", "1b"]),
    "dynamic_check": ("costfield.dynamic_check", [False, True]),
    "map_source": ("costfield.map_source", ["worst", "heading"]),
    "speed_kmh": ("vehicle.speed_kmh", [10.0, 20.0, 30.0]),
    "mu": (("scenario.friction.default_mu", "lattice.design_mu"), [0.3, 0.5, 0.7]),
}
# Operating point: the vehicle's speed and the ground's friction, not planner settings. Frontiers and
# relative lengths compare planner settings within one operating point.
OPERATING = ("speed_kmh", "mu")
# With both lateral checks off the planner ignores friction and turns at free_turning_radius_m at any
# speed, and these are the slowest runs by far (the free lattice). By default they run only here.
REFERENCE_POINT = (20.0, 0.7)
MODEL = {"1a": "kinematic", "1b": "steady_state"}
QUADRANTS = ("SW", "SE", "NW", "NE")   # x east, y north; index = east + 2 * north
# Frontier of the fixed sweep (candidates for the random sweep): non-dominated on these, all minimised.
OBJECTIVES = ("length_m", "risk_exposure_m", "plan_time_p95_s")


# ---- parameter sets -----------------------------------------------------------------------
def grid_from_args(items: list[str]) -> dict[str, tuple[str, list[Any]]]:
    """GRID with --grid NAME=v1,v2 applied. NAME is a GRID name (replaces its values) or a dotted
    config key (adds a parameter, e.g. vehicle.speed_kmh=10,20,30)."""
    grid = dict(GRID)
    for item in items:
        name, _, raw = item.partition("=")
        if not _:
            raise ValueError(f"--grid {item!r} must look like name=v1,v2")
        values = [v for _, v in _pairs([f"x={v}" for v in raw.split(",")])]
        if name in grid:
            grid[name] = (grid[name][0], values)
        elif "." in name:
            grid[name] = (name, values)
        else:
            raise ValueError(f"unknown sweep parameter {name!r}; have {list(GRID)} or a dotted config key")
    return grid


def combos(grid: dict[str, tuple[str, list[Any]]], all_unchecked: bool = False) -> list[dict[str, Any]]:
    """Every combination, without repeats. Unless all_unchecked, both lateral checks off only at
    REFERENCE_POINT (or wherever the grid has no speed or friction)."""
    out, seen = [], set()
    for values in itertools.product(*(v for _, v in grid.values())):
        p = dict(zip(grid, values))
        if p.get("geometric_check") is False and "radius_model" in p:
            p["radius_model"] = "free"
        if (not all_unchecked and p.get("geometric_check") is False and p.get("dynamic_check") is False
                and all(k in p for k in OPERATING) and operating_point(p) != REFERENCE_POINT
                and REFERENCE_POINT in itertools.product(*(grid[k][1] for k in OPERATING))):
            continue
        key = json.dumps(p, sort_keys=True)
        if key not in seen:
            seen.add(key)
            out.append(p)
    return out


def overrides(p: dict[str, Any], grid: dict[str, tuple[str, list[Any]]]) -> dict[str, Any]:
    out = {}
    for name, value in p.items():
        if name not in grid:
            continue
        if name == "radius_model":
            if value == "free":
                continue
            value = MODEL[value]
        keys = grid[name][0]
        for key in (keys if isinstance(keys, tuple) else (keys,)):
            out[key] = value
    return out


def operating_point(r: dict[str, Any]) -> tuple:
    return tuple(r.get(k) for k in OPERATING)


def label(p: dict[str, Any]) -> str:
    parts = ["rev" if p["allow_reverse"] else "fwd", f"λ{p['risk_lambda']:g}", f"w{p['window_m']:g}",
             p["radius_model"], "dyn" if p["dynamic_check"] else "nodyn", p["map_source"]]
    if "speed_kmh" in p:
        parts.append(f"v{p['speed_kmh']:g}")
    if "mu" in p:
        parts.append(f"μ{p['mu']:g}")
    parts += [f"{k}={v}" for k, v in p.items() if k not in GRID]
    return " ".join(parts)


def feasible(p: dict[str, Any]) -> bool:
    """Both lateral checks on: the planner only drives turns the vehicle can steer and hold."""
    return bool(p["geometric_check"]) and bool(p["dynamic_check"])


# ---- running --------------------------------------------------------------------------------
def _work(job: dict[str, Any]):
    t = time.perf_counter()
    try:
        from .sim import run
        rec = run(load(job["scenario"], job["overrides"]), keep_traces=False)
        m, path = rec["metrics"], np.asarray(rec["steps"], np.float32)
    except Exception as e:   # a run that cannot start is a result of the sweep, not a crash of it
        m, path = {"success": False, "outcome": f"error: {type(e).__name__}: {e}"}, np.zeros((0, 3), np.float32)
    return job["run"], {**m, "wall_time_s": round(time.perf_counter() - t, 2)}, path


def _lattice_key(job: dict[str, Any]) -> str:
    return json.dumps({k: v for k, v in job["overrides"].items()
                       if k.startswith(("lattice.", "vehicle.", "costfield.geometric"))}, sort_keys=True)


def _warm_lattices(jobs: list[dict[str, Any]]) -> dict[str, str]:
    """Generate every lattice the jobs need in this process (lattice.load caches it), so workers
    only read the cache and never run the Nav2 generator at the same time. Returns the lattices
    that cannot be generated (key -> reason); their jobs are not run."""
    from . import lattice
    done, bad = set(), {}
    for job in jobs:
        key = _lattice_key(job)
        if key not in done:
            done.add(key)
            try:
                lattice.load(load(job["scenario"], job["overrides"]))
            except ValueError as e:
                bad[key] = str(e)
                print(f"  no lattice for {key}: {e}", flush=True)
    return bad


def execute(jobs: list[dict[str, Any]], rows: list[dict[str, Any]], out: Path, workers: int) -> None:
    """Run jobs in parallel; fill rows[job run] with metrics. Rewrites results.csv as runs finish,
    so an interrupted sweep keeps what it has."""
    bad = _warm_lattices(jobs)
    for j in jobs:
        if _lattice_key(j) in bad:
            rows[j["run"]].update(success=False, outcome="no_lattice")
    jobs = [j for j in jobs if _lattice_key(j) not in bad]
    paths: dict[str, np.ndarray] = {}
    t0, done = time.perf_counter(), 0
    # Cheap runs first (the free lattice and large windows are the slow ones), so a sweep stopped
    # early has every setting that matters at least for the fast part of the grid.
    order = sorted(jobs, key=lambda j: (not rows[j["run"]].get("geometric_check", True),
                                        rows[j["run"]].get("window_m", 0), rows[j["run"]].get("allow_reverse", 0)))
    with ProcessPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(_work, j) for j in order]
        for f in as_completed(futs):
            run_id, m, path = f.result()
            rows[run_id].update(m)
            paths[f"r{run_id:05d}"] = path
            done += 1
            if done % 200 == 0:
                np.savez(out / "paths.npz", **paths)
            if done % 20 == 0 or done == len(jobs):
                write_csv(out / "results.csv", rows)
                el = time.perf_counter() - t0
                print(f"  {done}/{len(jobs)} runs, {el:.0f} s, about {el / done * (len(jobs) - done):.0f} s left",
                      flush=True)
    np.savez_compressed(out / "paths.npz", **paths)


def write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    cols: list[str] = []
    for r in rows:
        cols += [k for k in r if k not in cols]
    with path.open("w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=cols)
        wr.writeheader()
        wr.writerows(rows)


def read_csv(path: Path) -> list[dict[str, Any]]:
    def conv(v: str):
        if v in ("True", "False"):
            return v == "True"
        if v == "":
            return None
        try:
            return float(v) if any(c in v for c in ".eEn") else int(v)
        except ValueError:
            return v
    with path.open() as f:
        return [{k: conv(v) for k, v in r.items()} for r in csv.DictReader(f)]


def _rel(path: Path) -> Path:
    return path.relative_to(ROOT) if path.is_relative_to(ROOT) else path


def _outdir(mode: str, out: str | None) -> Path:
    d = Path(out) if out else ROOT / "runs" / f"sweep_{mode}_{time.strftime('%Y%m%d-%H%M%S')}"
    d.mkdir(parents=True, exist_ok=True)
    return d


def sweep_fixed(scenario: str, grid, base: dict[str, Any], workers: int, out: str | None,
                all_unchecked: bool = False) -> Path:
    d = _outdir("fixed", out)
    params = combos(grid, all_unchecked)
    rows = [{"run": n, "label": label(p), **p} for n, p in enumerate(params)]
    jobs = [{"run": n, "scenario": scenario, "overrides": {**base, **overrides(p, grid)}}
            for n, p in enumerate(params)]
    (d / "meta.json").write_text(json.dumps({"mode": "fixed", "scenario": scenario, "base_overrides": base,
                                             "grid": {k: v for k, (_, v) in grid.items()},
                                             "config": load(scenario, base)}, indent=2))
    print(f"fixed sweep: {len(jobs)} runs on {scenario}, {workers} workers -> {_rel(d)}")
    execute(jobs, rows, d, workers)
    report(d)
    return d


# ---- random start-goal pairs ----------------------------------------------------------------
def sample_pairs(scenario: str, base: dict[str, Any], n: int, seed: int, min_dist_m: float,
                 clearance_m: float, margin_m: float) -> list[dict[str, Any]]:
    """n start-goal pairs: start and goal in different quadrants, at least min_dist_m apart, each on a
    cell at least clearance_m from any cell with worst rho < tau_safe and margin_m from the map edge,
    and the goal reachable on the 8-connected grid of the strictest setting (lambda 0, worst map), so
    every candidate can start there. Start heading: towards the goal (snapped to a lattice bin)."""
    from scipy.ndimage import distance_transform_edt
    from .heuristic import cost_to_go
    from .sim import build_world
    w = build_world(load(scenario, {**base, "costfield.risk_lambda": 0.0, "costfield.map_source": "worst"}))
    cf, res = w.cf, w.cf.cell_m
    free = cf.worst >= cf.tau_safe
    clear = distance_transform_edt(free) * res
    rows, cols = free.shape
    jj, ii = np.mgrid[0:rows, 0:cols]
    k = int(round(margin_m / res))
    ok = (clear >= clearance_m) & (ii >= k) & (ii < cols - k) & (jj >= k) & (jj < rows - k)
    quad = (ii >= cols // 2).astype(int) + 2 * (jj >= rows // 2).astype(int)
    cells = {q: np.flatnonzero(ok & (quad == q)) for q in range(4)}
    rng = np.random.default_rng(seed)
    pairs, tries = [], 0
    while len(pairs) < n:
        tries += 1
        if tries > 200 * n:
            raise RuntimeError(f"found only {len(pairs)} valid pairs in {tries} tries; relax --min-dist or --clearance")
        qs, qg = (int(q) for q in rng.choice(4, 2, replace=False))
        if not len(cells[qs]) or not len(cells[qg]):
            continue
        sj, si = divmod(int(rng.choice(cells[qs])), cols)
        gj, gi = divmod(int(rng.choice(cells[qg])), cols)
        if math.hypot(gi - si, gj - sj) * res < min_dist_m:
            continue
        if not np.isfinite(cost_to_go(cf, (gi, gj))[sj, si]):
            continue
        pairs.append({"pair": len(pairs), "start_quadrant": QUADRANTS[qs], "goal_quadrant": QUADRANTS[qg],
                      "start_x_m": round(si * res, 3), "start_y_m": round(sj * res, 3),
                      "start_psi_deg": round(math.degrees(math.atan2(gi - si, gj - sj)) % 360.0, 2),
                      "goal_x_m": round(gi * res, 3), "goal_y_m": round(gj * res, 3)})
    return pairs


def pair_overrides(pr: dict[str, Any]) -> dict[str, Any]:
    return {"scenario.name": f"random_pair_{pr['pair']:02d}",
            "scenario.start.x_m": pr["start_x_m"], "scenario.start.y_m": pr["start_y_m"],
            "scenario.start.psi_deg": pr["start_psi_deg"],
            "scenario.goal.x_m": pr["goal_x_m"], "scenario.goal.y_m": pr["goal_y_m"]}


def _dominates(u, v) -> bool:
    return all(a <= b for a, b in zip(u, v)) and any(a < b for a, b in zip(u, v))


def frontier(rows: list[dict[str, Any]], objectives=OBJECTIVES, feasible_only: bool = True) -> list[dict[str, Any]]:
    """Per operating point (speed, mu), the successful runs no other successful run beats on every
    objective (times rounded to 10 ms, below which they are noise). feasible_only: among runs with
    both lateral checks on."""
    def obj(r):
        return [round(r[k], 2) if k.startswith("plan_time") else r[k] for k in objectives]
    ok = [r for r in rows if r.get("success") and (not feasible_only or feasible(r))]
    out = []
    for op in sorted({operating_point(r) for r in ok}, key=str):
        grp = [r for r in ok if operating_point(r) == op]
        vals = [obj(r) for r in grp]
        out += [r for r, v in zip(grp, vals) if not any(_dominates(u, v) for u in vals)]
    return out


def combine(tables: list[list[dict[str, Any]]]) -> list[dict[str, Any]]:
    """Fixed sweeps of several scenarios as one: a setting succeeds if it succeeds in every one;
    lengths and risk exposures add up; planning time is the slowest."""
    by = [{r["label"]: r for r in t} for t in tables]
    out = []
    for lab, r0 in by[0].items():
        rs = [b.get(lab) for b in by]
        if any(x is None or x.get("outcome") is None for x in rs):
            continue
        row = dict(r0, success=all(x["success"] for x in rs))
        if row["success"]:
            row.update(length_m=sum(x["length_m"] for x in rs), risk_exposure_m=sum(x["risk_exposure_m"] for x in rs),
                       plan_time_p95_s=max(x["plan_time_p95_s"] for x in rs))
        out.append(row)
    return out


def _complete(params: list[dict[str, Any]], grid) -> list[dict[str, Any]]:
    """Cross each parameter set with the grid values of the parameters it does not set (e.g. a
    frontier from a sweep without speed and friction, crossed with their values now)."""
    out = []
    for p in params:
        missing = [k for k in grid if k not in p]
        for values in itertools.product(*(grid[k][1] for k in missing)):
            out.append({k: (p.get(k) if k in p else values[missing.index(k)]) for k in grid})
    return out


def candidates(spec: str, grid, sources: list[str] | None) -> list[dict[str, Any]]:
    if spec == "all":
        return combos(grid)
    if spec == "feasible":
        return [p for p in combos(grid) if feasible(p)]
    if spec == "frontier":
        files = [Path(f) for f in sources] if sources else [latest("fixed")]
        print(f"candidates: frontier of {', '.join(str(_rel(f)) for f in files)} on {', '.join(OBJECTIVES)}"
              + (" (summed over the sweeps)" if len(files) > 1 else ""))
        tables = [read_csv(f) for f in files]
        rows = combine(tables) if len(tables) > 1 else tables[0]
        return _complete([{k: r[k] for k in grid if k in r} for r in frontier(rows)], grid)
    rows = read_csv(Path(spec))   # a CSV with one column per swept parameter (e.g. trimmed results.csv)
    return _complete([{k: r[k] for k in grid if k in r} for r in rows], grid)


def latest(mode: str) -> Path:
    found = sorted((ROOT / "runs").glob(f"sweep_{mode}_*/results.csv"))
    if not found:
        raise FileNotFoundError(f"no runs/sweep_{mode}_*/results.csv: run the {mode} sweep first, or pass --from")
    return found[-1]


def sweep_random(scenario: str, grid, base: dict[str, Any], spec: str, sources: list[str] | None, n_pairs: int,
                 seed: int, min_dist_m: float, clearance_m: float, margin_m: float, workers: int,
                 out: str | None) -> Path:
    d = _outdir("random", out)
    cands = candidates(spec, grid, sources)
    pairs = sample_pairs(scenario, base, n_pairs, seed, min_dist_m, clearance_m, margin_m)
    write_csv(d / "pairs.csv", pairs)
    rows, jobs = [], []
    for c, p in enumerate(cands):
        for pr in pairs:
            n = len(rows)
            rows.append({"run": n, "candidate": c, "label": label(p), **p, **pr})
            jobs.append({"run": n, "scenario": scenario,
                         "overrides": {**base, **overrides(p, grid), **pair_overrides(pr)}})
    (d / "meta.json").write_text(json.dumps({
        "mode": "random", "scenario": scenario, "base_overrides": base, "candidates_from": spec,
        "candidates_source": ", ".join(str(_rel(Path(f))) for f in (sources or ([latest("fixed")] if spec == "frontier" else []))),
        "seed": seed, "pairs": n_pairs, "min_dist_m": min_dist_m, "clearance_m": clearance_m,
        "margin_m": margin_m, "grid": {k: v for k, (_, v) in grid.items()},
        "config": load(scenario, base)}, indent=2))
    print(f"random sweep: {len(cands)} candidates x {len(pairs)} pairs = {len(jobs)} runs, {workers} workers"
          f" -> {_rel(d)}")
    for p in cands:
        print("  ", label(p))
    execute(jobs, rows, d, workers)
    report(d)
    return d


# ---- report ---------------------------------------------------------------------------------
def _f(x, nd=1):
    if x is None or (isinstance(x, float) and not math.isfinite(x)):
        return "–"
    if isinstance(x, bool):
        return "yes" if x else "no"
    if isinstance(x, (int, np.integer)):
        return str(x)
    if isinstance(x, (float, np.floating)):
        return f"{x:.{nd}f}"
    return str(x)


def _table(head: list[str], body: list[list[Any]]) -> str:
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    lines += ["| " + " | ".join(str(c) for c in r) + " |" for r in body]
    return "\n".join(lines)


def _vals(rows, key):
    return np.array([r[key] for r in rows if r.get(key) is not None], float)


def _stat(rows, key, how):
    v = _vals(rows, key)
    if not len(v):
        return None
    return {"median": np.median, "mean": np.mean, "min": np.min, "max": np.max, "sum": np.sum}[how](v)


def _outcomes(rows) -> str:
    c: dict[str, int] = {}
    for r in rows:
        c[r["outcome"]] = c.get(r["outcome"], 0) + 1
    return ", ".join(f"{k} {v}" for k, v in sorted(c.items(), key=lambda kv: -kv[1]))


def _group_row(rows) -> list[Any]:
    ok = [r for r in rows if r["success"]]
    return [len(rows), f"{len(ok)}/{len(rows)}", _f(_stat(ok, "length_m", "median")),
            _f(_stat(ok, "risk_exposure_m", "mean"), 2), _f(_stat(ok, "length_rho_true_lt_tau_safe_m", "mean")),
            _f(_stat(ok, "min_rho_true", "min"), 2), _f(_stat(ok, "length_rho_true_lt_1_m", "max"), 2),
            _f(_stat(rows, "plan_time_p95_s", "median"), 3), _f(_stat(rows, "plan_time_max_s", "max"), 2),
            _f(_stat(rows, "plans_over_drive_time", "sum"), 0)]


GROUP_HEAD = ["runs", "goal", "length median (m)", "risk exposure mean (m)", "length ρ<τ_safe mean (m)",
              "min ρ", "length ρ<1 max (m)", "plan p95 median (s)", "plan max (s)", "plans over drive time"]
METRIC_NOTES = """Metrics (all on the executed path, scored on the heading-aware ρ whatever map the planner used):
- **length**: path driven; medians and means over successful runs only.
- **risk exposure**: ∫ φ(ρ) ds, φ = clamp((τ_safe − ρ)/(τ_safe − τ_min), 0, 1)^p, the risk term of the edge
  cost without the weight w: metres driven in the risk band, weighted 0 (ρ ≥ τ_safe) to 1 (ρ ≤ τ_min).
- **length ρ<τ_safe**: metres in the risk band; **min ρ**: lowest ρ crossed; **length ρ<1**: metres on cells
  whose ρ is below 1 (any value above 0 is a violation of the passability ratio itself).
- **plan p95 / max**: wall-clock planning time per replan (inflated by parallel workers sharing the CPU).
- **plans over drive time**: replans slower than driving the primitive committed before them at the vehicle
  speed, i.e. replans that would not have finished in time on the vehicle.
- **tighter than 1a / 1b**: metres driven on turns tighter than model 1a (kinematic) or 1b (steady state);
  **slide / rollover**: metres beyond μg or a_y^T. Non-zero only when a check is off."""


def report(d: Path) -> Path:
    meta = json.loads((d / "meta.json").read_text())
    rows = read_csv(d / "results.csv")
    rows = [r for r in rows if r.get("outcome") is not None]
    text = _report_fixed(d, meta, rows) if meta["mode"] == "fixed" else _report_random(d, meta, rows)
    (d / "summary.md").write_text(text)
    print(f"-> {_rel(d / 'summary.md')}")
    return d / "summary.md"


def _report_fixed(d: Path, meta, rows) -> str:
    grid = meta["grid"]
    out = [f"# Fixed start-goal sweep: {meta['scenario']}", "",
           f"{len(rows)} runs ({time.strftime('%Y-%m-%d %H:%M', time.localtime(os.path.getmtime(d / 'results.csv')))}). "
           f"Base overrides: {meta['base_overrides'] or 'none'}. Grid: "
           + "; ".join(f"{k} {v}" for k, v in grid.items()) + ".", "",
           f"Outcomes: {_outcomes(rows)}.", "", METRIC_NOTES, "",
           "## One parameter at a time", "",
           "Each row: every run with that value, over all combinations of the other parameters.", ""]
    body = []
    for name in grid:
        values = sorted({r[name] for r in rows}, key=lambda v: str(v))
        for v in values:
            body.append([name, _f(v, 1)] + _group_row([r for r in rows if r[name] == v]))
    out += [_table(["parameter", "value"] + GROUP_HEAD, body), ""]

    out += ["## Lateral feasibility", "",
            "Over all runs with these settings. Tighter/slide/rollover: mean metres per successful run.", ""]
    body = []
    for key in sorted({(r["geometric_check"], r["radius_model"], r["dynamic_check"]) for r in rows}, key=str):
        sel = [r for r in rows if (r["geometric_check"], r["radius_model"], r["dynamic_check"]) == key]
        ok = [r for r in sel if r["success"]]
        body.append([_f(key[0]), key[1], _f(key[2]), f"{len(ok)}/{len(sel)}", _f(_stat(ok, "length_m", "median")),
                     _f(_stat(ok, "min_radius_driven_m", "min"), 2), _f(_stat(ok, "max_lateral_accel_mps2", "max"), 2),
                     _f(_stat(ok, "length_tighter_than_1a_m", "mean"), 2), _f(_stat(ok, "length_tighter_than_1b_m", "mean"), 2),
                     _f(_stat(ok, "length_slide_m", "mean"), 2), _f(_stat(ok, "length_rollover_m", "mean"), 2)])
    out += [_table(["geometric", "model", "dynamic", "goal", "length median (m)", "min radius driven (m)",
                    "max a_y (m/s²)", "tighter than 1a (m)", "tighter than 1b (m)", "slide (m)", "rollover (m)"],
                   body), ""]

    if all(k in grid for k in OPERATING):
        out += _speed_friction(meta, rows)
    out += ["## Risk λ against the same settings at λ = 0", "",
            "Pairs of runs that differ only in λ and both reach the goal.", ""]
    others = [k for k in grid if k != "risk_lambda"]
    base = {tuple(r[k] for k in others): r for r in rows if r["risk_lambda"] == 0 and r["success"]}
    body = []
    for lam in sorted({r["risk_lambda"] for r in rows if r["risk_lambda"] != 0}):
        pr = [(r, base[tuple(r[k] for k in others)]) for r in rows
              if r["risk_lambda"] == lam and r["success"] and tuple(r[k] for k in others) in base]
        if not pr:
            continue
        dl = np.array([a["length_m"] - b["length_m"] for a, b in pr])
        body.append([_f(lam, 2), len(pr), _f(np.mean(dl)), _f(np.min(dl)), _f(np.max(dl)),
                     _f(np.mean([a["risk_exposure_m"] for a, _ in pr]), 2),
                     _f(np.mean([a["length_rho_true_lt_tau_safe_m"] for a, _ in pr])),
                     _f(min(a["min_rho_true"] for a, _ in pr), 2),
                     sum(a["length_rho_true_lt_1_m"] > 0 for a, _ in pr)])
    out += [_table(["λ", "pairs", "Δ length mean (m)", "Δ min (m)", "Δ max (m)", "risk exposure mean (m)",
                    "length ρ<τ_safe mean (m)", "min ρ", "runs with ρ<1"], body), ""]

    fr = frontier(rows)
    out += ["## Frontier (candidates for the random sweep)", "",
            f"Per speed and friction, the successful runs with both lateral checks on that no other such run beats on all of "
            f"{', '.join(OBJECTIVES)} (plan times rounded to 10 ms). {len(fr)} of "
            f"{sum(1 for r in rows if r['success'] and feasible(r))}.", ""]
    out += [_table(["label", "length (m)", "risk exposure (m)", "plan p95 (s)", "min ρ", "reverse (m)", "replans"],
                   [[r["label"], _f(r["length_m"]), _f(r["risk_exposure_m"], 2), _f(r["plan_time_p95_s"], 3),
                     _f(r["min_rho_true"], 2), _f(r["reverse_length_m"]), r["replans"]]
                    for r in sorted(fr, key=lambda r: r["length_m"])]), ""]

    out += ["## All runs", "", "Sorted by outcome, then length. Full metrics in results.csv.", ""]
    srt = sorted(rows, key=lambda r: (not r["success"], r["length_m"] if r.get("length_m") is not None else 1e9))
    out += [_table(["run", "label", "outcome", "length (m)", "risk exp. (m)", "min ρ", "ρ<1 (m)", "tighter 1a (m)",
                    "reverse (m)", "dead ends", "plan p95 (s)"],
                   [[r["run"], r["label"], r["outcome"], _f(r.get("length_m")), _f(r.get("risk_exposure_m"), 2),
                     _f(r.get("min_rho_true"), 2), _f(r.get("length_rho_true_lt_1_m"), 2),
                     _f(r.get("length_tighter_than_1a_m"), 1), _f(r.get("reverse_length_m"), 1),
                     _f(r.get("dead_ends_rejected"), 0), _f(r.get("plan_time_p95_s"), 3)] for r in srt]), ""]
    figs = _figures_fixed(d, meta, rows)
    out += ["## Figures", ""] + [f"![{f.stem}]({f.name})" for f in figs] + [""]
    return "\n".join(out)


def _speed_friction(meta, rows) -> list[str]:
    from . import vehicle
    v0 = meta["config"]["vehicle"]
    out = ["## Speed and friction", "",
           "R_dyn = v² / min(μg, a_y^T): the tightest turn that neither slides nor rolls over (the lattice adds it "
           "when it is wider than the geometric radius). Feasible: both lateral checks on. Dynamic check off: "
           "geometric check on, dynamic off, so the vehicle may slide; slide and rollover are mean metres per "
           "successful run.", ""]
    body = []
    for sp, mu in sorted({operating_point(r) for r in rows}):
        v = dict(v0, speed_kmh=sp)
        sel = [r for r in rows if operating_point(r) == (sp, mu)]
        fe = [r for r in sel if feasible(r)]
        nd = [r for r in sel if r["geometric_check"] and not r["dynamic_check"]]
        fok, nok = [r for r in fe if r["success"]], [r for r in nd if r["success"]]
        body.append([_f(sp, 0), _f(mu, 1), _f(vehicle.dynamic_radius(v, mu), 2),
                     _f(vehicle.geometric_radius(v, "kinematic"), 2), _f(vehicle.geometric_radius(v, "steady_state"), 2),
                     "rollover" if vehicle.rollover_accel(v) < mu * v["gravity_mps2"] else "slide",
                     f"{len(fok)}/{len(fe)}", _f(_stat(fok, "length_m", "median")), _f(_stat(fok, "max_lateral_accel_mps2", "max"), 2),
                     f"{len(nok)}/{len(nd)}", _f(_stat(nok, "length_slide_m", "mean")), _f(_stat(nok, "length_rollover_m", "mean"))])
    out += [_table(["v (km/h)", "μ", "R_dyn (m)", "R_1a (m)", "R_1b (m)", "binds first", "feasible: goal",
                    "feasible: length median (m)", "feasible: max a_y (m/s²)", "dynamic check off: goal",
                    "slide (m)", "rollover (m)"], body), ""]
    return out


def _report_random(d: Path, meta, rows) -> str:
    pairs = read_csv(d / "pairs.csv")
    n_pairs = len(pairs)
    best: dict[tuple, float] = {}     # (pair, speed, mu) -> shortest successful length
    for r in rows:
        if r["success"]:
            k = (r["pair"], *operating_point(r))
            best[k] = min(best.get(k, math.inf), r["length_m"])
    for r in rows:
        r["rel_length"] = r["length_m"] / best[(r["pair"], *operating_point(r))] if r["success"] else None
        r["detour"] = r["length_m"] / r["straight_line_m"] if r["success"] and r.get("straight_line_m") else None
    cands = sorted({r["candidate"] for r in rows})
    by = {c: [r for r in rows if r["candidate"] == c] for c in cands}
    common = [p["pair"] for p in pairs if all(any(r["pair"] == p["pair"] and r["success"] for r in by[c]) for c in cands)]
    out = [f"# Random start-goal sweep: {meta['scenario']} map", "",
           f"{len(cands)} candidates ({meta['candidates_from']}"
           + (f", from {meta['candidates_source']}" if meta.get("candidates_source") else "") + f") × {n_pairs} pairs"
           f" = {len(rows)} runs. Pairs: seed {meta['seed']}, start and goal in different quadrants, at least "
           f"{meta['min_dist_m']:g} m apart, {meta['clearance_m']:g} m from any cell with worst ρ < τ_safe, "
           f"{meta['margin_m']:g} m from the edge; start heading towards the goal. "
           f"Base overrides: {meta['base_overrides'] or 'none'}.", "",
           f"Outcomes: {_outcomes(rows)}. Pairs every candidate completes: {len(common)} of {n_pairs}.", "",
           METRIC_NOTES,
           "- **relative length**: length / shortest successful length any candidate drove on the same pair at "
           "the same speed and friction (1.00 = best there); **detour**: length / straight-line distance.", "",
           "## Candidates", "", "Sorted by speed and friction, then goal count, then median relative length.", ""]
    body = []
    for c in cands:
        rs = by[c]
        ok = [r for r in rs if r["success"]]
        okc = [r for r in ok if r["pair"] in common]
        body.append([c, rs[0]["label"], f"{len(ok)}/{len(rs)}", _f(_stat(ok, "rel_length", "median"), 3),
                     _f(_stat(ok, "rel_length", "max"), 3), _f(_stat(okc, "length_m", "mean")),
                     _f(_stat(ok, "detour", "median"), 2), _f(_stat(ok, "risk_exposure_m", "mean"), 2),
                     _f(_stat(ok, "length_rho_true_lt_tau_safe_m", "mean")), _f(_stat(ok, "min_rho_true", "min"), 2),
                     sum(1 for r in ok if r["length_rho_true_lt_1_m"] > 0),
                     _f(_stat(rs, "plan_time_p95_s", "median"), 3), _f(_stat(rs, "plan_time_max_s", "max"), 2),
                     _f(_stat(rs, "plans_over_drive_time", "sum"), 0), _f(_stat(ok, "reverse_length_m", "mean")),
                     _f(_stat(rs, "dead_ends_rejected", "mean"), 1),
                     _outcomes([r for r in rs if not r["success"]]) or "–"])
    body.sort(key=lambda b: (operating_point(by[b[0]][0]) if None not in operating_point(by[b[0]][0]) else (0, 0),
                             -int(b[2].split("/")[0]), float(b[3]) if b[3] != "–" else 9))
    out += [_table(["#", "label", "goal", "rel. length median", "rel. length max",
                    f"length mean, {len(common)} common pairs (m)", "detour median", "risk exposure mean (m)",
                    "length ρ<τ_safe mean (m)", "min ρ", "runs with ρ<1", "plan p95 median (s)", "plan max (s)",
                    "plans over drive time", "reverse mean (m)", "dead ends mean", "failures"], body), ""]

    # Frontier over the pairs: most goals, then shortest, least risky and fastest on average.
    agg = []
    for c in cands:
        ok = [r for r in by[c] if r["success"]]
        if ok:
            agg.append((c, [-len(ok), round(float(np.mean([r["rel_length"] for r in ok])), 3),
                            round(float(np.mean([r["risk_exposure_m"] for r in ok])), 3),
                            round(float(np.median([r["plan_time_p95_s"] for r in by[c]])), 2)]))
    op = {c: operating_point(by[c][0]) for c in cands}
    front = [(c, v) for c, v in agg if not any(_dominates(u, v) for c2, u in agg if op[c2] == op[c])]
    out += ["## Frontier over the pairs", "",
            "Per speed and friction, the candidates no other candidate beats on all of: goals reached, mean "
            "relative length, mean risk exposure, median p95 planning time (rounded to 10 ms).", ""]
    out += [_table(["#", "label", "goal", "rel. length mean", "risk exposure mean (m)", "plan p95 median (s)",
                    "runs with ρ<1"],
                   [[c, by[c][0]["label"], f"{-v[0]}/{len(by[c])}", f"{v[1]:.3f}", f"{v[2]:.3f}", f"{v[3]:.2f}",
                     sum(1 for r in by[c] if r["success"] and r["length_rho_true_lt_1_m"] > 0)]
                    for c, v in sorted(front, key=lambda cv: (str(op[cv[0]]), cv[1][0], cv[1][1]))]), ""]

    out += ["## Pairs", "", "Goal count: candidates that reached the goal from this pair.", ""]
    out += [_table(["pair", "start", "goal", "straight (m)", "goal count", "shortest (m)", "failures"],
                   [[p["pair"], f"{p['start_quadrant']} ({p['start_x_m']:.1f}, {p['start_y_m']:.1f}) ψ {p['start_psi_deg']:.0f}°",
                     f"{p['goal_quadrant']} ({p['goal_x_m']:.1f}, {p['goal_y_m']:.1f})",
                     _f(math.hypot(p["goal_x_m"] - p["start_x_m"], p["goal_y_m"] - p["start_y_m"])),
                     f"{sum(1 for r in rows if r['pair'] == p['pair'] and r['success'])}/{len(cands)}",
                     _f(best.get(p["pair"])),
                     _outcomes([r for r in rows if r["pair"] == p["pair"] and not r["success"]]) or "–"]
                    for p in pairs]), ""]
    figs = _figures_random(d, meta, rows, pairs, by)
    out += ["## Figures", ""] + [f"![{f.stem}]({f.name})" for f in figs] + [""]
    return "\n".join(out)


# ---- figures --------------------------------------------------------------------------------
def _map(meta) -> tuple[np.ndarray, float, float]:
    from .sim import build_world
    w = build_world(load(meta["scenario"], {**meta["base_overrides"], "costfield.risk_lambda": 0.0,
                                            "costfield.map_source": "worst"}))
    return w.cf.worst, w.cf.cell_m, w.cf.tau_safe


def _draw_map(ax, worst, res, tau):
    import matplotlib.pyplot as plt
    rows, cols = worst.shape
    ax.imshow(np.clip(worst, 0.5, 3.0), origin="lower", cmap=plt.get_cmap("Greys_r"), vmin=0.5, vmax=3.0,
              extent=(0, cols * res, 0, rows * res), interpolation="nearest")
    ax.contour(np.arange(cols) * res, np.arange(rows) * res, worst, levels=[1.0, tau],
               colors=["#b2182b", "#ef8a62"], linewidths=0.4)
    ax.set_aspect("equal")
    ax.set_xlabel("x (m)")
    ax.set_ylabel("y (m)")


def _figures_fixed(d: Path, meta, rows) -> list[Path]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figs = []
    has_op = all(k in rows[0] for k in OPERATING)
    at_ref = [r for r in rows if not has_op or operating_point(r) == REFERENCE_POINT]
    ref_note = f", {REFERENCE_POINT[0]:g} km/h, μ {REFERENCE_POINT[1]:g}" if has_op else ""
    # Length against risk exposure.
    fig, ax = plt.subplots(figsize=(7, 4.5))
    marks = {10.0: "o", 30.0: "s", 60.0: "^"}
    cols = {0.0: "#2166ac", 0.5: "#f4a582", 1.0: "#b2182b"}
    for r in at_ref:
        if not r["success"]:
            continue
        ax.scatter(r["length_m"], r["risk_exposure_m"], marker=marks.get(r["window_m"], "x"),
                   facecolor=cols.get(r["risk_lambda"], "k") if r["allow_reverse"] else "none",
                   edgecolor=cols.get(r["risk_lambda"], "k"), s=28, alpha=0.8 if feasible(r) else 0.35)
    for lam, c in cols.items():
        ax.scatter([], [], color=c, label=f"λ = {lam:g}")
    for wnd, m in marks.items():
        ax.scatter([], [], marker=m, facecolor="none", edgecolor="k", label=f"window {wnd:g} m")
    ax.scatter([], [], marker="o", facecolor="k", edgecolor="k", label="filled: reverse allowed")
    ax.set_xlabel("path length (m)")
    ax.set_ylabel("risk exposure ∫φ(ρ) ds (m)")
    ax.set_title(f"{meta['scenario']}{ref_note}: successful runs (faint: a lateral check off)", fontsize=9)
    ax.legend(fontsize=7, loc="best")
    fig.tight_layout()
    figs.append(d / "fixed_length_vs_risk.png")
    fig.savefig(figs[-1], dpi=150)
    plt.close(fig)

    # Executed paths, four comparisons.
    worst, res, tau = _map(meta)
    paths = np.load(d / "paths.npz")

    def pick(**kw):
        for r in rows:
            if all(r.get(k) == v for k, v in kw.items()):
                return r
        return None
    ref = dict(allow_reverse=False, risk_lambda=0.0, window_m=60.0, geometric_check=True, radius_model="1a",
               dynamic_check=True, map_source="worst")
    if has_op:
        ref.update(zip(OPERATING, REFERENCE_POINT))
    panels = [
        ("risk λ (forward, window 60 m, 1a, worst map)", [({**ref, "risk_lambda": lam}, f"λ {lam:g}") for lam in (0.0, 0.5, 1.0)]),
        ("risk λ (forward, window 60 m, 1a, heading map)",
         [({**ref, "risk_lambda": lam, "map_source": "heading"}, f"λ {lam:g}") for lam in (0.0, 0.5, 1.0)]),
        ("window (λ 0, 1a, worst map)",
         [({**ref, "window_m": wnd, "allow_reverse": rev}, f"{wnd:g} m {'rev' if rev else 'fwd'}")
          for wnd in (10.0, 30.0, 60.0) for rev in (False, True)]),
        ("lateral checks (forward, λ 0, window 60 m, worst map)",
         [({**ref, "geometric_check": False, "radius_model": "free", "dynamic_check": False}, "free, no dyn"),
          ({**ref, "geometric_check": False, "radius_model": "free"}, "free + dyn"),
          (ref, "1a + dyn"), ({**ref, "radius_model": "1b"}, "1b + dyn")]),
    ]
    if has_op:
        panels = [(t + ref_note.replace(",", ";", 1), sel) for t, sel in panels]
        rev = {**ref, "allow_reverse": True}
        panels += [
            (f"speed (μ {REFERENCE_POINT[1]:g}; reverse, λ 0, window 60 m, 1a + dyn, worst map)",
             [({**rev, "speed_kmh": sp}, f"{sp:g} km/h") for sp in sorted({r["speed_kmh"] for r in rows})]),
            (f"friction ({REFERENCE_POINT[0]:g} km/h; reverse, λ 0, window 60 m, 1a + dyn, worst map)",
             [({**rev, "mu": mu}, f"μ {mu:g}") for mu in sorted({r["mu"] for r in rows})]),
        ]
    fig, axes = plt.subplots(2, len(panels) // 2, figsize=(5.5 * (len(panels) // 2), 11))
    for ax, (title, sel) in zip(axes.flat, panels):
        _draw_map(ax, worst, res, tau)
        for n, (kw, name) in enumerate(sel):
            r = pick(**kw)
            if r is None:
                continue
            p = paths.get(f"r{r['run']:05d}")
            if p is None or not len(p):
                continue
            ax.plot(p[:, 0], p[:, 1], lw=1.2, color=plt.get_cmap("tab10")(n),
                    label=f"{name}: {r['outcome']}, {r['length_m']:.1f} m")
            ax.plot(p[0, 0], p[0, 1], "o", color="w", ms=4, mec="k")
        ax.set_title(title, fontsize=9)
        ax.legend(fontsize=7, loc="lower right")
    fig.tight_layout()
    figs.append(d / "fixed_paths.png")
    fig.savefig(figs[-1], dpi=130)
    plt.close(fig)
    if has_op:
        figs.append(_figure_operating(d, rows))
    return figs


def _figure_operating(d: Path, rows) -> Path:
    """Goals reached and median length (feasible settings), and slide metres with the dynamic check
    off, per speed and friction."""
    import matplotlib.pyplot as plt
    speeds = sorted({r["speed_kmh"] for r in rows})
    mus = sorted({r["mu"] for r in rows})
    goal, length, slide = (np.full((len(mus), len(speeds)), np.nan) for _ in range(3))
    for a, mu in enumerate(mus):
        for b, sp in enumerate(speeds):
            sel = [r for r in rows if r["speed_kmh"] == sp and r["mu"] == mu]
            fe = [r for r in sel if feasible(r)]
            ok = [r for r in fe if r["success"]]
            nd = [r for r in sel if r["geometric_check"] and not r["dynamic_check"] and r["success"]]
            goal[a, b] = len(ok) / len(fe) if fe else np.nan
            length[a, b] = np.median([r["length_m"] for r in ok]) if ok else np.nan
            slide[a, b] = np.mean([r["length_slide_m"] for r in nd]) if nd else np.nan
    fig, axes = plt.subplots(1, 3, figsize=(13, 3.8))
    for ax, data, title, fmt in [(axes[0], goal, "feasible settings reaching the goal", "{:.0%}"),
                                 (axes[1], length, "feasible: median length (m)", "{:.0f}"),
                                 (axes[2], slide, "dynamic check off: mean slide length (m)", "{:.1f}")]:
        im = ax.imshow(data, origin="lower", cmap="viridis", aspect="auto")
        ax.set_xticks(range(len(speeds)), [f"{s:g}" for s in speeds])
        ax.set_yticks(range(len(mus)), [f"{m:g}" for m in mus])
        ax.set_xlabel("speed (km/h)")
        ax.set_ylabel("μ")
        ax.set_title(title, fontsize=9)
        for a in range(len(mus)):
            for b in range(len(speeds)):
                if np.isfinite(data[a, b]):
                    dark = im.norm(data[a, b]) < 0.6   # viridis: dark below about 0.6
                    ax.text(b, a, fmt.format(data[a, b]), ha="center", va="center", color="w" if dark else "k",
                            fontsize=9)
        fig.colorbar(im, ax=ax, shrink=0.8)
    fig.tight_layout()
    path = d / "fixed_speed_friction.png"
    fig.savefig(path, dpi=130)
    plt.close(fig)
    return path


def _figures_random(d: Path, meta, rows, pairs, by) -> list[Path]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figs = []
    worst, res, tau = _map(meta)
    fig, ax = plt.subplots(figsize=(7, 7))
    _draw_map(ax, worst, res, tau)
    for p in pairs:
        ax.annotate("", (p["goal_x_m"], p["goal_y_m"]), (p["start_x_m"], p["start_y_m"]),
                    arrowprops=dict(arrowstyle="->", color="#2166ac", lw=0.8, alpha=0.8))
        ax.text(p["start_x_m"], p["start_y_m"], str(p["pair"]), fontsize=7, color="#2166ac")
    rows_n, cols_n = worst.shape
    ax.axhline(rows_n * res / 2, color="k", lw=0.5, ls=":")
    ax.axvline(cols_n * res / 2, color="k", lw=0.5, ls=":")
    ax.set_title("random start-goal pairs (numbers at the start)", fontsize=9)
    fig.tight_layout()
    figs.append(d / "random_pairs.png")
    fig.savefig(figs[-1], dpi=130)
    plt.close(fig)

    cands = list(by)
    labels = [f"{c}: {by[c][0]['label']}" for c in cands]
    fig, axes = plt.subplots(1, 3, figsize=(14, 0.32 * len(cands) + 1.8), sharey=True)
    y = np.arange(len(cands))
    axes[0].barh(y, [sum(r["success"] for r in by[c]) for c in cands], color="#4393c3")
    axes[0].set_xlabel(f"runs reaching the goal (of {len(pairs)})")
    axes[1].boxplot([[r["rel_length"] for r in by[c] if r["success"]] or [np.nan] for c in cands],
                    positions=y, orientation="horizontal", widths=0.6, flierprops=dict(ms=3))
    axes[1].set_xlabel("relative length (1 = best on the pair)")
    axes[2].boxplot([[r["risk_exposure_m"] for r in by[c] if r["success"]] or [np.nan] for c in cands],
                    positions=y, orientation="horizontal", widths=0.6, flierprops=dict(ms=3))
    axes[2].set_xlabel("risk exposure (m)")
    axes[0].set_yticks(y, labels, fontsize=7)
    axes[0].invert_yaxis()
    fig.tight_layout()
    figs.append(d / "random_candidates.png")
    fig.savefig(figs[-1], dpi=130)
    plt.close(fig)
    return figs


# ---- command line ---------------------------------------------------------------------------
def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m ssp sweep", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="mode", required=True)
    for mode in ("fixed", "random"):
        p = sub.add_parser(mode)
        p.add_argument("--scenario", default="terrain_0100_sw_ne",
                       help="fixed: its start and goal; random: its map and friction")
        p.add_argument("--grid", action="append", default=[],
                       help=f"NAME=v1,v2: change a parameter's values ({', '.join(GRID)}) or add a config key")
        p.add_argument("--set", action="append", default=[], help="section.key=value for every run")
        p.add_argument("--workers", type=int, default=4, help="parallel runs (default 4: one per physical core)")
        p.add_argument("--out", help="output directory (default runs/sweep_<mode>_<time>)")
        p.add_argument("--all-unchecked", action="store_true",
                       help="run both lateral checks off at every speed and friction, not only at "
                            f"{REFERENCE_POINT[0]:g} km/h, mu {REFERENCE_POINT[1]:g}")
        if mode == "random":
            p.add_argument("--candidates", default="frontier",
                           help="frontier (of the fixed sweep), feasible (grid with both lateral checks on), "
                                "all (grid), or a CSV with one column per parameter")
            p.add_argument("--from", dest="sources", action="append",
                           help="fixed results.csv for --candidates frontier (default: latest); repeat to "
                                "combine scenarios (a setting must reach the goal in all of them)")
            p.add_argument("--pairs", type=int, default=20)
            p.add_argument("--seed", type=int, default=0)
            p.add_argument("--min-dist", type=float, default=40.0, help="m between start and goal")
            p.add_argument("--clearance", type=float, default=2.0,
                           help="m from start and goal to any cell with worst rho < tau_safe")
            p.add_argument("--margin", type=float, default=3.0, help="m from start and goal to the map edge")
    p = sub.add_parser("report")
    p.add_argument("dir")
    a = ap.parse_args(argv)
    if a.mode == "report":
        report(Path(a.dir))
        return 0
    grid = grid_from_args(a.grid)
    base = dict(_pairs(a.set))
    if a.mode == "fixed":
        sweep_fixed(a.scenario, grid, base, a.workers, a.out, a.all_unchecked)
    else:
        sweep_random(a.scenario, grid, base, a.candidates, a.sources, a.pairs, a.seed, a.min_dist,
                     a.clearance, a.margin, a.workers, a.out)
    return 0
