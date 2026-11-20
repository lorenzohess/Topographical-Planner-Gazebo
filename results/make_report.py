"""Tables for docs/history/RESULTS.md from the loop runs (results/runs/*/metrics.json) and the basic sim
(results/basic_sim/*.metrics.json).

    python3 results/make_report.py > results/tables.md
"""

from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SHORT = {'terrain_0100_sw_ne': 'SW→NE', 'terrain_0100_nw_se': 'NW→SE'}
POINT = {'rear_axle': 'rear axle', 'leading': 'leading edge'}


def fmt(v, nd=None):
    if v is None:
        return '—'
    if nd is not None and isinstance(v, (int, float)):
        return f'{v:.{nd}f}'
    return str(v)


def loop_table(runs):
    head = ('| Run | Scenario | Rocks | μ | ρ read at | Outcome | Driven [m] | Track. err max / RMS [m] '
            '| Min ρ at heading: rear axle / leading edge | Peak a_lat [m/s²] | Plan time mean / p95 / max [s] '
            '| Sim time to goal [s] | Reverse [m] | Wall [s] |')
    lines = [head, '|' + '---|' * 14]
    for d, m in runs:
        wall = None
        log = d / 'launch.log'
        if log.exists():
            for line in log.read_text(errors='ignore').splitlines()[::-1]:
                if line.startswith('wall time'):
                    wall = line.split()[2]
                    break
        lines.append('| ' + ' | '.join([
            f'[{d.name}](runs/{d.name}/run.png)', SHORT.get(m['scenario'], m['scenario']),
            'yes' if m.get('rocks') else 'no', fmt(m['mu']),
            POINT.get(m.get('rho_point'), '?') + (', h = yaw' if m.get('prmm_heading') == 'ccw_from_x' else ''),
            f"**{m['outcome']}**", fmt(m.get('driven_m')),
            f"{fmt(m.get('tracking_error_max_m'))} / {fmt(m.get('tracking_error_rms_m'))}",
            f"{fmt(m.get('min_rho_heading'))} / {fmt(m.get('min_rho_lead'))}", fmt(m.get('peak_lat_accel_mps2')),
            f"{fmt(m.get('plan_time_mean_s'))} / {fmt(m.get('plan_time_p95_s'))} / {fmt(m.get('plan_time_max_s'))}",
            fmt(m.get('sim_time_to_goal_s')), fmt(m.get('reverse_m')), fmt(wall)]) + ' |')
    return '\n'.join(lines)


def basic_table():
    head = ('| Scenario | μ | Window [m] | Outcome | Length [m] | Replans | Plan time mean / p95 / max [s] '
            '| Min ρ (true) | Max a_lat [m/s²] | Reverse [m] | Time at 20 km/h [s] |')
    lines = [head, '|' + '---|' * 11]
    for f in sorted((HERE / 'basic_sim').glob('*.metrics.json')):
        m = json.loads(f.read_text())
        tag = f.name[:-len('.metrics.json')]
        sc, mu, win = tag.rsplit('_', 2)
        lines.append('| ' + ' | '.join([
            SHORT.get(sc, sc), mu[2:], win[1:], m['outcome'], fmt(m['length_m']), fmt(m['replans']),
            f"{m['plan_time_mean_s']} / {m['plan_time_p95_s']} / {m['plan_time_max_s']}",
            fmt(m['min_rho_true']), fmt(m['max_lateral_accel_mps2']), fmt(m['reverse_length_m']),
            fmt(m['time_s_at_speed'])]) + ' |')
    return '\n'.join(lines)


def main():
    runs = []
    for d in sorted((HERE / 'runs').glob('*')):
        f = d / 'metrics.json'
        if f.exists():
            runs.append((d, json.loads(f.read_text())))
    print('### Loop runs (Gazebo, lock-stepped)\n')
    print(loop_table(runs))
    stops = [(d.name, s) for d, m in runs for s in m.get('stops', [])]
    if stops:
        print('\n### Stops logged\n')
        print('| Run | Kind | t [s] | x, y [m] | ψ [deg] | ρ at heading | ρ worst | Heightmap range [m] | Files |')
        print('|' + '---|' * 9)
        for name, s in stops:
            print(f"| {name} | {s['kind']} | {s['t']} | {s['x']}, {s['y']} | {s['psi_deg']} | {s['rho_at_heading']} | "
                  f"{s['rho_worst']} | {s['height_range_m'][0]} … {s['height_range_m'][1]} | "
                  f"[npz](runs/{name}/{s['file']}), [png](runs/{name}/{s['file'][:-4]}.png) |")
    print('\n### Basic sim (`python -m ssp run`, same settings)\n')
    print(basic_table())


if __name__ == '__main__':
    main()
