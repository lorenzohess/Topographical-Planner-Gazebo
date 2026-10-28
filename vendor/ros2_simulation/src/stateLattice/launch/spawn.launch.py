"""
Spawn the MRZR D4 into a running Gazebo (started by world.launch.py or gz sim).

    ros2 launch stateLattice spawn.launch.py x:=10 y:=49 yaw_deg:=90

x, y and yaw (or yaw_deg) are the spawn pose in the 2D map frame (Nav2's
`map`). By default the map frame is the Gazebo world frame. If a 2D map's
frame sits elsewhere, give its origin in the Gazebo world with map_x, map_y
and map_yaw_deg; the vehicle is placed accordingly, and the static
map -> odom transform completes Nav2's map -> odom -> base_footprint chain.

The running world is found automatically. If its folder has heights.npy
(written by generate_terrain / terrain_to_world), the spawn height is taken
from the terrain at (x, y); otherwise z is used as given. Pass world:=<.sdf>
when the world file is not under /ros_ws/worlds or the package's worlds.
Without x and y the vehicle starts at the world's centre.

Ctrl-C removes the vehicle again, so you can re-run this with a new pose.
A vehicle left over from an earlier run is removed before spawning.

Starts robot_state_publisher and bridges /cmd_vel, /odom, /tf, /joint_states.
"""

import json
import math
import os
import re
import subprocess
import time

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (DeclareLaunchArgument, OpaqueFunction, RegisterEventHandler)
from launch.conditions import IfCondition
from launch.event_handlers import OnShutdown
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
import numpy as np
from stateLattice.world_files import find_world

MODEL = 'mrzr_d4'


def terrain_height(world_path, x, y):
    """Highest ground under the vehicle at (x, y) from the world's heights.npy, or None."""
    folder = os.path.dirname(world_path)
    hpath = os.path.join(folder, 'heights.npy')
    mpath = os.path.join(folder, 'metadata.json')
    if not (os.path.exists(hpath) and os.path.exists(mpath)):
        return None
    z = np.load(hpath)
    params = json.load(open(mpath))['params']
    sx, sy = params['size']
    # world xy of the grid's south-west corner (generated worlds are centred)
    x0, y0 = params.get('origin', [-sx / 2, -sy / 2])
    n = z.shape[0]
    col = int(round((x - x0) / sx * (n - 1)))
    row = int(round((y0 + sy - y) / sy * (n - 1)))
    if not (0 <= col < n and 0 <= row < n):
        return None
    # highest ground under the vehicle footprint (~3.6 x 1.5 m) so no wheel starts buried
    r = int(np.ceil(2.0 / (sx / (n - 1))))
    return float(z[max(row - r, 0):row + r + 1, max(col - r, 0):col + r + 1].max())


def world_name_from_sdf(path):
    m = re.search(r'<world\s+name\s*=\s*"([^"]+)"', open(path).read())
    return m.group(1) if m else None


def running_world(timeout=30.0):
    """Name of the world Gazebo is running, waiting up to `timeout` s for it."""
    end = time.time() + timeout
    while time.time() < end:
        try:
            out = subprocess.run(['gz', 'service', '-l'], capture_output=True,
                                 text=True, timeout=10).stdout
        except (OSError, subprocess.TimeoutExpired):
            out = ''
        names = sorted(set(re.findall(r'^/world/([^/\s]+)/create$', out, re.M)))
        if names:
            return names[0]
        time.sleep(1.0)
    return None


def world_centre(world_path):
    """Centre of the terrain data from metadata.json (PRMM worlds), else (0, 0)."""
    mpath = os.path.join(os.path.dirname(world_path), 'metadata.json')
    if not os.path.isfile(mpath):
        return 0.0, 0.0
    params = json.load(open(mpath))['params']
    if 'data_extent_m' not in params:
        return 0.0, 0.0                               # generated worlds: centred on 0
    x0, y0 = params.get('origin', [0.0, 0.0])
    ex, ey = params['data_extent_m']
    return x0 + ex / 2, y0 + ey / 2


def remove_vehicle(world_name):
    subprocess.run(['gz', 'service', '-s', f'/world/{world_name}/remove',
                    '--reqtype', 'gz.msgs.Entity', '--reptype', 'gz.msgs.Boolean',
                    '--timeout', '2000', '--req', f'name: "{MODEL}" type: MODEL'],
                   capture_output=True, text=True)


def arg(context, name):
    return LaunchConfiguration(name).perform(context)


def map_to_world(map_pose, x, y, yaw):
    """Pose (x, y, yaw) in the map frame -> Gazebo world frame."""
    mx, my, myaw = map_pose
    c, s = math.cos(myaw), math.sin(myaw)
    return mx + c * x - s * y, my + s * x + c * y, myaw + yaw


def spawn(context):
    world = arg(context, 'world')
    standalone = arg(context, 'remove_on_exit').lower() in ('true', '1')
    if world:
        world = find_world(world)
        # a built-in like empty.sdf is resolved by Gazebo, not here
        name = world_name_from_sdf(world) if os.path.isfile(world) else None
    else:
        name = running_world()
        if name is None:
            raise RuntimeError('No running Gazebo world found; start world.launch.py first')
        world = find_world(name)

    # pose of the map frame's origin in the Gazebo world
    map_pose = (float(arg(context, 'map_x')), float(arg(context, 'map_y')),
                math.radians(float(arg(context, 'map_yaw_deg'))))
    # spawn pose in the map frame; yaw_deg (degrees) overrides yaw (radians).
    # Without x/y, start at the world's centre.
    yaw = math.radians(float(arg(context, 'yaw_deg'))) if arg(context, 'yaw_deg') \
        else float(arg(context, 'yaw'))
    if arg(context, 'x') and arg(context, 'y'):
        x, y = float(arg(context, 'x')), float(arg(context, 'y'))
    else:
        cx, cy = world_centre(world) if os.path.isfile(world) else (0.0, 0.0)
        c, s_ = math.cos(-map_pose[2]), math.sin(-map_pose[2])   # world -> map frame
        dx, dy = cx - map_pose[0], cy - map_pose[1]
        x = float(arg(context, 'x') or c * dx - s_ * dy)
        y = float(arg(context, 'y') or s_ * dx + c * dy)
    z = float(arg(context, 'z'))
    wx, wy, wyaw = map_to_world(map_pose, x, y, yaw)

    ground = terrain_height(world, wx, wy) if os.path.isfile(world) else None
    if ground is not None:
        z = ground + 0.1
    print(f'[spawn] world "{name or world}", {MODEL} at map ({x:.2f}, {y:.2f}, '
          f'{math.degrees(yaw):.1f} deg) = world ({wx:.2f}, {wy:.2f}, {z:.3f}, '
          f'{math.degrees(wyaw):.1f} deg)'
          f'{"" if ground is not None else " (no heights.npy: z as given)"}')

    actions = []
    if standalone and name:
        remove_vehicle(name)                          # leftover from an earlier run
        actions.append(RegisterEventHandler(OnShutdown(
            on_shutdown=lambda event, ctx: remove_vehicle(name))))
    world_arg = ['-world', name] if name else []
    actions.append(Node(
        package='ros_gz_sim',
        executable='create',
        arguments=world_arg + ['-topic', 'robot_description', '-name', MODEL,
                               '-x', f'{wx:.4f}', '-y', f'{wy:.4f}', '-z', f'{z:.3f}',
                               '-Y', f'{wyaw:.6f}'],
        output='screen',
    ))
    # The Ackermann plugin's odom frame is the vehicle's spawn pose, so
    # map -> odom is that pose in the map frame. This completes Nav2's
    # map -> odom -> base_footprint chain (odom -> base_footprint: Gazebo).
    if arg(context, 'map_tf').lower() in ('true', '1'):
        actions.append(Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='map_to_odom',
            arguments=['--x', f'{x:.4f}', '--y', f'{y:.4f}', '--yaw', f'{yaw:.6f}',
                       '--frame-id', 'map', '--child-frame-id', 'odom'],
            parameters=[{'use_sim_time': True}],
        ))
    return actions


def generate_launch_description():
    pkg_share = get_package_share_directory('stateLattice')
    xacro_path = os.path.join(pkg_share, 'urdf', 'mrzr_d4.urdf.xacro')
    rviz_path = os.path.join(pkg_share, 'rviz', 'mrzr_d4.rviz')
    robot_description = ParameterValue(Command(['xacro ', xacro_path]), value_type=str)

    return LaunchDescription([
        DeclareLaunchArgument('world', default_value='',
                              description='world .sdf (default: find the running world)'),
        DeclareLaunchArgument('x', default_value='',
                              description='spawn x in the map frame [m] (default: world centre)'),
        DeclareLaunchArgument('y', default_value='',
                              description='spawn y in the map frame [m] (default: world centre)'),
        DeclareLaunchArgument('z', default_value='0.1',
                              description='spawn z [m] (ignored if heights.npy exists)'),
        DeclareLaunchArgument('yaw', default_value='0.0',
                              description='spawn heading in the map frame [rad]'),
        DeclareLaunchArgument('yaw_deg', default_value='',
                              description='spawn heading [deg]; overrides yaw when set'),
        DeclareLaunchArgument('map_x', default_value='0.0',
                              description='x of the map frame origin in the Gazebo world [m]'),
        DeclareLaunchArgument('map_y', default_value='0.0',
                              description='y of the map frame origin in the Gazebo world [m]'),
        DeclareLaunchArgument('map_yaw_deg', default_value='0.0',
                              description='rotation of the map frame in the Gazebo world [deg]'),
        DeclareLaunchArgument('map_tf', default_value='true',
                              description='publish the static map -> odom transform'),
        DeclareLaunchArgument('rviz', default_value='false', description='also open RViz'),
        DeclareLaunchArgument('remove_on_exit', default_value='true',
                              description='remove the vehicle on Ctrl-C (and any leftover first)'),

        OpaqueFunction(function=spawn),
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            parameters=[{'robot_description': robot_description, 'use_sim_time': True}],
        ),
        # joint states, odometry and odom -> base_footprint tf from Gazebo into
        # ROS; /cmd_vel from ROS into the Ackermann plugin
        Node(
            package='ros_gz_bridge',
            executable='parameter_bridge',
            name='vehicle_bridge',
            arguments=['/joint_states@sensor_msgs/msg/JointState[gz.msgs.Model',
                       '/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist',
                       '/odom@nav_msgs/msg/Odometry[gz.msgs.Odometry',
                       '/tf@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V'],
            output='screen',
        ),
        Node(
            package='rviz2',
            executable='rviz2',
            arguments=['-d', rviz_path],
            parameters=[{'use_sim_time': True}],
            condition=IfCondition(LaunchConfiguration('rviz')),
        ),
    ])
