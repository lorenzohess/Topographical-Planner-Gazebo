"""Figures of a sweep (lattice_loop_gz.sweep), from its runs, into results/sweeps/<name>/plots/.

    python3 -m lattice_loop_gz.sweep_plots results/sweeps/<name>

    frontier_<route>.png   path length vs risk exposure of the runs that reach the goal, one panel per
                           mu; colour = planning time p95; frontier candidates ringed. If the spec's
                           frontier criteria have tilt_exposure_m, the y axis is the tilt exposure
    goal_rate.png          goal rate per value of each grid parameter
    plan_time.png          planning time p95 per window, with the 20 Hz line (50 ms)
    outcomes.png           outcome counts per value of each grid parameter
    paths_<route>.png      driven paths of the frontier candidates over the worst rho of the map
    candidates.png         random mode: goal rate, outcomes and planning time p95 of each candidate
    routes.png             random mode: outcomes on each route
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import LogNorm  # noqa: E402

from . import sweep_report  # noqa: E402

OUTCOME_COLOURS = {'goal': '#2a9d8f', 'stuck': '#e76f51', 'no_path': '#f4a261', 'limit': '#9b5de5',
                   'no_progress': '#e9c46a', 'flipped': '#264653', 'timeout': '#8d99ae', 'interrupted': '#adb5bd',
                   'running': '#6c757d'}
OTHER_COLOUR = '#343a40'


def outcome_list(rows) -> list:
    """The outcomes of the rows: those of OUTCOME_COLOURS in its order, then any other (so that the
    stacked bars count every run)."""
    have = {r.get('outcome') for r in rows}
    return [o for o in OUTCOME_COLOURS if o in have] + sorted(have - set(OUTCOME_COLOURS), key=str)


def colour(outcome) -> str:
    return OUTCOME_COLOURS.get(outcome, OTHER_COLOUR)


Y_LABELS = {'risk_exposure_m': 'risk exposure ∫φ ds [m]', 'tilt_exposure_m': 'tilt exposure ∫r(m) ds [m]'}


def short(k: str) -> str:
    return k if k.startswith('tilt.') else k.split('.')[-1]       # tilt.risk_lambda is not risk_lambda


def frontier_plot(rows, route, out: Path, yk: str = 'risk_exposure_m'):
    g = [r for r in rows if r['route'] == route and r.get('outcome') == 'goal' and r.get(yk) is not None]
    mus = sorted({r['mu'] for r in rows if r['route'] == route})
    fig, axes = plt.subplots(1, len(mus), figsize=(5.2 * len(mus), 4.4), squeeze=False)
    p95_all = [r['plan_time_p95_s'] * 1000 for r in g if r.get('plan_time_p95_s') is not None]
    vmax = max(p95_all) if p95_all else 1.0
    sc = None
    for ax, mu in zip(axes[0], mus):
        rs = [r for r in g if r['mu'] == mu]
        if rs:
            x = np.array([r['driven_m'] for r in rs])
            y = np.array([r[yk] for r in rs])
            c = np.array([r['plan_time_p95_s'] * 1000 for r in rs])
            sc = ax.scatter(x, y, c=c, cmap='viridis', norm=LogNorm(vmin=5.0, vmax=max(vmax, 50.0)), s=22,
                            alpha=0.85)
            f = [r for r in rs if r['frontier']]
            ax.scatter([r['driven_m'] for r in f], [r[yk] for r in f], s=110, facecolors='none',
                       edgecolors='crimson', linewidths=1.6, label=f'frontier ({len(f)})')
            ax.legend(fontsize=8, loc='upper right')
        n_all = sum(1 for r in rows if r['route'] == route and r['mu'] == mu)
        ax.set_title(f'{route}, μ {mu}: {len(rs)} of {n_all} runs reach the goal', fontsize=10)
        ax.set_xlabel('path length [m]')
        ax.set_ylabel(Y_LABELS[yk])
        ax.grid(alpha=0.3)
    if sc is not None:
        fig.colorbar(sc, ax=axes[0].tolist(), label='planning time p95 [ms] (log scale)')
    fig.savefig(out, dpi=110, bbox_inches='tight')
    plt.close(fig)


def rate_plots(rows, keys, out_rate: Path, out_outcomes: Path):
    n = len(keys)
    cols = min(4, n)
    nr = -(-n // cols)
    fig, axes = plt.subplots(nr, cols, figsize=(4.2 * cols, 3.3 * nr), squeeze=False)
    fig2, axes2 = plt.subplots(nr, cols, figsize=(4.2 * cols, 3.3 * nr), squeeze=False)
    outcomes = outcome_list(rows)
    for i, k in enumerate(keys):
        ax, ax2 = axes[i // cols][i % cols], axes2[i // cols][i % cols]
        vals = sorted({r[k] for r in rows if k in r}, key=lambda v: (str(type(v)), v))
        rates, labels = [], []
        bottoms = np.zeros(len(vals))
        for j, v in enumerate(vals):
            sel = [r for r in rows if r.get(k) == v]
            rates.append(100.0 * sum(r.get('outcome') == 'goal' for r in sel) / len(sel))
            labels.append(f'{v}\n(n={len(sel)})')
        ax.bar(range(len(vals)), rates, color='#2a9d8f')
        for j, r in enumerate(rates):
            ax.text(j, r + 1, f'{r:.0f} %', ha='center', fontsize=8)
        ax.set_xticks(range(len(vals)), labels, fontsize=8)
        ax.set_ylim(0, 110)
        ax.set_title(short(k), fontsize=10)
        ax.set_ylabel('goal rate [%]')
        for o in outcomes:
            cnt = np.array([sum(r.get('outcome') == o for r in rows if r.get(k) == v) for v in vals], float)
            ax2.bar(range(len(vals)), cnt, bottom=bottoms, color=colour(o), label=o)
            bottoms += cnt
        ax2.set_xticks(range(len(vals)), [str(v) for v in vals], fontsize=8)
        ax2.set_title(short(k), fontsize=10)
        ax2.set_ylabel('runs')
    for i in range(n, nr * cols):
        axes[i // cols][i % cols].axis('off')
        axes2[i // cols][i % cols].axis('off')
    axes2[0][0].legend(fontsize=7)
    fig.suptitle('Goal rate per parameter value', fontsize=11)
    fig2.suptitle('Outcomes per parameter value', fontsize=11)
    fig.tight_layout()
    fig2.tight_layout()
    fig.savefig(out_rate, dpi=110)
    fig2.savefig(out_outcomes, dpi=110)
    plt.close(fig)
    plt.close(fig2)


def param(r: dict, k: str, default=None):
    """A parameter of a run, from the grid or from [fixed] of the spec (all of them are in _params)."""
    return r.get('_params', {}).get(k, r.get(k, default))


def checks_on(r: dict) -> bool:
    return bool(param(r, 'costfield.geometric_check', True)) and bool(param(r, 'costfield.dynamic_check', True))


def plan_time_plot(rows, keys, out: Path):
    wk = 'window_m'
    groups = sorted({param(r, wk) for r in rows}, key=str)
    checks = [('both on', checks_on), ('a check off', lambda r: not checks_on(r))]
    fig, ax = plt.subplots(figsize=(7, 4.2))
    data, labels = [], []
    for w in groups:
        for name, f in checks:
            v = [r['plan_time_p95_s'] * 1000 for r in rows if param(r, wk) == w and f(r) and r.get('plan_time_p95_s') is not None]
            if v:
                data.append(v)
                labels.append(f'w {w if w is not None else "default"} m\n{name}')
    if data:
        ax.boxplot(data, showfliers=True)
        ax.set_xticks(range(1, len(labels) + 1), labels, fontsize=8)
    ax.axhline(50, color='crimson', ls='--', lw=1, label='50 ms (20 Hz)')
    ax.set_ylabel('planning time p95 of a run [ms]')
    ax.set_yscale('log')
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3, axis='y')
    ax.set_title('Planning time p95 per search window and checks', fontsize=10)
    fig.tight_layout()
    fig.savefig(out, dpi=110)
    plt.close(fig)


def paths_plot(rows, keys, route, sweep_dir: Path, out: Path):
    from lattice_loop.analyze import cost_field, load_run
    f = [r for r in rows if r['route'] == route and r['frontier']]
    if not f:
        return
    first = sweep_dir / 'runs' / f[0]['name']
    summ = json.loads((first / 'summary.json').read_text())
    cf, cfg = cost_field(summ['scenario'], float(summ['mu']), summ.get('prmm_heading', 'ccw_from_x'))
    tracks = []
    for r in f:
        T, _, _, _ = load_run(sweep_dir / 'runs' / r['name'])
        tracks.append((r, T['x'], T['y']))
    sc = cfg['scenario']
    xs = np.concatenate([t[1] for t in tracks] + [[sc['start']['x_m'], sc['goal']['x_m']]])
    ys = np.concatenate([t[2] for t in tracks] + [[sc['start']['y_m'], sc['goal']['y_m']]])
    res = cf.cell_m
    c0, c1 = max(0, int((xs.min() - 15) / res)), min(cf.cols, int((xs.max() + 15) / res) + 1)
    r0, r1 = max(0, int((ys.min() - 15) / res)), min(cf.rows, int((ys.max() + 15) / res) + 1)
    step = max(1, (max(r1 - r0, c1 - c0)) // 2500)
    fig, ax = plt.subplots(figsize=(9, 9))
    ax.imshow(np.clip(np.asarray(cf.worst[r0:r1:step, c0:c1:step]), 0, 2.0), origin='lower', cmap='RdYlGn',
              vmin=0.5, vmax=2.0, extent=[c0 * res, c1 * res, r0 * res, r1 * res], interpolation='nearest')
    cmap = plt.get_cmap('tab10')
    show = [k for k in keys if k != 'mu']
    for i, (r, x, y) in enumerate(tracks):
        lab = f"μ {r['mu']} " + ' '.join(f'{short(k)}={r.get(k)}' for k in show) + f" ({r['driven_m']:.0f} m)"
        ax.plot(x, y, '-', lw=1.4, color=cmap(i % 10), label=lab)
    ax.plot(sc['start']['x_m'], sc['start']['y_m'], 'bs', ms=9, label='start')
    ax.plot(sc['goal']['x_m'], sc['goal']['y_m'], 'r*', ms=15, label='goal')
    ax.set_xlabel('x [m]')
    ax.set_ylabel('y [m]')
    ax.set_title(f'{route}: driven paths of the frontier candidates (background: worst ρ, red < 1 < green)', fontsize=10)
    ax.legend(fontsize=6, loc='best')
    fig.tight_layout()
    fig.savefig(out, dpi=110)
    plt.close(fig)


def cand_label(r, keys) -> str:
    ab = {'mu': 'μ', 'costfield.risk_lambda': 'λ', 'costfield.geometric_check': 'geo', 'costfield.dynamic_check': 'dyn',
          'vehicle.speed_kmh': 'v', 'planner.allow_reverse': 'rev', 'window_m': 'w'}
    out = []
    for k in keys:
        v = r.get(k)
        v = ('on' if v else 'off') if isinstance(v, bool) else v
        out.append(f'{ab.get(k, short(k))} {v}')
    return ', '.join(out)


def candidates_plot(rows, keys, out: Path):
    by = {}
    for r in rows:
        by.setdefault(tuple(r.get(k) for k in keys), []).append(r)
    items = sorted(by.items(), key=lambda kv: (-sum(r.get('outcome') == 'goal' for r in kv[1]),
                                                max((r.get('plan_time_p95_s') or 0) for r in kv[1])))
    outcomes = outcome_list(rows)
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(15, 0.42 * len(items) + 1.6), sharey=True,
                                  gridspec_kw={'width_ratios': [1.6, 1]})
    y = np.arange(len(items))[::-1]
    left = np.zeros(len(items))
    for o in outcomes:
        cnt = np.array([sum(r.get('outcome') == o for r in rs) for _, rs in items], float)
        ax.barh(y, cnt, left=left, color=colour(o), label=o)
        left += cnt
    ax.set_yticks(y, [cand_label(rs[0], keys) for _, rs in items], fontsize=8)
    ax.set_xlabel('runs (one per route)')
    ax.legend(fontsize=7, loc='lower right')
    ax.set_title('Outcomes of each frontier candidate on the random routes', fontsize=10)
    for yy, (_, rs) in zip(y, items):
        p = [r['plan_time_p95_s'] * 1000 for r in rs if r.get('plan_time_p95_s') is not None]
        ax2.scatter(p, [yy] * len(p), s=12, color='#264653', alpha=0.6)
    ax2.axvline(50, color='crimson', ls='--', lw=1, label='50 ms (20 Hz)')
    ax2.set_xscale('log')
    ax2.set_xlabel('planning time p95 of each run [ms]')
    ax2.legend(fontsize=7)
    ax2.grid(alpha=0.3, axis='x')
    fig.tight_layout()
    fig.savefig(out, dpi=110)
    plt.close(fig)


def routes_plot(rows, out: Path):
    routes = sorted({r['route'] for r in rows}, key=lambda s: (len(s), s))
    outcomes = outcome_list(rows)
    fig, ax = plt.subplots(figsize=(11, 3.8))
    bottom = np.zeros(len(routes))
    for o in outcomes:
        cnt = np.array([sum(r['route'] == rt and r.get('outcome') == o for r in rows) for rt in routes], float)
        ax.bar(range(len(routes)), cnt, bottom=bottom, color=colour(o), label=o)
        bottom += cnt
    ax.set_xticks(range(len(routes)), routes, rotation=45, fontsize=8)
    ax.set_ylabel('runs (one per candidate)')
    ax.legend(fontsize=7, ncol=len(outcomes))
    ax.set_title('Outcomes on each random route', fontsize=10)
    fig.tight_layout()
    fig.savefig(out, dpi=110)
    plt.close(fig)


def make_plots(sweep_dir: Path) -> list[Path]:
    rows, keys, mode = sweep_report.load_rows(sweep_dir)
    crit = sweep_report.criteria(sweep_dir)
    sweep_report.mark_frontier(rows, mode, crit)
    yk = 'tilt_exposure_m' if 'tilt_exposure_m' in crit else 'risk_exposure_m'
    d = sweep_dir / 'plots'
    d.mkdir(exist_ok=True)
    made = []
    for route in sorted({r['route'] for r in rows}):
        if mode == 'fixed':
            frontier_plot(rows, route, d / f'frontier_{route}.png', yk)
            paths_plot(rows, keys, route, sweep_dir, d / f'paths_{route}.png')
            made += [d / f'frontier_{route}.png', d / f'paths_{route}.png']
    if mode == 'random':
        candidates_plot(rows, keys, d / 'candidates.png')
        routes_plot(rows, d / 'routes.png')
        made += [d / 'candidates.png', d / 'routes.png']
    rate_plots(rows, keys, d / 'goal_rate.png', d / 'outcomes.png')
    plan_time_plot(rows, keys, d / 'plan_time.png')
    made += [d / 'goal_rate.png', d / 'outcomes.png', d / 'plan_time.png']
    print(f'{len(rows)} runs; outcomes {dict(Counter(r.get("outcome") for r in rows))}')
    return [p for p in made if p.exists()]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('sweep_dir', type=Path)
    a = ap.parse_args(argv)
    for p in make_plots(a.sweep_dir):
        print(p)


if __name__ == '__main__':
    main()
