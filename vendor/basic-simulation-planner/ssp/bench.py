"""Sweep map source x risk lambda over scenarios; write runs/bench_<time>.csv and return a table."""

from __future__ import annotations

import csv
import time

from .config import ROOT, load
from .sim import run

COLUMNS = ["scenario", "map_source", "risk_lambda", "success", "outcome", "length_m", "straight_line_m",
           "min_rho_true", "length_rho_true_lt_1_m", "length_rho_true_lt_tau_safe_m", "exploit_length_m",
           "heading_change_deg", "replans", "plan_time_mean_s", "plan_time_p95_s", "expansions_max"]


def bench(scenarios, sources, lambdas, overrides=()) -> str:
    rows = []
    for sc in scenarios:
        for src in sources:
            for lam in lambdas:
                cfg = load(sc, list(overrides) + [f'costfield.map_source="{src}"', f"costfield.risk_lambda={lam}"])
                m = run(cfg, keep_traces=False)["metrics"]
                rows.append({"scenario": sc, "map_source": src, "risk_lambda": lam, **m})
    out = ROOT / "runs" / f"bench_{time.strftime('%Y%m%d-%H%M%S')}.csv"
    out.parent.mkdir(exist_ok=True)
    with out.open("w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=COLUMNS, extrasaction="ignore")
        wr.writeheader()
        wr.writerows(rows)
    head = ["scenario", "map_source", "risk_lambda", "outcome", "length_m", "min_rho_true",
            "length_rho_true_lt_tau_safe_m", "exploit_length_m", "plan_time_p95_s"]
    lines = ["  ".join(f"{h[:14]:>14}" for h in head)]
    for r in rows:
        lines.append("  ".join(f"{str(r[h])[:14]:>14}" for h in head))
    return "\n".join(lines) + f"\n-> {out.relative_to(ROOT)}"
