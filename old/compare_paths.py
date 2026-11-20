"""Overview figure: driven paths of the Gazebo runs against the basic sim's, per scenario.

    python3 old/compare_paths.py [BASIC_SIM_RECORD_DIR]

The basic sim's paths come from its run records (record.json, "steps": x, y, psi every 0.1 m); by
default from results/basic_sim/paths.npz, which this script writes the first time it reads the
records. Output: results/paths_overview.png.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / 'results'
sys.path.insert(0, str(ROOT / 'src' / 'lattice_loop'))

SCEN = {'swne': 'terrain_0100_sw_ne', 'nwse': 'terrain_0100_nw_se'}
COL = {'0.7': 'tab:blue', '0.5': 'tab:orange', '0.3': 'tab:red'}


def basic_paths(record_dir: Path | None):
    store = HERE / 'basic_sim' / 'paths.npz'
    if store.exists():
        d = np.load(store)
        return {k: d[k] for k in d.files}
    out = {}
    for f in sorted(record_dir.glob('basic_sim_*_w20.record.json')):
        tag = f.name[len('basic_sim_'):-len('.record.json')]
        out[tag] = np.array(json.loads(f.read_text())['steps'])[:, :2]
    np.savez_compressed(store, **out)
    return out


def main():
    from lattice_loop.analyze import cost_field, load_run
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    rec_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    basic = basic_paths(rec_dir)
    cf, _ = cost_field('terrain_0100_sw_ne', 0.7)
    fig, axes = plt.subplots(1, 2, figsize=(16, 8))
    for ax, (short, sc) in zip(axes, SCEN.items()):
        ax.imshow(np.clip(cf.worst, 0, 2), origin='lower', extent=[-0.05, 99.95, -0.05, 99.95], cmap='RdYlGn',
                  vmin=0.5, vmax=2.0, interpolation='nearest', alpha=0.8)
        for mu in ('0.7', '0.5', '0.3'):
            key = f'{sc}_mu{mu}_w20'
            if key in basic:
                p = basic[key]
                ax.plot(p[:, 0], p[:, 1], '--', color=COL[mu], lw=1.2, label=f'basic sim, mu {mu}')
            for rocks in ('norocks', 'rocks'):
                run = HERE / 'runs' / f"{short}_{rocks}_mu{mu.replace('.', '')}"
                if not (run / 'run.npz').exists():
                    continue
                T, _, _, summ = load_run(run)
                ax.plot(T['x'], T['y'], '-' if rocks == 'norocks' else ':', color=COL[mu], lw=2.2 if rocks == 'norocks' else 3,
                        label=f"Gazebo {'no rocks' if rocks == 'norocks' else 'rocks'}, mu {mu}: {summ['outcome']}")
                if summ['outcome'] != 'goal':
                    ax.plot(T['x'][-1], T['y'][-1], 'x', color=COL[mu], ms=12, mew=3)
        ax.set_title(f'{sc}: driven paths (Gazebo, rear-axle centre) and the basic sim, over worst rho')
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 100)
        ax.set_xlabel('x [m]')
        ax.set_ylabel('y [m]')
        ax.legend(fontsize=7, loc='lower right' if short == 'swne' else 'upper right')
    fig.tight_layout()
    fig.savefig(HERE / 'paths_overview.png', dpi=90)
    print(HERE / 'paths_overview.png')


if __name__ == '__main__':
    main()
