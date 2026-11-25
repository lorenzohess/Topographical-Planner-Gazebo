"""The tilt check (tilt.py): the slope layer, the margin, and the check of primitives."""

import math
from types import SimpleNamespace

import numpy as np
import pytest

from lattice_loop import tilt as tl

RES = 0.1
G = 9.81
# ssp's vehicle.toml (the deck's placeholder vehicle) and the Gazebo box vehicle (maps.LOOP_OVERRIDES)
DECK = tl.Vehicle(h=0.7, track=1.2, a1=0.94943, a2=2.04178 - 0.94943)
BOX = tl.Vehicle(h=0.6139, track=1.2, a1=1.1069, a2=2.04178 - 1.1069)


# ---- slope layer ----------------------------------------------------------------------------
def test_plane_is_fitted_exactly_also_at_the_edges():
    rows, cols = 57, 43
    yy, xx = np.mgrid[0:rows, 0:cols] * RES
    z = 0.3 * xx - 0.7 * yy + 5.0
    zx, zy = tl.fit_slopes(z, RES, 1.0, band=16)
    assert np.allclose(zx, 0.3, atol=1e-5) and np.allclose(zy, -0.7, atol=1e-5)


def test_frame_columns_are_x_rows_are_y():
    yy, xx = np.mgrid[0:40, 0:40] * RES
    zx, zy = tl.fit_slopes(np.asarray(xx), RES, 0.5)
    assert np.allclose(zx, 1.0, atol=1e-5) and np.allclose(zy, 0.0, atol=1e-5)
    zx, zy = tl.fit_slopes(np.asarray(yy), RES, 0.5)
    assert np.allclose(zx, 0.0, atol=1e-5) and np.allclose(zy, 1.0, atol=1e-5)


def test_bands_give_the_same_result():
    z = np.random.default_rng(1).normal(size=(90, 70)).cumsum(0).cumsum(1) * 0.01
    a = tl.fit_slopes(z, RES, 1.0, band=1000)
    b = tl.fit_slopes(z, RES, 1.0, band=13)
    assert np.allclose(a[0], b[0], atol=1e-5) and np.allclose(a[1], b[1], atol=1e-5)


# ---- margin ---------------------------------------------------------------------------------
def at(deg, yaw_deg, mu=0.7, a_y=0.0, veh=BOX, slope_dir_deg=0.0):
    """Margins on a plane rising toward slope_dir_deg at deg, vehicle facing yaw_deg."""
    t = math.tan(math.radians(deg))
    p, q = t * math.cos(math.radians(slope_dir_deg)), t * math.sin(math.radians(slope_dir_deg))
    c, s = math.cos(math.radians(yaw_deg)), math.sin(math.radians(yaw_deg))
    return [float(m) for m in tl.margins(p, q, mu, c, s, a_y, veh)]


def test_flat_ground_gives_models_2_and_3():
    for a_y in (2.0, -5.0):
        slide, side, back, fwd = at(0.0, 30.0, mu=0.5, a_y=a_y)
        assert math.isclose(slide, 0.5 * G / abs(a_y), rel_tol=1e-6)
        assert math.isclose(side, BOX.track / 2 / BOX.h * G / abs(a_y), rel_tol=1e-6)
        assert math.isinf(back) and math.isinf(fwd)


@pytest.mark.parametrize("veh,angles", [(DECK, (35.0, 40.6, 57.3, 53.6)), (BOX, (35.0, 44.3, 56.7, 61.0))])
def test_static_angles(veh, angles):
    slide, side, back, fwd = angles
    a = tl.static_angles(veh, 0.7)
    assert [round(a[k], 1) for k in tl.LIMITS] == [slide, side, back, fwd]
    # m = 1 at those angles: up the slope (tip back), down it (tip forward), across it (side tip)
    assert math.isclose(at(slide, 0.0, veh=veh)[0], 1.0, abs_tol=2e-3)
    assert math.isclose(at(back, 0.0, mu=9, veh=veh)[2], 1.0, abs_tol=2e-3)
    assert math.isclose(at(fwd, 180.0, mu=9, veh=veh)[3], 1.0, abs_tol=2e-3)
    assert math.isclose(at(side, 90.0, mu=9, veh=veh)[1], 1.0, abs_tol=2e-3)


def test_turn_and_cross_slope_add_when_the_outer_side_is_downhill():
    # facing +x on a plane rising toward +y: the left side is up
    pitch, roll = tl.attitude(0.0, math.tan(math.radians(10)), 1.0, 0.0)
    assert abs(pitch) < 1e-9 and math.isclose(math.degrees(roll), 10.0, rel_tol=1e-6)
    left = at(10.0, 0.0, a_y=+3.0, slope_dir_deg=90.0)      # left turn: outer side (right) downhill
    right = at(10.0, 0.0, a_y=-3.0, slope_dir_deg=90.0)
    assert left[0] < right[0] and left[1] < right[1]


def test_reverse_up_equals_forward_down():
    # the same facing direction and a_x = 0: only the way the vehicle faces counts
    up = at(15.0, 0.0)      # facing up the slope
    down = at(15.0, 180.0)  # facing down
    assert math.isinf(up[3]) and math.isinf(down[2]) and up[0] == pytest.approx(down[0])


# ---- the check of primitives ----------------------------------------------------------------
N = 120
I0 = J0 = N // 2


def arc(radius_m, left=True, length_m=2.0):
    """A primitive along +x turning at radius_m (cells, theta)."""
    s = np.linspace(0.0, length_m, 41)
    k = (1 if left else -1) / radius_m
    th = k * s
    x = np.where(abs(k) > 0, np.sin(th) / k, s)
    y = np.where(abs(k) > 0, (1 - np.cos(th)) / k, 0)
    return SimpleNamespace(pts=np.c_[x / RES, y / RES, th])


def field(slope_deg=0.0, slope_dir_deg=0.0, mu=0.7, v=20 / 3.6, lam=0.0, m_min=1.0, m_safe=1.5, veh=BOX):
    t = math.tan(math.radians(slope_deg))
    f = SimpleNamespace(rows=N, cols=N, v2=v * v, tilt_exempt=None,
                        zx=np.full((N, N), t * math.cos(math.radians(slope_dir_deg)), np.float32),
                        zy=np.full((N, N), t * math.sin(math.radians(slope_dir_deg)), np.float32),
                        mu=np.full((N, N), mu, np.float32))
    f.tilt = tl.Params(m_min, m_safe, lam, 4.0, veh, 0.5)
    return f


def evaluate(f, prims, reverse=False):
    t = tl.table(SimpleNamespace(prims=prims), f.tilt.veh, RES, reverse)
    return tl.check(f, I0, J0, t, np.ones(len(prims), bool), np.zeros(len(prims)))


def test_flat_ground_with_margin_one_is_the_dynamic_check():
    for mu in (0.3, 0.5, 0.7):
        for kmh in (5, 10, 20, 30):
            v = kmh / 3.6
            a_lim = min(mu * G, BOX.track / 2 / BOX.h * G)
            radii = [3.0, 5.61, 8.0, 15.0, 40.0]
            valid, _ = evaluate(field(mu=mu, v=v, m_safe=1.0), [arc(r) for r in radii])
            expect = [v * v / r <= a_lim * (1 + 1e-4) for r in radii]
            assert list(valid) == expect, (mu, kmh)


def test_cross_slope_lethal_at_lambda_0_risky_at_lambda_half():
    # 20 deg cross slope at mu 0.5, driving straight along the contour: m_slide = 0.5 / tan 20 = 1.37
    straight = [arc(1e9)]
    v0, c0 = evaluate(field(20.0, 90.0, mu=0.5, v=1.0, lam=0.0), straight)
    v5, c5 = evaluate(field(20.0, 90.0, mu=0.5, v=1.0, lam=0.5), straight)
    assert not v0[0] and v5[0]
    r = (1.5 - 0.5 / math.tan(math.radians(20))) / 0.5
    assert c5[0] == pytest.approx(4.0 * r * 2.0, rel=1e-3)          # w r(m) over 2 m


def test_reverse_faces_the_other_way():
    # 20 deg up +x at mu 0.7 with m_safe 1.2: facing up (tip back margin) and facing down differ
    # only in which tip limit applies; both pass slide (0.7 / tan 20 = 1.92)
    f = field(20.0, 0.0, mu=0.7, v=1.0, m_safe=1.2)
    fwd, _ = evaluate(f, [arc(1e9)])
    rev, _ = evaluate(f, [arc(1e9)], reverse=True)
    assert fwd[0] and rev[0]
    # too steep to slide-hold at mu 0.3 both ways
    f = field(20.0, 0.0, mu=0.3, v=1.0, m_safe=1.0)
    assert not evaluate(f, [arc(1e9)])[0][0] and not evaluate(f, [arc(1e9)], reverse=True)[0][0]


def test_static_blocked():
    zx = np.array([0.0, math.tan(math.radians(20))])
    assert list(tl.static_blocked(zx, 0 * zx, 0.5, 1.5)) == [False, True]
    assert list(tl.static_blocked(zx, 0 * zx, 0.5, 1.0)) == [False, False]


def test_config_section_and_design_mu():
    from lattice_loop.maps import load_config
    off = load_config("terrain_0100_sw_ne", 0.7)
    assert off["tilt"]["enabled"] is False and off["lattice"]["design_mu"] == 0.7
    for lam in (0.0, 1.0):
        on = load_config("terrain_0100_sw_ne", 0.7, {"tilt.enabled": True, "tilt.risk_lambda": lam})
        assert on["lattice"]["design_mu"] == pytest.approx(0.7 / 1.5)        # / m_safe
    assert on["costfield"]["dynamic_check"] is True


def test_tilt_risk_weight():
    from lattice_loop.maps import load_config
    base = load_config("terrain_0100_sw_ne", 0.7, {"tilt.enabled": True, "costfield.risk_weight": 0.5})
    assert tl.Params.from_cfg(base).w == 0.5                                  # falls back to the rho weight
    own = load_config("terrain_0100_sw_ne", 0.7, {"tilt.enabled": True, "costfield.risk_weight": 0.5,
                                                   "tilt.risk_weight": 4.0})
    assert tl.Params.from_cfg(own).w == 4.0 and own["costfield"]["risk_weight"] == 0.5
