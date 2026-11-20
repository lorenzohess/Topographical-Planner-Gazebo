"""Controller node: pure pursuit + speed PID (lattice_loop.pure_pursuit), once per tick.

    sub /vehicle/state       nav_msgs/Odometry
    sub /planner/path        nav_msgs/Path (orientation = facing; the gear is inferred)
    sub /planner/speed_cap   lattice_loop_msgs/SpeedCap
    pub /cmd_vel             geometry_msgs/TwistStamped: linear.x = v, angular.z = v * kappa, the stamp of the
                             tick (the stepper waits until Gazebo has the command of the tick)
    pub /controller/debug    lattice_loop_msgs/ControllerDebug
    pub /controller/ack      std_msgs/Header: this tick's stamp, after /cmd_vel (the stepper waits for it)
"""

from __future__ import annotations

import math

import rclpy
from geometry_msgs.msg import TwistStamped
from nav_msgs.msg import Odometry
from nav_msgs.msg import Path as PathMsg
from rclpy.node import Node
from std_msgs.msg import Header

from lattice_loop_msgs.msg import ControllerDebug, SpeedCap

from .pure_pursuit import PathTracker, TrackerParams
from .ros_conv import LATCHED, RELIABLE, path_from_msg, stamp_ns, state_of, declare


class ControllerNode(Node):
    def __init__(self):
        super().__init__('controller')
        defaults = TrackerParams()
        p = TrackerParams(**{k: declare(self, k, v)
                             for k, v in vars(defaults).items()})
        self.tracker = PathTracker(p)
        self.inbox: dict[str, dict[int, object]] = {'state': {}, 'path': {}, 'cap': {}}
        self.last_ns = -1
        self.last_t = None
        self.pub_cmd = self.create_publisher(TwistStamped, '/cmd_vel', RELIABLE)
        self.pub_dbg = self.create_publisher(ControllerDebug, '/controller/debug', RELIABLE)
        self.pub_ack = self.create_publisher(Header, '/controller/ack', RELIABLE)
        self.create_subscription(Odometry, '/vehicle/state', lambda m: self.put('state', m), LATCHED)
        self.create_subscription(PathMsg, '/planner/path', lambda m: self.put('path', m), RELIABLE)
        self.create_subscription(SpeedCap, '/planner/speed_cap', lambda m: self.put('cap', m), RELIABLE)
        self.get_logger().info(f'{p}')

    def put(self, kind: str, m):
        ns = stamp_ns(m.header.stamp)
        if ns <= self.last_ns:
            return
        self.inbox[kind][ns] = m
        if all(ns in box for box in self.inbox.values()):
            self.tick(ns)

    def tick(self, ns: int):
        state, path, cap = (self.inbox[k].pop(ns) for k in ('state', 'path', 'cap'))
        for box in self.inbox.values():
            for k in [k for k in box if k <= ns]:
                del box[k]
        self.last_ns = ns
        s = state_of(state)
        dt = 0.05 if self.last_t is None else max(1e-3, s['t'] - self.last_t)
        self.last_t = s['t']
        xy, yaw = path_from_msg(path)
        out = self.tracker.update(s['x'], s['y'], s['yaw'], s['v'], xy, yaw, cap.v_plan, cap.stop_at_end, dt,
                                  v_target=cap.v_target, yaw_rate=s['wz'])
        cmd = TwistStamped(header=state.header)
        cmd.twist.linear.x = float(out.v_cmd)
        cmd.twist.angular.z = float(out.v_cmd * out.kappa)
        self.pub_cmd.publish(cmd)
        self.pub_dbg.publish(ControllerDebug(
            header=state.header, gear=int(out.gear), v_ref=float(out.v_ref), v_cmd=float(out.v_cmd),
            v_measured=float(s['v']), kappa=float(out.kappa), lookahead_m=float(out.lookahead_m),
            cross_track_m=float(out.cross_track_m), heading_error_rad=float(out.heading_error_rad),
            remaining_m=float(out.remaining_m), target_x=float(out.target[0]), target_y=float(out.target[1])))
        self.pub_ack.publish(state.header)


def main():
    rclpy.init()
    node = ControllerNode()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, rclpy.executors.ExternalShutdownException):
        pass
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
