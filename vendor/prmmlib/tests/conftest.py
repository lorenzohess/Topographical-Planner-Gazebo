"""Test fixtures.

Data paths default to the repo checkout's layout and are overridable by env var,
because in the container they are bind-mounted somewhere else.
"""

import os
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[3]  # topographical-planner/

PRMM_DIR = Path(
    os.environ.get("PRMMLIB_PRMM_DIR", _ROOT / "simran-data-processing/prmm/terrain_0100")
)
TERRAIN_DIR = Path(
    os.environ.get("PRMMLIB_TERRAIN_DIR", _ROOT / "simran-data/terrain_0100")
)

needs_prmm = pytest.mark.skipif(
    not PRMM_DIR.is_dir(), reason=f"no PRMM dataset at {PRMM_DIR}"
)
needs_terrain = pytest.mark.skipif(
    not TERRAIN_DIR.is_dir(), reason=f"no terrain dataset at {TERRAIN_DIR}"
)


def needs_terrain_file(*names: str):
    """Skip when a specific terrain array is absent, not just the directory.

    The release image stages a deliberate six-file subset of simran-data -- the
    two heightmaps the rock overlay needs and nothing else -- so TERRAIN_DIR
    exists there but valid_mask.npy and the passability_h*.npy arrays do not.
    Keying the skip on the directory alone turns that intentional partial stage
    into a red suite. Keying it on the file lets these tests skip in the image
    and still run for real against the full dataset, which is where they matter.
    """
    missing = [n for n in names if not (TERRAIN_DIR / n).is_file()]
    return pytest.mark.skipif(
        bool(missing), reason=f"not staged in this dataset: {', '.join(missing)}"
    )


@pytest.fixture(scope="session")
def prmm():
    import prmmlib

    if not PRMM_DIR.is_dir():
        pytest.skip(f"no PRMM dataset at {PRMM_DIR}")
    return prmmlib.load_prmm(PRMM_DIR)


@pytest.fixture(scope="session")
def terrain():
    import prmmlib

    if not TERRAIN_DIR.is_dir():
        pytest.skip(f"no terrain dataset at {TERRAIN_DIR}")
    return prmmlib.load_terrain(TERRAIN_DIR)
