"""Scripted-pose test of the planner core, without ROS or a vehicle model.

A perfect follower moves the pose along the path published at each tick by v_plan * dt (or less
at the path's end, and stopping at a gear change), with the path's heading, and the planner replans
at the new pose. Same tick
(dt = 0.05 s sim time) and crop as the loop. Prints one line per run; writes a JSON record.

    python3 -m lattice_loop.scripted terrain_0100_sw_ne --mu 0.7 --start-mode snapped [--window 20]
        [--rho-point leading|rear_axle] [--footprint underbody|full|point] [--margin 0.1] [--vehicle box]
"""

from __future__ import annotations

import argparse
import json
import math
import time
from pathlib import Path as FsPath

import numpy as np

from . import footprint as fp
from .maps import MapSource, friction_map, load_config, load_prmm, psi_to_yaw
from .planner_core import LoopPlanner


def walk(path, dist):
    """Point and heading `dist` metres along the path (clamped to its end)."""
    seg = np.hypot(*np.diff(path.xy, axis=0).T)
    s = np.r_[0.0, np.cumsum(seg)]
    dist = min(dist, s[-1])
    k = min(int(np.searchsorted(s, dist, side="right")) - 1, len(seg) - 1)
    t = (dist - s[k]) / seg[k] if seg[k] > 0 else 0.0
    return path.xy[k] + t * (path.xy[k + 1] - path.xy[k]), path.yaw[k + 1] if t > 0.5 else path.yaw[k], path.reverse[path.seg_prim[k]]


def to_cusp(path):
    """Arc length from the start of the path to its first gear change (inf if it has none)."""
    if len(path.seg_prim) == 0:
        return math.inf
    rev = np.array([path.reverse[p] for p in path.seg_prim])
    change = np.flatnonzero(rev != rev[0])
    if not len(change):
        return math.inf
    return float(np.hypot(*np.diff(path.xy, axis=0).T)[:change[0]].sum())


def run(scenario, mu, start_mode, window, dt=0.05, max_ticks=4000, crop_margin=10.0, verbose=False, reuse=True,
        rho_point="leading", prmm_heading="ccw_from_x", footprint="underbody", margin=0.1, vehicle="box",
        heuristic_cell_m=1.0, ssp_overrides=None):
    ssp_overrides = ssp_overrides or {}
    v = load_config(scenario, mu, ssp_overrides)["vehicle"]
    foot = fp.make(footprint, vehicle, v, margin)
    # with a footprint, ssp's own line of cells is the rear axle's (costs, curvature, friction)
    front, rear = ((v["wheelbase_m"] + v["tire_radius_m"], v["tire_radius_m"])
                   if rho_point == "leading" and foot is None else (0.0, 0.0))
    cfg = load_config(scenario, mu, {"planner.window_m": float(window), "costfield.rho_point_front_m": front,
                                     "costfield.rho_point_rear_m": rear, "costfield.prmm_heading": prmm_heading,
                                     **ssp_overrides})
    prmm = load_prmm(cfg)
    fric = friction_map(cfg, prmm)
    src = MapSource(prmm, fric)
    pl = LoopPlanner(cfg, prmm, fric, start_mode=start_mode, reuse_same_start=reuse, footprint=foot,
                     heuristic_cell_m=heuristic_cell_m)
    sc = cfg["scenario"]
    t_h = pl.set_goal(sc["goal"]["x_m"], sc["goal"]["y_m"])
    x, y, yaw = sc["start"]["x_m"], sc["start"]["y_m"], float(psi_to_yaw(sc["start"]["psi_deg"]))
    v = 0.0
    log = []
    driven = 0.0
    for n in range(max_ticks):
        lm = src.crop(x, y, window / 2 + crop_margin, layers=False)   # bounds only, as the loop's stub
        r = pl.tick(x, y, yaw, v, lm)
        log.append(dict(t=n * dt, x=x, y=y, yaw=yaw, status=r.status, v_plan=r.v_plan, plan_time=r.plan_time_s,
                        searches=r.searches, expansions=r.expansions, start=list(r.start), err=r.tracking_error_m,
                        start_exempt=r.start_exempt, tilt_exempt=r.tilt_exempt))
        if verbose and n % 20 == 0:
            print(n, r.status, round(x, 2), round(y, 2), round(r.plan_time_s, 3), r.start)
        if r.status == "goal_reached":
            break
        if len(r.path) < 2:
            if r.status in ("no_path", "expansion_cap", "time_cap"):
                break
            continue
        # accelerate at 3 m/s^2 toward v_plan, move along the path, stop at a gear change and at its end
        v = min(r.v_plan, v + 3.0 * dt)
        step = v * dt
        rem = r.path.length()
        if r.stop_at_end and rem < 1e-3:
            v = 0.0
            continue
        cusp = to_cusp(r.path)
        if step >= cusp:
            step, v = cusp, 0.0
        p, yaw, rev = walk(r.path, step)
        driven += math.hypot(p[0] - x, p[1] - y)
        x, y = float(p[0]), float(p[1])
        v = -abs(v) if rev else abs(v)
        v = abs(v)
    times = [l["plan_time"] for l in log if l["searches"]]
    exps = [l["expansions"] for l in log if l["searches"]]
    out = dict(scenario=scenario, mu=mu, start_mode=start_mode, window=window, outcome=log[-1]["status"],
               ticks=len(log), driven_m=round(driven, 2), sim_time_s=round(len(log) * dt, 2),
               plan_time_mean_s=round(float(np.mean(times)), 4) if times else None,
               plan_time_p95_s=round(float(np.percentile(times, 95)), 4) if times else None,
               plan_time_max_s=round(float(np.max(times)), 4) if times else None,
               expansions_mean=round(float(np.mean(exps)), 1) if exps else None,
               expansions_max=int(np.max(exps)) if exps else None, ssp_overrides=ssp_overrides,
               heuristic_s=round(t_h, 3), heuristic_cell_m=heuristic_cell_m, searches=int(sum(l["searches"] for l in log)),
               footprint=footprint, footprint_rect=foot and foot.check, footprint_entries=pl.footprint_entries,
               start_exempt_ticks=sum(1 for l in log if l["start_exempt"]),
               tilt_exempt_ticks=sum(1 for l in log if l["tilt_exempt"]), tilt_entries=pl.tilt_entries,
               statuses={s: sum(1 for l in log if l["status"] == s) for s in {l["status"] for l in log}})
    return out, log


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("scenario")
    ap.add_argument("--mu", type=float, default=0.7)
    ap.add_argument("--start-mode", default="committed", choices=["committed", "snapped"])
    ap.add_argument("--window", type=float, default=20.0)
    ap.add_argument("--out", default=None)
    ap.add_argument("--rho-point", default="leading", choices=["leading", "rear_axle"])
    ap.add_argument("--prmm-heading", default="ccw_from_x", choices=["ccw_from_x", "cw_from_y"])
    ap.add_argument("--footprint", default="underbody", choices=list(fp.KINDS))
    ap.add_argument("--margin", type=float, default=0.1, help="footprint margin [m]")
    ap.add_argument("--vehicle", default="box", choices=["box", "detailed"], help="body for the footprint")
    ap.add_argument("--no-reuse", dest="reuse", action="store_false",
                    help="search every tick (default: committed starts search only when the start node changes)")
    ap.add_argument("--heuristic-cell", type=float, default=1.0, help="block size of the heuristic [m]")
    ap.add_argument("--max-ticks", type=int, default=4000, help="ticks of 0.05 s before the run stops")
    ap.add_argument("--ssp", default="{}", help='ssp settings as JSON with dotted keys, e.g. {"costfield.risk_lambda": 1}')
    ap.add_argument("-v", action="store_true")
    a = ap.parse_args(argv)
    t0 = time.time()
    out, log = run(a.scenario, a.mu, a.start_mode, a.window, verbose=a.v, reuse=a.reuse, rho_point=a.rho_point,
                   prmm_heading=a.prmm_heading, footprint=a.footprint, margin=a.margin, vehicle=a.vehicle,
                   heuristic_cell_m=a.heuristic_cell, max_ticks=a.max_ticks,
                   ssp_overrides=json.loads(a.ssp))
    out["wall_s"] = round(time.time() - t0, 1)
    print(json.dumps(out))
    if a.out:
        FsPath(a.out).write_text(json.dumps({"summary": out, "ticks": log}))


if __name__ == "__main__":
    main()
