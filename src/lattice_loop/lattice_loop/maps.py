"""Planner settings, the PRMM and the friction map, shared by the perception stub, the planner
and the run monitor. No ROS here.

Settings are ssp's (vendor/basic-simulation-planner/config/*.toml and the scenario file) with the
loop's overrides (BRIEF.md "Planner settings"). One friction value feeds the scenario's
friction.default_mu and lattice.design_mu, as it feeds Gazebo's ground.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

from .vendor import add_paths

ROOT = add_paths()

from ssp import config as ssp_config  # noqa: E402
from ssp.friction import FrictionMap  # noqa: E402

LOOP_OVERRIDES = {
    "costfield.map_source": "heading",
    "planner.allow_reverse": True,
    "planner.window_m": 20.0,
    "costfield.geometric_model": "steady_state",
    "costfield.dynamic_check": True,
}


def load_config(scenario: str, mu: float, overrides: dict[str, Any] | None = None) -> dict[str, Any]:
    ov = {**LOOP_OVERRIDES, "scenario.friction.default_mu": float(mu), "lattice.design_mu": float(mu)}
    ov.update(overrides or {})
    return ssp_config.load(scenario, ov)


def load_prmm(cfg: dict[str, Any]):
    """The scenario's PRMM, from vendor/prmm/<dataset> (setup.sh's PRMM_DATA_DIR layout)."""
    import prmmlib
    m = cfg["scenario"]["map"]
    if m["kind"] != "prmm":
        raise ValueError("the loop runs on PRMM scenarios only")
    return prmmlib.load_prmm(ROOT / "vendor" / "prmm" / m["dataset"])


def friction_map(cfg: dict[str, Any], prmm) -> FrictionMap:
    return FrictionMap.from_spec(cfg["scenario"].get("friction", {}), prmm.shape, prmm.meta.cell_m)


@dataclass
class LocalMap:
    """A crop of the PRMM and friction grids: cell (r, c) of the crop is PRMM cell
    (origin_row + r, origin_col + c)."""
    stamp: float
    cell_m: float
    origin_col: int
    origin_row: int
    headings: np.ndarray       # (n,) psi, deg
    rho_lg: np.ndarray         # (n, rows, cols) float32
    rho_lr: np.ndarray
    mu: np.ndarray             # (rows, cols) float32

    @property
    def shape(self) -> tuple[int, int]:
        return self.mu.shape


class MapSource:
    """Ground-truth layers of the whole map, ready to crop."""

    def __init__(self, prmm, friction: FrictionMap):
        self.cell_m = prmm.meta.cell_m
        self.headings = np.array(prmm.headings, dtype=np.float32)
        self.LG = np.stack([prmm.rho_lg(h) for h in prmm.headings]).astype(np.float32)
        self.LR = np.stack([prmm.rho_lr(h) for h in prmm.headings]).astype(np.float32)
        self.mu = friction.mu.astype(np.float32)
        self.rows, self.cols = self.mu.shape

    def crop(self, x: float, y: float, half_m: float, stamp: float = 0.0) -> LocalMap:
        """Square of half-size half_m around (x, y), clipped to the map."""
        half = int(np.ceil(half_m / self.cell_m))
        c, r = int(round(x / self.cell_m)), int(round(y / self.cell_m))
        c0, c1 = max(0, c - half), min(self.cols, c + half + 1)
        r0, r1 = max(0, r - half), min(self.rows, r + half + 1)
        if c0 >= c1 or r0 >= r1:
            empty = np.zeros((len(self.headings), 0, 0), np.float32)
            return LocalMap(stamp, self.cell_m, c0, r0, self.headings, empty, empty, empty[0])
        return LocalMap(stamp, self.cell_m, c0, r0, self.headings,
                        np.ascontiguousarray(self.LG[:, r0:r1, c0:c1]),
                        np.ascontiguousarray(self.LR[:, r0:r1, c0:c1]),
                        np.ascontiguousarray(self.mu[r0:r1, c0:c1]))


def yaw_to_psi(yaw_rad):
    """ROS yaw (0 = +x, counter-clockwise, rad) -> PRMM heading (0 = +y, clockwise, deg)."""
    return np.mod(90.0 - np.degrees(yaw_rad), 360.0)


def psi_to_yaw(psi_deg):
    return np.radians(90.0 - np.asarray(psi_deg, dtype=float))
