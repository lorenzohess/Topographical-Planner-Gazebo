"""Perception stub ("option A"): hands the planner the PRMM and the friction map cut to a square
around the vehicle, once per vehicle state. Ground truth, no noise and no sensing model; a stricter
stub can replace this node as long as it publishes lattice_loop_msgs/LocalMap.

    sub /vehicle/state         nav_msgs/Odometry
    pub /perception/local_map  lattice_loop_msgs/LocalMap (same stamp as the state)

send_layers (default false): false sends the bounds of the crop only (origin, rows, cols), and the
planner reads these cells from the shared memory-mapped PRMM (the same values); true sends the
12 channels and mu in the message, as a perception node would. On 2026-11-19 with window_m 60, the
layers took 90-120 ms of each tick to copy and send.

Crop half-size: crop_half_m, default window_m / 2 + margin_m. The margin (10 m) covers how far the
search can reach beyond its window, measured from the vehicle: the search starts at the end of
the primitive the vehicle is on (up to 3.7 m ahead), a primitive can leave the window by up to
3.7 m, and rho is read up to 2.36 m ahead of the reference point (the leading edge).
"""

from __future__ import annotations

import time

import rclpy
from nav_msgs.msg import Odometry
from rclpy.node import Node

from lattice_loop_msgs.msg import LocalMap as LocalMapMsg

from .maps import MapSource, friction_map, load_config, load_prmm
from .ros_conv import LATCHED, RELIABLE, local_map_to_msg, stamp_ns, state_of, declare


class PerceptionStub(Node):
    def __init__(self):
        super().__init__('perception_stub')
        scenario = declare(self, 'scenario', 'terrain_0100_sw_ne')
        mu = declare(self, 'mu', 0.7)
        window = declare(self, 'window_m', 20.0)
        margin = declare(self, 'margin_m', 10.0)
        self.half = declare(self, 'crop_half_m', 0.0) or window / 2.0 + margin
        self.layers = declare(self, 'send_layers', False)
        cfg = load_config(scenario, mu)
        prmm = load_prmm(cfg)
        self.src = MapSource(prmm, friction_map(cfg, prmm))
        self.last_ns = -1
        self.pub = self.create_publisher(LocalMapMsg, '/perception/local_map', RELIABLE)
        self.create_subscription(Odometry, '/vehicle/state', self.on_state, LATCHED)
        self.get_logger().info(f'{scenario}, mu {mu}: crop half-size {self.half:.1f} m, '
                               f'{"layers in the message" if self.layers else "bounds only"}')

    def on_state(self, m: Odometry):
        ns = stamp_ns(m.header.stamp)
        if ns <= self.last_ns:
            return
        self.last_ns = ns
        s = state_of(m)
        t0 = time.perf_counter()
        lm = self.src.crop(s['x'], s['y'], self.half, s['t'], layers=self.layers)
        msg = local_map_to_msg(lm, m.header)
        msg.header.frame_id = 'map'
        self.pub.publish(msg)
        dt = time.perf_counter() - t0
        if dt > 0.05:
            self.get_logger().warn(f'crop + publish took {dt * 1e3:.0f} ms')


def main():
    rclpy.init()
    node = PerceptionStub()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, rclpy.executors.ExternalShutdownException):
        pass
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
