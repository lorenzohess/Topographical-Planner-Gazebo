"""Per-cell friction coefficient on the PRMM grid.

Friction varies by terrain patch (soil here, gravel there), not cell by cell, so it is defined
as a default plus patches in the scenario file and rasterised onto the same grid as the PRMM
(array[row = y / cell_m, col = x / cell_m], no half-cell offset). That keeps it overlayable on
any PRMM layer. Patches are painted in order; later patches win.

Use: an arc of curvature kappa at speed v is allowed in a cell only if v^2 kappa <= mu g.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
from matplotlib.path import Path as MplPath


class FrictionMap:
    def __init__(self, mu: np.ndarray, cell_m: float, spec: dict[str, Any]):
        self.mu = mu.astype(np.float32)
        self.cell_m = cell_m
        self.spec = spec

    @classmethod
    def from_spec(cls, spec: dict[str, Any], shape: tuple[int, int], cell_m: float) -> "FrictionMap":
        rows, cols = shape
        mu = np.full(shape, spec.get("default_mu", 0.7), np.float32)
        yy, xx = np.mgrid[0:rows, 0:cols].astype(np.float32) * cell_m
        for patch in spec.get("patch", []):
            shape_kind = patch.get("shape", "rect")
            if shape_kind == "rect":
                (x0, x1), (y0, y1) = patch["x_m"], patch["y_m"]
                mask = (xx >= x0) & (xx <= x1) & (yy >= y0) & (yy <= y1)
            elif shape_kind == "circle":
                cx, cy = patch["center_m"]
                mask = (xx - cx) ** 2 + (yy - cy) ** 2 <= patch["radius_m"] ** 2
            elif shape_kind == "polygon":
                poly = MplPath(np.asarray(patch["points_m"], dtype=float))
                mask = poly.contains_points(np.c_[xx.ravel(), yy.ravel()]).reshape(shape)
            else:
                raise ValueError(f"unknown friction patch shape {shape_kind!r}")
            mu[mask] = patch["mu"]
        return cls(mu, cell_m, spec)

    def save_png(self, path: Path) -> None:
        from .render import friction_png
        path.write_bytes(friction_png(self))
