"""Checks that pin the conventions and the claims in plan.md. Run: .venv/bin/python -m pytest -q"""

import math

import numpy as np
import pytest

from ssp import lattice, vehicle
from ssp.config import load
from ssp.costfield import CostField
from ssp.lattice import psi_to_theta, theta_to_psi
from ssp.search import escapes, plan
from ssp.sim import build_world, run


def metrics(scenario, *overrides):
    return run(load(scenario, list(overrides)), keep_traces=False)["metrics"]


# ---- frames and vehicle -----------------------------------------------------------------
def test_heading_convention():
    # psi: 0 = +y (screen up), clockwise. theta (Nav2): 0 = +x, counter-clockwise.
    assert theta_to_psi(math.pi / 2) == pytest.approx(0.0)      # +y
    assert theta_to_psi(0.0) == pytest.approx(90.0)             # +x is psi 90 (clockwise)
    assert theta_to_psi(math.pi) == pytest.approx(270.0)        # -x
    assert float(psi_to_theta(90.0)) == pytest.approx(0.0)


def test_turning_radius():
    v = load("wall_door")["vehicle"]
    assert vehicle.kinematic_radius(v) == pytest.approx(2.04178 / math.tan(math.radians(20)))   # 5.6097 m
    # Inner-wheel reading of delta_max: rear-axle radius L cot(delta_i) + B/2 (Wong Fig. 5.2).
    vi = {**v, "max_steer_is": "inner_wheel"}
    assert vehicle.kinematic_radius(vi) == pytest.approx(2.04178 / math.tan(math.radians(20)) + 0.6)


def test_understeer_and_steady_state_radius():
    v = load("wall_door")["vehicle"]
    # Placeholders are Wong's Example 5.1 car, for which Wong gets K_us = 0.016 rad.
    assert vehicle.understeer_coefficient(v) == pytest.approx(0.016, abs=2e-4)
    vs = vehicle.speed_mps(v)
    expect = (2.04178 + vehicle.understeer_coefficient(v) * vs ** 2 / 9.81) / math.radians(20)   # Wong Eq. 5.17
    assert vehicle.steady_state_radius(v) == pytest.approx(expect)
    with pytest.raises(ValueError):            # oversteer above the critical speed: no steady turn
        vehicle.steady_state_radius({**v, "cornering_stiffness_front_n_per_rad": 1e6, "speed_kmh": 200.0})


def test_lateral_limits():
    v = load("wall_door")["vehicle"]
    a_t = 0.6 / 0.7 * 9.81                     # (s/2) / h * g, Rill Eq. 9.62
    assert vehicle.rollover_accel(v) == pytest.approx(a_t)
    assert vehicle.lateral_accel_limit(v, 0.7) == pytest.approx(0.7 * 9.81)   # slides before it rolls
    assert vehicle.lateral_accel_limit(v, 1.0) == pytest.approx(a_t)          # rolls before it slides


# ---- lattice ----------------------------------------------------------------------------
def test_lattice_turns_and_partition():
    cfg = load("wall_door")
    m, paths = lattice.load(cfg)
    assert m.turn_check() == []                        # every bin has a left and a right turn
    for b in m.bins:
        for n, p in enumerate(b.prims):
            assert b.ds[b.prim_of == n].sum() == pytest.approx(p.length_m, abs=1e-3)


def test_lattice_radii_follow_the_geometric_check():
    v = load("wall_door")["vehicle"]
    radii = lambda *ov: lattice.turning_radii(load("wall_door", list(ov)))
    assert radii() == [round(vehicle.kinematic_radius(v), 4)]                      # today's lattice
    assert radii('costfield.geometric_model="steady_state"') == [round(vehicle.steady_state_radius(v), 4)]
    assert radii("costfield.geometric_check=false") == [3.0, round(vehicle.dynamic_radius(v, 0.7), 4)]
    assert radii("costfield.dynamic_check=false") == radii()                       # dynamic only filters
    # When rollover binds harder than steering (CG at 2 m), its radius is added so the vehicle can turn.
    assert radii("vehicle.cg_height_m=2.0")[-1] == pytest.approx(5.5556 ** 2 / (0.3 * 9.81), abs=1e-2)


@pytest.mark.parametrize("ov", [[], ['costfield.geometric_model="steady_state"'],
                                ["costfield.geometric_check=false"], ["vehicle.cg_height_m=2.0"]])
def test_merged_lattice_turns_from_every_bin(ov):
    cfg = load("wall_door", ov)
    m, paths = lattice.load(cfg)
    assert len(paths) == len(lattice.turning_radii(cfg))
    assert m.turn_check() == []
    assert len(m.prims) == len({p.id for p in m.prims.values()})
    for b in m.bins:
        assert sum(not p.is_arc for p in b.prims) == 1  # one straight per bin


# ---- cost field -------------------------------------------------------------------------
@pytest.fixture(scope="module")
def terrain_world():
    return build_world(load("terrain_0100_sw_ne", ['costfield.map_source="heading"']))


def test_interpolation_hits_data_and_is_180_periodic(terrain_world):
    cf = terrain_world.cf
    r, c = np.array([500, 123]), np.array([500, 777])
    for n, h in enumerate(cf.H):
        idx, w = cf.interp_params(np.full(2, h))
        lg, lr = cf.channels_heading(r, c, idx, w)
        expect = cf.LG[n, r, c] if h < 180 else cf.LG[0, r, c]   # 180 wraps to 0 (psi mod 180)
        assert np.allclose(lg, expect)
    for psi in (10.0, 75.0, 120.0):
        a = cf.rho(r, c, psi_deg=np.full(2, psi))
        b = cf.rho(r, c, psi_deg=np.full(2, psi + 180.0))
        assert np.allclose(a, b)


def test_lambda_zero_costs_length(terrain_world):
    cf, m = terrain_world.cf, terrain_world.motion
    assert cf.lam == 0.0 and cf.tau_lethal == cf.tau_safe
    for k in range(m.N):
        valid, cost = cf.evaluate(300, 300, m.bins[k])
        lengths = np.array([p.length_m for p in m.bins[k].prims])
        assert np.allclose(cost[valid], lengths[valid], atol=1e-3)   # phi = 0 on every allowed cell


def test_friction_patch_forbids_tight_arcs():
    w = build_world(load("wall_door"))
    m, cf = w.motion, w.cf
    i, j = int(45 / m.res), int(12 / m.res)            # inside the mu = 0.4 gravel patch
    for k in range(m.N):
        valid, _ = cf.evaluate(i, j, m.bins[k])
        for ok, p in zip(valid, m.bins[k].prims):
            # v^2 / R at R = 5.6-5.7 m is about 5.5 m/s^2 > 0.4 g = 3.9 m/s^2
            assert ok == (not p.is_arc)


def _validity(*overrides, scenario="wall_door", at=(10.0, 45.0)):
    """Validity of every primitive of every bin at one cell, with each primitive's radius."""
    w = build_world(load(scenario, list(overrides)))
    i, j = int(at[0] / w.motion.res), int(at[1] / w.motion.res)
    out = []
    for b in w.motion.bins:
        valid, _ = w.cf.evaluate(i, j, b)
        out += [(bool(ok), p) for ok, p in zip(valid, b.prims)]
    return w, out


def test_checks_off_allow_every_turn():
    _, rows = _validity("costfield.geometric_check=false", "costfield.dynamic_check=false")
    assert all(ok for ok, _ in rows)                   # open ground, mu = 0.7: nothing else forbids


@pytest.mark.parametrize("model", ["kinematic", "steady_state"])
def test_geometric_check_rejects_turns_tighter_than_the_model(model):
    # With the check on, the lattice is built at the model's radius, so nothing is tighter. Check the
    # cell test itself on the free (3 m) lattice, as a guard for any set that is tighter.
    base = ["costfield.geometric_check=false", "costfield.dynamic_check=false"]
    w = build_world(load("wall_door", base))
    on = load("wall_door", base + ["costfield.geometric_check=true", f'costfield.geometric_model="{model}"'])
    cf = CostField(w.prmm, on["costfield"], w.friction, on["vehicle"])
    cf.prepare(w.motion)
    R = vehicle.geometric_radius(on["vehicle"], model)
    i, j = int(10 / w.motion.res), int(45 / w.motion.res)
    for b in w.motion.bins:
        valid, _ = cf.evaluate(i, j, b)
        for ok, p in zip(valid, b.prims):
            assert ok == (not p.is_arc or p.radius_m >= R * (1 - 1e-3)), (p.id, p.radius_m)


def test_dynamic_check_rejects_turns_that_slide():
    w, rows = _validity("costfield.geometric_check=false")
    a_lim = 0.7 * 9.81                                 # mu g binds: below a_y^T = 8.41 m/s^2
    v2 = vehicle.speed_mps(w.cfg["vehicle"]) ** 2
    for ok, p in rows:
        if p.is_arc and abs(v2 / p.radius_m - a_lim) > 0.05:   # skip arcs within rounding of the limit
            assert ok == (v2 / p.radius_m <= a_lim), (p.id, p.radius_m)


def test_dynamic_check_rejects_turns_that_roll_over():
    # CG at 2 m: a_y^T = 0.3 g = 2.94 m/s^2, below mu g, so rollover binds on mu = 0.7 ground.
    w, rows = _validity("costfield.geometric_check=false", "vehicle.cg_height_m=2.0")
    assert w.cf.a_rollover == pytest.approx(0.3 * 9.81)
    v2 = vehicle.speed_mps(w.cfg["vehicle"]) ** 2
    for ok, p in rows:   # the "dynamic" lattice set is now at R = v^2 / a_y^T = 10.5 m; its arcs pass
        if p.is_arc and abs(v2 / p.radius_m - w.cf.a_rollover) > 0.05:
            assert ok == (v2 / p.radius_m <= w.cf.a_rollover), (p.id, p.radius_m)
    b = w.motion.bins[0]
    arc = min((p for p in b.prims if p.is_arc), key=lambda p: p.radius_m)
    rows_detail = w.cf.edge_detail(100, 450, arc, b)
    assert all(r["a_lim_by"] == "rollover" and r["over_accel"] for r in rows_detail if r["inside"] and r["R_m"])


def test_lateral_limits_scenario():
    on = metrics("lateral_limits")
    no_dyn = metrics("lateral_limits", "costfield.dynamic_check=false")
    off = metrics("lateral_limits", "costfield.geometric_check=false", "costfield.dynamic_check=false")
    ss = metrics("lateral_limits", 'costfield.geometric_model="steady_state"')
    v = load("lateral_limits")["vehicle"]
    for m in (on, no_dyn, off, ss):
        assert m["success"]
    assert on["length_slide_m"] == on["length_rollover_m"] == on["length_tighter_than_model_m"] == 0.0
    assert no_dyn["length_slide_m"] > 0 and no_dyn["length_m"] < on["length_m"]   # turns on the clay
    assert off["min_radius_driven_m"] < vehicle.kinematic_radius(v)
    assert ss["min_radius_driven_m"] >= vehicle.steady_state_radius(v) * (1 - 1e-3)


def test_heuristic_is_a_lower_bound():
    cfg = load("wall_door", ['costfield.map_source="heading"', "planner.window_m=200"])
    w = build_world(cfg)
    r = plan(w.motion, w.cf, w.h2d, w.start, w.goal_ij, cfg["planner"], trace=False)
    assert r.status == "goal"
    i, j, _ = w.start
    h = max(w.h2d[j, i], math.hypot(i - w.goal_ij[0], j - w.goal_ij[1]) * w.motion.res)
    assert h <= r.g[-1] + 1e-9


# ---- scenarios --------------------------------------------------------------------------
def test_wall_door():
    head = metrics("wall_door", 'costfield.map_source="heading"')
    worst = metrics("wall_door", 'costfield.map_source="worst"')
    assert head["success"] and worst["success"]
    assert head["exploit_length_m"] > 0.9               # crosses the 1 m wall through the door
    assert head["length_m"] < 50 < 90 < worst["length_m"]   # door vs the way round
    for m in (head, worst):
        assert m["length_rho_true_lt_tau_safe_m"] == 0.0


def test_risk_band_is_monotone_in_lambda():
    runs = [metrics("risk_band", f"costfield.risk_lambda={lam}") for lam in (0.0, 0.25, 0.5, 0.75, 1.0)]
    assert all(r["success"] for r in runs)
    lengths = [r["length_m"] for r in runs]
    margins = [r["min_rho_true"] for r in runs]
    assert all(a >= b - 1e-9 for a, b in zip(lengths, lengths[1:]))
    assert all(a >= b - 1e-9 for a, b in zip(margins, margins[1:]))
    assert runs[0]["length_rho_true_lt_tau_safe_m"] == 0.0     # lambda = 0: no risk taken
    assert runs[-1]["length_rho_true_lt_tau_safe_m"] > 0.0     # lambda = 1: crosses the band


@pytest.mark.parametrize("scenario", ["terrain_0100_sw_ne", "terrain_0100_nw_se"])
@pytest.mark.parametrize("source", ["worst", "heading"])
def test_terrain_no_risk_is_safe(scenario, source):
    m = metrics(scenario, f'costfield.map_source="{source}"')
    assert m["success"]
    assert m["length_rho_true_lt_tau_safe_m"] == 0.0


def test_deterministic():
    a = metrics("terrain_0100_sw_ne", 'costfield.map_source="heading"')
    b = metrics("terrain_0100_sw_ne", 'costfield.map_source="heading"')
    # plan_time_* and plan_over_drive_ratio_max are wall times (changed 2026-11-27, see docs/vendored-code.md)
    keys = [k for k in a if not k.startswith("plan_time") and k != "plan_over_drive_ratio_max"]
    assert {k: a[k] for k in keys} == {k: b[k] for k in keys}


# ---- added 2026-10-01: reverse, wall tests 2 and 3 -----------------------------------------
def test_reverse_escapes_a_dead_end():
    # 20 m window, no dead-end check: going forward the vehicle drives into a pocket it cannot leave.
    base = ['costfield.map_source="worst"', "planner.window_m=20", "planner.escape_check_m=0"]
    fwd = metrics("terrain_0100_nw_se", *base, "planner.allow_reverse=false")
    rev = metrics("terrain_0100_nw_se", *base, "planner.allow_reverse=true")
    assert fwd["outcome"] == "no_path"
    assert rev["success"] and rev["reverse_length_m"] > 0 and rev["gear_changes"] > 0
    assert rev["length_rho_true_lt_tau_safe_m"] == 0.0


def test_reverse_successor_faces_backwards():
    cfg = load("wall_door", ["planner.allow_reverse=true", "planner.window_m=200"])
    w = build_world(cfg)
    # Start facing away from the goal (psi 180) in open ground: whatever it does, the plan is valid,
    # and every reverse step ends facing opposite to its primitive's end heading.
    i, j, _ = w.start
    k0 = int(np.argmin(np.abs(((w.motion.psi - 180.0) + 180) % 360 - 180)))
    r = plan(w.motion, w.cf, w.h2d, (i, j, k0), w.goal_ij, cfg["planner"], trace=False)
    assert r.status == "goal"
    for n, (p, rv) in enumerate(zip(r.prims, r.reverse)):
        expect = (p.ek + w.motion.N // 2) % w.motion.N if rv else p.ek
        assert r.nodes[n + 1][2] == expect


def test_wall_door_diagonal():
    head = metrics("wall_door_diagonal", 'costfield.map_source="heading"')
    worst = metrics("wall_door_diagonal", 'costfield.map_source="worst"')
    assert head["success"] and head["exploit_length_m"] > 0.9 and head["length_m"] < 60
    assert worst["success"] and worst["length_m"] > 80 and worst["exploit_length_m"] == 0.0


def test_wall_doors_risk_picks_doors_by_lambda():
    # lambda thresholds: rho 1.4 at >= 0.17, 1.2 at >= 0.5, 1.0 at >= 0.83 (tau_safe 1.5, tau_min 0.9)
    expect_min_rho = {0.0: 3.39, 0.25: 1.4, 0.6: 1.2, 0.9: 1.0}
    lengths = []
    for lam, rho in expect_min_rho.items():
        m = metrics("wall_doors_risk", f"costfield.risk_lambda={lam}")
        assert m["success"]
        assert m["min_rho_true"] == pytest.approx(rho, abs=0.01)
        lengths.append(m["length_m"])
    assert lengths == sorted(lengths, reverse=True)      # riskier door, shorter path


# ---- added 2026-10-22: dead-end check on window-edge local goals ----------------------------
DEAD_END = ['costfield.map_source="worst"', "planner.window_m=10"]


def test_dead_end_check_avoids_traps():
    # 10 m window: the best window exit leads into a pocket the vehicle cannot turn around in.
    off = metrics("terrain_0100_sw_ne", *DEAD_END, "planner.escape_check_m=0")
    on = metrics("terrain_0100_sw_ne", *DEAD_END, "planner.escape_check_m=30")
    assert off["outcome"] == "no_path"
    assert on["success"] and on["dead_ends_rejected"] > 0


def test_trapped_nodes_have_no_way_out():
    cfg = load("terrain_0100_sw_ne", DEAD_END + ["planner.escape_check_m=30"])
    w = build_world(cfg)
    rec = run(cfg, world=w, keep_traces=False)
    trapped = set()                    # replay the run's plans to collect the pockets it proved
    for p in rec["plans"]:
        plan(w.motion, w.cf, w.h2d, tuple(p["start"]), w.goal_ij, cfg["planner"], trace=False, trapped=trapped)
    assert trapped
    # Membership is exact: from any trapped node, even a whole-map search finds no way out.
    pc = dict(cfg["planner"], window_m=300.0, escape_check_m=0.0)
    for node in sorted(trapped)[:: max(1, len(trapped) // 25)]:
        assert plan(w.motion, w.cf, w.h2d, node, w.goal_ij, pc, trace=False).status == "no_path"
    # And the check agrees with itself: a trapped node does not escape.
    node = sorted(trapped)[0]
    assert not escapes(w.motion, w.cf, node, 30.0, False, w.goal_ij, 5.0, set(), 20000)


# ---- added 2026-10-22: small windows with reverse ----------------------------------------------
@pytest.mark.parametrize("scenario,source", [("terrain_0100_sw_ne", "worst"),      # was a reverse-in, drive-out loop
                                              ("terrain_0100_nw_se", "heading")])   # was a loop beside the goal
def test_small_window_with_reverse_reaches_the_goal(scenario, source):
    m = metrics(scenario, f'costfield.map_source="{source}"', "planner.window_m=10",
                "planner.escape_check_m=30", "planner.allow_reverse=true")
    assert m["success"]


def test_goal_inside_window_may_be_reached_outside_it():
    # 10 m window, start 2 m from the goal but facing away: the turn back needs more room than the
    # window. The plan must still end at the goal, not at the window's edge.
    cfg = load("lateral_limits", ["planner.window_m=10"])
    w = build_world(cfg)
    gi, gj = w.goal_ij
    k = int(np.argmin(np.abs(((w.motion.psi - 180.0) + 180) % 360 - 180)))   # facing -y, away from it
    r = plan(w.motion, w.cf, w.h2d, (gi, gj - 20, k), w.goal_ij, cfg["planner"], trace=False)
    assert r.status == "goal"


# ---- added 2026-10-22: parameter sweeps -----------------------------------------------------------
def test_sweep_grid_skips_the_model_without_the_geometric_check():
    from ssp import sweep
    ps = sweep.combos(sweep.GRID)
    # model only with the check on; x speed x mu; both checks off only at the reference point
    assert len(ps) == 2 * 3 * 3 * (1 + 2) * 2 * 2 * 3 * 3 - 2 * 3 * 3 * 2 * 8
    assert len(sweep.combos(sweep.GRID, all_unchecked=True)) == 2 * 3 * 3 * (1 + 2) * 2 * 2 * 3 * 3
    assert all(p["radius_model"] == "free" for p in ps if not p["geometric_check"])
    assert "costfield.geometric_model" not in sweep.overrides(ps[0], sweep.GRID)
    # mu sets the ground and the lattice's design friction together.
    o = sweep.overrides(ps[0], sweep.GRID)
    assert o["scenario.friction.default_mu"] == o["lattice.design_mu"]


def test_frontier_keeps_only_undominated_runs():
    from ssp import sweep
    rows = [dict(success=True, geometric_check=True, dynamic_check=True, length_m=L, risk_exposure_m=R,
                 plan_time_p95_s=T) for L, R, T in [(100, 0, 0.1), (90, 1, 0.1), (95, 2, 0.1), (100, 0, 0.2)]]
    rows.append(dict(rows[1], dynamic_check=False, length_m=50))    # infeasible: not a candidate
    assert [r["length_m"] for r in sweep.frontier(rows)] == [100, 90]


def test_random_pairs_are_in_different_quadrants():
    from ssp import sweep
    for p in sweep.sample_pairs("terrain_0100_sw_ne", {}, 3, 0, 40.0, 2.0, 3.0):
        assert p["start_quadrant"] != p["goal_quadrant"]
        assert math.hypot(p["goal_x_m"] - p["start_x_m"], p["goal_y_m"] - p["start_y_m"]) >= 40.0
