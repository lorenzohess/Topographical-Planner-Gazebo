"""Gazebo world with the collision heightmap only (no visual mesh), for large maps.

    python3 -m lattice_loop_gz.collision_world TERRAIN_DIR --output worlds --name NAME --friction 0.7 [--no-rocks]

stateLattice's terrain_to_world also writes a visual mesh (terrain.obj) and pads the grid to
2^k + 1 pixels; for a 1 km map at 0.1 m that is a 16385-pixel grid and a mesh of some 20 GB. The
loop's runs have no renderer (gz sim -s), so this world has the heightmap collision only, at the
terrain's own grid (DART takes any square size; measured on 2026-11-18 with 10001 x 10001 pixels).
The layout is terrain_to_world's: cell (row i, col j) of heightmap.npy is at world (cell j, cell i),
heights.npy is north-up (row 0 = +y), metadata.json has params.size and params.origin [0, 0].

Outputs in <output>/<name>/: <name>.sdf, heightmap.png (16 bit), heights.npy, metadata.json.
Without --no-rocks heightmap.npy is used, with it heightmap_base.npy.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

import numpy as np
from PIL import Image

SDF = '''<?xml version="1.0"?>
<!-- {note} -->
<sdf version="1.9">
  <world name="{name}">
    <physics name="1ms" type="ignored">
      <max_step_size>0.001</max_step_size>
      <real_time_factor>1.0</real_time_factor>
    </physics>
    <plugin filename="gz-sim-physics-system" name="gz::sim::systems::Physics"/>
    <plugin filename="gz-sim-user-commands-system" name="gz::sim::systems::UserCommands"/>
    <plugin filename="gz-sim-scene-broadcaster-system"
            name="gz::sim::systems::SceneBroadcaster"/>

    <gravity>0 0 -9.81</gravity>
    <scene>
      <ambient>0.6 0.6 0.6 1</ambient>
      <background>0.7 0.8 0.95 1</background>
      <grid>false</grid>
    </scene>

    <light type="directional" name="sun">
      <pose>0 0 100 0 0 0</pose>
      <diffuse>0.9 0.9 0.85 1</diffuse>
      <direction>-0.5 0.3 -0.8</direction>
    </light>

    <!-- Collision only: heightmap spanning 0..span; the model pose puts its south-west vertex at
         world (0, 0) and its lowest point at zmin (gz physics ignores <heightmap><pos>). -->
    <model name="terrain">
      <static>true</static>
      <pose>{c:.3f} {c:.3f} {zmin:.4f} 0 0 0</pose>
      <link name="link">
        <collision name="collision">
          <geometry>
            <heightmap>
              <uri>heightmap.png</uri>
              <size>{size:.3f} {size:.3f} {span:.4f}</size>
              <pos>0 0 0</pos>
            </heightmap>
          </geometry>
          <surface>
            <friction><ode><mu>{mu:g}</mu><mu2>{mu:g}</mu2></ode></friction>
          </surface>
        </collision>
      </link>
    </model>

  </world>
</sdf>
'''


def build(terrain_dir: Path, output: Path, name: str, friction: float, no_rocks: bool) -> Path:
    params = json.loads((terrain_dir / 'params.json').read_text())
    src = terrain_dir / ('heightmap_base.npy' if no_rocks else 'heightmap.npy')
    h = np.load(src, mmap_mode='r')
    if h.ndim != 2 or h.shape[0] != h.shape[1]:
        raise SystemExit(f'{src} must be a square 2-D grid, got {h.shape}')
    n = h.shape[0]
    cell = float(params.get('scale_map', params.get('cell_m', 0.1)))
    z = np.flipud(np.asarray(h, dtype=np.float32))            # north-up: row 0 = +y
    zmin, zmax = float(z.min()), float(z.max())
    span = max(zmax - zmin, 1e-3)
    size = (n - 1) * cell
    d = output / name
    d.mkdir(parents=True, exist_ok=True)
    png = np.round((z - zmin) / span * 65535.0).astype(np.uint16)
    tmp = d / f'heightmap.{os.getpid()}.png'
    Image.fromarray(png).save(tmp, compress_level=1)
    tmp.replace(d / 'heightmap.png')
    np.save(d / 'heights.npy', z)
    note = (f'Collision-only world from {terrain_dir} ({src.name}) by lattice_loop_gz.collision_world. '
            f'World xy = PRMM metres: cell (row i, col j) is at ({cell:g} j, {cell:g} i). '
            f'Height range {zmin:.2f} .. {zmax:.2f} m, height step {span / 65535 * 1000:.2f} mm.')
    sdf = d / f'{name}.sdf'
    sdf.write_text(SDF.format(note=note, name=name, c=size / 2, zmin=zmin, size=size, span=span, mu=friction))
    meta = {'params': {'name': name, 'source': str(terrain_dir), 'size': [size, size], 'origin': [0.0, 0.0],
                       'cell_m': cell, 'data_extent_m': [size, size], 'pad_cells': 0, 'friction': friction,
                       'rocks': not no_rocks, 'heightmap': src.name, 'visual': None},
            'grid': {'pixels': n, 'cell_x': cell, 'cell_y': cell, 'row0': '+y (north)', 'col0': 'x = 0 (west)',
                     'height_min': zmin, 'height_max': zmax}}
    (d / 'metadata.json').write_text(json.dumps(meta, indent=1))
    print(f'World      : {sdf}\nGrid       : {n} px, cell {cell:g} m, {size:.1f} m\nHeights    : {zmin:.2f} .. {zmax:.2f} m')
    return sdf


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('terrain_dir', type=Path)
    ap.add_argument('--output', type=Path, default=Path('worlds'))
    ap.add_argument('--name', required=True)
    ap.add_argument('--friction', type=float, default=0.7)
    ap.add_argument('--no-rocks', action='store_true')
    a = ap.parse_args(argv)
    build(a.terrain_dir.resolve(), a.output.resolve(), a.name, a.friction, a.no_rocks)


if __name__ == '__main__':
    main()
