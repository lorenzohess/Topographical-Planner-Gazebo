"""Static simulation: plan, advance along the plan in step_m increments, replan (plan.md 7).

The vehicle commits to the primitive it is on and replans from that primitive's end node, so
every plan starts on a lattice state. The map is static and the window is centred on the plan
start, so replanning mid-primitive from the same node would return the same plan; the loop
therefore plans once per node and records every step_m advance for playback.

Metrics are scored against the heading-aware ground truth (linear interpolation), whatever
map source the planner used, and against every lateral limit, whichever checks the planner used.
"""

from __future__ import annotations

import math
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from . import lattice, synth, vehicle
from .config import digest
from .costfield import CostField
from .friction import FrictionMap
from .heuristic import cost_to_go
from .lattice import MotionTable, Prim, psi_to_theta, theta_to_psi, trace_cells
from .search import PlanResult, plan


@dataclass
class World:
    cfg: dict[str, Any]
    motion: MotionTable
    lattice_paths: list[Path]
    prmm: Any
    friction: FrictionMap
    cf: CostField
    h2d: np.ndarray
    start: tuple[int, int, int]
    goal_ij: tuple[int, int]
    goal_m: tuple[float, float]


def build_world(cfg: dict[str, Any]) -> World:
    v = cfg["vehicle"]
    sc = cfg["scenario"]
    motion, lpaths = lattice.load(cfg)
    prmm = synth.load_map(sc, v, cell_m=motion.res)
    if abs(prmm.meta.cell_m - motion.res) > 1e-9:
        raise ValueError(f"lattice grid_resolution {motion.res} m must equal the PRMM cell {prmm.meta.cell_m} m")
    friction = FrictionMap.from_spec(sc.get("friction", {}), prmm.shape, prmm.meta.cell_m)
    cf = CostField(prmm, cfg["costfield"], friction, v)
    cf.prepare(motion)
    res = motion.res
    gx, gy = sc["goal"]["x_m"], sc["goal"]["y_m"]
    goal_ij = (int(round(gx / res)), int(round(gy / res)))
    th = psi_to_theta(sc["start"]["psi_deg"])
    diff = np.abs(np.angle(np.exp(1j * (motion.angles - th))))
    start = (int(round(sc["start"]["x_m"] / res)), int(round(sc["start"]["y_m"] / res)), int(diff.argmin()))
    if not cf.node_ok(start[0], start[1], motion.psi[start[2]]):
        raise ValueError(f"scenario start {sc['start']} is not traversable (rho < {cf.tau_lethal:.2f})")
    h2d = cost_to_go(cf, goal_ij)
    return World(cfg, motion, lpaths, prmm, friction, cf, h2d, start, goal_ij, (gx, gy))


def prim_poses(motion: MotionTable, node, prim: Prim, reverse: bool = False) -> np.ndarray:
    """World poses (x_m, y_m, psi_deg) along prim applied at node, including the start.
    psi is the way the vehicle faces: opposite to the direction of travel when reversing."""
    i, j, _ = node
    pts = prim.pts
    facing = pts[:, 2] + (np.pi if reverse else 0.0)
    return np.c_[(i + pts[:, 0]) * motion.res, (j + pts[:, 1]) * motion.res, theta_to_psi(facing)]


def plan_record(m: MotionTable, r: PlanResult, step: int, start) -> dict[str, Any]:
    path = [prim_poses(m, n, p, rv).tolist() for n, p, rv in zip(r.nodes, r.prims, r.reverse)]
    return {"step": step, "start": list(start), "status": r.status, "stats": r.stats,
            "rejected": [list(n) for n in r.rejected],
            "nodes": [list(n) for n in r.nodes], "prims": [p.id for p in r.prims],
            "reverse": [bool(x) for x in r.reverse], "g": [round(x, 4) for x in r.g], "path": path}


def resample(poses: np.ndarray, step: float) -> np.ndarray:
    """Points every `step` metres along a pose polyline (excluding the start, ending exactly at the end)."""
    seg = np.hypot(np.diff(poses[:, 0]), np.diff(poses[:, 1]))
    s = np.r_[0.0, np.cumsum(seg)]
    total = s[-1]
    if total <= 0:
        return poses[-1:].copy()
    targets = np.r_[np.arange(step, total, step), total]
    psi_unwrapped = np.degrees(np.unwrap(np.radians(poses[:, 2])))
    return np.c_[np.interp(targets, s, poses[:, 0]), np.interp(targets, s, poses[:, 1]),
                 np.mod(np.interp(targets, s, psi_unwrapped), 360.0)]


def run(cfg: dict[str, Any], world: World | None = None, keep_traces: bool = True) -> dict[str, Any]:
    t_start = time.perf_counter()
    w = world or build_world(cfg)
    m, res = w.motion, w.motion.res
    sim, pc = cfg["sim"], cfg["planner"]
    tol = pc["goal_tolerance_m"] / res

    node = w.start
    steps = [[node[0] * res, node[1] * res, float(m.psi[node[2]])]]
    step_plan = [0]
    plans: list[dict[str, Any]] = []
    traces: list[list[list[float]]] = []
    visited: dict = {}   # node -> what the run knew about dead ends when it planned from there
    outcome = None
    length = 0.0
    executed: list[np.ndarray] = []   # exact executed primitives, (x, y in cells, theta), for metrics
    reverse_length, gear_changes, last_rev = 0.0, 0, None
    committed_m: list[float] = []     # length of the primitive committed by each plan
    # Nodes proven to be in dead-end pockets (search.escapes): shared by the plans of this run only,
    # so every run finds (and shows) its own rejections and does not depend on earlier runs.
    # Without reverse the forward pockets are the true traps: one set.
    trapped: set = set()
    trapped_fwd: set = set() if pc["allow_reverse"] else trapped
    # Once a plan reaches the goal, the vehicle follows it to the end instead of replanning: on a
    # static, fully known map the rest of that plan is still the plan from each of its nodes, but a
    # replan cannot always see it. A turn onto the goal can carry the vehicle beyond half a window
    # from the goal, where the search switches back to window exits and loses the path.
    goal_plan: PlanResult | None = None

    while outcome is None:
        if math.hypot(node[0] - w.goal_ij[0], node[1] - w.goal_ij[1]) <= tol:
            outcome = "goal"
            break
        # Same node, same knowledge: the plan would repeat, and so would everything after it.
        known = (len(trapped), len(trapped_fwd))
        if visited.get(node) == known:
            outcome = "loop"
            break
        visited[node] = known
        if goal_plan is not None and goal_plan.nodes[0] == node:
            r = goal_plan
            r.stats = {"time_s": 0.0, "expansions": 0, "generated": 0, "escape_checks": 0,
                       "escape_time_s": 0.0, "rejected": 0, "committed": True}
            r.expansions, r.rejected = [], []
        else:
            r = plan(m, w.cf, w.h2d, node, w.goal_ij, pc, trace=keep_traces,
                     trapped=trapped, trapped_fwd=trapped_fwd)
        plans.append(plan_record(m, r, len(steps) - 1, node))
        traces.append(r.expansions)
        goal_plan = PlanResult(r.status, r.nodes[1:], r.prims[1:], r.reverse[1:], r.g[1:]) \
            if r.status == "goal" and len(r.prims) > 1 else None
        if r.status not in ("goal", "frontier") or not r.prims:
            outcome = r.status if r.status not in ("goal", "frontier") else "no_progress"
            break
        prim, rev = r.prims[0], r.reverse[0]
        if rev:
            reverse_length += prim.length_m
        if rev != (last_rev if last_rev is not None else rev):
            gear_changes += 1
        last_rev = rev
        for pose in resample(np.array(plans[-1]["path"][0]), sim["step_m"]):
            steps.append([float(pose[0]), float(pose[1]), float(pose[2])])
            step_plan.append(len(plans) - 1)
            if len(steps) - 1 >= sim["max_steps"]:
                outcome = "step_cap"
                break
        length += prim.length_m
        committed_m.append(prim.length_m)
        executed.append(np.c_[node[0] + prim.pts[:, 0], node[1] + prim.pts[:, 1], prim.pts[:, 2]])
        node = r.nodes[1]

    record = {
        "id": digest([cfg, time.time()]),
        "config": cfg,
        "world": {
            "scenario": cfg["scenario"]["name"], "description": cfg["scenario"].get("description", ""),
            "cell_m": res, "rows": w.cf.rows, "cols": w.cf.cols,
            "start": list(w.start), "start_m": steps[0], "goal_m": list(w.goal_m),
            "tau_lethal": w.cf.tau_lethal, "lattice": m.summary(), "lattice_files": [p.name for p in w.lattice_paths],
            "vehicle": vehicle.summary(cfg["vehicle"], cfg["lattice"]["design_mu"]),
            "checks": w.cf.checks(),
            "footprint": vehicle.footprint(cfg["vehicle"]),
            "headings_psi_deg": [float(p) for p in m.psi],
        },
        "steps": steps,
        "step_plan": step_plan,
        "plans": plans,
        "outcome": outcome,
        "metrics": {**metrics(w, steps, plans, outcome, length, executed),
                    "reverse_length_m": round(reverse_length, 3), "gear_changes": gear_changes,
                    **realtime(plans, committed_m, vehicle.speed_mps(cfg["vehicle"]))},
        "wall_time_s": time.perf_counter() - t_start,
    }
    record["_traces"] = traces   # served on demand, not written with the record
    return record


def metrics(w: World, steps, plans, outcome, length, executed) -> dict[str, Any]:
    """Scored on every cell the executed primitives cross, weighted by length inside it."""
    cf, cfg = w.cf, w.cfg
    s = np.array(steps)
    if executed:
        parts = [trace_cells(e, cf.cell_m, cfg["lattice"]["check_step_m"]) for e in executed]
        ci, cj, th, ds, kap = (np.concatenate([p[n] for p in parts]) for n in range(5))
        rho_true, rho_worst = cf.truth(ci * cf.cell_m, cj * cf.cell_m, theta_to_psi(th))
        r = np.clip(cj, 0, cf.rows - 1)
        c = np.clip(ci, 0, cf.cols - 1)
        a_lat = cf.v2 * kap
        slides = a_lat > cf.mu[r, c] * cf.g + 1e-9
        rolls = a_lat > cf.a_rollover + 1e-9
        tight = cf.too_tight(kap)
    else:
        ds = rho_true = rho_worst = kap = a_lat = np.zeros(0)
        slides = rolls = tight = np.zeros(0, bool)
    # Turns tighter than each geometric model, whichever one the planner used (0.1 % slack as too_tight).
    tighter = {model: float(ds[kap > (1.0 + 1e-3) / vehicle.geometric_radius(cfg["vehicle"], model)].sum())
               for model in ("kinematic", "steady_state")}
    tau = cf.tau_safe
    times = [p["stats"]["time_s"] for p in plans]
    exps = [p["stats"]["expansions"] for p in plans]
    dpsi = np.abs(np.diff(np.degrees(np.unwrap(np.radians(s[:, 2])))))
    straight = math.hypot(w.goal_m[0] - s[0, 0], w.goal_m[1] - s[0, 1])
    return {
        "success": outcome == "goal",
        "outcome": outcome,
        "length_m": round(length, 3),
        "straight_line_m": round(straight, 3),
        "time_s_at_speed": round(length / vehicle.speed_mps(cfg["vehicle"]), 2),
        "heading_change_deg": round(float(dpsi.sum()), 1),
        "min_rho_true": round(float(rho_true.min()), 4) if len(rho_true) else None,
        "length_rho_true_lt_1_m": round(float(ds[rho_true < 1.0].sum()), 3),
        "length_rho_true_lt_tau_safe_m": round(float(ds[rho_true < tau].sum()), 3),
        "exploit_length_m": round(float(ds[(rho_worst < tau) & (rho_true >= tau)].sum()), 3),
        # Risk exposure: integral of phi(rho_true) ds, the risk term of the edge cost without w, on
        # the ground truth. 0 when every metre has rho >= tau_safe; 1 m per metre at rho <= tau_min.
        "risk_exposure_m": round(float((ds * cf.phi(rho_true)).sum()), 3),
        "min_radius_driven_m": round(float(1.0 / kap.max()), 3) if len(kap) and kap.max() > 1e-9 else None,
        "max_lateral_accel_mps2": round(float(a_lat.max()), 3) if len(a_lat) else None,
        "length_tighter_than_model_m": round(float(ds[tight].sum()), 3),
        "length_tighter_than_1a_m": round(tighter["kinematic"], 3),
        "length_tighter_than_1b_m": round(tighter["steady_state"], 3),
        "length_slide_m": round(float(ds[slides].sum()), 3),
        "length_rollover_m": round(float(ds[rolls].sum()), 3),
        "replans": len(plans),
        "plan_time_mean_s": round(float(np.mean(times)), 3) if times else None,
        "plan_time_p95_s": round(float(np.percentile(times, 95)), 3) if times else None,
        "plan_time_total_s": round(float(np.sum(times)), 2),
        "expansions_mean": round(float(np.mean(exps)), 1) if exps else None,
        "expansions_max": int(max(exps)) if exps else None,
        "dead_ends_rejected": int(sum(p["stats"].get("rejected", 0) for p in plans)),
    }


def realtime(plans, committed_m, speed_mps) -> dict[str, Any]:
    """Each plan after the first is made while the vehicle drives the primitive the previous plan
    committed to, so it has that primitive's driving time at the vehicle speed. Committed plans
    (no search) take no time."""
    times = [p["stats"]["time_s"] for p in plans]
    budget = [m / speed_mps for m in committed_m]
    ratio = [t / b for t, b in zip(times[1:], budget) if b > 0]
    return {"plan_time_max_s": round(max(times), 3) if times else None,
            "plans_over_drive_time": int(sum(r > 1.0 for r in ratio)),
            "plan_over_drive_ratio_max": round(max(ratio), 3) if ratio else None}


def shadow_plans(world0: World, record: dict[str, Any]) -> list[dict[str, Any]]:
    """For each replan of `record`, the plan world0 (the lambda = 0 settings) would make from
    the same start node. Drawn next to the real plan, it shows where risk changed the choice."""
    out = []
    pc = world0.cfg["planner"]
    trapped: set = set()
    trapped_fwd: set = set() if pc["allow_reverse"] else trapped
    for p in record["plans"]:
        start = tuple(p["start"])
        r = plan(world0.motion, world0.cf, world0.h2d, start, world0.goal_ij, pc, trace=False,
                 trapped=trapped, trapped_fwd=trapped_fwd)
        rec = plan_record(world0.motion, r, p["step"], start)
        if r.status not in ("goal", "frontier"):
            i, j, k = start
            rec["note"] = ("no lambda = 0 plan from here: the vehicle is on cells lambda = 0 forbids"
                           if not world0.cf.node_ok(i, j, world0.motion.psi[k]) else "no lambda = 0 plan from here")
        out.append(rec)
    return out
