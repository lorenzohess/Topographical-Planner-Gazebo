# Same slope, two headings: a turning vehicle across the slope (roll phi) and uphill (pitch theta).
# Output: tilt-3d.pdf next to this script. Run: python3 tilt-3d.py
# Drawing only: sizes are near the MRZR (wheelbase 2.04 m, track 1.2 m, tire radius 0.32 m),
# the turn radius R is shortened to fit the panel, and the arrows are not to scale.
import subprocess
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from mpl_toolkits.mplot3d.art3d import Line3DCollection, Poly3DCollection

plt.rcParams.update({"mathtext.fontset": "cm", "font.family": "serif", "font.size": 7})

RED, BLUE, GREEN, BLACK, GREY = "#AC2B37", "#1F5A96", "#2E7D32", "#222222", "#6E6E6E"

SIGMA = np.radians(20.0)                                 # slope of the plane
E_X = np.array([1.0, 0.0, 0.0])                          # horizontal, along the contour
E_UP = np.array([0.0, np.cos(SIGMA), np.sin(SIGMA)])     # uphill, in the plane
N = np.array([0.0, -np.sin(SIGMA), np.cos(SIGMA)])       # plane normal
E_Y = np.array([0.0, 1.0, 0.0])                          # horizontal, toward uphill

R_DRAW = 3.4          # turn radius in the drawing
DELTA = np.radians(22.0)  # steer angle of the front wheels
WHEELBASE, TRACK, R_TIRE, W_TIRE = 2.04, 1.2, 0.32, 0.22
CG_H = 0.8


def plane_pt(u, w):
    return u * E_X + w * E_UP


def box(c, h, l, n, dx, dy, dz):
    """Faces of a box centred at c with half sizes dx, dy, dz along h, l, n."""
    corners = {}
    for i in (-1, 1):
        for j in (-1, 1):
            for k in (-1, 1):
                corners[i, j, k] = c + i * dx * h + j * dy * l + k * dz * n
    faces = []
    for axis in range(3):
        for sgn in (-1, 1):
            idx = [(a, b) for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1))]
            face = []
            for a, b in idx:
                key = [None, None, None]
                key[axis] = sgn
                rest = [q for q in range(3) if q != axis]
                key[rest[0]], key[rest[1]] = a, b
                face.append(corners[tuple(key)])
            faces.append(face)
    return faces


def wheel(c, h, l, n, steer):
    """Cylinder faces: axis along the wheel's lateral direction, steered by 'steer'."""
    hw = np.cos(steer) * h + np.sin(steer) * l
    lw = -np.sin(steer) * h + np.cos(steer) * l
    t = np.linspace(0, 2 * np.pi, 20, endpoint=False)
    rim = [R_TIRE * (np.cos(a) * hw + np.sin(a) * n) for a in t]
    side_a = [c + 0.5 * W_TIRE * lw + p for p in rim]
    side_b = [c - 0.5 * W_TIRE * lw + p for p in rim]
    faces = [side_a, side_b]
    for i in range(len(t)):
        j = (i + 1) % len(t)
        faces.append([side_a[i], side_a[j], side_b[j], side_b[i]])
    return faces


def arrow(ax, start, vec, color, label, lab_off=(0, 0, 0), lw=1.8, **kw):
    ax.quiver(*start, *vec, color=color, lw=lw, arrow_length_ratio=0.22, normalize=False)
    p = start + vec + np.array(lab_off)
    ax.text(*p, label, color=color, fontsize=10.5, ha="center", va="center", **kw)


def angle_mark(ax, vertex, d_slope, label, lab_side):
    """Horizontal reference, line in the plane, and the arc between them."""
    L = 1.15
    ax.plot(*np.array([vertex, vertex + L * E_Y]).T, color=GREY, lw=0.8, ls="--")
    ax.plot(*np.array([vertex, vertex + L * d_slope]).T, color=BLACK, lw=0.9)
    a = np.linspace(0, SIGMA, 12)
    arc = np.array([vertex + 0.8 * (np.cos(x) * E_Y + np.sin(x) * np.array([0, 0, 1.0])) for x in a])
    ax.plot(*arc.T, color=BLACK, lw=0.9)
    mid = vertex + 1.0 * (np.cos(SIGMA / 2) * E_Y + np.sin(SIGMA / 2) * np.array([0, 0, 1.0]))
    ax.text(*(mid + np.array(lab_side)), label, fontsize=12, ha="center", va="center")


def panel(ax, h, l, turn, title, grav_label, grav_dir, angle_vertex, angle_dir, angle_label, angle_side,
          r_lab_off, k_lab_off, ay_lab_off, g_lab_off, g_comp_lab_off):
    ax.computed_zorder = False
    # slope plane
    u0, u1, w0, w1 = -4.3, 4.3, -3.0, 4.2
    quad = [plane_pt(u0, w0), plane_pt(u1, w0), plane_pt(u1, w1), plane_pt(u0, w1)]
    ax.add_collection3d(Poly3DCollection([quad], facecolor="#D8D2C4", edgecolor=GREY, lw=0.5, alpha=0.9))
    grid = []
    for w in np.arange(-2, 4.5, 1.0):
        grid.append([plane_pt(u0, w), plane_pt(u1, w)])
    ax.add_collection3d(Line3DCollection(grid, colors="#BDB5A3", lw=0.4))
    foot = np.array([u1, w1 * np.cos(SIGMA), w0 * np.sin(SIGMA)])
    side = [plane_pt(u1, w0), plane_pt(u1, w1), foot]
    ax.add_collection3d(Poly3DCollection([side], facecolor="#B9AF9A", edgecolor=GREY, lw=0.5))

    # path: arc that turns left, with its centre on the left of the vehicle
    centre = turn * R_DRAW * l
    t = np.linspace(-0.85, 1.15, 80)
    path = np.array([R_DRAW * np.sin(x) * h + turn * R_DRAW * (1 - np.cos(x)) * l for x in t]) + 0.02 * N
    ax.plot(*path.T, color=BLACK, lw=1.4)
    ax.plot(*np.array([0.02 * N, centre + 0.02 * N]).T, color=GREY, lw=0.8, ls=":")
    ax.scatter(*centre, color=BLACK, s=6)
    ax.text(*(0.5 * centre + np.array(r_lab_off)), "$R$", fontsize=11, ha="center", va="center")
    ax.text(*(centre + np.array(k_lab_off)), r"$\kappa = 1/R$", fontsize=10.5, ha="center", va="center")

    # vehicle (origin at the ground point under the CG, CG halfway between the axles)
    faces = box(0.62 * N, h, l, N, 1.35, 0.5, 0.33)
    faces += box(1.05 * N - 0.25 * h, h, l, N, 0.75, 0.48, 0.12)
    body_faces = len(faces)
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = sx * 0.5 * WHEELBASE * h + sy * 0.5 * TRACK * l + R_TIRE * N
            faces += wheel(c, h, l, N, turn * DELTA if sx > 0 else 0.0)
    colors = ["#9AA7B4"] * body_faces + ["#333333"] * (len(faces) - body_faces)
    ax.add_collection3d(Poly3DCollection(faces, facecolors=colors, edgecolor="#555555", lw=0.25))

    # forces at the CG, and the speed along the path
    cg = CG_H * N
    ax.scatter(*cg, color=BLACK, s=8, zorder=10)
    arrow(ax, cg, np.array([0, 0, -1.5]), BLACK, "$m g$", g_lab_off)
    arrow(ax, cg, 1.25 * grav_dir, BLUE, grav_label, g_comp_lab_off)
    arrow(ax, cg + 0.55 * N, -turn * 1.4 * l, RED, "$m a_y$", ay_lab_off)
    arrow(ax, 1.7 * h + 0.1 * N, 1.1 * h, GREEN, "$v$", (0.0, 0.0, 0.3))

    angle_mark(ax, angle_vertex, angle_dir, angle_label, angle_side)

    pos = ax.get_position()
    fig.text(pos.x0 + 0.02, 0.88, title, fontsize=10.5, ha="left", va="top")
    ax.set_xlim(-4.4, 4.4)
    ax.set_ylim(-3.2, 4.4)
    ax.set_zlim(-1.0, 2.2)
    ax.set_box_aspect((8.0, 7.0, 4.0), zoom=1.12)
    ax.view_init(elev=14, azim=-30)
    ax.set_axis_off()


fig = plt.figure(figsize=(5.2, 2.5))
ax_a = fig.add_subplot(1, 2, 1, projection="3d")
ax_b = fig.add_subplot(1, 2, 2, projection="3d")
fig.subplots_adjust(left=0.0, right=1.0, bottom=0.0, top=1.04, wspace=0.0)

# A: heading across the slope, turning uphill; the turn and gravity push downhill together
panel(ax_a, h=E_X, l=E_UP, turn=1,
      title="Across the slope\n" r"roll $\phi = 20^\circ$, pitch $\theta = 0$",
      grav_label=r"$m g \sin\phi$", grav_dir=-E_UP,
      angle_vertex=plane_pt(4.3, -3.0), angle_dir=E_UP, angle_label=r"$\phi$", angle_side=(0.3, 0, 0.15),
      r_lab_off=(0.3, 0, 0.3), k_lab_off=(0.0, 0, 0.45), ay_lab_off=(0, -0.6, 0.45), g_lab_off=(0.5, 0, 0), g_comp_lab_off=(0, -0.55, -0.3))

# B: same slope, heading uphill, turning right; gravity acts along the path
panel(ax_b, h=E_UP, l=-E_X, turn=-1,
      title="Uphill\n" r"pitch $\theta = 20^\circ$, roll $\phi = 0$",
      grav_label=r"$m g \sin\theta$", grav_dir=-E_UP,
      angle_vertex=plane_pt(4.3, -3.0), angle_dir=E_UP, angle_label=r"$\theta$", angle_side=(0.3, 0, 0.15),
      r_lab_off=(0, -0.4, 0.3), k_lab_off=(0, 0, -0.45), ay_lab_off=(-0.2, 0, 0.3), g_lab_off=(0.5, 0, 0), g_comp_lab_off=(0, -0.6, -0.1))

fig.savefig(Path(__file__).with_suffix(".pdf"), bbox_inches="tight", pad_inches=0.02)
fig.savefig(Path(__file__).with_suffix(".png"), dpi=200, bbox_inches="tight", pad_inches=0.02)
# The 3D axes keep empty space around the scene; pdfcrop removes it.
out = str(Path(__file__).with_suffix(".pdf"))
subprocess.run(["pdfcrop", "--margins", "2", out, out], check=True, capture_output=True)
