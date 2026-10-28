"""Fusing the two ratio channels into one.

rho_lg and rho_lr are per-axis and not interchangeable -- each is its own plane's
terrain radius over its own plane's mobility radius, and for the MRZR the
denominators differ by 2.8x. They are comparable only in that sense, and there is
no meaningful "combined radius" to form (prmm-format.md 3.1). Fusion is therefore
a *choice*, made at query time and never stored on disk.

A fusion is elementwise in meaning and array-shaped in mechanism: a scalar
function called six million times is not worth the purity.

The contract
------------
1. Elementwise. No neighbourhood dependence.
2. Monotone non-decreasing in each argument.
3. sign(fuse(a, b) - 1) == sign(min(a, b) - 1).

(3) is the load-bearing one. min is the only fusion reproducing Fan Eq. (7)
exactly -- min >= 1 iff both >= 1 -- so any blend dipping below min near a tie
starts calling cells impassable that Fan calls passable. Constraint (3) lets an
alternative reshape the *margin* without moving the decision boundary. Something
that deliberately moves the boundary is a cost function, not a passability ratio,
and should say so rather than registering here.

Only `min` ships. The interesting case is rho_lg ~ 1.05 * rho_lr, where a smooth
blend pulls against (3); margins (rho - 1) rather than rho are the escape, but
the shape of that blend is the "stochasticity" scale README.org calls
not-obviously-quantifiable. Candidates get added when a planner demands one, not
speculatively.
"""

from __future__ import annotations

from typing import Callable

import numpy as np
from numpy.typing import NDArray

from .errors import FusionContractError

Fusion = Callable[[NDArray, NDArray], NDArray]

_REGISTRY: dict[str, Fusion] = {}


def register_fusion(name: str):
    """Register a fusion under a name the viz can put in a dropdown.

    Not called `fusion`, which would shadow this module's own name inside the
    package namespace and make `from prmmlib import fusion` silently give you the
    decorator instead of the module.
    """

    def deco(fn: Fusion) -> Fusion:
        if name in _REGISTRY:
            raise ValueError(f"fusion {name!r} already registered")
        _REGISTRY[name] = fn
        fn.fusion_name = name  # type: ignore[attr-defined]
        return fn

    return deco


def get(name: str) -> Fusion:
    try:
        return _REGISTRY[name]
    except KeyError:
        raise KeyError(f"unknown fusion {name!r}; have {names()}") from None


def names() -> tuple[str, ...]:
    return tuple(_REGISTRY)


def name_of(fuse: Fusion) -> str:
    return getattr(fuse, "fusion_name", getattr(fuse, "__name__", repr(fuse)))


@register_fusion("min")
def min_fuse(rho_lg: NDArray, rho_lr: NDArray) -> NDArray:
    """The default, and the only fusion exact against Fan Eq. (7).

    Note what it discards: a cell at (1.05, 1.05) scores the same as one at
    (1.05, 5.0), although the first intrudes into the mobility cross from both
    directions and is physically worse. That is a real limitation and the reason
    both channels are kept on disk.
    """
    return np.minimum(rho_lg, rho_lr)


MIN: Fusion = min_fuse


def check_contract(fuse: Fusion, *, n: int = 200_000, seed: int = 0) -> None:
    """Assert the three properties on random input. Raises FusionContractError.

    Sampling is concentrated near 1.0, because that is the only distinguished
    value in the data and the only place property (3) can be violated.
    """
    rng = np.random.default_rng(seed)
    a = np.concatenate(
        [
            rng.uniform(0.90, 1.10, n // 2),  # near the boundary
            rng.uniform(0.0003, 9.4, n - n // 2),  # the observed full range
        ]
    ).astype(np.float32)
    b = rng.permutation(a)

    out = np.asarray(fuse(a, b))
    if out.shape != a.shape:
        raise FusionContractError(
            f"{name_of(fuse)}: shape {out.shape} != input {a.shape}"
        )

    # (1) elementwise -- reshaping the input must only reshape the output.
    square = a[: (n // 100) * 100].reshape(-1, 100)
    square_b = b[: (n // 100) * 100].reshape(-1, 100)
    flat = np.asarray(fuse(square.ravel(), square_b.ravel())).reshape(square.shape)
    if not np.array_equal(np.asarray(fuse(square, square_b)), flat, equal_nan=True):
        raise FusionContractError(
            f"{name_of(fuse)}: not elementwise -- result depends on array shape"
        )

    # (2) monotone non-decreasing in each argument.
    bump = np.float32(0.25)
    for label, hi in (("rho_lg", (a + bump, b)), ("rho_lr", (a, b + bump))):
        if np.any(np.asarray(fuse(*hi)) < out - 1e-6):
            raise FusionContractError(
                f"{name_of(fuse)}: not monotone non-decreasing in {label}"
            )

    # (3) the decision boundary does not move.
    want = np.sign(np.minimum(a, b) - 1.0)
    got = np.sign(out - 1.0)
    bad = want != got
    if bad.any():
        i = int(np.argmax(bad))
        raise FusionContractError(
            f"{name_of(fuse)}: moves the Fan Eq. (7) boundary. "
            f"rho_lg={a[i]:.6f} rho_lr={b[i]:.6f} -> {out[i]:.6f}, "
            f"but min is {min(a[i], b[i]):.6f} ({bad.sum()} of {a.size} cells)"
        )
