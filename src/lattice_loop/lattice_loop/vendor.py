"""Make the vendored planner (ssp) and prmmlib importable, without copying them.

The repository root is $LATTICE_LOOP_REPO, else found from this file (a --symlink-install
build resolves to src/lattice_loop/lattice_loop/vendor.py).
"""

from __future__ import annotations

import os
import sys
from pathlib import Path


def repo_root() -> Path:
    env = os.environ.get("LATTICE_LOOP_REPO")
    if env:
        return Path(env)
    for parent in Path(__file__).resolve().parents:
        if (parent / "vendor" / "basic-simulation-planner" / "ssp").is_dir():
            return parent
    raise RuntimeError("cannot find the repository root: set LATTICE_LOOP_REPO")


def add_paths() -> Path:
    root = repo_root()
    for p in (root / "vendor" / "basic-simulation-planner", root / "vendor" / "prmmlib" / "src"):
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))
    # Nav2 lattice generator: only needed on a lattice cache miss. NAV2_DIR, else cache/nav2/ (a sparse
    # checkout of navigation2, docs/setup.md) if it exists.
    nav2 = os.environ.get("NAV2_DIR") or (str(root / "cache" / "nav2") if (root / "cache" / "nav2").is_dir() else None)
    if nav2:
        # the generator imports its own modules (helper, trajectory, ...) as top-level modules
        for p in (nav2, str(Path(nav2) / "nav2_smac_planner" / "lattice_primitives")):
            if p not in sys.path:
                sys.path.append(p)
    return root
