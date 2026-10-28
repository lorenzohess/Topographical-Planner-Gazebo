"""Kinematic bicycle stand-in for Gazebo + bridge + stepper: same topics, same lock-step.

    pub /clock, /vehicle/state (nav_msgs/Odometry of the rear-axle centre, frame map)
    sub /cmd_vel (Twist: linear.x = v, angular.z = v kappa), /controller/ack, /loop/done

Each tick: publish the state at t, wait for /controller/ack stamped t, integrate tick_s with the
latest command in substeps of substep_s, repeat. The model mimics the Gazebo plugin's limits:
speed follows the command at most accel_max; the steering angle atan(L kappa), at most
max_steer_deg, follows the command at most steer_rate (the xacro's steer joint velocity).
No slip, flat ground.
"""

from __future__ import annotations

import math
import threading
import time

import rclpy
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from rclpy.executors import MultiThreadedExecutor
from rclpy.node import Node
from rosgraph_msgs.msg import Clock
from std_msgs.msg import Header, String

from .ros_conv import LATCHED, RELIABLE, set_yaw, stamp_ns, declare


class BicycleSim(Node):
    def __init__(self):
        super().__init__('bicycle_sim')
        self.L = declare(self, 'wheelbase_m', 2.04178)
        self.dmax = math.radians(declare(self, 'max_steer_deg', 20.0))
        self.steer_rate = declare(self, 'steer_rate', 1.0)
        self.a_max = declare(self, 'accel_max', 3.0)
        self.tick_s = declare(self, 'tick_s', 0.05)
        self.sub_s = declare(self, 'substep_s', 0.001)
        self.max_sim = declare(self, 'max_sim_time_s', 600.0)
        self.x = declare(self, 'x', 9.6)
        self.y = declare(self, 'y', 5.0)
        self.yaw = math.radians(declare(self, 'yaw_deg', 45.0))
        self.v = 0.0
        self.delta = 0.0
        self.t_ns = int(round(declare(self, 't0', 2.0) * 1e9))
        self.cmd = Twist()
        self.cv = threading.Condition()
        self.acked = -1
        self.done = False
        self.pub_state = self.create_publisher(Odometry, '/vehicle/state', LATCHED)
        self.pub_clock = self.create_publisher(Clock, '/clock', 10)
        self.create_subscription(Twist, '/cmd_vel', self.on_cmd, RELIABLE)
        self.create_subscription(Header, '/controller/ack', self.on_ack, RELIABLE)
        self.create_subscription(String, '/loop/done', self.on_done, 10)

    def on_cmd(self, m: Twist):
        with self.cv:
            self.cmd = m

    def on_ack(self, h: Header):
        with self.cv:
            self.acked = max(self.acked, stamp_ns(h.stamp))
            self.cv.notify_all()

    def on_done(self, m: String):
        with self.cv:
            self.done = True
            self.cv.notify_all()

    def state_msg(self, wz: float) -> Odometry:
        m = Odometry()
        m.header.stamp.sec, m.header.stamp.nanosec = divmod(self.t_ns, 1_000_000_000)
        m.header.frame_id = 'map'
        m.child_frame_id = 'base_link'
        m.pose.pose.position.x, m.pose.pose.position.y = self.x, self.y
        set_yaw(m.pose.pose.orientation, self.yaw)
        m.twist.twist.linear.x = self.v
        m.twist.twist.angular.z = wz
        return m

    def publish(self, wz: float) -> Odometry:
        c = Clock()
        c.clock.sec, c.clock.nanosec = divmod(self.t_ns, 1_000_000_000)
        self.pub_clock.publish(c)
        m = self.state_msg(wz)
        self.pub_state.publish(m)
        return m

    def integrate(self):
        with self.cv:
            cmd = self.cmd
        v_cmd = cmd.linear.x
        if abs(v_cmd) > 1e-6:
            d_cmd = math.atan(self.L * cmd.angular.z / v_cmd)
        else:
            d_cmd = self.delta
        d_cmd = max(-self.dmax, min(self.dmax, d_cmd))
        n = int(round(self.tick_s / self.sub_s))
        wz = 0.0
        for _ in range(n):
            dv = max(-self.a_max * self.sub_s, min(self.a_max * self.sub_s, v_cmd - self.v))
            self.v += dv
            dd = max(-self.steer_rate * self.sub_s, min(self.steer_rate * self.sub_s, d_cmd - self.delta))
            self.delta += dd
            wz = self.v * math.tan(self.delta) / self.L
            self.x += self.v * math.cos(self.yaw) * self.sub_s
            self.y += self.v * math.sin(self.yaw) * self.sub_s
            self.yaw += wz * self.sub_s
        self.t_ns += int(round(self.tick_s * 1e9))
        return wz

    def run(self):
        wz = 0.0
        while rclpy.ok():
            m = self.publish(wz)
            end = time.monotonic() + 120.0
            with self.cv:
                while self.acked < self.t_ns and not self.done:
                    if time.monotonic() > end:
                        self.get_logger().error('no ack in 120 s; stopping')
                        return
                    self.cv.wait(1.0)
                    if self.acked < self.t_ns:
                        self.pub_state.publish(m)
                if self.done:
                    return
            wz = self.integrate()
            if self.t_ns * 1e-9 > self.max_sim:
                self.get_logger().warn('max_sim_time_s reached')
                return


def main():
    rclpy.init()
    node = BicycleSim()
    ex = MultiThreadedExecutor(num_threads=2)
    ex.add_node(node)
    th = threading.Thread(target=ex.spin, daemon=True)
    th.start()
    try:
        node.run()
    except KeyboardInterrupt:
        pass
    finally:
        ex.shutdown()
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
