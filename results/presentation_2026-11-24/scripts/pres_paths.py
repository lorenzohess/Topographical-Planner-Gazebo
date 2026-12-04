"""Top view of the three recorded showcase runs per map over the rho classes."""
import json, sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch
from lattice_loop.analyze import cost_field, load_run

R = Path(sys.argv[1]); OUT = Path(sys.argv[2])
BLUE, ORANGE, AQUA, INK = "#2a78d6", "#eb6834", "#1baf7a", "#0b0b0b"
cmap = ListedColormap(["#5c5b57", "#f3d48a", "#f4f3ef"]); norm = BoundaryNorm([-1, 0.9, 1.5, 99], 3)
for m, title in [("show_ridge_0005", "show_ridge_0005 (450 m map), west–east, μ 0.7"),
                 ("show_ridge_0001", "show_ridge_0001 (250 m map), west–east, μ 0.7")]:
    runs = [("lam0_rw4", "λ 0", BLUE), ("lam1_rw4", "λ 1, weight 4", ORANGE), ("lam1_rw0p25", "λ 1, weight 0.25", AQUA)]
    tr = []
    for tag, lab, col in runs:
        d = R / f"results/recordings/desktop_rec_{m}_west_east_mu0p7_{tag}"
        T, *_ = load_run(d)
        s = json.loads((d / "summary.json").read_text())
        tr.append((T["x"], T["y"], f"{lab}: {s['metrics']['driven_m'] if 'metrics' in s else s.get('driven_m', 0):.0f} m" if False else lab, col, d))
    s = json.loads((tr[0][4] / "summary.json").read_text())
    cf, cfg = cost_field(s["scenario"], float(s["mu"]), s.get("prmm_heading", "ccw_from_x"))
    sc = cfg["scenario"]; res = cf.cell_m
    xs = np.concatenate([t[0] for t in tr]); ys = np.concatenate([t[1] for t in tr])
    c0, c1 = max(0, int((xs.min() - 12) / res)), min(cf.cols, int((xs.max() + 12) / res) + 1)
    r0, r1 = max(0, int((ys.min() - 12) / res)), min(cf.rows, int((ys.max() + 12) / res) + 1)
    w = np.asarray(cf.worst[r0:r1, c0:c1])
    fig, ax = plt.subplots(figsize=(11, 11 * (r1 - r0) / (c1 - c0) + 1.2))
    ax.imshow(w, origin="lower", cmap=cmap, norm=norm, extent=[c0 * res, c1 * res, r0 * res, r1 * res],
              interpolation="nearest")
    met = json.loads(open(sys.argv[3]).read())[m]
    for (x, y, lab, col, d), (dm, ex) in zip(tr, met):
        ax.plot(x, y, "-", lw=3, color="white", zorder=2)
        ax.plot(x, y, "-", lw=2, color=col, zorder=3, label=f"{lab}: {dm} m, ρ exposure {ex} m")
    ax.plot(sc["start"]["x_m"], sc["start"]["y_m"], "s", ms=10, color=INK, zorder=4, label="start")
    ax.plot(sc["goal"]["x_m"], sc["goal"]["y_m"], "*", ms=16, color=INK, zorder=4, label="goal")
    h, l = ax.get_legend_handles_labels()
    h += [Patch(color="#5c5b57"), Patch(color="#f3d48a"), Patch(facecolor="#f4f3ef", edgecolor="#bbb")]
    l += ["ρ < 0.9 (lethal)", "0.9 ≤ ρ < 1.5 (risk band, λ decides)", "ρ ≥ 1.5 (safe)"]
    ax.legend(h, l, fontsize=9, loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=2, frameon=False)
    ax.set_xlabel("x [m]"); ax.set_ylabel("y [m]"); ax.set_title(f"{title}: driven paths in Gazebo", color=INK)
    fig.savefig(OUT / f"fig_paths_{m}_three_settings.png", dpi=200, bbox_inches="tight"); plt.close(fig)
print("ok")
