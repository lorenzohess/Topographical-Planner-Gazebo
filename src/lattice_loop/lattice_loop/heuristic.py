"""Coarse cost-to-go for large maps: ssp's h_2D on blocks of k x k cells.

ssp's cost_to_go runs Dijkstra over every PRMM cell (level7_c400, 4001 x 4001: 21.6 s and 6 GB
on 2026-11-18). Here each block of k x k cells is one node:
  - its multiplier is the smallest (1 + w phi(rho)) of its passable cells (rho at the most
    permissive heading, as ssp's CostField.multiplier_lower_bound);
  - it is blocked only when all its cells are blocked. With the tilt check, a cell is also blocked
    where the vehicle slides at rest at every heading (tilt.static_blocked);
then ssp's cost_to_go runs on the block grid (cell size k * cell_m). A fine cell reads the value of
its block minus `slack` = sqrt(2) * k * cell_m: the start cell and the goal cell can each be half a
block diagonal from their block centres. The search uses max(h_2D, Euclidean distance), so near
the goal the Euclidean bound takes over. The result is a lower bound of the multiplier and of the
block-centre distances; the slack covers the distance between the cells and the block centres at
multiplier 1, so it is close to, but not a proof of, a lower bound of the cost.

k = 1 gives ssp's cost_to_go unchanged.
"""

from __future__ import annotations

import math
from types import SimpleNamespace

import numpy as np

from . import tilt
from .vendor import add_paths

add_paths()
from ssp.heuristic import cost_to_go  # noqa: E402


class BlockHeuristic:
    """h_2D on the fine grid, read from the block grid: h[j, i] and .shape, as ssp's search uses it."""

    def __init__(self, blocks: np.ndarray, k: int, slack: float, shape: tuple[int, int]):
        self.blocks, self.k, self.slack, self.shape = blocks, k, slack, shape

    def __getitem__(self, ji):
        j, i = ji
        v = self.blocks[j // self.k, i // self.k] - self.slack
        return v if v > 0.0 else 0.0


def coarse_cost_to_go(cf, goal_ij: tuple[int, int], cell_m: float):
    """h_2D from goal_ij (columns, rows) on blocks of about cell_m; cf is ssp's CostField."""
    k = max(1, int(round(cell_m / cf.cell_m)))
    if k == 1:
        return cost_to_go(cf, goal_ij)
    rho = cf.worst if cf.source == "worst" else cf.best_ub
    rows, cols = rho.shape
    R, C = -(-rows // k), -(-cols // k)
    mult = np.empty((R, C), np.float64)
    tilt_on = getattr(cf, "tilt", None) is not None
    chunk = 10 * k                                  # rows of the tilt blocking at a time (it reads a2 around)
    for b in range(R):                              # one band of k rows at a time (rho can be a memmap)
        band = np.asarray(rho[b * k:(b + 1) * k], dtype=np.float64)
        m = 1.0 + cf.w * cf.phi(band)
        m[~(band >= cf.tau_lethal)] = np.inf           # NaN is lethal
        if tilt_on:
            if b % 10 == 0:
                tb = tilt.heuristic_blocked(cf, b * k, b * k + chunk)
            o = (b % 10) * k
            m[tb[o:o + m.shape[0]]] = np.inf
        pad = np.full((k, C * k), np.inf)
        pad[:m.shape[0], :cols] = m
        mult[b] = pad.reshape(k, C, k).min(axis=(0, 2))
    blocked = np.isinf(mult)
    coarse = SimpleNamespace(cell_m=k * cf.cell_m,
                             multiplier_lower_bound=lambda: (np.where(blocked, 1.0, mult), blocked))
    gi, gj = goal_ij
    h = cost_to_go(coarse, (gi // k, gj // k))
    return BlockHeuristic(h, k, math.sqrt(2.0) * k * cf.cell_m, (rows, cols))
