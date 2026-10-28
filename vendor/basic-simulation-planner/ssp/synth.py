"""Synthetic PRMMs in the real on-disk format (prmm-format.md), so prmmlib loads them unchanged.

Open ground sits at the censoring caps (the common case in real data). Regions from the
scenario paint rho per data heading, on both channels, so the fused rho equals the value.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import prmmlib

from .config import ROOT, digest, paths

DATA = ROOT / "data" / "synthetic"
HEADINGS = (0, 30, 60, 90, 150, 180)   # same set as terrain_0100, so the pipeline is identical
R_CEILING = 5.0


def _radii(v: dict[str, Any]) -> tuple[float, float]:
    R_lg = prmmlib.mobility_radius_lg(v["wheelbase_m"], v["tire_radius_m"])
    R_lr = prmmlib.mobility_radius_lr(v["track_width_m"], v["tire_width_m"], v["tire_radius_m"])
    return R_lg, R_lr


def build(scenario: dict[str, Any], v: dict[str, Any], cell_m: float) -> Path:
    """Write (or reuse) the synthetic PRMM for `scenario`; return its directory."""
    spec = {"map": scenario["map"], "vehicle": [v["wheelbase_m"], v["tire_radius_m"],
            v["tire_width_m"], v["track_width_m"]], "cell_m": cell_m}
    name = scenario["name"]
    d = DATA / f"{name}_{digest(spec)}"
    if (d / f"{name}_prmm.npz").exists():
        return d

    R_lg, R_lr = _radii(v)
    cap = {"lg": np.float32(R_CEILING / R_lg), "lr": np.float32(R_CEILING / R_lr)}
    w_m, h_m = scenario["map"]["size_m"]
    rows, cols = int(round(h_m / cell_m)), int(round(w_m / cell_m))
    ch = {f"rho_{c}_h{p:03d}": np.full((rows, cols), cap[c], np.float32)
          for p in HEADINGS for c in ("lg", "lr")}
    ys = np.arange(rows) * cell_m
    xs = np.arange(cols) * cell_m
    for reg in scenario["map"].get("region", []):
        (x0, x1), (y0, y1) = reg["x_m"], reg["y_m"]
        mask = ((ys >= y0) & (ys <= y1))[:, None] & ((xs >= x0) & (xs <= x1))[None, :]
        for p in HEADINGS:
            val = reg["rho"].get(f"h{p:03d}", reg["rho"].get("all"))
            if val is None:
                continue
            for c in ("lg", "lr"):
                ch[f"rho_{c}_h{p:03d}"][mask] = cap[c] if val == "ceiling" else np.float32(val)

    d.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(d / f"{name}_prmm.npz", **ch)
    (d / f"{name}_prmm.json").write_text(json.dumps({
        "terrain": f"synthetic:{name}", "headings": list(HEADINGS), "cell_m": cell_m,
        "r": v["tire_radius_m"], "w_t": v["tire_width_m"], "L": v["wheelbase_m"],
        "t_b": v["track_width_m"], "R_v_lg": R_lg, "R_v_lr": R_lr, "R_ceiling": R_CEILING,
        "track_width_is_placeholder": True,
    }, indent=2))
    return d


def load_map(scenario: dict[str, Any], v: dict[str, Any], cell_m: float) -> prmmlib.PRMM:
    m = scenario["map"]
    if m["kind"] == "prmm":
        # dataset: a sub-directory of PRMM_DATA_DIR (setup.sh). path: explicit, relative to the repo root.
        d = Path(paths()["prmm_data_dir"]) / m["dataset"] if "dataset" in m else ROOT / m["path"]
        return prmmlib.load_prmm(d)
    if m["kind"] == "synthetic":
        return prmmlib.load_prmm(build(scenario, v, cell_m))
    raise ValueError(f"unknown map kind {m['kind']!r}")
