"""
Start Gazebo with a world and spawn the MRZR D4 (world.launch.py + spawn.launch.py).

    ros2 launch stateLattice sim.launch.py                       # terrain_0100, map centre
    ros2 launch stateLattice sim.launch.py world:=terrain_0100_norocks x:=10 y:=49 yaw_deg:=90

To load the world first and add the vehicle later, run world.launch.py and
then spawn.launch.py instead.

world is a folder name under /ros_ws/worlds, an .sdf path, or a Gazebo
built-in (empty.sdf). Without x/y the vehicle starts at the world's centre.

Drive it by publishing geometry_msgs/Twist on /cmd_vel, e.g.
    ros2 run teleop_twist_keyboard teleop_twist_keyboard
Odometry comes back on /odom and as the odom -> base_footprint tf.
"""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    pkg_share = get_package_share_directory('stateLattice')

    def include(name, args):
        return IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(pkg_share, 'launch', name)),
            launch_arguments={k: LaunchConfiguration(k) for k in args}.items())

    return LaunchDescription([
        DeclareLaunchArgument('world', default_value='terrain_0100',
                              description='world name (folder in /ros_ws/worlds) or .sdf path'),
        DeclareLaunchArgument('x', default_value='',
                              description='spawn x [m] (default: world centre)'),
        DeclareLaunchArgument('y', default_value='',
                              description='spawn y [m] (default: world centre)'),
        DeclareLaunchArgument('z', default_value='0.1',
                              description='spawn z [m] (ignored if heights.npy exists)'),
        DeclareLaunchArgument('yaw', default_value='0.0', description='spawn heading [rad]'),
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
        DeclareLaunchArgument('headless', default_value='false',
                              description='run the Gazebo server only (no GUI)'),
        # Gazebo exits with this launch, so the vehicle needs no removal
        DeclareLaunchArgument('remove_on_exit', default_value='false'),

        include('world.launch.py', ['world', 'headless']),
        include('spawn.launch.py', ['world', 'x', 'y', 'z', 'yaw', 'yaw_deg', 'map_x', 'map_y',
                                    'map_yaw_deg', 'map_tf', 'rviz', 'remove_on_exit']),
    ])
