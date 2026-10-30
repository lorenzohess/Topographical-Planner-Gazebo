"""Lock-step driver for Gazebo: the only node besides the bridge that knows about Gazebo.

Gazebo stays paused. Each tick:
  1. publish the vehicle state at sim time t on /vehicle/state (the ground-truth odometry
     sample stamped t: pose and twist of base_link, frame map);
  2. wait for /controller/ack stamped t: perception, planner and controller have run on it and
     /cmd_vel is out; then wait until Gazebo's /cmd_vel (echoed back as /gz/cmd_vel) carries this
     tick's command, rebuilt from /controller/debug stamped t (plus settle_wall_s of wall time for
     the Ackermann plugin, a subscriber of the same Gazebo topic). Without the second wait, a busy
     bridge lets Gazebo run part of the tick on the previous command, so runs would differ;
  3. advance steps_per_tick physics steps through /world/<name>/control (ControlWorld,
     multi_step, pause = true); the service returns on acceptance, so
  4. wait for the ground-truth sample stamped t + steps_per_tick * step_size.
Planning time therefore never costs sim time. Before the first tick the vehicle settles for
settle_s with no command. The run ends on /loop/done or after max_sim_time_s.
"""

from __future__ import annotations

import re
import subprocess
import threading
import time

import rclpy
from lattice_loop.ros_conv import declare
from geometry_msgs.msg import Twist
from lattice_loop_msgs.msg import ControllerDebug
from nav_msgs.msg import Odometry
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import MultiThreadedExecutor
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from ros_gz_interfaces.srv import ControlWorld
from std_msgs.msg import Header, String


def stamp_ns(stamp) -> int:
    return stamp.sec * 1_000_000_000 + stamp.nanosec


class Stepper(Node):
    def __init__(self):
        super().__init__('gz_stepper')
        self.world = declare(self, 'world', 'terrain_0100')
        self.steps = int(declare(self, 'steps_per_tick', 50))
        self.step_ns = int(round(declare(self, 'step_size', 0.001) * 1e9))
        self.settle_s = declare(self, 'settle_s', 2.0)
        self.ack_timeout = declare(self, 'ack_timeout_s', 300.0)
        self.settle_wall = declare(self, 'settle_wall_s', 0.005)
        self.cmd_timeout = declare(self, 'cmd_timeout_s', 5.0)
        self.max_sim = declare(self, 'max_sim_time_s', 600.0)
        self.model = declare(self, 'model', 'mrzr_d4')
        cb = ReentrantCallbackGroup()
        latched = QoSProfile(depth=5, reliability=ReliabilityPolicy.RELIABLE,
                             durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.state_pub = self.create_publisher(Odometry, '/vehicle/state', latched)
        self.create_subscription(Odometry, '/ground_truth/odom', self.on_odom, 200, callback_group=cb)
        self.create_subscription(Header, '/controller/ack', self.on_ack, latched, callback_group=cb)
        self.create_subscription(String, '/loop/done', self.on_done, 10, callback_group=cb)
        self.create_subscription(ControllerDebug, '/controller/debug', self.on_debug, 50, callback_group=cb)
        self.create_subscription(Twist, '/gz/cmd_vel', self.on_echo, 50, callback_group=cb)
        self.client = self.create_client(ControlWorld, f'/world/{self.world}/control', callback_group=cb)
        self.cv = threading.Condition()
        self.odom: dict[int, Odometry] = {}
        self.last_odom_ns = -1
        self.acked_ns = -1
        self.cmds: dict[int, tuple[float, float]] = {}   # tick stamp -> (linear.x, angular.z) sent
        self.echo: tuple[float, float] | None = None     # latest command on Gazebo's /cmd_vel
        self.cmd_late = 0                                # ticks stepped without seeing the echo
        self.done = False
        self.ticks = 0
        self.wall = {'step': 0.0, 'loop': 0.0}

    # -- callbacks ----------------------------------------------------------------------------
    def on_odom(self, m: Odometry):
        with self.cv:
            ns = stamp_ns(m.header.stamp)
            self.odom[ns] = m
            self.last_odom_ns = max(self.last_odom_ns, ns)
            for k in [k for k in self.odom if k < ns - 1_000_000_000]:
                del self.odom[k]
            self.cv.notify_all()

    def on_ack(self, h: Header):
        with self.cv:
            self.acked_ns = max(self.acked_ns, stamp_ns(h.stamp))
            self.cv.notify_all()

    def on_debug(self, m: ControllerDebug):
        with self.cv:
            # the controller's Twist: linear.x = v_cmd, angular.z = v_cmd * kappa (same floats)
            self.cmds[stamp_ns(m.header.stamp)] = (float(m.v_cmd), float(m.v_cmd * m.kappa))
            self.cv.notify_all()

    def on_echo(self, m: Twist):
        with self.cv:
            self.echo = (m.linear.x, m.angular.z)
            self.cv.notify_all()

    def on_done(self, m: String):
        with self.cv:
            self.done = True
            self.cv.notify_all()
        self.get_logger().info(f'loop done: {m.data}')

    # -- stepping -----------------------------------------------------------------------------
    def step(self, n: int) -> None:
        req = ControlWorld.Request()
        req.world_control.pause = True
        req.world_control.multi_step = int(n)
        while True:
            fut = self.client.call_async(req)
            ev = threading.Event()
            fut.add_done_callback(lambda _: ev.set())
            if ev.wait(10.0) and fut.result() is not None and fut.result().success:
                return
            self.get_logger().warn('ControlWorld call failed or timed out; retrying')

    def wait_odom(self, ns: int, timeout: float = 60.0) -> Odometry | None:
        end = time.monotonic() + timeout
        with self.cv:
            while ns not in self.odom:
                left = end - time.monotonic()
                if left <= 0 or self.done:
                    return None
                self.cv.wait(left)
            return self.odom[ns]

    def wait_ack(self, ns: int, state: Odometry) -> bool:
        """Wait for the ack of tick ns, re-publishing the state every 2 s (nodes may start late)."""
        end = time.monotonic() + self.ack_timeout
        with self.cv:
            while self.acked_ns < ns and not self.done:
                left = end - time.monotonic()
                if left <= 0:
                    return False
                self.cv.wait(min(left, 2.0))
                if self.acked_ns < ns:
                    self.state_pub.publish(state)
        return True

    def wait_cmd(self, ns: int) -> bool:
        """Wait until Gazebo's /cmd_vel carries the command of tick ns. False after cmd_timeout_s."""
        end = time.monotonic() + self.cmd_timeout
        with self.cv:
            while not self.done and (ns not in self.cmds or self.echo != self.cmds[ns]):
                left = end - time.monotonic()
                if left <= 0:
                    return False
                self.cv.wait(left)
            for k in [k for k in self.cmds if k <= ns]:
                del self.cmds[k]
        return True

    def wait_model(self, timeout: float = 120.0) -> bool:
        """Wait until the vehicle exists, without stepping: the ground-truth samples land on
        multiples of their period only if the model is created at the paused start."""
        end = time.monotonic() + timeout
        while time.monotonic() < end:
            try:
                out = subprocess.run(['gz', 'model', '--list'], capture_output=True, text=True, timeout=10).stdout
            except (OSError, subprocess.TimeoutExpired):
                out = ''
            if re.search(rf'^\s*-\s*{re.escape(self.model)}\s*$', out, re.M):
                return True
            time.sleep(0.5)
        return False

    def run(self) -> None:
        self.get_logger().info(f'waiting for /world/{self.world}/control')
        self.client.wait_for_service()
        if not self.wait_model():
            self.get_logger().error(f'model {self.model} did not appear')
            return
        # Settle: the vehicle drops onto the ground with no command.
        settle = int(round(self.settle_s * 1e9 / self.step_ns))
        settle -= settle % self.steps
        self.step(settle)
        t_ns = settle * self.step_ns
        m = self.wait_odom(t_ns)
        if m is None:
            self.get_logger().error(f'no ground-truth odometry stamped {t_ns * 1e-9:.3f} s; '
                                    f'last {self.last_odom_ns * 1e-9:.3f} s')
            return
        self.get_logger().info(f'settled at t = {t_ns * 1e-9:.3f} s; lock-step at {self.steps} steps per tick')
        t_wall0 = time.monotonic()
        while rclpy.ok() and not self.done:
            m.header.frame_id = 'map'
            m.child_frame_id = 'base_link'
            t0 = time.monotonic()
            self.state_pub.publish(m)
            if not self.wait_ack(t_ns, m):
                self.get_logger().error(f'no ack for t = {t_ns * 1e-9:.3f} s within {self.ack_timeout} s; stopping')
                break
            if self.done:
                break
            if not self.wait_cmd(t_ns):
                self.cmd_late += 1
                self.get_logger().warn(f'tick t = {t_ns * 1e-9:.3f} s: its command did not show on Gazebo\'s '
                                       f'/cmd_vel within {self.cmd_timeout} s; stepping anyway')
            t1 = time.monotonic()
            self.wall['loop'] += t1 - t0
            time.sleep(self.settle_wall)        # let the Ackermann plugin take it too
            self.step(self.steps)
            t_ns += self.steps * self.step_ns
            m = self.wait_odom(t_ns)
            self.wall['step'] += time.monotonic() - t1
            if m is None:
                self.get_logger().error(f'no ground-truth odometry stamped {t_ns * 1e-9:.3f} s; stopping')
                break
            self.ticks += 1
            if self.ticks % 100 == 0:
                wall = time.monotonic() - t_wall0
                self.get_logger().info(
                    f't = {t_ns * 1e-9:.2f} s, {self.ticks} ticks, {wall / self.ticks * 1e3:.0f} ms/tick '
                    f'(Gazebo {self.wall["step"] / self.ticks * 1e3:.0f}, '
                    f'nodes {self.wall["loop"] / self.ticks * 1e3:.0f})')
            if t_ns * 1e-9 >= self.max_sim:
                self.get_logger().warn(f'max_sim_time_s {self.max_sim} reached')
                break
        self.get_logger().info(f'stepper stops at t = {t_ns * 1e-9:.3f} s after {self.ticks} ticks; '
                               f'{self.cmd_late} stepped without their command confirmed')


def main():
    rclpy.init()
    node = Stepper()
    ex = MultiThreadedExecutor(num_threads=3)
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
