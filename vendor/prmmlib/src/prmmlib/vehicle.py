"""Vehicle mobility radii. Fan et al., "A Deterministic Radius-Based...".

Kept here so a track-width sensitivity sweep does not have to import
make_prmm.py from the sibling processing repo. The formulas must stay identical
to make_prmm.py's -- they are the denominators already baked into every stored
channel.
"""

from __future__ import annotations


def mobility_radius_lg(L: float, r: float) -> float:
    """Longitudinal. Fan et al. Eqs. (1)-(3) with b_lg = c_lg = 0.

    L  wheelbase (m)
    r  tire radius (m)
    Valid for L > 2r.
    """
    if L <= 2 * r:
        raise ValueError(f"L must exceed 2r; got L={L}, r={r}")
    return (L**2 - 4 * r**2) / (8 * r)


def mobility_radius_lr(t_b: float, w_t: float, r: float) -> float:
    """Lateral. Fan et al. Eqs. (4)-(6) with b_lr = c_lr = 0.

    t_b  track width (m)
    w_t  tire width (m)
    r    tire radius (m)
    No validity condition.
    """
    return (4 * r**2 + (t_b - w_t) ** 2) / (8 * r)
