"""Where did the vehicle hit something? For runs that ended stuck: the first impact (a drop in true
speed of more than 0.5 m/s in one tick while the command did not ask for it), the vehicle's wheel
footprint there over the rock heights (heightmap - heightmap_base) and the PRMM, and the tallest
rock under each wheel's track along the driven path. The same for the last impact, the one that
stopped it (the first one when the vehicle never got going again). The figure is centred on it.

    python3 results/stop_diagnostics.py results/runs/<run> [...]

Writes <run>/impact.png and <run>/impact.json.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'src' / 'lattice_loop'))

L, HALF_TRACK, R_TIRE, W_TIRE = 2.04178, 0.6, 0.318853, 0.22319


def wheels(x, y, yaw):
    c, s = math.cos(yaw), math.sin(yaw)
    out = {}
    for name, fx, fy in (('rear_left', 0, HALF_TRACK), ('rear_right', 0, -HALF_TRACK),
                         ('front_left', L, HALF_TRACK), ('front_right', L, -HALF_TRACK)):
        out[name] = (x + c * fx - s * fy, y + s * fx + c * fy)
    return out


def max_under(h, x, y, r=0.2):
    c0, r0 = int(round(x / 0.1)), int(round(y / 0.1))
    k = int(math.ceil(r / 0.1))
    sub = h[max(0, r0 - k):r0 + k + 1, max(0, c0 - k):c0 + k + 1]
    return float(sub.max()) if sub.size else math.nan


def analyse(run: Path):
    from lattice_loop.analyze import cost_field, load_run
    T, status, paths, summ = load_run(run)
    h = np.load(ROOT / 'vendor' / 'terrain' / 'terrain_0100' / 'heightmap.npy')
    hb = np.load(ROOT / 'vendor' / 'terrain' / 'terrain_0100' / 'heightmap_base.npy')
    rock = h - hb if summ.get('rocks') else np.zeros_like(h)
    cf, _ = cost_field(summ['scenario'], float(summ['mu']), summ.get('prmm_heading', 'cw_from_y'))
    v, vc = np.abs(T['v']), np.abs(T['v_cmd'])
    dv = np.diff(v)
    hits = [i + 1 for i in range(len(dv)) if dv[i] < -0.5 and vc[i] >= v[i] - 0.2]
    k = hits[0] if hits else int(np.argmin(v[5:]) + 5)
    k_last = hits[-1] if hits else k
    def impact(k):
        x, y, yaw = T['x'][k], T['y'][k], T['yaw'][k]
        w = wheels(x, y, yaw)
        tracks = {n: max(max_under(rock, *wheels(T['x'][i], T['y'][i], T['yaw'][i])[n]) for i in range(k + 1))
                  for n in w}
        return {'impact_tick': int(k), 't': round(float(T['t'][k]), 2), 'x': round(float(x), 2),
                'y': round(float(y), 2),
                'speed_before_mps': round(float(v[k - 1]), 2), 'speed_after_mps': round(float(v[k]), 2),
                'rock_height_near_wheels_at_impact_m': {n: round(max_under(rock, *p, r=0.35), 3) for n, p in w.items()},
                'tallest_rock_under_wheel_tracks_m': {n: round(t, 3) for n, t in tracks.items()},
                'worst_rho_at_wheels_at_impact': {n: round(float(cf.worst[int(round(p[1] / 0.1)), int(round(p[0] / 0.1))]), 3)
                                                  for n, p in w.items()},
                'rho_worst_at_reference_point': round(float(cf.worst[int(round(y / 0.1)), int(round(x / 0.1))]), 3)}
    info = impact(k)
    info['impacts'] = len(hits)
    info['last_impact'] = impact(k_last)
    k = k_last
    x, y = T['x'][k], T['y'][k]
    (run / 'impact.json').write_text(json.dumps(info, indent=2))

    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    span = 4.0
    c0, r0 = int(round(x / 0.1)), int(round(y / 0.1))
    k_ = int(span / 0.1)
    rs, cs = slice(max(0, r0 - k_), r0 + k_ + 1), slice(max(0, c0 - k_), c0 + k_ + 1)
    ext = [cs.start * 0.1 - 0.05, (cs.stop - 1) * 0.1 + 0.05, rs.start * 0.1 - 0.05, (rs.stop - 1) * 0.1 + 0.05]
    fig, ax = plt.subplots(1, 2, figsize=(12, 5.2))
    im = ax[0].imshow(rock[rs, cs], origin='lower', extent=ext, cmap='magma_r', vmin=0, vmax=0.8)
    fig.colorbar(im, ax=ax[0], label='rock height above base terrain [m]')
    im = ax[1].imshow(np.clip(cf.worst[rs, cs], 0, 2), origin='lower', extent=ext, cmap='RdYlGn', vmin=0.5, vmax=2.0)
    fig.colorbar(im, ax=ax[1], label='worst rho')
    for a in ax:
        a.plot(T['x'][:k + 40], T['y'][:k + 40], 'c-', lw=1.5, label='rear-axle centre (driven)')
        for i, col in ((k, 'b'), (len(T['x']) - 1, 'k')):
            ww = wheels(T['x'][i], T['y'][i], T['yaw'][i])
            order = ['rear_left', 'front_left', 'front_right', 'rear_right', 'rear_left']
            a.plot([ww[n][0] for n in order], [ww[n][1] for n in order], '-', color=col, lw=1)
            for n in ww:
                a.add_patch(plt.Circle(ww[n], W_TIRE / 2 + 0.05, fill=False, color=col, lw=1.5))
        a.set_xlim(ext[0], ext[1])
        a.set_ylim(ext[2], ext[3])
        a.set_aspect('equal')
    ax[0].plot([], [], 'b-', label=f"wheels at the last impact, t = {info['last_impact']['t']} s")
    ax[0].plot([], [], 'k-', label='wheels where it stopped')
    ax[0].legend(fontsize=7, loc='upper left')
    ax[0].set_title(f"{run.name}: rocks (heightmap - heightmap_base)")
    ax[1].set_title(f"worst rho at the reference point {info['last_impact']['rho_worst_at_reference_point']}")
    fig.tight_layout()
    fig.savefig(run / 'impact.png', dpi=100)
    plt.close(fig)
    return info


if __name__ == '__main__':
    for r in sys.argv[1:]:
        print(r, json.dumps(analyse(Path(r))))
