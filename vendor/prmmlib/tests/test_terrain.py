"""The sanity block from terrain-source.md section 4, as assertions."""

import numpy as np
import pytest

from prmmlib import UnknownHeading

from conftest import needs_terrain_file


def _dilate(mask, radius_cells):
    """Boolean dilation by a disk. Stands in for a distance transform without
    pulling scipy into the dependency set for one test."""
    out = mask.copy()
    k = int(radius_cells)
    for dy in range(-k, k + 1):
        for dx in range(-k, k + 1):
            if dy * dy + dx * dx <= radius_cells * radius_cells:
                out |= np.roll(np.roll(mask, dy, 0), dx, 1)
    return out


def test_shape_and_grid(terrain):
    assert terrain.shape == (1000, 1000)
    assert terrain.grid.cell_m == 0.1
    assert terrain.headings == (0, 30, 60, 90, 150, 180)


def test_heightmap_range(terrain):
    """0.0000 - 1.6388 m over a 99.9 m map. That is a very gentle base."""
    hm = terrain.heightmap
    assert hm.dtype == np.float32
    assert float(hm.min()) == pytest.approx(0.0, abs=1e-6)
    assert float(hm.max()) == pytest.approx(1.6388, abs=5e-5)


def test_bump_footprint_is_5_66_percent(terrain):
    """The real rock footprint. Circles of rocks.csv radius_m give 52.5%."""
    assert terrain.bump_mask().mean() == pytest.approx(0.0566, abs=5e-5)


def test_bump_max_matches_params(terrain):
    """Its maximum equals params.json: rock_bump_max_m to the digit, which is
    what makes the identification safe."""
    bump = np.asarray(terrain.heightmap - terrain.heightmap_base)
    assert float(bump.max()) == pytest.approx(
        terrain.params["rock_bump_max_m"], rel=1e-4
    )


def test_rocks_csv(terrain):
    rocks = terrain.rocks
    assert len(rocks) == terrain.params["n_rocks_placed"] == 391
    assert min(r.radius_m for r in rocks) == pytest.approx(0.222, abs=5e-4)
    assert max(r.radius_m for r in rocks) == pytest.approx(6.590, abs=5e-4)
    assert np.median([r.radius_m for r in rocks]) == pytest.approx(1.259, abs=5e-4)
    # Rocks reach the boundary, so a viewer must not assume an interior margin.
    assert min(min(r.x_m, r.y_m) for r in rocks) < 0.5
    assert max(max(r.x_m, r.y_m) for r in rocks) > 99.5
    # Elongated, and this is where the heading dependence comes from.
    assert all(0.0 <= r.yaw_rad <= 2 * np.pi for r in rocks)
    assert len({r.yaw_rad for r in rocks}) > 300


@needs_terrain_file("valid_mask.npy")
def test_valid_mask_carries_no_information(terrain):
    """All-true on terrain_0100, and deliberately absent from the PRMM format."""
    assert terrain.valid_mask.all()


@needs_terrain_file("passability_h000.npy")
def test_shipped_passability_is_not_our_product(terrain):
    """Simran's separate mask, not reproducible from the R_* arrays by any
    threshold. Loaded as bool though stored as float32 0.0/1.0."""
    P = terrain.shipped_passability(0)
    assert P.dtype == np.bool_
    assert P.mean() == pytest.approx(0.9614, abs=5e-5)


def test_missing_heading_raises(terrain):
    with pytest.raises(UnknownHeading):
        terrain.slope_long(120)


def test_no_circle_rasteriser_is_offered():
    """The 9x-overstating footprint must not be reachable by accident."""
    import prmmlib

    names = dir(prmmlib) + dir(prmmlib.Terrain)
    assert not any("circle" in n.lower() or "rock_mask" in n.lower() for n in names)


class TestFailuresAreRocks:
    """terrain-source.md section 4. Every failing cell is within a metre of a
    rock; a third sit on one. The rest are in the halo, which is what a
    neighbourhood-fitted radius produces around an obstacle."""

    def test_failure_rate(self, prmm):
        assert (prmm.rho(0) < 1.0).mean() == pytest.approx(0.1029, abs=5e-5)

    def test_a_third_sit_on_a_bump(self, prmm, terrain):
        low = prmm.rho(0) < 1.0
        bump = terrain.bump_mask()
        on_bump = (low & bump).sum() / low.sum()
        assert on_bump == pytest.approx(0.364, abs=5e-4)
        # The lift is the point: 6.4x, where the circle footprint gives 1.85x.
        assert on_bump / bump.mean() == pytest.approx(6.43, abs=0.05)

    def test_all_are_within_one_metre(self, prmm, terrain):
        """terrain-source.md reports 100.0%; the unrounded figure is 99.953%, so
        roughly 480 of 102900 failing cells sit further than a metre from any
        bump. Asserting the real number rather than the rounded one."""
        low = prmm.rho(0) < 1.0
        near = _dilate(terrain.bump_mask(), 10)  # 1.0 m at 0.1 m/cell
        assert (low & near).sum() / low.sum() == pytest.approx(0.9995, abs=5e-4)

    def test_base_surface_is_gentle(self, terrain):
        """Strip the rocks and the surface never exceeds 26 degrees."""
        gy, gx = np.gradient(np.asarray(terrain.heightmap_base), terrain.grid.cell_m)
        slope = np.degrees(np.arctan(np.hypot(gx, gy)))
        assert np.median(slope) == pytest.approx(3.79, abs=0.05)
        assert slope.max() == pytest.approx(25.64, abs=0.5)
