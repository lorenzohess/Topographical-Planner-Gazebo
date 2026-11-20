"""Driver for Gazebo: the only node besides the bridge that knows about Gazebo.

mode lockstep (deterministic; the default). Gazebo stays paused. Each tick:
  1. publish the vehicle state at sim time t on /vehicle/state (the ground-truth odometry
     sample stamped t: pose and twist of base_link, frame map);
  2. wait for /controller/ack stamped t: perception, planner and controller have run on it and
     /cmd_vel is out; then wait until Gazebo's /cmd_vel (echoed back as /gz/cmd_vel) carries the
     command stamped t (plus settle_wall_s of wall time for the Ackermann plugin, a subscriber of
     the same Gazebo topic). Without the second wait, a busy bridge lets Gazebo run part of the
     tick on the previous command, so runs would differ. Neither wait has a wall-clock limit
     (ack_timeout_s 0); the stepper only logs while it waits;
  3. advance steps_per_tick physics steps through /world/<name>/control (ControlWorld,
     multi_step, pause = true); the service returns on acceptance, so
  4. wait for the ground-truth sample stamped t + steps_per_tick * step_size.
Planning time therefore never costs sim time.

mode realtime (not deterministic). The first tick is as above, so that the nodes are up and the
first command is in Gazebo. Then the stepper unpauses Gazebo (the world runs at real_time_factor
1) and publishes the ground-truth sample of each tick stamp on /vehicle/state without waiting.
Gazebo always uses the latest command, so planning time costs sim time. The stepper logs the
real-time factor and the delay of the commands in sim time (the sim time at which the command of
tick t reached Gazebo's /cmd_vel, minus t).

Before the first tick the vehicle settles for settle_s with no command. The run ends on /loop/done
or after max_sim_time_s.
"""

from __future__ import annotations

import re
import subprocess
import threading
import time

import rclpy
from lattice_loop.ros_conv import declare
from geometry_msgs.msg import TwistStamped
from nav_msgs.msg import Odometry
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import MultiThreadedExecutor
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from ros_gz_interfaces.srv import ControlWorld
from std_msgs.msg import Header, String

MODES = ('lockstep', 'realtime')
WAIT_LOG_S = 10.0          # wall time between two "still waiting" log lines


def stamp_ns(stamp) -> int:
    return stamp.sec * 1_000_000_000 + stamp.nanosec


class Stepper(Node):
    def __init__(self):
        super().__init__('gz_stepper')
        self.world = declare(self, 'world', 'terrain_0100')
        self.mode = declare(self, 'mode', 'lockstep')
        if self.mode not in MODES:
            raise ValueError(f'mode must be one of {MODES}, not {self.mode!r}')
        self.steps = int(declare(self, 'steps_per_tick', 50))
        self.step_ns = int(round(declare(self, 'step_size', 0.001) * 1e9))
        self.settle_s = declare(self, 'settle_s', 2.0)
        self.ack_timeout = declare(self, 'ack_timeout_s', 0.0)       # 0: no limit
        self.settle_wall = declare(self, 'settle_wall_s', 0.005)
        self.max_sim = declare(self, 'max_sim_time_s', 600.0)
        self.model = declare(self, 'model', 'mrzr_d4')
        cb = ReentrantCallbackGroup()
        latched = QoSProfile(depth=5, reliability=ReliabilityPolicy.RELIABLE,
                             durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.state_pub = self.create_publisher(Odometry, '/vehicle/state', latched)
        self.create_subscription(Odometry, '/ground_truth/odom', self.on_odom, 200, callback_group=cb)
        self.create_subscription(Header, '/controller/ack', self.on_ack, latched, callback_group=cb)
        self.create_subscription(String, '/loop/done', self.on_done, 10, callback_group=cb)
        self.create_subscription(TwistStamped, '/gz/cmd_vel', self.on_echo, 50, callback_group=cb)
        self.client = self.create_client(ControlWorld, f'/world/{self.world}/control', callback_group=cb)
        self.cv = threading.Condition()
        self.odom: dict[int, Odometry] = {}
        self.last_odom_ns = -1
        self.acked_ns = -1
        self.echo_ns = -1                                # newest command stamp on Gazebo's /cmd_vel
        self.delays: list[int] = []                      # realtime: command delays [ns of sim time]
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

    def on_echo(self, m: TwistStamped):
        with self.cv:
            ns = stamp_ns(m.header.stamp)
            if ns > self.echo_ns:
                self.echo_ns = ns
                if self.mode == 'realtime' and self.last_odom_ns >= 0:
                    self.delays.append(self.last_odom_ns - ns)
            self.cv.notify_all()

    def on_done(self, m: String):
        with self.cv:
            self.done = True
            self.cv.notify_all()
        self.get_logger().info(f'loop done: {m.data}')

    # -- Gazebo -------------------------------------------------------------------------------
    def control(self, multi_step: int = 0, pause: bool = True) -> None:
        req = ControlWorld.Request()
        req.world_control.pause = pause
        req.world_control.multi_step = int(multi_step)
        while True:
            fut = self.client.call_async(req)
            ev = threading.Event()
            fut.add_done_callback(lambda _: ev.set())
            if ev.wait(10.0) and fut.result() is not None and fut.result().success:
                return
            self.get_logger().warn('ControlWorld call failed or timed out; retrying')

    def step(self, n: int) -> None:
        self.control(multi_step=n, pause=True)

    # -- waits --------------------------------------------------------------------------------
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
        """Wait for the ack of tick ns, re-publishing the state every 2 s (nodes may start late).
        False only after ack_timeout_s (0: no limit)."""
        t0 = time.monotonic()
        next_log = t0 + WAIT_LOG_S
        with self.cv:
            while self.acked_ns < ns and not self.done:
                now = time.monotonic()
                if self.ack_timeout > 0 and now - t0 >= self.ack_timeout:
                    return False
                if now >= next_log:
                    self.get_logger().info(f'tick t = {ns * 1e-9:.3f} s: waiting for /controller/ack '
                                           f'for {now - t0:.0f} s')
                    next_log += WAIT_LOG_S
                self.cv.wait(2.0)
                if self.acked_ns < ns:
                    self.state_pub.publish(state)
        return True

    def wait_cmd(self, ns: int) -> None:
        """Wait until Gazebo's /cmd_vel carries the command stamped ns (or a newer one). No limit."""
        t0 = time.monotonic()
        next_log = t0 + WAIT_LOG_S
        with self.cv:
            while self.echo_ns < ns and not self.done:
                now = time.monotonic()
                if now >= next_log:
                    self.get_logger().warn(f'tick t = {ns * 1e-9:.3f} s: its command is not on Gazebo\'s '
                                           f'/cmd_vel after {now - t0:.0f} s; still waiting')
                    next_log += WAIT_LOG_S
                self.cv.wait(1.0)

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

    # -- run ----------------------------------------------------------------------------------
    def first_tick(self) -> tuple[int, Odometry] | None:
        """Settle, then the state at t: the time of the first tick."""
        settle = int(round(self.settle_s * 1e9 / self.step_ns))
        settle -= settle % self.steps
        self.step(settle)
        t_ns = settle * self.step_ns
        m = self.wait_odom(t_ns)
        if m is None:
            self.get_logger().error(f'no ground-truth odometry stamped {t_ns * 1e-9:.3f} s; '
                                    f'last {self.last_odom_ns * 1e-9:.3f} s')
            return None
        return t_ns, m

    def publish_state(self, m: Odometry) -> None:
        m.header.frame_id = 'map'
        m.child_frame_id = 'base_link'
        self.state_pub.publish(m)

    def run(self) -> None:
        self.get_logger().info(f'waiting for /world/{self.world}/control')
        self.client.wait_for_service()
        if not self.wait_model():
            self.get_logger().error(f'model {self.model} did not appear')
            return
        first = self.first_tick()
        if first is None:
            return
        t_ns, m = first
        self.get_logger().info(f'settled at t = {t_ns * 1e-9:.3f} s; mode {self.mode}, '
                               f'{self.steps} steps per tick')
        if self.mode == 'lockstep':
            self.run_lockstep(t_ns, m)
        else:
            self.run_realtime(t_ns, m)

    def run_lockstep(self, t_ns: int, m: Odometry) -> None:
        t_wall0 = time.monotonic()
        prev = (t_wall0, 0.0, 0.0)              # wall clock, Gazebo and node time at the previous line
        while rclpy.ok() and not self.done:
            t0 = time.monotonic()
            self.publish_state(m)
            if not self.wait_ack(t_ns, m):
                self.get_logger().error(f'no ack for t = {t_ns * 1e-9:.3f} s within {self.ack_timeout} s; stopping')
                break
            if self.done:
                break
            self.wait_cmd(t_ns)
            if self.done:
                break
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
                now = time.monotonic()
                wall = now - t_wall0
                self.get_logger().info(
                    f't = {t_ns * 1e-9:.2f} s, {self.ticks} ticks, {wall / self.ticks * 1e3:.0f} ms/tick '
                    f'(Gazebo {self.wall["step"] / self.ticks * 1e3:.0f}, '
                    f'nodes {self.wall["loop"] / self.ticks * 1e3:.0f}); last 100 ticks '
                    f'{(now - prev[0]) * 10:.0f} ms/tick (Gazebo {(self.wall["step"] - prev[1]) * 10:.0f}, '
                    f'nodes {(self.wall["loop"] - prev[2]) * 10:.0f})')
                prev = (now, self.wall['step'], self.wall['loop'])
            if t_ns * 1e-9 >= self.max_sim:
                self.get_logger().warn(f'max_sim_time_s {self.max_sim} reached')
                break
        self.get_logger().info(f'stepper stops at t = {t_ns * 1e-9:.3f} s after {self.ticks} ticks')

    def delay_text(self) -> str:
        with self.cv:
            d = list(self.delays)
        if not d:
            return 'no command reached Gazebo'
        d.sort()
        return (f'command delay {sum(d) / len(d) * 1e-6:.0f} ms mean, {d[len(d) // 2] * 1e-6:.0f} median, '
                f'{d[-1] * 1e-6:.0f} max of sim time ({len(d)} commands)')

    def run_realtime(self, t_ns: int, m: Odometry) -> None:
        # the first tick waits as in lockstep: the nodes are up and the first command is in Gazebo
        self.publish_state(m)
        if not self.wait_ack(t_ns, m):
            self.get_logger().error(f'no ack for t = {t_ns * 1e-9:.3f} s within {self.ack_timeout} s; stopping')
            return
        self.wait_cmd(t_ns)
        if self.done:
            return
        time.sleep(self.settle_wall)
        tick_ns = self.steps * self.step_ns
        sim0, wall0 = t_ns, time.monotonic()
        self.control(pause=False)
        self.get_logger().info(f'Gazebo runs from t = {t_ns * 1e-9:.3f} s; a state each {tick_ns * 1e-6:.0f} ms')
        while rclpy.ok() and not self.done:
            t_ns += tick_ns
            m = self.wait_odom(t_ns)
            if m is None:
                if not self.done:
                    self.get_logger().error(f'no ground-truth odometry stamped {t_ns * 1e-9:.3f} s; stopping')
                break
            self.publish_state(m)
            self.ticks += 1
            if self.ticks % 100 == 0:
                wall = time.monotonic() - wall0
                self.get_logger().info(f't = {t_ns * 1e-9:.2f} s, {self.ticks} ticks, real-time factor '
                                       f'{(t_ns - sim0) * 1e-9 / wall:.2f}; {self.delay_text()}')
            if t_ns * 1e-9 >= self.max_sim:
                self.get_logger().warn(f'max_sim_time_s {self.max_sim} reached')
                break
        self.control(pause=True)
        self.get_logger().info(f'stepper stops at t = {t_ns * 1e-9:.3f} s after {self.ticks} ticks; '
                               f'{self.delay_text()}')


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
