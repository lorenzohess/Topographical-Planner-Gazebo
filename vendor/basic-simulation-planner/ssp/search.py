"""Lattice A* (behaviour ported from Nav2 smac_planner NodeLattice; plan.md 6).

Successors of (i, j, k) are the primitives keyed by bin k; the child is
(i + di, j + dj, end bin). Edge cost comes from CostField.evaluate, then Nav2's turn penalties:
  arc primitive                       x non_straight_penalty
  arc turning against the parent arc  + change_penalty (added to the multiplier)
  reverse primitive                   x reverse_penalty (applied last)
Difference from Nav2: Nav2 compares left_turn flags even when the parent is a straight
(whose flag defaults to "left"), which charges right turns after straights but not left
turns. Here the change penalty applies only between two arcs.

Reverse (allow_reverse), as in Nav2 node_lattice.cpp: from bin k, also apply the primitives of
the opposite bin k + N/2, driven backwards. The geometry is that primitive's; the vehicle faces
the other way, so the child's bin is the primitive's end bin + N/2. PRMM data is psi mod 180, so
rho along a reverse primitive equals rho along the same line driven forwards.

Local window: when the goal cell lies outside the square window around the start, nodes outside
the window are terminal. When one is popped (lowest g + h), the search returns the path to it:
the best exit toward the goal. When the goal cell lies inside the window, only goal nodes (within
tolerance) are terminal, and the search may leave the window to reach the goal: near the goal a
turn at the minimum radius can need more room than a small window has.

Dead-end check (escape_check_m > 0): reaching the window edge says nothing about what lies
beyond it, and h_2D ignores heading and turning radius, so the best exit can be a node the
vehicle can reach but not leave going forward (a pocket it cannot turn around in). Before a
window-edge node is accepted as the local goal, a search from it over forward edges only must get
escape_check_m away from it, or reach the goal. If that search runs out of nodes instead, the node
and everything it reached form a closed pocket for forward driving, all added to `trapped_fwd`:
the node is not a stop, and the search continues to the next-best exit. Membership is exact, not
a guess (the pocket was fully explored), so the simulation keeps it for the later plans of a run.

Forward only, also when reverse is allowed: an exit the vehicle could only back out of is a poor
local goal. The next plan, whose window then covers the pocket, backs out, and the plan after it,
from the same node as before, drives in again. Without reverse, a forward pocket is a true trap:
`trapped_fwd` is then the same set as `trapped`, and its nodes are never expanded. With reverse,
the vehicle can back out of such a pocket, so its nodes are only refused as window exits.
"""

from __future__ import annotations

import heapq
import math
import time
from dataclasses import dataclass, field
from typing import Any

import numpy as np

from .costfield import CostField
from .lattice import MotionTable, Prim

Node = tuple[int, int, int]


@dataclass
class PlanResult:
    status: str                              # goal | frontier | no_path | expansion_cap | time_cap
    nodes: list[Node]                        # start ... terminal
    prims: list[Prim]                        # prims[n] leads from nodes[n] to nodes[n + 1]
    reverse: list[bool]                      # reverse[n]: prims[n] is driven backwards
    g: list[float]                           # cost-to-come at each node
    expansions: list[list[float]] = field(default_factory=list)  # [i, j, k, g, h, pi, pj, pk, prim_id, reverse]
    stats: dict[str, Any] = field(default_factory=dict)
    rejected: list[Node] = field(default_factory=list)   # window-edge nodes rejected as dead ends


def successors(motion: MotionTable, cf: CostField, node: Node, allow_rev: bool):
    """Valid edges out of node: (child, primitive, reverse, raw cost)."""
    i, j, k = node
    half_turn = motion.N // 2
    options = [(motion.bins[k], False)]
    if allow_rev:
        options.append((motion.rev_bins[(k + half_turn) % motion.N], True))
    for batch, rev in options:
        valid, cost = cf.evaluate(i, j, batch)
        for n, prim in enumerate(batch.prims):
            if valid[n]:
                end_bin = (prim.ek + half_turn) % motion.N if rev else prim.ek
                yield (i + prim.di, j + prim.dj, end_bin), prim, rev, float(cost[n])


def escapes(motion: MotionTable, cf: CostField, node: Node, reach_m: float, allow_rev: bool,
            goal_ij: tuple[int, int], tol: float, trapped: set[Node], max_nodes: int) -> bool:
    """True if the vehicle can get more than reach_m (Chebyshev) from node, or reach the goal.
    A node already in `trapped` is answered from it.
    Explores outward first (farthest node next), so open ground answers in a few expansions.
    False only when every node reachable from node has been explored: they all go into `trapped`.
    Past max_nodes the answer is unknown, and the node is given the benefit of the doubt."""
    if node in trapped:
        return False
    si, sj, _ = node
    gi, gj = goal_ij
    half = reach_m / motion.res
    seen = {node}
    heap = [(0.0, 0, node)]
    counter = 1
    while heap:
        _, _, (i, j, k) = heapq.heappop(heap)
        if max(abs(i - si), abs(j - sj)) > half or math.hypot(i - gi, j - gj) <= tol or len(seen) > max_nodes:
            return True
        for child, _, _, _ in successors(motion, cf, (i, j, k), allow_rev):
            if child in seen or child in trapped:
                continue
            seen.add(child)
            heapq.heappush(heap, (-max(abs(child[0] - si), abs(child[1] - sj)), counter, child))
            counter += 1
    trapped.update(seen)
    return False


def plan(motion: MotionTable, cf: CostField, h2d: np.ndarray, start: Node,
         goal_ij: tuple[int, int], pc: dict[str, Any], trace: bool = True,
         trapped: set[Node] | None = None, trapped_fwd: set[Node] | None = None,
         escape_cf: CostField | None = None) -> PlanResult:
    """trapped: nodes proven to have no way out with the allowed moves; never expanded.
    trapped_fwd: nodes proven to have no way out driving forward; refused as window exits, and
    grown here. Without reverse the two are one set. Both are valid for one map and cost field,
    and the first also for one allow_reverse setting (see the module docstring).
    escape_cf: cost field for the dead-end check (default cf). The loop searches on a cropped
    map but checks dead ends on the whole map, as prior knowledge."""
    t0 = time.perf_counter()
    res = motion.res
    si, sj, sk = start
    gi, gj = goal_ij
    half = pc["window_m"] / 2.0 / res
    tol = pc["goal_tolerance_m"] / res
    nsp, cp = pc["non_straight_penalty"], pc["change_penalty"]
    allow_rev, rev_pen = pc["allow_reverse"], pc["reverse_penalty"]
    reach = pc.get("escape_check_m", 0.0)
    goal_in_window = abs(gi - si) <= half and abs(gj - sj) <= half
    trapped = set() if trapped is None else trapped
    if not allow_rev:
        trapped_fwd = trapped
    elif trapped_fwd is None:
        trapped_fwd = set()
    rejected: list[Node] = []
    n_checks, t_checks = 0, 0.0

    def heuristic(i, j):
        if not (0 <= j < h2d.shape[0] and 0 <= i < h2d.shape[1]):
            return math.inf
        return max(float(h2d[j, i]), math.hypot(i - gi, j - gj) * res)

    g: dict[Node, float] = {start: 0.0}
    parent: dict[Node, tuple[Node | None, Prim | None, bool]] = {start: (None, None, False)}
    closed: set[Node] = set()
    openq = [(heuristic(si, sj), 0, start)]
    counter = 1
    expansions: list[list[float]] = []
    status = "no_path"
    terminal: Node | None = None

    while openq:
        f, _, node = heapq.heappop(openq)
        if node in closed:
            continue
        closed.add(node)
        i, j, k = node
        gn = g[node]
        if trace:
            pn, pp, prev = parent[node]
            expansions.append([i, j, k, round(gn, 4), round(f - gn, 4),
                               *(pn if pn else (-1, -1, -1)), pp.id if pp else -1, int(prev)])
        if math.hypot(i - gi, j - gj) <= tol:
            status, terminal = "goal", node
            break
        if not goal_in_window and node != start and (abs(i - si) > half or abs(j - sj) > half):
            ok = True
            if reach > 0:
                tc = time.perf_counter()
                ok = escapes(motion, escape_cf or cf, node, reach, False, goal_ij, tol, trapped_fwd,
                             pc["escape_check_max_nodes"])
                n_checks, t_checks = n_checks + 1, t_checks + time.perf_counter() - tc
            if ok:
                status, terminal = "frontier", node
                break
            # Dead end: not a stop. It is expanded like any node. Without reverse every successor is in
            # its pocket, now in `trapped`, so none is kept; with reverse its reverse successors are kept.
            rejected.append(node)
        if len(closed) >= pc["max_expansions"]:
            status = "expansion_cap"
            break
        if time.perf_counter() - t0 > pc["max_planning_time_s"]:
            status = "time_cap"
            break

        par_prim = parent[node][1]
        for child, prim, rev, c in successors(motion, cf, node, allow_rev):
            if child in closed or child in trapped:
                continue
            if prim.is_arc:
                turn_back = par_prim is not None and par_prim.is_arc and par_prim.left_turn != prim.left_turn
                c *= nsp + (cp if turn_back else 0.0)
            if rev:
                c *= rev_pen
            ng = gn + c
            if ng < g.get(child, math.inf):
                hc = heuristic(child[0], child[1])
                if math.isinf(hc):
                    continue
                g[child] = ng
                parent[child] = (node, prim, rev)
                heapq.heappush(openq, (ng + hc, counter, child))
                counter += 1

    stats = {"time_s": time.perf_counter() - t0, "expansions": len(closed), "generated": counter,
             "escape_checks": n_checks, "escape_time_s": t_checks, "rejected": len(rejected)}
    if terminal is None:
        return PlanResult(status, [start], [], [], [0.0], expansions, stats, rejected)
    nodes, prims, revs = [terminal], [], []
    while parent[nodes[-1]][0] is not None:
        pn, pp, rv = parent[nodes[-1]]
        prims.append(pp)
        revs.append(rv)
        nodes.append(pn)
    nodes.reverse()
    prims.reverse()
    revs.reverse()
    return PlanResult(status, nodes, prims, revs, [g[n] for n in nodes], expansions, stats, rejected)
