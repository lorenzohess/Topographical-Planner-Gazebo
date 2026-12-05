"""Figures of the final sweeps for the report and the presentation (2026-12-04).

    python3 results/report_2026-12-04/scripts/figures.py

Writes each figure two times:
    figures/report/<name>.pdf and .png   6.5 in wide, 8.5 pt text (one text column)
    figures/slides/<name>.png            12 in wide, 15 pt text (16:9 slide)
and the numbers of each figure in figures/data/<name>.csv.

Colors: the reference palette of the dataviz method, checked with validate_palette.js on a white
surface (outcomes: 6 slots, adjacent pairs; maps: 3 slots, all pairs; lambda_t: ordinal blue ramp).
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import binomtest

sys.path.insert(0, str(Path(__file__).parent))
from data import load_all  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / 'figures'

INK, INK2, MUTED, GRID, AXIS, SURF = '#0b0b0b', '#52514e', '#898781', '#e1e0d9', '#c3c2b7', '#ffffff'
BLUE, ORANGE, AQUA, YELLOW, VIOLET, RED = '#2a78d6', '#eb6834', '#1baf7a', '#eda100', '#6250d6', '#e34948'
OUTCOMES = ['goal', 'no_progress', 'limit', 'no_path', 'stuck', 'flipped']
OUT_COLOR = dict(zip(OUTCOMES, [BLUE, ORANGE, AQUA, YELLOW, VIOLET, RED]))
OUT_LABEL = {'goal': 'goal', 'no_progress': 'no progress', 'limit': 'search limit', 'no_path': 'no path',
             'stuck': 'stuck', 'flipped': 'flipped', 'interrupted': 'interrupted'}
OUT_TEXT = {c: (INK if c in (YELLOW, AQUA) else '#ffffff') for c in OUT_COLOR.values()}
MAP_COLOR = {'Level7': BLUE, 'env1km': ORANGE, 'Small maps': AQUA}
RAMP2, RAMP3 = ['#86b6ef', '#104281'], ['#86b6ef', '#2a78d6', '#104281']
GRAY_DARK, GRAY_LIGHT = '#c3c2b7', '#e9e8e3'

STYLES = {
    'report': dict(width=6.5, font=8.5, dpi=300, formats=('pdf', 'png'), lw=1.4, ms=4.5, gap=0.8, dot=1.6),
    'slides': dict(width=12.0, font=15, dpi=160, formats=('png',), lw=2.6, ms=8, gap=1.6, dot=5),
}


def setup(st):
    plt.rcParams.update({
        'font.family': 'DejaVu Sans', 'font.size': st['font'], 'axes.titlesize': st['font'],
        'axes.labelsize': st['font'], 'xtick.labelsize': st['font'] * 0.9, 'ytick.labelsize': st['font'] * 0.9,
        'legend.fontsize': st['font'] * 0.9, 'text.color': INK, 'axes.labelcolor': INK2,
        'axes.edgecolor': AXIS, 'axes.linewidth': 0.8, 'axes.spines.top': False, 'axes.spines.right': False,
        'xtick.color': INK2, 'ytick.color': INK2, 'xtick.major.size': 0, 'ytick.major.size': 0,
        'xtick.major.pad': 4, 'ytick.major.pad': 4,
        'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': 0.6, 'axes.axisbelow': True,
        'axes.titlecolor': INK, 'axes.titleweight': 'bold', 'axes.titlelocation': 'left', 'axes.titlepad': 8,
        'legend.frameon': False, 'figure.facecolor': SURF, 'axes.facecolor': SURF,
        'savefig.facecolor': SURF, 'savefig.bbox': 'tight', 'savefig.pad_inches': 0.04,
        'pdf.fonttype': 42, 'mathtext.fontset': 'dejavusans',
    })


def save(fig, name, st, mode, table=None):
    for fmt in st['formats']:
        p = OUT / mode / f'{name}.{fmt}'
        p.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(p, dpi=st['dpi'])
    plt.close(fig)
    if table is not None and mode == 'report':
        (OUT / 'data').mkdir(parents=True, exist_ok=True)
        table.to_csv(OUT / 'data' / f'{name}.csv', index=False)


def wilson(k, n, z=1.96):
    if n == 0:
        return np.nan, np.nan
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return 100 * (c - h), 100 * (c + h)


KEYS = ['route', 'mu', 'lam', 'lam_t', 'speed_kmh', 'window', 'expansions', 'risk_weight']


def pairs(d, f, lo, hi):
    k = [x for x in KEYS if x != f]
    return d[d[f] == lo].merge(d[d[f] == hi], on=k, suffixes=('_lo', '_hi'))


def stacked_hbar(ax, labels, shares, colors, st, text_colors, counts=None, min_label=0.07):
    """Horizontal 100 % bars. shares: list of lists (rows x segments), fractions."""
    y = np.arange(len(labels))[::-1]
    for i, row in enumerate(shares):
        left = 0
        for j, s in enumerate(row):
            if s <= 0:
                continue
            ax.barh(y[i], s, left=left, height=0.62, color=colors[j], edgecolor=SURF, linewidth=st['gap'])
            if s >= min_label:
                txt = f'{100 * s:.0f} %' if counts is None else f'{counts[i][j]}'
                ax.text(left + s / 2, y[i], txt, ha='center', va='center', color=text_colors[j],
                        fontsize=st['font'] * 0.85)
            left += s
    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.set_xlim(0, 1)
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.grid(axis='y', visible=False)
    ax.spines['left'].set_visible(False)


def legend_top(ax, handles, labels, st, ncol=None):
    ax.legend(handles, labels, loc='lower left', bbox_to_anchor=(0, 1.0), ncol=ncol or len(labels),
              handlelength=1.0, handleheight=1.0, columnspacing=1.2, borderaxespad=0.3)


def patches(colors):
    return [matplotlib.patches.Patch(facecolor=c, edgecolor='none') for c in colors]


# ---------------------------------------------------------------- 1. outcomes of the five main sweeps
def fig_outcomes(a, st, mode):
    rows = [('final_l7_fixed', 'Level7, selected routes'), ('final_l7_random', 'Level7, random routes'),
            ('final_e1_fixed', 'env1km, selected routes'), ('final_e1_random', 'env1km, random routes'),
            ('final_small_fixed', 'Small maps, selected routes')]
    labels, shares, tab = [], [], []
    for s, lab in rows:
        d = a[a.sweep == s]
        c = d.outcome.value_counts()
        labels.append(f'{lab}  ({len(d)} runs)')
        shares.append([c.get(o, 0) / len(d) for o in OUTCOMES])
        tab.append({'sweep': s, 'runs': len(d), **{o: int(c.get(o, 0)) for o in OUTCOMES}})
    h = {'report': 2.3, 'slides': 4.6}[mode]
    fig, ax = plt.subplots(figsize=(st['width'], h))
    stacked_hbar(ax, labels, shares, [OUT_COLOR[o] for o in OUTCOMES], st,
                 [OUT_TEXT[OUT_COLOR[o]] for o in OUTCOMES])
    legend_top(ax, patches([OUT_COLOR[o] for o in OUTCOMES]), [OUT_LABEL[o] for o in OUTCOMES], st)
    ax.set_xlabel('share of runs')
    save(fig, 'fig01_outcomes', st, mode, pd.DataFrame(tab))


# ---------------------------------------------------------------- 2. main effects of each parameter
FACTORS = [('mu', 'friction μ', '{:g}'), ('lam_t', 'tilt risk λ$_t$', '{:g}'),
           ('speed_kmh', 'speed', '{:g} km/h'), ('window', 'window', '{:g} m'), ('lam', 'ρ risk λ', '{:g}')]


def fig_main_effects(a, st, mode):
    fx = a[a.sweep.isin(['final_l7_fixed', 'final_e1_fixed'])]
    h = {'report': 2.6, 'slides': 5.2}[mode]
    fig, axs = plt.subplots(1, 2, figsize=(st['width'], h), sharey=True)
    tab = []
    for ax, m in zip(axs, ['Level7', 'env1km']):
        g = fx[fx.map == m]
        ys = np.arange(len(FACTORS))[::-1]
        for y, (f, lab, fmt) in zip(ys, FACTORS):
            r = g.groupby(f).goal.agg(['mean', 'size'])
            r['pct'] = 100 * r['mean']
            for lv, row in r.iterrows():
                tab.append({'map': m, 'factor': f, 'level': lv, 'runs': int(row['size']), 'goal_pct': round(row.pct, 1)})
            lo, hi = r.pct.min(), r.pct.max()
            ax.plot([lo, hi], [y, y], color=GRAY_DARK, lw=st['lw'] * 1.6, solid_capstyle='round', zorder=1)
            ramp = RAMP3 if len(r) == 3 else RAMP2
            if hi - lo < 2:
                ax.scatter([r.pct.mean()], [y], s=st['ms'] ** 2, color=MUTED, zorder=3, edgecolor=SURF, linewidth=0.8)
                ax.annotate('no effect: ' + ', '.join(fmt.format(v) for v in r.index), (r.pct.mean(), y),
                            xytext=(0, 7), textcoords='offset points', ha='center', va='bottom',
                            color=INK2, fontsize=st['font'] * 0.8)
            else:
                for k, ((lv, row), c) in enumerate(sorted(zip(r.iterrows(), ramp), key=lambda t: t[0][1].pct)):
                    ax.scatter([row.pct], [y], s=st['ms'] ** 2, color=c, zorder=3, edgecolor=SURF, linewidth=0.8)
                    up = k % 2 == 0
                    ax.annotate(fmt.format(lv), (row.pct, y), xytext=(0, 7 if up else -7), textcoords='offset points',
                                ha='center', va='bottom' if up else 'top', color=INK2, fontsize=st['font'] * 0.8)
            ax.annotate(f'{hi - lo:.0f} pp', (101, y), xytext=(4, 0), textcoords='offset points',
                        ha='left', va='center', color=INK, fontsize=st['font'] * 0.85, annotation_clip=False)
        ax.annotate('range', (101, len(FACTORS) - 0.45), xytext=(4, 0), textcoords='offset points', ha='left',
                    va='center', color=MUTED, fontsize=st['font'] * 0.75, annotation_clip=False)
        ax.set_yticks(ys)
        ax.set_yticklabels([f[1] for f in FACTORS])
        ax.set_xlim(-2, 101)
        ax.set_ylim(-0.7, len(FACTORS) - 0.3)
        ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(100))
        ax.set_xlabel('runs that reach the goal')
        ax.set_title(f'{m}, selected routes ({len(g)} runs)')
        ax.grid(axis='y', visible=False)
        ax.spines['left'].set_visible(False)
    fig.subplots_adjust(wspace=0.22)
    save(fig, 'fig02_main_effects', st, mode, pd.DataFrame(tab))


# ---------------------------------------------------------------- 3. paired runs lambda_t 0 against 1
def fig_tilt_pairs(a, st, mode):
    L = a[a.step_mode == 'lockstep']
    rows = [('final_l7_fixed', 'Level7, selected'), ('final_e1_fixed', 'env1km, selected'),
            ('final_small_fixed', 'Small maps, selected'), ('final_l7_tilt_rand', 'Level7, random'),
            ('final_e1_tilt_rand', 'env1km, random')]
    cats = [('only_hi', 'only λ$_t$ 1 reaches the goal', BLUE, '#ffffff'), ('both', 'both reach it', GRAY_DARK, INK),
            ('neither', 'neither reaches it', GRAY_LIGHT, INK), ('only_lo', 'only λ$_t$ 0 reaches the goal', ORANGE, '#ffffff')]
    labels, shares, counts, tab, ps = [], [], [], [], []
    for s, lab in rows:
        p = pairs(L[L.sweep == s], 'lam_t', 0.0, 1.0)
        n = {'only_hi': int((p.goal_hi & ~p.goal_lo).sum()), 'only_lo': int((p.goal_lo & ~p.goal_hi).sum()),
             'both': int((p.goal_hi & p.goal_lo).sum()), 'neither': int((~p.goal_hi & ~p.goal_lo).sum())}
        disc = n['only_hi'] + n['only_lo']
        pv = binomtest(n['only_hi'], disc, 0.5).pvalue if disc else 1.0
        labels.append(f'{lab}  ({len(p)} pairs)')
        shares.append([n[c[0]] / len(p) for c in cats])
        counts.append([n[c[0]] for c in cats])
        ps.append(pv)
        tab.append({'sweep': s, 'pairs': len(p), **n, 'p_exact_mcnemar': pv})
    h = {'report': 2.4, 'slides': 4.8}[mode]
    fig, ax = plt.subplots(figsize=(st['width'], h))
    stacked_hbar(ax, labels, shares, [c[2] for c in cats], st, [c[3] for c in cats], counts=counts, min_label=0.04)
    for yi, pv in zip(np.arange(len(rows))[::-1], ps):
        txt = f'p = {pv:.0e}'.replace('e-0', 'e-') if pv < 0.001 else f'p = {pv:.2f}'
        ax.annotate(txt, (1.0, yi), xytext=(6, 0), textcoords='offset points', ha='left', va='center',
                    color=INK if pv < 0.05 else MUTED, fontsize=st['font'] * 0.85, annotation_clip=False)
    legend_top(ax, patches([c[2] for c in cats]), [c[1] for c in cats], st, ncol=4 if mode == 'slides' else 2)
    ax.set_xlabel('share of pairs (same route and settings, λ$_t$ 0 and λ$_t$ 1); p: exact McNemar test')
    save(fig, 'fig03_tilt_pairs', st, mode, pd.DataFrame(tab))


# ---------------------------------------------------------------- 4. smallest tilt margin of each run
def fig_tilt_margin(a, st, mode):
    d = a[a.sweep.isin(['final_l7_fixed', 'final_e1_fixed'])]
    h = {'report': 2.8, 'slides': 5.4}[mode]
    fig, ax = plt.subplots(figsize=(st['width'], h))
    rng = np.random.default_rng(1)
    xs = {0.0: 0, 0.5: 1, 1.0: 2}
    tab = []
    for lt, x0 in xs.items():
        for sp, dx, c in [(10, -0.18, BLUE), (20, 0.18, ORANGE)]:
            g = d[(d.lam_t == lt) & (d.speed_kmh == sp)].tilt_margin_min.dropna()
            jit = rng.uniform(-0.13, 0.13, len(g))
            ax.scatter(x0 + dx + jit, g, s=st['dot'], color=c, alpha=0.55, linewidth=0, zorder=2)
            med = g.median()
            ax.plot([x0 + dx - 0.15, x0 + dx + 0.15], [med, med], color=INK, lw=st['lw'], zorder=3,
                    solid_capstyle='butt')
            below = int((g < 1.0).sum())
            ax.annotate(f'{below} of {len(g)}\nbelow 1', (x0 + dx, 0.47), ha='center', va='bottom',
                        color=INK2, fontsize=st['font'] * 0.72)
            tab.append({'lam_t': lt, 'speed_kmh': sp, 'runs': len(g), 'median_margin': round(med, 3),
                        'min_margin': g.min(), 'below_1': below, 'below_m_lethal': int((g < 1.5 - 0.5 * lt).sum())})
        ml = 1.5 - 0.5 * lt
        if ml > 1.0:
            ax.plot([x0 - 0.42, x0 + 0.42], [ml, ml], color=MUTED, lw=st['lw'] * 0.7, zorder=1)
    ax.axhline(1.0, color=RED, lw=st['lw'] * 0.8, zorder=1)
    ax.annotate('m = 1: slide or tip starts', (-0.53, 1.0), xytext=(0, -3), textcoords='offset points',
                ha='left', va='top', color=INK, fontsize=st['font'] * 0.75)
    ax.set_xticks(list(xs.values()))
    ax.set_xticklabels([f'λ$_t$ = {k:g}\nm$_{{lethal}}$ = {1.5 - 0.5 * k:g}' for k in xs])
    ax.set_xlim(-0.55, 2.65)
    ax.set_ylim(0.45, 3.0)
    ax.set_ylabel('smallest tilt margin m of the run')
    ax.grid(axis='x', visible=False)
    ax.legend([plt.Line2D([], [], marker='o', ls='', color=c, ms=st['ms']) for c in (BLUE, ORANGE)] +
              [plt.Line2D([], [], color=INK, lw=st['lw']), plt.Line2D([], [], color=MUTED, lw=st['lw'] * 0.7)],
              ['10 km/h', '20 km/h', 'median', 'm$_{lethal}$ of the setting'],
              loc='lower left', bbox_to_anchor=(0, 1.0), ncol=4, borderaxespad=0.3)
    save(fig, 'fig04_tilt_margin', st, mode, pd.DataFrame(tab))


# ---------------------------------------------------------------- 5. steps of lambda on the small maps
def fig_rho_lambda(a, st, mode):
    d = a[(a.sweep == 'final_small_lambda')].copy()
    base = d[d.lam == 0][['route', 'mu', 'driven_m', 'goal']].rename(columns={'driven_m': 'len0', 'goal': 'goal0'})
    d = d.merge(base, on=['route', 'mu'])
    d['dlen'] = 100 * (d.driven_m / d.len0 - 1)
    ok = d[d.goal & d.goal0]
    h = {'report': 2.3, 'slides': 4.6}[mode]
    fig, axs = plt.subplots(1, 3, figsize=(st['width'], h))
    panels = [('dlen', 'path length against λ 0', '%', 'mean'),
              ('risk_exposure_m', 'ρ exposure ∫φ(ρ) ds [m]', '', 'mean'),
              ('min_rho_heading', 'smallest ρ on the path', '', 'median')]
    tab = ok.groupby('lam').agg(runs=('goal', 'size'), dlen_mean=('dlen', 'mean'),
                                rho_exposure_mean=('risk_exposure_m', 'mean'),
                                min_rho_median=('min_rho_heading', 'median')).round(3).reset_index()
    for ax, (col, title, unit, agg) in zip(axs, panels):
        for _, g in ok.groupby(['route', 'mu']):
            g = g.sort_values('lam')
            ax.plot(g.lam, g[col], color=GRAY_DARK, lw=st['lw'] * 0.5, alpha=0.9, zorder=1)
        m = ok.groupby('lam')[col].agg(agg)
        ax.plot(m.index, m.values, color=AQUA, lw=st['lw'], marker='o', ms=st['ms'], zorder=3,
                markeredgecolor=SURF, markeredgewidth=0.8)
        ax.set_title(title, fontsize=st['font'] * 0.95)
        ax.set_xticks([0, 0.25, 0.5, 0.75, 1])
        ax.set_xticklabels(['0', '.25', '.5', '.75', '1'])
        ax.set_xlabel('ρ risk λ')
        if unit == '%':
            ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(100, decimals=0))
            ax.axhline(0, color=AXIS, lw=0.8, zorder=0)
        elif unit:
            ax.set_ylabel(unit)
        ax.grid(axis='x', visible=False)
    axs[2].axhline(1.0, color=RED, lw=st['lw'] * 0.8)
    axs[2].annotate('ρ = 1: not passable', (1.0, 1.0), xytext=(0, 3), textcoords='offset points', ha='right',
                    va='bottom', fontsize=st['font'] * 0.75, color=INK)
    axs[2].axhline(1.5, color=MUTED, lw=st['lw'] * 0.6)
    axs[2].annotate('τ$_{safe}$ 1.5', (1.0, 1.5), xytext=(0, 3), textcoords='offset points', ha='right',
                    va='bottom', fontsize=st['font'] * 0.75, color=INK2)
    axs[2].set_ylim(0.9, max(2.2, ok.min_rho_heading.max() + 0.05))
    axs[0].legend([plt.Line2D([], [], color=AQUA, lw=st['lw'], marker='o', ms=st['ms']),
                   plt.Line2D([], [], color=GRAY_DARK, lw=st['lw'] * 0.5)],
                  ['mean (right panel: median)', 'one route and μ'], loc='lower left', bbox_to_anchor=(0, 1.12),
                  ncol=2, borderaxespad=0.3)
    fig.subplots_adjust(wspace=0.38)
    save(fig, 'fig05_rho_lambda_steps', st, mode, tab)


# ---------------------------------------------------------------- 6. lambda 0 against 1 on each map
def fig_rho_maps(a, st, mode):
    L = a[a.step_mode == 'lockstep']
    rows = [('final_small_fixed', 'Small maps', 'wide ρ band: 1.8–10.8 % of the map'),
            ('final_e1_fixed', 'env1km', 'wide ρ band: 0.26 % of the map'),
            ('final_l7_fixed', 'Level7', 'wide ρ band: 0.03 % of the map')]
    h = {'report': 2.0, 'slides': 4.0}[mode]
    fig, ax = plt.subplots(figsize=(st['width'], h))
    rng = np.random.default_rng(2)
    tab = []
    for i, (s, m, band) in enumerate(rows):
        y = len(rows) - 1 - i
        p = pairs(L[L.sweep == s], 'lam', 0.0, 1.0)
        p = p[p.goal_lo & p.goal_hi]
        dl = 100 * (p.driven_m_hi / p.driven_m_lo - 1)
        ax.scatter(dl.clip(-60, 30), y + rng.uniform(-0.17, 0.17, len(dl)), s=st['dot'] * 2, color=MAP_COLOR[m],
                   alpha=0.6, linewidth=0, zorder=2)
        med = dl.median()
        ax.plot([med, med], [y - 0.28, y + 0.28], color=INK, lw=st['lw'], zorder=3)
        ax.annotate(f'median {med:+.1f} %'.replace('+0.0', '0.0').replace('-', '−'), (med, y + 0.28), xytext=(0, 2), textcoords='offset points',
                    ha='center', va='bottom', fontsize=st['font'] * 0.75, color=INK)
        ax.annotate(band, (32, y), xytext=(4, 0), textcoords='offset points', ha='left', va='center',
                    fontsize=st['font'] * 0.8, color=INK2, annotation_clip=False)
        tab.append({'sweep': s, 'map': m, 'pairs_both_goal': len(p), 'median_len_change_pct': round(med, 2),
                    'mean_len_change_pct': round(dl.mean(), 2), 'band': band})
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([f'{r[1]}  ({t["pairs_both_goal"]} pairs)' for r, t in zip(rows[::-1], tab[::-1])])
    ax.axvline(0, color=AXIS, lw=0.8, zorder=0)
    ax.set_xlim(-62, 32)
    ax.set_ylim(-0.5, len(rows) - 0.3)
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(100, decimals=0))
    ax.set_xlabel('path length of λ 1 against λ 0 (pairs where both reach the goal)')
    ax.grid(axis='y', visible=False)
    ax.spines['left'].set_visible(False)
    save(fig, 'fig06_rho_by_map', st, mode, pd.DataFrame(tab))


# ---------------------------------------------------------------- 7. speed
def fig_speed(a, st, mode):
    L = a[a.step_mode == 'lockstep']
    sp = L[(L.map == 'env1km') & L.sweep.isin(['final_e1_fixed', 'final_e1_speed']) & (L.mu > 0.4)
           & (L.lam == 1) & (L.lam_t == 1)]
    h = {'report': 2.5, 'slides': 4.8}[mode]
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(st['width'], h), gridspec_kw={'width_ratios': [1.5, 1]})
    speeds = [5, 10, 15, 20]
    tab = []
    for i, v in enumerate(speeds):
        g = sp[sp.speed_kmh == v]
        c = g.outcome.value_counts()
        bottom = 0
        for o in OUTCOMES:
            k = int(c.get(o, 0))
            if k:
                ax.bar(i, k, bottom=bottom, width=0.62, color=OUT_COLOR[o], edgecolor=SURF, linewidth=st['gap'])
                if k >= 2:
                    ax.text(i, bottom + k / 2, str(k), ha='center', va='center', color=OUT_TEXT[OUT_COLOR[o]],
                            fontsize=st['font'] * 0.8)
                bottom += k
        tab.append({'panel': 'a', 'speed_kmh': v, 'runs': len(g), **{o: int(c.get(o, 0)) for o in OUTCOMES}})
    ax.set_xticks(range(len(speeds)))
    ax.set_xticklabels([f'{v} km/h' for v in speeds])
    ax.set_ylabel('runs (of 20)')
    ax.set_yticks([0, 5, 10, 15, 20])
    ax.set_title('env1km, selected routes, μ 0.5 and 0.7', fontsize=st['font'] * 0.95)
    ax.grid(axis='x', visible=False)
    used = [o for o in OUTCOMES if o in set(sp.outcome)]
    ax.legend(patches([OUT_COLOR[o] for o in used]), [OUT_LABEL[o] for o in used], loc='upper left',
              bbox_to_anchor=(1.0, 1.0), handlelength=1.0, handleheight=1.0)
    # b: runs with a slide, roll or flip, all lock-step runs at 10 and 20 km/h
    for j, v in enumerate([10, 20]):
        g = L[L.speed_kmh == v]
        k = int(((g.slide_roll_m > 0) | (g.outcome == 'flipped')).sum())
        bx.bar(j, 100 * k / len(g), width=0.55, color=INK2)
        bx.annotate(f'{k} of {len(g)}', (j, 100 * k / len(g)), xytext=(0, 3), textcoords='offset points',
                    ha='center', va='bottom', fontsize=st['font'] * 0.8, color=INK)
        tab.append({'panel': 'b', 'speed_kmh': v, 'runs': len(g), 'slide_roll_or_flip': k})
    bx.set_xticks([0, 1])
    bx.set_xticklabels(['10 km/h', '20 km/h'])
    bx.set_xlim(-0.6, 1.6)
    bx.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(100, decimals=0))
    bx.set_ylim(0, 6)
    bx.set_title('slide, roll or flip (all lock-step runs)', fontsize=st['font'] * 0.95)
    bx.grid(axis='x', visible=False)
    fig.subplots_adjust(wspace=0.75 if mode == 'report' else 0.6)
    save(fig, 'fig07_speed', st, mode, pd.DataFrame(tab))


# ---------------------------------------------------------------- 8. the route decides on env1km
def fig_routes(a, st, mode):
    h = {'report': 2.9, 'slides': 5.4}[mode]
    fig, axs = plt.subplots(1, 2, figsize=(st['width'], h), gridspec_kw={'width_ratios': [1, 1.3]})
    tab = []
    for ax, (s, m) in zip(axs, [('final_e1_random', 'env1km'), ('final_l7_random', 'Level7')]):
        d = a[a.sweep == s].copy()
        d['cand'] = d[['mu', 'lam', 'lam_t', 'speed_kmh', 'window']].astype(str).agg('_'.join, axis=1)
        tot = d.goal.var(ddof=0)
        eta_r = d.groupby('route').goal.transform('mean').var(ddof=0) / tot
        eta_c = d.groupby('cand').goal.transform('mean').var(ddof=0) / tot
        mat = d.pivot_table(index='route', columns='cand', values='goal', aggfunc='first').astype(float)
        mat = mat.loc[mat.mean(axis=1).sort_values(ascending=False).index, mat.mean(axis=0).sort_values(ascending=False).index]
        cmap = matplotlib.colors.ListedColormap([GRAY_LIGHT, BLUE])
        ax.grid(False)
        ax.pcolormesh(mat.values, cmap=cmap, vmin=0, vmax=1, edgecolors=SURF, linewidth=st['gap'] * 0.6)
        ax.invert_yaxis()
        ax.set_yticks(np.arange(len(mat)) + 0.5)
        ax.set_yticklabels([r.replace('env1km_full_', '').replace('level7_full_', '') for r in mat.index],
                           fontsize=st['font'] * 0.7)
        ax.set_xticks([])
        ax.set_xlabel(f'{mat.shape[1]} candidate settings (sorted)')
        ax.set_title(f'{m}, random routes', fontsize=st['font'] * 0.95, pad=st['font'] * 1.9)
        ax.annotate(f'explained variance: route {100 * eta_r:.0f} %, settings {100 * eta_c:.0f} %',
                    (0, 1), xycoords='axes fraction', xytext=(0, 4), textcoords='offset points', ha='left',
                    va='bottom', color=INK2, fontsize=st['font'] * 0.75)
        for sp in ax.spines.values():
            sp.set_visible(False)
        tab.append({'sweep': s, 'routes': mat.shape[0], 'candidates': mat.shape[1], 'eta2_route': round(eta_r, 3),
                    'eta2_settings': round(eta_c, 3), 'route_goal_min': round(mat.mean(axis=1).min(), 3),
                    'route_goal_max': round(mat.mean(axis=1).max(), 3),
                    'settings_goal_min': round(mat.mean(axis=0).min(), 3), 'settings_goal_max': round(mat.mean(axis=0).max(), 3)})
    axs[1].legend(patches([BLUE, GRAY_LIGHT]), ['goal', 'no goal'], loc='upper right', bbox_to_anchor=(1.0, -0.06),
                  ncol=2, handlelength=1.0, handleheight=1.0, borderaxespad=0.3)
    fig.subplots_adjust(wspace=0.3)
    save(fig, 'fig08_route_vs_settings', st, mode, pd.DataFrame(tab))


# ---------------------------------------------------------------- 9. planning time and real time
def fig_plan_time(a, st, mode):
    L = a[a.step_mode == 'lockstep']
    h = {'report': 2.6, 'slides': 5.0}[mode]
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(st['width'], h), gridspec_kw={'width_ratios': [1.35, 1]})
    tab = []
    for m in ['Level7', 'Small maps', 'env1km']:
        v = np.sort(L[L.map == m].plan_time_p95_s.dropna().values)
        y = np.arange(1, len(v) + 1) / len(v)
        ax.step(v, y, where='post', color=MAP_COLOR[m], lw=st['lw'])
        med = np.median(v)
        q, side = {'Level7': (0.45, 'right'), 'Small maps': (0.85, 'right'), 'env1km': (0.3, 'left')}[m]
        ax.annotate(m, (np.quantile(v, q), q), xytext=(-5 if side == 'right' else 5, 0), textcoords='offset points',
                    ha=side, va='center', color=INK, fontsize=st['font'] * 0.8)
        tab.append({'panel': 'a', 'map': m, 'runs': len(v), 'median_p95_s': round(med, 4),
                    'share_le_50ms': round((v <= 0.05).mean(), 3), 'share_le_100ms': round((v <= 0.1).mean(), 3)})
    ax.set_xscale('log')
    ax.axvline(0.05, color=INK2, lw=st['lw'] * 0.6)
    ax.annotate('50 ms (20 Hz)', (0.05, 0.0), xytext=(3, 2), textcoords='offset points', ha='left', va='bottom',
                fontsize=st['font'] * 0.75, color=INK2)
    ax.set_xlim(0.01, 30)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda x, _: f'{x:g} s'))
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.set_xlabel('p95 of the planning time of a run')
    ax.set_ylabel('share of runs (cumulative)')
    ax.set_title('planning time, lock-step runs', fontsize=st['font'] * 0.95)
    # b: real time against lock-step, the same 40 points per map
    rt = a[a.step_mode == 'realtime']
    groups = []
    for m in ['Level7', 'env1km']:
        p = rt[rt.map == m].merge(L[(L.map == m) & L.sweep.str.endswith('_fixed')],
                                  on=['route', 'mu', 'lam', 'lam_t', 'speed_kmh', 'window'], suffixes=('_rt', '_ls'))
        groups += [(f'{m}\ngoal', int(p.goal_ls.sum()), int(p.goal_rt.sum())),
                   (f'{m}\nflipped', int((p.outcome_ls == 'flipped').sum()), int((p.outcome_rt == 'flipped').sum()))]
        tab.append({'panel': 'b', 'map': m, 'points': len(p), 'goal_lockstep': int(p.goal_ls.sum()),
                    'goal_realtime': int(p.goal_rt.sum()), 'flipped_lockstep': int((p.outcome_ls == 'flipped').sum()),
                    'flipped_realtime': int((p.outcome_rt == 'flipped').sum())})
    w = 0.36
    for i, (lab, ls, rv) in enumerate(groups):
        for dx, val, c in [(-w / 2, ls, GRAY_DARK), (w / 2, rv, INK2)]:
            bx.bar(i + dx, val, width=w, color=c, edgecolor=SURF, linewidth=st['gap'])
            bx.annotate(str(val), (i + dx, val), xytext=(0, 2), textcoords='offset points', ha='center',
                        va='bottom', fontsize=st['font'] * 0.75, color=INK)
    bx.set_xticks(range(len(groups)))
    bx.set_xticklabels([g[0] for g in groups], fontsize=st['font'] * 0.75)
    bx.set_ylabel('runs (of 40)')
    bx.set_ylim(0, 44)
    bx.grid(axis='x', visible=False)
    bx.set_title('real time against lock-step', fontsize=st['font'] * 0.95)
    bx.legend(patches([GRAY_DARK, INK2]), ['lock-step', 'real time'], loc='upper right', handlelength=1.0,
              handleheight=1.0)
    fig.subplots_adjust(wspace=0.32)
    save(fig, 'fig09_plan_time_realtime', st, mode, pd.DataFrame(tab))


# ---------------------------------------------------------------- 10. search budget
def fig_budget(a, st, mode):
    L = a[a.step_mode == 'lockstep']
    b = a[a.sweep == 'final_e1_budget']
    routes = b.route.unique()
    b5 = L[L.route.isin(routes) & (L.mu == 0.5) & (L.lam == 1) & (L.lam_t == 1) & (L.speed_kmh == 10)
           & (L.window == 30) & L.sweep.isin(['final_e1_fixed', 'final_e1_tilt_rand'])]
    bb = pd.concat([b5, b])
    h = {'report': 2.3, 'slides': 4.6}[mode]
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(st['width'], h))
    exps = [5000, 10000, 20000]
    tab = []
    outs = ['goal', 'limit', 'no_progress', 'interrupted']
    colors = {'goal': BLUE, 'limit': AQUA, 'no_progress': ORANGE, 'interrupted': GRAY_DARK}
    for i, e in enumerate(exps):
        g = bb[bb.expansions == e]
        c = g.outcome.value_counts()
        bottom = 0
        for o in outs:
            k = int(c.get(o, 0))
            if k:
                ax.bar(i, k, bottom=bottom, width=0.6, color=colors[o], edgecolor=SURF, linewidth=st['gap'])
                ax.text(i, bottom + k / 2, str(k), ha='center', va='center',
                        color=INK if o in ('limit', 'interrupted') else '#ffffff', fontsize=st['font'] * 0.8)
                bottom += k
        tab.append({'expansions': e, 'runs': len(g), **{o: int(c.get(o, 0)) for o in outs},
                    'p95_median_s_limit_routes': None})
    ax.set_xticks(range(3))
    ax.set_xticklabels([f'{e:,}' for e in exps])
    ax.set_xlabel('search budget (expansions)')
    ax.set_ylabel('runs (of 12 routes)')
    ax.grid(axis='x', visible=False)
    ax.legend(patches([colors[o] for o in outs]), [OUT_LABEL[o] for o in outs], loc='lower left',
              bbox_to_anchor=(0, 1.0), ncol=2, handlelength=1.0, handleheight=1.0, borderaxespad=0.3)
    # b: p95 planning time of the runs that ended at the search limit or at the wall-time limit of the sweep
    g = bb[bb.outcome.isin(['limit', 'interrupted'])]
    rng = np.random.default_rng(3)
    for o in ['limit', 'interrupted']:
        gg = g[g.outcome == o]
        bx.scatter([exps.index(int(e)) + rng.uniform(-0.12, 0.12) for e in gg.expansions], gg.plan_time_p95_s,
                   s=st['ms'] ** 2, color=colors[o], edgecolor=SURF, linewidth=0.8, zorder=3)
    med = g.groupby('expansions').plan_time_p95_s.median()
    for e, v in med.items():
        i = exps.index(int(e))
        bx.plot([i - 0.25, i + 0.25], [v, v], color=INK, lw=st['lw'], zorder=4)
        tab[i]['p95_median_s_limit_routes'] = round(float(v), 2)
    bx.set_xticks(range(3))
    bx.set_xticklabels([f'{e:,}' for e in exps])
    bx.set_xlim(-0.5, 2.5)
    bx.set_ylim(0, None)
    bx.set_xlabel('search budget (expansions)')
    bx.set_ylabel('p95 planning time [s]')
    bx.set_title('runs without a result', fontsize=st['font'] * 0.95)
    bx.grid(axis='x', visible=False)
    bx.legend([plt.Line2D([], [], marker='o', ls='', color=colors[o], ms=st['ms']) for o in ['limit', 'interrupted']] +
              [plt.Line2D([], [], color=INK, lw=st['lw'])], ['search limit', 'interrupted', 'median'], loc='upper left')
    fig.subplots_adjust(wspace=0.35)
    save(fig, 'fig10_budget', st, mode, pd.DataFrame(tab))


# ---------------------------------------------------------------- 11. two example routes, lambda_t 0 against 1
EXAMPLES = [  # (panel title, sweep, cache dataset, mu, run of lambda_t 0, run of lambda_t 1)
    ('Level7, rstilts_mu0p3_7, μ 0.3, 20 km/h', 'final_l7_fixed', 'level7_full', 0.3,
     'desktop_rstilts_mu0p3_7_mu0p3_lam0_tlam0_v20_w30', 'desktop_rstilts_mu0p3_7_mu0p3_lam0_tlam1_v20_w30'),
    ('env1km, rsbothh_mu0p5_10, μ 0.5, 10 km/h', 'final_e1_fixed', 'env1km_full', 0.5,
     'desktop_rsbothh_mu0p5_10_mu0p5_lam0_tlam0_v10_w30', 'desktop_rsbothh_mu0p5_10_mu0p5_lam0_tlam1_v10_w30'),
]
SLOPE_BANDS = ['#f4f3ef', '#d6d4cc', '#8f8d86']  # m >= 1.5, 1 <= m < 1.5, m < 1 (ordinal gray)


def _xy(sweep, run):
    r = np.load(OUT.parents[2] / 'results' / 'sweeps' / sweep / 'runs' / run / 'run.npz')
    c = [str(x) for x in r['columns']]
    t = r['ticks']
    return t[:, c.index('x')], t[:, c.index('y')]


def fig_paths(a, st, mode):
    """Background: slide margin at rest, m = mu / tan(slope), from the slope layer of the tilt check
    (cache/tilt/<dataset>_r1, gradients zx, zy; cell (row, col) at (col * 0.1, row * 0.1) m, as MapSource.crop).
    The tilt check of the planner also uses the speed, the curvature and the tip limits; at rest and at these
    friction values, slide is the limit (docs/planner.md)."""
    h = {'report': 3.6, 'slides': 6.0}[mode]
    fig, axs = plt.subplots(1, 2, figsize=(st['width'], h))
    tab = []
    cmap = matplotlib.colors.ListedColormap(SLOPE_BANDS[::-1])
    for ax, (title, sweep, ds, mu, r0, r1) in zip(axs, EXAMPLES):
        p0, p1 = _xy(sweep, r0), _xy(sweep, r1)
        xs, ys = np.concatenate([p0[0], p1[0]]), np.concatenate([p0[1], p1[1]])
        pad = 25.0
        x0, x1, y0, y1 = xs.min() - pad, xs.max() + pad, ys.min() - pad, ys.max() + pad
        span = max(x1 - x0, y1 - y0)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        x0, x1, y0, y1 = cx - span / 2, cx + span / 2, cy - span / 2, cy + span / 2
        cell = 0.1
        c0, c1, rw0, rw1 = int(x0 / cell), int(x1 / cell), int(y0 / cell), int(y1 / cell)
        zx = np.load(OUT.parents[2] / 'cache' / 'tilt' / f'{ds}_r1' / 'zx.npy', mmap_mode='r')
        zy = np.load(OUT.parents[2] / 'cache' / 'tilt' / f'{ds}_r1' / 'zy.npy', mmap_mode='r')
        g = np.hypot(np.asarray(zx[rw0:rw1, c0:c1]), np.asarray(zy[rw0:rw1, c0:c1]))
        m = mu / np.maximum(g, 1e-6)
        band = np.digitize(m, [1.0, 1.5])  # 0: m < 1, 1: 1..1.5, 2: >= 1.5
        ax.imshow(band, origin='lower', extent=(c0 * cell, c1 * cell, rw0 * cell, rw1 * cell), cmap=cmap,
                  vmin=-0.5, vmax=2.5, interpolation='nearest')
        rows = a[(a.sweep == sweep) & a.name.isin([r0, r1])].set_index('name')
        for (px, py), run, c, lab in [(p0, r0, ORANGE, 'λ$_t$ 0'), (p1, r1, BLUE, 'λ$_t$ 1')]:
            row = rows.loc[run]
            ax.plot(px, py, color=SURF, lw=st['lw'] * 2.6, solid_capstyle='round', zorder=2)
            ax.plot(px, py, color=c, lw=st['lw'] * 1.4, solid_capstyle='round', zorder=3,
                    label=f'{lab}: {OUT_LABEL[row.outcome]}, {row.driven_m:.0f} m')
            ax.plot(px[-1], py[-1], marker='o', ms=st['ms'] * 1.1, color=c, markeredgecolor=SURF, zorder=4)
            tab.append({'panel': title, 'run': run, 'outcome': row.outcome, 'driven_m': row.driven_m,
                        'tilt_margin_min': row.tilt_margin_min, 'tilt_exposure_m': row.tilt_exposure_m})
        ax.plot(p1[0][0], p1[1][0], marker='s', ms=st['ms'] * 1.3, color=INK, zorder=5)
        ax.annotate('start', (p1[0][0], p1[1][0]), xytext=(6, 4), textcoords='offset points', fontsize=st['font'] * 0.8)
        sc = pd.read_csv(OUT.parents[2] / 'results' / 'sweeps' / sweep / 'results.csv').set_index('name')
        gd = sc.loc[r1, 'final_goal_distance_m']
        ax.plot(p1[0][-1], p1[1][-1], marker='*', ms=st['ms'] * 2.2, color=INK, zorder=5)
        ax.annotate('goal', (p1[0][-1], p1[1][-1]), xytext=(6, -10), textcoords='offset points',
                    fontsize=st['font'] * 0.8)
        ax.set_xlim(x0, x1)
        ax.set_ylim(y0, y1)
        ax.set_aspect('equal')
        ax.grid(False)
        ax.set_title(title, fontsize=st['font'] * 0.9)
        ax.set_xlabel('x [m]')
        ax.set_ylabel('y [m]')
        ax.legend(loc='upper left', bbox_to_anchor=(0, -0.13), handlelength=1.4, borderaxespad=0.2)
    fig.legend(patches(SLOPE_BANDS), ['m ≥ 1.5: open with λ$_t$ 0 and 1', '1 ≤ m < 1.5: open with λ$_t$ 1 only',
                                      'm < 1: slides at rest'],
               loc='lower center', bbox_to_anchor=(0.5, 0.9), ncol=3, handlelength=1.0, handleheight=1.0,
               title='slide margin at rest, m = μ / tan(slope)', title_fontsize=st['font'] * 0.85)
    fig.subplots_adjust(wspace=0.3)
    save(fig, 'fig11_example_paths', st, mode, pd.DataFrame(tab))


FIGS = [fig_outcomes, fig_main_effects, fig_tilt_pairs, fig_tilt_margin, fig_rho_lambda, fig_rho_maps,
        fig_speed, fig_routes, fig_plan_time, fig_budget, fig_paths]

if __name__ == '__main__':
    only = sys.argv[1:]
    a = load_all()
    for mode, st in STYLES.items():
        setup(st)
        for f in FIGS:
            if not only or any(o in f.__name__ for o in only):
                f(a, st, mode)
    print('written', OUT)
