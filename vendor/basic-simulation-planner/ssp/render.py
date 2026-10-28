"""Map layers as PNG: raw overlays for the viewer, and figures with colour bars for export.

Colours follow prmmviz / prmm-generation.md: RdYlBu with a TwoSlopeNorm centred at rho = 1,
vmax at the larger censoring cap. Images are written so world +y is up (row 0 of the PNG is
the largest y), i.e. origin='lower'.
"""

from __future__ import annotations

import io
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import TwoSlopeNorm

from .config import ROOT
from .costfield import CostField

LAYERS = {
    "rho_worst": "rho, worst over headings (Fan Eq. 11)",
    "rho_psi": "rho at one heading psi (linear interpolation)",
    "heading_dependent": "unsafe on the worst map but safe at some heading (at tau_safe)",
    "lethal": "cells the planner may not enter at any heading (rho < tau_lethal on the best heading)",
    "friction": "friction coefficient mu",
}


def rho_norm(cf: CostField) -> TwoSlopeNorm:
    return TwoSlopeNorm(vcenter=1.0, vmin=0.0, vmax=float(max(cf.LG.max(), cf.LR.max())))


def rho_at_psi(cf: CostField, psi_deg: float) -> np.ndarray:
    idx, w = cf.interp_params(psi_deg)
    idx, w = int(idx), float(w)
    lg = cf.LG[idx] * (1 - w) + cf.LG[idx + 1] * w
    lr = cf.LR[idx] * (1 - w) + cf.LR[idx + 1] * w
    return np.minimum(lg, lr)


def layer_rgba(cf: CostField, name: str, psi_deg: float = 0.0) -> np.ndarray:
    if name == "rho_worst":
        return plt.get_cmap("RdYlBu")(rho_norm(cf)(cf.worst))
    if name == "rho_psi":
        return plt.get_cmap("RdYlBu")(rho_norm(cf)(rho_at_psi(cf, psi_deg)))
    if name in ("heading_dependent", "lethal"):
        if name == "heading_dependent":
            mask = (cf.worst < cf.tau_safe) & (cf.best_ub >= cf.tau_safe)
            colour = (0.55, 0.2, 0.85, 0.85)
        else:
            mask = cf.best_ub < cf.tau_lethal
            colour = (0.1, 0.1, 0.1, 0.85)
        rgba = np.zeros(mask.shape + (4,))
        rgba[mask] = colour
        return rgba
    if name == "friction":
        return plt.get_cmap("YlOrBr_r")(np.clip(cf.mu, 0.0, 1.0))
    raise KeyError(f"unknown layer {name!r}; have {list(LAYERS)}")


def png(rgba: np.ndarray) -> bytes:
    buf = io.BytesIO()
    plt.imsave(buf, rgba, origin="lower", format="png")
    return buf.getvalue()


def friction_png(friction) -> bytes:
    return _figure(friction.mu, "friction coefficient mu", "YlOrBr_r", None, friction.cell_m, vmin=0.0, vmax=1.0)


def _figure(arr, title, cmap, norm, cell_m, vmin=None, vmax=None) -> bytes:
    rows, cols = arr.shape
    fig, ax = plt.subplots(figsize=(7, 6.2), dpi=100)
    extent = (-cell_m / 2, (cols - 0.5) * cell_m, -cell_m / 2, (rows - 0.5) * cell_m)
    im = ax.imshow(arr, origin="lower", cmap=cmap, norm=norm, vmin=vmin, vmax=vmax, extent=extent,
                   interpolation="nearest")
    fig.colorbar(im, ax=ax, shrink=0.85)
    ax.set_title(title)
    ax.set_xlabel("x (m)")
    ax.set_ylabel("y (m)")
    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight")
    plt.close(fig)
    return buf.getvalue()


def export_layers(cfg: dict[str, Any]) -> list[Path]:
    """Figures with colour bars for one scenario: rho worst, rho at every data heading, friction."""
    from .sim import build_world
    w = build_world(cfg)
    cf = w.cf
    out = ROOT / "runs" / f"layers_{cfg['scenario']['name']}"
    out.mkdir(parents=True, exist_ok=True)
    files = []
    items = [("rho_worst", cf.worst, "rho worst over headings", "RdYlBu", rho_norm(cf))]
    for h in cf.H:
        items.append((f"rho_psi{int(h):03d}", rho_at_psi(cf, h), f"rho at psi = {int(h)} deg (CW from +y)",
                      "RdYlBu", rho_norm(cf)))
    for name, arr, title, cmap, norm in items:
        f = out / f"{name}.png"
        f.write_bytes(_figure(arr, title, cmap, norm, cf.cell_m))
        files.append(f)
    f = out / "friction.png"
    w.friction.save_png(f)
    files.append(f)
    return files
