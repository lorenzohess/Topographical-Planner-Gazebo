"""
The full loop, lock-stepped with Gazebo:
Gazebo (paused) -> /ground_truth/odom -> stepper -> /vehicle/state -> perception stub -> planner
-> controller -> /cmd_vel -> Gazebo; the stepper advances 50 physics steps after each /controller/ack.

    ros2 launch lattice_loop_gz gz_loop.launch.py scenario:=terrain_0100_sw_ne mu:=0.7 rocks:=false \
        run_dir:=results/runs/<name>

The world is <worlds_dir>/terrain_0100[_norocks]_mu<07|05|03> (scripts/make_worlds.sh). The vehicle
spawns on the scenario's start pose. Writes to run_dir: the run monitor's run.npz and summary.json,
a rosbag (bag/, mcap) and Gazebo's state log (gzlog/, for gz sim --playback).
"""

import json
import math
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (DeclareLaunchArgument, EmitEvent, ExecuteProcess, IncludeLaunchDescription,
                            OpaqueFunction, RegisterEventHandler)
from launch.event_handlers import OnProcessExit
from launch.events import Shutdown
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration as LC
from launch_ros.actions import Node

from lattice_loop.launch_args import ARGS
from lattice_loop.maps import ROOT, load_config, psi_to_yaw
from lattice_loop_gz.worlds import world_name

BAG_TOPICS = ['/vehicle/state', '/ground_truth/odom', '/planner/path', '/planner/speed_cap', '/planner/status',
              '/controller/debug', '/controller/ack', '/cmd_vel', '/clock', '/loop/done']

GZ_ARGS = {
    'worlds_dir': (str(ROOT / 'worlds'), 'folder with the generated worlds'),
    'wheel_slip': ('true', 'WheelSlip on the tires'),
    'slip_scale': ('1.0', 'slip compliance multiplier'),
    'steer_p_gain': ('10.0', 'Ackermann plugin steering P gain [1/s]; 1.0 is the plugin default (~1 s lag)'),
    'steps_per_tick': ('50', 'physics steps per tick (1 ms each)'),
    'bag': ('true', 'record a rosbag'),
    'gzlog': ('true', 'record a Gazebo state log'),
    'gui': ('false', 'also open the Gazebo window'),
    'prmmviz': ('false', 'stream the vehicle, plan and driven trail to prmmviz (scripts/prmmviz.sh)'),
    'prmmviz_url': ('http://localhost:8000', 'prmmviz address'),
}


def setup(context):
    a = {k: LC(k).perform(context) for k in list(ARGS) + list(GZ_ARGS)}
    mu = float(a['mu'])
    rocks = a['rocks'].lower() in ('true', '1')
    tag = f'{mu:.1f}'.replace('.', '')
    name = f"terrain_0100{'' if rocks else '_norocks'}_mu{tag}"
    sdf = os.path.join(a['worlds_dir'], name, f'{name}.sdf')
    if not os.path.isfile(sdf):
        raise RuntimeError(f'{sdf} not found: run src/lattice_loop_gz/scripts/make_worlds.sh')
    sc = load_config(a['scenario'], mu)['scenario']
    yaw_deg = math.degrees(float(psi_to_yaw(sc['start']['psi_deg'])))
    run_dir = os.path.abspath(a['run_dir'])
    os.makedirs(run_dir, exist_ok=True)
    meta = json.loads(a['meta_json'] or '{}')
    meta.update(vehicle='gazebo', vehicle_model=a['vehicle'], world=name, window_m=float(a['window_m']), start_mode=a['start_mode'],
                rho_point=a['rho_point'], prmm_heading=a['prmm_heading'], crop_margin_m=float(a['crop_margin_m']),
                footprint=a['footprint'], footprint_margin_m=float(a['footprint_margin_m']),
                wheel_slip=a['wheel_slip'], slip_scale=float(a['slip_scale']),
                steer_p_gain=float(a['steer_p_gain']))
    stepper = Node(package='lattice_loop_gz', executable='gz_stepper', name='gz_stepper', output='screen',
                   parameters=[{'world': world_name(sdf), 'steps_per_tick': int(a['steps_per_tick']),
                                'max_sim_time_s': float(a['max_sim_time_s']) + 10.0}])
    gz_share = get_package_share_directory('lattice_loop_gz')
    loop_share = get_package_share_directory('lattice_loop')
    actions = [
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(gz_share, 'launch', 'vehicle_world.launch.py')),
            launch_arguments={'world': sdf, 'run_dir': run_dir, 'x': str(sc['start']['x_m']),
                              'y': str(sc['start']['y_m']), 'yaw_deg': f'{yaw_deg:.4f}', 'paused': 'true',
                              'vehicle': a['vehicle'],
                              'wheel_slip': a['wheel_slip'], 'slip_scale': a['slip_scale'], 'steer_p_gain': a['steer_p_gain'],
                              'record_path': os.path.join(run_dir, 'gzlog') if a['gzlog'].lower() in ('true', '1') else '',
                              'gui': a['gui'],
                              }.items()),
        stepper,
        # the stepper stops when the run is over, or when Gazebo or the nodes stop answering
        RegisterEventHandler(OnProcessExit(target_action=stepper,
                                           on_exit=[EmitEvent(event=Shutdown(reason='stepper stopped'))])),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(loop_share, 'launch', 'nodes.launch.py')),
            launch_arguments={**{k: a[k] for k in ARGS}, 'meta_json': json.dumps(meta),
                              'rocks': 'true' if rocks else 'false'}.items()),
    ]
    if a['prmmviz'].lower() in ('true', '1'):
        actions.append(Node(package='lattice_loop', executable='prmmviz_bridge', name='prmmviz_bridge',
                            output='screen', parameters=[{'url': a['prmmviz_url'], 'vehicle': a['vehicle']}]))
    if a['bag'].lower() in ('true', '1'):
        actions.append(ExecuteProcess(cmd=['ros2', 'bag', 'record', '-s', 'mcap', '--use-sim-time',
                                           '-o', os.path.join(run_dir, 'bag'), *BAG_TOPICS], output='log'))
    return actions


def generate_launch_description():
    args = {**ARGS, **GZ_ARGS}
    return LaunchDescription(
        [DeclareLaunchArgument(k, default_value=v, description=d) for k, (v, d) in args.items()]
        + [OpaqueFunction(function=setup)])
