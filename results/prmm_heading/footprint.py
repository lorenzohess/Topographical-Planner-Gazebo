"""Which way does the PRMM's heading index turn, and which vehicle point does rho describe?

    python3 results/prmm_heading/footprint.py

Around an isolated rock spike, each PRMM channel is low on the cells from which the spike is within
the channel's span: rho_lg (longitudinal; R_v_lg from the wheelbase) along one axis, rho_lr (lateral;
R_v_lr from the track) across it. The figure shows both channels around two isolated spikes at
every data heading h, with the vehicle axis each convention assigns to h:
  - the brief's (ssp's): h = 90 deg - yaw, i.e. h = 0 along +y, clockwise;
  - h = yaw: h = 0 along +x, counter-clockwise.
Writes results/prmm_heading/footprint.png and footprint.json (the long axis of each low region).
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
PRMM = ROOT / 'vendor' / 'prmm' / 'terrain_0100'
TERRAIN = ROOT / 'vendor' / 'terrain' / 'terrain_0100'
SPIKES = {'spike at (21.4, 52.6), 0.49 m': (526, 214), 'spike at (59.8, 86.2), 0.58 m': (862, 598)}
HALF = 30    # cells around the spike


def long_axis(mask):
    ys, xs = np.nonzero(mask)
    if len(xs) < 3:
        return None, None, None
    X = np.vstack([(xs - HALF) * 0.1, (ys - HALF) * 0.1])
    ev, evec = np.linalg.eigh(np.cov(X))
    v = evec[:, 1]
    return math.degrees(math.atan2(v[1], v[0])) % 180.0, 2 * math.sqrt(ev[1]), 2 * math.sqrt(ev[0])


def main():
    d = np.load(PRMM / 'terrain_0100_prmm.npz')
    meta = json.loads((PRMM / 'terrain_0100_prmm.json').read_text())
    rock = np.load(TERRAIN / 'heightmap.npy') - np.load(TERRAIN / 'heightmap_base.npy')
    H = meta['headings']
    out = {'R_v_lg / R_v_lr': meta['R_v_lg'] / meta['R_v_lr'], '(L / t_b)^2': (meta['L'] / meta['t_b']) ** 2,
           'clearance from R_v_lg = (L/2)^2 / (2 c)': (meta['L'] / 2) ** 2 / (2 * meta['R_v_lg']),
           'clearance from R_v_lr = (t_b/2)^2 / (2 c)': (meta['t_b'] / 2) ** 2 / (2 * meta['R_v_lr']),
           'spikes': {}}

    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(2 * len(SPIKES), len(H), figsize=(2.6 * len(H), 2.75 * 2 * len(SPIKES)))
    ext = [-HALF * 0.1 - 0.05, HALF * 0.1 + 0.05] * 2
    for si, (name, (rr, cc)) in enumerate(SPIKES.items()):
        rec = out['spikes'][name] = {}
        rk = rock[rr - HALF:rr + HALF + 1, cc - HALF:cc + HALF + 1]
        for hi, h in enumerate(H):
            for ci, (ch, thr, vmax) in enumerate((('lg', 1.0, 3.4), ('lr', 2.0, 9.4))):
                a = ax[2 * si + ci, hi]
                w = d[f'rho_{ch}_h{h:03d}'][rr - HALF:rr + HALF + 1, cc - HALF:cc + HALF + 1]
                ang, l1, l2 = long_axis(w < thr)
                rec[f'{ch} h{h:03d}'] = {'long_axis_deg_ccw_from_x': None if ang is None else round(ang, 1),
                                         'half_length_m': None if l1 is None else round(l1, 2),
                                         'half_width_m': None if l2 is None else round(l2, 2)}
                a.imshow(np.minimum(w, vmax), origin='lower', extent=ext, cmap='magma', vmin=0, vmax=vmax)
                a.contour(np.linspace(ext[0], ext[1], rk.shape[1]), np.linspace(ext[2], ext[3], rk.shape[0]),
                          rk, levels=[0.05], colors='cyan', linewidths=0.8)
                for th, col, ls in ((math.radians(90 - h), '#9be7ff', '--'), (math.radians(h), '#ffffff', '-')):
                    a.plot([-2.2 * math.cos(th), 2.2 * math.cos(th)], [-2.2 * math.sin(th), 2.2 * math.sin(th)],
                           ls, color=col, lw=1.2)
                a.set_xticks([-2, 0, 2])
                a.set_yticks([-2, 0, 2])
                a.tick_params(labelsize=7)
                a.set_title(f'ρ_{ch}, h = {h}°', fontsize=9)
                if hi == 0:
                    a.set_ylabel(f'{name}\ny [m]', fontsize=8)
    fig.suptitle('PRMM channels around isolated rock spikes (cyan: spike outline, 5 cm). Vehicle axis for data heading h: '
                 'solid white = h = yaw (CCW from +x), dashed blue = the brief\'s h = 90° − yaw', fontsize=10)
    fig.tight_layout()
    fig.savefig(HERE / 'footprint.png', dpi=90)
    (HERE / 'footprint.json').write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
