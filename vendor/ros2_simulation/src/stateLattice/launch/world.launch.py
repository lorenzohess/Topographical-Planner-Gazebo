"""
Start Gazebo with a world and no vehicle; add one later with spawn.launch.py.

    ros2 launch stateLattice world.launch.py                     # terrain_0100 (rocks)
    ros2 launch stateLattice world.launch.py world:=terrain_0100_norocks
    ros2 launch stateLattice spawn.launch.py x:=10 y:=49        # second terminal

world is a world folder name under /ros_ws/worlds (or the package's worlds),
a path to an .sdf, or a Gazebo built-in such as empty.sdf. A missing
terrain.obj (not kept in git) is rebuilt from heights.npy on first launch.

Also bridges /clock, so ROS nodes can use sim time before a vehicle exists.
"""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from stateLattice.world_files import ensure_terrain_mesh, find_world


def gazebo(context):
    world = find_world(LaunchConfiguration('world').perform(context))
    ensure_terrain_mesh(world)
    headless = LaunchConfiguration('headless').perform(context).lower() in ('true', '1')
    gz_args = ('-s -r ' if headless else '-r ') + world
    # a world may ship its own GUI layout (e.g. a start camera over the map)
    gui_config = os.path.join(os.path.dirname(world), 'gui.config')
    if not headless and os.path.exists(gui_config):
        gz_args += ' --gui-config ' + gui_config
    return [IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(
            get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py')),
        launch_arguments={'gz_args': gz_args, 'on_exit_shutdown': 'true'}.items(),
    )]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('world', default_value='terrain_0100',
                              description='world name (folder in /ros_ws/worlds) or .sdf path'),
        DeclareLaunchArgument('headless', default_value='false',
                              description='run the Gazebo server only (no GUI)'),
        OpaqueFunction(function=gazebo),
        Node(
            package='ros_gz_bridge',
            executable='parameter_bridge',
            name='clock_bridge',
            arguments=['/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock'],
            output='screen',
        ),
    ])
