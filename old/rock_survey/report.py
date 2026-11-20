"""Report of the rock survey (old/rock_survey/rock_survey.py): which rock spikes that the PRMM rates
passable stop the MRZR in Gazebo?

    python3 old/rock_survey/report.py results/rock_survey/drives_with_traces.json.gz
    python3 old/rock_survey/report.py PART.json [PART.json ...]     # rock_survey's output files

Writes results/rock_survey/{results.json, summary.md, survey.png}. drives_with_traces.json.gz holds
every drive of the survey with its 20 ms trace (t, s, lateral error, v, pitch, roll, x, y, yaw).

Outcomes per drive: passed (rear axle 1.2 m past the target), stopped, flipped, timeout. A drive
that stopped within 1 m of its start (spawned onto something) is "start_blocked" and left out.
A stop is attributed to what lies under the vehicle where it stopped: the rock layer within
0.35 m of each wheel centre and under the cabin floor (0.36-1.64 m ahead of the rear axle,
+-0.70 m, 0.30 m above the ground). The tallest spike there is taken as the cause: "target" if
that is the target spike, "other spike" if another (taller) one, "terrain" if no spike taller
than 5 cm is there. Every pose on a test line is rated passable (rho >= 1 at the drive heading),
so every stop is at a pose the PRMM rates passable; rho at the stop pose is recorded to check.
"""

from __future__ import annotations

import gzip
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / 'results' / 'rock_survey'
sys.path.insert(0, str(ROOT / 'src' / 'lattice_loop'))
sys.path.insert(0, str(ROOT / 'src' / 'lattice_loop_gz'))
sys.path.insert(0, str(Path(__file__).resolve().parent))

L, HALF_TRACK = 2.04178, 0.6
LEAD = L + 0.318853        # front of the tyres ahead of the rear axle (ssp's footprint)
BINS = [(0.05, 0.1), (0.1, 0.2), (0.2, 0.32), (0.32, 0.5), (0.5, 2.0)]


def under_vehicle(rock, lab, x, y, yaw):
    """{spike id: (tallest rock cell, where)} under the wheels and the cabin floor of a pose;
    where = 'front wheel', 'rear wheel' or 'underbody', the part over that tallest cell."""
    c, s = math.cos(yaw), math.sin(yaw)
    pts = []
    for fx, fy in ((0, HALF_TRACK), (0, -HALF_TRACK), (L, HALF_TRACK), (L, -HALF_TRACK)):
        wx, wy = x + c * fx - s * fy, y + s * fx + c * fy
        for dx in np.arange(-0.35, 0.36, 0.05):
            for dy in np.arange(-0.35, 0.36, 0.05):
                if dx * dx + dy * dy <= 0.35 ** 2:
                    pts.append((wx + dx, wy + dy, 'front wheel' if fx else 'rear wheel'))
    for a in np.arange(0.36, 1.65, 0.05):
        for b in np.arange(-0.70, 0.71, 0.05):
            pts.append((x + c * a - s * b, y + s * a + c * b, 'underbody'))
    out = {}
    for px, py, where in pts:
        col, row = int(round(px / 0.1)), int(round(py / 0.1))
        if 0 <= row < rock.shape[0] and 0 <= col < rock.shape[1] and lab[row, col]:
            k, h = int(lab[row, col]), float(rock[row, col])
            if h > out.get(k, (-1.0, ''))[0]:
                out[k] = (h, where)
    return out


def classify(rows, rock, lab, cf):
    for r in rows:
        r.pop('trace', None)
        if r['outcome'] == 'stopped' and r['s_end'] < -7.0:
            r['outcome'] = 'start_blocked'
        if r['outcome'] in ('stopped', 'timeout', 'flipped'):
            uw = under_vehicle(rock, lab, r['x_end'], r['y_end'], r['yaw_end'])
            u = {k: h for k, (h, _) in uw.items() if h > 0.05}
            r['under_at_stop'] = {str(k): round(h, 3) for k, h in sorted(u.items(), key=lambda kv: -kv[1])}
            # the tallest spike under the vehicle is taken as the one that stopped it
            top = max(u.values(), default=0.0)
            r['stopped_by'] = ('terrain' if not u else
                               'target' if u.get(r['spike'], -1.0) >= top - 0.01 else 'other spike')
            r['cause_spike'] = (r['spike'] if r['stopped_by'] == 'target'
                                else max(u, key=u.get) if u else None)
            r['cause_height_m'] = round(top, 3)
            r['cause_part'] = uw[r['cause_spike']][1] if u else None
            # the PRMM's rating of the pose it stopped at (drive heading), at the rear axle and the front
            psi = (90.0 - math.degrees(r['yaw_end'])) % 360.0
            xs = [r['x_end'], r['x_end'] + LEAD * math.cos(r['yaw_end'])]
            ys = [r['y_end'], r['y_end'] + LEAD * math.sin(r['yaw_end'])]
            rho, _ = cf.truth(np.array(xs), np.array(ys), np.full(2, psi))
            r['rho_stop_rear_axle'], r['rho_stop_front'] = round(float(rho[0]), 3), round(float(rho[1]), 3)
    return rows


def table(rows, align_set, title):
    lines = [f'**{title}**', '',
             '| Spike height | Drives | Passed | Stopped on the target | Stopped on another spike | '
             'Stopped, no spike under it | Stopped on the target, % of drives |',
             '|---|---|---|---|---|---|---|']
    tot = np.zeros(5, int)
    for lo, hi in BINS:
        sel = [r for r in rows if r['align'] in align_set and lo <= r['height_m'] < hi
               and r['outcome'] not in ('start_blocked', 'error', 'wall_timeout')]
        n = len(sel)
        p = sum(r['outcome'] == 'passed' for r in sel)
        st = sum(r.get('stopped_by') == 'target' for r in sel)
        so = sum(r.get('stopped_by') == 'other spike' for r in sel)
        sn = sum(r.get('stopped_by') == 'terrain' for r in sel)
        tot += [n, p, st, so, sn]
        lines.append(f'| {lo:.2f}–{hi:.2f} m | {n} | {p} | {st} | {so} | {sn} | '
                     f'{100 * st / n:.0f} %' + ' |' if n else f'| {lo:.2f}–{hi:.2f} m | 0 | | | | | |')
    n, p, st, so, sn = tot
    lines.append(f'| all | {n} | {p} | {st} | {so} | {sn} | {100 * st / max(n, 1):.0f} % |')
    return '\n'.join(lines)


def main(argv=None):
    parts = [Path(p) for p in (argv or sys.argv[1:])]
    from lattice_loop.analyze import cost_field
    from rock_cases import spikes
    rock, lab, n = spikes()
    cf, _ = cost_field('terrain_0100_sw_ne', 0.7)
    rows = []
    for p in parts:
        rows += json.loads(gzip.decompress(p.read_bytes()) if p.suffix == '.gz' else p.read_text())
    rows = classify(sorted(rows, key=lambda r: r['case']), rock, lab, cf)
    cases = json.loads((HERE / 'cases.json').read_text())
    (HERE / 'results.json').write_text(json.dumps(rows, indent=0))

    valid = [r for r in rows if r['outcome'] not in ('start_blocked', 'error', 'wall_timeout')]
    wheel = [r for r in valid if r['align'] in ('left', 'right')]
    stops = [r for r in valid if r['outcome'] != 'passed']
    # per target spike: did a wheel drive over it stop on it?
    per_spike = {}
    for r in wheel:
        d = per_spike.setdefault(r['spike'], {'height_m': r['height_m'], 'rho_worst': r['rho_worst'],
                                              'drives': 0, 'stops_on_target': 0})
        d['drives'] += 1
        d['stops_on_target'] += r.get('stopped_by') == 'target'
    sp = list(per_spike.values())
    spikes_tested = len(sp)
    spikes_stopping = sum(d['stops_on_target'] > 0 for d in sp)
    # every spike that stopped a drive (target or not), with its worst rho at its peak cell
    causes = {}
    for r in stops:
        if r.get('cause_spike') is not None:
            causes.setdefault(r['cause_spike'], r['cause_height_m'])
    cause_rho, causes_xy = {}, {}
    for k in causes:
        rr, cc = np.unravel_index(np.argmax(np.where(lab == k, rock, -1.0)), rock.shape)
        cause_rho[k] = float(cf.truth(cc * 0.1, rr * 0.1, 0.0)[1])
        causes_xy[k] = (cc * 0.1, rr * 0.1)
    n_by = {k: sum(r.get('stopped_by') == k for r in stops) for k in ('target', 'other spike', 'terrain')}
    rho_stop = np.array([min(r['rho_stop_rear_axle'], r['rho_stop_front']) for r in stops])

    md = [f"# Rock survey: spikes the PRMM rates passable, driven over in Gazebo", '',
          f"- Rock layer: {n} spikes (connected cells more than 5 cm above `heightmap_base`).",
          f"  - {cases['rated_passable']} are rated passable (worst ρ at the peak ≥ {cases['rho_min']}, i.e. at every heading).",
          f"  - {len(cases['cases'])} test drives (one per spike and alignment). No line the PRMM rates passable was found for "
          + ', '.join(f"{v} {k}" for k, v in cases['untestable'].items()) + ".",
          f"- Drives: {len(rows)} run, {len(valid)} valid; {sum(r['outcome'] == 'start_blocked' for r in rows)} start-blocked "
          f"(spawned onto something), {sum(r['outcome'] in ('error', 'wall_timeout') for r in rows)} errors.",
          f"- Every pose on every line is rated passable (ρ ≥ 1 at the drive heading). "
          f"**{len(stops)} of {len(valid)} valid drives ({100 * len(stops) / max(len(valid), 1):.0f} %) still stopped** "
          f"({sum(r['outcome'] == 'flipped' for r in stops)} flipped, {sum(r['outcome'] == 'timeout' for r in stops)} timed out): "
          f"{n_by['target']} on the target, {n_by['other spike']} on a taller spike on the same line, "
          f"{n_by['terrain']} with no spike under the vehicle.",
          f"  - Where the spike that stopped it was: "
          + ', '.join(f"under a {w} {sum(r.get('cause_part') == w for r in stops)}" for w in ('front wheel', 'rear wheel'))
          + f", under the cabin floor {sum(r.get('cause_part') == 'underbody' for r in stops)}.",
          f"  - ρ at the stop pose (drive heading, the lower of rear axle and front): median {np.median(rho_stop):.2f}, "
          f"{np.mean(rho_stop >= 1.0) * 100:.0f} % ≥ 1, {np.mean(rho_stop >= 1.5) * 100:.0f} % ≥ 1.5 (the planner's τ_safe)."
          if len(stops) else '',
          f"- **Target spikes driven over by a wheel: {spikes_tested}. Stopped the vehicle: {spikes_stopping} "
          f"({100 * spikes_stopping / max(spikes_tested, 1):.0f} %).**",
          f"- Distinct spikes that stopped a drive (target or not): {len(causes)}; "
          f"{sum(v >= 1.0 for v in cause_rho.values())} of them rated passable at every heading (worst ρ ≥ 1), "
          f"{sum(v >= 1.5 for v in cause_rho.values())} with worst ρ ≥ 1.5. "
          f"Heights {min(causes.values(), default=0):.2f}–{max(causes.values(), default=0):.2f} m, "
          f"median {np.median(list(causes.values())) if causes else 0:.2f} m.", '',
          table(rows, ('left', 'right'), 'Target under the left or right wheels (one drive per side)'), '',
          table(rows, ('centre',), 'Target under the centre line (between the wheels, under the 0.30 m cabin floor)'), '']
    # by PRMM rho
    md += ['**By the PRMM rating of the target (wheel drives)**', '',
           '| Worst ρ at the peak | Drives | Stopped on the target | % |', '|---|---|---|---|']
    for lo, hi in ((1.0, 1.5), (1.5, 3.0), (3.0, 10.0)):
        sel = [r for r in wheel if lo <= r['rho_worst'] < hi]
        st = sum(r.get('stopped_by') == 'target' for r in sel)
        md.append(f'| {lo}–{hi if hi < 10 else "max"} | {len(sel)} | {st} | {100 * st / max(len(sel), 1):.0f} % |')
    md += [''] + heading_check(valid, stops, rock, lab, cf)
    (HERE / 'summary.md').write_text('\n'.join(md) + '\n')
    print('\n'.join(md))

    plot(valid, wheel, stops, per_spike, causes, causes_xy, cf)


# PRMM heading index h for a vehicle at yaw (deg, CCW from +x): the brief's and three others
CONVENTIONS = {'h = 90° − yaw (the brief, ssp)': lambda yaw: 90.0 - yaw, 'h = yaw': lambda yaw: yaw,
               'h = yaw + 90°': lambda yaw: yaw + 90.0, 'h = −yaw': lambda yaw: -yaw}


def heading_check(valid, stops, rock, lab, cf):
    """Which PRMM heading convention predicts the stops? rho is read at PRMM heading h directly
    (cf.truth with psi = h reads data heading h under ssp's default)."""
    def rho_h(x, y, h):
        return cf.truth(np.atleast_1d(x), np.atleast_1d(y), np.full(np.size(x), np.mod(h, 360.0)))[0]
    md = ['**Which PRMM heading convention predicts the stops?**', '',
          'ρ read at PRMM heading index h, with the vehicle centred on each point of the drive line '
          '(the lines were chosen with the brief\'s convention, so all are ≥ 1 under it).', '',
          '| Convention | min ρ on the line < 0.5 | 0.5–1 | 1–1.5 | ≥ 1.5 | Stopping spike, vehicle centred on it: ρ < 1 |',
          '|---|---|---|---|---|---|']
    peaks = {}
    for r in stops:
        k = r.get('cause_spike')
        if k is not None and k not in peaks:
            rr, cc = np.unravel_index(np.argmax(np.where(lab == k, rock, -1.0)), rock.shape)
            peaks[k] = (cc * 0.1, rr * 0.1)
    for name, f in CONVENTIONS.items():
        mins, stopped = [], []
        for r in valid:
            yaw = math.radians(r['yaw_deg'])
            ss = np.arange(-8.4, 3.4 + 1e-9, 0.05)
            mins.append(float(rho_h(r['line_x'] + ss * math.cos(yaw), r['line_y'] + ss * math.sin(yaw),
                                    f(r['yaw_deg'])).min()))
            stopped.append(r['outcome'] != 'passed')
        mins, stopped = np.array(mins), np.array(stopped)
        cells = []
        for lo, hi in ((0, 0.5), (0.5, 1.0), (1.0, 1.5), (1.5, 99)):
            sel = (mins >= lo) & (mins < hi)
            cells.append(f'{stopped[sel].mean() * 100:.0f} % of {sel.sum()}' if sel.any() else '—')
        cen = [float(rho_h(*peaks[r['cause_spike']], f(r['yaw_deg']))[0]) for r in stops
               if r.get('cause_spike') is not None]
        md.append(f'| {name} | ' + ' | '.join(cells) + f' | {np.mean(np.array(cen) < 1.0) * 100:.0f} % of {len(cen)} |')
    md += ['', 'Cells: share of drives that stopped, of the drives in that bin.']
    return md


BLUE, ORANGE, AQUA, GREY, INK, MUTED = '#2a78d6', '#eb6834', '#1baf7a', '#a3a29c', '#0b0b0b', '#52514e'


def plot(valid, wheel, stops, per_spike, causes, causes_xy, cf):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'axes.edgecolor': GREY, 'axes.labelcolor': INK, 'xtick.color': MUTED,
                         'ytick.color': MUTED, 'axes.titlesize': 11, 'font.size': 9})
    fig, ax = plt.subplots(1, 3, figsize=(17, 5.2))

    # A: fraction of drives the target spike stopped, by height
    a = ax[0]
    for sel_align, col, lab in ((('left', 'right'), BLUE, 'target under a wheel'),
                                (('centre',), ORANGE, 'target under the centre line')):
        xs, fr, ns = [], [], []
        for lo, hi in BINS:
            sel = [r for r in valid if r['align'] in sel_align and lo <= r['height_m'] < hi]
            if sel:
                xs.append((lo + min(hi, 0.7)) / 2)
                fr.append(sum(r.get('stopped_by') == 'target' for r in sel) / len(sel))
                ns.append(len(sel))
        a.plot(xs, fr, '-o', color=col, lw=2, ms=6, mec='white', mew=1.5, label=lab)
        for x, f, n in zip(xs, fr, ns):
            a.annotate(f'n={n}', (x, f), textcoords='offset points', xytext=(0, -13 if col == BLUE else 7),
                       ha='center', fontsize=7, color=MUTED)
    for x, t in ((0.30, 'cabin floor 0.30 m'), (0.3188, 'tire radius 0.32 m')):
        a.axvline(x, color=GREY, lw=0.8, ls=':' if 'tire' in t else '--')
    a.text(0.325, 0.93, 'tire radius', fontsize=7, color=MUTED)
    a.text(0.295, 0.86, 'cabin floor', fontsize=7, color=MUTED, ha='right')
    a.set_ylim(-0.08, 1.0)
    a.set_xlabel('target spike height [m]')
    a.set_ylabel('fraction of drives stopped by the target')
    a.set_title('A. Drives stopped by the target spike')
    a.legend(fontsize=8, frameon=False, loc='upper left')
    a.grid(alpha=0.25)

    # B: every stop: the spike that stopped it, and the PRMM's rating of the stop pose
    b = ax[1]
    for part, col in (('front wheel', BLUE), ('rear wheel', ORANGE), ('underbody', AQUA)):
        sel = [r for r in stops if r.get('cause_part') == part]
        b.scatter([r['cause_height_m'] for r in sel],
                  [min(r['rho_stop_rear_axle'], r['rho_stop_front']) for r in sel],
                  s=22, color=col, edgecolors='white', linewidths=0.6,
                  label=f'spike under the {"cabin floor" if part == "underbody" else part} ({len(sel)})')
    for y, t in ((1.0, 'ρ = 1 (PRMM pass)'), (1.5, 'τ_safe = 1.5 (planner)')):
        b.axhline(y, color=GREY, lw=0.8, ls='--')
        b.text(0.97, y + 0.04, t, fontsize=7, color=MUTED, ha='right', transform=b.get_yaxis_transform())
    b.axvline(0.3188, color=GREY, lw=0.8, ls=':')
    b.set_xlabel('height of the tallest spike under the vehicle at the stop [m]')
    b.set_ylabel('PRMM ρ at the stop pose (lower of rear axle, front)')
    b.set_title(f'B. All {len(stops)} stops: the spike that stopped it, ρ where it stopped')
    b.text(0.02, 3.47, '3.39: the PRMM\'s highest ρ', fontsize=7, color=MUTED, transform=b.get_yaxis_transform())
    b.set_ylim(-0.05, 3.62)
    b.legend(fontsize=7, frameon=True, loc='upper center', bbox_to_anchor=(0.5, -0.12), ncol=3)
    b.grid(alpha=0.25)

    # C: where: target spikes driven over by a wheel, and every spike that stopped a drive
    c = ax[2]
    c.imshow(np.clip(cf.worst, 0, 2), origin='lower', extent=[-0.05, 99.95, -0.05, 99.95], cmap='Greys_r',
             vmin=0, vmax=2.5, alpha=0.5)
    first = {}
    for r in valid:
        first.setdefault(r['spike'], (r['x'], r['y']))
    stopped = set(causes)
    pas = [first[k] for k in per_spike if k not in stopped]
    c.scatter(*zip(*pas), s=14, color=BLUE, edgecolors='white', linewidths=0.5,
              label=f'target spike, driven over by a wheel without stopping ({len(pas)})')
    xy = [peak for peak in causes_xy.values()]
    c.scatter(*zip(*xy), s=22, color=ORANGE, edgecolors='white', linewidths=0.6,
              label=f'spike that stopped a drive ({len(stopped)} spikes, {sum(r.get("cause_spike") is not None for r in stops)} stops)')
    c.set_xlim(0, 100)
    c.set_ylim(0, 100)
    c.set_aspect('equal')
    c.set_xlabel('x [m] (background: worst ρ, dark = low)')
    c.set_title('C. Where')
    c.legend(fontsize=7, frameon=True, loc='upper center', bbox_to_anchor=(0.5, -0.12))
    fig.suptitle('Rock survey: straight drives at 20 km/h on lines the PRMM rates passable at every pose',
                 fontsize=12, color=INK)
    fig.tight_layout()
    fig.savefig(HERE / 'survey.png', dpi=110)

if __name__ == '__main__':
    main()
