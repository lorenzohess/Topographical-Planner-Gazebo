"""Map figures of the final sweeps for the report and the presentation (2026-12-04).

    python3 results/report_2026-12-04/scripts/maps.py

fig12_maps        Level7 and env1km: shaded relief, the driven paths of all lock-step runs, start and goal
                  of each route.
fig13_small_maps  The small maps, the same, cropped to the routes.
fig14_gazebo_views  Frames of the recordings (chase camera in Gazebo), cropped; also each frame alone in
                  figures/screenshots/gazebo_<name>.jpg (1100 x 620 px).
fig12_maps_clean, fig13_small_maps_clean  The same maps without the routes. The small maps show the full map.
figures/slides/maps/map_<name>.png  One map per file, without the routes, for the slides.

    python3 results/report_2026-12-04/scripts/maps.py clean each   (only the figures without the routes)

Relief: hillshade of heightmap.npy (light from the northwest), tinted by the elevation with one hue.
Grid: cell (row, col) at (col * 0.1, row * 0.1) m, as the loop reads it (docs/data.md, "Grid layout").
Paths: the x, y columns of run.npz of each run (each 5th tick).
"""
import re
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LightSource, LinearSegmentedColormap

sys.path.insert(0, str(Path(__file__).parent))
from data import load_all  # noqa: E402
from figures import STYLES, setup, save, OUT, INK, INK2, SURF, MAP_COLOR  # noqa: E402

ROOT = OUT.parents[2]
CELL = 0.1
# Sequential tint, one hue (sand), low = light, high = dark. The hillshade gives the form.
TINT = LinearSegmentedColormap.from_list('sand', ['#f7f4ec', '#ebe3d0', '#cdbd9b'])
SCEN_DIRS = [ROOT / 'vendor/basic-simulation-planner/config/scenarios', ROOT / 'level7_crops_2026-11-12/scenarios',
             *sorted((ROOT / 'maps').glob('*/scenarios'))]
TERR_DIRS = [ROOT / 'vendor/terrain', ROOT / 'level7_crops_2026-11-12/terrain', *sorted((ROOT / 'maps').glob('*/terrain'))]
SMALL_TITLE = {
    'show_iso_0001': 'iso 0001', 'show_ridge_0001': 'ridge 0001', 'show_ridge_0002': 'ridge 0002',
    'show_ridge_0003': 'ridge 0003', 'show_ridge_0005': 'ridge 0005', 'show_stripe_0001': 'stripe 0001',
    'show_stripe_0002': 'stripe 0002', 'ssw_terrain_0027': 'terrain 0027',
}


def scenario(name):
    """Dataset, start (x, y) and goal (x, y) of a scenario file (the simple lines only)."""
    p = next(d / f'{name}.toml' for d in SCEN_DIRS if (d / f'{name}.toml').exists())
    sec, out = None, {}
    for line in p.read_text().splitlines():
        line = line.split('#')[0].strip()
        m = re.match(r'\[(\w+)\]', line)
        if m:
            sec = m.group(1)
        elif '=' in line:
            k, v = [x.strip().strip('"') for x in line.split('=', 1)]
            out[f'{sec}.{k}'] = v
    return (out['map.dataset'], (float(out['start.x_m']), float(out['start.y_m'])),
            (float(out['goal.x_m']), float(out['goal.y_m'])))


def heightmap(ds):
    d = next(d / ds for d in TERR_DIRS if (d / ds / 'heightmap.npy').exists())
    return np.load(d / 'heightmap.npy', mmap_mode='r')


def relief(z, cell, exag=None):
    """RGB image: tint by elevation (1st to 99th percentile) times the hillshade. z: rows = y (up).
    exag None: the vertical exaggeration that sets the 95th percentile of the slope to 0.5 (in 1 to 20)."""
    if exag is None:
        gy, gx = np.gradient(z, cell)
        exag = float(np.clip(0.5 / max(np.nanpercentile(np.hypot(gx, gy), 95), 1e-6), 1, 20))
    hs = LightSource(azdeg=315, altdeg=40).hillshade(z[::-1], vert_exag=exag, dx=cell, dy=cell)[::-1]
    lo, hi = np.nanpercentile(z, [1, 99])
    rgb = TINT(np.clip((z - lo) / max(hi - lo, 1e-6), 0, 1))[..., :3]
    return np.clip(rgb * (0.42 + 0.58 * hs[..., None]), 0, 1), lo, hi


def routes(a):
    """One row per (map, scenario): dataset, start, goal, runs, goal rate."""
    rows = []
    for (mp, sc), d in a.groupby(['map', 'scenario']):
        ds, s, g = scenario(sc)
        rows.append({'map': mp, 'scenario': sc, 'kind': d.kind.iloc[0], 'dataset': ds,
                     'start_x': s[0], 'start_y': s[1], 'goal_x': g[0], 'goal_y': g[1],
                     'straight_m': round(float(np.hypot(g[0] - s[0], g[1] - s[1])), 1),
                     'runs': len(d), 'goal_rate': round(float(d.goal.mean()), 3)})
    return pd.DataFrame(rows)


def paths(a):
    out = {}
    for r in a.itertuples():
        z = np.load(ROOT / 'results' / 'sweeps' / r.sweep / 'runs' / r.name / 'run.npz')
        c = [str(x) for x in z['columns']]
        t = z['ticks']
        out[r.Index] = np.c_[t[::5, c.index('x')], t[::5, c.index('y')]]
    return out


def draw_paths(ax, d, pth, color, st, alpha):
    for i in d.index:                                   # white casing under all paths, then the color
        ax.plot(pth[i][:, 0], pth[i][:, 1], color=SURF, lw=st['lw'] * 1.2, alpha=0.5, solid_capstyle='round', zorder=2)
    for i in d.index:
        ax.plot(pth[i][:, 0], pth[i][:, 1], color=color, lw=st['lw'] * 0.45, alpha=alpha, solid_capstyle='round',
                zorder=3)


def draw_ends(ax, r, st, scale=1.0):
    ax.plot(r.start_x, r.start_y, 'o', ms=st['ms'] * 0.9 * scale, mfc=SURF, mec=INK, mew=st['lw'] * 0.6, zorder=5)
    ax.plot(r.goal_x, r.goal_y, 's', ms=st['ms'] * 0.85 * scale, mfc=INK, mec=SURF, mew=st['lw'] * 0.4, zorder=5)


def end_legend(st, color, n):
    return ([plt.Line2D([], [], color=color, lw=st['lw']),
             plt.Line2D([], [], marker='o', ls='', ms=st['ms'] * 0.9, mfc=SURF, mec=INK, mew=st['lw'] * 0.6),
             plt.Line2D([], [], marker='s', ls='', ms=st['ms'] * 0.85, mfc=INK, mec=SURF)],
            [f'driven paths ({n} runs)', 'start', 'goal'])


# ---------------------------------------------------------------- 12. Level7 and env1km
LARGE = [('Level7', 'level7_full'), ('env1km', 'env1km_full')]


def fig_maps(a, rt, pth, st, mode):
    h = {'report': 3.9, 'slides': 6.9}[mode]
    fig, axs = plt.subplots(1, 2, figsize=(st['width'], h))
    tab = []
    for ax, (mp, ds) in zip(axs, LARGE):
        z = heightmap(ds)
        s = 4 if mode == 'report' else 5
        zs = np.asarray(z[::s, ::s], dtype=np.float64)
        img, lo, hi = relief(zs, CELL * s, exag=2.0)
        ny, nx = z.shape
        ax.imshow(img, origin='lower', extent=(0, nx * CELL, 0, ny * CELL), interpolation='bilinear', zorder=1)
        d = a[a.map == mp]
        draw_paths(ax, d, pth, MAP_COLOR[mp], st, alpha=0.35)
        r = rt[rt.map == mp]
        for row in r.itertuples():
            draw_ends(ax, row, st)
        nsel = (r.kind == 'selected').sum()
        ax.set_title(f'{mp}\n\n', loc='left')
        ax.text(0, 1.012, f'{nx * CELL:.0f} m × {ny * CELL:.0f} m, relief {hi - lo:.0f} m\n'
                f'{len(r)} routes ({nsel} selected, {len(r) - nsel} random), {len(d)} runs',
                transform=ax.transAxes, fontsize=st['font'] * 0.8, color=INK2, va='bottom', linespacing=1.3)
        ax.set_xlim(0, nx * CELL)
        ax.set_ylim(0, ny * CELL)
        ax.set_aspect('equal')
        ax.grid(False)
        ax.set_xticks(np.arange(0, nx * CELL + 1, 200))
        ax.set_yticks(np.arange(0, ny * CELL + 1, 200))
        ax.set_xlabel('x [m]')
        for sp in ax.spines.values():
            sp.set_visible(False)
        tab.append({'map': mp, 'dataset': ds, 'size_x_m': nx * CELL, 'size_y_m': ny * CELL,
                    'elev_p1_m': round(lo, 1), 'elev_p99_m': round(hi, 1), 'routes': len(r),
                    'selected_routes': int(nsel), 'lockstep_runs': len(d)})
    axs[0].set_ylabel('y [m]')
    hd = [plt.Line2D([], [], color=MAP_COLOR[mp], lw=st['lw']) for mp, _ in LARGE] + end_legend(st, INK, 0)[0][1:]
    fig.legend(hd, ['driven path, Level7', 'driven path, env1km', 'start', 'goal'], loc='upper center',
               bbox_to_anchor=(0.5, 0.075), ncol=4, handlelength=1.4, columnspacing=1.6)
    fig.subplots_adjust(wspace=0.15)
    save(fig, 'fig12_maps', st, mode, pd.DataFrame(tab))


# ---------------------------------------------------------------- 13. small maps
def fig_small(a, rt, pth, st, mode):
    r = rt[rt.map == 'Small maps']
    dss = sorted(r.dataset.unique(), key=lambda x: list(SMALL_TITLE).index(x))
    ncol = 4
    nrow = int(np.ceil(len(dss) / ncol))
    h = {'report': 3.7, 'slides': 6.4}[mode]
    fig, axs = plt.subplots(nrow, ncol, figsize=(st['width'], h))
    d = a[a.map == 'Small maps']
    tab = []
    for ax, ds in zip(axs.flat, dss):
        rr = r[r.dataset == ds]
        dd = d[d.scenario.isin(rr.scenario)]
        xy = np.vstack([pth[i] for i in dd.index] + [rr[['start_x', 'start_y']].values, rr[['goal_x', 'goal_y']].values])
        pad = 12.0
        x0, x1 = xy[:, 0].min() - pad, xy[:, 0].max() + pad
        y0, y1 = xy[:, 1].min() - pad, xy[:, 1].max() + pad
        span = max(x1 - x0, y1 - y0)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        z = heightmap(ds)
        ny, nx = z.shape
        n = min(int(span / CELL), nx, ny)
        c0 = int(np.clip((cx - span / 2) / CELL, 0, nx - n))
        r0 = int(np.clip((cy - span / 2) / CELL, 0, ny - n))
        c1, r1 = c0 + n, r0 + n
        zc = np.asarray(z[r0:r1, c0:c1], dtype=np.float64)
        img, lo, hi = relief(zc, CELL)
        ax.imshow(img, origin='lower', extent=(c0 * CELL, c1 * CELL, r0 * CELL, r1 * CELL), interpolation='bilinear')
        draw_paths(ax, dd, pth, MAP_COLOR['Small maps'], st, alpha=0.5)
        for row in rr.itertuples():
            draw_ends(ax, row, st, scale=0.8)
        ax.set_xlim(c0 * CELL, c1 * CELL)
        ax.set_ylim(r0 * CELL, r1 * CELL)
        ax.set_aspect('equal')
        ax.grid(False)
        ax.set_xticks([])
        ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_visible(False)
        ax.set_title(SMALL_TITLE[ds], fontsize=st['font'] * 0.9, pad=st['font'] * 0.3)
        ext = (c1 - c0) * CELL
        ax.text(0.0, -0.03, f'{ext:.0f} m wide · relief {hi - lo:.1f} m', transform=ax.transAxes,
                fontsize=st['font'] * 0.72, color=INK2, va='top')
        tab.append({'dataset': ds, 'map_size_m': f'{nx * CELL:.0f} x {ny * CELL:.0f}', 'view_m': round(ext, 1),
                    'elev_p1_m': round(lo, 2), 'elev_p99_m': round(hi, 2), 'routes': len(rr), 'lockstep_runs': len(dd)})
    for ax in list(axs.flat)[len(dss):]:
        ax.set_visible(False)
    fig.subplots_adjust(left=0.01, right=0.99, wspace=0.08, hspace=0.32)
    fig.legend(*end_legend(st, MAP_COLOR['Small maps'], len(d)), loc='upper left', bbox_to_anchor=(0.01, 0.04),
               ncol=3, handlelength=1.2, columnspacing=1.6)
    save(fig, 'fig13_small_maps', st, mode, pd.DataFrame(tab))


# ---------------------------------------------------------------- 12 and 13 without the routes, one map per file
# The full extent of each map, with no paths, no start or goal, and no legend.
SLUG = {'level7_full': 'level7', 'env1km_full': 'env1km', **{k: v.replace(' ', '_') for k, v in SMALL_TITLE.items()}}


def map_image(ds, max_px, exag=None):
    """Relief of the full map, with the mean of blocks of s x s cells so that the long side has max_px blocks or
    less. The block mean does not alias fine patterns (a stride of s cells gives false stripes on terrain 0027)."""
    z = heightmap(ds)
    ny, nx = z.shape
    s = max(1, int(np.ceil(max(nx, ny) / max_px)))
    zb = np.asarray(z[:ny // s * s, :nx // s * s], dtype=np.float32)
    zb = zb.reshape(ny // s, s, nx // s, s).mean(axis=(1, 3), dtype=np.float64)
    img, lo, hi = relief(zb, CELL * s, exag)
    return img, nx * CELL, ny * CELL, lo, hi


def size_text(w, h, lo, hi):
    return f'{w:.0f} m × {h:.0f} m · relief {hi - lo:.1f} m' if hi - lo < 10 else \
        f'{w:.0f} m × {h:.0f} m · relief {hi - lo:.0f} m'


def tick_step(span):
    return next(s for s in (10, 20, 50, 100, 200, 500) if span / s <= 6)


def show_map(ax, img, w, h, ticks=True):
    ax.imshow(img, origin='lower', extent=(0, w, 0, h), interpolation='bilinear')
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.set_aspect('equal')
    ax.grid(False)
    if ticks:
        ax.set_xticks(np.arange(0, w + 1, tick_step(w)))
        ax.set_yticks(np.arange(0, h + 1, tick_step(h)))
    else:
        ax.set_xticks([])
        ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)


def fig_maps_clean(st, mode):
    h = {'report': 3.7, 'slides': 6.5}[mode]
    fig, axs = plt.subplots(1, 2, figsize=(st['width'], h))
    tab = []
    for ax, (mp, ds) in zip(axs, LARGE):
        img, w, hh, lo, hi = map_image(ds, 2500 if mode == 'report' else 2000, exag=2.0)
        show_map(ax, img, w, hh)
        ax.set_title(f'{mp}\n', loc='left')
        ax.text(0, 1.012, size_text(w, hh, lo, hi), transform=ax.transAxes, fontsize=st['font'] * 0.8, color=INK2,
                va='bottom')
        ax.set_xlabel('x [m]')
        tab.append({'map': mp, 'dataset': ds, 'size_x_m': w, 'size_y_m': hh, 'elev_p1_m': round(lo, 1),
                    'elev_p99_m': round(hi, 1)})
    axs[0].set_ylabel('y [m]')
    fig.subplots_adjust(wspace=0.15)
    save(fig, 'fig12_maps_clean', st, mode, pd.DataFrame(tab))


def fig_small_clean(st, mode):
    h = {'report': 4.0, 'slides': 7.0}[mode]
    fig, axs = plt.subplots(2, 4, figsize=(st['width'] * 0.88, h))
    tab = []
    for ax, (ds, title) in zip(axs.flat, SMALL_TITLE.items()):
        img, w, hh, lo, hi = map_image(ds, 1000 if mode == 'report' else 800)
        show_map(ax, img, w, hh, ticks=False)
        ax.set_title(title, fontsize=st['font'] * 0.9, pad=st['font'] * 0.3)
        ax.text(0.0, -0.03, size_text(w, hh, lo, hi), transform=ax.transAxes, fontsize=st['font'] * 0.72,
                color=INK2, va='top')
        tab.append({'dataset': ds, 'size_x_m': w, 'size_y_m': hh, 'elev_p1_m': round(lo, 2),
                    'elev_p99_m': round(hi, 2)})
    fig.subplots_adjust(left=0.01, right=0.99, wspace=0.08, hspace=0.3)
    save(fig, 'fig13_small_maps_clean', st, mode, pd.DataFrame(tab))


def fig_map_each(st, mode):
    """One file per map for the slides: figures/slides/maps/map_<name>.png."""
    if mode != 'slides':
        return
    names = {**dict((ds, mp) for mp, ds in LARGE), **SMALL_TITLE}
    for ds, title in names.items():
        img, w, hh, lo, hi = map_image(ds, 2000, exag=2.0 if ds in dict(LARGE).values() else None)
        fig, ax = plt.subplots(figsize=(8.0, 8.6))
        show_map(ax, img, w, hh)
        ax.set_title(f'{title}\n', loc='left')
        ax.text(0, 1.012, size_text(w, hh, lo, hi), transform=ax.transAxes, fontsize=st['font'] * 0.8, color=INK2,
                va='bottom')
        ax.set_xlabel('x [m]')
        ax.set_ylabel('y [m]')
        save(fig, f'maps/map_{SLUG[ds]}', st, mode)


# ---------------------------------------------------------------- 14. Gazebo views
# (file name, title, recording in results/recordings/, frame). The frames of frames/ have the title bar and the
# time burned in: the crop takes them off (1100 x 620 px of 1280 x 720).
SHOTS = [
    ('level7_rock_field', 'Level7: rock field', 'final_l7f_hard3_mu0p3_lam0_tlam1_v20_w20', 570),
    ('level7_boulders_hill', 'Level7: boulders, the hill', 'final_l7r_rand3_mu0p5_lam0_tlam1_v20_w30', 777),
    ('level7_slope_mu03', 'Level7: slope at μ 0.3', 'final_l7f_rstilts_mu0p3_7_mu0p3_lam0_tlam1_v20_w30', 452),
    ('env1km_passage', 'env1km: passage', 'final_e1f_rsbothh_mu0p5_10_mu0p5_lam0_tlam1_v10_w30', 482),
    ('env1km_valley', 'env1km: small valley', 'final_e1f_rsbothh_mu0p5_16_mu0p5_lam1_tlam1_v10_w20', 225),
    ('env1km_boulder_field', 'env1km: boulder field', 'final_e1tr_rand5_mu0p7_tlam1', 555),
    ('small_ridge_0005', 'ridge 0005: ρ rings', 'final_sml_show_ridge_0005_west_east_mu0p7_lam1', 427),
    ('small_stripe_0001', 'stripe 0001: ρ stripes', 'final_sml_show_stripe_0001_west_east_mu0p7_lam1', 259),
]
CROP = (90, 46, 1190, 666)
# Base colors of the terrain texture of the recording worlds (visual_world.py, write_mesh), before the hillshade.
TEXTURE = [((0.42, 0.62, 0.30), 'ρ ≥ 1.5: safe'), ((0.92, 0.45, 0.10), '0.9 ≤ ρ < 1.5: risk band (amber to yellow)'),
           ((0.80, 0.16, 0.12), 'ρ < 0.9: lethal'), ((0.70, 0.55, 0.83), 'tilt margin at rest 1 to 1.5'),
           ((0.45, 0.20, 0.62), 'tilt margin at rest < 1')]


def screenshots():
    from PIL import Image
    d = OUT / 'screenshots'
    d.mkdir(parents=True, exist_ok=True)
    ims, tab = [], []
    for name, title, rec, frame in SHOTS:
        src = ROOT / 'results' / 'recordings' / rec / 'frames' / f'{frame:06d}.jpg'
        if src.exists():
            im = Image.open(src).crop(CROP)
            im.save(d / f'gazebo_{name}.jpg', quality=93)
        else:                                   # frames/ are working files: use the saved crop
            im = Image.open(d / f'gazebo_{name}.jpg')
        ims.append(np.asarray(im))
        tab.append({'file': f'screenshots/gazebo_{name}.jpg', 'title': title, 'recording': rec, 'frame': frame,
                    'sim_time_s': round(frame / 25, 2)})
    return ims, pd.DataFrame(tab)


def fig_gazebo(a, rt, pth, st, mode, shots=None):
    ims, tab = shots or screenshots()
    ncol, h = {'report': (3, 4.9), 'slides': (4, 5.0)}[mode]
    nrow = int(np.ceil((len(ims) + (1 if mode == 'report' else 0)) / ncol))
    fig, axs = plt.subplots(nrow, ncol, figsize=(st['width'], h))
    for ax, im, (_, title, _, _) in zip(axs.flat, ims, SHOTS):
        ax.imshow(im)
        ax.set_title(title, fontsize=st['font'] * 0.85, pad=st['font'] * 0.3)
        ax.axis('off')
    hd = patches_rgb([c for c, _ in TEXTURE])
    lab = [t for _, t in TEXTURE]
    if mode == 'report':
        lx = axs.flat[len(ims)]
        lx.axis('off')
        lx.legend(hd, lab, loc='center left', bbox_to_anchor=(0.0, 0.5), handlelength=1.0, handleheight=1.0,
                  fontsize=st['font'] * 0.78, title='terrain color', title_fontsize=st['font'] * 0.85)
        for ax in list(axs.flat)[len(ims) + 1:]:
            ax.axis('off')
        fig.subplots_adjust(left=0.0, right=1.0, wspace=0.04, hspace=0.18)
    else:
        fig.subplots_adjust(left=0.0, right=1.0, wspace=0.03, hspace=0.16)
        fig.legend(hd, lab, loc='upper center', bbox_to_anchor=(0.5, 0.06), ncol=5, handlelength=1.0,
                   handleheight=1.0, columnspacing=1.0, fontsize=st['font'] * 0.7)
    save(fig, 'fig14_gazebo_views', st, mode, tab)


def patches_rgb(colors):
    return [matplotlib.patches.Patch(facecolor=c, edgecolor='none') for c in colors]


ROUTE_FIGS = (fig_maps, fig_small, fig_gazebo)
CLEAN_FIGS = (fig_maps_clean, fig_small_clean, fig_map_each)

if __name__ == '__main__':
    only = sys.argv[1:]
    figs = [f for f in ROUTE_FIGS + CLEAN_FIGS if not only or any(o in f.__name__ for o in only)]
    data = ()
    if any(f in ROUTE_FIGS for f in figs):     # the figures without routes do not need the runs
        a = load_all()
        a = a[a.step_mode == 'lockstep']
        rt = routes(a)
        pth = paths(a)
        rt.to_csv(OUT / 'data' / 'routes.csv', index=False)
        data = (a, rt, pth)
    for mode, st in STYLES.items():
        setup(st)
        for f in figs:
            f(*(data if f in ROUTE_FIGS else ()), st, mode)
    print('written', OUT)
