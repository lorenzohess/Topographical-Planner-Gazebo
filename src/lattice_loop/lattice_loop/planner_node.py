"""Planner node: ssp's lattice search in the loop (lattice_loop.planner_core), once per tick.

    sub /vehicle/state          nav_msgs/Odometry (pose and twist of base_link, frame map)
    sub /perception/local_map   lattice_loop_msgs/LocalMap
    sub /goal_pose              geometry_msgs/PoseStamped (optional; default: the scenario's goal)
    pub /planner/path           nav_msgs/Path, frame map, orientation = the way the vehicle faces
    pub /planner/speed_cap      lattice_loop_msgs/SpeedCap (v_plan, stop_at_end)
    pub /planner/status         lattice_loop_msgs/PlannerStatus

A tick runs when the state and the local map with the same stamp have both arrived, and every
output carries that stamp. Settings: ssp's config files plus the loop overrides (maps.py); the
parameters below change the window, the friction and the replanning policy.
"""

from __future__ import annotations

import json
import math

import rclpy
from geometry_msgs.msg import PoseStamped
from nav_msgs.msg import Odometry
from nav_msgs.msg import Path as PathMsg
from rclpy.node import Node

from lattice_loop_msgs.msg import LocalMap as LocalMapMsg
from lattice_loop_msgs.msg import PlannerStatus, SpeedCap

from . import footprint as fp
from .maps import friction_map, load_config, load_prmm
from .planner_core import LoopPlanner
from .ros_conv import LATCHED, RELIABLE, local_map_from_msg, path_to_msg, stamp_ns, state_of, declare


class PlannerNode(Node):
    def __init__(self):
        super().__init__('planner')
        scenario = declare(self, 'scenario', 'terrain_0100_sw_ne')
        mu = declare(self, 'mu', 0.7)
        window = declare(self, 'window_m', 20.0)
        start_mode = declare(self, 'start_mode', 'committed')
        lower = declare(self, 'lower_speed', True)
        v_step = declare(self, 'v_step_kmh', 5.0)
        v_min = declare(self, 'v_min_kmh', 5.0)
        max_err = declare(self, 'max_tracking_error_m', 1.0)
        reuse = declare(self, 'reuse_same_start', True)
        v_tol = declare(self, 'v_meas_tolerance', 0.1)
        commit_decel = declare(self, 'commit_decel', 2.0)
        rho_point = declare(self, 'rho_point', 'leading')
        if rho_point not in ('leading', 'rear_axle'):
            raise ValueError(f'rho_point must be leading or rear_axle, not {rho_point!r}')
        prmm_heading = declare(self, 'prmm_heading', 'ccw_from_x')
        kind = declare(self, 'footprint', 'underbody')
        margin = declare(self, 'footprint_margin_m', 0.1)
        body = declare(self, 'vehicle', 'box')
        # wall-clock limit of one search; none by default, so that the result does not depend on the
        # computer. It applies from the second tick: the first search of a run takes some seconds, and
        # in step_mode:=realtime Gazebo stays paused until the command of the first tick is out.
        cap = declare(self, 'plan_time_cap_s', 'auto')
        cap_s = 0.0 if cap in ('auto', '') else float(cap)
        self.cap_s = cap_s if cap_s > 0 else math.inf
        ssp_overrides = json.loads(declare(self, 'ssp_overrides', '{}') or '{}')
        v = load_config(scenario, mu, ssp_overrides)['vehicle']
        foot = fp.make(kind, body, v, float(margin))
        # leading: rho at the vehicle's leading edge, ssp's footprint (front L + r driving forward,
        # rear r behind the rear axle in reverse); rear_axle: at the reference point (ssp's default).
        # With a footprint, ssp's own line of cells is the rear axle's (costs, curvature, friction).
        front, rear = ((v['wheelbase_m'] + v['tire_radius_m'], v['tire_radius_m'])
                       if rho_point == 'leading' and foot is None else (0.0, 0.0))
        cfg = load_config(scenario, mu, {'planner.window_m': float(window), 'costfield.rho_point_front_m': front,
                                         'costfield.rho_point_rear_m': rear, 'costfield.prmm_heading': prmm_heading,
                                         'planner.max_planning_time_s': math.inf, **ssp_overrides})
        prmm = load_prmm(cfg)
        self.core = LoopPlanner(cfg, prmm, friction_map(cfg, prmm), start_mode=start_mode,
                                max_tracking_error_m=max_err, lower_speed=lower, v_step_kmh=v_step,
                                v_min_kmh=v_min, reuse_same_start=reuse, v_meas_tolerance=v_tol,
                                commit_decel=commit_decel, footprint=foot,
                                heuristic_cell_m=declare(self, 'heuristic_cell_m', 1.0))
        gx = declare(self, 'goal_x', math.nan)
        gy = declare(self, 'goal_y', math.nan)
        if math.isnan(gx) or math.isnan(gy):
            gx, gy = cfg['scenario']['goal']['x_m'], cfg['scenario']['goal']['y_m']
        t_h = self.core.set_goal(gx, gy)
        where = (f'rho at {rho_point} (front {front:.2f} m, rear {rear:.2f} m)' if foot is None else
                 f'footprint {kind} of the {body} vehicle, x {foot.check[0]:.2f}..{foot.check[1]:.2f} m, '
                 f'y +-{foot.check[2]:.2f} m (margin {margin} m), {self.core.footprint_entries} cells traced; '
                 f'outline on the map')
        self.get_logger().info(
            f'{scenario}, mu {mu}, window {window} m, ssp overrides {ssp_overrides}, start {start_mode}, {where}, PRMM heading {prmm_heading}, '
            f'search time cap {"none" if math.isinf(self.cap_s) else f"{self.cap_s:g} s from the second tick"}; lattice '
            f'{[p.name for p in self.core.lattice_paths]}; goal ({gx}, {gy}), heuristic {t_h:.2f} s')
        self.states: dict[int, Odometry] = {}
        self.maps: dict[int, LocalMapMsg] = {}
        self.last_ns = -1
        self.pub_path = self.create_publisher(PathMsg, '/planner/path', RELIABLE)
        self.pub_cap = self.create_publisher(SpeedCap, '/planner/speed_cap', RELIABLE)
        self.pub_status = self.create_publisher(PlannerStatus, '/planner/status', RELIABLE)
        self.create_subscription(Odometry, '/vehicle/state', self.on_state, LATCHED)
        self.create_subscription(LocalMapMsg, '/perception/local_map', self.on_map, RELIABLE)
        self.create_subscription(PoseStamped, '/goal_pose', self.on_goal, RELIABLE)

    def on_goal(self, m: PoseStamped):
        t = self.core.set_goal(m.pose.position.x, m.pose.position.y)
        self.get_logger().info(f'new goal ({m.pose.position.x:.2f}, {m.pose.position.y:.2f}), heuristic {t:.2f} s')

    def on_state(self, m: Odometry):
        ns = stamp_ns(m.header.stamp)
        if ns > self.last_ns:
            self.states[ns] = m
            self.try_tick(ns)

    def on_map(self, m: LocalMapMsg):
        ns = stamp_ns(m.header.stamp)
        if ns > self.last_ns:
            self.maps[ns] = m
            self.try_tick(ns)

    def try_tick(self, ns: int):
        if ns not in self.states or ns not in self.maps:
            return
        state, lm = self.states.pop(ns), self.maps.pop(ns)
        for d in (self.states, self.maps):
            for k in [k for k in d if k <= ns]:
                del d[k]
        self.last_ns = ns
        s = state_of(state)
        r = self.core.tick(s['x'], s['y'], s['yaw'], s['v'], local_map_from_msg(lm))
        self.core.pc['max_planning_time_s'] = self.cap_s
        header = state.header
        header.frame_id = 'map'
        cap = SpeedCap(header=header, v_plan=float(r.v_plan), v_target=float(r.v_target),
                       v_measured=float(r.v_measured), stop_at_end=bool(r.stop_at_end))
        st = PlannerStatus(header=header, status=r.status, start_mode=r.start_mode,
                           start_i=int(r.start[0]), start_j=int(r.start[1]), start_k=int(r.start[2]),
                           plan_time_s=float(r.plan_time_s), searches=int(r.searches),
                           expansions=int(r.expansions), rejected=int(r.rejected), v_plan=float(r.v_plan),
                           v_target=float(r.v_target), v_measured=float(r.v_measured),
                           tracking_error_m=float(r.tracking_error_m), goal_distance_m=float(r.goal_distance_m),
                           start_exempt_cells=int(r.start_exempt), tilt_exempt_cells=int(r.tilt_exempt))
        self.pub_status.publish(st)
        self.pub_cap.publish(cap)
        self.pub_path.publish(path_to_msg(r.path.xy, r.path.yaw, header))
        if r.start_exempt:
            self.get_logger().warn(f't = {s["t"]:.2f} s: footprint at the search start {r.start} covers '
                                   f'{r.start_exempt} lethal cells; ignored in this search')
        if r.tilt_exempt:
            self.get_logger().warn(f't = {s["t"]:.2f} s: tilt margin at the search start {r.start} is below the '
                                   f'lethal margin; {r.tilt_exempt} CG cells ignored in this search')
        if r.status not in ('frontier', 'goal', 'goal_plan', 'goal_reached'):
            self.get_logger().warn(f't = {s["t"]:.2f} s: {r.status} from {r.start} at ({s["x"]:.2f}, {s["y"]:.2f})')


def main():
    rclpy.init()
    node = PlannerNode()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, rclpy.executors.ExternalShutdownException):
        pass
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
