"""Loading the source terrain -- the second door.

prmmlib.prmm covers the derived product. This covers Simran's source directories,
which a viewer or an analysis needs and the PRMM format deliberately does not
carry: heightmap, rocks, slopes, and her own passability masks.

Keep them separate in code. A PRMM is derived, vehicle-dependent, and regenerated
whenever the vehicle changes -- and t_b is still a placeholder, so it will be.
Terrain is source: vehicle-independent, authored once, never recomputed by us.
Copying source into the derived artifact would duplicate an unchanged 4 MB
heightmap on every re-run and create a second copy of ground truth that can
drift. One copy of ground truth, always.

Arrays are mmapped. A terrain directory is ~30 arrays at 4 MB each and the viewer
touches two of them.

Reference: terrain-source.md. Never write to simran-data/ -- it is Simran's, it
is ground truth, and it is the one copy.
"""

from __future__ import annotations

import csv
import json
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path
from typing import Any, Mapping

import numpy as np
from numpy.typing import NDArray

from .errors import MalformedDataset, UnknownHeading
from .grid import Grid

BUMP_EPS = 1e-6
"""Height difference above which a cell counts as rock."""


@dataclass(frozen=True)
class Rock:
    """One row of rocks.csv.

    Worth reading for per-rock attributes the raster cannot give you -- chiefly
    yaw_rad, since the rocks are elongated and that is where the heading
    dependence comes from. A viewer drawing outlines has to honour it; circles
    would erase the anisotropy an overlay exists to explain.
    """

    rock_index: int
    x_m: float
    y_m: float
    yaw_rad: float
    scale: float
    radius_m: float
    """Mesh *bounding* radius, not footprint. See Terrain.bump_mask."""
    height_m: float


class Terrain:
    def __init__(self, directory: Path, params: Mapping[str, Any], grid: Grid):
        self.source = directory
        self.params = params
        self.grid = grid
        self._cache: dict[str, NDArray] = {}

    @property
    def shape(self) -> tuple[int, int]:
        return self.grid.shape

    @property
    def headings(self) -> tuple[int, ...]:
        return tuple(int(h) for h in self.params.get("headings_deg", ()))

    def __repr__(self) -> str:
        return (
            f"<Terrain {self.source.name} {self.shape[0]}x{self.shape[1]} "
            f"headings={self.headings}>"
        )

    def _load(self, name: str) -> NDArray:
        arr = self._cache.get(name)
        if arr is None:
            path = self.source / name
            if not path.exists():
                raise MalformedDataset(f"{path.name} is missing from {self.source}")
            arr = np.load(path, mmap_mode="r")
            self._cache[name] = arr
        return arr

    def _at(self, stem: str, psi: int) -> NDArray:
        psi = int(psi)
        if self.headings and psi not in self.headings:
            raise UnknownHeading(
                f"heading {psi} is not in this terrain; have {self.headings}"
            )
        return self._load(f"{stem}_h{psi:03d}.npy")

    # -- surface ------------------------------------------------------------

    @property
    def heightmap(self) -> NDArray:
        """Elevation, metres. 0.0000 - 1.6388 on terrain_0100."""
        return self._load("heightmap.npy")

    @property
    def heightmap_base(self) -> NDArray:
        """The same surface with rocks removed."""
        return self._load("heightmap_base.npy")

    def bump_mask(self, eps: float = BUMP_EPS) -> NDArray:
        """The rock footprint, as actually rasterized into the surface.

        Exact, oriented, per-cell. Its maximum equals params.json:
        rock_bump_max_m to the digit and 99.8% of its cells fall inside the
        rocks.csv circles, so the identification is not in doubt. 5.66% of
        terrain_0100.

        This is the only rock footprint prmmlib offers, on purpose. Rasterizing
        rocks.csv into circles of radius_m covers 52.5% of terrain_0100 -- a 9x
        overstatement, because radius_m is a mesh bounding radius and the meshes
        are largely buried. Any statistic conditioned on the circle footprint is
        close to chance: "97% of failures fall inside it" is 1.85x lift over a
        footprint spanning half the map, where the bump footprint gives 36.4%
        against 5.66%, a 6.4x lift. terrain-source.md 3.1.
        """
        key = f"__bump@{eps!r}"
        mask = self._cache.get(key)
        if mask is None:
            mask = np.asarray(self.heightmap - self.heightmap_base) > eps
            mask.flags.writeable = False
            self._cache[key] = mask
        return mask

    @cached_property
    def rocks(self) -> tuple[Rock, ...]:
        path = self.source / "rocks.csv"
        if not path.exists():
            raise MalformedDataset(f"rocks.csv is missing from {self.source}")
        with path.open(newline="") as f:
            return tuple(
                Rock(
                    rock_index=int(float(q["rock_index"])),
                    x_m=float(q["x_m"]),
                    y_m=float(q["y_m"]),
                    yaw_rad=float(q["yaw_rad"]),
                    scale=float(q["scale"]),
                    radius_m=float(q["radius_m"]),
                    height_m=float(q["height_m"]),
                )
                for q in csv.DictReader(f)
            )

    # -- per-heading --------------------------------------------------------

    def R_long(self, psi: int) -> NDArray:
        """Terrain passability radius, longitudinal, metres. Clipped at 5.0.

        The PRMM's numerator. A consumer holding a PRMM does not need this again.
        """
        return self._at("R_long", psi)

    def R_lat(self, psi: int) -> NDArray:
        return self._at("R_lat", psi)

    def slope_long(self, psi: int) -> NDArray:
        """Slope along heading, degrees. p50 2.49, p95 18.49, max 84.83."""
        return self._at("slope_long", psi)

    def slope_lat(self, psi: int) -> NDArray:
        return self._at("slope_lat", psi)

    def shipped_passability(self, psi: int) -> NDArray:
        """Simran's binary mask, as bool. Stored as float32 0.0/1.0.

        Her separate product, and *not* reproducible from the R_* arrays by any
        threshold -- see notes.md. Do not treat agreement with it as validation.
        """
        return np.asarray(self._at("passability", psi)) > 0.5

    @property
    def valid_mask(self) -> NDArray:
        """All-true on terrain_0100, so it carries no information there.

        Deliberately absent from the PRMM format. A terrain shipping a
        non-trivial one is a format change to discuss, not to improvise.
        """
        return np.asarray(self._load("valid_mask.npy")) > 0.5


def load_terrain(directory: str | Path) -> Terrain:
    d = Path(directory)
    if not d.is_dir():
        raise MalformedDataset(f"not a directory: {d}")

    params_path = d / "params.json"
    if not params_path.exists():
        raise MalformedDataset(f"params.json is missing from {d}")
    params = json.loads(params_path.read_text())

    hm = d / "heightmap.npy"
    if not hm.exists():
        raise MalformedDataset(f"heightmap.npy is missing from {d}")
    shape = np.load(hm, mmap_mode="r").shape
    if len(shape) != 2:
        raise MalformedDataset(f"heightmap is {len(shape)}-D, expected 2-D")

    cell_m = params.get("scale_map")
    if cell_m is None:
        raise MalformedDataset("params.json has no scale_map")

    return Terrain(d, params, Grid(shape=shape, cell_m=float(cell_m)))
