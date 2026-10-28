#!/usr/bin/env python3
"""
Convert a terrain from the terrain-prmm-data repo (Simran's terrain_XXXX) into
a Gazebo (gz sim Harmonic) world, in the same layout terrain_generator.py
writes, so sim.launch.py can load it and spawn the MRZR on it.

World coordinates are the PRMM's: heightmap / PRMM cell (row i, col j) is at
world (x, y) = (cell_m * j, cell_m * i), with no half-cell offset. A path
planned on the PRMM can therefore be driven in Gazebo without any transform.

The source grid (e.g. 1000 x 1000) is padded at its +x / +y edges by repeating
the edge heights up to the 2^k + 1 size gz heightmaps need (1025), so every
source cell stays exactly on a heightmap vertex. Real data covers
[0, (N-1) * cell_m] in x and y; the strip beyond is padding.

Rocks are already part of heightmap.npy (heightmap - heightmap_base), so no
separate rock models are added; rocks.csv only drives the texture.

Outputs (in <output>/<name>/), as terrain_generator.py:
    <name>.sdf, heightmap.png, terrain.obj, terrain.mtl, terrain_color.png
    heights.npy, slope.npy   north-up grids used by sim.launch.py
    preview.png              PRMM passability over a hillshade (if PRMM found)
    metadata.json            source, grid layout, origin, PRMM coverage
    gui.config               start camera over the map (sim.launch.py uses it)

The world hides the GUI's reference grid (it sits at the map's corner).

Typical use (from /ros_ws):
    ros2 run stateLattice terrain_to_world terrain/terrain/terrain_0100
    ros2 run stateLattice terrain_to_world terrain/terrain/terrain_0100 --no-rocks
    ros2 launch stateLattice sim.launch.py \
        world:=/ros_ws/worlds/terrain_0100/terrain_0100.sdf x:=50 y:=50
"""

import argparse
import glob
import json
import math
import os
import re
import sys
from types import SimpleNamespace

import numpy as np
from PIL import Image

try:
    from stateLattice import terrain_generator as tg
except ImportError:                                       # run as a plain script
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from stateLattice import terrain_generator as tg


def load_source(terrain_dir):
    for f in ('params.json', 'heightmap.npy'):
        if not os.path.exists(os.path.join(terrain_dir, f)):
            raise SystemExit(
                f'No {f} in {terrain_dir}\n'
                f'Relative paths start from the current folder ({os.getcwd()}); '
                f'run from /ros_ws or give an absolute path, e.g.\n'
                f'  ros2 run stateLattice terrain_to_world '
                f'/ros_ws/terrain/terrain/terrain_0100 --output /ros_ws/worlds')
    params = json.load(open(os.path.join(terrain_dir, 'params.json')))
    h = np.load(os.path.join(terrain_dir, 'heightmap.npy')).astype(np.float64)
    base_path = os.path.join(terrain_dir, 'heightmap_base.npy')
    base = np.load(base_path).astype(np.float64) if os.path.exists(base_path) else None
    if h.ndim != 2 or h.shape[0] != h.shape[1]:
        raise SystemExit(f'heightmap.npy must be a square 2-D grid, got {h.shape}')
    return params, h, base


def load_prmm(prmm_dir, name):
    """Per-heading fused rho = min(rho_lg, rho_lr), stacked (headings, N, N)."""
    meta_path = os.path.join(prmm_dir, f'{name}_prmm.json')
    npz_path = os.path.join(prmm_dir, f'{name}_prmm.npz')
    if not (os.path.exists(meta_path) and os.path.exists(npz_path)):
        return None, None
    meta = json.load(open(meta_path))
    z = np.load(npz_path)
    rho = np.stack([np.minimum(z[f'rho_lg_h{p:03d}'], z[f'rho_lr_h{p:03d}'])
                    for p in meta['headings']])
    return meta, rho


def pad_to_gz(grid, n):
    """Pad rows (+y) and columns (+x) at the far end by repeating the edge."""
    extra = n - grid.shape[0]
    return np.pad(grid, ((0, extra), (0, extra)), mode='edge')


def hillshade(z, cell):
    """Same shading as terrain_generator.write_maps, so previews look alike."""
    gy, gx = np.gradient(z, cell, cell)
    az, alt = math.radians(315), math.radians(45)
    shade = (math.sin(alt) + math.cos(alt) * (gx * -math.sin(az) + gy * math.cos(az))
             ) / np.sqrt(1 + gx ** 2 + gy ** 2)
    return np.clip(shade, 0, 1)


def prmm_coverage(rho):
    """Shares of cells passable at every / some / no heading (rho >= 1)."""
    ok = rho >= 1.0
    return {
        'pass_all_headings_pct': round(100 * float(ok.all(axis=0).mean()), 2),
        'heading_dependent_pct': round(100 * float((ok.any(axis=0) & ~ok.all(axis=0)).mean()), 2),
        'fail_all_headings_pct': round(100 * float((~ok.any(axis=0)).mean()), 2),
    }


def write_preview(path, z_north, rho_north, cell):
    """Green: passable at every heading; yellow: at some; red: at none."""
    ok = rho_north >= 1.0
    col = np.empty(rho_north.shape[1:] + (3,))
    col[...] = (225, 190, 60)                          # heading-dependent
    col[ok.all(axis=0)] = (90, 170, 80)                # passable at every heading
    col[~ok.any(axis=0)] = (200, 60, 50)               # passable at none
    img = col * (0.35 + 0.65 * hillshade(z_north, cell))[..., None]
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(path)


def tint_rocks(out_dir, bump_north, px):
    """Paint the rock bumps (heightmap - base) grey on the generated texture."""
    path = os.path.join(out_dir, 'terrain_color.png')
    col = np.asarray(Image.open(path), dtype=np.float64)
    w = tg._smoothstep((tg._resample(bump_north, px) - 0.02) / 0.08)[..., None]
    rock = np.array([118, 114, 108])
    col = col * (1 - w) + rock * w
    Image.fromarray(np.clip(col, 0, 255).astype(np.uint8), 'RGB').save(path)


def default_gui_config():
    """Path of gz-sim's stock gui.config, or None."""
    try:
        from ament_index_python.packages import get_package_prefix
        prefixes = [os.path.join(get_package_prefix('gz_sim_vendor'), 'opt', 'gz_sim_vendor')]
    except Exception:
        prefixes = []
    prefixes += glob.glob('/opt/ros/*/opt/gz_sim_vendor')
    for prefix in prefixes:
        path = os.path.join(prefix, 'share', 'gz', 'gz-sim8', 'gui', 'gui.config')
        if os.path.exists(path):
            return path
    return None


def write_gui_config(out_dir, cx, cy, extent):
    """Stock GUI layout with the start camera south of the map, looking north over it."""
    src = default_gui_config()
    if src is None:
        return None
    text = open(src).read()
    back, up = 0.55 * extent, 0.6 * extent            # whole map in view
    pitch = math.atan2(up, back)
    pose = f'{cx:.1f} {cy - back:.1f} {up:.1f} 0 {pitch:.3f} {math.pi / 2:.4f}'
    text, n = re.subn(r'<camera_pose>[^<]*</camera_pose>',
                      f'<camera_pose>{pose}</camera_pose>', text)
    if n != 1:
        return None
    path = os.path.join(out_dir, 'gui.config')
    with open(path, 'w') as f:
        f.write(text)
    return path


def convert(args):
    terrain_dir = os.path.abspath(args.terrain_dir)
    src_name = os.path.basename(terrain_dir.rstrip('/'))
    name = args.name or src_name + ('_norocks' if args.no_rocks else '')
    params, h, base = load_source(terrain_dir)
    if args.no_rocks:
        if base is None:
            raise SystemExit(f'--no-rocks needs heightmap_base.npy in {terrain_dir}')
        rock_height = h - base
        h = base                                       # terrain without the rocks
    cell = float(args.cell or params.get('scale_map', 0.1))
    n_src = h.shape[0]
    n = 2 ** int(math.ceil(math.log2(n_src - 1))) + 1      # gz: square, 2^k + 1
    s = (n - 1) * cell
    out_dir = os.path.abspath(os.path.join(args.output, name))
    os.makedirs(out_dir, exist_ok=True)

    # north-up grids (row 0 = +y), the layout terrain_generator.py uses
    z = np.flipud(pad_to_gz(h, n))
    xs = np.linspace(-s / 2, s / 2, n)                      # relative to the grid centre
    ys = np.linspace(s / 2, -s / 2, n)
    X, Y = np.meshgrid(xs, ys)
    gy, gx = np.gradient(z, cell, cell)
    gen = SimpleNamespace(
        a=SimpleNamespace(name=name, seed=int(params.get('seed', 0)),
                          caution_slope=15.0, max_slope=30.0, friction=args.friction),
        n=n, sx=s, sy=s, dx=cell, dy=cell, X=X, Y=Y, z=z,
        slope=np.degrees(np.arctan(np.hypot(gx, gy))), obstacles=[], features=[])

    zmin, span = tg.write_heightmap(os.path.join(out_dir, 'heightmap.png'), z)
    tg.write_terrain_mesh(os.path.join(out_dir, 'terrain.obj'), gen, zmin)
    tg.write_terrain_texture(out_dir, gen, args.texture_size)
    if base is not None and not args.no_rocks:
        tint_rocks(out_dir, np.flipud(pad_to_gz(h - base, n)), args.texture_size)
    data_max = (n_src - 1) * cell
    variant = ' WITHOUT ROCKS (heightmap_base.npy)' if args.no_rocks else ''
    note = (f'Converted from {src_name}{variant} (terrain-prmm-data, seed {gen.a.seed}) by '
            f'stateLattice terrain_to_world.py.\n'
            f'     World xy = PRMM metres: cell (row i, col j) is at ({cell:g} j, {cell:g} i).\n'
            f'     Data covers x, y in [0, {data_max:.1f}] m; up to {s:.1f} m is edge padding.')
    world = tg.write_world(out_dir, gen, zmin, span, center=(s / 2, s / 2), note=note,
                           grid=False)
    gui = write_gui_config(out_dir, data_max / 2, data_max / 2, data_max)
    np.save(os.path.join(out_dir, 'heights.npy'), z.astype(np.float32))
    np.save(os.path.join(out_dir, 'slope.npy'), gen.slope.astype(np.float32))

    prmm_dir = args.prmm or os.path.join(os.path.dirname(os.path.dirname(terrain_dir)),
                                         'prmm', src_name)
    prmm_meta, rho = load_prmm(prmm_dir, src_name)
    coverage = None
    if rho is not None and args.no_rocks:
        # the PRMM was computed from the rocky terrain, so it does not describe
        # this world; keep its coverage in metadata only for reference
        coverage = prmm_coverage(rho)
    elif rho is not None:
        if rho.shape[1:] != h.shape:
            raise SystemExit(f'PRMM grid {rho.shape[1:]} does not match heightmap {h.shape}')
        rho_north = np.stack([np.flipud(pad_to_gz(r, n)) for r in rho])
        write_preview(os.path.join(out_dir, 'preview.png'), z, rho_north, cell)
        coverage = prmm_coverage(rho)                  # real data only, not the padding

    meta = {
        'params': {
            'name': name,
            'source': terrain_dir,
            'prmm': prmm_dir if rho is not None else None,
            'size': [s, s],
            'origin': [0.0, 0.0],             # world xy of the south-west grid vertex
            'cell_m': cell,
            'data_extent_m': [data_max, data_max],
            'pad_cells': n - n_src,
            'friction': args.friction,
            'rocks': not args.no_rocks,
            'heightmap': 'heightmap_base.npy' if args.no_rocks else 'heightmap.npy',
            'texture_size': args.texture_size,
            'source_params': {k: params[k] for k in
                              ('terrain_id', 'config', 'tier', 'seed', 'max_slope_deg',
                               'n_rocks_placed', 'terrain_size_m') if k in params},
        },
        'grid': {'pixels': n, 'cell_x': cell, 'cell_y': cell,
                 'row0': '+y (north)', 'col0': 'x = 0 (west)',
                 'height_min': zmin, 'height_max': zmin + span},
        'prmm_coverage_pct': coverage,
        'prmm_headings': prmm_meta['headings'] if prmm_meta else None,
    }
    with open(os.path.join(out_dir, 'metadata.json'), 'w') as f:
        json.dump(meta, f, indent=1)

    print(f'World      : {world}')
    print(f'Grid       : {n_src} -> {n} px (padded), cell {cell:g} m, '
          f'data {data_max:.1f} m, world {s:.1f} m')
    print(f'Heights    : {zmin:.2f} .. {zmin + span:.2f} m')
    if args.no_rocks:
        print(f'Rocks      : removed (max rock height was {rock_height.max():.2f} m); the PRMM '
              f'describes the rocky terrain, so no preview.png')
    elif coverage:
        print(f'PRMM       : all headings {coverage["pass_all_headings_pct"]}%  '
              f'heading-dependent {coverage["heading_dependent_pct"]}%  '
              f'none {coverage["fail_all_headings_pct"]}%')
    else:
        print(f'PRMM       : not found in {prmm_dir} (no preview.png)')
    print(f'GUI        : {gui or "stock gui.config not found; default camera"}')
    print(f'Run        : ros2 launch stateLattice sim.launch.py world:={world} '
          f'x:={data_max / 2:.1f} y:={data_max / 2:.1f}')
    return world


def build_parser():
    p = argparse.ArgumentParser(
        description='Convert a terrain-prmm-data terrain into a Gazebo world.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    p.add_argument('terrain_dir', help='folder with heightmap.npy and params.json')
    p.add_argument('--name', default=None, help='world name (default: the folder name)')
    p.add_argument('--output', default='worlds', help='output directory')
    p.add_argument('--prmm', default=None,
                   help='PRMM folder (default: <repo>/prmm/<name> next to the terrain)')
    p.add_argument('--cell', type=float, default=None,
                   help='metres per cell (default: params.json scale_map)')
    p.add_argument('--no-rocks', action='store_true',
                   help='use heightmap_base.npy (terrain without rocks); world name gets _norocks')
    p.add_argument('--friction', type=float, default=0.9, help='ground friction coefficient')
    p.add_argument('--texture-size', type=int, default=2048,
                   help='ground colour texture size [px]')
    return p


def main(argv=None):
    convert(build_parser().parse_args(argv))


if __name__ == '__main__':
    main()
