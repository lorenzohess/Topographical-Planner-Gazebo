"""
Find world files by name and rebuild the terrain mesh that git doesn't keep.

A world can be given as a path to its .sdf or just its folder name
(`terrain_0100`), looked up in /ros_ws/worlds, ./worlds and the package's
worlds. Anything else (e.g. `empty.sdf`) is passed to Gazebo unchanged.

terrain.obj (~200 MB) is too large for git, so committed worlds leave it out
and it is rebuilt here from heights.npy (a few seconds) on first launch.
"""

import json
import os
from types import SimpleNamespace

import numpy as np


def world_dirs():
    dirs = [os.path.join('/ros_ws', 'worlds'), os.path.join(os.getcwd(), 'worlds')]
    try:
        from ament_index_python.packages import get_package_share_directory
        dirs.append(os.path.join(get_package_share_directory('stateLattice'), 'worlds'))
    except Exception:
        pass
    return dirs


def find_world(world):
    """Path of the world's .sdf for a path or a world name; `world` unchanged if not found."""
    if os.path.isfile(world):
        return os.path.abspath(world)
    name = os.path.basename(world.rstrip('/'))
    name = name[:-4] if name.endswith('.sdf') else name
    for d in world_dirs():
        path = os.path.join(d, name, f'{name}.sdf')
        if os.path.isfile(path):
            return path
    return world


def ensure_terrain_mesh(sdf_path):
    """Write the world's terrain.obj from heights.npy if the world uses it and it's missing."""
    folder = os.path.dirname(sdf_path)
    obj = os.path.join(folder, 'terrain.obj')
    hpath = os.path.join(folder, 'heights.npy')
    mpath = os.path.join(folder, 'metadata.json')
    if os.path.exists(obj) or not os.path.isfile(sdf_path):
        return False
    if not (os.path.exists(hpath) and os.path.exists(mpath)):
        return False
    if 'terrain.obj' not in open(sdf_path).read():
        return False
    from stateLattice import terrain_generator as tg
    print(f'[world] building {obj} from heights.npy (first launch only) ...', flush=True)
    z = np.load(hpath).astype(np.float64)
    sx, sy = json.load(open(mpath))['params']['size']
    n = z.shape[0]
    X, Y = np.meshgrid(np.linspace(-sx / 2, sx / 2, n), np.linspace(sy / 2, -sy / 2, n))
    gen = SimpleNamespace(n=n, sx=sx, sy=sy, dx=sx / (n - 1), dy=sy / (n - 1), X=X, Y=Y, z=z)
    tg.write_terrain_mesh(obj, gen, float(z.min()))
    return True
