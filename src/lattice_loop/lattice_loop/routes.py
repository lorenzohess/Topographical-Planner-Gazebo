"""Scenario files from a map package's routes.json (maps/<name>/, docs/data.md "Data roots").

    python3 -m lattice_loop.routes maps/level7 [--mu 0.7]

routes.json has the routes in the world frame of the Unreal level (ROS metres, yaw in rad
counterclockwise from +x) and origin_ros, the world position of PRMM cell (0, 0). The loop's frame
is the PRMM's (cell (i, j) at (cell_m j, cell_m i)), so local = world - origin_ros, and the
scenario's compass heading is psi = 90 deg - yaw.

Writes <package>/scenarios/<dataset>_<route id>.toml for each route; <dataset> is the package's one
folder in prmm/. Routes whose start or goal is outside the map are left out (with a message).
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path


def scenario_text(name: str, dataset: str, rid: str, sx: float, sy: float, yaw: float, gx: float, gy: float,
                  mu: float, note: str) -> str:
    psi = (90.0 - math.degrees(yaw)) % 360.0
    return f'''name = "{name}"
description = "{note}"

[map]
kind = "prmm"
dataset = "{dataset}"   # set costfield.prmm_heading = "ccw_from_x" (the loop's default)

[start]
x_m = {sx:.3f}
y_m = {sy:.3f}
psi_deg = {psi:.3f}   # compass; yaw {math.degrees(yaw):.3f} deg ccw from +x

[goal]
x_m = {gx:.3f}
y_m = {gy:.3f}

[friction]
default_mu = {mu}
'''


def write_scenarios(package: Path, mu: float = 0.7) -> list[Path]:
    routes = json.loads((package / 'routes.json').read_text())
    datasets = [d for d in (package / 'prmm').iterdir() if d.is_dir()]
    if len(datasets) != 1:
        raise SystemExit(f'{package}/prmm must hold one dataset, has {[d.name for d in datasets]}')
    dataset = datasets[0].name
    meta = json.loads((datasets[0] / f'{dataset}_prmm.json').read_text())
    params = json.loads((package / 'terrain' / dataset / 'params.json').read_text())
    n_rows, n_cols = params['res']
    cell = float(meta['cell_m'])
    x0, y0 = routes.get('origin_ros', meta['origin_ros'])
    xmax, ymax = (n_cols - 1) * cell, (n_rows - 1) * cell
    out_dir = package / 'scenarios'
    out_dir.mkdir(exist_ok=True)
    written = []
    for r in routes['routes']:
        sx, sy, yaw = r['start'][0] - x0, r['start'][1] - y0, r['start'][2]
        gx, gy = r['goal'][0] - x0, r['goal'][1] - y0
        if not all(0.0 <= v <= m for v, m in ((sx, xmax), (sy, ymax), (gx, xmax), (gy, ymax))):
            print(f'{r["id"]}: outside the map, left out')
            continue
        name = f'{dataset}_{r["id"]}'
        note = (f'{package.name} route {r["id"]} (routes.json), world start ({r["start"][0]:.1f}, {r["start"][1]:.1f}), '
                f'goal ({r["goal"][0]:.1f}, {r["goal"][1]:.1f}); Unreal global path {r.get("global_length_m")} m')
        f = out_dir / f'{name}.toml'
        f.write_text(scenario_text(name, dataset, r['id'], sx, sy, yaw, gx, gy, mu, note))
        written.append(f)
    print(f'{len(written)} scenarios in {out_dir}')
    return written


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('package', type=Path)
    ap.add_argument('--mu', type=float, default=0.7, help='friction.default_mu of the files (the loop sets its own)')
    a = ap.parse_args(argv)
    write_scenarios(a.package, a.mu)


if __name__ == '__main__':
    main()
