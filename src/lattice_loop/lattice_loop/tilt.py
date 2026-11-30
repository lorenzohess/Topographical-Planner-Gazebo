"""Vehicle tilt: the slope layer of a map, the tilt margin of a pose, and the tilt check of the
planner's edges (docs/planner.md, "Tilt check"; docs/tilt-plan.md). No ROS here.

    python3 -m lattice_loop.tilt DATASET [--r-fit 1.0]     writes the cache, prints slope percentiles

Slope layer. For each cell, the least-squares plane through the base heights (heightmap_base.npy,
the terrain without rocks: rho covers the rocks) of every cell within r_fit of the cell centre.
The disk is symmetric about its centre, so the plane's slopes are two correlations:
    z_x = sum(x z) / sum(x^2),  z_y = sum(y z) / sum(y^2)     over the disk, x and y in metres.
Outside the map the heights are extended linearly (odd reflection), which keeps a plane a plane.
The layers are float32, memory-mapped from cache/tilt/<dataset>_r<r_fit>/ (zx.npy, zy.npy), on the
PRMM grid: cell (row i, column j) at (x0 + j cell, y0 + i cell), rows along +y.

Tilt margin (one rigid vehicle on the plane, constant speed, one mu for every tire):
    e_n = (-z_x, -z_y, 1) / N,  N = sqrt(1 + z_x^2 + z_y^2)
    s_f = z_x cos(yaw) + z_y sin(yaw),  D = sqrt(1 + s_f^2)      yaw: the way the vehicle faces
    e_x,z = s_f / D,  e_y,z = (z_y cos(yaw) - z_x sin(yaw)) / (N D)
    f_x = g e_x,z,  f_y = a_y + g e_y,z,  f_n = g / N           per unit mass, from the ground
    m_slide = mu f_n / |(f_x, f_y)|           m_side = s f_n / (2 h |f_y|)
    m_back  = a_2 f_n / (h f_x)  if f_x > 0   m_fwd  = a_1 f_n / (h |f_x|)  if f_x < 0
    m = min of the four (inf when there is no demand)
a_y = v_x |v_x| kappa: kappa is the change of the facing yaw per metre of travel (left > 0), and
v_x < 0 in reverse. On flat ground m_slide = mu g / |a_y| and m_side = (s / 2h) g / |a_y|: ssp's
models 2 and 3.

The check. At every pose along an edge (every TABLE_STEP_M), m is evaluated at the cell of the
centre of gravity, a_2 ahead of the rear axle in the direction the vehicle faces. The edge is not
valid if m < m_lethal anywhere; between m_lethal and m_safe each metre costs w r(m):
    m_lethal = m_safe - lambda (m_safe - m_min)                       (as tau_lethal for rho)
    r(m) = clamp((m_safe - m) / (m_safe - m_min), 0, 1),  w = tilt.risk_weight (if it is not set:
    costfield.risk_weight)
"""

from __future__ import annotations

import argparse
import dataclasses
import fcntl
import json
import math
import os
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from . import maps
from .vendor import add_paths

ROOT = add_paths()

from ssp.lattice import MotionTable  # noqa: E402

CACHE = ROOT / "cache" / "tilt"
_CACHE_VERSION = 1
TABLE_STEP_M = 0.1          # poses along a primitive for the tilt check
LIMITS = ("slide", "side", "back", "forward")


# ---- the slope layer ------------------------------------------------------------------------
def disk_kernels(cell_m: float, r_fit: float):
    """(kx, ky, sxx): x and y offsets [m] of the cells within r_fit, 0 outside; sum of x^2."""
    r = int(round(r_fit / cell_m))
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    disk = xx * xx + yy * yy <= r * r
    kx = np.where(disk, xx * cell_m, 0.0)
    ky = np.where(disk, yy * cell_m, 0.0)
    return kx, ky, float((kx ** 2).sum())


def fit_slopes(z, cell_m: float, r_fit: float, band: int = 1024, out_x=None, out_y=None):
    """z_x, z_y of the disk plane fit at every cell of heights z (rows along +y). Bands of rows,
    so z can be a memory map larger than memory. out_x, out_y: arrays to fill (else new)."""
    from scipy.signal import fftconvolve
    rows, cols = z.shape
    kx, ky, sxx = disk_kernels(cell_m, r_fit)
    r = kx.shape[0] // 2
    out_x = np.empty((rows, cols), np.float32) if out_x is None else out_x
    out_y = np.empty((rows, cols), np.float32) if out_y is None else out_y
    for r0 in range(0, rows, band):
        r1 = min(rows, r0 + band)
        a0, a1 = max(0, r0 - r), min(rows, r1 + r)
        blk = np.asarray(z[a0:a1], np.float64)
        blk = np.pad(blk, ((r - (r0 - a0), r - (a1 - r1)), (r, r)), mode="reflect", reflect_type="odd")
        # correlation with the kernel = convolution with the kernel turned by 180 deg
        out_x[r0:r1] = fftconvolve(blk, kx[::-1, ::-1], mode="valid") / sxx
        out_y[r0:r1] = fftconvolve(blk, ky[::-1, ::-1], mode="valid") / sxx
    return out_x, out_y


def heights_path(dataset: str) -> Path:
    """The base heights of a dataset, on its PRMM grid."""
    d = maps._data_dir("terrain", dataset)
    if d is None or not (d / "heightmap_base.npy").exists():
        raise FileNotFoundError(f"no terrain/{dataset}/heightmap_base.npy in the data roots: the tilt check "
                                "needs the base heights on the PRMM grid")
    return d / "heightmap_base.npy"


def _tag(r_fit: float) -> str:
    return f"r{r_fit:g}".replace(".", "p")


class MappedTilt:
    """The slope layers of a dataset, memory-mapped (written on first use)."""

    def __init__(self, dataset: str, r_fit: float = 1.0, cell_m: float = 0.1):
        self.dataset, self.r_fit, self.cell_m = dataset, float(r_fit), float(cell_m)
        src = heights_path(dataset)
        out = CACHE / f"{dataset}_{_tag(self.r_fit)}"
        out.mkdir(parents=True, exist_ok=True)
        st = src.stat()
        stamp = {"version": _CACHE_VERSION, "heights": str(src), "size": st.st_size, "mtime_ns": st.st_mtime_ns,
                 "r_fit_m": self.r_fit, "cell_m": self.cell_m}
        with open(out / ".lock", "w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            try:
                ok = json.loads((out / "stamp.json").read_text()) == stamp
            except (OSError, ValueError):
                ok = False
            if not ok:
                t0 = time.perf_counter()
                z = np.load(src, mmap_mode="r")
                tmp = {k: out / f"{k}.npy.{os.getpid()}.tmp" for k in ("zx", "zy")}
                mx = np.lib.format.open_memmap(tmp["zx"], mode="w+", dtype=np.float32, shape=z.shape)
                my = np.lib.format.open_memmap(tmp["zy"], mode="w+", dtype=np.float32, shape=z.shape)
                fit_slopes(z, self.cell_m, self.r_fit, out_x=mx, out_y=my)
                mx.flush()
                my.flush()
                del mx, my
                for k, t in tmp.items():
                    os.replace(t, out / f"{k}.npy")
                (out / "stamp.json").write_text(json.dumps({**stamp}))
                (out / "build.json").write_text(json.dumps({"seconds": round(time.perf_counter() - t0, 1)}))
        self.zx = np.load(out / "zx.npy", mmap_mode="r")
        self.zy = np.load(out / "zy.npy", mmap_mode="r")
        self.shape = self.zx.shape
        self.dir = out


def load_tilt(cfg) -> MappedTilt:
    """The slope layers of the scenario's dataset, with the configured r_fit."""
    m = cfg["scenario"]["map"]
    t = MappedTilt(m["dataset"], float(cfg["tilt"]["r_fit_m"]))
    return t


# ---- the margin -----------------------------------------------------------------------------
@dataclass(frozen=True)
class Vehicle:
    h: float            # CG height [m]
    track: float        # s [m]
    a1: float           # CG to the front axle [m]
    a2: float           # CG to the rear axle [m]
    g: float = 9.81

    @staticmethod
    def from_cfg(v: dict) -> "Vehicle":
        a1 = float(v["cg_to_front_axle_m"])
        return Vehicle(float(v["cg_height_m"]), float(v["track_width_m"]), a1, float(v["wheelbase_m"]) - a1,
                       float(v["gravity_mps2"]))


def attitude(p, q, c, s):
    """Pitch (nose up > 0) and roll (left side up > 0) [rad] of a vehicle facing (c, s) on slope p, q."""
    N = np.sqrt(1.0 + p * p + q * q)
    sf = p * c + q * s
    D = np.sqrt(1.0 + sf * sf)
    exz = sf / D
    eyz = (q * c - p * s) / (N * D)
    th = np.arcsin(np.clip(exz, -1, 1))
    return th, np.arcsin(np.clip(eyz / np.cos(th), -1, 1))


def margins(p, q, mu, c, s, a_y, veh: Vehicle):
    """The four margins (slide, side, back, forward) at poses facing (c, s) = (cos, sin) of yaw,
    on slopes p = z_x, q = z_y, with friction mu and lateral acceleration a_y."""
    N = np.sqrt(1.0 + p * p + q * q)
    sf = p * c + q * s
    D = np.sqrt(1.0 + sf * sf)
    g = veh.g
    fx = g * sf / D
    fy = a_y + g * (q * c - p * s) / (N * D)
    fn = g / N
    with np.errstate(divide="ignore", invalid="ignore"):
        m_slide = mu * fn / np.hypot(fx, fy)
        m_side = veh.track * fn / (2.0 * veh.h * np.abs(fy))
        m_back = np.where(fx > 0, veh.a2 * fn / (veh.h * fx), np.inf)
        m_fwd = np.where(fx < 0, veh.a1 * fn / (veh.h * -fx), np.inf)
    return m_slide, m_side, m_back, m_fwd


def margin(p, q, mu, c, s, a_y, veh: Vehicle):
    m_slide, m_side, m_back, m_fwd = margins(p, q, mu, c, s, a_y, veh)
    return np.minimum(np.minimum(m_slide, m_side), np.minimum(m_back, m_fwd))


def static_angles(veh: Vehicle, mu: float) -> dict:
    """Slope angles [deg] at m = 1 at rest: slide, side tip, tip back, tip forward."""
    return {"slide": math.degrees(math.atan(mu)), "side": math.degrees(math.atan(veh.track / 2 / veh.h)),
            "back": math.degrees(math.atan(veh.a2 / veh.h)), "forward": math.degrees(math.atan(veh.a1 / veh.h))}


@dataclass(frozen=True)
class Params:
    m_min: float
    m_safe: float
    lam: float
    w: float
    veh: Vehicle
    start_exempt_m: float

    @property
    def m_lethal(self) -> float:
        return self.m_safe - self.lam * (self.m_safe - self.m_min)

    @staticmethod
    def from_cfg(cfg: dict) -> "Params":
        t = cfg["tilt"]
        if not 0.0 <= float(t["risk_lambda"]) <= 1.0:
            raise ValueError("tilt.risk_lambda must be in [0, 1]")
        if float(t["m_safe"]) < float(t["m_min"]):
            raise ValueError("tilt.m_safe must not be below tilt.m_min")
        w = t.get("risk_weight")
        w = float(cfg["costfield"]["risk_weight"] if w is None else w)
        if w < 0:
            raise ValueError("tilt.risk_weight must not be negative")
        return Params(float(t["m_min"]), float(t["m_safe"]), float(t["risk_lambda"]),
                      w, Vehicle.from_cfg(cfg["vehicle"]),
                      float(t["start_exempt_m"]))

    def risk(self, m):
        span = self.m_safe - self.m_min
        if span <= 0:
            return np.zeros_like(m)
        return np.clip((self.m_safe - m) / span, 0.0, 1.0)


# ---- the heuristic ---------------------------------------------------------------------------
H_SPEED_FACTOR = 1.5         # the heuristic is a lower bound for check speeds up to this x v_target


@dataclass(frozen=True)
class EndPoses:
    """The facing yaws that the last pose of an edge can have at a node (the lattice headings, and
    the reverse ones if the planner can reverse), the cell of the CG from the node for each (one
    or two cells per yaw if a2 cos or a2 sin is near a half cell), and the largest |a_y| there."""
    c: np.ndarray
    s: np.ndarray
    di: np.ndarray
    dj: np.ndarray
    a_max: float

    @staticmethod
    def from_motion(motion: MotionTable, veh: Vehicle, v_max: float, reverse: bool) -> "EndPoses":
        yaws = np.asarray(motion.angles, float)
        if reverse:
            yaws = np.r_[yaws, yaws + math.pi]
        c, s = np.cos(yaws), np.sin(yaws)
        out = set()
        for k in range(len(yaws)):
            fx, fy = veh.a2 / motion.res * c[k], veh.a2 / motion.res * s[k]
            for ex in (-1e-6, 1e-6):           # table() rounds x + a2 c; x of a node is an integer
                for ey in (-1e-6, 1e-6):
                    out.add((k, int(np.rint(fx + ex)), int(np.rint(fy + ey))))
        k, di, dj = (np.array(v) for v in zip(*sorted(out)))
        kap = max((float(np.abs(b.extra["tilt"].kd).max()) for b in motion.all_batches()
                   if "tilt" in b.extra and len(b.extra["tilt"].kd)), default=0.0)
        return EndPoses(c[k], s[k], di, dj, v_max * v_max * kap)


def heuristic_blocked(cf, r0: int, r1: int) -> np.ndarray:
    """Rows r0:r1 of the cells that the heuristic blocks for the tilt check: a node there fails the
    tilt check at the last pose of each edge into it. That is, at each facing yaw of cf.tilt_ends,
    the margin at the CG cell is below m_lethal for each lateral acceleration in
    [-a_max, a_max] (the best one makes f_y as small as it can). A CG cell off the map, or with a
    NaN slope or mu, fails. Without cf.tilt_ends no cell is blocked."""
    ep = getattr(cf, "tilt_ends", None)
    r1 = min(r1, cf.rows)
    if ep is None or cf.tilt is None or r1 <= r0:
        return np.zeros((max(r1 - r0, 0), cf.cols), bool)
    P = cf.tilt
    veh, ml = P.veh, P.m_lethal
    R, C = int(np.abs(ep.dj).max()), int(np.abs(ep.di).max())
    a, b = max(0, r0 - R), min(cf.rows, r1 + R)
    H, W = (r1 - r0) + 2 * R, cf.cols + 2 * C
    pad = lambda x: _padded(np.asarray(x[a:b], np.float64), a - (r0 - R), H, W, C)
    p, q, mu = pad(cf.zx), pad(cf.zy), pad(cf.mu)
    # cells that pass at each yaw and a_y = 0 (m at rest >= k / tan(slope), see margins()); the
    # best a_y only makes |f_y| smaller. Only the other cells can be a CG cell that fails.
    k = np.minimum(mu, min(veh.track / (2.0 * veh.h), veh.a2 / veh.h, veh.a1 / veh.h))
    cand = ~(ml * np.hypot(p, q) <= k)
    n = r1 - r0
    blocked = np.ones((n, cf.cols), bool)
    for di, dj in zip(ep.di, ep.dj):
        blocked &= cand[R + dj:R + dj + n, C + di:C + di + cf.cols]
    rr, cc = np.nonzero(blocked)
    if len(rr):
        g = veh.g
        for c, s, di, dj in zip(ep.c, ep.s, ep.di, ep.dj):
            if not len(rr):
                break
            y, x = rr + R + dj, cc + C + di
            pp, qq, mm = p[y, x], q[y, x], mu[y, x]
            N = np.sqrt(1.0 + pp * pp + qq * qq)
            sf = pp * c + qq * s
            fy0 = g * (qq * c - pp * s) / (N * np.sqrt(1.0 + sf * sf))
            m = margin(pp, qq, mm, c, s, np.clip(-fy0, -ep.a_max, ep.a_max), veh)
            bad = ~(m >= ml)
            blocked[rr[~bad], cc[~bad]] = False
            rr, cc = rr[bad], cc[bad]
    return blocked


def _padded(x: np.ndarray, top: int, H: int, W: int, C: int) -> np.ndarray:
    out = np.full((H, W), np.nan)
    out[top:top + x.shape[0], C:C + x.shape[1]] = x
    return out


def static_blocked(zx, zy, mu, m_lethal: float):
    """Cells where the vehicle slides at rest whatever its heading: mu / tan(slope) < m_lethal."""
    return ~(np.asarray(mu) >= m_lethal * np.hypot(zx, zy))     # NaN is blocked


# ---- tables of the primitives ---------------------------------------------------------------
@dataclass
class Table:
    """The poses of every primitive of one bin batch (primitive p's: starts[p]:starts[p + 1]):
    the cell of the CG as offsets from the start node (di, dj), cos and sin of the facing yaw,
    kd = gear sign x signed curvature (a_y = v^2 kd), and the length ds each pose stands for."""
    di: np.ndarray
    dj: np.ndarray
    c: np.ndarray
    s: np.ndarray
    kd: np.ndarray
    ds: np.ndarray
    starts: np.ndarray


def _poses(pts: np.ndarray, res: float, step_m: float):
    """Poses every step_m along a primitive's polyline (x, y in cells, unwrapped theta), both ends,
    their arc length [m], and the curvature dtheta/ds [1/m] there."""
    seg = np.hypot(*np.diff(pts[:, :2], axis=0).T) * res
    s = np.r_[0.0, np.cumsum(seg)]
    n = max(1, int(math.ceil(s[-1] / step_m)))
    at = np.linspace(0.0, s[-1], n + 1)
    x, y, th = (np.interp(at, s, pts[:, k]) for k in range(3))
    ok = seg > 1e-9
    k_seg = np.zeros(len(seg))
    k_seg[ok] = np.diff(pts[:, 2])[ok] / seg[ok]
    kap = k_seg[np.clip(np.searchsorted(s, at, side="right") - 1, 0, max(len(seg) - 1, 0))] if len(seg) else 0 * at
    return x, y, th, at, kap


def table(b, veh: Vehicle, res: float, reverse: bool, step_m: float = TABLE_STEP_M) -> Table:
    out = {k: [] for k in ("di", "dj", "c", "s", "kd", "ds")}
    starts, n = [], 0
    for p in b.prims:
        x, y, th, at, kap = _poses(p.pts, res, step_m)
        yaw = th + (math.pi if reverse else 0.0)          # the way the vehicle faces
        c, s = np.cos(yaw), np.sin(yaw)
        ds = np.gradient(at) if len(at) > 1 else np.zeros(1)   # half a step at the two ends
        if len(at) > 1:
            ds[0], ds[-1] = (at[1] - at[0]) / 2, (at[-1] - at[-2]) / 2
        out["di"].append(np.rint(x + veh.a2 / res * c).astype(np.int32))
        out["dj"].append(np.rint(y + veh.a2 / res * s).astype(np.int32))
        out["c"].append(c)
        out["s"].append(s)
        out["kd"].append((-1.0 if reverse else 1.0) * kap)
        out["ds"].append(ds)
        starts.append(n)
        n += len(x)
    if not b.prims:
        z = np.zeros(0)
        return Table(z.astype(np.int32), z.astype(np.int32), z, z, z, z, np.zeros(0, np.int64))
    cat = {k: np.concatenate(v) for k, v in out.items()}
    return Table(cat["di"], cat["dj"], cat["c"].astype(np.float32), cat["s"].astype(np.float32),
                 cat["kd"].astype(np.float32), cat["ds"].astype(np.float32), np.array(starts, np.int64))


def attach(motion: MotionTable, veh: Vehicle) -> int:
    """Tilt tables on every batch (b.extra["tilt"]), forward and reverse. Gives the reverse
    primitives their own batches if they share the forward ones (as footprint.attach does).
    Returns the number of poses."""
    if motion.rev_bins is motion.bins:
        motion.rev_bins = [dataclasses.replace(b, extra=dict(b.extra)) for b in motion.bins]
    n = 0
    for batches, rev in ((motion.bins, False), (motion.rev_bins, True)):
        for b in batches:
            t = table(b, veh, motion.res, rev)
            b.extra["tilt"] = t
            n += len(t.ds)
    return n


def check(cf, i: int, j: int, t: Table, valid: np.ndarray, cost: np.ndarray):
    """The tilt check of the primitives of one table from node (i, j), in cf's own cell indices.
    cf has zx, zy, mu (its grid), v2, tilt (Params) and tilt_exempt (bool grid or None).
    Returns (valid, cost) with the tilt check and the tilt cost added."""
    r = j + t.dj
    c = i + t.di
    inb = (r >= 0) & (r < cf.rows) & (c >= 0) & (c < cf.cols)
    rc = np.clip(r, 0, cf.rows - 1)
    cc = np.clip(c, 0, cf.cols - 1)
    P = cf.tilt
    m = margin(cf.zx[rc, cc], cf.zy[rc, cc], cf.mu[rc, cc], t.c, t.s, cf.v2 * t.kd, P.veh)
    if cf.tilt_exempt is not None:
        m = np.where(cf.tilt_exempt[rc, cc], np.inf, m)
    bad = ~inb | ~(m >= P.m_lethal)                 # NaN is lethal
    valid = valid & ~np.logical_or.reduceat(bad, t.starts)
    add = np.add.reduceat(t.ds * np.where(inb & ~np.isnan(m), P.risk(m), 0.0), t.starts)
    return valid, cost + P.w * add


# ---- command line ---------------------------------------------------------------------------
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dataset")
    ap.add_argument("--r-fit", type=float, default=1.0)
    a = ap.parse_args(argv)
    t0 = time.perf_counter()
    t = MappedTilt(a.dataset, a.r_fit)
    k = max(1, t.shape[0] // 2000)
    deg = np.degrees(np.arctan(np.hypot(np.asarray(t.zx[::k, ::k]), np.asarray(t.zy[::k, ::k]))))
    print(json.dumps({"dataset": a.dataset, "cache": str(t.dir), "shape": list(t.shape), "seconds": round(time.perf_counter() - t0, 1),
                      "slope_pct_50_90_99_deg": [round(float(v), 1) for v in np.percentile(deg, [50, 90, 99])]}))


if __name__ == "__main__":
    main()
