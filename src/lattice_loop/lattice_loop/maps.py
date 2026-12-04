"""Planner settings, the PRMM and the friction map, shared by the perception stub, the planner
and the run monitor. No ROS here.

Data roots (DATA_ROOTS): vendor/, level7_crops_2026-11-12/ and each folder in maps/. Each root can
have prmm/<dataset>/, terrain/<name>/ and scenarios/*.toml (vendor/'s scenarios are ssp's,
vendor/basic-simulation-planner/config/scenarios/). The first root that has a name wins.

The PRMM is read through a memory-mapped cache (cache/prmm/<dataset>/: LG.npy, LR.npy, worst.npy,
best_ub.npy, float32, uncompressed), written on first use from the dataset's .npz. All processes
and parallel runs share its pages, so no process holds its own copy of the map.

Settings are ssp's (vendor/basic-simulation-planner/config/*.toml and the scenario file) with the
loop's overrides (docs/configuration.md, "Configuration of ssp"). One friction value feeds the scenario's
friction.default_mu and lattice.design_mu, as it feeds Gazebo's ground.
"""

from __future__ import annotations

import fcntl
import json
import os
import tomllib
from dataclasses import dataclass
from pathlib import Path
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
    # PRMM heading index h = yaw: h = 0 along +x (larger column), counterclockwise (decided 2026-11-18).
    "costfield.prmm_heading": "ccw_from_x",
    # One set of vehicle values for every check (decided 2026-11-19): those of the Gazebo box vehicle
    # (mrzr_box.urdf.xacro, all links), not ssp's placeholders (Wong's front-engine car). The MRZR
    # has its engine at the rear, as this layout. docs/configuration.md, "Vehicle values".
    "vehicle.mass_kg": 1242.0,
    "vehicle.cg_height_m": 0.6139,
    "vehicle.cg_to_front_axle_m": 1.1069,
}

# The tilt check (tilt.py, docs/planner.md "Tilt check"). A section of the loop, not of ssp.
TILT_DEFAULTS = {
    "enabled": False,
    "m_min": 1.0,             # the physical limit of the rigid model
    "m_safe": 1.5,            # no tilt cost at or above it
    "risk_lambda": 0.5,       # m_lethal = m_safe - risk_lambda (m_safe - m_min), as tau_lethal for rho
    "r_fit_m": 1.0,           # radius of the plane fit of the slope layer
    "start_exempt_m": 0.5,    # at a search start on a lethal pose, CG cells this close are not checked
    "risk_weight": None,      # w of the tilt cost; None: costfield.risk_weight
}


DATA_ROOTS: list[Path] = [ROOT / "vendor", ROOT / "level7_crops_2026-11-12",
                          *sorted(p for p in (ROOT / "maps").glob("*") if p.is_dir())]
PRMM_CACHE = ROOT / "cache" / "prmm"
_CACHE_VERSION = 1


def _scenario_dirs() -> list[Path]:
    return [ssp_config.CONFIG / "scenarios"] + [r / "scenarios" for r in DATA_ROOTS[1:]]


def scenario_path(scenario: str) -> Path:
    for d in _scenario_dirs():
        f = d / f"{scenario}.toml"
        if f.is_file():
            return f
    have = sorted(f.stem for d in _scenario_dirs() for f in d.glob("*.toml"))
    raise ValueError(f"unknown scenario {scenario!r}; have {have}")


def _data_dir(kind: str, name: str) -> Path | None:
    for r in DATA_ROOTS:
        if (r / kind / name).is_dir():
            return r / kind / name
    return None


def prmm_dir(dataset: str) -> Path:
    d = _data_dir("prmm", dataset)
    if d is None:
        raise FileNotFoundError(f"no PRMM dataset {dataset!r} in {[str(r / 'prmm') for r in DATA_ROOTS]}")
    return d


def gz_terrain_dir(dataset: str) -> Path:
    """Terrain of the Gazebo world: terrain/<dataset>_gz (a coarser grid) if it exists, else terrain/<dataset>."""
    d = _data_dir("terrain", f"{dataset}_gz") or _data_dir("terrain", dataset)
    if d is None:
        raise FileNotFoundError(f"no terrain {dataset!r} or {dataset + '_gz'!r} in the data roots")
    return d


def gz_prmm_dir(dataset: str) -> Path:
    """PRMM on the grid of the Gazebo terrain (for the preview image of the world builder)."""
    t = gz_terrain_dir(dataset)
    return _data_dir("prmm", t.name) or prmm_dir(dataset)


def terrain_grid(dataset: str) -> tuple[Path, float]:
    """Heightmaps for the stop logs: the terrain on the PRMM grid if it exists, else the Gazebo
    terrain; and its cell size [m]."""
    d = _data_dir("terrain", dataset) or gz_terrain_dir(dataset)
    params = json.loads((d / "params.json").read_text()) if (d / "params.json").exists() else {}
    return d, float(params.get("scale_map", params.get("cell_m", 0.1)))


def load_config(scenario: str, mu: float, overrides: dict[str, Any] | None = None) -> dict[str, Any]:
    """ssp's settings with the scenario file from any data root, the loop's overrides, mu, and
    `overrides` (dotted keys), in this order. With tilt.enabled, the lattice's design_mu is divided
    by tilt.m_safe, so that the lattice has turns with no tilt risk on flat ground at v_target (with
    m_lethal only, the tightest turns are just above m_lethal on flat ground and fail on any slope)."""
    ov = {**LOOP_OVERRIDES, "scenario.friction.default_mu": float(mu), "lattice.design_mu": float(mu)}
    ov.update(overrides or {})
    cfg: dict[str, Any] = {s: tomllib.loads((ssp_config.CONFIG / f"{s}.toml").read_text())
                           for s in ssp_config.SECTIONS}
    cfg["tilt"] = dict(TILT_DEFAULTS)
    cfg["scenario"] = tomllib.loads(scenario_path(scenario).read_text())
    cfg["scenario"].setdefault("friction", {}).setdefault("default_mu", float(mu))
    for key, value in ov.items():
        ssp_config._set(cfg, key, value)
    t = cfg["tilt"]
    if t["enabled"]:
        cfg["lattice"]["design_mu"] = float(cfg["lattice"]["design_mu"]) / max(float(t["m_safe"]), 1e-6)
    return cfg


class MappedPRMM:
    """A PRMM dataset read from the memory-mapped cache. The same names as prmmlib.PRMM that the
    loop uses (meta, headings, shape, rho_lg, rho_lr), plus the stacks LG, LR (headings, rows,
    cols) and the per-cell worst and best_ub of ssp's CostField."""

    def __init__(self, dataset: str):
        from prmmlib import PRMMMeta
        d = prmm_dir(dataset)
        npz = sorted(d.glob("*_prmm.npz"))
        if len(npz) != 1:
            raise FileNotFoundError(f"expected exactly one *_prmm.npz in {d}, found {len(npz)}")
        self.meta = PRMMMeta.from_sidecar(json.loads(npz[0].with_suffix(".json").read_text()))
        self.headings = tuple(self.meta.headings)
        self.source = d
        layers = _mapped_layers(dataset, npz[0], self.headings)
        self.LG, self.LR = layers["LG"], layers["LR"]
        self.worst, self.best_ub = layers["worst"], layers["best_ub"]
        self.shape = tuple(self.LG.shape[1:])

    def rho_lg(self, psi: int) -> np.ndarray:
        return self.LG[self.headings.index(int(psi))]

    def rho_lr(self, psi: int) -> np.ndarray:
        return self.LR[self.headings.index(int(psi))]


def _mapped_layers(dataset: str, npz_path: Path, headings: tuple) -> dict[str, np.ndarray]:
    out = PRMM_CACHE / dataset
    out.mkdir(parents=True, exist_ok=True)
    st = npz_path.stat()
    stamp = {"version": _CACHE_VERSION, "npz": str(npz_path), "size": st.st_size, "mtime_ns": st.st_mtime_ns,
             "headings": list(headings)}
    names = ("LG", "LR", "worst", "best_ub")
    with open(out / ".lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)            # parallel runs: one process writes, the others wait
        try:
            ok = json.loads((out / "stamp.json").read_text()) == stamp
        except (OSError, ValueError):
            ok = False
        if not ok:
            _write_layers(out, npz_path, headings)
            (out / "stamp.json").write_text(json.dumps(stamp))
    return {k: np.load(out / f"{k}.npy", mmap_mode="r") for k in names}


def _write_layers(out: Path, npz_path: Path, headings: tuple) -> None:
    """One channel in memory at a time; worst and best_ub in bands of rows."""
    z = np.load(npz_path)
    shape = z[f"rho_lg_h{headings[0]:03d}"].shape
    tmp = {k: out / f"{k}.npy.{os.getpid()}.tmp" for k in ("LG", "LR", "worst", "best_ub")}
    stacks = {}
    for ch in ("LG", "LR"):
        m = np.lib.format.open_memmap(tmp[ch], mode="w+", dtype=np.float32, shape=(len(headings), *shape))
        for k, h in enumerate(headings):
            m[k] = z[f"rho_{ch.lower()}_h{h:03d}"]
        m.flush()
        stacks[ch] = m
    worst = np.lib.format.open_memmap(tmp["worst"], mode="w+", dtype=np.float32, shape=shape)
    best = np.lib.format.open_memmap(tmp["best_ub"], mode="w+", dtype=np.float32, shape=shape)
    band = max(1, (64 << 20) // (4 * len(headings) * shape[1]))   # ~64 MB of each stack per band
    for r0 in range(0, shape[0], band):
        lg, lr = stacks["LG"][:, r0:r0 + band], stacks["LR"][:, r0:r0 + band]
        worst[r0:r0 + band] = np.minimum(lg.min(0), lr.min(0))
        best[r0:r0 + band] = np.minimum(lg.max(0), lr.max(0))
    for m in (*stacks.values(), worst, best):
        m.flush()
    del stacks, worst, best
    for k, t in tmp.items():
        os.replace(t, out / f"{k}.npy")


def load_prmm(cfg: dict[str, Any]) -> MappedPRMM:
    """The scenario's PRMM dataset (memory-mapped, see the module docstring)."""
    m = cfg["scenario"]["map"]
    if m["kind"] != "prmm":
        raise ValueError("the loop runs on PRMM scenarios only")
    return MappedPRMM(m["dataset"])


def friction_map(cfg: dict[str, Any], prmm) -> FrictionMap:
    """The scenario's friction. Without patches, mu is one broadcast value (no memory per cell)."""
    spec = cfg["scenario"].get("friction", {})
    if not spec.get("patch"):
        f = FrictionMap(np.zeros((1, 1), np.float32), prmm.meta.cell_m, spec)
        f.mu = np.broadcast_to(np.float32(spec.get("default_mu", 0.7)), prmm.shape)   # __init__ would copy it
        return f
    return FrictionMap.from_spec(spec, prmm.shape, prmm.meta.cell_m)


def cost_field(prmm, cfg: dict[str, Any], friction: FrictionMap, cls=None):
    """ssp's CostField (or the subclass cls) over prmm without full-map copies: with a
    MappedPRMM, the field's LG, LR, worst and best_ub are the memory-mapped layers, and a uniform
    mu and its lateral limit stay broadcast values."""
    from ssp import vehicle
    from ssp.costfield import CostField
    cls = cls or CostField
    if not isinstance(prmm, MappedPRMM):
        return cls(prmm, cfg["costfield"], friction, cfg["vehicle"])
    tiny = _TinyPRMM(prmm)
    cf = cls.__new__(cls)
    CostField.__init__(cf, tiny, cfg["costfield"], FrictionMap(np.asarray(friction.mu[:1, :1]), prmm.meta.cell_m, {}),
                       cfg["vehicle"])
    cf.LG, cf.LR, cf.worst, cf.best_ub = prmm.LG, prmm.LR, prmm.worst, prmm.best_ub
    cf.rows, cf.cols = prmm.shape
    cf.mu = friction.mu
    if friction.mu.strides == (0, 0):
        cf.a_lim = np.broadcast_to(vehicle.lateral_accel_limit(cf.vehicle, friction.mu[:1, :1]).astype(np.float32),
                                   prmm.shape)
    else:
        cf.a_lim = vehicle.lateral_accel_limit(cf.vehicle, friction.mu).astype(np.float32)
    return cf


class _TinyPRMM:
    """1 x 1 stand-in, so CostField.__init__ sets its configuration without copying the map."""

    def __init__(self, prmm: MappedPRMM):
        self.meta, self.headings = prmm.meta, prmm.headings
        self._lg = {h: np.asarray(prmm.rho_lg(h)[:1, :1]) for h in prmm.headings}
        self._lr = {h: np.asarray(prmm.rho_lr(h)[:1, :1]) for h in prmm.headings}

    def rho_lg(self, h):
        return self._lg[h]

    def rho_lr(self, h):
        return self._lr[h]


@dataclass
class LocalMap:
    """A crop of the PRMM and friction grids: cell (r, c) of the crop is PRMM cell
    (origin_row + r, origin_col + c). Without layers (rho_lg, rho_lr, mu None; the perception
    stub's default), only the bounds: the planner reads the cells from its own memory map."""
    stamp: float
    cell_m: float
    origin_col: int
    origin_row: int
    headings: np.ndarray       # (n,) psi, deg
    rho_lg: np.ndarray | None  # (n, rows, cols) float32
    rho_lr: np.ndarray | None
    mu: np.ndarray | None      # (rows, cols) float32
    n_rows: int = 0            # the crop's size when it has no layers
    n_cols: int = 0
    worst: np.ndarray | None = None      # optional: the full map's worst and best_ub over the crop
    best_ub: np.ndarray | None = None

    @property
    def shape(self) -> tuple[int, int]:
        return self.mu.shape if self.mu is not None else (self.n_rows, self.n_cols)

    @property
    def has_layers(self) -> bool:
        return self.rho_lg is not None


class MapSource:
    """Ground-truth layers of the whole map, ready to crop."""

    def __init__(self, prmm, friction: FrictionMap):
        self.cell_m = prmm.meta.cell_m
        self.headings = np.array(prmm.headings, dtype=np.float32)
        self.worst = self.best_ub = None
        if isinstance(prmm, MappedPRMM):           # memory-mapped: crop() copies only the crop
            self.LG, self.LR = prmm.LG, prmm.LR
            self.worst, self.best_ub = prmm.worst, prmm.best_ub
        else:
            self.LG = np.stack([prmm.rho_lg(h) for h in prmm.headings]).astype(np.float32)
            self.LR = np.stack([prmm.rho_lr(h) for h in prmm.headings]).astype(np.float32)
        self.mu = friction.mu
        self.rows, self.cols = self.mu.shape

    def crop(self, x: float, y: float, half_m: float, stamp: float = 0.0, layers: bool = True) -> LocalMap:
        """Square of half-size half_m around (x, y), clipped to the map. layers=False: the bounds only."""
        half = int(np.ceil(half_m / self.cell_m))
        c, r = int(round(x / self.cell_m)), int(round(y / self.cell_m))
        c0, c1 = max(0, c - half), min(self.cols, c + half + 1)
        r0, r1 = max(0, r - half), min(self.rows, r + half + 1)
        if not layers:
            return LocalMap(stamp, self.cell_m, c0, r0, self.headings, None, None, None,
                            max(0, r1 - r0), max(0, c1 - c0))
        if c0 >= c1 or r0 >= r1:
            empty = np.zeros((len(self.headings), 0, 0), np.float32)
            return LocalMap(stamp, self.cell_m, c0, r0, self.headings, empty, empty, empty[0])
        return LocalMap(stamp, self.cell_m, c0, r0, self.headings,
                        np.ascontiguousarray(self.LG[:, r0:r1, c0:c1]),
                        np.ascontiguousarray(self.LR[:, r0:r1, c0:c1]),
                        np.ascontiguousarray(self.mu[r0:r1, c0:c1]))

    def fill(self, lm: LocalMap) -> LocalMap:
        """The layers of a crop that has only its bounds: views of this source's (memory-mapped)
        layers, no copy. The same cells as crop() gives."""
        if lm.has_layers:
            return lm
        r0, c0 = lm.origin_row, lm.origin_col
        r1, c1 = r0 + lm.n_rows, c0 + lm.n_cols
        return LocalMap(lm.stamp, self.cell_m, c0, r0, self.headings, self.LG[:, r0:r1, c0:c1],
                        self.LR[:, r0:r1, c0:c1], self.mu[r0:r1, c0:c1], lm.n_rows, lm.n_cols,
                        None if self.worst is None else self.worst[r0:r1, c0:c1],
                        None if self.best_ub is None else self.best_ub[r0:r1, c0:c1])


def yaw_to_psi(yaw_rad):
    """ROS yaw (0 = +x, counter-clockwise, rad) -> PRMM heading (0 = +y, clockwise, deg)."""
    return np.mod(90.0 - np.degrees(yaw_rad), 360.0)


def psi_to_yaw(psi_deg):
    return np.radians(90.0 - np.asarray(psi_deg, dtype=float))
