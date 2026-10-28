"""Verifying that a PRMM and a terrain directory describe the same ground.

The sidecar's `terrain` field is a cwd-relative string meaningful only from
make_prmm.py's working directory, so it is never resolved. The caller supplies
both paths and the pairing is then *verified* rather than assumed.

What this catches: a wrong directory.

What it does not catch: a terrain regenerated in place under the same name, which
pairs silently and mismatches invisibly. Closing that needs one additive field in
the PRMM sidecar -- a digest of the R_long/R_lat arrays that actually went in,
recorded at generation time. Unimplemented; terrain-source.md 5.1. Until it
exists, shape and cell_m are the available guard and this function says so.
"""

from __future__ import annotations

import math

from .errors import PairingError
from .prmm import PRMM
from .terrain import Terrain


def pairing_issues(prmm: PRMM, terrain: Terrain) -> list[str]:
    """Every mismatch, rather than just the first."""
    issues: list[str] = []

    if prmm.shape != terrain.shape:
        issues.append(f"shape: PRMM {prmm.shape} vs terrain {terrain.shape}")

    if not math.isclose(prmm.grid.cell_m, terrain.grid.cell_m, rel_tol=1e-9):
        issues.append(
            f"cell size: sidecar cell_m {prmm.grid.cell_m} vs "
            f"params.json scale_map {terrain.grid.cell_m}"
        )

    if terrain.headings:
        uncovered = sorted(set(prmm.headings) - set(terrain.headings))
        if uncovered:
            issues.append(
                f"headings: PRMM has {uncovered} which params.json headings_deg "
                f"{terrain.headings} does not cover"
            )

    return issues


def pair(prmm: PRMM, terrain: Terrain) -> None:
    """Raise PairingError unless the two describe the same ground.

    Note the residual hole above: this cannot detect a terrain regenerated in
    place. If the sidecar ever grows a source digest, check it here.
    """
    if issues := pairing_issues(prmm, terrain):
        raise PairingError(
            f"{prmm.source.name} does not pair with {terrain.source.name}:\n  "
            + "\n  ".join(issues)
        )
