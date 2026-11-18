# Configuration

This page gives the arguments and the parameters of the loop, with their default values from the code. The loop is the set of nodes in `src/`: perception stub, planner, controller, stepper, and run monitor. A run is one simulation, from the start pose to an end condition. The terms of the planner are in [planner.md](planner.md). The nodes and the topics are in [architecture.md](architecture.md).

You give a launch argument as `name:=value`. With `run_loop.sh`, put the launch arguments after the four positional arguments. A node parameter that has no launch argument keeps its default value in a run.

## Arguments of run_loop.sh

`src/lattice_loop_gz/scripts/run_loop.sh` operates one lock-stepped Gazebo run and then the analysis of the run. It has four positional arguments. All other arguments go to `gz_loop.launch.py`.

| Position | Name | Meaning |
|---|---|---|
| 1 | `NAME` | Name of the run. The output folder is `results/runs/NAME`. The script removes this folder before the run starts. |
| 2 | `SCENARIO` | `terrain_0100_sw_ne` or `terrain_0100_nw_se` |
| 3 | `MU` | Ground friction μ. A world with this μ must exist in `worlds/`. |
| 4 | `ROCKS` | `true` or `false` |
| 5 and more | Launch arguments | For example `gui:=true` |

The script sets these environment variables for the run:

| Variable | Value |
|---|---|
| `ROS_DOMAIN_ID` | 40 + (the `cksum` value of `NAME` modulo 150). The range is 40 to 189. |
| `ROS_AUTOMATIC_DISCOVERY_RANGE` | `LOCALHOST` |
| `GZ_PARTITION` | `loop_NAME` |

The script stops the launch after 1800 s of wall time. It writes the wall time of the run as the last line of `launch.log`.

## Launch arguments of the loop

`gz_loop.launch.py`, `bicycle_loop.launch.py`, and `nodes.launch.py` have these arguments.

| Argument | Default | Unit | Meaning |
|---|---|---|---|
| `scenario` | `terrain_0100_sw_ne` | | Scenario of `ssp`: start pose, goal, and PRMM dataset |
| `mu` | `0.7` | | Ground friction μ of the planner (`friction.default_mu` and `lattice.design_mu` of `ssp`). `gz_loop.launch.py` also selects the world with this μ. |
| `window_m` | `20.0` | m | Side of the square search window |
| `start_mode` | `committed` | | Start of each search: `committed` or `snapped` |
| `reuse_same_start` | `true` | | Committed starts only: the planner uses the plan cache |
| `rho_point` | `leading` | | With `footprint:=point` only: the point where the planner reads ρ, `leading` or `rear_axle` |
| `prmm_heading` | `cw_from_y` | | How the planner reads the heading index of the PRMM: `cw_from_y` (index = ψ = 90° − yaw) or `ccw_from_x` (index = yaw) |
| `vehicle` | `box` | | Gazebo vehicle and body of the footprint: `box` or `detailed` |
| `footprint` | `underbody` | | Cells of the footprint check: `underbody`, `full`, or `point` |
| `footprint_margin_m` | `0.1` | m | Margin on each side of the footprint and of the outline |
| `crop_margin_m` | `10.0` | m | Perception stub: half-side of the crop = `window_m` / 2 + `crop_margin_m` |
| `lower_speed` | `true` | | If no plan exists, the planner decreases v_target in steps |
| `run_dir` | `/tmp/lattice_loop` | | Output folder. `run_loop.sh` sets `results/runs/NAME`. |
| `rocks` | `true` | | Run monitor: the heightmap that it saves at a stop. `gz_loop.launch.py` also selects the world with or without rocks. |
| `max_sim_time_s` | `300.0` | s of sim time | The run ends with the outcome `timeout` at this sim time. The first tick is at 2.0 s. |
| `stuck_time_s` | `10.0` | s of sim time | Time for the outcomes `stuck` and `no_path` |
| `meta_json` | `{}` | | Extra fields for `summary.json` |
| `lookahead_min_m` | `1.5` | m | Controller: minimum lookahead distance |
| `lookahead_gain_s` | `0.25` | s | Controller: lookahead distance for each m/s of speed |
| `steer_feedback` | `0.0` | | Controller: gain K of the curvature feedback. 0 = no feedback. |
| `a_lat_max` | `2.5` | m/s² | Controller: speed limit √(`a_lat_max` / κ) on the path ahead. 0 = no limit. |

## Launch arguments of gz_loop.launch.py only

| Argument | Default | Unit | Meaning |
|---|---|---|---|
| `worlds_dir` | `<repository>/worlds` | | Folder of the worlds |
| `wheel_slip` | `true` | | WheelSlip on the four tires |
| `slip_scale` | `1.0` | | Factor on the slip compliances |
| `steer_p_gain` | `10.0` | 1/s | P gain of the steering in the Ackermann plugin. The plugin default is 1.0. |
| `steps_per_tick` | `50` | | Physics steps of 1 ms for each tick |
| `bag` | `true` | | Record a rosbag in `run_dir/bag` |
| `gzlog` | `true` | | Record a Gazebo state log in `run_dir/gzlog` |
| `gui` | `false` | | Also open the Gazebo window |
| `prmmviz` | `false` | | Send the vehicle outline, the plan, and the driven trail to prmmviz |
| `prmmviz_url` | `http://localhost:8000` | | Address of prmmviz |

`gz_loop.launch.py` selects the world `terrain_0100_mu<MU>` or `terrain_0100_norocks_mu<MU>` in `worlds_dir`. For example, μ 0.7 gives `mu07`. The launch file gives `max_sim_time_s` + 10 s to the stepper.

## Launch arguments of bicycle_loop.launch.py only

| Argument | Default | Unit | Meaning |
|---|---|---|---|
| `bag` | `true` | | Record a rosbag in `run_dir/bag` |
| `steer_p_gain` | `10.0` | 1/s | Steering P gain of the bicycle stand-in. 1.0 is the default of the Gazebo plugin. |

The launch file gives the start pose of the scenario and `max_sim_time_s` + 5 s to the bicycle stand-in.

## Launch arguments of vehicle_world.launch.py

`vehicle_world.launch.py` starts the Gazebo server, the vehicle, and the bridges. `gz_loop.launch.py` includes it.

| Argument | Default | Unit | Meaning | Value from `gz_loop.launch.py` |
|---|---|---|---|---|
| `world` | `flat` | | A terrain world (`.sdf` file or folder name), or `flat` | The world of the run |
| `flat_mu` | `0.7` | | Ground friction of the flat world | Not given |
| `run_dir` | `/tmp/lattice_loop` | | Folder for the generated files (flat world, URDF) | `run_dir` |
| `x` | `0.0` | m | Spawn position x | Start of the scenario |
| `y` | `0.0` | m | Spawn position y | Start of the scenario |
| `yaw_deg` | `0.0` | deg | Spawn yaw, ROS convention | Start of the scenario |
| `z_offset` | `0.1` | m | Spawn height above the highest ground in 2 m | Not given |
| `paused` | `true` | | Start Gazebo paused | `true` |
| `vehicle` | `box` | | `box` or `detailed` | `vehicle` |
| `wheel_slip` | `true` | | WheelSlip on the four tires | `wheel_slip` |
| `slip_scale` | `1.0` | | Factor on the slip compliances | `slip_scale` |
| `wheel_mu` | `1.0` | | Tire friction coefficient | Not given |
| `gt_odom_rate` | `100` | Hz of sim time | Rate of the ground-truth odometry | Not given |
| `steer_p_gain` | `1.0` | 1/s | P gain of the steering in the Ackermann plugin | `steer_p_gain` (10.0) |
| `record_path` | `""` | | Folder of the Gazebo state log. An empty value gives no log. | With `gzlog:=true`: `run_dir/gzlog` |
| `record_period` | `0.02` | s of sim time | Period of the Gazebo state log | Not given |
| `gui` | `false` | | Also open the Gazebo window | `gui` |

For a terrain world, the launch file uses a copy of the world next to it, `<world>_loop.sdf`. The copy has a real-time factor of 0 and no Sensors or IMU system.

## Node parameters without a launch argument

### Planner

| Parameter | Default | Unit | Meaning |
|---|---|---|---|
| `v_step_kmh` | `5.0` | km/h | Step of the decrease of v_target |
| `v_min_kmh` | `5.0` | km/h | Lowest v_target |
| `max_tracking_error_m` | `1.0` | m | Largest distance from the vehicle to a plan that the planner continues to use |
| `v_meas_tolerance` | `0.1` | m/s | A measured speed up to v_target + this value counts as v_target |
| `commit_decel` | `2.0` | m/s² | Deceleration for the stopping distance of the gear-change rule |
| `goal_x`, `goal_y` | NaN | m | Goal. NaN gives the goal of the scenario. |

These values of the planner have no parameter:

| Value | Meaning |
|---|---|
| 0.3 m | Margin that the gear-change rule adds to the stopping distance |
| 3.5 m | Largest distance from the vehicle to the end of the committed primitives |
| 0.3 m | Distance from the vehicle to a cusp at which the planner uses the next gear run |
| 4.0 m | Distance along the plan in which the planner finds the vehicle at each tick |
| 64 | Number of results in the plan cache |

### Perception stub

| Parameter | Default | Unit | Meaning |
|---|---|---|---|
| `margin_m` | `10.0` | m | Set from `crop_margin_m` |
| `crop_half_m` | `0.0` | m | Half-side of the crop. 0 gives `window_m` / 2 + `margin_m`. |

### Controller

| Parameter | Default | Unit | Meaning |
|---|---|---|---|
| `wheelbase_m` | `2.04178` | m | Wheelbase L |
| `max_steer_deg` | `20.0` | deg | Steering limit: \|κ\| ≤ tan(20°) / L |
| `lookahead_max_m` | `6.0` | m | Maximum lookahead distance |
| `v_rev_max` | `2.0` | m/s | Speed limit in reverse |
| `a_brake` | `2.0` | m/s² | Deceleration for stops and for the curvature speed limit |
| `stop_tol_m` | `0.10` | m | Distance before a stop point at which the speed reference is 0 |
| `cusp_speed` | `0.25` | m/s | The controller changes the gear at a cusp only at a lower speed |
| `preview_m` | `15.0` | m | Distance ahead for the curvature speed limit |
| `kappa_filter_s` | `0.1` | s | Time constant of the filter on the measured curvature (yaw rate / v) |
| `kp` | `0.5` | | Proportional gain of the speed PID |
| `ki` | `0.4` | 1/s | Integral gain of the speed PID |
| `i_max` | `2.0` | m/s | Limit of the integral term |

### Run monitor

| Parameter | Default | Unit | Meaning |
|---|---|---|---|
| `progress_time_s` | `40.0` | s of sim time | Time for the outcome `no_progress` |

### Stepper

| Parameter | Default | Unit | Meaning |
|---|---|---|---|
| `world` | `terrain_0100` | | World name. `gz_loop.launch.py` sets it. |
| `steps_per_tick` | `50` | | Physics steps for each tick |
| `step_size` | `0.001` | s of sim time | Length of one physics step |
| `settle_s` | `2.0` | s of sim time | Time before the first tick, with no command |
| `ack_timeout_s` | `300.0` | s of wall time | If the stepper gets no `/controller/ack` in this time, it stops the run |
| `settle_wall_s` | `0.005` | s of wall time | Wait before each step, for the Ackermann plugin |
| `cmd_timeout_s` | `5.0` | s of wall time | Largest wait for the command on `/gz/cmd_vel`. After this time, the stepper steps and writes a warning. |
| `max_sim_time_s` | `600.0` | s of sim time | `gz_loop.launch.py` sets `max_sim_time_s` + 10. |
| `model` | `mrzr_d4` | | Name of the vehicle model in Gazebo, for both vehicles |

### Bicycle stand-in

| Parameter | Default | Unit | Meaning |
|---|---|---|---|
| `wheelbase_m` | `2.04178` | m | Wheelbase L |
| `max_steer_deg` | `20.0` | deg | Steering limit |
| `steer_rate` | `1.0` | rad/s | Largest rate of the steering angle |
| `steer_p_gain` | `1.0` | 1/s | `bicycle_loop.launch.py` sets 10.0 |
| `accel_max` | `3.0` | m/s², rad/s² | Rate limit on `linear.x` and on `angular.z` |
| `tick_s` | `0.05` | s | Length of one tick |
| `substep_s` | `0.001` | s | Integration step |
| `max_sim_time_s` | `600.0` | s | `bicycle_loop.launch.py` sets `max_sim_time_s` + 5 |
| `x`, `y`, `yaw_deg` | `9.6`, `5.0`, `45.0` | m, m, deg | Start pose. `bicycle_loop.launch.py` sets the start of the scenario. |
| `t0` | `2.0` | s | Sim time of the first tick |

### prmmviz bridge

| Parameter | Default | Unit | Meaning |
|---|---|---|---|
| `url` | `http://localhost:8000` | | Address of prmmviz. `gz_loop.launch.py` sets `prmmviz_url`. |
| `vehicle` | `box` | | Outline that the bridge sends |
| `rate_hz` | `4.0` | Hz of wall time | Rate of the messages to prmmviz |

## Configuration of ssp

The planner, the perception stub, and the run monitor read the configuration files of `ssp` in `vendor/basic-simulation-planner/config/`. They also read the file of the scenario in `config/scenarios/`. The loop changes these keys:

| Key | Value in `ssp` | Value in the loop |
|---|---|---|
| `costfield.map_source` | `"worst"` | `"heading"` |
| `planner.allow_reverse` | `false` | `true` |
| `planner.window_m` | `60.0` | `window_m` (20.0) |
| `costfield.geometric_model` | `"kinematic"` | `"steady_state"` |
| `costfield.dynamic_check` | `true` | `true` |
| `scenario.friction.default_mu` | 0.7 (file of the scenario) | `mu` |
| `lattice.design_mu` | `0.7` | `mu` |
| `costfield.rho_point_front_m` | `0.0` | 2.36 m (L + r) with `footprint:=point rho_point:=leading`. Else 0.0. |
| `costfield.rho_point_rear_m` | `0.0` | 0.32 m (r) with `footprint:=point rho_point:=leading`. Else 0.0. |
| `costfield.prmm_heading` | `"cw_from_y"` | `prmm_heading` |

Only the planner uses the values of `window_m`, `rho_point`, and `prmm_heading`. The run monitor reads ρ for its stop logs with `prmm_heading` `cw_from_y` in each run.

The loop uses these values of `ssp` without a change:

| Key | Value | Meaning |
|---|---|---|
| `costfield.tau_safe` | 1.5 | ρ at and above this value has no risk cost |
| `costfield.tau_min` | 0.9 | Lowest ρ that a risk configuration can accept |
| `costfield.risk_lambda` | 0.0 | With 0, the lethal threshold is `tau_safe` |
| `costfield.heading_interp` | `"linear"` | Interpolation of ρ between the data headings |
| `costfield.geometric_check` | `true` | Turns tighter than the turning radius of the model are not valid |
| `planner.non_straight_penalty` | 1.05 | Nav2 default |
| `planner.change_penalty` | 0.05 | Nav2 default |
| `planner.reverse_penalty` | 2.0 | Nav2 default |
| `planner.goal_tolerance_m` | 0.5 | m, position only |
| `planner.escape_check_m` | 30.0 | m, distance of the dead-end check |
| `planner.escape_check_max_nodes` | 20000 | Node limit of the dead-end check |
| `planner.max_expansions` | 300000 | Expansion limit of one search |
| `planner.max_planning_time_s` | 60.0 | s of wall time, time limit of one search |
| `lattice.grid_resolution` | 0.1 | m |
| `lattice.num_of_headings` | 16 | |
| `lattice.check_step_m` | 0.01 | m, sample step along a primitive |
| `vehicle.speed_kmh` | 20.0 | km/h, v_target at the start of a run |

The values of the vehicle are in [data.md](data.md).

## Flags of the scripted runner

The scripted runner is `python3 -m lattice_loop.scripted SCENARIO`. Operate it in `src/lattice_loop`.

| Flag | Default | Meaning |
|---|---|---|
| `--mu` | `0.7` | Ground friction μ |
| `--start-mode` | `snapped` | `snapped` or `committed`. The default is not the default of the loop. |
| `--window` | `20.0` | Side of the search window [m] |
| `--out` | None | JSON file for the summary and each tick |
| `--rho-point` | `leading` | As `rho_point` |
| `--prmm-heading` | `cw_from_y` | As `prmm_heading` |
| `--footprint` | `underbody` | As `footprint` |
| `--margin` | `0.1` | As `footprint_margin_m` [m] |
| `--vehicle` | `box` | As `vehicle` |
| `--no-reuse` | Off | No plan cache. With `--start-mode snapped`, this flag has no effect. |
| `-v` | Off | Write a line each 20 ticks |

The scripted runner has these fixed values: a tick of 0.05 s, a limit of 4000 ticks, a crop margin of 10 m, and an acceleration of 3 m/s².
