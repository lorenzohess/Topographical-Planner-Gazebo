"""The footprint check: an edge is invalid if, at any pose along it, a cell under the vehicle's
footprint is lethal at the vehicle's heading. A non-lethal PRMM cell is one any underbody point may
pass over, so every cell under the underbody has to be checked, not one line of cells.

Footprints are rectangles in the vehicle frame (x forward from the rear-axle centre, y left),
grown by a margin on every side:
  underbody  the body. box vehicle: rear axle to front axle, between the tyres. detailed: the
             outline of its collision boxes (cargo bed to nose, cabin width).
  full       the body and the four tyres.
  point      no footprint: ssp's own check along one line of cells (rho_point).
A cell is under the footprint when its centre is inside the rectangle. Whatever is checked, the
vehicle's outline (body and tyres, with the margin) must also stay on the map: an edge that puts
any of it past the map's edge is invalid, so a tyre cannot hang off the world.

Primitives are the same at every node, so each one is traced once: every cell under the footprint
at every check_step along it, with the vehicle's heading psi there. Driven in reverse, the vehicle
faces against the primitive's direction. Entries repeated within a primitive are merged when the
cell and psi (to PSI_STEP_DEG) agree. rho is still interpolated in psi at each entry.
"""

from __future__ import annotations

import dataclasses
import math
from dataclasses import dataclass

import numpy as np

from .vendor import add_paths

add_paths()

from ssp.lattice import BinBatch, MotionTable, theta_to_psi  # noqa: E402

KINDS = ("underbody", "full", "point")
BODY_TYRE_GAP_M = 0.04                # mrzr_box.urdf.xacro: body_width = track_width - wheel_width - 0.04
DETAILED_BODY = (-0.84, 2.442, 0.70)  # mrzr_d4.urdf.xacro: collision boxes' outline (x0, x1, half width)
PSI_STEP_DEG = 1.0                    # psi resolution for merging a primitive's entries


def body(vehicle: str, v: dict) -> tuple[float, float, float]:
    """Body planform (x0, x1, half width) of the Gazebo vehicle `box` or `detailed`."""
    if vehicle == "box":
        return 0.0, v["wheelbase_m"], (v["track_width_m"] - v["tire_width_m"] - BODY_TYRE_GAP_M) / 2
    if vehicle == "detailed":
        return DETAILED_BODY
    raise ValueError(f"vehicle must be box or detailed, not {vehicle!r}")


@dataclass(frozen=True)
class Footprint:
    """check: the rectangle whose cells must be non-lethal. outline: body and tyres, which must
    stay on the map. Both (x0, x1, half width) in the vehicle frame, with the margin."""
    check: tuple[float, float, float]
    outline: tuple[float, float, float]


def make(kind: str, vehicle: str, v: dict, margin_m: float) -> Footprint | None:
    """The footprint of a kind, or None for `point`."""
    check = rect(kind, vehicle, v, margin_m)
    return None if check is None else Footprint(check, rect("full", vehicle, v, margin_m))


def rect(kind: str, vehicle: str, v: dict, margin_m: float) -> tuple[float, float, float] | None:
    """Footprint (x0, x1, half width) with the margin, or None for `point`."""
    if kind not in KINDS:
        raise ValueError(f"footprint must be one of {KINDS}, not {kind!r}")
    if kind == "point":
        return None
    x0, x1, hw = body(vehicle, v)
    if kind == "full":
        r = v["tire_radius_m"]
        x0, x1 = min(x0, -r), max(x1, v["wheelbase_m"] + r)
        hw = max(hw, (v["track_width_m"] + v["tire_width_m"]) / 2)
    return x0 - margin_m, x1 + margin_m, hw + margin_m


def cells_under(px, py, yaw, fp: tuple[float, float, float], res: float):
    """Cells whose centres are inside footprint fp at poses (px, py in cells, yaw in rad).
    Returns (ci, cj, pose index) of every (cell, pose) pair."""
    px, py, yaw = (np.atleast_1d(np.asarray(a, dtype=float)) for a in (px, py, yaw))
    x0, x1, hw = fp
    n = int(math.ceil(max(abs(x0), abs(x1), hw) / res)) + 1
    gi, gj = np.meshgrid(np.arange(-n, n + 1), np.arange(-n, n + 1))
    gi, gj = gi.ravel(), gj.ravel()
    eps = 1e-9
    out_i, out_j, out_k = [], [], []
    for a in range(0, len(px), 256):       # chunks of poses, to bound memory
        sl = slice(a, a + 256)
        bi, bj = np.rint(px[sl]), np.rint(py[sl])
        ci = bi[:, None] + gi[None, :]
        cj = bj[:, None] + gj[None, :]
        dx = (ci - px[sl, None]) * res
        dy = (cj - py[sl, None]) * res
        c, s = np.cos(yaw[sl])[:, None], np.sin(yaw[sl])[:, None]
        xv = dx * c + dy * s
        yv = -dx * s + dy * c
        k = (xv >= x0 - eps) & (xv <= x1 + eps) & (np.abs(yv) <= hw + eps)
        kk, gg = np.nonzero(k)
        out_i.append(ci[kk, gg].astype(np.int32))
        out_j.append(cj[kk, gg].astype(np.int32))
        out_k.append((kk + a).astype(np.int64))
    return np.concatenate(out_i), np.concatenate(out_j), np.concatenate(out_k)


def _poses(pts: np.ndarray, res: float, step_m: float) -> np.ndarray:
    """Poses every step_m along a primitive's polyline (x, y in cells, theta), both ends included."""
    seg = np.hypot(*np.diff(pts[:, :2], axis=0).T) * res
    s = np.r_[0.0, np.cumsum(seg)]
    n = max(1, int(math.ceil(s[-1] / step_m)))
    at = np.linspace(0.0, s[-1], n + 1)
    return np.stack([np.interp(at, s, pts[:, k]) for k in range(3)], axis=1)


@dataclass
class Table:
    """Footprint of every primitive of one bin batch, concatenated, at two levels:
    entries (cell and the vehicle's heading psi; primitive p's are starts[p]:starts[p + 1]) and
    the distinct cells under each primitive (cstarts likewise). di, dj, cdi, cdj: cell offsets
    from the start node; cell_of[e]: entry e's cell. lo_i, hi_i, lo_j, hi_j: per primitive, the
    extent of the outline's corners (cells from the start node). reach: largest offset of any table."""
    di: np.ndarray
    dj: np.ndarray
    psi: np.ndarray
    starts: np.ndarray
    cdi: np.ndarray
    cdj: np.ndarray
    cstarts: np.ndarray
    cell_of: np.ndarray
    lo_i: np.ndarray
    hi_i: np.ndarray
    lo_j: np.ndarray
    hi_j: np.ndarray
    interp: tuple = ()
    reach: int = 0
    flat: dict = dataclasses.field(default_factory=dict)   # padded grid width -> flat cell offsets


def _corners(poses: np.ndarray, yaw: np.ndarray, r: tuple[float, float, float], res: float):
    """x, y (cells) of the four corners of rectangle r at every pose."""
    x0, x1, hw = r
    fx = np.array([x0, x0, x1, x1]) / res
    fy = np.array([-hw, hw, -hw, hw]) / res
    c, s = np.cos(yaw)[:, None], np.sin(yaw)[:, None]
    return poses[:, :1] + fx * c - fy * s, poses[:, 1:2] + fx * s + fy * c


def table(b: BinBatch, fp: Footprint, res: float, step_m: float, reverse: bool) -> Table:
    di, dj, psi, starts, cdi, cdj, cstarts, cell_of = [], [], [], [], [], [], [], []
    ext = []
    n = nc = 0
    for p in b.prims:
        poses = _poses(p.pts, res, step_m)
        yaw = poses[:, 2] + (math.pi if reverse else 0.0)
        ox, oy = _corners(poses, yaw, fp.outline, res)
        ext.append((ox.min(), ox.max(), oy.min(), oy.max()))
        ci, cj, k = cells_under(poses[:, 0], poses[:, 1], yaw, fp.check, res)
        q = np.mod(np.rint(theta_to_psi(yaw[k]) / PSI_STEP_DEG), round(360.0 / PSI_STEP_DEG)).astype(np.int64)
        keys = np.unique(np.stack([ci, cj, q], axis=1), axis=0)
        cells, inv = np.unique(keys[:, :2], axis=0, return_inverse=True)
        starts.append(n)
        cstarts.append(nc)
        di.append(keys[:, 0].astype(np.int32))
        dj.append(keys[:, 1].astype(np.int32))
        psi.append(keys[:, 2] * PSI_STEP_DEG)
        cdi.append(cells[:, 0].astype(np.int32))
        cdj.append(cells[:, 1].astype(np.int32))
        cell_of.append(inv.ravel() + nc)
        n += len(keys)
        nc += len(cells)
    if not b.prims:
        z = np.zeros(0, np.int32)
        e = np.zeros(0, np.int64)
        f = np.zeros(0)
        return Table(z, z, f, e, z, z, e, e, f, f, f, f)
    cat = np.concatenate
    ext = np.array(ext)
    t = Table(cat(di), cat(dj), cat(psi).astype(float), np.array(starts, dtype=np.int64),
              cat(cdi), cat(cdj), np.array(cstarts, dtype=np.int64), cat(cell_of).astype(np.int64),
              ext[:, 0], ext[:, 1], ext[:, 2], ext[:, 3])
    t.reach = int(max(np.abs(t.cdi).max(), np.abs(t.cdj).max()))
    return t


def attach(motion: MotionTable, fp: Footprint, interp_params) -> int:
    """Footprint tables on every batch of motion (b.extra["fp"]), forward and reverse. Gives the
    reverse primitives their own batches first, which a rear-axle trace shares with the forward
    ones. interp_params: the cost field's psi -> (idx, w). Returns the number of entries."""
    if motion.rev_bins is motion.bins:
        motion.rev_bins = [dataclasses.replace(b, extra=dict(b.extra)) for b in motion.bins]
    tables = []
    for batches, rev in ((motion.bins, False), (motion.rev_bins, True)):
        for b in batches:
            t = table(b, fp, motion.res, motion.check_step, rev)
            t.interp = interp_params(t.psi)
            b.extra["fp"] = t
            tables.append(t)
    reach = max(t.reach for t in tables)
    for t in tables:
        t.reach = reach                                   # one padded grid serves every table
    return sum(len(t.psi) for t in tables)


def _clear_grid(cf, pad: int):
    """cf's cells non-lethal at every heading, padded by pad cells of False, flattened; cached on cf
    for its current worst-rho grid."""
    g = getattr(cf, "_fp_clear", None)
    if g is None or g[0] is not cf.worst or g[1] != pad:
        clear = np.zeros((cf.rows + 2 * pad, cf.cols + 2 * pad), bool)
        clear[pad:pad + cf.rows, pad:pad + cf.cols] = cf.worst >= cf.tau_lethal
        g = (cf.worst, pad, clear.ravel(), cf.cols + 2 * pad)
        cf._fp_clear = g
    return g[2], g[3]


def lethal(cf, i: int, j: int, t: Table, exempt: np.ndarray | None = None) -> np.ndarray:
    """Per primitive of a table: from node (i, j), does its footprint cross a lethal cell, or its
    outline leave the grid? cf is an ssp CostField in its own cell indices; its grid covers
    [-0.5, cols - 0.5] x [-0.5, rows - 0.5] cells. exempt: cells (bool, cf's grid) not checked."""
    n_prims = len(t.starts)
    if not (0 <= i < cf.cols and 0 <= j < cf.rows):
        return np.ones(n_prims, bool)              # the node's own cell is under the footprint
    off = ((i + t.lo_i < -0.5) | (i + t.hi_i > cf.cols - 0.5)
           | (j + t.lo_j < -0.5) | (j + t.hi_j > cf.rows - 0.5))
    # 1. rho at any heading >= the worst over headings: most cells are settled by their worst
    clear, width = _clear_grid(cf, t.reach)
    d = t.flat.get(width)
    if d is None:
        d = t.flat[width] = t.cdj.astype(np.int64) * width + t.cdi
    ok = clear[(j + t.reach) * width + (i + t.reach) + d]
    if ok.all():
        return off
    # 2. the other cells: off the grid is lethal; on it, rho at the vehicle's heading decides
    r, c = j + t.cdj, i + t.cdi
    inb = (r >= 0) & (r < cf.rows) & (c >= 0) & (c < cf.cols)
    bad = off | np.logical_or.reduceat(~ok & ~inb, t.cstarts)
    maybe = ~ok & inb
    if exempt is not None:
        maybe[maybe] = ~exempt[r[maybe], c[maybe]]
    if maybe.any():
        e = np.flatnonzero(maybe[t.cell_of])
        idx, w = t.interp
        cells = t.cell_of[e]
        hit = np.zeros(len(t.psi), bool)
        hit[e] = ~(cf.rho(r[cells], c[cells], idx=idx[e], w=w[e]) >= cf.tau_lethal)   # NaN is lethal
        bad |= np.logical_or.reduceat(hit, t.starts)
    return bad
