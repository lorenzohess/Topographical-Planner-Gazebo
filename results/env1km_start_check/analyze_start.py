"""Start check of the env1km routes: scripted-runner results -> table + overview figure.

    python3 analyze_start.py DIR
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, '/home/lh/topo-planner-gazebo/Topographical-Planner-Gazebo/src/lattice_loop')
from lattice_loop.maps import load_config, load_prmm  # noqa: E402

d = Path(sys.argv[1])
rows = []
tracks = {}
for f in sorted(d.glob('env1km_full_*.json')):
    if f.name.endswith('.ticks.json'):
        continue
    try:
        s = json.loads(f.read_text().strip().splitlines()[-1])
    except Exception as e:
        rows.append({'route': f.stem, 'error': repr(e)})
        continue
    sc = load_config(s['scenario'], 0.7)['scenario']
    sx, sy, gx, gy = sc['start']['x_m'], sc['start']['y_m'], sc['goal']['x_m'], sc['goal']['y_m']
    tk = json.loads((d / f'{f.stem}.ticks.json').read_text())['ticks']
    x = np.array([t['x'] for t in tk])
    y = np.array([t['y'] for t in tk])
    gd = np.hypot(x - gx, y - gy)
    moved = np.hypot(x - sx, y - sy)
    first_move = int(np.argmax(moved > 1.0)) if (moved > 1.0).any() else None
    st = s['statuses']
    rows.append({'route': f.stem.replace('env1km_full_', ''), 'straight_m': round(math.hypot(gx - sx, gy - sy), 1),
                 'outcome': s['outcome'], 'driven_m': s['driven_m'],
                 'left_start': first_move is not None, 'first_move_s': None if first_move is None else round(first_move * 0.05, 2),
                 'max_from_start_m': round(float(moved.max()), 1), 'closest_to_goal_m': round(float(gd.min()), 1),
                 'final_to_goal_m': round(float(gd[-1]), 1), 'sim_s': s['sim_time_s'],
                 'plan_p95_ms': round(1000 * (s['plan_time_p95_s'] or 0), 1),
                 'no_plan_ticks': sum(v for k, v in st.items() if k not in ('goal', 'frontier', 'goal_plan', 'goal_reached')),
                 'statuses': st, 'wall_s': s.get('wall_s')})
    tracks[rows[-1]['route']] = (x, y, (sx, sy), (gx, gy))
(d / 'start_check.json').write_text(json.dumps(rows, indent=1))
cols = ['route', 'straight_m', 'outcome', 'driven_m', 'left_start', 'first_move_s', 'max_from_start_m',
        'closest_to_goal_m', 'final_to_goal_m', 'no_plan_ticks', 'plan_p95_ms', 'wall_s']
print('| ' + ' | '.join(cols) + ' |')
print('|' + '---|' * len(cols))
for r in sorted(rows, key=lambda r: (not r['route'].startswith('hard'), len(r['route']), r['route'])):
    print('| ' + ' | '.join(str(r.get(c, '')) for c in cols) + ' |')

import matplotlib  # noqa: E402
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
cfg = load_config('env1km_full_hard1', 0.7)
w = load_prmm(cfg).worst
k = 10
img = np.clip(np.asarray(w[::k, ::k]), 0, 2.0)
fig, ax = plt.subplots(figsize=(12, 12))
ax.imshow(img, origin='lower', cmap='RdYlGn', vmin=0.5, vmax=2.0, extent=[0, w.shape[1] * 0.1, 0, w.shape[0] * 0.1])
cmap = plt.get_cmap('tab20')
for i, (name, (x, y, s0, g0)) in enumerate(sorted(tracks.items())):
    r = next(r for r in rows if r['route'] == name)
    c = cmap(i % 20)
    ax.plot(x, y, '-', color=c, lw=1.2)
    ax.plot(*s0, 's', color=c, ms=6, mec='k')
    ax.plot(*g0, '*', color=c, ms=12, mec='k')
    ax.annotate(f"{name} ({'goal' if r['outcome'] == 'goal_reached' else r['outcome']})", s0, fontsize=7,
                xytext=(4, 4), textcoords='offset points')
ax.set_title('env1km: scripted runner, default configuration (μ 0.7, 20 km/h, 20 m window); squares start, stars goal',
             fontsize=10)
ax.set_xlabel('x [m]')
ax.set_ylabel('y [m]')
fig.tight_layout()
fig.savefig(d / 'env1km_start_check.png', dpi=110)
print(d / 'env1km_start_check.png')
