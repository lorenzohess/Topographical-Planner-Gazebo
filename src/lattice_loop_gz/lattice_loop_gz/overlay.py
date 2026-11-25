"""Planned path and gauges on the frames of a recording (lattice_loop_gz.record).

    python3 -m lattice_loop_gz.overlay REC_DIR [REC_DIR ...]

REC_DIR is a recording folder with frames/, frames.json (the sim time of each frame) and run.npz.
A recording without frames.json (before 2026-11-19, 20:13) gets the sim times 0.04 s x the frame
number: on 2026-11-19 a recording with frames.json had its first frame at sim time 0.0 and one frame
each 0.04 s, and the same number of frames as the recording of the same run without it.
Writes frames_overlay/ with the same frame numbers; scripts/overlay_host.sh then encodes
video_overlay.mp4. The frames after the last stamp (the end card) are copied without a change.

For each frame, the tick of run.npz at the frame's sim time gives:
  - the planned path: the path the planner published at that tick (the rest of the plan from the
    vehicle), projected into the chase camera and drawn 0.15 m above the ground. The camera is fixed
    to base_link (mrzr_box.urdf.xacro: 6 m behind, 2.6 m above, 0.12 rad down, 1.4 rad wide,
    1280 x 720). Ground heights: terrain/<dataset>/heightmap.npy, relative to the ground under the
    vehicle (base_link is 0.319 m above it). The path is not hidden behind terrain or rocks.
  - two labels: the setting of the tilt check, and the ρ risk setting (costfield.risk_lambda and
    costfield.risk_weight); the caption can be too long for the frame;
  - the gauges: the measured speed |v|, the planner's speed cap v_plan, the controller's speed
    command v_cmd (R in reverse), the tilt margin m (tilt.py) with the measured a_y = v * yaw rate
    at the run's mu (marks at m = 1 and m = 1.5), and ρ at the vehicle's pose and heading (the PRMM
    of the run, as analyze.cost_field reads it; marks at 0.9 and 1.5).
The controller sends a speed command (cmd_vel), not a throttle: the Gazebo drive turns it into
wheel torque. Thus the command bar is the nearest value to a throttle that the loop has.
"""

from __future__ import annotations

import argparse
import json
import math
import shutil
from pathlib import Path

import numpy as np
from matplotlib.path import Path as MplPath
from PIL import Image, ImageDraw

from lattice_loop import tilt as tl
from lattice_loop.maps import _data_dir, load_config

from .record import font

W, H = 1280, 720
FX = (W / 2) / math.tan(1.4 / 2)
CAM_POS = np.array([-6.0, 0.0, 2.6])
CAM_PITCH = 0.12
AXLE_H = 0.318853


def rot(roll, pitch, yaw):
    cr, sr, cp, sp, cy, sy = math.cos(roll), math.sin(roll), math.cos(pitch), math.sin(pitch), math.cos(yaw), math.sin(yaw)
    return np.array([[cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr],
                     [sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr],
                     [-sp, cp * sr, cp * cr]])


R_BC = rot(0.0, CAM_PITCH, 0.0)


# The vehicle in base_link (body and wheels): x0, x1, half width, z0, z1 [m]. The path is hidden where
# the vehicle covers it in the image.
BODY = (-0.32, 2.37, 0.72, -0.319, 0.60)


def project(pts_w, pose):
    """World points (n, 3) -> pixel (u, v), depth along the camera axis, and under-the-vehicle flags."""
    x, y, z, roll, pitch, yaw = pose
    Rwb = rot(roll, pitch, yaw)
    pb = (pts_w - [x, y, z]) @ Rwb                     # = Rwb^T (p - t)
    pc = (pb - CAM_POS) @ R_BC
    d = pc[:, 0]
    with np.errstate(divide='ignore', invalid='ignore'):
        u = W / 2 - FX * pc[:, 1] / d
        v = H / 2 - FX * pc[:, 2] / d
    # the outline of the vehicle in the image: convex hull of the 8 corners of its box
    x0, x1, hw, z0, z1 = BODY
    cb = np.array([[a, b, c] for a in (x0, x1) for b in (-hw, hw) for c in (z0, z1)])
    cc = (cb - CAM_POS) @ R_BC
    hull = MplPath(_hull(np.c_[W / 2 - FX * cc[:, 1] / cc[:, 0], H / 2 - FX * cc[:, 2] / cc[:, 0]]))
    under = hull.contains_points(np.c_[u, v]) & (pb[:, 0] > x0)       # behind the vehicle, seen from the camera
    return u, v, d, under


def _hull(pts):
    """Convex hull (monotone chain) of 2-D points, counterclockwise."""
    pts = sorted(map(tuple, pts))

    def half(seq):
        out = []
        for p in seq:
            while len(out) >= 2 and ((out[-1][0] - out[-2][0]) * (p[1] - out[-2][1])
                                     - (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0])) <= 0:
                out.pop()
            out.append(p)
        return out
    lo, up = half(pts), half(reversed(pts))
    return np.array(lo[:-1] + up[:-1])


class Ground:
    def __init__(self, dataset: str, cell: float = 0.1):
        d = _data_dir('terrain', dataset)
        self.h = np.load(d / 'heightmap.npy', mmap_mode='r')
        self.cell = cell

    def __call__(self, x, y):
        r = np.clip(np.rint(np.asarray(y) / self.cell).astype(int), 0, self.h.shape[0] - 1)
        c = np.clip(np.rint(np.asarray(x) / self.cell).astype(int), 0, self.h.shape[1] - 1)
        return np.asarray(self.h[r, c], float)


def bar(d, x, y, w, frac, color, label, value, f, marks=()):
    d.text((x, y), label, font=f, fill=(235, 240, 242, 255))
    by = y + 26
    d.rectangle([x, by, x + w, by + 14], fill=(255, 255, 255, 40))
    d.rectangle([x, by, x + w * max(0.0, min(1.0, frac)), by + 14], fill=color)
    for m in marks:
        mx = x + w * m
        d.line([mx, by - 3, mx, by + 17], fill=(255, 255, 255, 220), width=2)
    tw = d.textlength(value, font=f)
    d.text((x + w - tw, y), value, font=f, fill=(235, 240, 242, 255))


def overlay(rec: Path) -> int:
    n_jpg = len(list((rec / 'frames').glob('*.jpg')))
    if (rec / 'frames.json').exists():
        stamps = json.loads((rec / 'frames.json').read_text())['stamps']
    else:                                                   # the end card is 3 s at FPS
        stamps = [round(0.04 * i, 4) for i in range(max(0, n_jpg - 3 * 25))]
    z = np.load(rec / 'run.npz')
    cols = [str(c) for c in z['columns']]
    T = z['ticks']
    col = {c: T[:, i] for i, c in enumerate(cols)}
    paths = z['paths']
    summ = json.loads((rec / 'summary.json').read_text())
    mu = float(summ['mu'])
    cfg = load_config(summ['scenario'], mu, summ.get('ssp_overrides', {}))
    ground = Ground(cfg['scenario']['map']['dataset'])
    veh = tl.Vehicle.from_cfg(cfg['vehicle'])
    P = tl.Params.from_cfg(cfg)
    try:
        layers = tl.MappedTilt(cfg['scenario']['map']['dataset'], float(cfg['tilt']['r_fit_m']))
    except FileNotFoundError:
        layers = None
    v_max = max(30 / 3.6, float(np.max(col['v_plan'])), float(np.max(np.abs(col['v'])))) * 1.05
    # rho at the pose and heading of each tick (the cost field of the run)
    try:
        from lattice_loop.analyze import cost_field
        from lattice_loop.maps import yaw_to_psi
        cf, _ = cost_field(summ['scenario'], mu, summ.get('prmm_heading', 'ccw_from_x'), summ.get('ssp_overrides', {}))
        rho_t = np.asarray(cf.truth(col['x'], col['y'], yaw_to_psi(col['yaw']))[0], float)
    except Exception as e:                                  # no PRMM: no rho gauge
        print(f'{rec}: no rho gauge ({e})')
        rho_t = None
    # paths: rows (tick, x, y, yaw) -> per tick slices
    ptick = paths[:, 0].astype(int) if len(paths) else np.zeros(0, int)
    starts = np.searchsorted(ptick, np.arange(len(T) + 1))
    f = font(20)
    f_tag = font(26)
    ov = summ.get('ssp_overrides', {})
    tag = (f"tilt check on  ·  λt {ov.get('tilt.risk_lambda', cfg['tilt']['risk_lambda'])}" if cfg['tilt']['enabled']
           else 'tilt check off')
    tag_fill = (40, 120, 90, 220) if cfg['tilt']['enabled'] else (110, 60, 50, 220)
    lam = ov.get('costfield.risk_lambda', cfg['costfield']['risk_lambda'])
    rw = ov.get('costfield.risk_weight', cfg['costfield']['risk_weight'])
    tag2 = f"ρ risk  ·  λ {float(lam):g}  ·  weight {float(rw):g}"
    out = rec / 'frames_overlay'
    if out.exists():
        shutil.rmtree(out)
    out.mkdir()
    frames = sorted((rec / 'frames').glob('*.jpg'))
    t = col['t']
    for n, fp in enumerate(frames):
        if n >= len(stamps):                                  # the end card
            shutil.copy(fp, out / fp.name)
            continue
        k = int(np.clip(np.searchsorted(t, stamps[n]) - 1, 0, len(t) - 1))
        img = Image.open(fp).convert('RGB')
        d = ImageDraw.Draw(img, 'RGBA')
        pose = [col[c][k] for c in ('x', 'y', 'z', 'roll', 'pitch', 'yaw')]
        # the path published at this tick (or the last one before it)
        kk = k
        while kk > 0 and starts[kk] == starts[kk + 1]:
            kk -= 1
        seg = paths[starts[kk]:starts[kk + 1]]
        if len(seg) > 1:
            px, py = seg[:, 1], seg[:, 2]
            g0 = pose[2] - AXLE_H - float(ground(pose[0], pose[1]))
            pz = ground(px, py) + g0 + 0.15
            u, v, dep, under = project(np.c_[px, py, pz], pose)
            ok = (dep > 0.5) & ~under
            # runs of consecutive visible points, each drawn as one line
            runs, cur = [], []
            for a, b, o in zip(u, v, ok):
                if o:
                    cur.append((float(a), float(b)))
                elif cur:
                    runs.append(cur)
                    cur = []
            runs.append(cur)
            for pts in runs:
                if len(pts) > 1:
                    d.line(pts, fill=(20, 20, 20, 150), width=9, joint='curve')
                    d.line(pts, fill=(60, 200, 255, 235), width=5, joint='curve')
        # the setting that the caption can cut off: a label under the caption bar
        tw = d.textlength(tag, font=f_tag)
        d.rectangle([W - tw - 32, 52, W - 8, 92], fill=tag_fill)
        d.text((W - tw - 20, 57), tag, font=f_tag, fill=(255, 255, 255, 255))
        tw2 = d.textlength(tag2, font=f_tag)
        d.rectangle([W - tw2 - 32, 100, W - 8, 140], fill=(150, 100, 30, 220))
        d.text((W - tw2 - 20, 105), tag2, font=f_tag, fill=(255, 255, 255, 255))
        # gauges
        x0, y0 = 16, H - 238 - (54 if rho_t is not None else 0)
        d.rectangle([x0 - 8, y0 - 8, x0 + 352, H - 12], fill=(15, 22, 26, 175))
        vm, vp, vc = abs(float(col['v'][k])), float(col['v_plan'][k]), float(col['v_cmd'][k])
        bar(d, x0, y0, 340, vm / v_max, (120, 220, 140, 230), 'speed', f'{vm * 3.6:4.1f} km/h', f)
        bar(d, x0, y0 + 54, 340, vp / v_max, (90, 170, 255, 230), 'planner speed cap', f'{vp * 3.6:4.1f} km/h', f)
        bar(d, x0, y0 + 108, 340, abs(vc) / v_max, (255, 190, 80, 230), 'controller command' + (' (R)' if vc < -1e-3 else ''),
            f'{abs(vc) * 3.6:4.1f} km/h', f)
        if layers is not None:
            c, s = math.cos(pose[5]), math.sin(pose[5])
            cx, cy = pose[0] + veh.a2 * c, pose[1] + veh.a2 * s
            r = int(np.clip(round(cy / 0.1), 0, layers.shape[0] - 1))
            q = int(np.clip(round(cx / 0.1), 0, layers.shape[1] - 1))
            m = float(tl.margin(float(layers.zx[r, q]), float(layers.zy[r, q]), mu, c, s,
                                float(col['v'][k] * col['wz'][k]), veh))
            colr = (230, 70, 60, 235) if m < P.m_min else (240, 180, 60, 235) if m < P.m_safe else (120, 220, 140, 230)
            bar(d, x0, y0 + 162, 340, min(m, 3.0) / 3.0, colr, 'tilt margin', f'{m:4.2f}' if m < 9.99 else '> 10', f,
                marks=(P.m_min / 3.0, P.m_safe / 3.0))
        if rho_t is not None:
            rr = float(rho_t[k])
            colr = (230, 70, 60, 235) if rr < 0.9 else (240, 180, 60, 235) if rr < 1.5 else (120, 220, 140, 230)
            bar(d, x0, y0 + 216, 340, min(rr, 3.0) / 3.0, colr, 'ρ at the vehicle (heading)', f'{rr:4.2f}', f,
                marks=(0.9 / 3.0, 1.5 / 3.0))
        img.save(out / fp.name, quality=90)
    return len(frames)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('rec_dirs', type=Path, nargs='+')
    a = ap.parse_args(argv)
    for rec in a.rec_dirs:
        note = '' if (rec / 'frames.json').exists() else ' (no frames.json: frame n at 0.04 n s)'
        print(f'{rec}: {overlay(rec)} frames{note}')


if __name__ == '__main__':
    main()
