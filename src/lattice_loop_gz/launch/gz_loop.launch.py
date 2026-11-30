"""
The full loop with Gazebo:
Gazebo -> /ground_truth/odom -> stepper -> /vehicle/state -> perception stub -> planner
-> controller -> /cmd_vel -> Gazebo.

step_mode:=lockstep (the default, deterministic): Gazebo stays paused; the stepper advances 50
physics steps after each /controller/ack, once Gazebo has the command of the tick. The search has
no wall-clock limit (plan_time_cap_s auto = none).
step_mode:=realtime (not deterministic): after the first tick, Gazebo runs at real time and uses
the latest command; planning time costs sim time. plan_time_cap_s auto = 2.0 s.

    ros2 launch lattice_loop_gz gz_loop.launch.py scenario:=terrain_0100_sw_ne mu:=0.7 rocks:=false \
        run_dir:=results/runs/<name>

The world is <worlds_dir>/<dataset>[_norocks]_mu<07|05|03> (scripts/make_worlds.sh), <dataset> the
scenario's PRMM dataset. The vehicle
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
from lattice_loop_gz.worlds import check_friction, mu_tag, world_name

BAG_TOPICS = ['/vehicle/state', '/ground_truth/odom', '/planner/path', '/planner/speed_cap', '/planner/status',
              '/controller/debug', '/controller/ack', '/cmd_vel', '/clock', '/loop/done']

GZ_ARGS = {
    'worlds_dir': (str(ROOT / 'worlds'), 'folder with the generated worlds'),
    'wheel_slip': ('true', 'WheelSlip on the tires'),
    'slip_scale': ('1.0', 'slip compliance multiplier'),
    'steer_p_gain': ('10.0', 'Ackermann plugin steering P gain [1/s]; 1.0 is the plugin default (~1 s lag)'),
    'steps_per_tick': ('50', 'physics steps per tick (1 ms each)'),
    'step_mode': ('lockstep', 'lockstep (Gazebo waits for the command of each tick; deterministic) | realtime '
                              '(Gazebo runs at real time with the latest command)'),
    'bag': ('true', 'record a rosbag'),
    'gzlog': ('true', 'record a Gazebo state log'),
    'gui': ('false', 'also open the Gazebo window'),
    'chase_camera': ('false', 'box vehicle: a camera 6 m behind it on gz topic /chase_cam (lattice_loop_gz.record)'),
    'prmmviz': ('false', 'stream the vehicle, plan and driven trail to prmmviz (scripts/prmmviz.sh)'),
    'prmmviz_url': ('http://localhost:8000', 'prmmviz address'),
}


def setup(context):
    a = {k: LC(k).perform(context) for k in list(ARGS) + list(GZ_ARGS)}
    mode = a['step_mode']
    if mode not in ('lockstep', 'realtime'):
        raise RuntimeError(f'step_mode must be lockstep or realtime, not {mode!r}')
    if a['plan_time_cap_s'] in ('auto', ''):
        a['plan_time_cap_s'] = '2.0' if mode == 'realtime' else '0.0'
    mu = float(a['mu'])
    rocks = a['rocks'].lower() in ('true', '1')
    tag = mu_tag(mu)
    ssp_overrides = json.loads(a['ssp_overrides'] or '{}')
    sc = load_config(a['scenario'], mu, ssp_overrides)['scenario']
    dataset = sc['map']['dataset']
    name = f"{dataset}{'' if rocks else '_norocks'}_mu{tag}"
    sdf = os.path.join(a['worlds_dir'], name, f'{name}.sdf')
    if not os.path.isfile(sdf):
        raise RuntimeError(f'{sdf} not found: run DATASET={dataset} src/lattice_loop_gz/scripts/make_worlds.sh "" {mu}')
    check_friction(os.path.dirname(sdf), mu)
    yaw_deg = math.degrees(float(psi_to_yaw(sc['start']['psi_deg'])))
    run_dir = os.path.abspath(a['run_dir'])
    os.makedirs(run_dir, exist_ok=True)
    meta = json.loads(a['meta_json'] or '{}')
    meta.update(vehicle='gazebo', vehicle_model=a['vehicle'], world=name, window_m=float(a['window_m']), start_mode=a['start_mode'],
                rho_point=a['rho_point'], prmm_heading=a['prmm_heading'], crop_margin_m=float(a['crop_margin_m']),
                footprint=a['footprint'], footprint_margin_m=float(a['footprint_margin_m']),
                wheel_slip=a['wheel_slip'], slip_scale=float(a['slip_scale']),
                steer_p_gain=float(a['steer_p_gain']), step_mode=mode,
                plan_time_cap_s=float(a['plan_time_cap_s']), heuristic_cell_m=float(a['heuristic_cell_m']),
                ssp_overrides=ssp_overrides, lower_speed=a['lower_speed'].lower() in ('true', '1'))
    stepper = Node(package='lattice_loop_gz', executable='gz_stepper', name='gz_stepper', output='screen',
                   parameters=[{'world': world_name(sdf), 'steps_per_tick': int(a['steps_per_tick']), 'mode': mode,
                                'max_sim_time_s': float(a['max_sim_time_s']) + 10.0}])
    gz_share = get_package_share_directory('lattice_loop_gz')
    loop_share = get_package_share_directory('lattice_loop')
    actions = [
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(gz_share, 'launch', 'vehicle_world.launch.py')),
            launch_arguments={'world': sdf, 'run_dir': run_dir, 'x': str(sc['start']['x_m']),
                              'y': str(sc['start']['y_m']), 'yaw_deg': f'{yaw_deg:.4f}', 'paused': 'true',
                              'real_time_factor': '1' if mode == 'realtime' else '0',
                              'vehicle': a['vehicle'],
                              'wheel_slip': a['wheel_slip'], 'slip_scale': a['slip_scale'], 'steer_p_gain': a['steer_p_gain'],
                              'record_path': os.path.join(run_dir, 'gzlog') if a['gzlog'].lower() in ('true', '1') else '',
                              'gui': a['gui'], 'chase_camera': a['chase_camera'],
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
