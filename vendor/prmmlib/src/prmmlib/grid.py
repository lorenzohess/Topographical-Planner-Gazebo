"""Index geometry, shared by the PRMM and its source terrain.

Both products index identically, so the convention lives in one place:

    array[row = y_m / cell_m, col = x_m / cell_m]

Row is **y**, column is **x**, and there is no half-cell offset -- cell (0, 0) is
centred at world (0.0, 0.0) exactly. A 1000-cell axis at 0.1 m therefore spans
99.9 m between centre of first and centre of last, not 100.0 m, which is what
params.json: terrain_size_m reports. Renderers need origin='lower'.

See prmm-format.md 3.4 and terrain-source.md 2.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Grid:
    shape: tuple[int, int]  # (rows, cols) == (y, x)
    cell_m: float

    @property
    def rows(self) -> int:
        return self.shape[0]

    @property
    def cols(self) -> int:
        return self.shape[1]

    def world_to_index(self, x_m, y_m):
        """Metres -> (row, col). Scalars in, scalars out; arrays in, arrays out.

        index = metres / cell_m, rounded. np.rint is round-half-to-even, which
        matches Python's round() as used in prmm-format.md 3.4.
        """
        row = np.rint(np.divide(y_m, self.cell_m)).astype(np.int64)
        col = np.rint(np.divide(x_m, self.cell_m)).astype(np.int64)
        if row.ndim == 0 and col.ndim == 0:
            return int(row), int(col)
        return row, col

    def index_to_world(self, row, col):
        """(row, col) -> (x_m, y_m) at the cell **centre**."""
        x = np.multiply(col, self.cell_m)
        y = np.multiply(row, self.cell_m)
        if np.ndim(x) == 0 and np.ndim(y) == 0:
            return float(x), float(y)
        return x, y

    def in_bounds(self, row, col):
        r = np.asarray(row)
        c = np.asarray(col)
        ok = (r >= 0) & (r < self.rows) & (c >= 0) & (c < self.cols)
        return bool(ok) if ok.ndim == 0 else ok

    def extent_centres(self) -> tuple[float, float, float, float]:
        """(x0, x1, y0, y1) spanning cell *centres*. 0 .. 99.9 on terrain_0100."""
        return (
            0.0,
            (self.cols - 1) * self.cell_m,
            0.0,
            (self.rows - 1) * self.cell_m,
        )

    def extent_edges(self) -> tuple[float, float, float, float]:
        """(x0, x1, y0, y1) spanning pixel *edges*. -0.05 .. 99.95 on terrain_0100.

        This is the one an image renderer wants. Using extent_centres for a
        rendered image puts every cell half a cell off, because a pixel is drawn
        as an area while a centre is a point.
        """
        half = self.cell_m / 2.0
        return (
            -half,
            (self.cols - 0.5) * self.cell_m,
            -half,
            (self.rows - 0.5) * self.cell_m,
        )
