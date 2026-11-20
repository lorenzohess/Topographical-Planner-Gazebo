"""Slide test on a flat world (stage 1): fixed steering, speed ramped until the vehicle slides.

The command keeps the turn radius fixed (angular.z = linear.x / R, so the Ackermann plugin holds
one steering angle) and raises linear.x slowly. From the ground-truth odometry:
    path curvature   kappa = d(course)/ds, course = direction of the velocity
    lateral accel.   a_c = v^2 kappa (centripetal), and v * yaw rate for comparison
While the tires grip, kappa stays at 1/R and a_c grows with v^2; once they slide, the path
widens and a_c levels off. The plateau is compared with mu g.

    ros2 launch lattice_loop_gz vehicle_world.launch.py world:=flat flat_mu:=0.7 paused:=false &
    ros2 run lattice_loop_gz slide_test --ros-args -p radius_m:=10.0 -p out:=/path/slide.json
"""

from __future__ import annotations

import json
import math

import numpy as np
import rclpy
from lattice_loop.ros_conv import declare
from geometry_msgs.msg import TwistStamped
from nav_msgs.msg import Odometry
from rclpy.node import Node


def yaw_of(q):
    return math.atan2(2.0 * (q.w * q.z + q.x * q.y), 1.0 - 2.0 * (q.y * q.y + q.z * q.z))


def roll_of(q):
    return math.atan2(2.0 * (q.w * q.x + q.y * q.z), 1.0 - 2.0 * (q.x * q.x + q.y * q.y))


class SlideTest(Node):
    def __init__(self):
        super().__init__('slide_test', parameter_overrides=[
            rclpy.parameter.Parameter('use_sim_time', rclpy.Parameter.Type.BOOL, True)])
        self.R = declare(self, 'radius_m', 10.0)
        self.v0 = declare(self, 'v_start', 3.0)
        self.v1 = declare(self, 'v_end', 11.0)
        self.ramp = declare(self, 'ramp_mps2', 0.1)
        self.t_settle = declare(self, 'settle_s', 3.0)
        self.mu = declare(self, 'mu', 0.7)
        self.out = declare(self, 'out', 'slide.json')
        self.pub = self.create_publisher(TwistStamped, '/cmd_vel', 10)
        self.create_subscription(Odometry, '/ground_truth/odom', self.on_odom, 50)
        self.samples = []
        self.t_start = None
        self.done = False
        self.create_timer(0.02, self.on_timer)

    def now_s(self):
        return self.get_clock().now().nanoseconds * 1e-9

    def v_cmd(self, t):
        # spin up at v0 for 8 s, then ramp
        if t < 8.0:
            return self.v0
        return min(self.v1, self.v0 + self.ramp * (t - 8.0))

    def on_timer(self):
        t = self.now_s()
        if t < self.t_settle or self.done:
            return
        if self.t_start is None:
            self.t_start = t
            self.get_logger().info(f'start: R = {self.R} m, v {self.v0} -> {self.v1} m/s')
        tr = t - self.t_start
        v = self.v_cmd(tr)
        msg = TwistStamped()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.twist.linear.x = v
        msg.twist.angular.z = v / self.R
        self.pub.publish(msg)
        if tr > 8.0 + (self.v1 - self.v0) / self.ramp + 2.0:
            stop = TwistStamped()
            stop.header.stamp = self.get_clock().now().to_msg()
            self.pub.publish(stop)
            self.finish()

    def on_odom(self, m: Odometry):
        if self.t_start is None:
            return
        t = m.header.stamp.sec + m.header.stamp.nanosec * 1e-9 - self.t_start
        p, q, tw = m.pose.pose.position, m.pose.pose.orientation, m.twist.twist
        self.samples.append([t, p.x, p.y, yaw_of(q), roll_of(q), tw.linear.x, tw.linear.y, tw.angular.z,
                             self.v_cmd(t)])

    def finish(self):
        self.done = True
        s = np.array(self.samples)
        res = analyse(s, self.R, self.mu)
        res.update(radius_cmd_m=self.R, mu=self.mu, ramp_mps2=self.ramp)
        with open(self.out, 'w') as f:
            json.dump({'summary': res, 'columns': ['t', 'x', 'y', 'yaw', 'roll', 'vx', 'vy', 'wz', 'v_cmd'],
                       'samples': s.round(5).tolist()}, f)
        self.get_logger().info(json.dumps(res))
        raise SystemExit


def analyse(s, R, mu, g=9.81, bin_mps=0.5):
    """Per commanded-speed bin (after the 8 s spin-up): true speed, turn radius v / yaw rate,
    lateral acceleration v * yaw rate (centripetal when the sideslip angle is steady), sideslip
    angle beta and roll. Grip: radius within 2 % of the low-speed radius. Sliding: |beta| > 5 deg."""
    t, x, y, yaw, roll, vx, vy, wz, vc = s.T
    rows = []
    for v0 in np.arange(vc.min(), vc.max() + 1e-9, bin_mps):
        m = (vc >= v0 - bin_mps / 2) & (vc < v0 + bin_mps / 2) & (t > 8.0)
        if m.sum() < 10:
            continue
        v = float(np.hypot(vx[m], vy[m]).mean())
        w = float(np.abs(wz[m]).mean())
        rows.append({'v_cmd': round(float(v0), 2), 'v': round(v, 3), 'R': round(v / max(w, 1e-9), 3),
                     'a_lat': round(v * w, 3), 'beta_deg': round(float(np.degrees(np.arctan2(vy[m], vx[m])).mean()), 2),
                     'roll_deg': round(float(np.degrees(roll[m]).mean()), 2)})
    R_low = rows[0]['R']
    grip = [r for r in rows if r['R'] <= 1.02 * R_low and abs(r['beta_deg']) <= 5.0]
    slide = [r for r in rows if abs(r['beta_deg']) > 5.0 or r['R'] > 1.10 * R_low]
    a_grip = max(r['a_lat'] for r in grip) if grip else None
    a_slide = float(np.mean([r['a_lat'] for r in slide])) if slide else None
    return {
        'radius_at_low_speed_m': R_low,
        'grip_a_lat_max_mps2': a_grip,
        'grip_v_max_mps': max(r['v'] for r in grip) if grip else None,
        'slide_v_first_mps': slide[0]['v'] if slide else None,
        'slide_a_lat_mean_mps2': round(a_slide, 3) if a_slide else None,
        'slide_a_lat_over_g': round(a_slide / g, 3) if a_slide else None,
        'mu_g_mps2': round(mu * g, 3),
        'v_slide_expected_mps': round(float(np.sqrt(mu * g * R_low)), 3),
        'max_abs_roll_deg': round(float(np.degrees(np.abs(roll).max())), 2),
        'bins': rows,
    }


def main():
    rclpy.init()
    node = SlideTest()
    try:
        rclpy.spin(node)
    except SystemExit:
        pass
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
