"""Streams the loop to prmmviz (prmm-tools), so the PRMM can be watched beside the Gazebo window: the
vehicle's pose and outline, the planner's current path and the driven trail, a few times a second.

    ros2 run lattice_loop prmmviz_bridge --ros-args -p url:=http://localhost:8000 -p vehicle:=box

prmmviz paths: `plan` (the planner's current path) and `driven` (the true rear-axle trail). The map frame
is the PRMM's: cell (row, col) is centred on (y, x) / cell_m. The vehicle outline is the body and four
wheels of the Gazebo vehicle (`box` or `detailed`), front wheels at the steering angle atan(L kappa) of the
controller's commanded curvature.

Wall-clock timer, outside the lock-step: it never slows a run, and it waits for prmmviz to come up.
"""

from __future__ import annotations

import json
import math
import urllib.error
import urllib.request

import rclpy
from nav_msgs.msg import Odometry
from nav_msgs.msg import Path as PathMsg
from rclpy.node import Node

from lattice_loop_msgs.msg import ControllerDebug

from .footprint import body
from .ros_conv import LATCHED, RELIABLE, declare, path_from_msg, state_of

# Vehicle geometry (vendor/ros2_simulation mrzr_d4.urdf.xacro, lattice_loop_gz mrzr_box.urdf.xacro)
L, HALF_TRACK, R_TIRE, W_TIRE = 2.04178, 0.6, 0.318853, 0.22319
MAX_STEER = math.radians(20.0)   # bicycle-model steering limit
VEHICLE = {'wheelbase_m': L, 'tire_radius_m': R_TIRE, 'track_width_m': 2 * HALF_TRACK, 'tire_width_m': W_TIRE}
TRAIL_STEP_M = 0.05   # the driven trail is sampled this finely between states, so its cells touch


def outline(vehicle: str, steer: float) -> list[dict]:
    x0, x1, hw = body(vehicle, VEHICLE)   # x forward from the rear axle, y left
    rects = [{'x_m': (x0 + x1) / 2, 'y_m': 0.0, 'length_m': x1 - x0, 'width_m': 2 * hw, 'kind': 'body'}]
    for x, yaw in ((0.0, 0.0), (L, math.degrees(steer))):
        for y in (HALF_TRACK, -HALF_TRACK):
            rects.append({'x_m': x, 'y_m': y, 'length_m': 2 * R_TIRE, 'width_m': W_TIRE,
                          'yaw_deg': yaw, 'kind': 'wheel'})
    return rects


class PrmmvizBridge(Node):
    def __init__(self):
        super().__init__('prmmviz_bridge')
        self.url = declare(self, 'url', 'http://localhost:8000').rstrip('/')
        self.vehicle = declare(self, 'vehicle', 'box')
        body(self.vehicle, VEHICLE)   # raises for an unknown vehicle
        rate = declare(self, 'rate_hz', 4.0)
        self.cell_m = None            # from prmmviz's /api/meta, once it answers
        self.state = None
        self.steer = 0.0
        self.plan_cells = None        # cells of the latest path, None once sent
        self.trail = []               # driven cells, in order
        self.last_xy = None
        self.sent_trail = 0
        self.sent_state = None
        self.warned = False
        self.create_subscription(Odometry, '/vehicle/state', self.on_state, LATCHED)
        self.create_subscription(PathMsg, '/planner/path', self.on_path, RELIABLE)
        self.create_subscription(ControllerDebug, '/controller/debug', self.on_debug, RELIABLE)
        self.create_timer(1.0 / rate, self.tick)

    def cell(self, x: float, y: float) -> list[int]:
        return [round(y / self.cell_m), round(x / self.cell_m)]

    def on_state(self, m: Odometry):
        self.state = state_of(m)
        if self.cell_m is None:
            return
        xy = (self.state['x'], self.state['y'])
        if self.last_xy is None:
            pts = [xy]
        else:
            n = max(1, math.ceil(math.dist(self.last_xy, xy) / TRAIL_STEP_M))
            pts = [(self.last_xy[0] + (xy[0] - self.last_xy[0]) * k / n,
                    self.last_xy[1] + (xy[1] - self.last_xy[1]) * k / n) for k in range(1, n + 1)]
        self.last_xy = xy
        for p in pts:
            c = self.cell(*p)
            if not self.trail or c != self.trail[-1]:
                self.trail.append(c)

    def on_path(self, m: PathMsg):
        if self.cell_m is None:
            return
        xy, _ = path_from_msg(m)
        cells = []
        for x, y in xy:
            c = self.cell(x, y)
            if not cells or c != cells[-1]:
                cells.append(c)
        self.plan_cells = cells

    def on_debug(self, m: ControllerDebug):
        self.steer = max(-MAX_STEER, min(MAX_STEER, math.atan(L * m.kappa)))

    def request(self, method: str, path: str, body=None):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(self.url + path, data=data, method=method,
                                     headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(req, timeout=0.5) as resp:
            return json.loads(resp.read() or b'null')

    def tick(self):
        try:
            if self.cell_m is None:
                meta = self.request('GET', '/api/meta')
                self.cell_m = float(meta['cell_m'])
                # a previous run's plan, trail and vehicle would otherwise stay on the map
                for p in ('/api/path/plan', '/api/path/driven', '/api/vehicle'):
                    self.request('DELETE', p)
                self.get_logger().info(f"prmmviz at {self.url}: dataset {meta['dataset']}, cell {self.cell_m} m")
                self.warned = False
                return
            if self.plan_cells is not None:
                self.request('PUT', '/api/path/plan', {'cells': self.plan_cells})
                self.plan_cells = None
            if len(self.trail) != self.sent_trail:
                self.request('PUT', '/api/path/driven', {'cells': self.trail})
                self.sent_trail = len(self.trail)
            s = self.state
            if s is not None and (s['ns'], self.steer) != self.sent_state:
                psi = (90.0 - math.degrees(s['yaw'])) % 360.0
                self.request('PUT', '/api/vehicle', {
                    'cell': self.cell(s['x'], s['y']),
                    'pose': {'x_m': s['x'], 'y_m': s['y'], 'psi_deg': psi},
                    'footprint': outline(self.vehicle, self.steer)})
                self.sent_state = (s['ns'], self.steer)
        except (urllib.error.URLError, OSError, ValueError, KeyError) as exc:
            if not self.warned:
                self.get_logger().warn(f'prmmviz at {self.url} not answering ({exc}); will keep trying')
                self.warned = True


def main():
    rclpy.init()
    node = PrmmvizBridge()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
