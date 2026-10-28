"""Path tracking without ROS: pure pursuit on the rear-axle centre, PID on the true speed.

Gear: nav_msgs/Path has no gear field. A path pose faces the way the vehicle faces, so a segment
is driven forward when it points along the facing direction and in reverse when it points
against it (gear = sign of the dot product). The path is split into runs of one gear; the
vehicle tracks the first run, stops at its end if another run (a cusp) or a stop follows, then
switches gear.

Steering: the lookahead point lies Ld = clamp(lookahead_min + lookahead_gain |v|) ahead of the
vehicle's projection on the run (beyond the run's end, on the extension of its last segment).
The rear-axle arc through it, tangent to the heading, has curvature kappa = 2 y_l / (x_l^2 + y_l^2)
in the vehicle frame; this holds for a point behind the vehicle too, so the same formula reverses.
The command is linear.x = v, angular.z = v kappa (the Ackermann plugin turns v / omega into a
steering angle), with |kappa| <= tan(delta_max) / L. An inner loop on curvature commands
kappa_des + K (kappa_des - kappa_measured), kappa_measured = yaw rate / v (low-passed): the
plugin's steering lags its target by about 1 s at its default gain, and slip widens turns.

Speed: the reference is the planner's target speed, never above its cap (v_plan), lowered to
v_rev_max in reverse, to sqrt(2 a_brake d) within braking distance d of a stop, and so that the
vehicle reaches every point of the path ahead no faster than sqrt(a_lat_max / kappa) there (tight
arcs at full speed need full lock, which leaves no steering to correct errors). A PID on the true speed (in the gear's
direction) corrects for slope and slip; the command never exceeds the cap.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np


@dataclass
class TrackerParams:
    wheelbase_m: float = 2.04178
    max_steer_deg: float = 20.0
    lookahead_min_m: float = 1.5
    lookahead_gain_s: float = 0.25
    lookahead_max_m: float = 6.0
    v_rev_max: float = 2.0          # reverse speed limit [m/s]
    a_brake: float = 2.0            # deceleration planned for stops [m/s^2] (the plugin allows 3)
    stop_tol_m: float = 0.10        # a stop point closer than this counts as reached
    cusp_speed: float = 0.25        # switch gear at a cusp only below this speed [m/s]
    a_lat_max: float = 2.5          # curvature speed limit: v <= sqrt(a_lat_max / kappa) on the path ahead
    preview_m: float = 15.0         # how far ahead the curvature limit looks [m]
    steer_feedback: float = 0.0     # K: command kappa_des + K (kappa_des - kappa_measured); 0 = off
    kappa_filter_s: float = 0.1     # time constant of the low-pass on kappa_measured = yaw rate / v [s]
    kp: float = 0.5
    ki: float = 0.4
    i_max: float = 2.0              # integral clamp [m/s]


@dataclass
class TrackerOutput:
    v_cmd: float
    kappa: float
    gear: int
    v_ref: float
    lookahead_m: float = 0.0
    cross_track_m: float = 0.0
    heading_error_rad: float = 0.0
    remaining_m: float = 0.0
    target: tuple = (math.nan, math.nan)
    debug: dict = field(default_factory=dict)


def first_local_min(d: np.ndarray, slack: float = 0.05) -> int:
    """First local minimum of distances along the path (a path can pass near the vehicle again
    later: a parallel lane, a retraced reverse stretch)."""
    best = 0
    for i in range(1, len(d)):
        if d[i] < d[best]:
            best = i
        elif d[i] > d[best] + slack:
            return best
    return int(d.argmin())


def wrap(a):
    return (a + math.pi) % (2.0 * math.pi) - math.pi


def gear_runs(xy: np.ndarray, yaw: np.ndarray) -> list[tuple[int, int, int]]:
    """[(first segment, last segment, gear)] for a pose path."""
    d = np.diff(xy, axis=0)
    fwd = d[:, 0] * np.cos(yaw[:-1]) + d[:, 1] * np.sin(yaw[:-1]) >= 0.0
    short = np.hypot(d[:, 0], d[:, 1]) < 0.01          # direction undefined: take the next segment's gear
    for i in range(len(fwd) - 2, -1, -1):
        if short[i]:
            fwd[i] = fwd[i + 1]
    runs, start = [], 0
    for i in range(1, len(fwd) + 1):
        if i == len(fwd) or fwd[i] != fwd[start]:
            runs.append((start, i - 1, 1 if fwd[start] else -1))
            start = i
    return runs


class PathTracker:
    def __init__(self, p: TrackerParams | None = None):
        self.p = p or TrackerParams()
        self.kappa_max = math.tan(math.radians(self.p.max_steer_deg)) / self.p.wheelbase_m
        self.integral = 0.0
        self.gear = 0
        self.cusp = None            # the last cusp switched at
        self.kappa_meas = 0.0       # filtered yaw rate / v

    def reset(self):
        self.integral = 0.0

    def stop(self, v: float) -> TrackerOutput:
        self.integral = 0.0
        return TrackerOutput(0.0, 0.0, 0, 0.0, debug={"reason": "no path"})

    def update(self, x: float, y: float, yaw: float, v: float, xy: np.ndarray, pyaw: np.ndarray,
               cap: float, stop_at_end: bool, dt: float, v_target: float = 0.0,
               yaw_rate: float | None = None) -> TrackerOutput:
        p = self.p
        if yaw_rate is not None and abs(v) > 0.5:
            a = min(1.0, dt / max(p.kappa_filter_s, 1e-6))
            self.kappa_meas += a * (yaw_rate / v - self.kappa_meas)
        if len(xy) < 2 or cap <= 0.0:
            return self.stop(v)
        runs = gear_runs(xy, pyaw)
        seg_len = np.hypot(*np.diff(xy, axis=0).T)
        s = np.r_[0.0, np.cumsum(seg_len)]

        def project(a, b):
            """Closest point on segments a..b: (distance, segment, t, arc length)."""
            A, B = xy[a:b + 1], xy[a + 1:b + 2]
            AB = B - A
            t = np.clip(((np.array([x, y]) - A) * AB).sum(1) / np.maximum((AB ** 2).sum(1), 1e-12), 0, 1)
            P = A + t[:, None] * AB
            d = np.hypot(P[:, 0] - x, P[:, 1] - y)
            k = first_local_min(d)
            return float(d[k]), a + k, float(t[k]), float(s[a + k] + t[k] * seg_len[a + k])

        r = 0
        d, k, t, s_p = project(*runs[0][:2])
        remaining = s[runs[0][1] + 1] - s_p
        if len(runs) > 1:
            cusp = xy[runs[0][1] + 1]
            # A cusp already passed: skip the run that ends there (the path may still start before it).
            passed = self.cusp is not None and math.hypot(cusp[0] - self.cusp[0], cusp[1] - self.cusp[1]) < 0.3
            # At a cusp: once (nearly) stopped at the end of the run, drive the next one.
            if passed or (remaining < p.stop_tol_m + 0.15 and abs(v) < p.cusp_speed):
                self.cusp = (float(cusp[0]), float(cusp[1]))
                r = 1
                d, k, t, s_p = project(*runs[1][:2])
                remaining = s[runs[1][1] + 1] - s_p
            elif not passed:
                self.cusp = None    # the path no longer goes back to the remembered cusp
        else:
            self.cusp = None
        a, b, gear = runs[r]
        stop_ahead = (r + 1 < len(runs)) or stop_at_end

        # lookahead point on the run, or on the extension of its last segment
        Ld = min(max(p.lookahead_min_m + p.lookahead_gain_s * abs(v), p.lookahead_min_m), p.lookahead_max_m)
        s_t = s_p + Ld
        s_end = s[b + 1]
        if s_t <= s_end:
            j = min(int(np.searchsorted(s, s_t, side="right")) - 1, b)
            u = (s_t - s[j]) / max(seg_len[j], 1e-9)
            tx, ty = xy[j] + u * (xy[j + 1] - xy[j])
        else:
            dirv = (xy[b + 1] - xy[b]) / max(seg_len[b], 1e-9)
            tx, ty = xy[b + 1] + (s_t - s_end) * dirv
        c, sn = math.cos(yaw), math.sin(yaw)
        xl = c * (tx - x) + sn * (ty - y)
        yl = -sn * (tx - x) + c * (ty - y)
        kappa_des = 2.0 * yl / max(xl * xl + yl * yl, 1e-6)
        kappa_des = max(-self.kappa_max, min(self.kappa_max, kappa_des))
        # Curvature loop: the plugin's steering follows its target with a lag (about 1 s at its
        # default gain) and tire slip widens turns; feeding back the measured path curvature
        # speeds up the response and removes the steady-state error, up to full lock.
        kappa = kappa_des
        if p.steer_feedback > 0.0 and yaw_rate is not None and abs(v) > 0.5:
            kappa = kappa_des + p.steer_feedback * (kappa_des - self.kappa_meas)
        kappa = max(-self.kappa_max, min(self.kappa_max, kappa))

        # signed cross-track error (left of the path's direction of travel positive) and heading error
        seg = xy[k + 1] - xy[k]
        cross = (seg[0] * (y - xy[k][1]) - seg[1] * (x - xy[k][0])) / max(seg_len[k], 1e-9)
        head_err = wrap(yaw - pyaw[k])

        # speed reference: the target speed, never above the cap (v_plan >= v_target; tracking the
        # cap itself would keep any overshoot, since the planner raises the cap to the measured speed)
        v_cap = cap if gear > 0 else min(cap, p.v_rev_max)
        v_ref = min(v_cap, v_target) if v_target > 0 else v_cap
        if stop_ahead:
            d_stop = remaining - p.stop_tol_m
            v_ref = 0.0 if d_stop <= 0.0 else min(v_ref, math.sqrt(2.0 * p.a_brake * d_stop))
        v_curve = self.curvature_limit(xy, s, seg_len, k, b, s_p)
        v_ref = min(v_ref, v_curve)
        if gear != self.gear:
            self.integral = 0.0
            self.gear = gear
        if v_ref <= 0.0:
            self.integral = 0.0
            v_mag = 0.0
        else:
            e = v_ref - gear * v
            self.integral = max(-p.i_max, min(p.i_max, self.integral + e * dt))
            v_mag = v_ref + p.kp * e + p.ki * self.integral
            if v_mag > v_cap:                       # never above the cap; stop integrating upward
                v_mag = v_cap
                self.integral = min(self.integral, max(0.0, (v_cap - v_ref - p.kp * e) / max(p.ki, 1e-9)))
            v_mag = max(0.0, v_mag)
        return TrackerOutput(gear * v_mag, kappa, gear, v_ref, Ld, cross, head_err, remaining, (tx, ty),
                             debug={"run": r, "runs": len(runs), "v_curve": v_curve})

    def curvature_limit(self, xy, s, seg_len, k, b, s_p) -> float:
        """Speed at which the vehicle can still slow down, at a_brake, to sqrt(a_lat_max / kappa)
        at every point of the run up to preview_m ahead. Curvature from the change of the
        segments' direction over about 0.5 m. inf when a_lat_max <= 0."""
        p = self.p
        if p.a_lat_max <= 0.0 or b - k < 2:
            return math.inf
        j1 = min(b, int(np.searchsorted(s, s_p + p.preview_m)))
        d = np.diff(xy[k:j1 + 2], axis=0)
        th = np.unwrap(np.arctan2(d[:, 1], d[:, 0]))
        L = seg_len[k:j1 + 1]
        if len(th) < 3:
            return math.inf
        w = 5
        dth = np.abs(th[w:] - th[:-w]) if len(th) > w else np.abs(th[-1:] - th[:1])
        ds = (np.convolve(L, np.ones(w), 'valid')[:len(dth)] if len(L) > w else np.array([L.sum()]))
        kap = dth / np.maximum(ds, 1e-6)
        dist = np.maximum(s[k:k + len(kap)] - s_p, 0.0)
        v_ok = np.sqrt(p.a_lat_max / np.maximum(kap, 1e-6))
        return float(np.min(np.sqrt(v_ok ** 2 + 2.0 * p.a_brake * dist)))
