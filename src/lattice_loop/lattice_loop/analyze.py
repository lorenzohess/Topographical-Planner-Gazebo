"""Metrics and plots of loop runs (the run monitor's run.npz and summary.json).

    python3 -m lattice_loop.analyze RUN_DIR [RUN_DIR ...] [--table results/table.md]

Per run, writes RUN_DIR/metrics.json and RUN_DIR/run.png: driven path and plans over the PRMM,
tracking error, speed and v_plan over time.

Metrics:
    driven length        sum of the distances between consecutive ticks (20 Hz) of the true pose
    tracking error       distance from the vehicle to the path published at the previous tick, i.e.
                         the path the controller was following during the step (max, RMS)
    lowest rho           heading-aware rho (linear in psi, as ssp's metrics) along the driven path,
                         sampled every 0.1 m, at the heading the vehicle faced: at the rear-axle
                         centre, and at the leading edge (front of the front tires, L + r ahead,
                         driving forward; back of the rear tires, r behind, in reverse)
    peak lateral accel.  max of |v * yaw rate| over the ticks (true twist; a 10 ms average)
    planning time        wall time of the searches of a tick (ticks without a search left out)
    sim time to goal     from the first tick to the planner's goal_reached
    time to goal         driven length / the planner's speed (vehicle.speed_kmh), goal runs only
    risk exposure        integral of phi(rho) ds along the driven path (rho at the heading, rear-axle
                         centre, every 0.1 m); phi = clamp((tau_safe - rho) / (tau_safe - tau_min), 0, 1)^p,
                         the risk term of ssp's cost, which does not depend on risk_lambda
    slide/roll length    driven length where |v * yaw rate| > min(mu g, a_y^T): the vehicle would slide
                         (model 2) or roll over (model 3)
    dead-end rejections  window-edge nodes the dead-end check rejected, summed over the searches
    tilt margin          (tilt.py) at every tick, at the CG (a_2 ahead of the rear axle along the yaw),
                         on the slope layer, with the measured a_y = v * yaw rate and the run's mu,
                         whether or not the planner used the tilt check: the smallest margin, the
                         driven length with m < 1 (the vehicle would slide or tip) and with m < m_safe,
                         and the tilt exposure, the integral of r(m) ds (r: the tilt risk term)
    attitude error       RMS of the roll and of the pitch the slope layer predicts at the rear-axle
                         centre minus those Gazebo measured, at ticks below 3 m/s
    sideslip length      driven length where the measured lateral speed |vy| > 0.5 m/s
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np

from . import tilt as tl
from .maps import cost_field as mapped_cost_field, friction_map, load_config, load_prmm, yaw_to_psi
from .vendor import add_paths

add_paths()
from ssp.costfield import CostField  # noqa: E402

_CF_CACHE: dict = {}


def cost_field(scenario: str, mu: float, prmm_heading: str = 'cw_from_y', overrides: dict | None = None) -> CostField:
    key = (scenario, mu, prmm_heading, json.dumps(overrides or {}, sort_keys=True))
    if key not in _CF_CACHE:
        cfg = load_config(scenario, mu, {'costfield.prmm_heading': prmm_heading, **(overrides or {})})
        prmm = load_prmm(cfg)
        _CF_CACHE[key] = (mapped_cost_field(prmm, cfg, friction_map(cfg, prmm)), cfg)
    return _CF_CACHE[key]


def load_run(run_dir: Path):
    d = np.load(run_dir / 'run.npz', allow_pickle=False)
    cols = [str(c) for c in d['columns']]
    ticks = {c: d['ticks'][:, i] for i, c in enumerate(cols)} if len(d['ticks']) else {c: np.zeros(0) for c in cols}
    return ticks, [str(s) for s in d['status']], d['paths'], json.loads((run_dir / 'summary.json').read_text())


def resample_path(x, y, yaw, step=0.1):
    seg = np.hypot(np.diff(x), np.diff(y))
    s = np.r_[0.0, np.cumsum(seg)]
    if s[-1] <= 0:
        return x[:1], y[:1], yaw[:1]
    q = np.arange(0.0, s[-1], step)
    yu = np.unwrap(yaw)
    return np.interp(q, s, x), np.interp(q, s, y), np.interp(q, s, yu)


def metrics(run_dir: Path) -> dict:
    T, status, paths, summ = load_run(run_dir)
    # rho as the run's planner read it (its PRMM heading convention)
    ov = summ.get('ssp_overrides', {})
    cf, cfg = cost_field(summ['scenario'], float(summ['mu']), summ.get('prmm_heading', 'cw_from_y'), ov)
    n = len(T['t'])
    out = {'run': run_dir.name, 'outcome': summ['outcome'], 'scenario': summ['scenario'], 'mu': summ['mu'],
           'rocks': summ.get('rocks'), **{k: summ[k] for k in ('vehicle', 'start_mode', 'window_m') if k in summ},
           'rho_point': summ.get('rho_point', 'rear_axle'), 'crop_margin_m': summ.get('crop_margin_m', 4.0),
           'prmm_heading': summ.get('prmm_heading', 'cw_from_y'),
           'speed_kmh': cfg['vehicle']['speed_kmh'], 'risk_lambda': cfg['costfield']['risk_lambda'],
           'geometric_check': cfg['costfield']['geometric_check'], 'dynamic_check': cfg['costfield']['dynamic_check'],
           'allow_reverse': cfg['planner']['allow_reverse'], 'max_expansions': cfg['planner']['max_expansions'],
           'ssp_overrides': ov}
    if n < 2:
        return out
    x, y, yaw, v, wz = T['x'], T['y'], T['yaw'], T['v'], T['wz']
    step = np.hypot(np.diff(x), np.diff(y))
    err = T['tracking_error_m'][1:]
    err = err[np.isfinite(err)]
    xs, ys, yws = resample_path(x, y, yaw)
    rho_h, rho_w = cf.truth(xs, ys, yaw_to_psi(yws))
    i_min = int(np.argmin(rho_h))
    # the leading edge: front of the front tires driving forward, back of the rear tires in reverse
    v_cfg = cfg['vehicle']
    lead = np.where(T['gear'] < 0, -v_cfg['tire_radius_m'], v_cfg['wheelbase_m'] + v_cfg['tire_radius_m'])
    xl, yl = x + lead * np.cos(yaw), y + lead * np.sin(yaw)
    xls, yls, ylws = resample_path(xl, yl, yaw)
    rho_l, _ = cf.truth(xls, yls, yaw_to_psi(ylws))
    j_min = int(np.argmin(rho_l))
    a_lat = np.abs(v * wz)
    a_lim = min(float(summ['mu']) * cfg['vehicle']['gravity_mps2'], cf.a_rollover)
    over = (a_lat[1:] > a_lim) | (a_lat[:-1] > a_lim)
    searched = T['searches'] > 0
    pt = T['plan_time_s'][searched]
    t0 = T['t'][0]
    gx, gy = cfg['scenario']['goal']['x_m'], cfg['scenario']['goal']['y_m']
    rev = T['gear'] < 0
    out.update({
        'driven_m': round(float(step.sum()), 2),
        'reverse_m': round(float(step[rev[1:]].sum()), 2),
        'gear_changes': int(np.sum(np.abs(np.diff(T['gear'][T['gear'] != 0])) > 0)),
        'tracking_error_max_m': round(float(err.max()), 3) if len(err) else None,
        'tracking_error_rms_m': round(float(np.sqrt(np.mean(err ** 2))), 3) if len(err) else None,
        'cross_track_max_m': round(float(np.abs(T['cross_track_m']).max()), 3),
        'min_rho_heading': round(float(rho_h[i_min]), 3),
        'min_rho_at': [round(float(xs[i_min]), 2), round(float(ys[i_min]), 2)],
        'length_rho_lt_1_m': round(float((rho_h < 1.0).sum() * 0.1), 1),
        'length_rho_lt_tau_safe_m': round(float((rho_h < cf.tau_safe).sum() * 0.1), 1),
        'min_rho_worst': round(float(rho_w.min()), 3),
        'min_rho_lead': round(float(rho_l[j_min]), 3),
        'min_rho_lead_at': [round(float(xls[j_min]), 2), round(float(yls[j_min]), 2)],
        'length_rho_lead_lt_1_m': round(float((rho_l < 1.0).sum() * 0.1), 1),
        'risk_exposure_m': round(float(np.asarray(cf.phi(rho_h)).sum() * 0.1), 2),
        'slide_roll_m': round(float(step[over].sum()), 2),
        'a_lat_limit_mps2': round(a_lim, 2),
        'dead_end_rejections': int(T['rejected'].sum()),
        'peak_lat_accel_mps2': round(float(a_lat.max()), 2),
        'p99_lat_accel_mps2': round(float(np.percentile(a_lat, 99)), 2),
        'max_speed_mps': round(float(np.abs(v).max()), 2),
        'max_v_plan_mps': round(float(T['v_plan'].max()), 2),
        'max_over_cap_mps': round(float(np.max(np.abs(T['v_cmd']) - T['v_plan'])), 3),
        'replans': int(searched.sum()),
        'searches': int(T['searches'].sum()),
        'plan_time_mean_s': round(float(pt.mean()), 4) if len(pt) else None,
        'plan_time_p95_s': round(float(np.percentile(pt, 95)), 4) if len(pt) else None,
        'plan_time_max_s': round(float(pt.max()), 4) if len(pt) else None,
        'no_plan_ticks': int(sum(s not in ('goal', 'frontier', 'goal_plan', 'goal_reached') for s in status)),
        'lowered_target_ticks': int(np.sum(T['v_target'] < T['v_target'].max() - 1e-6)),
        'sim_time_to_goal_s': round(summ['t_goal'] - t0, 2) if summ.get('t_goal') else None,
        'sim_time_s': round(float(T['t'][-1] - t0), 2),
        'time_to_goal_s': (round(float(step.sum()) / (cfg['vehicle']['speed_kmh'] / 3.6), 2)
                           if summ['outcome'] == 'goal' else None),
        'final_goal_distance_m': round(float(math.hypot(x[-1] - gx, y[-1] - gy)), 2),
        'stops': summ.get('stops', []),
    })
    out.update(tilt_metrics(T, cfg, float(summ['mu']), step))
    return out


def tilt_metrics(T: dict, cfg: dict, mu: float, step: np.ndarray) -> dict:
    tc = cfg['tilt']
    out = {'tilt_enabled': bool(tc['enabled']), 'tilt_risk_lambda': tc['risk_lambda']}
    try:
        layers = tl.MappedTilt(cfg['scenario']['map']['dataset'], float(tc['r_fit_m']))
    except FileNotFoundError:
        return out                                   # no base heights for this map
    P = tl.Params.from_cfg(cfg)
    veh = P.veh
    res = layers.cell_m
    rows, cols = layers.shape
    x, y, yaw, v = T['x'], T['y'], T['yaw'], T['v']

    def at(px, py):
        r = np.clip(np.rint(py / res).astype(int), 0, rows - 1)
        c = np.clip(np.rint(px / res).astype(int), 0, cols - 1)
        return np.asarray(layers.zx[r, c], float), np.asarray(layers.zy[r, c], float)

    c, s = np.cos(yaw), np.sin(yaw)
    p, q = at(x + veh.a2 * c, y + veh.a2 * s)
    m = tl.margin(p, q, mu, c, s, v * T['wz'], veh)
    seg = lambda mask: float(step[mask[1:] | mask[:-1]].sum())           # noqa: E731
    i = int(np.argmin(m))
    pa, qa = at(x, y)
    th, ph = tl.attitude(pa, qa, c, s)
    slow = np.abs(v) < 3.0
    err_r = np.degrees(ph - T['roll'])[slow]
    err_p = np.degrees(-th - T['pitch'])[slow]                          # ROS pitch > 0: nose down
    out.update({
        'tilt_margin_min': round(float(m[i]), 3),
        'tilt_margin_min_at': [round(float(x[i]), 2), round(float(y[i]), 2)],
        'tilt_lethal_m': round(seg(m < 1.0), 2),
        'tilt_risk_m': round(seg(m < P.m_safe), 2),
        'tilt_exposure_m': round(float((0.5 * (P.risk(m)[1:] + P.risk(m)[:-1]) * step).sum()), 2),
        'max_roll_deg': round(float(np.degrees(np.abs(T['roll']).max())), 1),
        'max_pitch_deg': round(float(np.degrees(np.abs(T['pitch']).max())), 1),
        'roll_err_rms_deg': round(float(np.sqrt(np.mean(err_r ** 2))), 2) if len(err_r) else None,
        'pitch_err_rms_deg': round(float(np.sqrt(np.mean(err_p ** 2))), 2) if len(err_p) else None,
        'sideslip_m': round(seg(np.abs(T['vy']) > 0.5), 2),
    })
    return out


def plot(run_dir: Path, m: dict) -> Path:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.gridspec import GridSpec
    T, status, paths, summ = load_run(run_dir)
    cf, cfg = cost_field(summ['scenario'], float(summ['mu']), summ.get('prmm_heading', 'cw_from_y'),
                         summ.get('ssp_overrides', {}))
    fig = plt.figure(figsize=(15, 8.5))
    gs = GridSpec(3, 2, width_ratios=[1.15, 1], figure=fig)
    ax = fig.add_subplot(gs[:, 0])
    res = cf.cell_m
    # the map around the run (start, goal, driven path) only: a 1 km map has 10^8 cells
    sc = cfg['scenario']
    px = np.r_[sc['start']['x_m'], sc['goal']['x_m'], T['x']]
    py = np.r_[sc['start']['y_m'], sc['goal']['y_m'], T['y']]
    c0, c1 = (max(0, int((px.min() - 20) / res)), min(cf.cols, int((px.max() + 20) / res) + 1))
    r0, r1 = (max(0, int((py.min() - 20) / res)), min(cf.rows, int((py.max() + 20) / res) + 1))
    step = max(1, int(max(r1 - r0, c1 - c0) // 2000))
    ext = [(c0 - 0.5) * res, (c1 - 0.5) * res, (r0 - 0.5) * res, (r1 - 0.5) * res]
    ax.imshow(np.clip(np.asarray(cf.worst[r0:r1:step, c0:c1:step]), 0, 2.0), origin='lower', extent=ext,
              cmap='RdYlGn', vmin=0.5, vmax=2.0, interpolation='nearest')
    if len(paths):
        ticks = paths[:, 0].astype(int)
        for k in np.unique(ticks)[::5]:
            sel = ticks == k
            ax.plot(paths[sel, 1], paths[sel, 2], '-', color='tab:blue', lw=0.5, alpha=0.35)
    ax.plot([], [], '-', color='tab:blue', lw=0.8, label='plans (every 5th tick)')
    if len(T['x']):
        ax.plot(T['x'], T['y'], 'k-', lw=1.6, label='driven (true pose)')
        rev = T['gear'] < 0
        ax.plot(T['x'][rev], T['y'][rev], '.', color='tab:purple', ms=3, label='reverse')
    ax.plot(sc['start']['x_m'], sc['start']['y_m'], 'bs', ms=8, label='start')
    ax.plot(sc['goal']['x_m'], sc['goal']['y_m'], 'r*', ms=14, label='goal')
    for st in summ.get('stops', []):
        ax.plot(st['x'], st['y'], 'mx', ms=12, mew=2.5, label=f"{st['kind']} ({st['x']:.1f}, {st['y']:.1f})")
    if m.get('min_rho_at'):
        ax.plot(*m['min_rho_at'], 'o', mfc='none', mec='m', ms=10, label=f"lowest rho {m['min_rho_heading']}")
    ax.set_xlim(ext[0], ext[1])
    ax.set_ylim(ext[2], ext[3])
    ax.set_xlabel('x [m]')
    ax.set_ylabel('y [m]')
    ax.set_title(f"{run_dir.name}: {m.get('outcome')}  (background: worst rho, red < 1 < green)", fontsize=10)
    ax.legend(loc='upper left', fontsize=7)
    t = T['t'] - (T['t'][0] if len(T['t']) else 0)
    a1 = fig.add_subplot(gs[0, 1])
    a1.plot(t[1:], T['tracking_error_m'][1:], label='distance to previous plan')
    a1.plot(t, np.abs(T['cross_track_m']), lw=0.8, alpha=0.7, label='|cross-track| to current plan')
    a1.set_ylabel('tracking error [m]')
    a1.legend(fontsize=7)
    a1.grid(alpha=0.3)
    a2 = fig.add_subplot(gs[1, 1], sharex=a1)
    a2.plot(t, np.abs(T['v']), label='|v| true')
    a2.plot(t, T['v_plan'], label='v_plan (cap)')
    a2.plot(t, np.abs(T['v_cmd']), lw=0.8, alpha=0.7, label='|v_cmd|')
    a2.plot(t, T['v_target'], ':', label='v_target')
    a2.set_ylabel('speed [m/s]')
    a2.legend(fontsize=7)
    a2.grid(alpha=0.3)
    a3 = fig.add_subplot(gs[2, 1], sharex=a1)
    a3.plot(t, np.abs(T['v'] * T['wz']), label='|a_lat| = |v r|')
    a3.plot(t, T['plan_time_s'] * 100, lw=0.8, label='planning time x 100 [s]')
    a3.set_ylabel('[m/s^2]')
    a3.set_xlabel('sim time [s]')
    a3.legend(fontsize=7)
    a3.grid(alpha=0.3)
    txt = (f"driven {m.get('driven_m')} m, tracking err max {m.get('tracking_error_max_m')} / "
           f"RMS {m.get('tracking_error_rms_m')} m, min rho {m.get('min_rho_heading')}, "
           f"peak a_lat {m.get('peak_lat_accel_mps2')}, goal at {m.get('sim_time_to_goal_s')} s")
    fig.suptitle(txt, fontsize=9)
    fig.tight_layout()
    out = run_dir / 'run.png'
    fig.savefig(out, dpi=100)
    plt.close(fig)
    return out


TABLE_COLS = [('run', 'run'), ('outcome', 'outcome'), ('driven_m', 'driven [m]'),
              ('tracking_error_max_m', 'track err max [m]'), ('tracking_error_rms_m', 'track err RMS [m]'),
              ('min_rho_heading', 'min ρ rear axle'), ('min_rho_lead', 'min ρ leading edge'), ('peak_lat_accel_mps2', 'peak a_lat [m/s²]'),
              ('plan_time_mean_s', 'plan mean [s]'), ('plan_time_p95_s', 'plan p95 [s]'),
              ('plan_time_max_s', 'plan max [s]'), ('sim_time_to_goal_s', 'sim time to goal [s]'),
              ('reverse_m', 'reverse [m]'), ('no_plan_ticks', 'no-plan ticks')]


def table(rows: list[dict]) -> str:
    head = '| ' + ' | '.join(h for _, h in TABLE_COLS) + ' |'
    sep = '|' + '---|' * len(TABLE_COLS)
    lines = [head, sep]
    for r in rows:
        lines.append('| ' + ' | '.join('' if r.get(k) is None else str(r.get(k)) for k, _ in TABLE_COLS) + ' |')
    return '\n'.join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('runs', nargs='+')
    ap.add_argument('--table', default=None)
    ap.add_argument('--no-plot', action='store_true')
    a = ap.parse_args(argv)
    rows = []
    for r in a.runs:
        d = Path(r)
        if not (d / 'run.npz').exists():
            print(f'{d}: no run.npz')
            continue
        m = metrics(d)
        (d / 'metrics.json').write_text(json.dumps(m, indent=2))
        if not a.no_plot:
            plot(d, m)
        rows.append(m)
        print(json.dumps({k: v for k, v in m.items() if k != 'stops'}))
    if a.table:
        Path(a.table).write_text(table(rows) + '\n')
    return rows


if __name__ == '__main__':
    main()
