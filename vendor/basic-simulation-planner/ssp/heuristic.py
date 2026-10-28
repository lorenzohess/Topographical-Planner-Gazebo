"""Heuristic: h = max(h_2D, Euclidean distance to the goal), both lower bounds on edge cost.

h_2D is a Dijkstra cost-to-go from the goal over the whole map on an 8-connected grid,
computed once per (map, cost settings, goal) since the map is static. To stay a lower bound:
  - each cell uses its most permissive heading (CostField.multiplier_lower_bound);
  - a grid edge costs length * min(multiplier of its two cells);
  - the result is divided by 1.0824, the largest ratio of an 8-connected path to the
    straight line it approximates (at 22.5 deg), so grid detours never overestimate.
Nav2 uses an obstacle heuristic in the same spirit (ObstacleHeuristic) without the last step.
"""

from __future__ import annotations

import math

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra

from .costfield import CostField

# max over angles of (octile length / Euclidean length) = (sqrt(2) - 1) sin a + cos a, maximised at a = 22.5 deg
OCTILE_OVER_EUCLID = (math.sqrt(2) - 1) * math.sin(math.radians(22.5)) + math.cos(math.radians(22.5))


def cost_to_go(cf: CostField, goal_ij: tuple[int, int]) -> np.ndarray:
    """(rows, cols) array of h_2D in metres-equivalent; inf where the goal is unreachable."""
    mult, blocked = cf.multiplier_lower_bound()
    rows, cols = mult.shape
    ids = np.arange(rows * cols).reshape(rows, cols)
    src, dst, wts = [], [], []
    for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
        r0, r1 = 0, rows - dr
        c0, c1 = max(0, -dc), cols - max(0, dc)
        a = (slice(r0, r1), slice(c0, c1))
        b = (slice(r0 + dr, r1 + dr), slice(c0 + dc, c1 + dc))
        ok = ~blocked[a] & ~blocked[b]
        length = cf.cell_m * math.hypot(dr, dc)
        src.append(ids[a][ok])
        dst.append(ids[b][ok])
        wts.append(length * np.minimum(mult[a], mult[b])[ok])
    graph = coo_matrix((np.concatenate(wts), (np.concatenate(src), np.concatenate(dst))),
                       shape=(rows * cols, rows * cols)).tocsr()
    gi, gj = goal_ij
    dist = dijkstra(graph, directed=False, indices=int(ids[gj, gi]))
    return (dist / OCTILE_OVER_EUCLID).reshape(rows, cols)
