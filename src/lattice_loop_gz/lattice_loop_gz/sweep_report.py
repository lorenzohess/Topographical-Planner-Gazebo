"""Table, frontier and report of a sweep (lattice_loop_gz.sweep), from its runs' metrics.json.

    results/sweeps/<name>/results.csv     one row per run: parameters, outcome, metrics
    results/sweeps/<name>/frontier.json   the frontier candidates (fixed mode), for a random sweep
    results/sweeps/<name>/report.md       outcomes, goal rate per parameter value, frontiers

Frontier (fixed mode), per route and friction mu: of the runs that reach the goal, those that no
other run of the same route and mu dominates on the three criteria (lower is better)
    path length       driven_m
    risk exposure     risk_exposure_m (integral of phi ds)
    planning time     plan_time_p95_s
(run b dominates run a if b is at least as good on all three and better on at least one).
A spec can give other criteria: `frontier = ["driven_m", "risk_exposure_m", "tilt_exposure_m",
"plan_time_p95_s"]` also counts the tilt risk (the integral of r(m) ds, tilt.py).
Relative length: driven_m / the shortest driven_m of the reference runs of the same route, speed
and mu; reference runs are the frontier candidates (fixed mode) or all runs that reach the goal
(random mode, where every run is a frontier candidate).
"""

from __future__ import annotations

import csv
import json
import time
from collections import defaultdict
from pathlib import Path

CRITERIA = ('driven_m', 'risk_exposure_m', 'plan_time_p95_s')
CRIT_NAMES = {'driven_m': 'path length', 'risk_exposure_m': 'risk exposure', 'tilt_exposure_m': 'tilt exposure',
              'plan_time_p95_s': 'planning time p95'}
METRICS = ['outcome', 'driven_m', 'relative_length', 'time_to_goal_s', 'sim_time_to_goal_s', 'risk_exposure_m',
           'min_rho_heading', 'length_rho_lt_1_m', 'slide_roll_m', 'plan_time_mean_s', 'plan_time_p95_s',
           'plan_time_max_s', 'reverse_m', 'gear_changes', 'dead_end_rejections', 'final_goal_distance_m',
           'peak_lat_accel_mps2', 'min_rho_lead', 'no_plan_ticks', 'sim_time_s', 'tilt_margin_min', 'tilt_lethal_m',
           'tilt_risk_m', 'tilt_exposure_m', 'sideslip_m', 'max_roll_deg', 'max_pitch_deg', 'wall_s', 'frontier', 'code']
GOAL = 'goal'


def load_rows(out: Path) -> tuple[list[dict], list[str], str]:
    rows, keys, mode = [], [], 'fixed'
    spec_file = out / 'spec.toml'
    if spec_file.exists():
        import tomllib
        mode = tomllib.loads(spec_file.read_text()).get('mode', 'fixed')
    for d in sorted((out / 'runs').glob('*/')):
        mf, sf = d / 'metrics.json', d / 'sweep_run.json'
        if not sf.exists():             # not done, or stopped by the sweep: run again at a resume
            continue
        s = json.loads(sf.read_text())
        m = {} if s.get('failed') or not mf.exists() else json.loads(mf.read_text())
        if not m:
            m = {'outcome': 'failed'}   # no ticks in two attempts (Gazebo or a node did not start)
        keys = keys or s['keys']
        row = {'name': s['name'], 'route': s['route'], 'scenario': s['scenario'],
               **{k: s['params'][k] for k in s['keys']}, 'wall_s': s['wall_s'], 'code': s.get('code'),
               '_params': s['params']}
        row.update({k: m.get(k) for k in METRICS if k in m})
        row['speed_kmh'] = m.get('speed_kmh')
        row['mu'] = m.get('mu', s['params'].get('mu'))
        rows.append(row)
    return rows, keys, mode


def _mean(v: list, nd: int = 2):
    """Mean of the values that a run has; None if no run has one (not 0 for a run without it)."""
    return round(sum(v) / len(v), nd) if v else None


def criteria(out: Path) -> tuple[str, ...]:
    """The frontier criteria of a sweep: its spec's `frontier` list, else CRITERIA."""
    spec_file = out / 'spec.toml'
    if spec_file.exists():
        import tomllib
        return tuple(tomllib.loads(spec_file.read_text()).get('frontier', CRITERIA))
    return CRITERIA


def dominates(b: dict, a: dict, crit=CRITERIA) -> bool:
    return (all(b[c] <= a[c] for c in crit)) and any(b[c] < a[c] for c in crit)


def mark_frontier(rows: list[dict], mode: str, crit=CRITERIA) -> None:
    groups = defaultdict(list)
    for r in rows:
        r['frontier'] = False
        if r.get('outcome') == GOAL and all(r.get(c) is not None for c in crit):
            groups[(r['route'], r['mu'])].append(r)
    for g in groups.values():
        for a in g:
            a['frontier'] = not any(dominates(b, a, crit) for b in g if b is not a)
    ref = defaultdict(lambda: float('inf'))
    for r in rows:
        if (r['frontier'] if mode == 'fixed' else r.get('outcome') == GOAL) and r.get('driven_m'):
            k = (r['route'], r['speed_kmh'], r['mu'])
            ref[k] = min(ref[k], r['driven_m'])
    for r in rows:
        k = (r['route'], r['speed_kmh'], r['mu'])
        r['relative_length'] = (round(r['driven_m'] / ref[k], 3)
                                if r.get('outcome') == GOAL and r.get('driven_m') and ref[k] < float('inf') else None)


def write_table(out: Path) -> tuple[list[dict], list[str], str]:
    rows, keys, mode = load_rows(out)
    mark_frontier(rows, mode, criteria(out))
    cols = ['name', 'route', 'scenario', *[k for k in keys if k != 'mu'], 'mu', 'speed_kmh', *METRICS]
    cols = list(dict.fromkeys(cols))
    tmp = out / 'results.tmp.csv'
    with open(tmp, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore')
        w.writeheader()
        for r in rows:
            w.writerow(r)
    tmp.replace(out / 'results.csv')
    return rows, keys, mode


def _pct(n: int, d: int) -> str:
    return f'{100.0 * n / d:.0f} % ({n}/{d})' if d else '-'


def _md(head: list[str], lines: list[list]) -> str:
    s = '| ' + ' | '.join(head) + ' |\n|' + '---|' * len(head) + '\n'
    for ln in lines:
        s += '| ' + ' | '.join('' if v is None else str(v) for v in ln) + ' |\n'
    return s


def report(out: Path) -> Path:
    rows, keys, mode = write_table(out)
    plan = json.loads((out / 'plan.json').read_text()) if (out / 'plan.json').exists() else []
    prog = json.loads((out / 'progress.json').read_text()) if (out / 'progress.json').exists() else {}
    n = len(rows)
    md = [f'# Sweep {out.name} ({mode} mode)\n',
          f'Written {time.strftime("%Y-%m-%d %H:%M")}. Runs done: {n} of {len(plan)}'
          + (f', {prog.get("workers")} workers, {prog.get("elapsed_h")} h' if prog else '') + '.\n']
    outcomes = sorted({r.get('outcome') for r in rows}, key=str)
    routes = sorted({r['route'] for r in rows})
    md.append('## Outcomes\n')
    md.append(_md(['route', 'runs', *outcomes],
                  [[rt, sum(r['route'] == rt for r in rows),
                    *[sum(r['route'] == rt and r.get('outcome') == o for r in rows) for o in outcomes]]
                   for rt in routes]
                  + [['all', n, *[sum(r.get('outcome') == o for r in rows) for o in outcomes]]]))
    md.append('\n## Goal rate per parameter value\n')
    tilt_any = any(r.get('tilt_exposure_m') is not None for r in rows)
    lines = []
    for k in keys:
        for v in sorted({r[k] for r in rows if k in r}, key=str):
            sel = [r for r in rows if r.get(k) == v]
            g = [r for r in sel if r.get('outcome') == GOAL]
            p95 = sorted(r['plan_time_p95_s'] for r in sel if r.get('plan_time_p95_s') is not None)
            lines.append([k, v, _pct(len(g), len(sel)),
                          round(sum(r['driven_m'] for r in g) / len(g), 1) if g else None,
                          round(sum(r['risk_exposure_m'] for r in g) / len(g), 2) if g else None,
                          *([_mean([r['tilt_exposure_m'] for r in g if r.get('tilt_exposure_m') is not None])] if tilt_any else []),
                          round(p95[len(p95) // 2] * 1000, 1) if p95 else None,
                          _pct(sum(t <= 0.05 for t in p95), len(p95))])
    md.append(_md(['parameter', 'value', 'goal rate', 'mean length (goal) [m]', 'mean risk exposure (goal) [m]',
                   *(['mean tilt exposure (goal) [m]'] if tilt_any else []),
                   'median plan p95 [ms]', 'plan p95 <= 50 ms'], lines))
    show = [k for k in keys if k != 'mu']
    if mode == 'fixed':
        md.append('\n## Frontier candidates (per route and mu)\n')
        crit = criteria(out)
        md.append(f'Not dominated on {", ".join(CRIT_NAMES.get(c, c) for c in crit)} by another run that '
                  'reaches the goal on the same route at the same mu.\n')
        tilt = any(r.get('tilt_exposure_m') is not None for r in rows)
        for rt in routes:
            for mu in sorted({r['mu'] for r in rows if r['route'] == rt}):
                g = [r for r in rows if r['route'] == rt and r['mu'] == mu]
                f = sorted([r for r in g if r['frontier']], key=lambda r: r['driven_m'])
                md.append(f'\n### {rt}, mu {mu}: {len(f)} candidates; '
                          f'{sum(r.get("outcome") == GOAL for r in g)} of {len(g)} runs reach the goal\n')
                md.append(_md([*show, 'length [m]', 'rel. length', 'risk exp. [m]',
                               *(['tilt exp. [m]', 'min tilt m'] if tilt else []), 'plan p95 [ms]', 'time to goal [s]',
                               'min ρ', 'ρ<1 [m]', 'slide/roll [m]', 'reverse [m]', 'gear ch.', 'dead-end rej.'],
                              [[*[r.get(k) for k in show], r['driven_m'], r.get('relative_length'), r['risk_exposure_m'],
                                *([r.get('tilt_exposure_m'), r.get('tilt_margin_min')] if tilt else []),
                                round(r['plan_time_p95_s'] * 1000, 1), r.get('time_to_goal_s'),
                                r.get('min_rho_heading'), r.get('length_rho_lt_1_m'), r.get('slide_roll_m'),
                                r.get('reverse_m'), r.get('gear_changes'), r.get('dead_end_rejections')] for r in f]))
        cands = {}
        for r in rows:
            if r['frontier']:
                p = {k: r['_params'][k] for k in keys}
                key = json.dumps(p, sort_keys=True)
                cands.setdefault(key, {'params': p, 'found_on': []})['found_on'].append(r['route'])
        (out / 'frontier.json').write_text(json.dumps({'sweep': out.name, 'keys': keys,
                                                       'candidates': list(cands.values())}, indent=1))
        md.append(f'\n{len(cands)} distinct candidates in frontier.json.\n')
    else:
        md.append('\n## Candidates on the random routes\n')
        by = defaultdict(list)
        for r in rows:
            by[tuple(r.get(k) for k in keys)].append(r)
        lines = []
        for p, rs in sorted(by.items(), key=lambda kv: -sum(r.get('outcome') == GOAL for r in kv[1])):
            g = [r for r in rs if r.get('outcome') == GOAL]
            rel = [r['relative_length'] for r in g if r.get('relative_length')]
            lines.append([*p, _pct(len(g), len(rs)), round(sum(rel) / len(rel), 3) if rel else None,
                          round(sum(r['risk_exposure_m'] for r in g) / len(g), 2) if g else None,
                          round(max(r['plan_time_p95_s'] for r in rs if r.get('plan_time_p95_s') is not None) * 1000, 1)
                          if any(r.get('plan_time_p95_s') is not None for r in rs) else None])
        md.append(_md([*keys, 'goal rate', 'mean rel. length', 'mean risk exp. [m]', 'max plan p95 [ms]'], lines))
    f = out / 'report.md'
    f.write_text('\n'.join(md))
    return f
