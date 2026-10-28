"""python -m ssp <command>

  lattice  [--set k=v ...]                 generate/cache the MRZR lattice sets, print the merged summary and turn check
  run      SCENARIO [--set k=v ...]        run one simulation; write runs/<time>_<scenario>/
  layers   SCENARIO [--set k=v ...]        export PNG layers (rho worst, rho per heading, friction)
  bench    SCENARIO... [--lambdas ...] [--sources ...]   sweep and write a CSV
  sweep    fixed|random|report ...         parameter sweeps (python -m ssp sweep -h)
  serve    [--port 8770]                    debug viewer at http://127.0.0.1:8770
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

from .config import ROOT, load, scenario_names


def _write_run(rec: dict, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    body = {k: v for k, v in rec.items() if not k.startswith("_")}
    (out / "record.json").write_text(json.dumps(body))
    (out / "metrics.json").write_text(json.dumps(rec["metrics"], indent=2))
    (out / "config.json").write_text(json.dumps(rec["config"], indent=2))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m ssp", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("lattice")
    p.add_argument("--set", action="append", default=[])
    p = sub.add_parser("run")
    p.add_argument("scenario", choices=scenario_names())
    p.add_argument("--set", action="append", default=[])
    p = sub.add_parser("layers")
    p.add_argument("scenario", choices=scenario_names())
    p.add_argument("--set", action="append", default=[])
    p = sub.add_parser("bench")
    p.add_argument("scenarios", nargs="+", choices=scenario_names())
    p.add_argument("--lambdas", type=float, nargs="+", default=[0.0, 0.25, 0.5, 0.75, 1.0])
    p.add_argument("--sources", nargs="+", default=["worst", "heading"])
    p.add_argument("--set", action="append", default=[])
    p = sub.add_parser("sweep", add_help=False)
    p.add_argument("rest", nargs=argparse.REMAINDER)
    p = sub.add_parser("serve")
    p.add_argument("--port", type=int, default=8770)
    a = ap.parse_args(argv)

    if a.cmd == "sweep":
        from .sweep import main as sweep
        return sweep(a.rest)

    if a.cmd == "lattice":
        from . import lattice, vehicle
        cfg = load(scenario_names()[0], a.set)
        motion, paths = lattice.load(cfg)
        print(json.dumps({"files": [str(p.relative_to(ROOT)) for p in paths],
                          "turning_radii_m": lattice.turning_radii(cfg),
                          "vehicle": vehicle.summary(cfg["vehicle"], cfg["lattice"]["design_mu"]),
                          **motion.summary()}, indent=2))
        return 1 if motion.turn_check() else 0

    if a.cmd == "run":
        from .sim import run
        rec = run(load(a.scenario, a.set))
        cf = rec["config"]["costfield"]
        out = ROOT / "runs" / (f"{time.strftime('%Y%m%d-%H%M%S')}_{a.scenario}_{cf['map_source']}"
                               f"_lam{cf['risk_lambda']:g}_{rec['id']}")
        _write_run(rec, out)
        print(json.dumps(rec["metrics"], indent=2))
        print(f"-> {out.relative_to(ROOT)}")
        return 0

    if a.cmd == "layers":
        from .render import export_layers
        for f in export_layers(load(a.scenario, a.set)):
            print(f.relative_to(ROOT))
        return 0

    if a.cmd == "bench":
        from .bench import bench
        print(bench(a.scenarios, a.sources, a.lambdas, a.set))
        return 0

    if a.cmd == "serve":
        from .server import serve
        serve(a.port)
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
