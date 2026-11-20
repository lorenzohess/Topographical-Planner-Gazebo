"""
The loop's Gazebo-independent nodes: perception stub, planner, controller, run monitor.
Included by bicycle_loop.launch.py (stand-in vehicle) and lattice_loop_gz's gz_loop.launch.py.
The run ends when the run monitor exits (outcome in <run_dir>/summary.json).
"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, EmitEvent, RegisterEventHandler
from launch.event_handlers import OnProcessExit
from launch.events import Shutdown
from launch.substitutions import LaunchConfiguration as LC
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue

from lattice_loop.launch_args import ARGS


def generate_launch_description():
    # Wall clock: the nodes work on message stamps (sim time) only. With use_sim_time each would
    # take every /clock message, which Gazebo publishes ~400 times a wall second even when paused.
    sim = {'use_sim_time': False}
    common = {'scenario': LC('scenario'), 'mu': LC('mu')}
    monitor = Node(package='lattice_loop', executable='run_monitor', name='run_monitor', output='screen',
                   parameters=[sim, common, {'run_dir': LC('run_dir'), 'rocks': LC('rocks'),
                                             'max_sim_time_s': LC('max_sim_time_s'),
                                             'stuck_time_s': LC('stuck_time_s'),
                                             'prmm_heading': LC('prmm_heading'), 'rho_point': LC('rho_point'),
                                             'crop_margin_m': ParameterValue(LC('crop_margin_m'), value_type=float),
                                             'window_m': ParameterValue(LC('window_m'), value_type=float),
                                             'start_mode': LC('start_mode'), 'footprint': LC('footprint'),
                                             'heuristic_cell_m': ParameterValue(LC('heuristic_cell_m'), value_type=float),
                                             'footprint_margin_m': ParameterValue(LC('footprint_margin_m'), value_type=float),
                                             'ssp_overrides': ParameterValue(LC('ssp_overrides'), value_type=str),
                                             'meta_json': ParameterValue(LC('meta_json'), value_type=str)}])
    return LaunchDescription(
        [DeclareLaunchArgument(k, default_value=v, description=d) for k, (v, d) in ARGS.items()] + [
            Node(package='lattice_loop', executable='perception_stub', name='perception_stub', output='screen',
                 parameters=[sim, common, {'window_m': LC('window_m'), 'margin_m': LC('crop_margin_m')}]),
            Node(package='lattice_loop', executable='planner', name='planner', output='screen',
                 parameters=[sim, common, {'window_m': LC('window_m'), 'start_mode': LC('start_mode'),
                                           'lower_speed': LC('lower_speed'), 'rho_point': LC('rho_point'),
                                           'prmm_heading': LC('prmm_heading'), 'footprint': LC('footprint'),
                                           'footprint_margin_m': LC('footprint_margin_m'),
                                           'vehicle': LC('vehicle'), 'reuse_same_start': LC('reuse_same_start'),
                                           'plan_time_cap_s': LC('plan_time_cap_s'),
                                           'ssp_overrides': ParameterValue(LC('ssp_overrides'), value_type=str),
                                           'heuristic_cell_m': ParameterValue(LC('heuristic_cell_m'), value_type=float)}]),
            Node(package='lattice_loop', executable='controller', name='controller', output='screen',
                 parameters=[sim, {'lookahead_min_m': LC('lookahead_min_m'),
                                   'lookahead_gain_s': LC('lookahead_gain_s'), 'a_lat_max': LC('a_lat_max'),
                                   'steer_feedback': LC('steer_feedback')}]),
            monitor,
            RegisterEventHandler(OnProcessExit(target_action=monitor,
                                               on_exit=[EmitEvent(event=Shutdown(reason='run finished'))])),
        ])
