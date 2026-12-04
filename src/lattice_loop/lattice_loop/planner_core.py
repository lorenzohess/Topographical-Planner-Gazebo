"""Replanning for a vehicle in the loop, without ROS: ssp's lattice search, every tick, on the
perception stub's crop of the map, from the vehicle's measured pose.

What comes from ssp unchanged: the lattice (built once, at v_target), the cost field, the
heuristic (cost-to-go from the goal over the whole map), the search with its window, dead-end
check and reverse primitives. What is new here:

- Start of each search, `start_mode`:
    snapped    the pose snapped to the nearest lattice node: x, y to the cell, heading to the
               nearest of the 16 bins (at most 11.25 deg off).
    committed  the end node of the primitive the vehicle is on (the sim's rule). If the new plan
               changes gear closer than the vehicle can stop, v^2 / (2 commit_decel) +
               commit_margin_m (the sim's vehicle stops instantly), the next primitive of the
               current plan is committed too and the search repeated from its end node, as long as
               that node is within commit_max_m of the vehicle (the window must stay inside the crop). The
               published path is the committed primitive(s) followed by the new plan. Falls back
               to snapped when there is no plan yet or the vehicle is farther than
               max_tracking_error_m from it.
- The map: edges are evaluated on the crop only (cells outside it are invalid), so the search
  stays inside the crop. The heuristic and the dead-end check read the whole map (prior knowledge).
- Footprint (footprint.py), unless `point`: an edge is also invalid if a cell under the vehicle's
  footprint is lethal at any pose along it, or if the vehicle's outline leaves the map, in the
  search and in the dead-end check. If the
  footprint at the search start already covers lethal cells (after tracking error, say), the
  search ignores those cells, so the vehicle can drive off; the tick reports how many.
- Speed: v_plan = max(v_measured, v_target), where a measured speed within v_meas_tolerance of
  v_target counts as v_target. The cost field's speed is set to v_plan before each search, so model 1b's radius and the slide/rollover check use it. If no plan exists, v_target is
  lowered in steps of v_step and the search repeated (stretch goal); the cap sent is the
  v_plan of the plan found, or the lowest v_target when none was found.
- Goal-plan following (as the sim): once a search reaches the goal, that plan is followed to its
  end without searching, unless the vehicle gets farther than max_tracking_error_m from it.
- No plan: the published path is the rest of the primitive the vehicle is on, ending in a stop.
"""

from __future__ import annotations

import math
import time
from collections import OrderedDict
from dataclasses import dataclass, field
from typing import Any

import numpy as np

from . import footprint as fp
from . import tilt as tl
from .heuristic import coarse_cost_to_go
from .maps import LocalMap, MapSource, cost_field, psi_to_yaw
from .vendor import add_paths

add_paths()

from ssp import lattice, vehicle  # noqa: E402
from ssp.costfield import CostField  # noqa: E402
from ssp.search import plan as ssp_plan  # noqa: E402
from ssp.sim import prim_poses  # noqa: E402


# ---- paths ----------------------------------------------------------------------------------
def first_local_min(d: np.ndarray, slack: float = 0.05) -> int:
    """Index of the first local minimum of the distances d along a path (within slack of the
    smallest value seen so far), not the global one: a path can come back near the vehicle
    later (a parallel lane, a reverse stretch retracing it), and the vehicle is where the path
    first passes it."""
    k = int(d.argmin())
    best = 0
    for i in range(1, len(d)):
        if d[i] < d[best]:
            best = i
        elif d[i] > d[best] + slack:
            return best
    return k
@dataclass
class Path:
    """Poses along a chain of primitives. xy (n, 2) m; yaw (n,) the way the vehicle faces, rad;
    seg_prim (n - 1,) index into prims of each segment; nodes[p] -> nodes[p + 1] is prims[p]."""
    xy: np.ndarray
    yaw: np.ndarray
    seg_prim: np.ndarray
    nodes: list
    prims: list
    reverse: list

    @staticmethod
    def empty() -> "Path":
        return Path(np.zeros((0, 2)), np.zeros(0), np.zeros(0, int), [], [], [])

    @staticmethod
    def from_plan(motion, nodes, prims, reverse) -> "Path":
        xy, yaw, seg = [], [], []
        for n, (node, prim, rev) in enumerate(zip(nodes, prims, reverse)):
            poses = prim_poses(motion, node, prim, rev)          # x, y, psi (facing)
            if n > 0:
                poses = poses[1:]                                 # shared with the previous end
            xy.append(poses[:, :2])
            yaw.append(psi_to_yaw(poses[:, 2]))
            seg += [n] * (len(poses) - (1 if n == 0 else 0))
        xy, yaw = np.concatenate(xy), np.concatenate(yaw)
        return Path(xy, yaw, np.array(seg, int), list(nodes), list(prims), list(reverse)).dedup()

    def dedup(self) -> "Path":
        """Drop zero-length segments (a primitive's first pose can repeat its start)."""
        if len(self.xy) < 2:
            return self
        keep = np.r_[True, np.hypot(*np.diff(self.xy, axis=0).T) > 1e-6]
        seg_keep = keep[1:]
        return Path(self.xy[keep], self.yaw[keep], self.seg_prim[seg_keep], self.nodes, self.prims, self.reverse)

    def __len__(self) -> int:
        return len(self.xy)

    def length(self) -> float:
        return float(np.hypot(*np.diff(self.xy, axis=0).T).sum()) if len(self) > 1 else 0.0

    def project(self, x: float, y: float, i0: int = 0, i1: int | None = None):
        """Closest point on segments [i0, i1): (distance, segment index, point xy)."""
        if len(self) < 2:
            if len(self) == 1:
                return float(math.hypot(x - self.xy[0, 0], y - self.xy[0, 1])), 0, self.xy[0].copy()
            return math.inf, 0, np.array([x, y])
        i1 = len(self) - 1 if i1 is None else min(i1, len(self) - 1)
        i0 = min(i0, i1 - 1)
        a, b = self.xy[i0:i1], self.xy[i0 + 1:i1 + 1]
        ab = b - a
        t = np.clip(((np.array([x, y]) - a) * ab).sum(1) / np.maximum((ab ** 2).sum(1), 1e-12), 0.0, 1.0)
        pts = a + t[:, None] * ab
        d = np.hypot(pts[:, 0] - x, pts[:, 1] - y)
        k = first_local_min(d)
        return float(d[k]), i0 + k, pts[k]

    def tail(self, seg: int, point: np.ndarray) -> "Path":
        """The path from `point` (on segment seg) onward."""
        return Path(np.vstack([point, self.xy[seg + 1:]]), np.r_[self.yaw[seg], self.yaw[seg + 1:]],
                    self.seg_prim[seg:], self.nodes, self.prims, self.reverse).dedup()

    def until_prim_end(self, p: int) -> "Path":
        """The path up to the end of primitive p."""
        n_seg = int((self.seg_prim <= p).sum())
        return Path(self.xy[:n_seg + 1], self.yaw[:n_seg + 1], self.seg_prim[:n_seg],
                    self.nodes[:p + 2], self.prims[:p + 1], self.reverse[:p + 1])

    def then(self, other: "Path") -> "Path":
        """This path followed by `other`, which starts at this path's last node."""
        if len(self) == 0:
            return other
        off = len(self.prims)
        return Path(np.vstack([self.xy, other.xy[1:]]), np.r_[self.yaw, other.yaw[1:]],
                    np.r_[self.seg_prim, other.seg_prim + off], self.nodes + other.nodes[1:],
                    self.prims + other.prims, self.reverse + other.reverse)

    def gear_run_end(self, seg: int) -> int:
        """Last segment index (inclusive) of the run of equal gear that contains segment seg."""
        if len(self.seg_prim) == 0:
            return seg
        rev = np.array([self.reverse[p] for p in self.seg_prim])
        change = np.flatnonzero(rev[seg:] != rev[seg])
        return int(seg + change[0] - 1) if len(change) else len(rev) - 1


def _first_gear_change(prefix: Path, found: Path) -> float:
    """Arc length from the start of prefix to the first gear change at or after the end of
    prefix (the junction with found, or inside found); inf if there is none."""
    rev = list(found.reverse)
    first = prefix.reverse[int(prefix.seg_prim[-1])] if len(prefix.seg_prim) else rev[0]
    s = prefix.length()
    if rev and rev[0] != first:
        return s
    seg_len = np.hypot(*np.diff(found.xy, axis=0).T)
    for q in range(1, len(rev)):
        if rev[q] != rev[q - 1]:
            return s + float(seg_len[found.seg_prim < q].sum())
    return math.inf


# ---- cost fields ------------------------------------------------------------------------------
class LoopCostField(CostField):
    """ssp's cost field plus the footprint check, when footprint_on (the bins carry footprint
    tables, footprint.attach), and the tilt check, when tilt is set (tilt.Params; the bins carry
    tilt tables, tilt.attach; zx, zy: the slope layers on this field's grid). exempt, tilt_exempt:
    cells (bool, this field's grid) the footprint check and the tilt check skip."""

    footprint_on = False
    exempt = None
    tilt = None
    tilt_exempt = None
    tilt_ends = None                     # tl.EndPoses: the tilt part of the heuristic
    zx = zy = None

    def set_tilt(self, params: "tl.Params", layers) -> None:
        self.tilt, self.zx, self.zy = params, layers.zx, layers.zy

    def evaluate(self, i, j, b):
        valid, cost = super().evaluate(i, j, b)
        if self.tilt is not None and valid.any():
            valid, cost = tl.check(self, i, j, b.extra["tilt"], valid, cost)
        if self.footprint_on and valid.any():
            valid &= ~fp.lethal(self, i, j, b.extra["fp"], self.exempt)
        return valid, cost

    def multiplier_lower_bound(self):
        mult, lethal = super().multiplier_lower_bound()
        rho = self.worst if self.source == "worst" else self.best_ub
        lethal = lethal | np.isnan(rho)          # NaN is lethal (ssp: rho < tau_lethal is False)
        if self.tilt is not None:                # in bands: the blocking reads a2 around each row
            for r0 in range(0, self.rows, 512):
                lethal[r0:r0 + 512] |= tl.heuristic_blocked(self, r0, r0 + 512)
        return mult, lethal


class CropCostField(LoopCostField):
    """The full cost field's settings over the perception stub's crop. Node indices stay global
    (PRMM columns, rows); cells outside the crop are invalid, so edges cannot leave it."""

    def __init__(self, full: CostField, lm: LocalMap):  # noqa: D107 (no super().__init__: no PRMM)
        self.__dict__.update(full.__dict__)
        self.oi, self.oj = lm.origin_col, lm.origin_row
        self.LG, self.LR = lm.rho_lg, lm.rho_lr
        self.rows, self.cols = lm.shape
        if lm.worst is not None:                     # views of the full map's layers
            self.worst, self.best_ub = lm.worst, lm.best_ub
        elif self.LG.size:
            self.worst = np.minimum(self.LG.min(0), self.LR.min(0))
            self.best_ub = np.minimum(self.LG.max(0), self.LR.max(0))
        else:
            self.worst = self.best_ub = np.zeros(lm.shape, np.float32)
        self.mu = lm.mu
        if full.tilt is not None:                    # views of the full map's slope layers
            r0, c0 = lm.origin_row, lm.origin_col
            self.zx = full.zx[r0:r0 + self.rows, c0:c0 + self.cols]
            self.zy = full.zy[r0:r0 + self.rows, c0:c0 + self.cols]
        if self.mu.size and self.mu.strides == (0, 0):     # one mu: a broadcast value, no array
            self.a_lim = np.broadcast_to(vehicle.lateral_accel_limit(self.vehicle, self.mu[:1, :1])
                                         .astype(np.float32), self.mu.shape)
        else:
            self.a_lim = vehicle.lateral_accel_limit(self.vehicle, self.mu).astype(np.float32)

    def evaluate(self, i, j, b):
        return super().evaluate(i - self.oi, j - self.oj, b)

    def node_ok(self, i, j, psi_deg) -> bool:
        return super().node_ok(i - self.oi, j - self.oj, psi_deg)

    def in_bounds(self, i, j) -> bool:
        return super().in_bounds(i - self.oi, j - self.oj)


# ---- the planner ------------------------------------------------------------------------------
@dataclass
class TickResult:
    status: str
    path: Path
    v_plan: float
    v_target: float
    v_measured: float
    stop_at_end: bool
    start: tuple = (-1, -1, -1)
    start_mode: str = ""
    plan_time_s: float = 0.0
    searches: int = 0
    expansions: int = 0
    rejected: int = 0
    start_exempt: int = 0               # lethal cells under the footprint at a search start, ignored
    tilt_exempt: int = 0                # CG cells the tilt check ignored at a search start
    tracking_error_m: float = math.nan
    goal_distance_m: float = math.nan
    extra: dict = field(default_factory=dict)


class LoopPlanner:
    def __init__(self, cfg: dict[str, Any], prmm, friction, start_mode: str = "snapped",
                 max_tracking_error_m: float = 1.0, lower_speed: bool = True, v_step_kmh: float = 5.0,
                 v_min_kmh: float = 5.0, cusp_tolerance_m: float = 0.3, lookahead_m: float = 4.0,
                 reuse_same_start: bool = False, v_meas_tolerance: float = 0.1, commit_decel: float = 2.0,
                 commit_margin_m: float = 0.3, commit_max_m: float = 3.5,
                 footprint: fp.Footprint | None = None, heuristic_cell_m: float = 1.0):
        if start_mode not in ("snapped", "committed"):
            raise ValueError(f"start_mode must be snapped or committed, not {start_mode!r}")
        self.cfg = cfg
        self.pc = cfg["planner"]
        self.start_mode = start_mode
        self.max_err = max_tracking_error_m
        self.cusp_tol = cusp_tolerance_m
        self.lookahead = lookahead_m
        self.reuse = reuse_same_start           # committed: skip the search while the start node is unchanged
        self.v_tol = v_meas_tolerance           # measured speed up to v_target + v_tol counts as v_target
        self.commit_decel = commit_decel        # committed: no new gear change within the stopping distance
        self.commit_margin = commit_margin_m
        self.commit_max = commit_max_m          # ... but the search start stays this close to the vehicle,
                                                # so the window stays inside the stub's crop
        self.motion, self.lattice_paths = lattice.load(cfg)     # built once, at v_target
        self.res = self.motion.res
        if abs(float(prmm.meta.cell_m) - self.res) > 1e-9:     # all node and cell indices use one size
            raise ValueError(f"PRMM cell size {prmm.meta.cell_m} m differs from the lattice resolution {self.res} m")
        self.full = cost_field(prmm, cfg, friction, LoopCostField)   # memory-mapped layers, no copy
        self.source = MapSource(prmm, friction)                     # for crops sent as bounds only
        self.heuristic_cell_m = heuristic_cell_m                     # block size of h_2D (heuristic.py)
        self.footprint = footprint                              # fp.Footprint or None
        self.footprint_entries = 0
        if footprint is not None:
            self.footprint_entries = fp.attach(self.motion, footprint, self.full.interp_params)
            self.full.footprint_on = True
        self.tilt_entries = 0
        if cfg.get("tilt", {}).get("enabled"):                   # tilt check (tilt.py)
            self.tilt_layers = tl.load_tilt(cfg)
            if self.tilt_layers.shape != tuple(prmm.shape):
                raise ValueError(f"slope layers {self.tilt_layers.shape} do not match the PRMM {prmm.shape}")
            self.full.set_tilt(tl.Params.from_cfg(cfg), self.tilt_layers)
            self.tilt_entries = tl.attach(self.motion, self.full.tilt.veh)
            self.full.tilt_ends = tl.EndPoses.from_motion(
                self.motion, self.full.tilt.veh, tl.H_SPEED_FACTOR * vehicle.speed_mps(cfg["vehicle"]),
                bool(self.pc.get("allow_reverse", True)))
        self.full.prepare(self.motion)
        self.speed = vehicle.speed_mps(cfg["vehicle"])          # speed the bins are prepared for
        self.v_target = self.speed
        v_min = v_min_kmh / 3.6
        steps = [self.v_target]
        while lower_speed and steps[-1] - v_step_kmh / 3.6 >= v_min - 1e-9:
            steps.append(steps[-1] - v_step_kmh / 3.6)
        self.targets = steps
        self.crop: CostField | None = None
        self.trapped: dict[float, tuple[set, set]] = {}         # per check speed (sets valid for one cost field)
        self.goal_m = None
        self.goal_ij = None
        self.h2d = None
        self.reset_plans()

    # -- goal ---------------------------------------------------------------------------------
    def set_goal(self, x: float, y: float) -> float:
        """Whole-map cost-to-go from the goal; returns the time it took."""
        t0 = time.perf_counter()
        gi, gj = int(round(x / self.res)), int(round(y / self.res))
        if not self.full.in_bounds(gi, gj):
            raise ValueError(f"goal ({x}, {y}) is outside the PRMM")
        self.goal_m, self.goal_ij = (x, y), (gi, gj)
        self.h2d = coarse_cost_to_go(self.full, self.goal_ij, self.heuristic_cell_m)
        self.trapped.clear()
        self.reset_plans()
        return time.perf_counter() - t0

    def reset_plans(self) -> None:
        self.published: Path | None = None     # path sent at the previous tick
        self.plan: Path | None = None          # last searched plan, for committed starts
        self.plan_seg = 0                      # vehicle progress on self.plan (segment index)
        self.goal_plan: Path | None = None
        self.goal_plan_v = None
        self.goal_seg = 0
        # reuse_same_start: (start, mode, v_plan) -> (plan or None, status) of searches already run.
        # The map is static, so the same start at the same speed gives the same result.
        self.cache: OrderedDict = OrderedDict()
        self.done = False

    # -- helpers ------------------------------------------------------------------------------
    def snap(self, x: float, y: float, yaw: float) -> tuple[int, int, int]:
        diff = np.abs(np.angle(np.exp(1j * (self.motion.angles - yaw))))
        return int(round(x / self.res)), int(round(y / self.res)), int(diff.argmin())

    def set_local_map(self, lm: LocalMap) -> None:
        if not lm.has_layers:                        # bounds only: the cells of the shared memory map
            lm = self.source.fill(lm)
        self.crop = CropCostField(self.full, lm)

    def _set_speed(self, v: float) -> None:
        if abs(v - self.speed) > 1e-9:
            self.full.set_speed(v, self.motion)      # also re-prepares the shared bins
            self.speed = v
        if self.crop is not None:                    # the crop carries the full field's settings
            self.crop.v2, self.crop.R_geom = self.full.v2, self.full.R_geom

    def _start_exempt(self, start):
        """Lethal cells under the footprint at the search start node, as a mask of the crop
        (None when there are none), and their number."""
        if self.footprint is None:
            return None, 0
        i, j, k = start
        ci, cj, _ = fp.cells_under(i, j, self.motion.angles[k], self.footprint.check, self.res)
        r, c = cj - self.crop.oj, ci - self.crop.oi
        ok = (r >= 0) & (r < self.crop.rows) & (c >= 0) & (c < self.crop.cols)
        r, c = r[ok], c[ok]
        bad = ~(self.crop.rho(r, c, psi_deg=np.full(len(r), float(self.motion.psi[k]))) >= self.crop.tau_lethal)  # NaN too
        if not bad.any():
            return None, 0
        mask = np.zeros((self.crop.rows, self.crop.cols), bool)
        mask[r[bad], c[bad]] = True
        return mask, int(bad.sum())

    def _tilt_exempt(self, start):
        """If the tilt margin at rest at the start pose is below the lethal margin, the CG cells
        within tilt.start_exempt_m of its CG, as a mask of the crop (else None), and their number."""
        P = self.crop.tilt
        if P is None:
            return None, 0
        i, j, k = start
        th = self.motion.angles[k]
        ci, cj = i + P.veh.a2 / self.res * math.cos(th), j + P.veh.a2 / self.res * math.sin(th)
        r0, c0 = int(round(cj)) - self.crop.oj, int(round(ci)) - self.crop.oi
        if not (0 <= r0 < self.crop.rows and 0 <= c0 < self.crop.cols):
            return None, 0
        m = tl.margin(float(self.crop.zx[r0, c0]), float(self.crop.zy[r0, c0]), float(self.crop.mu[r0, c0]),
                      math.cos(th), math.sin(th), 0.0, P.veh)
        if m >= P.m_lethal:
            return None, 0
        n = int(math.ceil(P.start_exempt_m / self.res))
        rr, cc = np.mgrid[-n:n + 1, -n:n + 1]
        disk = rr * rr + cc * cc <= n * n
        r, c = rr[disk] + r0, cc[disk] + c0
        ok = (r >= 0) & (r < self.crop.rows) & (c >= 0) & (c < self.crop.cols)
        mask = np.zeros((self.crop.rows, self.crop.cols), bool)
        mask[r[ok], c[ok]] = True
        return mask, int(ok.sum())

    def _search(self, start, v_check):
        self._set_speed(v_check)
        self.crop.exempt, n_exempt = self._start_exempt(start)
        self.crop.tilt_exempt, n_tilt = self._tilt_exempt(start)
        trapped, trapped_fwd = self.trapped.setdefault(round(v_check, 3), (set(), set()))
        r = ssp_plan(self.motion, self.crop, self.h2d, start, self.goal_ij, self.pc, trace=False,
                     trapped=trapped, trapped_fwd=trapped_fwd, escape_cf=self.full)
        self.crop.exempt = self.crop.tilt_exempt = None
        r.stats["tilt_exempt"] = n_tilt
        return r, n_exempt

    def _advance(self, path: Path, seg: int, x: float, y: float):
        """Monotone progress along a path: search the segments from seg up to lookahead metres on,
        within the current gear run; enter the next run only within cusp_tolerance of the cusp."""
        run_end = path.gear_run_end(seg)
        seg_len = np.hypot(*np.diff(path.xy, axis=0).T)
        far = seg + int(np.searchsorted(np.cumsum(seg_len[seg:]), self.lookahead)) + 1
        d, k, pt = path.project(x, y, seg, min(run_end, far) + 1)
        if k == run_end and run_end + 1 < len(path.seg_prim):
            cusp = path.xy[run_end + 1]
            if math.hypot(x - cusp[0], y - cusp[1]) <= self.cusp_tol:
                d, k, pt = path.project(x, y, run_end + 1, path.gear_run_end(run_end + 1) + 1)
        return d, k, pt

    def _remember(self, key, found, status, size: int = 64) -> None:
        self.cache[key] = (found, status)
        self.cache.move_to_end(key)
        while len(self.cache) > size:
            self.cache.popitem(last=False)

    def _plan_from(self, start, mode: str, v_floor: float, tot: dict):
        """Search from start at v_plan = max(v_floor, v_target); if that fails, at lower targets.
        Returns (path or None, v_plan, v_target used, status)."""
        status = "no_path"
        tried = set()
        for vt in self.targets:
            vp = max(v_floor, vt)
            if round(vp, 3) in tried:
                continue
            tried.add(round(vp, 3))
            key = (start, mode, round(vp, 3))
            hit = self.cache.get(key) if self.reuse and mode == "committed" else None
            if hit is not None:
                self.cache.move_to_end(key)
                found, status = hit
                if found is not None:
                    return found, vp, vt, status
                continue                                    # no plan at this speed: try the next lower
            r, n_exempt = self._search(start, vp)
            tot["searches"] += 1
            tot["expansions"] += r.stats["expansions"]
            tot["rejected"] += r.stats["rejected"]
            tot["start_exempt"] = max(tot["start_exempt"], n_exempt)
            tot["tilt_exempt"] = max(tot["tilt_exempt"], r.stats.get("tilt_exempt", 0))
            status = r.status
            if r.status in ("goal", "frontier") and r.prims:
                found = Path.from_plan(self.motion, r.nodes, r.prims, r.reverse)
                self._remember(key, found, r.status)
                return found, vp, vt, r.status
            if r.status == "no_path":
                self._remember(key, None, r.status)         # out of search budget (below) is not kept
            if r.status in ("time_cap", "expansion_cap"):
                break           # out of search budget, not "no plan": a slower retry would cost the same
        return None, None, self.targets[-1], status

    # -- one tick -----------------------------------------------------------------------------
    def tick(self, x: float, y: float, yaw: float, v: float, lm: LocalMap | None = None) -> TickResult:
        if lm is not None:
            self.set_local_map(lm)
        v_meas = abs(v)
        gx, gy = self.goal_m
        goal_d = math.hypot(x - gx, y - gy)
        err = self.published.project(x, y)[0] if self.published is not None and len(self.published) else math.nan
        base = dict(v_measured=v_meas, tracking_error_m=err, goal_distance_m=goal_d)

        if self.done or goal_d <= self.pc["goal_tolerance_m"]:
            self.done = True
            self.published = Path.empty()
            return TickResult("goal_reached", self.published, 0.0, self.v_target, stop_at_end=True, **base)

        if self.goal_plan is not None:
            d, k, pt = self._advance(self.goal_plan, self.goal_seg, x, y)
            if d <= self.max_err:
                self.goal_seg = k
                path = self.goal_plan.tail(k, pt)
                if path.length() < 0.3 and v_meas < 0.1:       # stopped at the end of the goal plan
                    self.done = True
                    self.published = Path.empty()
                    return TickResult("goal_reached", self.published, 0.0, self.v_target, stop_at_end=True, **base)
                self.published = path
                return TickResult("goal_plan", path, self.goal_plan_v, self.v_target, stop_at_end=True,
                                  start_mode=self.start_mode, **base)
            self.goal_plan = None

        # where the search starts, and what is driven before it
        prefix, rest, p, mode = None, None, -1, "snapped"
        if self.start_mode == "committed" and self.plan is not None:
            d, k, pt = self._advance(self.plan, self.plan_seg, x, y)
            if d <= self.max_err:
                self.plan_seg = k
                rest = self.plan.tail(k, pt)
                p = int(rest.seg_prim[0])
                mode = "committed"
        if mode == "snapped":
            self.plan = None

        # Measured speed within v_tol above the target counts as the target (speed noise on rough
        # ground would otherwise reject the lattice's tightest turns every other tick); above it,
        # rounded up to 0.05 m/s (fewer re-preparations of the bins).
        v_floor = 0.0 if v_meas <= self.v_target + self.v_tol else math.ceil(v_meas * 20.0) / 20.0
        reach = v_meas * v_meas / (2.0 * self.commit_decel) + self.commit_margin
        t0 = time.perf_counter()
        tot = {"searches": 0, "expansions": 0, "rejected": 0, "start_exempt": 0, "tilt_exempt": 0}
        while True:
            if mode == "committed":
                prefix = rest.until_prim_end(p)
                start = tuple(rest.nodes[p + 1])
            else:
                start = self.snap(x, y, yaw)
            found, v_plan, v_tgt, status = self._plan_from(start, mode, v_floor, tot)
            # A gear change closer than the vehicle can stop for: commit one more primitive of the
            # current plan and search again (the sim's vehicle stops instantly and needs no such rule).
            if (found is not None and mode == "committed" and p + 1 < len(rest.prims)
                    and _first_gear_change(prefix, found) < reach
                    and rest.until_prim_end(p + 1).length() <= self.commit_max):
                p += 1
                continue
            break
        dt = time.perf_counter() - t0
        stats = dict(start=start, start_mode=mode, plan_time_s=dt, **tot)

        if found is not None:
            path = prefix.then(found) if prefix is not None else found
            if self.start_mode == "committed":
                self.plan, self.plan_seg = path, 0
            if status == "goal":
                self.goal_plan, self.goal_plan_v, self.goal_seg = path, v_plan, 0
            self.published = path
            return TickResult(status, path, v_plan, v_tgt, stop_at_end=(status == "goal"), **stats, **base)

        # No plan: finish the primitive the vehicle is on, then stop.
        if prefix is not None:
            path = prefix
        elif self.published is not None and len(self.published) > 1:
            _, k, pt = self.published.project(x, y, 0, None)
            path = self.published.tail(k, pt).until_prim_end(int(self.published.seg_prim[k]))
        else:
            path = Path.empty()
        self.published = path
        return TickResult(status, path, self.targets[-1], self.targets[-1], stop_at_end=True, **stats, **base)
