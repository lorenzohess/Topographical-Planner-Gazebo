"""A world for recordings: a collision-only world (collision_world.py) plus a visual mesh of one
area, and a GUI configuration for videos and screenshots.

    python3 -m lattice_loop_gz.visual_world worlds/level7_full_mu07 --box X0 Y0 X1 Y1 \
        --output worlds_vis/hard3 [--cell 0.2] [--color terrain|rho] [--scenario level7_full_hard3]

The worlds of the 1 km maps have no visual mesh (a mesh of the full map at 0.1 m has some 20 GB),
so the Gazebo window shows the vehicle only. This world is a copy of SRC_WORLD (the same name,
the same collision heightmap, hard links to its large files, thus the same physics) with a second
static model, terrain_visual: a mesh of the box [X0, X1] x [Y0, Y1] (world metres) at --cell, in
world coordinates. --color terrain: hillshade, rocks grey; --color rho: the worst rho of the
PRMM over the hillshade, in the bands of the cost function: red lethal (rho < 0.9), amber to yellow
the risk band (0.9 to 1.5), green safe (rho >= 1.5). --color tilt: as rho, and where rho is not
lethal, the tilt margin at rest at the worst heading (min(mu, s / 2h) / tan slope, with the world's
mu): purple below 1, lilac from 1 to 1.5. gui.config has camera tracking, the video
recorder (frames on sim time) and the screenshot plugin.

Use it with gz_loop.launch.py worlds_dir:=<output> gui:=true (the world name is the same), or
replay a run's Gazebo log in it (scripts/record_run.sh).
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

import numpy as np
from PIL import Image

GUI = '''<?xml version="1.0"?>
<window>
  <width>{w}</width>
  <height>{h}</height>
  <style material_theme="Light" material_primary="DeepOrange" material_accent="LightBlue"/>
  <menus><drawer default="false"/></menus>
  <dialog_on_exit>false</dialog_on_exit>
</window>
<plugin filename="MinimalScene" name="3D View">
  <gz-gui>
    <title>3D View</title>
    <property type="bool" key="showTitleBar">false</property>
    <property type="string" key="state">docked</property>
  </gz-gui>
  <engine>ogre2</engine>
  <scene>scene</scene>
  <ambient_light>0.5 0.5 0.5</ambient_light>
  <background_color>0.75 0.85 0.95</background_color>
  <camera_pose>{cam}</camera_pose>
  <camera_clip><near>0.25</near><far>3000</far></camera_clip>
</plugin>
{hidden}
<plugin filename="VideoRecorder" name="VideoRecorder">
  <gz-gui>
    <property key="resizable" type="bool">false</property>
    <property key="width" type="double">50</property>
    <property key="height" type="double">50</property>
    <property key="state" type="string">floating</property>
    <property key="showTitleBar" type="bool">false</property>
  </gz-gui>
  <record_video>
    <use_sim_time>true</use_sim_time>
    <lockstep>false</lockstep>
    <bitrate>8000000</bitrate>
  </record_video>
</plugin>
<plugin filename="WorldControl" name="World control">
  <gz-gui>
    <title>World control</title>
    <property type="bool" key="showTitleBar">false</property>
    <property type="bool" key="resizable">false</property>
    <property type="double" key="height">72</property>
    <property type="double" key="z">1</property>
    <property type="string" key="state">floating</property>
    <anchors target="3D View">
      <line own="left" target="left"/>
      <line own="bottom" target="bottom"/>
    </anchors>
  </gz-gui>
  <play_pause>true</play_pause>
  <step>true</step>
  <start_paused>true</start_paused>
</plugin>
<plugin filename="WorldStats" name="World stats">
  <gz-gui>
    <title>World stats</title>
    <property type="bool" key="showTitleBar">false</property>
    <property type="bool" key="resizable">false</property>
    <property type="double" key="height">110</property>
    <property type="double" key="width">290</property>
    <property type="double" key="z">1</property>
    <property type="string" key="state">floating</property>
    <anchors target="3D View">
      <line own="right" target="right"/>
      <line own="bottom" target="bottom"/>
    </anchors>
  </gz-gui>
  <sim_time>true</sim_time>
  <real_time>true</real_time>
  <real_time_factor>true</real_time_factor>
</plugin>
'''

HIDDEN = ['EntityContextMenuPlugin', 'GzSceneManager', 'InteractiveViewControl', 'CameraTracking',
          'MarkerManager', 'SelectEntities', 'VisualizationCapabilities', 'Screenshot']


def hidden_plugins() -> str:
    out = []
    for p in HIDDEN:
        out.append(f'''<plugin filename="{p}" name="{p}">
  <gz-gui>
    <property key="resizable" type="bool">false</property>
    <property key="width" type="double">5</property>
    <property key="height" type="double">5</property>
    <property key="state" type="string">floating</property>
    <property key="showTitleBar" type="bool">false</property>
  </gz-gui>
</plugin>''')
    return '\n'.join(out)


def hillshade(z: np.ndarray, cell: float) -> np.ndarray:
    gy, gx = np.gradient(z, cell)
    n = np.stack([-gx, -gy, np.ones_like(z)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    light = np.array([-0.4, 0.5, 0.77])
    light /= np.linalg.norm(light)
    return np.clip(n @ light, 0.0, 1.0)


def write_mesh(d: Path, z: np.ndarray, base: np.ndarray | None, rho: np.ndarray | None, x0: float, y0: float,
               cell: float, color: str, m_static: np.ndarray | None = None) -> None:
    """z (rows along +y, from y0) in world metres; writes terrain_visual.obj/.mtl/.png in d."""
    rows, cols = z.shape
    X = x0 + cell * np.arange(cols)
    Y = y0 + cell * np.arange(rows)
    XX, YY = np.meshgrid(X, Y)
    gy, gx = np.gradient(z, cell)
    nrm = np.stack([-gx, -gy, np.ones_like(z)], -1)
    nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)
    u = np.repeat((np.arange(cols) / (cols - 1))[None, :], rows, 0)
    v = np.repeat((np.arange(rows) / (rows - 1))[:, None], cols, 1)
    idx = np.arange(rows * cols).reshape(rows, cols) + 1
    a, b = idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel()
    c, e = idx[1:, 1:].ravel(), idx[1:, :-1].ravel()
    tris = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, e], 1)])   # CCW seen from +z
    with open(d / 'terrain_visual.obj', 'w') as f:
        f.write('# visual terrain of a recording world (lattice_loop_gz.visual_world)\n')
        f.write('mtllib terrain_visual.mtl\nusemtl terrain_visual\n')
        np.savetxt(f, np.c_[XX.ravel(), YY.ravel(), z.ravel()], fmt='v %.3f %.3f %.4f')
        np.savetxt(f, np.c_[u.ravel(), v.ravel()], fmt='vt %.6f %.6f')
        np.savetxt(f, nrm.reshape(-1, 3), fmt='vn %.4f %.4f %.4f')
        np.savetxt(f, np.repeat(tris, 3, axis=1), fmt='f %d/%d/%d %d/%d/%d %d/%d/%d')
    (d / 'terrain_visual.mtl').write_text('newmtl terrain_visual\nKa 1 1 1\nKd 1 1 1\nKs 0 0 0\nNs 1\n'
                                          'map_Kd terrain_visual.png\n')
    shade = 0.45 + 0.55 * hillshade(z, cell)
    if color in ('rho', 'tilt') and rho is not None:
        # the cost function's bands: lethal (rho < tau_min 0.9) red, risk (0.9 <= rho < tau_safe 1.5)
        # amber to yellow, safe (rho >= 1.5) green, lighter for higher rho
        rgb = np.empty(z.shape + (3,))
        lethal, safe = rho < 0.9, rho >= 1.5
        risk = ~lethal & ~safe
        rgb[lethal] = [0.80, 0.16, 0.12]
        f = np.clip((rho[risk] - 0.9) / 0.6, 0, 1)[:, None]
        rgb[risk] = (1 - f) * np.array([0.92, 0.45, 0.10]) + f * np.array([0.95, 0.82, 0.25])
        g = np.clip((rho[safe] - 1.5) / 2.0, 0, 1)[:, None]
        rgb[safe] = (1 - g) * np.array([0.42, 0.62, 0.30]) + g * np.array([0.30, 0.55, 0.28])
        if color == 'tilt' and m_static is not None:
            # where rho allows the cell: the tilt margin at rest at the worst heading, in the bands of
            # the tilt check: below m_min 1 purple, m_min to m_safe 1.5 lilac
            ok = ~lethal
            tip = ok & (m_static < 1.0)
            band = ok & (m_static >= 1.0) & (m_static < 1.5)
            rgb[tip] = [0.45, 0.20, 0.62]
            f = np.clip((m_static[band] - 1.0) / 0.5, 0, 1)[:, None]
            rgb[band] = (1 - f) * np.array([0.62, 0.42, 0.78]) + f * np.array([0.78, 0.68, 0.88])
    else:
        rgb = np.broadcast_to(np.array([0.50, 0.58, 0.36]), z.shape + (3,)).copy()   # ground
        if base is not None:
            rock = (z - base) > 0.15
            rgb[rock] = [0.55, 0.53, 0.50]                                  # rocks and stumps
    img = np.clip(rgb * shade[..., None], 0, 1)
    Image.fromarray((np.flipud(img) * 255).astype(np.uint8)).save(d / 'terrain_visual.png')   # v = 0 at the bottom


def build(src: Path, out_root: Path, box: tuple[float, float, float, float], cell: float, color: str,
          scenario: str | None, size: tuple[int, int]) -> Path:
    meta = json.loads((src / 'metadata.json').read_text())
    name = src.name
    terrain = Path(meta['params']['source'])
    tcell = float(meta['params']['cell_m'])
    rocks = meta['params'].get('rocks', True)
    h = np.load(terrain / ('heightmap.npy' if rocks else 'heightmap_base.npy'), mmap_mode='r')
    base = np.load(terrain / 'heightmap_base.npy', mmap_mode='r') if (terrain / 'heightmap_base.npy').exists() else None
    x0, y0, x1, y1 = box
    k = max(1, int(round(cell / tcell)))
    c0, c1 = max(0, int(x0 / tcell)), min(h.shape[1], int(x1 / tcell) + 1)
    r0, r1 = max(0, int(y0 / tcell)), min(h.shape[0], int(y1 / tcell) + 1)
    z = np.asarray(h[r0:r1:k, c0:c1:k], dtype=np.float64)
    zb = np.asarray(base[r0:r1:k, c0:c1:k], dtype=np.float64) if base is not None and rocks else None
    rho = m_static = None
    if color in ('rho', 'tilt'):
        from lattice_loop.maps import load_config, load_prmm
        cfg = load_config(scenario, 0.7)
        rho = np.asarray(load_prmm(cfg).worst[r0:r1:k, c0:c1:k], dtype=np.float64)
    if color == 'tilt':
        from lattice_loop import tilt
        t = tilt.MappedTilt(cfg['scenario']['map']['dataset'], float(cfg['tilt']['r_fit_m']))
        veh = tilt.Vehicle.from_cfg(cfg['vehicle'])
        tan = np.hypot(np.asarray(t.zx[r0:r1:k, c0:c1:k], float), np.asarray(t.zy[r0:r1:k, c0:c1:k], float))
        mu = float(meta['params'].get('friction', 0.7))
        with np.errstate(divide='ignore'):
            m_static = min(mu, veh.track / 2 / veh.h) / tan          # slide or side tip, across the slope
    d = out_root / name
    d.mkdir(parents=True, exist_ok=True)
    for f in ('heightmap.png', 'heights.npy', 'metadata.json'):
        if (d / f).exists():
            (d / f).unlink()
        os.link(src / f, d / f)                                   # the same collision data
    write_mesh(d, z, zb, rho, c0 * tcell, r0 * tcell, k * tcell, color, m_static)
    sdf = (src / f'{name}.sdf').read_text()
    visual = f'''
    <model name="terrain_visual">
      <static>true</static>
      <pose>0 0 0 0 0 0</pose>
      <link name="link">
        <visual name="visual">
          <geometry><mesh><uri>file://{d / 'terrain_visual.obj'}</uri></mesh></geometry>
          <material>
            <ambient>1 1 1 1</ambient>
            <diffuse>1 1 1 1</diffuse>
            <specular>0 0 0 1</specular>
            <pbr><metal>
              <albedo_map>file://{d / 'terrain_visual.png'}</albedo_map>
              <roughness>1.0</roughness>
              <metalness>0.0</metalness>
            </metal></pbr>
          </material>
        </visual>
      </link>
    </model>
'''
    sdf = sdf.replace('  </world>', visual + '  </world>')
    (d / f'{name}.sdf').write_text(sdf)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    zc = float(np.median(z))
    span = max(x1 - x0, y1 - y0)
    cam = f'{cx:.1f} {cy - 0.6 * span:.1f} {zc + 0.7 * span:.1f} 0 0.85 1.5708'
    (d / 'gui.config').write_text(GUI.format(w=size[0], h=size[1], cam=cam, hidden=hidden_plugins()))
    print(f'{d / (name + ".sdf")}: visual {z.shape[1]} x {z.shape[0]} vertices at {k * tcell:g} m, '
          f'box x {x0:.0f}..{x1:.0f}, y {y0:.0f}..{y1:.0f} m, color {color}')
    return d / f'{name}.sdf'


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('src_world', type=Path, help='collision-only world folder, e.g. worlds/level7_full_mu07')
    ap.add_argument('--box', type=float, nargs=4, required=True, metavar=('X0', 'Y0', 'X1', 'Y1'))
    ap.add_argument('--output', type=Path, required=True, help='worlds_dir for gz_loop.launch.py')
    ap.add_argument('--cell', type=float, default=0.2, help='vertex spacing of the visual mesh [m]')
    ap.add_argument('--color', choices=['terrain', 'rho', 'tilt'], default='terrain')
    ap.add_argument('--scenario', default=None, help='--color rho, tilt: a scenario of the dataset (for its PRMM)')
    ap.add_argument('--size', type=int, nargs=2, default=[1280, 720], help='GUI window size [px]')
    a = ap.parse_args(argv)
    build(a.src_world.resolve(), a.output.resolve(), tuple(a.box), a.cell, a.color, a.scenario, tuple(a.size))


if __name__ == '__main__':
    main()
