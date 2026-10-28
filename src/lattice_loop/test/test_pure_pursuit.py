"""Pure pursuit + speed PID on a kinematic bicycle, without ROS: forward, reverse, cusp."""

import math

import numpy as np

from lattice_loop.pure_pursuit import PathTracker, gear_runs


def bicycle(x, y, yaw, v, v_cmd, kappa, dt, L=2.04178, a_max=3.0):
    dv = max(-a_max * dt, min(a_max * dt, v_cmd - v))
    v += dv
    yaw += v * kappa * dt
    return x + v * math.cos(yaw) * dt, y + v * math.sin(yaw) * dt, yaw, v


def drive(xy, yaw_path, x, y, yaw, cap=3.0, steps=600, dt=0.05, stop=True):
    tr = PathTracker()
    v = 0.0
    log = []
    for _ in range(steps):
        out = tr.update(x, y, yaw, v, xy, yaw_path, cap, stop, dt)
        for _ in range(10):
            x, y, yaw, v = bicycle(x, y, yaw, v, out.v_cmd, out.kappa, dt / 10)
        log.append((x, y, yaw, v, out.gear, out.cross_track_m))
    return np.array(log)


def straight(length, step=0.1, yaw=0.0, reverse=False):
    s = np.arange(0.0, length + 1e-9, step)
    d = -1.0 if reverse else 1.0
    xy = np.c_[d * s * math.cos(yaw), d * s * math.sin(yaw)]
    return xy, np.full(len(s), yaw)


def test_gear_runs():
    xy, yaw = straight(2.0)
    assert gear_runs(xy, yaw) == [(0, len(xy) - 2, 1)]
    xy, yaw = straight(2.0, reverse=True)
    assert gear_runs(xy, yaw) == [(0, len(xy) - 2, -1)]


def test_forward_converges_and_stops():
    xy, yaw = straight(20.0)
    log = drive(xy, yaw, 0.0, 0.5, 0.0)
    assert abs(log[-1, 1]) < 0.05                 # back on the line
    assert abs(log[-1, 0] - 20.0) < 0.3           # stopped at the end
    assert abs(log[-1, 3]) < 0.05


def test_reverse_converges_and_stops():
    xy, yaw = straight(10.0, reverse=True)        # facing +x, driving towards -x
    log = drive(xy, yaw, 0.0, 0.4, 0.0)
    assert (log[:, 4] == -1).sum() > 10
    assert abs(log[-1, 1]) < 0.05
    assert abs(log[-1, 0] + 10.0) < 0.3
    assert log[:, 3].min() >= -2.0 - 1e-6           # reverse speed limit


def test_cusp():
    f_xy, f_yaw = straight(6.0)
    b_xy = np.c_[6.0 - np.arange(0.1, 4.0 + 1e-9, 0.1), np.zeros(40)]
    xy = np.vstack([f_xy, b_xy])
    yaw = np.zeros(len(xy))
    log = drive(xy, yaw, 0.0, 0.0, 0.0)
    assert log[:, 0].max() > 5.7                   # reached the cusp
    assert (log[:, 4] == -1).any()                 # then reversed
    assert abs(log[-1, 0] - 2.0) < 0.3             # and stopped at the end
