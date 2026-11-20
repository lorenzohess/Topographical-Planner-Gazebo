"""Test cases for the rock survey: do rock spikes that the PRMM rates passable stop the vehicle?

Spikes: connected blobs (8-connected) of cells where the rock layer, heightmap.npy minus
heightmap_base.npy of vendor/terrain/terrain_0100, is above 5 cm. A spike is rated passable when
the PRMM's worst rho (over headings and both channels) at its peak cell is at least `rho_min`
(1.0 = the PRMM's own pass threshold; the planner's is tau_safe = 1.5).

Spikes come in clusters (one cluster per rock of rocks.csv), so most cannot be driven over
alone. A test is therefore a straight drive that the PRMM rates passable as a whole: rho at the
drive's heading is >= rho_min at every cell of the vehicle's centre line, from 8.4 m before the
target to 3.4 m after it (the reference point's whole track, whichever point of the vehicle it is).
The target passes under the left-hand wheels, the right-hand wheels, or the centre line (between
the wheels, under the 0.30 m-high cabin floor). Of the 12 headings (every 30 deg), each alignment
uses the one whose swath holds the lowest other spikes before the target, so the target is the
first obstacle where possible; the tallest other spike before it is recorded.

    python3 old/rock_survey/rock_cases.py OUT.json [--rho-min 1.0]
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np
from scipy import ndimage

from lattice_loop.analyze import cost_field
from lattice_loop.maps import ROOT

CELL = 0.1
HALF_TRACK = 0.6
BACK, AHEAD = 8.4, 3.4          # rear-axle line before / after the target [m]
START_BACK = 8.0                # the rear axle starts this far before the target
ALIGN = {'left': -HALF_TRACK, 'right': HALF_TRACK, 'centre': 0.0}   # centre-line offset (left normal)


def spikes(threshold: float = 0.05):
    t = ROOT / 'vendor' / 'terrain' / 'terrain_0100'
    rock = np.load(t / 'heightmap.npy') - np.load(t / 'heightmap_base.npy')
    lab, n = ndimage.label(rock > threshold, structure=np.ones((3, 3)))
    return rock, lab, n


def line(px, py, yaw, off):
    """Centre-line origin abeam the target and the unit vectors along and left of the line."""
    c, s = math.cos(yaw), math.sin(yaw)
    nx, ny = -s, c
    return px + off * nx, py + off * ny, (c, s), (nx, ny)


def candidate(cf, rock, lab, comp, px, py, yaw, off, rho_min):
    cx, cy, (c, s), (nx, ny) = line(px, py, yaw, off)
    ss = np.arange(-BACK, AHEAD + 1e-9, 0.05)
    X, Y = cx + ss * c, cy + ss * s
    if X.min() < 1.0 or Y.min() < 1.0 or X.max() > 98.9 or Y.max() > 98.9:
        return None
    psi = (90.0 - math.degrees(yaw)) % 360.0
    rho_line, _ = cf.truth(X, Y, np.full(len(X), psi))
    if rho_line.min() < rho_min:
        return None
    # other spikes in the swath (1 m wider than the track on each side... 0.85 m) before the target
    sb = np.arange(-BACK, 0.0, 0.05)
    ll = np.arange(-0.85, 0.85 + 1e-9, 0.05)
    S, Lg = np.meshgrid(sb, ll)
    col = np.rint((cx + S * c + Lg * nx) / CELL).astype(int)
    row = np.rint((cy + S * s + Lg * ny) / CELL).astype(int)
    other = lab[row, col] != comp
    h_other = float(rock[row, col][other].max()) if other.any() else 0.0
    rho_h, _ = cf.truth(px, py, psi)
    return {'yaw_deg': math.degrees(yaw), 'psi_deg': round(psi, 1), 'offset_m': off,
            'rho_line_min': round(float(rho_line.min()), 3), 'rho_target_heading': round(float(rho_h), 3),
            'other_before_max_m': round(h_other, 3),
            'start_x': round(cx - START_BACK * c, 3), 'start_y': round(cy - START_BACK * s, 3),
            'line_x': round(cx, 3), 'line_y': round(cy, 3)}


def make_cases(rho_min: float = 1.0):
    rock, lab, n = spikes()
    cf, _ = cost_field('terrain_0100_sw_ne', 0.7)
    idx = np.arange(1, n + 1)
    peak = ndimage.maximum(rock, lab, idx)
    area = ndimage.sum(np.ones_like(rock), lab, idx)
    pos = ndimage.maximum_position(rock, lab, idx)
    cases, rated, untestable = [], 0, {a: 0 for a in ALIGN}
    for comp, h, a, (r, c) in zip(idx, peak, area, pos):
        worst = float(cf.worst[r, c])
        if worst < rho_min:
            continue
        rated += 1
        px, py = c * CELL, r * CELL
        base = {'spike': int(comp), 'x': round(px, 2), 'y': round(py, 2), 'height_m': round(float(h), 3),
                'area_cells': int(a), 'width_m': round(float(2 * math.sqrt(a / math.pi) * CELL), 2),
                'rho_worst': round(worst, 3)}
        for align, off in ALIGN.items():
            best = None
            for k in range(12):
                cand = candidate(cf, rock, lab, int(comp), px, py, math.radians(30 * k), off, rho_min)
                if cand and (best is None or cand['other_before_max_m'] < best['other_before_max_m']):
                    best = cand
            if best is None:
                untestable[align] += 1
                continue
            cases.append({'case': len(cases), 'align': align, **base, **best})
    return cases, rated, untestable, int(n)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--rho-min', type=float, default=1.0)
    a = ap.parse_args(argv)
    cases, rated, untestable, n = make_cases(a.rho_min)
    Path(a.out).write_text(json.dumps({'spikes_total': n, 'rated_passable': rated, 'rho_min': a.rho_min,
                                       'untestable': untestable, 'cases': cases}, indent=1))
    print(f'{n} spikes, {rated} rated passable (worst rho >= {a.rho_min}): {len(cases)} test drives; '
          f'no passable line: {untestable}')


if __name__ == '__main__':
    main()
