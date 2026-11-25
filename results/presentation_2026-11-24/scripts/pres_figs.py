"""Summary figures for the presentation of 2026-11-24 (tilt and rho risk)."""
import csv, json, sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

R = Path(sys.argv[1]); OUT = Path(sys.argv[2])
BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
INK, INK2, GRID = "#0b0b0b", "#52514e", "#e4e3df"
plt.rcParams.update({"font.size": 12, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
                     "savefig.dpi": 200, "savefig.bbox": "tight", "figure.facecolor": "white"})
rows = lambda s: list(csv.DictReader(open(R / f"results/sweeps/{s}/results.csv")))

# 1. e1_fixed_hard: goal rate by tilt lambda_t and by rho lambda
e1 = rows("e1_fixed_hard")
def rate(key, val, sub):
    g = [r for r in sub if float(r[key]) == val]
    return 100 * sum(r["outcome"] == "goal" for r in g) / len(g), len(g)
fig, axs = plt.subplots(1, 2, figsize=(10, 4.6), sharey=True)
for ax, key, title in [(axs[0], "tilt.risk_lambda", "Tilt risk setting $\\lambda_t$"),
                       (axs[1], "costfield.risk_lambda", "Passability risk setting $\\lambda$ ($\\rho$)")]:
    vals = [0.0, 0.5, 1.0]
    rr = [rate(key, v, e1) for v in vals]
    b = ax.bar([f"{v:g}" for v in vals], [x[0] for x in rr], width=0.6, color=BLUE, edgecolor="white", linewidth=2)
    for bar, (p, n) in zip(b, rr):
        ax.text(bar.get_x() + bar.get_width() / 2, p + 1.5, f"{p:.0f} %", ha="center", color=INK, fontsize=13)
    ax.set_title(title, color=INK); ax.set_xlabel("setting value"); ax.grid(axis="x", visible=False)
axs[0].set_ylabel("runs that reach the goal [%]"); axs[0].set_ylim(0, 55)
fig.suptitle("env1km, 5 hard routes, 540 Gazebo runs (sweep e1_fixed_hard): tilt risk matters, $\\rho$ risk does not",
             color=INK, fontsize=12, y=1.02)
fig.savefig(OUT / "fig_e1_goal_rate_tilt_vs_rho.png"); plt.close(fig)

# 1b. e1_fixed_hard at mu 0.5/0.7: goal rate by lambda_t and speed
sub = [r for r in e1 if float(r["mu"]) > 0.4]
fig, ax = plt.subplots(figsize=(7, 4.2))
import numpy as np
x = np.arange(3); w = 0.36
for i, (sp, col) in enumerate([(10, BLUE), (20, ORANGE)]):
    s2 = [r for r in sub if float(r["speed_kmh"]) == sp]
    rr = [rate("tilt.risk_lambda", v, s2)[0] for v in (0.0, 0.5, 1.0)]
    b = ax.bar(x + (i - 0.5) * w, rr, w - 0.03, color=col, label=f"{sp} km/h", edgecolor="white", linewidth=2)
    for bar, p in zip(b, rr):
        ax.text(bar.get_x() + bar.get_width() / 2, p + 1.5, f"{p:.0f} %", ha="center", color=INK, fontsize=11)
ax.set_xticks(x, ["0", "0.5", "1"]); ax.set_xlabel("tilt risk setting $\\lambda_t$")
ax.set_ylabel("runs that reach the goal [%]"); ax.set_ylim(0, 100); ax.grid(axis="x", visible=False)
ax.legend(frameon=False, loc="upper left")
ax.set_title("env1km, $\\mu$ 0.5 and 0.7 (360 runs)", color=INK)
fig.savefig(OUT / "fig_e1_goal_rate_tilt_by_speed.png"); plt.close(fig)

# 2. band check
band = [("level7 (1 km)", 0.03), ("env1km (1 km)", 0.26)]
mp = R / "results/map_search"
for lab, f in [("Simran rocks, masked (100 m)", "band_simran_ds15sep_mask30_terrain_0018_faith.json"),
               ("show_iso_0001 (250 m)", "band_showcase_show_iso_0001_faith.json"),
               ("ssw_terrain_0027 (100 m)", "band_simran_sweep_2026-11-21_terrain_0027_faith.json"),
               ("show_ridge_0005 (450 m)", "band_showcase2_show_ridge_0005_faith.json"),
               ("show_ridge_0001 (250 m)", "band_showcase_show_ridge_0001_faith.json"),
               ("show_stripe_0001 (250 m)", "band_showcase2_show_stripe_0001_faith.json")]:
    band.append((lab, json.loads((mp / f).read_text())["pct_wide_band_ge0.6m"]))
band.sort(key=lambda t: t[1])
fig, ax = plt.subplots(figsize=(8.5, 4.4))
y = np.arange(len(band))
ax.barh(y, [b[1] for b in band], height=0.62, color=[ORANGE if b[1] < 1 else BLUE for b in band],
        edgecolor="white", linewidth=2)
for yi, (lab, v) in zip(y, band):
    ax.text(v + 0.15, yi, f"{v:.2f} %", va="center", color=INK, fontsize=11)
ax.set_yticks(y, [b[0] for b in band]); ax.set_xlabel("wide $\\rho$ band: 0.9 ≤ ρ < 1.5 and ≥ 0.6 m from ρ < 0.9  [% of map]")
ax.axvline(1, color=INK2, lw=1, ls="--"); ax.text(1.15, len(band) - 0.55, "1 %", color=INK2, fontsize=10)
ax.set_xlim(0, 12.5); ax.grid(axis="y", visible=False)
ax.set_title("Where can the vehicle drive on moderate-risk ground?", color=INK)
fig.savefig(OUT / "fig_band_check.png"); plt.close(fig)

# 3. showcase2 ladder: length vs rho exposure at mu 0.7
sc = rows("showcase2_rho_fixed")
routes = [("show_ridge_0005_west_east", "ridge_0005 (450 m map)"), ("show_ridge_0002_west_east", "ridge_0002"),
          ("show_ridge_0003_west_east", "ridge_0003"), ("show_stripe_0001_west_east", "stripe_0001"),
          ("show_stripe_0002_southwest_northeast", "stripe_0002")]
fig, axs = plt.subplots(1, len(routes), figsize=(16, 4.2))
for ax, (rt, lab) in zip(axs, routes):
    g = [r for r in sc if r["route"] == rt and float(r["mu"]) == 0.7 and r["outcome"] == "goal"]
    l0 = [r for r in g if float(r["costfield.risk_lambda"]) == 0]
    l1 = sorted([r for r in g if float(r["costfield.risk_lambda"]) == 1], key=lambda r: -float(r["costfield.risk_weight"]))
    ax.scatter([float(r["driven_m"]) for r in l0], [float(r["risk_exposure_m"]) for r in l0], s=70, color=BLUE,
               edgecolor="white", linewidth=1.5, zorder=3, label="λ = 0")
    xs = [float(r["driven_m"]) for r in l1]; ys = [float(r["risk_exposure_m"]) for r in l1]
    ax.plot(xs, ys, color=ORANGE, lw=2, zorder=2)
    ax.scatter(xs, ys, s=70, color=ORANGE, edgecolor="white", linewidth=1.5, zorder=3, label="λ = 1")
    for r, xx, yy in zip(l1, xs, ys):
        ax.annotate(f"w {float(r['costfield.risk_weight']):g}", (xx, yy), textcoords="offset points",
                    xytext=(6, 4), fontsize=9, color=INK2)
    ax.set_title(lab, color=INK); ax.set_xlabel("driven length [m]")
axs[0].set_ylabel("ρ exposure ∫φ ds [m]"); axs[0].legend(frameon=False, loc="upper right")
fig.suptitle("Showcase maps, μ 0.7, Gazebo (sweep showcase2_rho_fixed): λ opens the risk band, the weight w sets how much of it is used",
             color=INK, fontsize=12, y=1.03)
fig.savefig(OUT / "fig_showcase_length_vs_rho_exposure.png"); plt.close(fig)

# 4. showcase (ridge_0001 + iso) mu 0.7 mean length by setting
sc1 = rows("showcase_rho_fixed")
fig, ax = plt.subplots(figsize=(8, 4.2))
sets = [(0, 4, "λ 0"), (1, 4, "λ 1, w 4"), (1, 1, "λ 1, w 1"), (1, 0.25, "λ 1, w 0.25")]
rts = sorted({r["route"] for r in sc1 if "ridge" in r["route"]})
x = np.arange(len(rts)); w = 0.2
cols = [BLUE, ORANGE, AQUA, "#6250d6"]
for i, (lam, rw, lab) in enumerate(sets):
    vals = []
    for rt in rts:
        g = [r for r in sc1 if r["route"] == rt and float(r["mu"]) == 0.7 and float(r["costfield.risk_lambda"]) == lam
             and (lam == 0 or float(r["costfield.risk_weight"]) == rw) and r["outcome"] == "goal"]
        vals.append(np.mean([float(r["driven_m"]) for r in g]) if g else np.nan)
    ax.bar(x + (i - 1.5) * w, vals, w - 0.02, color=cols[i], label=lab, edgecolor="white", linewidth=1.5)
ax.set_xticks(x, [r.replace("show_ridge_0001_", "").replace("_", "–") for r in rts])
ax.set_ylabel("driven length [m]"); ax.set_ylim(100, 165); ax.grid(axis="x", visible=False)
ax.legend(frameon=False, ncol=4, loc="upper center", fontsize=10)
ax.set_title("show_ridge_0001, μ 0.7, runs with goal (λ 0 on NW–SE: no goal)", color=INK)
fig.savefig(OUT / "fig_ridge0001_length_by_setting.png"); plt.close(fig)
print("ok")
