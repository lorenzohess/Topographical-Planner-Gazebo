"""The sanity block from prmm-format.md section 4, as assertions.

Measured from prmm/terrain_0100/ on 2026-09-15, NumPy 2.4.1, Python 3.14.2.
"If your reader disagrees with these, it is wrong."
"""

import numpy as np
import pytest

import prmmlib
from prmmlib import UnknownHeading


def test_headings_and_shape(prmm):
    assert prmm.headings == (0, 30, 60, 90, 150, 180)
    assert prmm.shape == (1000, 1000)
    assert prmm.rho_lg(0).dtype == np.float32
    assert prmm.grid.cell_m == 0.1


def test_extent_is_99_9_not_100(prmm):
    """A 1000-cell axis at 0.1 m spans 99.9 m between centres, matching
    params.json: terrain_size_m. Pixel edges span 100.0."""
    x0, x1, y0, y1 = prmm.grid.extent_centres()
    assert (x0, x1, y0, y1) == pytest.approx((0.0, 99.9, 0.0, 99.9))
    ex0, ex1, ey0, ey1 = prmm.grid.extent_edges()
    assert (ex0, ex1) == pytest.approx((-0.05, 99.95))


def test_mobility_radii_and_ceilings(prmm):
    assert prmm.meta.R_v_lg == pytest.approx(1.4748946324654308)
    assert prmm.meta.R_v_lr == pytest.approx(0.5334851477546079)
    assert np.float32(prmm.meta.ceiling_lg) == np.float32(3.3900726)
    assert prmm.meta.track_width_is_placeholder is True


def test_channel_values_psi0(prmm):
    lg, lr = prmm.rho_lg(0), prmm.rho_lr(0)
    assert lg[0, 0] == np.float32(3.3900726)
    assert lr[500, 500] == np.float32(4.5732737)
    assert lg.min() == pytest.approx(0.000316, abs=5e-7)
    assert lg.max() == pytest.approx(3.390073, abs=5e-7)
    assert lr.min() == pytest.approx(0.000491, abs=5e-7)
    assert lr.max() == pytest.approx(9.372332, abs=5e-7)


def test_values_are_finite_and_positive(prmm):
    for psi in prmm.headings:
        for arr in (prmm.rho_lg(psi), prmm.rho_lr(psi)):
            assert np.isfinite(arr).all()
            assert (arr > 0).all()


def test_censoring_counts_psi0(prmm):
    """The rtol trade-off, in both directions.

    prmm-format.md 4 reports 819852 at the ceiling on lg; that is the `==` count.
    3.2 mandates rtol detection instead, and rtol picks up one extra cell at
    3.3900533 -- ~80 float32 ULPs below the ceiling, so a genuine near-miss
    rather than a rounding artifact, and a false positive.

    One false positive on lg buys 729781 true positives on lr, where `==` finds
    zero because the stored maximum and the recomputed one sit one ULP apart.
    That is the trade 3.2 is making, and it is the right one.
    """
    lg = prmm.rho_lg(0)
    assert (lg == np.float32(prmm.meta.ceiling_lg)).sum() == 819852
    assert prmm.censored_lg(0).sum() == 819853

    naive = np.float32(prmm.meta.R_ceiling / prmm.meta.R_v_lr)
    assert prmm.rho_lr(0).max() != naive, "the float32 trap is gone; recheck 3.2"
    assert (prmm.rho_lr(0) == naive).sum() == 0
    assert prmm.censored_lr(0).sum() == 729781


def test_censoring_is_82_percent_of_the_longitudinal_channel(prmm):
    """The number that matters for a cost function: over most of the map, two
    censored cells cannot be ranked against each other."""
    assert prmm.censored_lg(0).mean() == pytest.approx(0.82, abs=0.005)


def test_fused_statistics_psi0(prmm):
    rho = prmm.rho(0)
    assert (rho >= 1).mean() == pytest.approx(0.897144, abs=5e-7)
    assert rho.mean() == pytest.approx(2.942166, abs=5e-6)
    assert np.median(rho) == pytest.approx(3.390073, abs=5e-7)


def test_across_headings(prmm):
    assert (prmm.worst() >= 1).mean() == pytest.approx(0.800547, abs=5e-7)
    assert prmm.heading_dependent().mean() == pytest.approx(0.152699, abs=5e-7)

    fails = prmm.stack() < 1.0
    assert fails.any(axis=0).mean() == pytest.approx(0.199453, abs=5e-7)
    assert fails.all(axis=0).mean() == pytest.approx(0.046754, abs=5e-7)

    spread = prmm.best() - prmm.worst()
    assert np.median(spread) == pytest.approx(0.0, abs=1e-9)
    assert np.percentile(spread, 95) == pytest.approx(2.769457, abs=5e-6)


def test_best_heading_is_in_degrees(prmm):
    bh = prmm.best_heading()
    assert bh.shape == prmm.shape
    assert set(np.unique(bh)) <= set(prmm.headings)


def test_fused_censoring_follows_the_binding_axis(prmm):
    """min(3.39-at-ceiling, 4.57) is 3.39 and is still censored."""
    lg, lr = prmm.rho_lg(0), prmm.rho_lr(0)
    binds_lg = lg <= lr
    fused = prmm.censored(0)
    assert np.array_equal(fused[binds_lg], prmm.censored_lg(0)[binds_lg])
    assert np.array_equal(fused[~binds_lg], prmm.censored_lr(0)[~binds_lg])
    # Nothing can be censored where the fused value is not at a ceiling.
    assert fused.sum() >= prmm.censored_lg(0).sum() * 0.5


class TestMissingHeadings:
    """prmm-format.md 5.1: 120 is absent. Do not snap, interpolate, or mirror."""

    def test_120_raises(self, prmm):
        with pytest.raises(UnknownHeading, match="120"):
            prmm.rho_lg(120)

    def test_message_points_at_the_policy(self, prmm):
        with pytest.raises(UnknownHeading) as e:
            prmm.rho(47)
        assert "ask for it" in str(e.value)

    def test_does_not_snap_to_nearest(self, prmm):
        with pytest.raises(UnknownHeading):
            prmm.rho_lr(89)


def test_arrays_are_read_only(prmm):
    """They are handed out of a shared cache."""
    with pytest.raises(ValueError):
        prmm.rho_lg(0)[0, 0] = 0.0


def test_channels_are_cached_not_reread(prmm):
    assert prmm.rho_lg(0) is prmm.rho_lg(0)


def test_with_track_width_scales_lateral_only(prmm):
    """rho is linear in 1/R_v, so a different t_b needs no simran-data access."""
    wider = prmm.with_track_width(1.5)
    assert wider.derived is True
    assert np.array_equal(wider.rho_lg(0), prmm.rho_lg(0))

    ratio = prmm.meta.R_v_lr / wider.meta.R_v_lr
    assert ratio < 1.0, "a wider track raises R_v_lr and lowers rho_lr"
    assert wider.rho_lr(0) == pytest.approx(
        np.asarray(prmm.rho_lr(0)) * np.float32(ratio), rel=1e-6
    )
    # The ceiling moves with the channel, so censoring is unchanged.
    assert wider.censored_lr(0).sum() == prmm.censored_lr(0).sum()


def test_sidecar_extra_keys_survive(prmm):
    """No version field; the sidecar will accumulate keys. Ignore, do not drop."""
    meta = prmmlib.PRMMMeta.from_sidecar(
        {
            "headings": [0],
            "cell_m": 0.1,
            "R_v_lg": 1.0,
            "R_v_lr": 1.0,
            "R_ceiling": 5.0,
            "source_digest": "deadbeef",
        }
    )
    assert meta.extra["source_digest"] == "deadbeef"
