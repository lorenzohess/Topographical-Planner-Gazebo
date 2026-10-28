"""
The loop with the kinematic bicycle stand-in instead of Gazebo (stage 3: controller test).

    ros2 launch lattice_loop bicycle_loop.launch.py scenario:=terrain_0100_sw_ne run_dir:=/tmp/bike
"""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, IncludeLaunchDescription, OpaqueFunction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration as LC
from launch_ros.actions import Node

from lattice_loop.launch_args import ARGS
from lattice_loop.maps import load_config, psi_to_yaw

BAG_TOPICS = ['/vehicle/state', '/planner/path', '/planner/speed_cap', '/planner/status',
              '/controller/debug', '/controller/ack', '/cmd_vel', '/clock', '/loop/done']


def setup(context):
    sc = load_config(LC('scenario').perform(context), float(LC('mu').perform(context)))['scenario']
    yaw_deg = float(psi_to_yaw(sc['start']['psi_deg'])) * 180.0 / 3.141592653589793
    run_dir = os.path.abspath(LC('run_dir').perform(context))
    os.makedirs(run_dir, exist_ok=True)
    actions = [Node(package='lattice_loop', executable='bicycle_sim', name='bicycle_sim', output='screen',
                    parameters=[{'x': sc['start']['x_m'], 'y': sc['start']['y_m'], 'yaw_deg': yaw_deg,
                                 'steer_p_gain': float(LC('steer_p_gain').perform(context)),
                                 'max_sim_time_s': float(LC('max_sim_time_s').perform(context)) + 5.0}])]
    if LC('bag').perform(context).lower() in ('true', '1'):
        actions.append(ExecuteProcess(cmd=['ros2', 'bag', 'record', '-s', 'mcap', '-o', os.path.join(run_dir, 'bag'),
                                           *BAG_TOPICS], output='log'))
    return actions


def generate_launch_description():
    share = get_package_share_directory('lattice_loop')
    args = {**ARGS, 'bag': ('true', 'record a rosbag (mcap) in run_dir/bag'),
            'steer_p_gain': ('10.0', 'stand-in steering P gain [1/s] (as gz_loop; 1.0 = the Gazebo plugin default)')}
    return LaunchDescription(
        [DeclareLaunchArgument(k, default_value=v, description=d) for k, (v, d) in args.items()] + [
            IncludeLaunchDescription(PythonLaunchDescriptionSource(os.path.join(share, 'launch', 'nodes.launch.py')),
                                     launch_arguments={k: LC(k) for k in ARGS}.items()),
            OpaqueFunction(function=setup),
        ])
