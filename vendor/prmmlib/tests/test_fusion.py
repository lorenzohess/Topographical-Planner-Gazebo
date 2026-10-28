"""The fusion contract, and that min satisfies it."""

import numpy as np
import pytest

import prmmlib
from prmmlib import FusionContractError, check_contract


def test_min_is_registered_and_default():
    assert "min" in prmmlib.fusion_names()
    assert prmmlib.get_fusion("min") is prmmlib.MIN


def test_min_satisfies_the_contract():
    check_contract(prmmlib.MIN)


def test_min_reproduces_fan_eq_7_exactly():
    """min >= 1 iff both >= 1. This is the property that makes min the default."""
    rng = np.random.default_rng(0)
    a = rng.uniform(0.5, 1.5, 100_000).astype(np.float32)
    b = rng.uniform(0.5, 1.5, 100_000).astype(np.float32)
    assert np.array_equal(prmmlib.MIN(a, b) >= 1.0, (a >= 1.0) & (b >= 1.0))


def test_min_discards_coupling():
    """A documented limitation, not a bug: (1.05, 1.05) scores the same as
    (1.05, 5.0) although the first intrudes from both directions."""
    both = prmmlib.MIN(np.float32([1.05]), np.float32([1.05]))
    one = prmmlib.MIN(np.float32([1.05]), np.float32([5.0]))
    assert both == one


class TestContractRejectsBadFusions:
    def test_soft_min_moves_the_boundary(self):
        """The obvious answer to 'smooth near ties' fails property (3): the
        p-norm soft-min of (1.0, 1.0) is 2**(-1/p) < 1, so cells Fan calls
        passable become impassable."""

        def soft_min(a, b, p=8.0):
            return (a ** (-p) + b ** (-p)) ** (-1.0 / p)

        with pytest.raises(FusionContractError, match="boundary"):
            check_contract(soft_min)

    def test_mean_moves_the_boundary(self):
        with pytest.raises(FusionContractError, match="boundary"):
            check_contract(lambda a, b: (a + b) / 2)

    def test_non_monotone_is_rejected(self):
        with pytest.raises(FusionContractError, match="monotone"):
            check_contract(lambda a, b: -np.minimum(a, b))

    def test_non_elementwise_is_rejected(self):
        """Normalising along the last axis gives a different answer for the same
        cell depending on what shape the array happened to arrive in."""

        def last_axis_normalised(a, b):
            out = np.minimum(a, b)
            return out / np.mean(out, axis=-1, keepdims=True)

        with pytest.raises(FusionContractError, match="elementwise|boundary"):
            check_contract(last_axis_normalised)


def test_margin_space_soft_min_can_satisfy_the_contract():
    """The escape hatch named in fusion.py: blend the margins (rho - 1), not rho.

    Not registered -- the shape of the blend is an open question (PLAN.org Q1) and
    this only demonstrates that the contract is satisfiable, not that this is the
    right curve.
    """

    def margin_soft_min(a, b, p=8.0):
        # float64 throughout: ma**-8 for ma ~ 1e-9 overflows float32 to inf,
        # which comes back as 0 and lands the cell exactly on the boundary.
        ma = np.asarray(a, dtype=np.float64) - 1.0
        mb = np.asarray(b, dtype=np.float64) - 1.0
        floor = 1e-9
        soft = np.where(
            (ma > 0) & (mb > 0),
            (np.maximum(ma, floor) ** -p + np.maximum(mb, floor) ** -p) ** (-1.0 / p),
            np.minimum(ma, mb),
        )
        return 1.0 + soft

    check_contract(margin_soft_min)


def test_registry_rejects_duplicate_names():
    with pytest.raises(ValueError, match="already registered"):
        prmmlib.register_fusion("min")(lambda a, b: a)


def test_fusion_choice_is_visible_in_stack_cache(prmm):
    """Different fusions must not collide in the per-fusion stack cache."""
    import prmmlib.fusion as fusion_module

    @prmmlib.register_fusion("_test_max")
    def max_fuse(a, b):
        return np.maximum(a, b)

    try:
        assert not np.array_equal(prmm.stack(prmmlib.MIN), prmm.stack(max_fuse))
    finally:
        fusion_module._REGISTRY.pop("_test_max", None)
