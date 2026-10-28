"""Basic sim (ssp run) with rho read four ways, measured the same way: what is under the vehicle.

    RECORD_DIR=DIR results/basic_sim/run_basic_sim.sh [lead|yaw|leadyaw]   # writes DIR/basic_sim_<tag>.record.json
    python3 results/prmm_heading/compare_basic.py DIR

Settings: rho at the rear-axle centre or the leading edge, with the PRMM heading index read the
brief's way (h = 90 deg - yaw) or as h = yaw. For every driven pose (every ~0.1 m) it takes:
  - the rock layer (heightmap - heightmap_base) under the four tyres (0.35 m around each wheel
    centre) and under the cabin floor (0.36-1.64 m ahead of the rear axle, +-0.70 m);
  - rho with the vehicle centred at mid-wheelbase, read both ways.
Writes results/prmm_heading/basic_sim_compare.md.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
L, HALF_TRACK, R_TIRE, FLOOR = 2.04178, 0.6, 0.318853, 0.30
SETTINGS = {'': ('rear axle', 'brief'), '_lead': ('leading edge', 'brief'),
            '_yaw': ('rear axle', 'yaw'), '_leadyaw': ('leading edge', 'yaw')}
SHORT = {'terrain_0100_sw_ne': 'SW→NE', 'terrain_0100_nw_se': 'NW→SE'}


def body_points():
    """Vehicle-frame sample points (x ahead of the rear axle, y left) and 0 = tyre, 1 = cabin floor."""
    pts, part = [], []
    g = np.arange(-0.35, 0.351, 0.05)
    dx, dy = np.meshgrid(g, g)
    disc = dx ** 2 + dy ** 2 <= 0.35 ** 2
    for fx, fy in ((0, HALF_TRACK), (0, -HALF_TRACK), (L, HALF_TRACK), (L, -HALF_TRACK)):
        pts += list(zip(fx + dx[disc], fy + dy[disc]))
        part += [0] * int(disc.sum())
    a, b = np.meshgrid(np.arange(0.36, 1.641, 0.05), np.arange(-0.70, 0.701, 0.05))
    pts += list(zip(a.ravel(), b.ravel()))
    part += [1] * a.size
    return np.array(pts), np.array(part)


def main(argv=None):
    rec_dir = Path((argv or sys.argv[1:])[0])
    sys.path.insert(0, str(ROOT / 'src' / 'lattice_loop'))
    from lattice_loop.analyze import cost_field
    t = ROOT / 'vendor' / 'terrain' / 'terrain_0100'
    rock = np.load(t / 'heightmap.npy') - np.load(t / 'heightmap_base.npy')
    cf, _ = cost_field('terrain_0100_sw_ne', 0.7)     # PRMM channels; read at explicit data headings below
    P, part = body_points()
    rows = []
    for sc in ('terrain_0100_sw_ne', 'terrain_0100_nw_se'):
        for mu in ('0.7', '0.5', '0.3'):
            for suf, (point, conv) in SETTINGS.items():
                f = rec_dir / f'basic_sim_{sc}_mu{mu}_w20{suf}.record.json'
                if not f.exists():
                    continue
                d = json.loads(f.read_text())
                st = np.array(d['steps'])
                x, y, yaw = st[:, 0], st[:, 1], np.radians(90.0 - st[:, 2])   # psi = facing, CW from +y
                c, s = np.cos(yaw)[:, None], np.sin(yaw)[:, None]
                X = x[:, None] + c * P[:, 0] - s * P[:, 1]
                Y = y[:, None] + s * P[:, 0] + c * P[:, 1]
                col = np.clip(np.rint(X / 0.1).astype(int), 0, rock.shape[1] - 1)
                row = np.clip(np.rint(Y / 0.1).astype(int), 0, rock.shape[0] - 1)
                h = rock[row, col]
                tyre, floor = h[:, part == 0].max(1), h[:, part == 1].max(1)
                ds = np.r_[0.0, np.hypot(np.diff(x), np.diff(y))]
                xm, ym = x + L / 2 * np.cos(yaw), y + L / 2 * np.sin(yaw)
                yaw_deg = np.degrees(yaw)
                rho_yaw = cf.truth(xm, ym, np.mod(yaw_deg, 360.0))[0]          # data heading h = yaw
                rho_brief = cf.truth(xm, ym, np.mod(90.0 - yaw_deg, 360.0))[0]  # h = 90 - yaw
                m = d['metrics']
                rows.append({'scenario': SHORT[sc], 'mu': mu, 'point': point, 'heading': conv,
                             'outcome': d['outcome'], 'length_m': m['length_m'],
                             'reverse_m': m.get('reverse_length_m', 0.0),
                             'max_rock_under_tyre_m': round(float(tyre.max()), 2),
                             'max_rock_under_floor_m': round(float(floor.max()), 2),
                             'length_tyre_over_radius_m': round(float(ds[tyre > R_TIRE].sum()), 1),
                             'length_floor_over_clearance_m': round(float(ds[floor > FLOOR].sum()), 1),
                             'min_rho_centre_yaw': round(float(rho_yaw.min()), 2),
                             'min_rho_centre_brief': round(float(rho_brief.min()), 2)})
    md = ['# Basic sim: rho read four ways, and what ends up under the vehicle', '',
          'Window 20 m, the loop\'s settings. "Rock under a tyre / the floor": the tallest rock-layer cell under any '
          'tyre (0.35 m around its centre) or under the cabin floor along the driven path; "length over": path length '
          f'with a rock taller than the tyre radius ({R_TIRE:.2f} m) under a tyre, or taller than the floor clearance '
          f'({FLOOR:.2f} m) under the floor. Min ρ: vehicle centred at mid-wheelbase, read at PRMM heading h = yaw '
          'and the brief\'s h = 90° − yaw.', '',
          '| Scenario | μ | ρ read at | PRMM heading | Outcome | Length [m] | Reverse [m] | Rock under a tyre: max [m] / length over r [m] '
          '| Rock under the floor: max [m] / length over 0.30 m [m] | Min ρ centred, h = yaw / brief |',
          '|' + '---|' * 10]
    for r in rows:
        md.append(f"| {r['scenario']} | {r['mu']} | {r['point']} | {'h = yaw' if r['heading'] == 'yaw' else 'brief'} | "
                  f"{r['outcome']} | {r['length_m']} | {r['reverse_m']} | "
                  f"{r['max_rock_under_tyre_m']} / {r['length_tyre_over_radius_m']} | "
                  f"{r['max_rock_under_floor_m']} / {r['length_floor_over_clearance_m']} | "
                  f"{r['min_rho_centre_yaw']} / {r['min_rho_centre_brief']} |")
    md += ['', '**Totals over the six cases**', '',
           '| ρ read at | PRMM heading | Length [m] | Length with a rock > r under a tyre [m] | '
           'Length with a rock > 0.30 m under the floor [m] |', '|---|---|---|---|---|']
    for suf, (point, conv) in SETTINGS.items():
        sel = [r for r in rows if r['point'] == point and r['heading'] == conv]
        if sel:
            md.append(f"| {point} | {'h = yaw' if conv == 'yaw' else 'brief'} | {sum(r['length_m'] for r in sel):.1f} | "
                      f"{sum(r['length_tyre_over_radius_m'] for r in sel):.1f} | "
                      f"{sum(r['length_floor_over_clearance_m'] for r in sel):.1f} |")
    (HERE / 'basic_sim_compare.md').write_text('\n'.join(md) + '\n')
    (HERE / 'basic_sim_compare.json').write_text(json.dumps(rows, indent=1))
    print('\n'.join(md))


if __name__ == '__main__':
    main()
