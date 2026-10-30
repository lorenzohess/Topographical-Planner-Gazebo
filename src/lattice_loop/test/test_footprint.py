"""Footprint check on a synthetic rho grid: which lethal cells block a straight primitive."""

import math
from types import SimpleNamespace

import numpy as np

from lattice_loop import footprint as fp

V = {"wheelbase_m": 2.04178, "tire_radius_m": 0.318853, "track_width_m": 1.2, "tire_width_m": 0.22319}
RES = 0.1
N = 200                      # grid cells per side; the node sits in the middle
I0 = J0 = N // 2


class Field:
    """Stands in for an ssp CostField: heading-independent rho, lethal below 1.5."""

    def __init__(self, lethal_xy=()):
        self.rows = self.cols = N
        self.tau_lethal = 1.5
        self.worst = np.full((N, N), 3.0, np.float32)
        for x, y in lethal_xy:          # metres from the node
            self.worst[J0 + round(y / RES), I0 + round(x / RES)] = 0.5

    def rho(self, r, c, idx=None, w=None):
        return self.worst[r, c]


def straight(length_m=2.0):
    n = round(length_m / RES)
    pts = np.c_[np.arange(n + 1), np.zeros(n + 1), np.zeros(n + 1)].astype(float)   # +x, theta 0
    return SimpleNamespace(prims=[SimpleNamespace(pts=pts)])


def blocked(lethal_xy, kind="underbody", reverse=False, exempt_xy=(), node=(I0, J0)):
    t = fp.table(straight(), fp.make(kind, "box", V, 0.1), RES, 0.01, reverse)
    t.interp = (np.zeros(len(t.psi), int), np.zeros(len(t.psi)))
    f = Field(lethal_xy)
    exempt = None
    if exempt_xy:
        exempt = np.zeros((N, N), bool)
        for x, y in exempt_xy:
            exempt[J0 + round(y / RES), I0 + round(x / RES)] = True
    return bool(fp.lethal(f, *node, t, exempt)[0])


def test_rects():
    L, r = V["wheelbase_m"], V["tire_radius_m"]
    x0, x1, hw = fp.rect("underbody", "box", V, 0.1)
    assert (x0, x1) == (-0.1, L + 0.1)
    assert math.isclose(hw, (1.2 - 0.22319 - 0.04) / 2 + 0.1)
    x0, x1, hw = fp.rect("full", "box", V, 0.0)
    assert (x0, x1) == (-r, L + r)
    assert math.isclose(hw, (1.2 + 0.22319) / 2)
    assert fp.rect("point", "box", V, 0.1) is None


def test_cells_under_turns_with_the_vehicle():
    box = (0.0, 1.0, 0.2)
    ci, cj, _ = fp.cells_under(0, 0, 0.0, box, RES)
    assert ci.min() == 0 and ci.max() == 10 and abs(cj).max() == 2
    ci, cj, _ = fp.cells_under(0, 0, math.pi / 2, box, RES)
    assert cj.min() == 0 and cj.max() == 10 and abs(ci).max() == 2


def test_clear_ground_passes():
    assert not blocked([])


def test_lethal_cell_under_the_centre_line_blocks():
    assert blocked([(2.0, 0.0)])


def test_lethal_cell_off_the_centre_line_under_the_body_blocks():
    # 0.4 m to the side: one line of cells along the path would miss it
    assert blocked([(2.0, 0.4)])
    assert blocked([(2.0, -0.4)])


def test_lethal_cell_outside_the_box_passes():
    hw = fp.rect("underbody", "box", V, 0.1)[2]
    assert not blocked([(2.0, hw + 0.1)])
    assert not blocked([(2.0 + V["wheelbase_m"] + 0.3, 0.0)])     # beyond the front at the end


def test_full_footprint_adds_the_tyres():
    y_tyre = V["track_width_m"] / 2               # under the tyre track, outside the body
    assert not blocked([(0.0, y_tyre)], "underbody")
    assert blocked([(0.0, y_tyre)], "full")


def test_reverse_puts_the_body_behind():
    # driving the +x primitive backwards, the vehicle faces -x: its body is behind the start
    assert blocked([(-1.0, 0.0)], reverse=True)
    assert not blocked([(-1.0, 0.0)], reverse=False)
    assert not blocked([(3.5, 0.0)], reverse=True)


def test_heading_is_the_way_the_vehicle_faces():
    fwd = fp.table(straight(), fp.make("underbody", "box", V, 0.1), RES, 0.01, False)
    rev = fp.table(straight(), fp.make("underbody", "box", V, 0.1), RES, 0.01, True)
    assert set(np.unique(fwd.psi)) == {90.0}      # facing +x is psi 90 (CW from +y)
    assert set(np.unique(rev.psi)) == {270.0}


def test_exempt_cells_are_skipped():
    assert not blocked([(1.0, 0.2)], exempt_xy=[(1.0, 0.2)])
    assert blocked([(1.0, 0.2), (3.0, 0.0)], exempt_xy=[(1.0, 0.2)])


def test_footprint_off_the_grid_is_lethal():
    t = fp.table(straight(), fp.make("underbody", "box", V, 0.1), RES, 0.01, False)
    t.interp = (np.zeros(len(t.psi), int), np.zeros(len(t.psi)))
    f = Field()
    assert fp.lethal(f, N - 5, J0, t)[0]          # runs off the east edge
    assert fp.lethal(f, -1, J0, t)[0]             # the node itself is off the grid
    assert not fp.lethal(f, I0, J0, t)[0]


class HeadingField(Field):
    """rho = worst + 2 w: never below worst, as for interpolated PRMM channels."""

    def rho(self, r, c, idx=None, w=None):
        return self.worst[r, c] + 2.0 * w


def test_two_stages_match_a_direct_check():
    rng = np.random.default_rng(0)
    batch = SimpleNamespace(prims=[
        SimpleNamespace(pts=np.c_[np.arange(21), np.zeros(21), np.zeros(21)].astype(float)),
        SimpleNamespace(pts=np.c_[10 * np.sin(np.linspace(0, 0.4, 30)) / 0.4,
                                  10 * (1 - np.cos(np.linspace(0, 0.4, 30))) / 0.4,
                                  np.linspace(0, 0.4, 30)])])
    for reverse in (False, True):
        t = fp.table(batch, fp.make("full", "box", V, 0.1), RES, 0.01, reverse)
        t.interp = (np.zeros(len(t.psi), int), t.psi / 360.0)
        for _ in range(50):
            f = HeadingField()
            f.worst = np.where(rng.random((N, N)) < 0.002, rng.random((N, N)) * 2.0, 3.0).astype(np.float32)
            i, j = (int(v) for v in rng.integers(40, N - 40, 2))     # outline well inside the grid
            r, c = j + t.dj, i + t.di
            inb = (r >= 0) & (r < N) & (c >= 0) & (c < N)
            rho = f.rho(np.clip(r, 0, N - 1), np.clip(c, 0, N - 1), w=t.interp[1])
            want = np.logical_or.reduceat(~inb | (rho < f.tau_lethal), t.starts)
            assert (fp.lethal(f, i, j, t) == want).all()


def test_tyres_stay_on_the_map():
    # driving +x along the north edge: the body fits, the outline (tyres) does not
    body_hw = fp.rect("underbody", "box", V, 0.1)[2]
    outline_hw = fp.rect("full", "box", V, 0.1)[2]
    edge = N - 0.5                                   # the grid's north edge, in cells
    j_body_only = int(edge - (body_hw + outline_hw) / 2 / RES)
    assert edge - j_body_only > body_hw / RES and edge - j_body_only < outline_hw / RES
    assert blocked([], node=(I0, j_body_only))
    assert not blocked([], node=(I0, int(edge - outline_hw / RES) - 1))
    # 0.5 m east of the west edge: forward, only the rear overhang (r + margin) is behind the node;
    # reversing, the vehicle faces west and its whole length is behind it
    assert not blocked([], node=(5, J0))
    assert blocked([], node=(5, J0), reverse=True)
    assert not blocked([], node=(math.ceil((V["wheelbase_m"] + V["tire_radius_m"] + 0.1) / RES) + 1, J0),
                       reverse=True)
