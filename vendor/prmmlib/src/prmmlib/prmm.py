"""Loading the derived PRMM product -- the .npz/.json pair from make_prmm.py.

This is the *derived* door. rho is dimensionless, vehicle-dependent, and
regenerated whenever the vehicle changes. Source terrain -- heightmap, rocks,
slopes -- lives behind the other door, prmmlib.terrain. Keeping them apart is
deliberate: one copy of ground truth, always. See terrain-source.md.

Reference: prmm-format.md.
"""

from __future__ import annotations

import dataclasses
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping

import numpy as np
from numpy.typing import NDArray

from .errors import MalformedDataset, UnknownHeading
from .fusion import MIN, Fusion, name_of
from .grid import Grid
from .vehicle import mobility_radius_lr

# Sidecar keys this reader understands. Anything else lands in PRMMMeta.extra
# rather than being dropped -- the sidecar has no version field and is expected
# to accumulate keys (a source digest is already planned, terrain-source.md 5.1).
_KNOWN = frozenset(
    {
        "terrain",
        "headings",
        "cell_m",
        "r",
        "w_t",
        "L",
        "t_b",
        "R_v_lg",
        "R_v_lr",
        "R_ceiling",
        "track_width_is_placeholder",
    }
)

CENSOR_RTOL = 1e-5
"""Default tolerance for 'is this cell at the ceiling'.

Never compare with ==. The channels were produced by dividing a float32 array by
a Python float, and under NumPy 2 weak promotion that arithmetic stays in
float32 -- which is not the same as dividing in float64 and casting. The stored
lateral maximum and the recomputed one sit one ULP apart, so exact equality finds
819852 censored cells on lg and *zero* on lr. 1e-5 is comfortably above one
float32 ULP and below any real gradient here. prmm-format.md 3.2.
"""


@dataclass(frozen=True)
class PRMMMeta:
    """The sidecar, typed."""

    headings: tuple[int, ...]
    cell_m: float
    r: float
    w_t: float
    L: float
    t_b: float
    R_v_lg: float
    R_v_lr: float
    R_ceiling: float
    track_width_is_placeholder: bool
    terrain_provenance: str = ""
    """The sidecar's `terrain` field. Provenance only -- a cwd-relative string
    meaningful just from make_prmm.py's working directory. Never resolve it; to
    attach terrain, load it explicitly and call pair()."""
    extra: Mapping[str, Any] = dataclasses.field(default_factory=dict)

    @property
    def ceiling_lg(self) -> float:
        """Maximum attainable rho_lg. 3.3901 for the MRZR on terrain_0100."""
        return self.R_ceiling / self.R_v_lg

    @property
    def ceiling_lr(self) -> float:
        """Maximum attainable rho_lr. 9.3723 for the MRZR on terrain_0100."""
        return self.R_ceiling / self.R_v_lr

    @classmethod
    def from_sidecar(cls, d: Mapping[str, Any]) -> "PRMMMeta":
        missing = {"headings", "cell_m", "R_v_lg", "R_v_lr", "R_ceiling"} - set(d)
        if missing:
            raise MalformedDataset(f"sidecar is missing {sorted(missing)}")
        return cls(
            headings=tuple(int(h) for h in d["headings"]),
            cell_m=float(d["cell_m"]),
            r=float(d.get("r", float("nan"))),
            w_t=float(d.get("w_t", float("nan"))),
            L=float(d.get("L", float("nan"))),
            t_b=float(d.get("t_b", float("nan"))),
            R_v_lg=float(d["R_v_lg"]),
            R_v_lr=float(d["R_v_lr"]),
            R_ceiling=float(d["R_ceiling"]),
            track_width_is_placeholder=bool(d.get("track_width_is_placeholder", False)),
            terrain_provenance=str(d.get("terrain", "")),
            extra={k: v for k, v in d.items() if k not in _KNOWN},
        )


class PRMM:
    """One dataset: two ratio channels per heading, plus the sidecar.

    Arrays are decompressed on first access and cached. All twelve is 48 MB,
    which is nothing; there is no memory reason to stay lazy, and .npz is
    compressed so it cannot be mmapped anyway. Returned arrays are marked
    read-only because they are shared out of that cache.
    """

    def __init__(self, meta: PRMMMeta, npz, grid: Grid, source: Path):
        self.meta = meta
        self.grid = grid
        self.source = source
        self._npz = npz
        self._cache: dict[str, NDArray] = {}
        self._stack_cache: dict[Any, NDArray] = {}
        self._lr_scale = 1.0
        self.derived = False

    # -- identity -----------------------------------------------------------

    @property
    def headings(self) -> tuple[int, ...]:
        return self.meta.headings

    @property
    def shape(self) -> tuple[int, int]:
        return self.grid.shape

    def __repr__(self) -> str:
        tag = " derived" if self.derived else ""
        return (
            f"<PRMM {self.source.name} {self.shape[0]}x{self.shape[1]} "
            f"headings={self.headings}{tag}>"
        )

    def _check(self, psi: int) -> int:
        psi = int(psi)
        if psi not in self.meta.headings:
            raise UnknownHeading(
                f"heading {psi} is not in this dataset; have {self.meta.headings}. "
                f"Not snapping, interpolating, or mirroring -- see prmm-format.md 5.1. "
                f"If you need {psi}, ask for it."
            )
        return psi

    # -- channels -----------------------------------------------------------

    def _channel(self, key: str) -> NDArray:
        arr = self._cache.get(key)
        if arr is None:
            arr = np.asarray(self._npz[key])
            arr.flags.writeable = False
            self._cache[key] = arr
        return arr

    def rho_lg(self, psi: int) -> NDArray:
        """Longitudinal ratio, R_long / R_v_lg. >= 1 means passable on that axis."""
        return self._channel(f"rho_lg_h{self._check(psi):03d}")

    def rho_lr(self, psi: int) -> NDArray:
        """Lateral ratio, R_lat / R_v_lr.

        Provisional: t_b = 1.2 m is a placeholder, and R_v_lr scales with
        (t_b - w_t)^2, so every value here moves when Simran supplies the real
        track width. Check meta.track_width_is_placeholder and surface it.
        """
        key = f"rho_lr_h{self._check(psi):03d}"
        if self._lr_scale == 1.0:
            return self._channel(key)
        # Cached under a scale-tagged key, so a derived PRMM can share the
        # parent's cache of unscaled channels without aliasing it.
        scaled_key = f"{key}@{self._lr_scale!r}"
        arr = self._cache.get(scaled_key)
        if arr is None:
            arr = (self._channel(key) * np.float32(self._lr_scale)).astype(np.float32)
            arr.flags.writeable = False
            self._cache[scaled_key] = arr
        return arr

    def rho(self, psi: int, fuse: Fusion = MIN) -> NDArray:
        """The fused ratio at one heading."""
        return np.asarray(fuse(self.rho_lg(psi), self.rho_lr(psi)))

    def passable(self, psi: int, fuse: Fusion = MIN) -> NDArray:
        return self.rho(psi, fuse) >= 1.0

    # -- censoring ----------------------------------------------------------

    @staticmethod
    def _threshold(ceiling: float, rtol: float) -> np.float32:
        """The censoring threshold, in the arithmetic prmm-format.md 3.2 uses.

        Cast to float32 *first*, then scale. Doing the multiply in float64 and
        casting afterwards lands one ULP away and moves the count by a cell.
        Under NumPy 2 weak promotion, float32 * python-float stays float32.
        """
        return np.float32(ceiling) * (1 - rtol)

    def censored_lg(self, psi: int, rtol: float = CENSOR_RTOL) -> NDArray:
        """Cells whose longitudinal terrain radius hit the R_ceiling clip.

        A cell here means "at least this", not "exactly this". On terrain_0100 at
        psi=0 that is 819852 of 1000000 cells -- 82% -- so a cost function
        treating rho as a continuous preference is comparing noise over most of
        the map. prmm-format.md 3.2.
        """
        return self.rho_lg(psi) >= self._threshold(self.meta.ceiling_lg, rtol)

    def censored_lr(self, psi: int, rtol: float = CENSOR_RTOL) -> NDArray:
        """meta.R_v_lr already carries any track-width rescale, so ceiling_lr is
        the rescaled ceiling and must not be scaled again."""
        return self.rho_lr(psi) >= self._threshold(self.meta.ceiling_lr, rtol)

    def censored(self, psi: int, rtol: float = CENSOR_RTOL) -> NDArray:
        """Censoring of the *binding* axis -- the one min passes through.

        min(3.39-at-ceiling, 4.57) is 3.39 and is still censored, so a fused
        layer that ignores this under-reports. Defined against the binding axis,
        which is min's notion; a fusion that is not bounded above by min would
        need its own answer.
        """
        lg, lr = self.rho_lg(psi), self.rho_lr(psi)
        return np.where(lg <= lr, self.censored_lg(psi, rtol), self.censored_lr(psi, rtol))

    # -- across headings ----------------------------------------------------

    def stack(self, fuse: Fusion = MIN) -> NDArray:
        """(n_headings, rows, cols), fused, in self.headings order."""
        key = name_of(fuse)
        out = self._stack_cache.get(key)
        if out is None:
            out = np.stack([self.rho(p, fuse) for p in self.headings])
            out.flags.writeable = False
            self._stack_cache[key] = out
        return out

    def worst(self, fuse: Fusion = MIN) -> NDArray:
        """Fan Eq. (11) as a margin: the ratio at the least permissive heading.

        Eq. (11) classifies a point mobile only if it is mobile at every tested
        heading; this is its continuous analogue.
        """
        return self.stack(fuse).min(axis=0)

    def best(self, fuse: Fusion = MIN) -> NDArray:
        return self.stack(fuse).max(axis=0)

    def best_heading(self, fuse: Fusion = MIN) -> NDArray:
        """Degrees of the most permissive approach per cell.

        Ties resolve to the first in self.headings order, which is argmax's rule
        and is arbitrary -- on terrain_0100 the median spread across headings is
        exactly 0.0, so most cells are ties.
        """
        return np.asarray(self.headings, dtype=np.int32)[self.stack(fuse).argmax(axis=0)]

    def heading_dependent(self, fuse: Fusion = MIN) -> NDArray:
        """Passable from some headings and not others -- where anisotropy lives."""
        fails = self.stack(fuse) < 1.0
        return fails.any(axis=0) & ~fails.all(axis=0)

    # -- sensitivity --------------------------------------------------------

    def with_track_width(self, t_b: float) -> "PRMM":
        """Rescale the lateral channel for a different track width.

        rho is linear in 1/R_v, so this needs no access to simran-data:
        rho_lr * (R_v_lr_old / R_v_lr_new). Fine for exploring the sensitivity to
        the A2 placeholder. The result is flagged .derived -- re-run
        make_prmm.py for anything anyone cites. prmm-format.md 3.3.
        """
        R_v_lr_new = mobility_radius_lr(t_b, self.meta.w_t, self.meta.r)
        out = PRMM(
            dataclasses.replace(self.meta, t_b=float(t_b), R_v_lr=R_v_lr_new),
            self._npz,
            self.grid,
            self.source,
        )
        out._cache = self._cache  # channels are shared; the scale is applied on read
        out._lr_scale = self.meta.R_v_lr / R_v_lr_new
        out.derived = True
        return out


def load_prmm(directory: str | Path) -> PRMM:
    """Load the .npz/.json pair in `directory`.

    The caller supplies the path. The sidecar's `terrain` field is provenance
    only -- a cwd-relative string meaningful just from make_prmm.py's working
    directory -- and is never resolved. To attach source terrain, load it
    explicitly and call prmmlib.pair().
    """
    d = Path(directory)
    if not d.is_dir():
        raise MalformedDataset(f"not a directory: {d}")

    npz_files = sorted(d.glob("*_prmm.npz"))
    if len(npz_files) != 1:
        raise MalformedDataset(
            f"expected exactly one *_prmm.npz in {d}, found {len(npz_files)}"
        )
    npz_path = npz_files[0]
    json_path = npz_path.with_suffix(".json")
    if not json_path.exists():
        raise MalformedDataset(f"sidecar {json_path.name} is missing next to {npz_path.name}")

    meta = PRMMMeta.from_sidecar(json.loads(json_path.read_text()))
    npz = np.load(npz_path)

    expected = {
        f"rho_{ch}_h{p:03d}" for p in meta.headings for ch in ("lg", "lr")
    }
    have = set(npz.files)
    if missing := expected - have:
        raise MalformedDataset(f"{npz_path.name} is missing arrays: {sorted(missing)}")
    if extra := have - expected:
        raise MalformedDataset(
            f"{npz_path.name} has arrays the sidecar does not declare: {sorted(extra)}"
        )

    probe = npz[sorted(expected)[0]]
    if probe.ndim != 2:
        raise MalformedDataset(f"channels are {probe.ndim}-D, expected 2-D")

    return PRMM(meta, npz, Grid(shape=probe.shape, cell_m=meta.cell_m), d)
