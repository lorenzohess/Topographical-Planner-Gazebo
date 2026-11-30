"""World files for the loop: run copies of terrain worlds, a flat test world, spawn height."""

from __future__ import annotations

import json
import os
import re

import numpy as np


def mu_tag(mu: float) -> str:
    """The friction part of a world name, as make_worlds.sh makes it from the text of mu:
    0.7 -> '07', 0.25 -> '025', 1.0 -> '10'."""
    return repr(float(mu)).replace('.', '')


def check_friction(world_dir: str, mu: float) -> None:
    """Stop if the world's metadata.json gives another friction than mu (the planner uses mu)."""
    meta = os.path.join(world_dir, 'metadata.json')
    if not os.path.isfile(meta):
        return
    f = json.load(open(meta)).get('params', {}).get('friction')
    if f is not None and abs(float(f) - float(mu)) > 1e-9:
        raise RuntimeError(f'{world_dir} has friction {f}, but the run has mu {mu}')


def world_name(sdf_path: str) -> str:
    m = re.search(r'<world\s+name\s*=\s*"([^"]+)"', open(sdf_path).read())
    if not m:
        raise ValueError(f'no <world name=...> in {sdf_path}')
    return m.group(1)


def loop_copy(sdf_path: str, real_time_factor: float = 0.0, sensors: bool = False) -> str:
    """Copy of a world next to it (relative URIs keep working), with real_time_factor (0, for
    lock-stepped runs: no wall-clock throttling of the steps; 1: real time), and without the
    Sensors and IMU systems when `sensors` is false (the MRZR has no sensors; the Sensors system
    starts a renderer). With `sensors` true it keeps them, or adds the Sensors system (the chase
    camera of a recording); the copy is then <name>_loop[_rtf..]_sensors.sdf. Returns the copy's path: <name>_loop.sdf for real_time_factor 0, else
    <name>_loop_rtf<factor>.sdf. The world name is unchanged."""
    text = open(sdf_path).read()
    text = re.sub(r'<real_time_factor>[^<]*</real_time_factor>',
                  f'<real_time_factor>{real_time_factor:g}</real_time_factor>', text)
    if not sensors:
        text = re.sub(r'\s*<plugin filename="gz-sim-sensors-system".*?</plugin>', '', text, flags=re.S)
        text = re.sub(r'\s*<plugin filename="gz-sim-imu-system"[^>]*/>', '', text)
    if sensors and 'gz-sim-sensors-system' not in text:     # e.g. the chase camera of a recording
        text = text.replace('<plugin filename="gz-sim-physics-system"',
                            '<plugin filename="gz-sim-sensors-system" name="gz::sim::systems::Sensors">'
                            '<render_engine>ogre2</render_engine></plugin>\n    <plugin filename="gz-sim-physics-system"', 1)
    tag = '' if real_time_factor == 0 else f'_rtf{real_time_factor:g}'.replace('.', 'p')
    tag += '_sensors' if sensors else ''
    out = sdf_path[:-4] + f'_loop{tag}.sdf'
    tmp = f'{out}.{os.getpid()}.tmp'         # runs started together never read a half-written copy
    with open(tmp, 'w') as f:
        f.write(text)
    os.replace(tmp, out)
    return out


def flat_world(path: str, mu: float, name: str = 'flat', real_time_factor: float = 0.0) -> str:
    """A flat ground plane with friction mu, the terrain worlds' physics (1 ms, dartsim)."""
    sdf = f'''<?xml version="1.0"?>
<sdf version="1.9">
  <world name="{name}">
    <physics name="1ms" type="ignored">
      <max_step_size>0.001</max_step_size>
      <real_time_factor>{real_time_factor:g}</real_time_factor>
    </physics>
    <plugin filename="gz-sim-physics-system" name="gz::sim::systems::Physics"/>
    <plugin filename="gz-sim-user-commands-system" name="gz::sim::systems::UserCommands"/>
    <plugin filename="gz-sim-scene-broadcaster-system" name="gz::sim::systems::SceneBroadcaster"/>
    <gravity>0 0 -9.81</gravity>
    <light type="directional" name="sun">
      <pose>0 0 100 0 0 0</pose>
      <direction>-0.5 0.3 -0.8</direction>
    </light>
    <model name="ground">
      <static>true</static>
      <link name="link">
        <collision name="collision">
          <geometry><plane><normal>0 0 1</normal><size>2000 2000</size></plane></geometry>
          <surface><friction><ode><mu>{mu:g}</mu><mu2>{mu:g}</mu2></ode></friction></surface>
        </collision>
        <visual name="visual">
          <geometry><plane><normal>0 0 1</normal><size>2000 2000</size></plane></geometry>
        </visual>
      </link>
    </model>
  </world>
</sdf>
'''
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, 'w') as f:
        f.write(sdf)
    return path


def terrain_height(sdf_path: str, x: float, y: float, reach_m: float = 2.0):
    """Highest ground within reach_m of (x, y) from the world's heights.npy (as stateLattice's
    spawn.launch.py), or None for worlds without one."""
    folder = os.path.dirname(sdf_path)
    hpath, mpath = os.path.join(folder, 'heights.npy'), os.path.join(folder, 'metadata.json')
    if not (os.path.exists(hpath) and os.path.exists(mpath)):
        return None
    z = np.load(hpath, mmap_mode='r')             # a 1 km map has 10^8 cells
    params = json.load(open(mpath))['params']
    sx, sy = params['size']
    x0, y0 = params.get('origin', [-sx / 2, -sy / 2])
    n = z.shape[0]
    col = int(round((x - x0) / sx * (n - 1)))
    row = int(round((y0 + sy - y) / sy * (n - 1)))
    if not (0 <= col < n and 0 <= row < n):
        return None
    r = int(np.ceil(reach_m / (sx / (n - 1))))
    return float(z[max(row - r, 0):row + r + 1, max(col - r, 0):col + r + 1].max())
