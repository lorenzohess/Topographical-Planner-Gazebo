"""Fixes of the review of 2026-11-25 (review/REPORT_2026-11-25.md, findings 4 to 11)."""

import json
import math
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lattice_loop_gz"))

from lattice_loop import footprint as fp  # noqa: E402
from lattice_loop import heuristic  # noqa: E402
from lattice_loop import tilt as tl  # noqa: E402
from lattice_loop_gz import worlds  # noqa: E402

BOX = tl.Vehicle(h=0.6139, track=1.2, a1=1.1069, a2=2.04178 - 1.1069)


# ---- finding 4: a run that the sweep stopped is run again at a resume ------------------------
def _run_dir(tmp_path, name, sweep_run=None, metrics=None):
    d = tmp_path / "runs" / name
    d.mkdir(parents=True)
    if metrics is not None:
        (d / "metrics.json").write_text(json.dumps(metrics))
    if sweep_run is not None:
        (d / "sweep_run.json").write_text(json.dumps(sweep_run))
    return d


def _sweep_run(name, **extra):
    return {"name": name, "route": "r", "scenario": "s", "params": {"mu": 0.7, "window_m": 30},
            "keys": ["window_m"], "wall_s": 1.0, "code": "x", **extra}


def test_stopped_run_is_not_done_and_failed_run_is_reported(tmp_path):
    from lattice_loop_gz import sweep, sweep_report
    _run_dir(tmp_path, "ok", _sweep_run("ok"), {"outcome": "goal", "driven_m": 10.0})
    _run_dir(tmp_path, "stopped", None, {"outcome": "interrupted", "driven_m": 3.0})   # Sweep.one returned early
    _run_dir(tmp_path, "failed", _sweep_run("failed", failed=True), {"outcome": "timeout"})
    me = SimpleNamespace(runs_dir=tmp_path / "runs")
    done = {n: sweep.Sweep.done(me, {"name": n}) for n in ("ok", "stopped", "failed", "never")}
    assert done == {"ok": True, "stopped": False, "failed": False, "never": False}
    rows, _, _ = sweep_report.load_rows(tmp_path)
    assert {r["name"]: r["outcome"] for r in rows} == {"ok": "goal", "failed": "failed"}


# ---- finding 5: the code hash covers the TOML defaults, the xacro files and the scenario -----
def test_code_hash_files():
    from lattice_loop_gz import sweep
    names = {f.name for f in sweep.code_files("terrain_0100_sw_ne")}
    assert {"costfield.toml", "planner.toml", "mrzr_box.urdf.xacro", "terrain_0100_sw_ne.toml", "sweep.py"} <= names
    assert "paths.toml" not in names           # differs per computer
    assert sweep.code_stamp("terrain_0100_sw_ne") != sweep.code_stamp()


# ---- finding 6: the planner refuses a PRMM with other cells than the lattice -----------------
def test_planner_refuses_other_cell_size():
    from lattice_loop.maps import load_config
    from lattice_loop.planner_core import LoopPlanner
    cfg = load_config("terrain_0100_sw_ne", 0.7, {"planner.window_m": 20.0})
    prmm = SimpleNamespace(meta=SimpleNamespace(cell_m=0.05))
    with pytest.raises(ValueError, match="cell size"):
        LoopPlanner(cfg, prmm, None)


# ---- finding 7: the world of mu has the tag of make_worlds.sh and the same friction ----------
def test_world_tag_is_that_of_make_worlds():
    # make_worlds.sh: the text of mu without the dot
    assert [worlds.mu_tag(m) for m in (0.7, 0.3, 0.25, 0.35, 1.0)] == ["07", "03", "025", "035", "10"]


def test_world_with_other_friction_stops_the_launch(tmp_path):
    (tmp_path / "metadata.json").write_text(json.dumps({"params": {"friction": 0.2}}))
    with pytest.raises(RuntimeError, match="friction"):
        worlds.check_friction(str(tmp_path), 0.25)
    worlds.check_friction(str(tmp_path), 0.2)


# ---- finding 9: NaN cells are lethal ---------------------------------------------------------
def test_nan_slope_is_blocked_and_fails_the_tilt_check():
    assert tl.static_blocked(np.array([np.nan, 0.0]), np.array([0.0, 0.0]), np.array([0.7, np.nan]), 1.25).all()
    assert not tl.static_blocked(np.array([0.0]), np.array([0.0]), np.array([0.7]), 1.25).any()
    n = 4
    t = tl.Table(di=np.zeros(n, int), dj=np.arange(n), c=np.ones(n), s=np.zeros(n), kd=np.zeros(n),
                 ds=np.full(n, 0.1), starts=np.array([0]))
    P = tl.Params(m_min=1.0, m_safe=1.5, lam=0.5, w=1.0, veh=BOX, start_exempt_m=0.0)
    zx = np.zeros((n, 1))
    zx[2, 0] = np.nan
    cf = SimpleNamespace(rows=n, cols=1, zx=zx, zy=np.zeros((n, 1)), mu=np.full((n, 1), 0.7), v2=0.0,
                         tilt=P, tilt_exempt=None)
    valid, cost = tl.check(cf, 0, 0, t, np.ones(1, bool), np.zeros(1))
    assert not valid[0] and np.isfinite(cost).all()


def test_nan_rho_is_lethal_in_the_footprint_check():
    from test_footprint import I0, J0, RES, V, Field, straight
    t = fp.table(straight(), fp.make("underbody", "box", V, 0.1), RES, 0.01, False)
    t.interp = (np.zeros(len(t.psi), int), np.zeros(len(t.psi)))
    f = Field()
    assert not fp.lethal(f, I0, J0, t)[0]
    f = Field()
    f.worst[J0, I0 + 5] = np.nan             # under the centre line, 0.5 m ahead
    assert fp.lethal(f, I0, J0, t)[0]


def test_nan_rho_blocks_the_heuristic():
    # a NaN cell is lethal, as a cell below tau_lethal: the block takes the lowest multiplier of
    # its other cells (before, one NaN cell made the block NaN, and nothing behind it was reached)
    n, k = 40, 4
    phi = lambda r: np.clip((1.5 - r) / 0.6, 0.0, 1.0)
    for bad, behind_reachable in ((np.nan, True), (0.5, True)):
        worst = np.full((n, n), 3.0)
        worst[::k, 20:24] = bad               # one bad cell in each block of a wall one block wide
        cf = SimpleNamespace(cell_m=0.1, source="worst", worst=worst, tau_lethal=1.5, w=4.0, phi=phi)
        h = heuristic.coarse_cost_to_go(cf, (2, 2), k * 0.1)
        assert math.isfinite(h[2, 35]) == behind_reachable       # h[j, i]
    worst = np.full((n, n), 3.0)
    worst[:, 20:24] = np.nan                  # a full wall of NaN cells
    cf = SimpleNamespace(cell_m=0.1, source="worst", worst=worst, tau_lethal=1.5, w=4.0, phi=phi)
    h = heuristic.coarse_cost_to_go(cf, (2, 2), k * 0.1)
    assert math.isfinite(h[2, 10]) and math.isinf(h[2, 35])


# ---- findings 10 and 11: [fixed] values in plan_time.png, mean tilt exposure without None ----
def test_plan_time_groups_read_fixed_parameters():
    pytest.importorskip("matplotlib")
    from lattice_loop_gz import sweep_plots
    row = {"window_m": None, "_params": {"costfield.geometric_check": False, "window_m": 30}}
    assert not sweep_plots.checks_on(row) and sweep_plots.param(row, "window_m") == 30
    assert sweep_plots.checks_on({"_params": {}})


def test_mean_leaves_out_runs_without_the_metric():
    from lattice_loop_gz import sweep_report
    assert sweep_report._mean([2.0, 4.0]) == 3.0
    assert sweep_report._mean([]) is None


# ---- decision 3a (finding 8): the tilt part of the heuristic is a lower bound ----------------
def _ends(a_max, reverse=True):
    import dataclasses
    angles = np.array([0.0, 0.4636, 0.7854, 1.1071, 1.5708, 2.0344, 2.3562, 2.6779, 3.1416,
                       -2.6779, -2.3562, -2.0344, -1.5708, -1.1071, -0.7854, -0.4636])
    motion = SimpleNamespace(angles=angles, res=0.1, all_batches=lambda: [])
    return dataclasses.replace(tl.EndPoses.from_motion(motion, BOX, 1.0, reverse), a_max=a_max)


def _field(zx, zy, mu, a_max, lam=0.5):
    P = tl.Params(m_min=1.0, m_safe=1.5, lam=lam, w=1.0, veh=BOX, start_exempt_m=0.5)
    return SimpleNamespace(rows=zx.shape[0], cols=zx.shape[1], zx=zx, zy=zy, mu=mu, tilt=P, tilt_ends=_ends(a_max))


def _brute(cf):
    """Blocked: at every end pose, the margin fails for every sampled a_y in [-a_max, a_max]."""
    ep, P = cf.tilt_ends, cf.tilt
    out = np.ones((cf.rows, cf.cols), bool)
    for j in range(cf.rows):
        for i in range(cf.cols):
            for c, s, di, dj in zip(ep.c, ep.s, ep.di, ep.dj):
                r, cc = j + dj, i + di
                if not (0 <= r < cf.rows and 0 <= cc < cf.cols):
                    continue
                ay = np.linspace(-ep.a_max, ep.a_max, 201)
                m = tl.margin(cf.zx[r, cc], cf.zy[r, cc], cf.mu[r, cc], c, s, ay, BOX)
                if (m >= P.m_lethal).any():
                    out[j, i] = False
                    break
    return out


def test_heuristic_blocks_only_where_no_end_pose_passes():
    rng = np.random.default_rng(3)
    n = 30
    ang = np.radians(rng.uniform(20, 60, (n, n)))       # steep, so that many cells are near the limit
    d = rng.uniform(0, 2 * np.pi, (n, n))
    zx, zy = np.tan(ang) * np.cos(d), np.tan(ang) * np.sin(d)
    mu = np.full((n, n), 0.7)
    cf = _field(zx, zy, mu, a_max=3.0)
    got = tl.heuristic_blocked(cf, 0, n)
    want = _brute(cf)
    assert 0 < want.sum() < n * n
    assert not (got & ~want).any()                    # never blocks a cell where an end pose passes
    assert (got == want).mean() > 0.99                # the sampled a_y misses only a few edge cases
    # in bands (as coarse_cost_to_go reads it): the same cells
    assert (np.vstack([tl.heuristic_blocked(cf, r, r + 7) for r in range(0, n, 7)]) == got).all()


def test_turn_case_of_finding_8_is_not_blocked():
    # 33 deg side slope at mu 0.7: at rest m = 1.08 < m_lethal 1.25 (the old rule blocked it), but a
    # turn with a_y = -2 m/s^2 gives m = 1.72
    n = 24
    t = math.tan(math.radians(33.0))
    zx, zy, mu = np.zeros((n, n)), np.full((n, n), t), np.full((n, n), 0.7)
    assert tl.static_blocked(zx, zy, mu, 1.25).all()
    assert not tl.heuristic_blocked(_field(zx, zy, mu, a_max=2.0), 0, n).any()
    # the same slope with no lateral acceleration (a_max 0) is blocked
    assert tl.heuristic_blocked(_field(zx, zy, mu, a_max=0.0), 0, n)[10:14, 10:14].all()


def test_cg_off_the_map_fails_and_nan_is_blocked():
    n = 24
    zx, zy, mu = np.zeros((n, n)), np.zeros((n, n)), np.full((n, n), 0.7)
    assert not tl.heuristic_blocked(_field(zx, zy, mu, 0.0), 0, n).any()      # flat: nothing blocked
    zx[:] = np.nan
    assert tl.heuristic_blocked(_field(zx, zy, mu, 0.0), 0, n).all()


# ---- decision 2b (finding 2): the limit rule with the vehicle in motion ----------------------
def _monitor():
    rm = pytest.importorskip("lattice_loop.run_monitor")
    m = rm.RunMonitor.__new__(rm.RunMonitor)
    m.t_goal, m.max_sim, m.progress_time, m.stuck_time = None, 300.0, 40.0, 10.0
    m.limit_time, m.limit_streak = 2.0, 3.0
    m.slow_since = m.cap_since = m.limit_rule = None
    m.best_goal_d = (math.inf, 0.0)
    m.outcome = None
    m.log_stop = lambda s, kind: None

    def finish(o):
        m.outcome = o
        raise SystemExit
    m.finish = finish
    return m


def _drive(m, statuses, v=1.5):
    """Ticks at 20 Hz with the vehicle at speed v, getting nearer to the goal; the outcome and when."""
    for n, st in enumerate(statuses):
        t = n * 0.05
        s = {'t': t, 'v': v, 'roll': 0.0, 'pitch': 0.0}
        try:
            m.check(s, SimpleNamespace(status=st, goal_distance_m=1000.0 - 2 * t), SimpleNamespace(v_cmd=v))
        except SystemExit:
            return m.outcome, round(t, 2)
    return None, None


def test_limit_streak_while_moving():
    assert _drive(_monitor(), ['expansion_cap'] * 100) == ('limit', 3.0)
    m = _monitor()
    _drive(m, ['expansion_cap'] * 100)
    assert m.limit_rule == 'streak'
    # one tick with a plan starts the count again; the longest streak of a goal run was 2.7 s
    assert _drive(_monitor(), (['expansion_cap'] * 55 + ['frontier']) * 10) == (None, None)
    # stopped at the limit: the rule of limit_time_s (2 s) comes first
    m = _monitor()
    assert _drive(m, ['expansion_cap'] * 100, v=0.0) == ('limit', 2.0)
    assert m.limit_rule == 'stopped'


def test_coarse_heuristic_reads_the_tilt_blocking_in_chunks():
    # 50 rows: the chunks of 10 blocks of 4 rows (40 rows) do not divide them
    n, k = 50, 4
    zx, zy, mu = np.zeros((n, 60)), np.zeros((n, 60)), np.full((n, 60), 0.7)
    # a wall that the tilt check never passes, wider than 2 a2: a rear axle in its middle has the CG
    # in the wall at each yaw (in a narrow wall the CG of an end pose can be outside of it)
    zx[:, 15:40] = np.nan
    cf = _field(zx, zy, mu, a_max=2.0)
    cf.cell_m, cf.source, cf.worst, cf.tau_lethal, cf.w = 0.1, "worst", np.full((n, 60), 3.0), 1.5, 4.0
    cf.phi = lambda r: np.clip((1.5 - r) / 0.6, 0.0, 1.0)
    h = heuristic.coarse_cost_to_go(cf, (2, 2), k * 0.1)
    assert math.isfinite(h[2, 10]) and math.isfinite(h[47, 10])
    assert math.isinf(h[2, 50]) and math.isinf(h[47, 50])
    zx[:, 15:40] = 0.0
    assert math.isfinite(heuristic.coarse_cost_to_go(cf, (2, 2), k * 0.1)[47, 50])
