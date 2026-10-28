"""PRMM -> edge validity and edge cost (plan.md 4-5).

rho~(x, y, psi):
  worst   : min over data headings of min(rho_lg, rho_lr)            (Fan Eq. 11 as a margin)
  heading : min(rho_lg(psi), rho_lr(psi)), each channel interpolated in psi mod 180

Edge (primitive applied at a node), over every cell k it crosses (ds_k = length inside the cell):
  invalid if any cell is off the map or has rho_k < tau_lethal, or, when the checks are on,
    geometric_check: kappa_k > 1 / R_geom, R_geom from model 1a (kinematic) or 1b (steady-state)
    dynamic_check:   v^2 kappa_k > min(mu_k g, a_y^T): the cell slides (model 2) or rolls over (model 3)
  cost C = sum_k ds_k * (1 + w * phi(rho_k))
  tau_lethal = tau_safe - lambda * (tau_safe - tau_min)
  phi(rho)   = clamp((tau_safe - rho) / (tau_safe - tau_min), 0, 1) ** p
lambda = 0 makes every allowed cell cost ds: binary obstacles at tau_safe plus length.
"""

from __future__ import annotations

from typing import Any

import numpy as np

from .friction import FrictionMap
from .lattice import BinBatch, MotionTable, Prim
from . import vehicle


class CostField:
    def __init__(self, prmm, cf: dict[str, Any], friction: FrictionMap, v: dict[str, Any]):
        self.cell_m = prmm.meta.cell_m
        self.H = np.array(prmm.headings, dtype=float)
        self.LG = np.stack([prmm.rho_lg(h) for h in prmm.headings]).astype(np.float32)
        self.LR = np.stack([prmm.rho_lr(h) for h in prmm.headings]).astype(np.float32)
        self.rows, self.cols = self.LG.shape[1:]
        self.worst = np.minimum(self.LG.min(0), self.LR.min(0))
        # Upper bound of rho over every psi (interpolation cannot exceed the channel maxima).
        self.best_ub = np.minimum(self.LG.max(0), self.LR.max(0))

        self.source = cf["map_source"]
        self.interp = cf["heading_interp"]
        # Which way the PRMM's heading index turns. psi (ssp's heading everywhere) is CW from +y;
        # "ccw_from_x" reads the data at 90 - psi, i.e. at the lattice/ROS yaw.
        self.prmm_heading = cf.get("prmm_heading", "cw_from_y")
        if self.prmm_heading not in ("cw_from_y", "ccw_from_x"):
            raise ValueError(f"prmm_heading must be cw_from_y or ccw_from_x, not {self.prmm_heading!r}")
        if self.source not in ("worst", "heading"):
            raise ValueError(f"map_source must be worst or heading, not {self.source!r}")
        if self.interp not in ("linear", "conservative"):
            raise ValueError(f"heading_interp must be linear or conservative, not {self.interp!r}")
        self.tau_safe = float(cf["tau_safe"])
        self.tau_min = float(cf["tau_min"])
        self.lam = float(cf["risk_lambda"])
        if not 0.0 <= self.lam <= 1.0:
            raise ValueError("risk_lambda must be in [0, 1]")
        self.w = float(cf["risk_weight"])
        self.p = float(cf["risk_power"])
        self.tau_lethal = self.tau_safe - self.lam * (self.tau_safe - self.tau_min)

        self.mu = friction.mu
        if self.mu.shape != (self.rows, self.cols):
            raise ValueError("friction map does not match the PRMM grid")
        self.vehicle = v
        self.v2 = vehicle.speed_mps(v) ** 2
        self.g = v["gravity_mps2"]

        # Lateral feasibility (ssp/vehicle.py). R_geom is computed whether or not the check is on,
        # so the inspector and the metrics can show what it would reject.
        self.geometric = bool(cf["geometric_check"])
        self.geometric_model = cf["geometric_model"]
        self.R_geom = vehicle.geometric_radius(v, self.geometric_model)
        self.dynamic = bool(cf["dynamic_check"])
        self.a_rollover = vehicle.rollover_accel(v)
        self.a_lim = vehicle.lateral_accel_limit(v, self.mu).astype(np.float32)   # per cell

    # ---- rho lookups ---------------------------------------------------------------------
    def interp_params(self, psi_deg):
        p = np.asarray(psi_deg, dtype=float)
        if self.prmm_heading == "ccw_from_x":
            p = 90.0 - p
        p = np.mod(p, 180.0)   # psi and psi + 180 share data
        idx = np.clip(np.searchsorted(self.H, p, side="right") - 1, 0, len(self.H) - 2)
        w = (p - self.H[idx]) / (self.H[idx + 1] - self.H[idx])
        return idx, w

    def channels_heading(self, r, c, idx, w, interp=None):
        interp = interp or self.interp
        a_lg, b_lg = self.LG[idx, r, c], self.LG[idx + 1, r, c]
        a_lr, b_lr = self.LR[idx, r, c], self.LR[idx + 1, r, c]
        if interp == "linear":
            return a_lg * (1 - w) + b_lg * w, a_lr * (1 - w) + b_lr * w
        return np.minimum(a_lg, b_lg), np.minimum(a_lr, b_lr)

    def rho(self, r, c, psi_deg=None, idx=None, w=None, source=None):
        source = source or self.source
        if source == "worst":
            return self.worst[r, c]
        if idx is None:
            idx, w = self.interp_params(psi_deg)
        lg, lr = self.channels_heading(r, c, idx, w)
        return np.minimum(lg, lr)

    def phi(self, rho):
        return np.clip((self.tau_safe - rho) / (self.tau_safe - self.tau_min), 0.0, 1.0) ** self.p

    def multiplier_lower_bound(self) -> np.ndarray:
        """Per-cell (1 + w phi) at the most permissive heading, and the lethal mask. For the heuristic."""
        rho = self.worst if self.source == "worst" else self.best_ub
        return 1.0 + self.w * self.phi(rho), rho < self.tau_lethal

    def in_bounds(self, i, j) -> bool:
        return 0 <= j < self.rows and 0 <= i < self.cols

    def node_ok(self, i, j, psi_deg) -> bool:
        if not self.in_bounds(i, j):
            return False
        return bool(self.rho(j, i, psi_deg) >= self.tau_lethal)

    # ---- edges ---------------------------------------------------------------------------
    def too_tight(self, kappa):
        """Curvature beyond the geometric model's radius (0.1 % slack for the polyline estimate of kappa)."""
        return np.asarray(kappa) > (1.0 + 1e-3) / self.R_geom

    def set_speed(self, speed_mps: float, motion: MotionTable | None = None) -> None:
        """Check edges at another speed: v^2 for the dynamic check and, for model 1b, R_geom.
        The lattice is unchanged (built at vehicle.speed_kmh). Call prepare(motion) afterwards,
        or pass motion here."""
        self.v2 = float(speed_mps) ** 2
        self.R_geom = vehicle.geometric_radius({**self.vehicle, "speed_kmh": float(speed_mps) * 3.6},
                                               self.geometric_model)
        if motion is not None:
            self.prepare(motion)

    def checks(self) -> dict[str, Any]:
        return {"geometric_check": self.geometric, "geometric_model": self.geometric_model,
                "R_geom_m": self.R_geom, "dynamic_check": self.dynamic, "a_rollover_mps2": self.a_rollover}

    def prepare(self, motion: MotionTable) -> None:
        for b in motion.all_batches():
            b.extra["interp"] = self.interp_params(b.psi)
            b.extra["a_lat"] = self.v2 * b.kappa
            b.extra["too_tight"] = self.too_tight(b.kappa)

    def evaluate(self, i: int, j: int, b: BinBatch):
        """All primitives of bin b applied at node (i, j): (valid[n_prims], cost[n_prims])."""
        if not b.prims:
            return np.zeros(0, bool), np.zeros(0)
        r = j + b.dj
        c = i + b.di
        inb = (r >= 0) & (r < self.rows) & (c >= 0) & (c < self.cols)
        rc = np.clip(r, 0, self.rows - 1)
        cc = np.clip(c, 0, self.cols - 1)
        idx, w = b.extra["interp"]
        rho = self.rho(rc, cc, idx=idx, w=w)
        bad = ~inb | (rho < self.tau_lethal)
        if self.geometric:
            bad |= b.extra["too_tight"]
        if self.dynamic:
            bad |= b.extra["a_lat"] > self.a_lim[rc, cc] + 1e-9
        invalid = np.logical_or.reduceat(bad, b.starts)
        cost = np.add.reduceat(b.ds * (1.0 + self.w * self.phi(rho)), b.starts)
        return ~invalid, cost

    def edge_detail(self, i: int, j: int, prim: Prim, b: BinBatch) -> list[dict[str, float]]:
        """Per-cell breakdown of one edge (every cell it crosses, in order), for the cost inspector."""
        sel = b.prim_of == b.prims.index(prim)
        r = j + b.dj[sel]
        c = i + b.di[sel]
        out, running = [], 0.0
        idx, w = self.interp_params(b.psi[sel])
        for n in range(int(sel.sum())):
            rr, cc = int(r[n]), int(c[n])
            row = {"k": n + 1, "x_m": float(cc * self.cell_m), "y_m": float(rr * self.cell_m),
                   "psi_deg": float(b.psi[sel][n]), "ds_m": float(b.ds[sel][n])}
            if not (0 <= rr < self.rows and 0 <= cc < self.cols):
                row.update(inside=False)
                out.append(row)
                continue
            lg, lr = self.channels_heading(rr, cc, idx[n], w[n])
            rho = float(self.worst[rr, cc]) if self.source == "worst" else float(min(lg, lr))
            phi = float(self.phi(rho))
            kappa = float(b.kappa[sel][n])
            a_lat = float(b.extra["a_lat"][sel][n])
            a_lim = float(self.a_lim[rr, cc])
            term = row["ds_m"] * (1.0 + self.w * phi)
            running += term
            row.update(inside=True, rho_lg=float(lg), rho_lr=float(lr), rho_worst=float(self.worst[rr, cc]),
                       rho=rho, phi=phi, mu=float(self.mu[rr, cc]),
                       R_m=(1.0 / kappa if kappa > 1e-9 else None), a_lat=a_lat, a_lim=a_lim,
                       a_lim_by="rollover" if self.a_rollover < self.mu[rr, cc] * self.g else "friction",
                       lethal=bool(rho < self.tau_lethal),
                       too_tight=bool(self.too_tight(kappa)), over_accel=bool(a_lat > a_lim + 1e-9),
                       term=term, running=running)
            out.append(row)
        return out

    # ---- ground truth for metrics --------------------------------------------------------
    def truth(self, x_m, y_m, psi_deg):
        """Heading-aware (linear) and worst rho at world points, independent of the planner's source."""
        r = np.clip(np.rint(np.asarray(y_m) / self.cell_m).astype(int), 0, self.rows - 1)
        c = np.clip(np.rint(np.asarray(x_m) / self.cell_m).astype(int), 0, self.cols - 1)
        idx, w = self.interp_params(psi_deg)
        lg, lr = self.channels_heading(r, c, idx, w, interp="linear")
        return np.minimum(lg, lr), self.worst[r, c]
