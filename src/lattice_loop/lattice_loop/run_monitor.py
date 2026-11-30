"""Run monitor: records every tick, decides the outcome, ends the run.

Records per tick (the vehicle state's stamp): pose, twist, the planner's status and speed cap, the
controller's debug output and command, and the published path. Outcomes:
    goal       the planner reports goal_reached (the run ends once the vehicle is stopped, or 5 s later)
    stuck      commanded to move (|v_cmd| > 0.3 m/s) but slower than 0.05 m/s for stuck_time_s
    no_path    no plan and stopped for stuck_time_s
    limit      no plan because the search ran out of its budget (expansion_cap, time_cap), and
               stopped for limit_time_s (each tick searches again at the full budget, so a stop
               at the limit costs much wall time); or the search of each tick ran out of its
               budget for limit_streak_s of sim time, also while the vehicle moves (on a slow
               map such a tick costs seconds of wall time, and the run would get to the wall-time
               limit of the sweep at a sim time that depends on the computer).
               summary.json: limit_rule 'stopped' or 'streak'.
    no_progress  not 1 m closer to the goal for progress_time_s (the sim's "loop")
    flipped    |roll| or |pitch| above 60 deg
    timeout    max_sim_time_s of sim time
At a stop (stuck, no_path) it logs the position, rho there (at the vehicle's heading and the worst
over headings) and the local heightmap (stop_<n>.npz, .png), as the brief asks. Then it writes
<run_dir>/run.npz and summary.json, publishes /loop/done and exits.
"""

from __future__ import annotations

import json
import math
import os
from pathlib import Path

import numpy as np
import rclpy
from geometry_msgs.msg import TwistStamped
from nav_msgs.msg import Odometry
from nav_msgs.msg import Path as PathMsg
from rclpy.node import Node
from std_msgs.msg import String

from lattice_loop_msgs.msg import ControllerDebug, PlannerStatus, SpeedCap

from .maps import cost_field, friction_map, load_config, load_prmm, terrain_grid, yaw_to_psi
from .ros_conv import LATCHED, RELIABLE, path_from_msg, stamp_ns, state_of, declare
from .vendor import add_paths

add_paths()

COLUMNS = ['t', 'x', 'y', 'z', 'roll', 'pitch', 'yaw', 'v', 'vy', 'wz',
           'v_plan', 'v_target', 'stop_at_end', 'plan_time_s', 'searches', 'expansions', 'rejected',
           'tracking_error_m', 'goal_distance_m', 'start_i', 'start_j', 'start_k',
           'gear', 'v_ref', 'v_cmd', 'kappa', 'cross_track_m', 'heading_error_rad', 'remaining_m',
           'target_x', 'target_y', 'path_len_m', 'start_exempt_cells', 'tilt_exempt_cells']


class RunMonitor(Node):
    def __init__(self):
        super().__init__('run_monitor')
        self.scenario = declare(self, 'scenario', 'terrain_0100_sw_ne')
        self.mu = declare(self, 'mu', 0.7)
        self.run_dir = Path(declare(self, 'run_dir', '/tmp/lattice_loop'))
        self.rocks = declare(self, 'rocks', True)
        self.stuck_time = declare(self, 'stuck_time_s', 10.0)
        self.progress_time = declare(self, 'progress_time_s', 40.0)
        self.max_sim = declare(self, 'max_sim_time_s', 300.0)
        self.limit_time = declare(self, 'limit_time_s', 2.0)
        self.limit_streak = declare(self, 'limit_streak_s', 3.0)
        self.meta = json.loads(declare(self, 'meta_json', '{}') or '{}')
        # The planner's configuration, also for launches without a meta (the bicycle loop).
        for k, v in (('prmm_heading', 'ccw_from_x'), ('rho_point', 'leading'), ('crop_margin_m', 10.0),
                     ('window_m', 20.0), ('start_mode', 'committed'), ('footprint', 'underbody'),
                     ('footprint_margin_m', 0.1), ('heuristic_cell_m', 1.0)):
            self.meta.setdefault(k, declare(self, k, v))
        self.meta.setdefault('ssp_overrides', json.loads(declare(self, 'ssp_overrides', '{}') or '{}'))
        self.run_dir.mkdir(parents=True, exist_ok=True)
        cfg = load_config(self.scenario, self.mu, {'costfield.prmm_heading': self.meta['prmm_heading'],
                                                   **self.meta['ssp_overrides']})
        prmm = load_prmm(cfg)
        self.cf = cost_field(prmm, cfg, friction_map(cfg, prmm))
        self.terrain, self.terrain_cell = terrain_grid(cfg['scenario']['map']['dataset'])
        self.inbox = {k: {} for k in ('state', 'status', 'cap', 'path', 'dbg', 'cmd')}
        self.rows: list[list[float]] = []
        self.statuses: list[str] = []
        self.paths: list[np.ndarray] = []
        self.stops: list[dict] = []
        self.last_cmd = TwistStamped()
        self.slow_since = None
        self.cap_since = None                   # first tick of the current run of ticks at the limit
        self.limit_rule = None
        self.best_goal_d = (math.inf, 0.0)      # closest approach to the goal and when
        self.t_goal = None
        self.outcome = None
        self.finished = False
        self.done_pub = self.create_publisher(String, '/loop/done', 10)
        self.create_subscription(Odometry, '/vehicle/state', lambda m: self.put('state', m), LATCHED)
        self.create_subscription(PlannerStatus, '/planner/status', lambda m: self.put('status', m), RELIABLE)
        self.create_subscription(SpeedCap, '/planner/speed_cap', lambda m: self.put('cap', m), RELIABLE)
        self.create_subscription(PathMsg, '/planner/path', lambda m: self.put('path', m), RELIABLE)
        self.create_subscription(ControllerDebug, '/controller/debug', lambda m: self.put('dbg', m), RELIABLE)
        self.create_subscription(TwistStamped, '/cmd_vel', self.on_cmd, RELIABLE)

    def on_cmd(self, m: TwistStamped):
        self.last_cmd = m

    def put(self, kind, m):
        if self.finished:
            return
        ns = stamp_ns(m.header.stamp)
        self.inbox[kind][ns] = m
        if all(ns in self.inbox[k] for k in ('state', 'status', 'cap', 'path', 'dbg')):
            self.record(ns)

    def record(self, ns):
        st, ps, cap, path, dbg = (self.inbox[k].pop(ns) for k in ('state', 'status', 'cap', 'path', 'dbg'))
        for box in self.inbox.values():
            for k in [k for k in box if k <= ns]:
                del box[k]
        s = state_of(st)
        xy, yaw = path_from_msg(path)
        plen = float(np.hypot(*np.diff(xy, axis=0).T).sum()) if len(xy) > 1 else 0.0
        self.rows.append([s['t'], s['x'], s['y'], s['z'], s['roll'], s['pitch'], s['yaw'], s['v'], s['vy'], s['wz'],
                          cap.v_plan, cap.v_target, float(cap.stop_at_end), ps.plan_time_s, ps.searches,
                          ps.expansions, ps.rejected, ps.tracking_error_m, ps.goal_distance_m,
                          ps.start_i, ps.start_j, ps.start_k, dbg.gear, dbg.v_ref, dbg.v_cmd, dbg.kappa,
                          dbg.cross_track_m, dbg.heading_error_rad, dbg.remaining_m, dbg.target_x, dbg.target_y, plen,
                          ps.start_exempt_cells, ps.tilt_exempt_cells])
        self.statuses.append(ps.status)
        self.paths.append(np.c_[np.full(len(xy), len(self.rows) - 1), xy, yaw] if len(xy) else np.zeros((0, 4)))
        if len(self.rows) % 200 == 0:
            self.save('running')                 # checkpoint: a killed run still leaves its data
        self.check(s, ps, dbg)

    def check(self, s, ps, dbg):
        t = s['t']
        if self.t_goal is None and ps.status == 'goal_reached':
            self.t_goal = t
            self.get_logger().info(f'goal reached at t = {t:.2f} s')
        if self.t_goal is not None:
            if abs(s['v']) < 0.05 or t - self.t_goal > 5.0:
                return self.finish('goal')
            return
        if abs(s['roll']) > math.radians(60) or abs(s['pitch']) > math.radians(60):
            return self.finish('flipped')
        if t >= self.max_sim:
            return self.finish('timeout')
        # no progress: the vehicle moves but has not got 1 m closer to the goal for progress_time_s
        # (e.g. driving into a pocket and backing out again; the sim reports this as "loop")
        if ps.goal_distance_m < self.best_goal_d[0] - 1.0:
            self.best_goal_d = (ps.goal_distance_m, t)
        elif t - self.best_goal_d[1] > self.progress_time:
            self.log_stop(s, 'no_progress')
            return self.finish('no_progress')
        at_limit = ps.status in ('expansion_cap', 'time_cap')
        if not at_limit:
            self.cap_since = None
        elif self.cap_since is None:
            self.cap_since = t
        elif t - self.cap_since >= self.limit_streak - 1e-9:
            self.limit_rule = 'streak'
            self.log_stop(s, 'limit')
            return self.finish('limit')
        moving_cmd = abs(dbg.v_cmd) > 0.3
        no_plan = ps.status not in ('goal', 'frontier', 'goal_plan')
        if abs(s['v']) < 0.05 and (moving_cmd or no_plan):
            if self.slow_since is None:
                self.slow_since = t
            elif (ps.status in ('expansion_cap', 'time_cap') and not moving_cmd
                  and t - self.slow_since >= self.limit_time):
                self.limit_rule = 'stopped'
                self.log_stop(s, 'limit')
                return self.finish('limit')
            elif t - self.slow_since >= self.stuck_time:
                kind = ('stuck' if moving_cmd else
                        'limit' if ps.status in ('expansion_cap', 'time_cap') else 'no_path')
                self.limit_rule = 'stopped' if kind == 'limit' else None
                self.log_stop(s, kind)
                return self.finish(kind)
        else:
            self.slow_since = None

    def log_stop(self, s, kind):
        """Position, rho and the local heightmap where the vehicle stopped."""
        psi = float(yaw_to_psi(s['yaw']))
        rho_h, rho_w = self.cf.truth(s['x'], s['y'], psi)
        cell = self.cf.cell_m
        r0, c0 = int(round(s['y'] / cell)), int(round(s['x'] / cell))
        win = 30
        rs = slice(max(0, r0 - win), r0 + win + 1)
        cs = slice(max(0, c0 - win), c0 + win + 1)
        hfile = 'heightmap.npy' if self.rocks else 'heightmap_base.npy'
        # the terrain on the PRMM grid, or the (coarser) Gazebo terrain, read at the PRMM cells
        hmap = np.load(self.terrain / hfile, mmap_mode='r')
        tr = np.clip(np.rint(np.arange(rs.start, rs.stop) * cell / self.terrain_cell).astype(int), 0, hmap.shape[0] - 1)
        tc = np.clip(np.rint(np.arange(cs.start, cs.stop) * cell / self.terrain_cell).astype(int), 0, hmap.shape[1] - 1)
        h = np.asarray(hmap[np.ix_(tr, tc)])
        worst = np.asarray(self.cf.worst[rs, cs])
        n = len(self.stops)
        info = {'kind': kind, 't': round(s['t'], 2), 'x': round(s['x'], 3), 'y': round(s['y'], 3),
                'psi_deg': round(psi, 1), 'rho_at_heading': round(float(rho_h), 3), 'rho_worst': round(float(rho_w), 3),
                'heightmap_file': str(self.terrain / hfile), 'heightmap_origin_rc': [rs.start, cs.start],
                'height_range_m': [round(float(h.min()), 3), round(float(h.max()), 3)], 'file': f'stop_{n}.npz'}
        np.savez_compressed(self.run_dir / f'stop_{n}.npz', height=h, rho_worst=worst, origin_rc=[rs.start, cs.start])
        try:
            import matplotlib
            matplotlib.use('Agg')
            import matplotlib.pyplot as plt
            fig, ax = plt.subplots(1, 2, figsize=(9, 4))
            ext = [(cs.start - 0.5) * cell, (cs.stop - 0.5) * cell, (rs.start - 0.5) * cell, (rs.stop - 0.5) * cell]
            im = ax[0].imshow(h, origin='lower', extent=ext, cmap='terrain')
            fig.colorbar(im, ax=ax[0], label='height [m]')
            im = ax[1].imshow(worst, origin='lower', extent=ext, cmap='RdYlGn', vmin=0.5, vmax=2.0)
            fig.colorbar(im, ax=ax[1], label='worst rho')
            for a in ax:
                a.plot(s['x'], s['y'], 'k^')
                a.arrow(s['x'], s['y'], math.cos(s['yaw']), math.sin(s['yaw']), head_width=0.2, color='k')
            ax[0].set_title(f'{self.terrain.name}/{hfile} around the stop')
            ax[1].set_title(f'rho at heading {float(rho_h):.2f}, worst {float(rho_w):.2f}')
            fig.tight_layout()
            fig.savefig(self.run_dir / f'stop_{n}.png', dpi=110)
            plt.close(fig)
        except Exception as e:  # plotting is a convenience
            self.get_logger().warn(f'stop plot failed: {e}')
        self.stops.append(info)
        self.get_logger().warn(f'stop: {info}')

    def save(self, outcome):
        rows = np.array(self.rows, dtype=float)
        paths = np.concatenate(self.paths) if self.paths else np.zeros((0, 4))
        tmp = self.run_dir / 'run.tmp.npz'
        np.savez_compressed(tmp, ticks=rows, columns=np.array(COLUMNS), status=np.array(self.statuses), paths=paths)
        tmp.replace(self.run_dir / 'run.npz')
        summary = {'outcome': outcome, 'scenario': self.scenario, 'mu': self.mu, 'rocks': self.rocks,
                   't_goal': self.t_goal, 'ticks': len(rows), 'stops': self.stops, 'limit_rule': self.limit_rule,
                   **self.meta}
        (self.run_dir / 'summary.tmp.json').write_text(json.dumps(summary, indent=2))
        (self.run_dir / 'summary.tmp.json').replace(self.run_dir / 'summary.json')

    def finish(self, outcome):
        if self.finished:
            return
        self.finished = True
        self.outcome = outcome
        self.save(outcome)
        self.get_logger().info(f'run finished: {outcome} after {len(self.rows)} ticks -> {self.run_dir}')
        for _ in range(3):
            self.done_pub.publish(String(data=outcome))
        raise SystemExit


def main():
    rclpy.init()
    node = RunMonitor()
    try:
        rclpy.spin(node)
    except (SystemExit, KeyboardInterrupt, rclpy.executors.ExternalShutdownException):
        pass
    if not node.finished and node.rows:
        try:
            node.finish('interrupted')
        except SystemExit:
            pass
    node.destroy_node()
    rclpy.try_shutdown()
    os._exit(0)


if __name__ == '__main__':
    main()
