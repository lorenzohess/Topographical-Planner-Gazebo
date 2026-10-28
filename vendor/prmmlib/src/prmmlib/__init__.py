"""prmmlib -- loaders for Passability Ratio Mobility Maps and their source terrain.

Two doors, kept apart on purpose:

    load_prmm(dir)     the derived product. Dimensionless, vehicle-dependent,
                       regenerated whenever the vehicle changes.
    load_terrain(dir)  Simran's source. Vehicle-independent, authored once,
                       never recomputed by us, never written to.

    pair(prmm, terrain)  verify they describe the same ground

Everything returns NumPy and dataclasses. A planner wanting a graph, a costmap,
or a lattice gets a converter written next to that planner -- not a shape imposed
here.

    >>> import prmmlib
    >>> p = prmmlib.load_prmm("prmm/terrain_0100")
    >>> rho = p.rho(0)                  # fused, min by default
    >>> passable = rho >= 1.0           # the only distinguished value in the data
    >>> censored = p.censored(0)        # ... but 82% of it means "at least this"

References: prmm-format.md, terrain-source.md, and ../PLAN.org.
"""

from .errors import (
    FusionContractError,
    MalformedDataset,
    PairingError,
    PRMMError,
    UnknownHeading,
)
from .fusion import MIN, Fusion, check_contract, min_fuse, register_fusion
from .fusion import get as get_fusion
from .fusion import names as fusion_names
from .grid import Grid
from .pairing import pair, pairing_issues
from .prmm import CENSOR_RTOL, PRMM, PRMMMeta, load_prmm
from .terrain import BUMP_EPS, Rock, Terrain, load_terrain
from .vehicle import mobility_radius_lg, mobility_radius_lr

__version__ = "0.1.0"

__all__ = [
    "BUMP_EPS",
    "CENSOR_RTOL",
    "MIN",
    "PRMM",
    "Fusion",
    "FusionContractError",
    "Grid",
    "MalformedDataset",
    "PRMMError",
    "PRMMMeta",
    "PairingError",
    "Rock",
    "Terrain",
    "UnknownHeading",
    "check_contract",
    "fusion_names",
    "get_fusion",
    "load_prmm",
    "load_terrain",
    "min_fuse",
    "mobility_radius_lg",
    "mobility_radius_lr",
    "pair",
    "pairing_issues",
    "register_fusion",
]
