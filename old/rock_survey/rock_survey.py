"""Rock survey runner: drive the MRZR over each test case of rock_cases.py in Gazebo.

Gazebo-only (gz-transport Python bindings, no ROS). It starts its own headless server on the
rocks world, lock-steps it through /world/<name>/control, and for each case:
  1. removes the vehicle and spawns a fresh one on the case's start pose (8 m before the target,
     rear-axle centre on the drive line, z above the highest ground under the footprint);
  2. lets it settle for settle_s with no command;
  3. drives at v_test along the line (heading/lateral P control, 20 ms ticks) until the rear axle
     is 1.2 m past the target (passed), the vehicle is slower than 0.2 m/s for 1.5 s after 1.5 s
     of driving (stopped), rolls or pitches beyond 50 deg (flipped), or 15 s pass (timeout).
The vehicle is the loop's: WheelSlip on, steer_p_gain 10, tire mu 1.0, ground mu 0.7.

    python3 old/rock_survey/rock_survey.py CASES.json OUT.json [--part K --parts N] [--v 5.556]
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import subprocess
import threading
import time
from pathlib import Path

import numpy as np
import xacro
from ament_index_python.packages import get_package_share_directory
from gz.msgs10.boolean_pb2 import Boolean
from gz.msgs10.entity_factory_pb2 import EntityFactory
from gz.msgs10.entity_pb2 import Entity
from gz.msgs10.odometry_pb2 import Odometry
from gz.msgs10.twist_pb2 import Twist
from gz.msgs10.world_control_pb2 import WorldControl
from gz.transport13 import Node

from lattice_loop.maps import ROOT
from lattice_loop_gz.worlds import loop_copy, world_name

MODEL = 'mrzr_d4'
L, R_TIRE = 2.04178, 0.318853


def wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


class Heights:
    """Ground height of a generated world (heights.npy: north-up, origin at the SW vertex)."""

    def __init__(self, sdf: str):
        folder = os.path.dirname(sdf)
        self.z = np.load(os.path.join(folder, 'heights.npy'))
        meta = json.load(open(os.path.join(folder, 'metadata.json')))['params']
        self.size = meta['size'][0]
        self.n = self.z.shape[0]

    def footprint_max(self, x, y, yaw):
        c, s = math.cos(yaw), math.sin(yaw)
        a, b = np.meshgrid(np.arange(-0.5, 2.7, 0.05), np.arange(-0.85, 0.86, 0.05))
        X, Y = x + a * c - b * s, y + a * s + b * c
        col = np.clip(np.rint(X / self.size * (self.n - 1)).astype(int), 0, self.n - 1)
        row = np.clip(np.rint((self.size - Y) / self.size * (self.n - 1)).astype(int), 0, self.n - 1)
        return float(self.z[row, col].max())


class Survey:
    def __init__(self, sdf: str, urdf: str, v_test: float, settle_s: float):
        self.sdf, self.urdf, self.v = sdf, urdf, v_test
        self.settle = settle_s
        self.world = world_name(sdf)
        self.heights = Heights(sdf)
        self.node = Node()
        self.pub = self.node.advertise('/cmd_vel', Twist)
        self.lock = threading.Lock()
        self.odom = None
        self.model = None
        self.n_spawn = 0
        self.spawn_xy = None
        self.node.subscribe(Odometry, '/ground_truth/odom', self.on_odom)

    def on_odom(self, m: Odometry):
        if self.spawn_xy is not None and self.odom is None and \
                math.hypot(m.pose.position.x - self.spawn_xy[0], m.pose.position.y - self.spawn_xy[1]) > 2.0:
            return                                     # the previous vehicle, before its removal
        with self.lock:
            self.odom = m

    def latest(self):
        with self.lock:
            return self.odom

    def call(self, service, req, req_t, rep_t=Boolean, timeout_ms=10000):
        for _ in range(5):
            ok, rep = self.node.request(f'/world/{self.world}/{service}', req, req_t, rep_t, timeout_ms)
            if ok:
                return rep
            time.sleep(0.2)
        raise RuntimeError(f'{service} failed')

    def step(self, n: int):
        req = WorldControl()
        req.pause = True
        req.multi_step = int(n)
        self.call('control', req, WorldControl)

    def command(self, v: float, w: float):
        m = Twist()
        m.linear.x = v
        m.angular.z = w
        self.pub.publish(m)

    def advance(self, n: int):
        """Step n physics steps and wait until the odometry has caught up (the control service
        returns when the request is accepted, not when the steps are done)."""
        m = self.latest()
        t = self.stamp(m) if m is not None else 0.0
        target = t + n * 0.001 - 1e-4                      # n is a multiple of the 10 ms sample period
        self.step(n)
        for _ in range(10):
            m = self.wait_odom(target, timeout=2.0)
            if m is not None and self.stamp(m) >= target - 1e-6:
                return m
            # A step request can be dropped (e.g. while the server loads a model): ask again for
            # what is left.
            left = int(round((target + 1e-4 - (self.stamp(m) if m is not None else t)) * 1000))
            self.step(max(left, 1))
        raise RuntimeError('simulation does not advance')

    def wait_odom(self, t_min: float, timeout: float = 5.0):
        end = time.monotonic() + timeout
        while time.monotonic() < end:
            m = self.latest()
            if m is not None and m.header.stamp.sec + m.header.stamp.nsec * 1e-9 >= t_min - 1e-6:
                return m
            time.sleep(0.0005)
        return self.latest()

    def respawn(self, x, y, yaw):
        """A fresh vehicle under a new name: removal is deferred to the end of an iteration, so
        reusing the name could collide with the old one. Odometry counts only near the spawn."""
        if self.model is not None:
            e = Entity()
            e.name = self.model
            e.type = Entity.MODEL
            self.node.request(f'/world/{self.world}/remove', e, Entity, Boolean, 5000)
        self.n_spawn += 1
        self.model = f'{MODEL}_{self.n_spawn}'
        self.spawn_xy = (x, y)
        req = EntityFactory()
        req.sdf_filename = self.urdf
        req.name = self.model
        req.allow_renaming = False
        req.pose.position.x, req.pose.position.y = x, y
        req.pose.position.z = self.heights.footprint_max(x, y, yaw) + 0.1
        req.pose.orientation.z, req.pose.orientation.w = math.sin(yaw / 2), math.cos(yaw / 2)
        self.call('create', req, EntityFactory)
        with self.lock:
            self.odom = None
        # one step at a time until the first sample: from then on the sim time is a sample time
        for _ in range(300):
            self.step(1)
            end = time.monotonic() + 0.2
            while time.monotonic() < end:
                if self.latest() is not None:
                    return
                time.sleep(0.002)
        raise RuntimeError('vehicle did not appear')

    def run_case(self, c: dict) -> dict:
        yaw0 = math.radians(c['yaw_deg'])
        cy, sy = math.cos(yaw0), math.sin(yaw0)
        self.command(0.0, 0.0)
        self.respawn(c['start_x'], c['start_y'], yaw0)
        self.advance(int(self.settle * 1000))
        t0 = self.stamp(self.latest())
        wall0 = time.monotonic()
        trace = []
        slow_since, outcome = None, None
        while outcome is None:
            m = self.latest()
            t = self.stamp(m) - t0
            p, q = m.pose.position, m.pose.orientation
            roll = math.atan2(2 * (q.w * q.x + q.y * q.z), 1 - 2 * (q.x * q.x + q.y * q.y))
            pitch = math.asin(max(-1.0, min(1.0, 2 * (q.w * q.y - q.z * q.x))))
            yaw = math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z))
            dx, dy = p.x - c['line_x'], p.y - c['line_y']
            s = dx * cy + dy * sy                     # rear axle along the line (target at 0)
            e = -dx * sy + dy * cy                    # left of the line positive
            v = m.twist.linear.x
            trace.append((round(t, 3), round(s, 3), round(e, 3), round(v, 3), round(math.degrees(pitch), 2),
                          round(math.degrees(roll), 2), round(p.x, 3), round(p.y, 3), round(yaw, 4)))
            if s >= 1.2:
                outcome = 'passed'
                break
            if abs(roll) > math.radians(50) or abs(pitch) > math.radians(50):
                outcome = 'flipped'
                break
            if t > 1.5 and abs(v) < 0.2:
                slow_since = t if slow_since is None else slow_since
                if t - slow_since >= 1.5:
                    outcome = 'stopped'
                    break
            else:
                slow_since = None
            if t > 15.0:
                outcome = 'timeout'
                break
            if time.monotonic() - wall0 > 120.0:
                outcome = 'wall_timeout'
                break
            kappa = max(-0.17, min(0.17, -(0.6 * e + 1.8 * wrap(yaw - yaw0))))
            self.command(self.v, self.v * kappa)
            time.sleep(0.003)
            self.advance(20)
        self.command(0.0, 0.0)
        tr = np.array(trace)
        reach = tr[:, 1] >= -3.0                        # from 3 m before the target (front wheel at about +0.6 m)
        v_near = tr[reach, 3] if reach.any() else tr[:, 3]
        return {**c, 'outcome': outcome, 'v_test': self.v, 't_end': float(tr[-1, 0]),
                's_end': float(tr[-1, 1]), 'x_end': float(tr[-1, 6]), 'y_end': float(tr[-1, 7]),
                'yaw_end': float(tr[-1, 8]), 'v_min_near': float(v_near.min()),
                'max_abs_e': float(np.abs(tr[:, 2]).max()), 'max_abs_pitch_deg': float(np.abs(tr[:, 4]).max()),
                'max_abs_roll_deg': float(np.abs(tr[:, 5]).max()), 'trace': tr.tolist()}

    @staticmethod
    def stamp(m) -> float:
        return m.header.stamp.sec + m.header.stamp.nsec * 1e-9


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('cases')
    ap.add_argument('out')
    ap.add_argument('--part', type=int, default=0)
    ap.add_argument('--parts', type=int, default=1)
    ap.add_argument('--v', type=float, default=20.0 / 3.6)
    ap.add_argument('--settle', type=float, default=0.6)
    ap.add_argument('--limit', type=int, default=0)
    ap.add_argument('--world', default=str(ROOT / 'worlds' / 'terrain_0100_mu07' / 'terrain_0100_mu07.sdf'))
    a = ap.parse_args(argv)
    cases = json.loads(Path(a.cases).read_text())['cases'][a.part::a.parts]
    if a.limit:
        cases = cases[:a.limit]
    out = Path(a.out)
    done = {}
    if out.exists():                                  # resume
        done = {r['case']: r for r in json.loads(out.read_text())}
    sdf = loop_copy(a.world)
    urdf_path = out.with_suffix('.urdf')
    xacro_path = os.path.join(get_package_share_directory('stateLattice'), 'urdf', 'mrzr_d4.urdf.xacro')
    urdf_path.write_text(xacro.process_file(xacro_path, mappings={
        'wheel_slip': 'true', 'steer_p_gain': '10.0', 'gt_odom_rate': '100'}).toxml())
    env = {**os.environ, 'GZ_SIM_RESOURCE_PATH': os.path.dirname(sdf)}
    server = subprocess.Popen(['gz', 'sim', '-s', sdf], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        sv = Survey(sdf, str(urdf_path), a.v, a.settle)
        for _ in range(120):                          # wait for the world
            try:
                sv.step(0)
                break
            except RuntimeError:
                time.sleep(1.0)
        results = list(done.values())
        t_start = time.monotonic()
        for i, c in enumerate(cases):
            if c['case'] in done:
                continue
            try:
                r = sv.run_case(c)
            except RuntimeError as e:
                print(f"case {c['case']}: {e}", flush=True)
                r = {**c, 'outcome': 'error', 'error': str(e), 's_end': float('nan'), 'v_min_near': float('nan'),
                     'trace': []}
            results.append(r)
            if len(results) % 10 == 0 or i == len(cases) - 1:
                out.write_text(json.dumps(results))
            el = time.monotonic() - t_start
            print(f"[{i + 1}/{len(cases)}] case {c['case']} spike {c['spike']} h {c['height_m']} {c['align']}: "
                  f"{r['outcome']} (s {r['s_end']:.2f}, v_min {r['v_min_near']:.2f}) {el / (i + 1):.1f} s/case",
                  flush=True)
        out.write_text(json.dumps(results))
    finally:
        server.terminate()
        try:
            server.wait(10)
        except subprocess.TimeoutExpired:
            server.kill()


if __name__ == '__main__':
    main()
