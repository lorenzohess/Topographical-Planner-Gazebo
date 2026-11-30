"""Search a map for routes where the risk setting changes the path: start-goal pairs whose best
route with lambda = 1 is clearly different from, and shorter than, the one with lambda = 0.

    python3 -m lattice_loop.route_search PACKAGE --kind rho|tilt|both [--mu 0.7] [--goals 25] [--starts 12]
        [--dist 120 350] [--top 8] [--seed 0] [--tag TAG] [--out DIR] [--write-scenarios]
        [--set KEY=VALUE ...] [--rank saving|band] [--min-band M] [--whole-map] [--dataset NAME]

PACKAGE is a map package (maps/<name>/). The search uses the area of the routes of routes.json plus
60 m; with --whole-map, or if the package has no routes.json, the whole map without an edge of 10 m. If
the package has no scenario of its dataset, the search writes scenarios/<dataset>_rsbase.toml.

kind rho: setting A is costfield.risk_lambda 0, setting B is risk_lambda 1 (tilt off).
kind tilt: tilt check on in both; A is tilt.risk_lambda 0, B is tilt.risk_lambda 1.
kind both: tilt check on in both; A is risk_lambda 0 and tilt.risk_lambda 0, B is both 1.
--set KEY=VALUE (more than one is possible) adds a key to both settings, for example
--set tilt.enabled=true --set tilt.risk_lambda=0.5 --set costfield.risk_weight=0.5 (the value is read
as JSON, else as text).

A coarse model of the planner, on blocks of 1 m (no headings, no turning radius):
  - cells of 0.2 m: worst rho over 2 x 2 PRMM cells; for kind tilt also the tilt margin at rest at
    the worst heading, m_s = min(mu, s / 2h) / tan(slope) (tilt.py), at the cell;
  - a cell is lethal below tau_lethal (or m_lethal) of the setting; a cell is free if it is at least
    `clearance` (0.6 m, about half the vehicle width) from every lethal cell;
  - a block is passable if half its cells are free; it costs 1 m x the mean over its free cells
    of (1 + w phi(rho)) (+ w r(m_s) for kind tilt), the edge cost of ssp and tilt.py;
  - the route of a setting is the steepest descent of its Dijkstra cost-to-go from the goal.
Pairs: goals and starts on blocks free in setting A with a free 3 x 3 neighbourhood, dist apart.
A pair is a candidate if both settings reach the goal, B's route is at least --min-saving shorter
than A's (default 3 %), the two routes are at least --min-apart apart somewhere (default 10 m), and B's
route has at least --min-risky metres on blocks with a risk cost (default 3 m), and at least
--min-band metres in the rho band (default 0 m). With --b-only, a pair that only B can drive is
also a candidate (A's length empty, saving 1). --endpoints b puts starts and goals on blocks free in
B (for maps where few blocks are free in A). --spread (default 20 m): two candidates have their starts
or their goals at least this far apart. The band metres of a route: the sum over its steps of
the step length x the part of the cells of the block with tau_min <= rho < tau_safe (the cells that
only a setting with lambda > 0 accepts) and at most `clearance` from a free cell (under the body). With --rank saving (default), the candidates are ranked by
the metres B saves, then by how far apart the routes are; with --rank band, by B's band metres.

Output (default results/route_search/<package>_<kind>_mu<mu>/): pairs.csv (every pair),
candidates.json (the top ones), routes.png (the top ones over the map), and with
--write-scenarios, PACKAGE/scenarios/<dataset>_rs<kind><tag>_mu<mu>_<n>.toml for each of them. The
start heading is the direction of B's route over its first 5 m.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from . import tilt as tl
from .maps import ROOT, load_config, load_prmm
from .routes import scenario_text
from .vendor import add_paths

add_paths()
from ssp.heuristic import cost_to_go  # noqa: E402

FINE = 2          # PRMM cells per fine cell (0.2 m)
BLOCK = 5         # fine cells per block (1 m)


def settings(kind: str):
    if kind == 'rho':
        return {'costfield.risk_lambda': 0.0}, {'costfield.risk_lambda': 1.0}
    if kind == 'tilt':
        return ({'tilt.enabled': True, 'tilt.risk_lambda': 0.0}, {'tilt.enabled': True, 'tilt.risk_lambda': 1.0})
    if kind == 'both':
        return ({'costfield.risk_lambda': 0.0, 'tilt.enabled': True, 'tilt.risk_lambda': 0.0},
                {'costfield.risk_lambda': 1.0, 'tilt.enabled': True, 'tilt.risk_lambda': 1.0})
    raise ValueError(kind)


def area(package: Path, cell: float, shape, pad_m: float = 60.0, whole: bool = False):
    n = FINE * BLOCK
    if whole or not (package / 'routes.json').exists():       # the whole map, without an edge of 10 m
        e = int(10.0 / cell)
        r0, c0 = e, e
        r1, c1 = shape[0] - e, shape[1] - e
        return r0, r0 + (r1 - r0) // n * n, c0, c0 + (c1 - c0) // n * n
    r = json.loads((package / 'routes.json').read_text())
    x0, y0 = r['origin_ros']
    pts = np.array([[*q['start'][:2]] for q in r['routes']] + [[*q['goal'][:2]] for q in r['routes']]) - [x0, y0]
    lo, hi = pts.min(0) - pad_m, pts.max(0) + pad_m
    c0, r0 = max(0, int(lo[0] / cell)), max(0, int(lo[1] / cell))
    c1, r1 = min(shape[1], int(hi[0] / cell)), min(shape[0], int(hi[1] / cell))
    return r0, r0 + (r1 - r0) // n * n, c0, c0 + (c1 - c0) // n * n


def pool_min(a, k):
    R, C = a.shape[0] // k, a.shape[1] // k
    return a[:R * k, :C * k].reshape(R, k, C, k).min(axis=(1, 3))


class Model:
    """The coarse model of one setting over the search area."""

    def __init__(self, cfg, rho_f, ms_f, clearance):
        from scipy.ndimage import distance_transform_edt
        cf = cfg['costfield']
        tau_safe, tau_min, lam = cf['tau_safe'], cf['tau_min'], cf['risk_lambda']
        w, p = cf['risk_weight'], cf['risk_power']
        lethal = rho_f < tau_safe - lam * (tau_safe - tau_min)
        mult = 1.0 + w * np.clip((tau_safe - rho_f) / (tau_safe - tau_min), 0, 1) ** p
        if cfg['tilt']['enabled']:
            P = tl.Params.from_cfg(cfg)
            lethal |= ms_f < P.m_lethal
            mult = mult + P.w * P.risk(ms_f)
        self.free = distance_transform_edt(~lethal) * (0.1 * FINE) >= clearance
        R, C = self.free.shape[0] // BLOCK, self.free.shape[1] // BLOCK
        fr = self.free.reshape(R, BLOCK, C, BLOCK)
        cnt = fr.sum(axis=(1, 3))
        msum = np.where(self.free, mult, 0.0).reshape(R, BLOCK, C, BLOCK).sum(axis=(1, 3))
        self.blocked = cnt < BLOCK * BLOCK / 2
        self.mult = np.where(self.blocked, 1.0, msum / np.maximum(cnt, 1))
        self.block_free = cnt == BLOCK * BLOCK
        # band cells under the body: in the band and at most `clearance` from a free cell (a centre)
        body = distance_transform_edt(~self.free) * (0.1 * FINE) <= clearance
        inband = body & (rho_f >= tau_min) & (rho_f < tau_safe)
        self.band = inband.reshape(R, BLOCK, C, BLOCK).mean(axis=(1, 3))
        self.ns = SimpleNamespace(cell_m=0.1 * FINE * BLOCK, multiplier_lower_bound=lambda: (self.mult, self.blocked))

    def to_go(self, goal_rc):
        return cost_to_go(self.ns, (goal_rc[1], goal_rc[0]))


def descend(h, s):
    """Blocks from s down the cost-to-go h to its minimum (the goal)."""
    path = [s]
    r, c = s
    R, C = h.shape
    while True:
        best, nxt = h[r, c], None
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                rr, cc = r + dr, c + dc
                if (dr or dc) and 0 <= rr < R and 0 <= cc < C and h[rr, cc] < best:
                    best, nxt = h[rr, cc], (rr, cc)
        if nxt is None:
            return np.array(path)
        r, c = nxt
        path.append(nxt)


def length(p):
    return float(np.hypot(*np.diff(p, axis=0).T).sum()) if len(p) > 1 else 0.0


def band_m(p, band):
    """Band metres of a route of blocks [blocks]: step length x the band part of the block it goes to."""
    if len(p) < 2:
        return 0.0
    return float((np.hypot(*np.diff(p, axis=0).T) * band[p[1:, 0], p[1:, 1]]).sum())


def base_scenario(pkg: Path, dataset: str) -> str:
    """The first scenario of the dataset in the package; if there is none, write <dataset>_rsbase.toml
    (start and goal at the map centre; only its dataset and friction are used)."""
    found = sorted((pkg / 'scenarios').glob(f'{dataset}_*.toml'))
    if found:
        return found[0].stem
    meta = json.loads(next((pkg / 'prmm' / dataset).glob('*_prmm.json')).read_text())
    shape = np.load(next((pkg / 'prmm' / dataset).glob('*_prmm.npz')), mmap_mode='r')
    k = next(f for f in shape.files if f.startswith('rho_'))
    rows, cols = shape[k].shape
    cx, cy = cols * meta.get('cell_m', 0.1) / 2, rows * meta.get('cell_m', 0.1) / 2
    name = f'{dataset}_rsbase'
    (pkg / 'scenarios').mkdir(exist_ok=True)
    (pkg / 'scenarios' / f'{name}.toml').write_text(
        scenario_text(name, dataset, 'base', cx, cy, 0.0, cx + 1.0, cy, 0.7,
                      'route_search: base scenario (dataset and friction only)'))
    return name


def parse_set(items):
    out = {}
    for it in items or []:
        k, _, v = it.partition('=')
        try:
            out[k] = json.loads(v)
        except json.JSONDecodeError:
            out[k] = v
    return out


def apart(a, b):
    """Largest distance from a point of a to route b, and from b to a [blocks]."""
    d = np.hypot(a[:, None, 0] - b[None, :, 0], a[:, None, 1] - b[None, :, 1])
    return float(max(d.min(1).max(), d.min(0).max()))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('package', type=Path)
    ap.add_argument('--kind', choices=['rho', 'tilt', 'both'], required=True)
    ap.add_argument('--mu', type=float, default=0.7)
    ap.add_argument('--goals', type=int, default=25)
    ap.add_argument('--starts', type=int, default=12)
    ap.add_argument('--dist', type=float, nargs=2, default=[120.0, 350.0])
    ap.add_argument('--clearance', type=float, default=0.6)
    ap.add_argument('--top', type=int, default=8)
    ap.add_argument('--min-saving', type=float, default=0.03)
    ap.add_argument('--min-apart', type=float, default=10.0)
    ap.add_argument('--min-risky', type=float, default=3.0)
    ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--tag', default='', help='added to the kind in the names of the output and scenarios')
    ap.add_argument('--out', type=Path, default=None)
    ap.add_argument('--write-scenarios', action='store_true')
    ap.add_argument('--set', action='append', default=[], metavar='KEY=VALUE', help='a key for both settings')
    ap.add_argument('--rank', choices=['saving', 'band'], default='saving')
    ap.add_argument('--min-band', type=float, default=0.0)
    ap.add_argument('--dataset', default=None, help='the PRMM dataset of the package (default: the first by name)')
    ap.add_argument('--endpoints', choices=['a', 'b'], default='a', help='starts and goals on blocks free in A or B')
    ap.add_argument('--b-only', action='store_true', help='also pairs that only setting B can drive')
    ap.add_argument('--spread', type=float, default=20.0, help='candidates: start or goal at least this far apart [m]')
    ap.add_argument('--whole-map', action='store_true', help='search the whole map (default if no routes.json)')
    a = ap.parse_args(argv)
    pkg = a.package.resolve()
    dataset = a.dataset or sorted(d.name for d in (pkg / 'prmm').iterdir() if d.is_dir())[0]
    scen = base_scenario(pkg, dataset)
    A, B = settings(a.kind)
    extra = parse_set(a.set)
    A, B = {**A, **extra}, {**B, **extra}
    cfg_a, cfg_b = load_config(scen, a.mu, A), load_config(scen, a.mu, B)
    prmm = load_prmm(cfg_a)
    cell = prmm.meta.cell_m
    if abs(cell - 0.1) > 1e-9:                                  # FINE and BLOCK are in 0.1 m cells
        raise SystemExit(f'PRMM cell size {cell} m: route_search needs 0.1 m cells')
    r0, r1, c0, c1 = area(pkg, cell, prmm.shape, whole=a.whole_map)
    rho_f = pool_min(np.asarray(prmm.worst[r0:r1, c0:c1]), FINE).astype(np.float64)
    ms_f = np.full(rho_f.shape, np.inf)
    if cfg_a['tilt']['enabled']:
        t = tl.MappedTilt(dataset, float(cfg_a['tilt']['r_fit_m']))
        veh = tl.Vehicle.from_cfg(cfg_a['vehicle'])
        tan = np.hypot(np.asarray(t.zx[r0:r1, c0:c1], np.float64), np.asarray(t.zy[r0:r1, c0:c1], np.float64))
        tan_f = -pool_min(-tan, FINE)                          # steepest of the 2 x 2 cells
        with np.errstate(divide='ignore'):
            ms_f = min(a.mu, veh.track / 2 / veh.h) / tan_f
    ma, mb = Model(cfg_a, rho_f, ms_f, a.clearance), Model(cfg_b, rho_f, ms_f, a.clearance)
    bs = 0.1 * FINE * BLOCK                                    # block size [m]
    ox, oy = c0 * cell, r0 * cell                              # block (0, 0) corner, local metres

    # pairs on blocks free in A (or B, --endpoints b) with a free 3 x 3 neighbourhood
    from scipy.ndimage import minimum_filter
    ok = minimum_filter((ma if a.endpoints == 'a' else mb).block_free.astype(np.uint8), 3).astype(bool)
    cand = np.argwhere(ok)
    rng = np.random.default_rng(a.seed)
    rows = []
    for gi in rng.choice(len(cand), size=min(a.goals, len(cand)), replace=False):
        g = tuple(cand[gi])
        d = np.hypot(*(cand - g).T) * bs
        near = cand[(d >= a.dist[0]) & (d <= a.dist[1])]
        if not len(near):
            continue
        ha, hb = ma.to_go(g), mb.to_go(g)
        for si in rng.choice(len(near), size=min(a.starts, len(near)), replace=False):
            s = tuple(near[si])
            row = {'goal_r': g[0], 'goal_c': g[1], 'start_r': s[0], 'start_c': s[1],
                   'straight_m': round(math.hypot(s[0] - g[0], s[1] - g[1]) * bs, 1)}
            fa, fb = bool(np.isfinite(ha[s])), bool(np.isfinite(hb[s]))
            if not (fb and (fa or a.b_only)):
                row.update(feasible_a=fa, feasible_b=fb)
                rows.append(row)
                continue
            pb = descend(hb, s)
            lb = length(pb) * bs
            if fa:
                pa = descend(ha, s)
                la = length(pa) * bs
                sav, apt = (round((la - lb) / la, 3) if la > 0 else 0.0), round(apart(pa, pb) * bs, 1)
            else:                                              # only B reaches the goal (--b-only)
                pa, la, sav, apt = np.zeros((0, 2), int), None, 1.0, float('inf')
            row.update(feasible_a=fa, feasible_b=True, len_a_m=None if la is None else round(la, 1), len_b_m=round(lb, 1),
                       saving=sav, apart_m=apt,
                       risky_b_m=round(float((mb.mult[pb[:, 0], pb[:, 1]] > 1.0 + 1e-6).sum()) * bs, 1),
                       band_a_m=round(band_m(pa, mb.band) * bs, 1), band_b_m=round(band_m(pb, mb.band) * bs, 1),
                       _pa=pa, _pb=pb)
            rows.append(row)
    good = [r for r in rows if r.get('feasible_b') and '_pb' in r and r['saving'] >= a.min_saving
            and r['apart_m'] >= a.min_apart and r['risky_b_m'] >= a.min_risky and r['band_b_m'] >= a.min_band]
    if a.rank == 'band':
        good.sort(key=lambda r: (-r['band_b_m'], -((r['len_a_m'] or 1e9) - r['len_b_m'])))
    else:
        good.sort(key=lambda r: (-((r['len_a_m'] or 1e9) - r['len_b_m']), -r['apart_m']))
    # one pair per goal and start area: no two candidates with both ends within 20 m of each other
    top = []
    for r in good:
        if all(math.hypot(r['start_r'] - q['start_r'], r['start_c'] - q['start_c']) * bs > a.spread
               or math.hypot(r['goal_r'] - q['goal_r'], r['goal_c'] - q['goal_c']) * bs > a.spread for q in top):
            top.append(r)
        if len(top) >= a.top:
            break

    out = a.out or ROOT / 'results' / 'route_search' / f"{pkg.name}_{a.kind}{a.tag}_mu{f'{a.mu:g}'.replace('.', 'p')}"
    out.mkdir(parents=True, exist_ok=True)
    keys = ['goal_r', 'goal_c', 'start_r', 'start_c', 'straight_m', 'feasible_a', 'feasible_b', 'len_a_m', 'len_b_m',
            'saving', 'apart_m', 'risky_b_m', 'band_a_m', 'band_b_m']
    with open(out / 'pairs.csv', 'w', newline='') as f:
        wr = csv.DictWriter(f, keys, extrasaction='ignore')
        wr.writeheader()
        wr.writerows(rows)

    def xy(rc):
        return ox + (rc[1] + 0.5) * bs, oy + (rc[0] + 0.5) * bs

    cands = []
    for n, r in enumerate(top, 1):
        sx, sy = xy((r['start_r'], r['start_c']))
        gx, gy = xy((r['goal_r'], r['goal_c']))
        pb = r['_pb']
        k = min(len(pb) - 1, max(1, int(round(5 / bs))))
        bx, by = xy(pb[k])
        yaw = math.atan2(by - sy, bx - sx)
        name = f"{dataset}_rs{a.kind}{a.tag}_mu{f'{a.mu:g}'.replace('.', 'p')}_{n}"
        cands.append({'scenario': name, 'start': [round(sx, 2), round(sy, 2), round(yaw, 4)], 'goal': [round(gx, 2), round(gy, 2)],
                      **{k: r[k] for k in keys[4:]}})
        if a.write_scenarios:
            note = (f'route_search --kind {a.kind} --mu {a.mu} --seed {a.seed}{"".join(f" --set {x}" for x in a.set)}: '
                    f'candidate {n}; coarse routes {r["len_a_m"]} m (A) and {r["len_b_m"]} m (B), '
                    f'{r["band_b_m"]} m of B in the rho band')
            (pkg / 'scenarios' / f'{name}.toml').write_text(scenario_text(name, dataset, f'rs{n}', sx, sy, yaw, gx, gy, a.mu, note))
    (out / 'candidates.json').write_text(json.dumps({'package': str(pkg), 'kind': a.kind, 'mu': a.mu, 'A': A, 'B': B,
                                                     'pairs': len(rows), 'candidates': len(good), 'top': cands}, indent=1))

    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(12, 12 * rho_f.shape[0] / rho_f.shape[1] + 0.6))
    ext = [ox, ox + rho_f.shape[1] * 0.1 * FINE, oy, oy + rho_f.shape[0] * 0.1 * FINE]
    k = max(1, rho_f.shape[1] // 2500)
    ax.imshow(np.clip(rho_f[::k, ::k], 0, 2), origin='lower', extent=ext, cmap='RdYlGn', vmin=0.5, vmax=2.0)
    if cfg_a['tilt']['enabled']:
        ax.imshow(np.ma.masked_where(~(ms_f[::k, ::k] < 1.5), ms_f[::k, ::k]), origin='lower', extent=ext,
                  cmap='Purples_r', vmin=0.5, vmax=1.6, alpha=0.8)
    for n, r in enumerate(top, 1):
        for p, col in ((r['_pa'], 'k'), (r['_pb'], 'b')):
            if len(p) < 1:
                continue
            xs, ys = zip(*(xy(q) for q in p))
            ax.plot(xs, ys, '-', color=col, lw=1.2)
        ax.annotate(str(n), xy((r['start_r'], r['start_c'])), color='w', fontsize=11, weight='bold',
                    bbox=dict(boxstyle='circle', fc='k', alpha=0.7))
        ax.plot(*xy((r['goal_r'], r['goal_c'])), 'w*', ms=12, mec='k')
    ax.set_title(f"{pkg.name}, kind {a.kind}, mu {a.mu}: coarse routes, A ({A}) black, B ({B}) blue; "
                 f"numbers at the starts, stars at the goals", fontsize=9)
    ax.set_xlabel('x [m]')
    ax.set_ylabel('y [m]')
    fig.tight_layout()
    fig.savefig(out / 'routes.png', dpi=110)
    print(json.dumps({'out': str(out), 'pairs': len(rows), 'candidates': len(good),
                      'top': [(c['scenario'], c['len_a_m'], c['len_b_m'], c['apart_m'], c['band_b_m']) for c in cands]}))


if __name__ == '__main__':
    main()
