"""Conversions between ROS messages and the loop's plain data (numpy)."""

from __future__ import annotations

import array
import math

import numpy as np
from geometry_msgs.msg import PoseStamped
from nav_msgs.msg import Odometry
from nav_msgs.msg import Path as PathMsg
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy

from lattice_loop_msgs.msg import LocalMap as LocalMapMsg

from .maps import LocalMap

# Loop topics carry one message per tick: reliable and transient-local, so a node that starts
# late (the planner needs a few seconds for the heuristic) still gets the current tick's message.
# Receivers drop stamps they have already handled.
TICK = QoSProfile(depth=5, reliability=ReliabilityPolicy.RELIABLE, durability=DurabilityPolicy.TRANSIENT_LOCAL)
RELIABLE = TICK
LATCHED = TICK


def stamp_ns(stamp) -> int:
    return stamp.sec * 1_000_000_000 + stamp.nanosec


def stamp_s(stamp) -> float:
    return stamp.sec + stamp.nanosec * 1e-9


def yaw_of(q) -> float:
    return math.atan2(2.0 * (q.w * q.z + q.x * q.y), 1.0 - 2.0 * (q.y * q.y + q.z * q.z))


def rpy_of(q) -> tuple[float, float, float]:
    roll = math.atan2(2.0 * (q.w * q.x + q.y * q.z), 1.0 - 2.0 * (q.x * q.x + q.y * q.y))
    pitch = math.asin(max(-1.0, min(1.0, 2.0 * (q.w * q.y - q.z * q.x))))
    return roll, pitch, yaw_of(q)


def set_yaw(q, yaw: float) -> None:
    q.x, q.y, q.z, q.w = 0.0, 0.0, math.sin(yaw / 2.0), math.cos(yaw / 2.0)


def state_of(m: Odometry) -> dict:
    """Pose and twist of base_link: x, y, z (map), roll, pitch, yaw, v (signed forward speed,
    body x), vy (body y), wz (yaw rate)."""
    p, q, tw = m.pose.pose.position, m.pose.pose.orientation, m.twist.twist
    roll, pitch, yaw = rpy_of(q)
    return {"t": stamp_s(m.header.stamp), "ns": stamp_ns(m.header.stamp), "x": p.x, "y": p.y, "z": p.z,
            "roll": roll, "pitch": pitch, "yaw": yaw, "v": tw.linear.x, "vy": tw.linear.y, "wz": tw.angular.z}


def _f32(a: np.ndarray) -> array.array:
    out = array.array("f")
    out.frombytes(np.ascontiguousarray(a, dtype=np.float32).tobytes())
    return out


def local_map_to_msg(lm: LocalMap, header) -> LocalMapMsg:
    m = LocalMapMsg()
    m.header = header
    m.cell_m = float(lm.cell_m)
    m.origin_col, m.origin_row = int(lm.origin_col), int(lm.origin_row)
    m.rows, m.cols = int(lm.shape[0]), int(lm.shape[1])
    m.headings_deg = _f32(lm.headings)
    if lm.has_layers:                   # else the bounds only (empty layers)
        m.rho_lg = _f32(lm.rho_lg)
        m.rho_lr = _f32(lm.rho_lr)
        m.mu = _f32(lm.mu)
    return m


def local_map_from_msg(m: LocalMapMsg) -> LocalMap:
    n = len(m.headings_deg)
    shape = (n, m.rows, m.cols)
    if len(m.mu) == 0 and m.rows * m.cols > 0:          # bounds only: the planner fills the layers
        return LocalMap(stamp_s(m.header.stamp), m.cell_m, m.origin_col, m.origin_row,
                        np.frombuffer(m.headings_deg, np.float32).copy(), None, None, None, m.rows, m.cols)
    return LocalMap(stamp_s(m.header.stamp), m.cell_m, m.origin_col, m.origin_row,
                    np.frombuffer(m.headings_deg, np.float32).copy(),
                    np.frombuffer(m.rho_lg, np.float32).reshape(shape),
                    np.frombuffer(m.rho_lr, np.float32).reshape(shape),
                    np.frombuffer(m.mu, np.float32).reshape(shape[1:]))


def path_to_msg(xy: np.ndarray, yaw: np.ndarray, header) -> PathMsg:
    """Poses with the orientation the vehicle faces (a reverse stretch points against the
    direction of travel, as in Nav2's smac planners). No gear field."""
    msg = PathMsg()
    msg.header = header
    for (x, y), th in zip(xy, yaw):
        ps = PoseStamped()
        ps.header = header
        ps.pose.position.x, ps.pose.position.y = float(x), float(y)
        set_yaw(ps.pose.orientation, float(th))
        msg.poses.append(ps)
    return msg


def path_from_msg(msg: PathMsg) -> tuple[np.ndarray, np.ndarray]:
    xy = np.array([[p.pose.position.x, p.pose.position.y] for p in msg.poses]).reshape(-1, 2)
    yaw = np.array([yaw_of(p.pose.orientation) for p in msg.poses])
    return xy, yaw


def declare(node, name: str, default):
    """Declare a parameter that accepts any type and return it cast to the default's type
    (a launch argument "120" arrives as an int where 120.0 is meant)."""
    from rcl_interfaces.msg import ParameterDescriptor
    v = node.declare_parameter(name, default, ParameterDescriptor(dynamic_typing=True)).value
    if default is None or v is None or isinstance(default, bool):
        return v
    return type(default)(v)
