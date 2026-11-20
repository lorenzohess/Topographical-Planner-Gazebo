"""
Gazebo server (headless) with a world and the MRZR, plus the ROS <-> Gazebo bridge.

    ros2 launch lattice_loop_gz vehicle_world.launch.py world:=<.sdf> x:=9.6 y:=5.0 yaw_deg:=45 paused:=true
    ros2 launch lattice_loop_gz vehicle_world.launch.py world:=flat flat_mu:=0.7
    ... gui:=true      also opens the Gazebo window

world: a terrain world .sdf (from scripts/make_worlds.sh) or `flat` (a ground plane with flat_mu,
written to run_dir). A terrain world is run from a copy next to it with real_time_factor (0: no
wall-clock throttling, for lock-step runs; 1: real time) and without the Sensors/IMU systems
(lattice_loop_gz.worlds.loop_copy).

Bridged (ROS <- Gazebo unless noted):
    /clock                      rosgraph_msgs/Clock
    /ground_truth/odom          nav_msgs/Odometry      true pose and twist of base_link (map = world)
    /cmd_vel                    geometry_msgs/TwistStamped  ROS -> Gazebo (Ackermann plugin)
    /gz/cmd_vel                 geometry_msgs/TwistStamped  Gazebo's /cmd_vel, echoed back with its stamp
                                                            (the stepper checks it)
    /world/<name>/control       ros_gz_interfaces/srv/ControlWorld (service; the stepper uses it)
"""

import math
import os

import xacro
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, OpaqueFunction, Shutdown
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

from lattice_loop_gz.worlds import flat_world, loop_copy, terrain_height, world_name

MODEL = 'mrzr_d4'
# box: four wheels and one box body with its underside at wheel-center height, as the PRMM assumes
# detailed: the teammate's MRZR D4 model (body 0.30 m above the ground, nose overhang)
VEHICLES = {'box': ('lattice_loop_gz', 'mrzr_box.urdf.xacro'),
            'detailed': ('stateLattice', 'mrzr_d4.urdf.xacro')}


def arg(context, name):
    return LaunchConfiguration(name).perform(context)


def setup(context):
    run_dir = os.path.abspath(arg(context, 'run_dir'))
    os.makedirs(run_dir, exist_ok=True)
    world = arg(context, 'world')
    rtf = float(arg(context, 'real_time_factor'))
    if world == 'flat':
        mu = float(arg(context, 'flat_mu'))
        sdf = flat_world(os.path.join(run_dir, 'flat_world.sdf'), mu, name='flat', real_time_factor=rtf)
    else:
        from stateLattice.world_files import ensure_terrain_mesh, find_world
        src = find_world(world)
        ensure_terrain_mesh(src)
        sdf = loop_copy(src, real_time_factor=rtf, sensors=arg(context, 'chase_camera').lower() in ('true', '1'))
    name = world_name(sdf)

    x, y = float(arg(context, 'x')), float(arg(context, 'y'))
    yaw = math.radians(float(arg(context, 'yaw_deg')))
    ground = terrain_height(sdf, x, y)
    z = (ground if ground is not None else 0.0) + float(arg(context, 'z_offset'))

    vehicle = arg(context, 'vehicle')
    if vehicle not in VEHICLES:
        raise RuntimeError(f"vehicle must be one of {sorted(VEHICLES)}, not {vehicle!r}")
    package, filename = VEHICLES[vehicle]
    xacro_path = os.path.join(get_package_share_directory(package), 'urdf', filename)
    mappings = {k: arg(context, k) for k in ('wheel_slip', 'slip_scale', 'wheel_mu', 'gt_odom_rate', 'steer_p_gain')}
    if arg(context, 'chase_camera').lower() in ('true', '1'):
        if vehicle != 'box':
            raise RuntimeError('chase_camera:=true needs vehicle:=box')
        mappings['chase_camera'] = 'true'
    urdf = xacro.process_file(xacro_path, mappings=mappings).toxml()
    urdf_path = os.path.join(run_dir, 'mrzr_d4.urdf')
    with open(urdf_path, 'w') as f:
        f.write(urdf)

    gz_cmd = ['gz', 'sim', '-s', sdf]
    if arg(context, 'paused').lower() not in ('true', '1'):
        gz_cmd.insert(3, '-r')
    record = arg(context, 'record_path')
    if record:
        gz_cmd += ['--record-path', os.path.abspath(record), '--record-period', arg(context, 'record_period'),
                   '--log-overwrite']
    print(f'[vehicle_world] world {name} ({sdf}); {MODEL} ({vehicle}) at ({x:.2f}, {y:.2f}, {z:.3f}), '
          f'yaw {math.degrees(yaw):.1f} deg; xacro {mappings}', flush=True)
    actions = []
    if arg(context, 'gui').lower() in ('true', '1'):
        # the GUI client attaches to the headless server; closing it does not end the run
        gui_cmd = ['gz', 'sim', '-g']
        gui_config = os.path.join(os.path.dirname(sdf), 'gui.config')
        if os.path.exists(gui_config):
            gui_cmd += ['--gui-config', gui_config]
        actions.append(ExecuteProcess(cmd=gui_cmd, output='log',
                                      additional_env={'GZ_SIM_RESOURCE_PATH': os.path.dirname(sdf)}))
    return actions + [
        ExecuteProcess(cmd=gz_cmd, output='screen', on_exit=Shutdown(reason='gazebo exited'),
                       additional_env={'GZ_SIM_RESOURCE_PATH': os.path.dirname(sdf)}),
        Node(package='ros_gz_sim', executable='create', output='screen',
             arguments=['-world', name, '-file', urdf_path, '-name', MODEL,
                        '-x', f'{x:.4f}', '-y', f'{y:.4f}', '-z', f'{z:.3f}', '-Y', f'{yaw:.6f}']),
        Node(package='ros_gz_bridge', executable='parameter_bridge', name='loop_bridge', output='screen',
             arguments=['/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',
                        '/ground_truth/odom@nav_msgs/msg/Odometry[gz.msgs.Odometry',
                        '/cmd_vel@geometry_msgs/msg/TwistStamped]gz.msgs.Twist',
                        f'/world/{name}/control@ros_gz_interfaces/srv/ControlWorld'],
             parameters=[{'use_sim_time': True}]),
        # Gazebo's /cmd_vel back to ROS as /gz/cmd_vel, with the stamp of the command: the stepper
        # steps once the command of the tick is on it
        Node(package='ros_gz_bridge', executable='parameter_bridge', name='cmd_echo_bridge', output='screen',
             arguments=['/cmd_vel@geometry_msgs/msg/TwistStamped[gz.msgs.Twist'],
             remappings=[('/cmd_vel', '/gz/cmd_vel')]),
    ]


def generate_launch_description():
    args = {
        'world': ('flat', 'terrain world .sdf (or folder name), or "flat"'),
        'flat_mu': ('0.7', 'ground friction of the flat world'),
        'run_dir': ('/tmp/lattice_loop', 'where generated files (flat world, urdf) go'),
        'x': ('0.0', 'spawn x in the map (= world) frame [m]'),
        'y': ('0.0', 'spawn y [m]'),
        'yaw_deg': ('0.0', 'spawn yaw [deg], ROS convention'),
        'z_offset': ('0.1', 'spawn height above the highest ground within 2 m [m]'),
        'paused': ('true', 'start paused (lock-step) or running'),
        'real_time_factor': ('0', 'real_time_factor of the world: 0 = as fast as possible (lock-step), 1 = real time'),
        'vehicle': ('box', 'box (body at wheel-center height, as the PRMM assumes) or detailed (MRZR D4 model)'),
        'wheel_slip': ('true', 'WheelSlip on the four tires'),
        'slip_scale': ('1.0', 'multiplies the slip compliances (1: F_z / C_alpha)'),
        'wheel_mu': ('1.0', 'tire friction coefficient (DART uses min(tire, ground))'),
        'gt_odom_rate': ('100', 'ground-truth odometry rate [Hz of sim time]'),
        'steer_p_gain': ('1.0', 'Ackermann plugin steering P gain [1/s] (1.0 = plugin default)'),
        'record_path': ('', 'Gazebo state log directory ("" = no log)'),
        'record_period': ('0.02', 'Gazebo state log period [s of sim time]'),
        'gui': ('false', 'also open the Gazebo window (a GUI client on the headless server)'),
        'chase_camera': ('false', 'box vehicle: a camera 6 m behind it, gz topic /chase_cam (for videos); '
                                  'adds the Sensors system to the world'),
    }
    return LaunchDescription(
        [DeclareLaunchArgument(k, default_value=v, description=d) for k, (v, d) in args.items()]
        + [OpaqueFunction(function=setup)])
