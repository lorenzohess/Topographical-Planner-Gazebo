"""The outcome plots of a sweep count every run (review of 2026-11-25)."""

import sys
from pathlib import Path

import pytest

pytest.importorskip("matplotlib")
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lattice_loop_gz"))

from lattice_loop_gz import sweep_plots  # noqa: E402


def test_every_outcome_gets_a_bar():
    # 'running' (a run killed at the wall-time limit, no outcome of the run monitor) and an
    # unknown outcome must be in the stacked bars, so that the bars add up to the number of runs
    rows = [{"outcome": o} for o in ("goal", "goal", "running", "interrupted", "limit", "something_new")]
    outcomes = sweep_plots.outcome_list(rows)
    assert sum(sum(r["outcome"] == o for r in rows) for o in outcomes) == len(rows)
    assert all(sweep_plots.colour(o) for o in outcomes)
