"""Parameter sweeps of the Gazebo loop: many runs of run_loop.sh, in parallel, into one table.

    python3 -m lattice_loop_gz.sweep sweeps/<name>.toml [--workers N] [--dry-run] [--limit N]
    python3 -m lattice_loop_gz.sweep sweeps/<name>.toml --report       (table and report only)

Two modes (docs/sweeps.md):
    fixed   each route of the spec (fixed start and goal) with each point of the grid (full
            factorial). The report finds the frontier candidates of each route and friction.
    random  the frontier candidates of a fixed sweep (`candidates_from`) on other routes (random
            starts and goals), each at the friction it was found at.

Spec (TOML):
    name = "l7_fixed"                 # output: results/sweeps/<name>/
    mode = "fixed"                    # fixed | random
    routes = ["level7_full_hard3"]    # scenarios
    workers = 2
    seed = 1                          # run order (shuffled, so a partial sweep covers the grid evenly)
    candidates_from = "l7_fixed"      # random mode: the fixed sweep whose frontier.json to use
    [fixed]                           # the same in each run
    rocks = true
    bag = false
    "planner.max_expansions" = 5000
    [grid]                            # one list per parameter
    mu = [0.3, 0.5, 0.7]
    window_m = [10, 30, 60]
    "costfield.risk_lambda" = [0, 0.5, 1]

A key with a dot is an ssp setting (given to the nodes as ssp_overrides); any other key is a launch
argument of gz_loop.launch.py. Each run is results/sweeps/<name>/runs/desktop_<route>_<tag>/; a run
with a sweep_run.json is not run again, so a stopped sweep continues where it stopped. After each
run, results.csv and progress.json are written again; report.md and frontier.json at the end (and
with --report).
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
import os
import random
import signal
import subprocess
import sys
import threading
import time
import tomllib
from pathlib import Path

from lattice_loop.maps import ROOT, load_config, scenario_path

from . import sweep_report

RUN_LOOP = ROOT / 'src' / 'lattice_loop_gz' / 'scripts' / 'run_loop.sh'
SWEEPS = ROOT / 'results' / 'sweeps'
DOMAIN0 = 91                      # ROS domain of worker k: DOMAIN0 + k (run_loop.sh's own range is 40..189)

SHORT = {'mu': 'mu', 'window_m': 'w', 'rocks': 'rk', 'costfield.risk_lambda': 'lam',
         'costfield.geometric_check': 'geo', 'costfield.dynamic_check': 'dyn', 'vehicle.speed_kmh': 'v',
         'planner.allow_reverse': 'rev', 'planner.max_expansions': 'exp',
         'tilt.enabled': 'tilt', 'tilt.risk_lambda': 'tlam', 'costfield.risk_weight': 'rw',
         'tilt.risk_weight': 'trw'}


def fmt(v) -> str:
    if isinstance(v, bool):
        return '1' if v else '0'
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    return str(v).replace('.', 'p').replace('-', 'm')


def tag(params: dict, keys: list[str]) -> str:
    return '_'.join(f'{SHORT.get(k, k.split(".")[-1])}{fmt(params[k])}' for k in keys)


def route_id(scenario: str) -> str:
    ds = load_config(scenario, 0.7)['scenario']['map']['dataset']
    return scenario[len(ds) + 1:] if scenario.startswith(ds + '_') else scenario


def launch_args(params: dict) -> tuple[float, bool, list[str], dict]:
    """(mu, rocks, launch arguments, ssp overrides) of one run's parameters."""
    ssp = {k: v for k, v in params.items() if '.' in k}
    la = {k: v for k, v in params.items() if '.' not in k}
    mu = float(la.pop('mu', 0.7))
    rocks = bool(la.pop('rocks', True))
    la.setdefault('bag', False)
    la.setdefault('gzlog', False)
    args = [f'{k}:={str(v).lower() if isinstance(v, bool) else v}' for k, v in la.items()]
    args.append(f'ssp_overrides:={json.dumps(ssp, separators=(",", ":"))}')
    return mu, rocks, args, ssp


def sim_limit(scenario: str, params: dict) -> float:
    """max_sim_time_s: 60 s + 3 x the straight start-goal distance at the planner's speed."""
    sc = load_config(scenario, 0.7)['scenario']
    d = math.hypot(sc['goal']['x_m'] - sc['start']['x_m'], sc['goal']['y_m'] - sc['start']['y_m'])
    v = float(params.get('vehicle.speed_kmh', load_config(scenario, 0.7)['vehicle']['speed_kmh'])) / 3.6
    return round(60.0 + 3.0 * d / v)


def code_files(scenario: str | None = None) -> list[Path]:
    """The files that the code hash covers: the Python files of the loop and of ssp, the xacro
    files of the vehicle, the TOML defaults of ssp (not paths.toml, which differs per computer),
    and the scenario file of the run."""
    ssp = ROOT / 'vendor' / 'basic-simulation-planner'
    files = [*(ROOT / 'src').rglob('*.py'), *(ROOT / 'src').rglob('*.xacro'), *(ssp / 'ssp').glob('*.py'),
             *(f for f in (ssp / 'config').glob('*.toml') if f.name != 'paths.toml')]
    files = sorted(f for f in files if 'build' not in f.parts)
    if scenario is not None:
        files.append(scenario_path(scenario))
    return files


def code_stamp(scenario: str | None = None) -> str:
    """Hash of code_files, when a run starts: runs of one sweep with different code differ in it."""
    import hashlib
    h = hashlib.sha1()
    for f in code_files(scenario):
        h.update(f.read_bytes())
    return h.hexdigest()[:10]


def plan_runs(spec: dict) -> list[dict]:
    fixed = dict(spec.get('fixed', {}))
    if spec['mode'] == 'fixed':
        grid = spec['grid']
        keys = list(grid)
        points = [dict(zip(keys, vals)) for vals in itertools.product(*grid.values())]
    elif spec['mode'] == 'random':
        cand = json.loads((SWEEPS / spec['candidates_from'] / 'frontier.json').read_text())
        keys = cand['keys']
        points = [c['params'] for c in cand['candidates']]
    else:
        raise SystemExit(f"mode must be fixed or random, not {spec['mode']!r}")
    runs = []
    rids = [route_id(sc) for sc in spec['routes']]
    if len(set(rids)) != len(rids):                 # routes of different datasets with the same id
        rids = list(spec['routes'])
    for scenario, rid in zip(spec['routes'], rids):
        for p in points:
            params = {**fixed, **p}
            if 'max_sim_time_s' not in params:
                params['max_sim_time_s'] = sim_limit(scenario, params)
            runs.append({'name': f'desktop_{rid}_{tag(params, keys)}', 'scenario': scenario, 'route': rid,
                         'params': params, 'keys': keys})
    names = [r['name'] for r in runs]
    if len(set(names)) != len(names):
        raise SystemExit('two runs have the same name: the grid has a repeated value')
    random.Random(spec.get('seed', 1)).shuffle(runs)
    return runs


class Sweep:
    def __init__(self, spec_path: Path, workers: int | None = None, plot: bool = True):
        self.spec = tomllib.loads(spec_path.read_text())
        self.out = SWEEPS / self.spec['name']
        self.runs_dir = self.out / 'runs'
        self.runs_dir.mkdir(parents=True, exist_ok=True)
        (self.out / 'spec.toml').write_text(spec_path.read_text())
        self.workers = workers or int(self.spec.get('workers', 2))
        self.plot = plot
        self.runs = plan_runs(self.spec)
        (self.out / 'plan.json').write_text(json.dumps(self.runs, indent=1))
        self.lock = threading.Lock()
        self.procs: dict[int, subprocess.Popen] = {}
        self.stopping = False
        self.walls: list[float] = []
        self.t0 = time.time()
        self.code = code_stamp()

    def done(self, run: dict) -> bool:
        """A run is done when Sweep.one wrote its sweep_run.json (not only metrics.json: a run that
        the sweep stopped also has metrics.json) and it did not fail to start."""
        f = self.runs_dir / run['name'] / 'sweep_run.json'
        return f.exists() and not json.loads(f.read_text()).get('failed', False)

    def log(self, msg: str) -> None:
        line = f'{time.strftime("%Y-%m-%d %H:%M:%S")} {msg}'
        print(line, flush=True)
        with open(self.out / 'sweep.log', 'a') as f:
            f.write(line + '\n')

    def one(self, slot: int, run: dict) -> None:
        mu, rocks, args, _ = launch_args(run['params'])
        wall_limit = int(3 * float(run['params']['max_sim_time_s']) + 180)
        env = {**os.environ, 'RUNS_DIR': str(self.runs_dir), 'WALL_TIMEOUT': str(wall_limit),
               'RUN_DOMAIN': str(DOMAIN0 + slot)}
        if not self.plot:
            env['NO_PLOT'] = '1'
        d = self.runs_dir / run['name']
        for attempt in (1, 2):
            t = time.time()
            code = code_stamp(run['scenario'])
            p = subprocess.Popen(['bash', str(RUN_LOOP), run['name'], run['scenario'], str(mu),
                                  'true' if rocks else 'false', *args],
                                 env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=True)
            with self.lock:
                self.procs[slot] = p
            p.communicate()
            with self.lock:
                self.procs.pop(slot, None)
            wall = time.time() - t
            if self.stopping:
                return
            summ = json.loads((d / 'summary.json').read_text()) if (d / 'summary.json').exists() else {}
            ok = (d / 'metrics.json').exists() and summ.get('ticks', 0) > 1
            if ok or attempt == 2:      # after two runs without ticks: a 'failed' row, run again at a resume
                (d / 'sweep_run.json').write_text(json.dumps({**run, 'wall_s': round(wall, 1), 'attempt': attempt,
                                                              'wall_limit_s': wall_limit, 'code': code,
                                                              **({} if ok else {'failed': True})}, indent=1))
            if ok:
                break
            # Gazebo or a node did not start (no ticks): the computer's fault, not the planner's; once more
            self.log(f'{run["name"]}: no ticks (attempt {attempt}); launch.log tail: '
                     f'{(d / "launch.log").read_text()[-300:] if (d / "launch.log").exists() else "none"!r}')
        with self.lock:
            self.walls.append(wall)
            m = json.loads((d / 'metrics.json').read_text()) if (d / 'metrics.json').exists() else {}
            n_done = sum(self.done(r) for r in self.runs)
            left = len(self.runs) - n_done
            per = sum(self.walls) / len(self.walls) / self.workers
            self.log(f'[{n_done}/{len(self.runs)}] {run["name"]}: {m.get("outcome", "failed")}, '
                     f'{m.get("driven_m")} m, wall {wall:.0f} s; about {left * per / 3600:.1f} h left')
            self.write_progress(n_done, left * per)
            try:
                sweep_report.write_table(self.out)
            except Exception as e:                     # the table is a convenience during the sweep
                self.log(f'table: {e!r}')

    def write_progress(self, n_done: int, left_s: float) -> None:
        (self.out / 'progress.json').write_text(json.dumps({
            'name': self.spec['name'], 'done': n_done, 'total': len(self.runs), 'workers': self.workers,
            'elapsed_h': round((time.time() - self.t0) / 3600, 2), 'left_h': round(left_s / 3600, 2),
            'updated': time.strftime('%Y-%m-%d %H:%M:%S')}, indent=1))

    def stop(self, *_):
        self.stopping = True
        with self.lock:
            procs = list(self.procs.values())
        for p in procs:                              # only the sweep's own process groups
            try:
                os.killpg(p.pid, signal.SIGINT)
            except ProcessLookupError:
                pass

    def prepare(self, runs: list[dict]) -> None:
        """Build the lattices of all runs in this process first: ssp builds a missing lattice on
        first use, and two runs that build the same one at the same time write the same file."""
        from lattice_loop.vendor import add_paths
        add_paths()
        from ssp import lattice
        seen = set()
        t = time.time()
        for r in runs:
            mu, _, _, ssp = launch_args(r['params'])
            key = (r['scenario'].split('_')[0], mu, json.dumps(ssp, sort_keys=True))
            if key in seen:
                continue
            seen.add(key)
            lattice.load(load_config(r['scenario'], mu, {'planner.window_m': 20.0, **ssp}))
        self.log(f'lattices of {len(seen)} configurations ready ({time.time() - t:.0f} s)')

    def run(self, limit: int | None = None) -> None:
        todo = [r for r in self.runs if not self.done(r)]
        if limit is not None:
            todo = todo[:limit]
        self.log(f'sweep {self.spec["name"]} ({self.spec["mode"]}): {len(self.runs)} runs, '
                 f'{len(self.runs) - len(todo) if limit is None else sum(self.done(r) for r in self.runs)} done, '
                 f'{len(todo)} to run now, {self.workers} workers, code {self.code}')
        self.prepare(todo)
        signal.signal(signal.SIGINT, self.stop)
        signal.signal(signal.SIGTERM, self.stop)
        queue = list(todo)
        qlock = threading.Lock()

        def worker(slot):
            while not self.stopping:
                with qlock:
                    if not queue:
                        return
                    run = queue.pop(0)
                self.one(slot, run)

        threads = [threading.Thread(target=worker, args=(k,)) for k in range(self.workers)]
        for i, t in enumerate(threads):
            t.start()
            time.sleep(5 if i < len(threads) - 1 else 0)     # stagger the first Gazebo starts
        while any(t.is_alive() for t in threads):
            for t in threads:
                t.join(timeout=1.0)
        if self.stopping:
            for p in list(self.procs.values()):
                try:
                    os.killpg(p.pid, signal.SIGTERM)
                except ProcessLookupError:
                    pass
            self.log('stopped')
        sweep_report.report(self.out)
        self.log(f'report: {self.out / "report.md"}')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('spec', type=Path)
    ap.add_argument('--workers', type=int, default=None)
    ap.add_argument('--limit', type=int, default=None, help='run at most N of the runs that are not done')
    ap.add_argument('--dry-run', action='store_true', help='print the runs, do not run them')
    ap.add_argument('--report', action='store_true', help='write results.csv, frontier.json and report.md only')
    ap.add_argument('--no-plot', action='store_true', help='no run.png per run')
    a = ap.parse_args(argv)
    if a.dry_run:
        spec = tomllib.loads(a.spec.read_text())
        runs = plan_runs(spec)
        for r in runs:
            mu, rocks, args, _ = launch_args(r['params'])
            print(r['name'], r['scenario'], mu, rocks, ' '.join(args))
        print(f'{len(runs)} runs', file=sys.stderr)
        return
    if a.report:
        spec = tomllib.loads(a.spec.read_text())
        out = SWEEPS / spec['name']
        sweep_report.report(out)
        print(out / 'report.md')
        return
    Sweep(a.spec, a.workers, plot=not a.no_plot).run(a.limit)


if __name__ == '__main__':
    main()
