# Configuration

This page gives the arguments and the parameters of the loop, with their default values from the code. The loop is the set of nodes in `src/`: perception stub, planner, controller, stepper, and run monitor. A run is one simulation, from the start pose to an end condition. The terms of the planner are in [planner.md](planner.md). The nodes and the topics are in [architecture.md](architecture.md).

You give a launch argument as `name:=value`. With `run_loop.sh`, put the launch arguments after the four positional arguments. A node parameter that has no launch argument keeps its default value in a run.

## Arguments of run_loop.sh

`src/lattice_loop_gz/scripts/run_loop.sh` operates one Gazebo run and then the analysis of the run. The default step mode is `lockstep`. It has four positional arguments. All other arguments go to `gz_loop.launch.py`.

| Position | Name | Meaning |
|---|---|---|
| 1 | `NAME` | Name of the run. The output folder is `results/runs/NAME`. The script removes this folder before the run starts. |
| 2 | `SCENARIO` | A scenario of a data root, for example `terrain_0100_sw_ne` or `level7_full_hard3` |
| 3 | `MU` | Ground friction μ. A world with this μ must exist in `worlds/`. |
| 4 | `ROCKS` | `true` or `false` |
| 5 and more | Launch arguments | For example `gui:=true` |

The script sets these environment variables for the run:

| Variable | Value |
|---|---|
| `ROS_DOMAIN_ID` | `RUN_DOMAIN`, if the shell sets it. Else 40 + (the `cksum` value of `NAME` modulo 150). The range is 40 to 189. |
| `ROS_AUTOMATIC_DISCOVERY_RANGE` | `LOCALHOST` |
| `GZ_PARTITION` | `loop_NAME` |
| `GZ_IP` | `127.0.0.1`, if the shell does not set `GZ_IP` |

The script stops the launch after 300 s of wall time. It writes the wall time of the run as the last line of `launch.log`.

The sweep runner ([sweeps.md](sweeps.md)) sets these environment variables. Other users can also set them:

| Variable | Default | Meaning |
|---|---|---|
| `RUNS_DIR` | `results/runs` | Folder of the run folders |
| `WALL_TIMEOUT` | `300` | Wall-time limit of the launch [s] |
| `RUN_DOMAIN` | From the `cksum` value of `NAME` | ROS domain of the run. Two names can have the same `cksum` domain. Thus parallel runs must set different domains. |
| `NO_PLOT` | Not set | `1`: the analysis writes `metrics.json` only, not `run.png` |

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
| `prmm_heading` | `ccw_from_x` | | How the planner and the run monitor read the heading index of the PRMM: `ccw_from_x` (index = yaw) or `cw_from_y` (index = ψ = 90° − yaw) |
| `vehicle` | `box` | | Gazebo vehicle and body of the footprint: `box` or `detailed` |
| `footprint` | `underbody` | | Cells of the footprint check: `underbody`, `full`, or `point` |
| `footprint_margin_m` | `0.1` | m | Margin on each side of the footprint and of the outline |
| `crop_margin_m` | `10.0` | m | Perception stub: half-side of the crop = `window_m` / 2 + `crop_margin_m` |
| `heuristic_cell_m` | `1.0` | m | Planner: side of the blocks of the heuristic ([planner.md](planner.md), "Search"). `0.1` (the cell of the PRMM) gives the heuristic of `ssp` on each cell. |
| `lower_speed` | `true` | | If no plan exists, the planner decreases v_target in steps |
| `plan_time_cap_s` | `auto` | s of wall time | Time limit of one search, from the second tick. `auto` or 0 = no time limit. Then only the expansion limit applies, and the result does not depend on the computer. `gz_loop.launch.py` changes `auto` to 2.0 for `step_mode:=realtime`. |
| `run_dir` | `/tmp/lattice_loop` | | Output folder. `run_loop.sh` sets `results/runs/NAME`. |
| `rocks` | `true` | | Run monitor: the heightmap that it saves at a stop. `gz_loop.launch.py` also selects the world with or without rocks. |
| `max_sim_time_s` | `300.0` | s of sim time | The run ends with the outcome `timeout` at this sim time. The first tick is at 2.0 s. |
| `stuck_time_s` | `10.0` | s of sim time | Time for the outcomes `stuck` and `no_path` |
| `meta_json` | `{}` | | Extra fields for `summary.json` |
| `ssp_overrides` | `{}` | | Settings of `ssp` as JSON with dotted keys, for example `{"costfield.risk_lambda": 0.5, "vehicle.speed_kmh": 10}`. The planner and the run monitor apply them after all other settings. The run monitor writes them to `summary.json`. |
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
| `step_mode` | `lockstep` | | `lockstep`: Gazebo waits for the command of each tick. The result does not depend on the computer. `realtime`: after the first tick, Gazebo operates at real time with the latest command. Thus the planning time adds sim time. [architecture.md](architecture.md) gives the two modes. |
| `bag` | `true` | | Record a rosbag in `run_dir/bag` |
| `gzlog` | `true` | | Record a Gazebo state log in `run_dir/gzlog` |
| `gui` | `false` | | Also open the Gazebo window |
| `chase_camera` | `false` | | Box vehicle only: a camera 6 m behind and 2.6 m above the rear axle, 0.12 rad down (it shows the ground ahead of the vehicle), 80° wide, 1280 × 720 at 25 Hz of sim time, on the Gazebo topic `/chase_cam`. The world copy of the run gets the Sensors system. For videos ([operation.md](operation.md), "Record a run"). The camera has no mass and no collision. |
| `prmmviz` | `false` | | Send the vehicle outline, the plan, and the driven trail to prmmviz |
| `prmmviz_url` | `http://localhost:8000` | | Address of prmmviz |

`gz_loop.launch.py` selects the world `terrain_0100_mu<MU>` or `terrain_0100_norocks_mu<MU>` in `worlds_dir`. For example, μ 0.7 gives `mu07` and μ 0.25 gives `mu025`, the same as `make_worlds.sh`. If the `metadata.json` of the world gives a different friction, the launch stops with an error (since 2026-11-27). The launch file gives `max_sim_time_s` + 10 s to the stepper.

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
| `real_time_factor` | `0` | | Real-time factor of the world. 0 = as fast as possible. 1 = real time. | `step_mode:=realtime`: 1. Else 0. |
| `vehicle` | `box` | | `box` or `detailed` | `vehicle` |
| `wheel_slip` | `true` | | WheelSlip on the four tires | `wheel_slip` |
| `slip_scale` | `1.0` | | Factor on the slip compliances | `slip_scale` |
| `wheel_mu` | `1.0` | | Tire friction coefficient | Not given |
| `gt_odom_rate` | `100` | Hz of sim time | Rate of the ground-truth odometry | Not given |
| `steer_p_gain` | `1.0` | 1/s | P gain of the steering in the Ackermann plugin | `steer_p_gain` (10.0) |
| `record_path` | `""` | | Folder of the Gazebo state log. An empty value gives no log. | With `gzlog:=true`: `run_dir/gzlog` |
| `record_period` | `0.02` | s of sim time | Period of the Gazebo state log | Not given |
| `gui` | `false` | | Also open the Gazebo window | `gui` |
| `chase_camera` | `false` | | The chase camera of the box vehicle, and the Sensors system in the world copy | `chase_camera` |

For a terrain world, the launch file uses a copy of the world next to it. The copy has the value of `real_time_factor` and no Sensors or IMU system. For the real-time factor 0, the copy is `<world>_loop.sdf`. For the real-time factor 1, the copy is `<world>_loop_rtf1.sdf`. With `chase_camera:=true`, the copy keeps the Sensors system, or gets it, and its name ends with `_sensors.sdf`.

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
| `send_layers` | `false` | | `false`: the message has only the bounds of the crop, and the planner reads the cells from the shared PRMM cache. `true`: the message has ρ_lg, ρ_lr, and μ of each cell ([architecture.md](architecture.md), "Messages"). |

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
| `limit_time_s` | `2.0` | s of sim time | Time for the outcome `limit`: the vehicle is stopped and the search is at its expansion limit or its time limit. Each tick searches again with the full budget. Thus a long stop at the limit costs much wall time. |
| `limit_streak_s` | `3.0` | s of sim time | Time for the outcome `limit` with the vehicle in motion: the search of each tick is at its limit for this time. On a slow map, one such tick can take 8 s of wall time. Without this rule, the run gets to the wall-time limit of a sweep, at a sim time that changes with the speed of the computer. In the sweeps until 2026-11-25, the longest time at the limit was 2.7 s in a run that got to the goal, and 3.2 s to 4.85 s in the 12 runs that got to the wall-time limit. |

### Stepper

| Parameter | Default | Unit | Meaning |
|---|---|---|---|
| `world` | `terrain_0100` | | World name. `gz_loop.launch.py` sets it. |
| `mode` | `lockstep` | | `lockstep` or `realtime`. `gz_loop.launch.py` sets the value of `step_mode`. |
| `steps_per_tick` | `50` | | Physics steps for each tick |
| `step_size` | `0.001` | s of sim time | Length of one physics step |
| `settle_s` | `2.0` | s of sim time | Time before the first tick, with no command |
| `ack_timeout_s` | `0.0` | s of wall time | 0 = no limit. A value more than 0: if the stepper gets no `/controller/ack` in this time, it stops the run. |
| `settle_wall_s` | `0.005` | s of wall time | Wait before each step, for the Ackermann plugin |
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
| `costfield.prmm_heading` | `"cw_from_y"` | `"ccw_from_x"`, or `prmm_heading` |
| `planner.max_planning_time_s` | 60.0 | No limit at the first tick. From the second tick: `plan_time_cap_s`. No limit for `auto` and 0. |
| `vehicle.mass_kg` | 2049.5 | 1242.0 |
| `vehicle.cg_height_m` | 0.7 | 0.6139 |
| `vehicle.cg_to_front_axle_m` | 0.94943 | 1.1069 |
| `lattice.design_mu` with `tilt.enabled` | | `mu` / `tilt.m_safe` ([planner.md](planner.md), "Tilt check") |

The launch argument `ssp_overrides` changes each key of `ssp`, also the keys of this table. The planner applies it last. `planner.max_planning_time_s` stays the value of `plan_time_cap_s`.

Only the planner uses the values of `window_m` and `rho_point`. The planner and the run monitor use `prmm_heading`. The run monitor writes `prmm_heading`, `rho_point`, `crop_margin_m`, `window_m`, `start_mode`, `footprint`, `footprint_margin_m`, `heuristic_cell_m`, and `ssp_overrides` to `summary.json`, also in the bicycle loop.

The loop uses these values of `ssp` without a change:

| Key | Value | Meaning |
|---|---|---|
| `costfield.tau_safe` | 1.5 | ρ at and above this value has no risk cost |
| `costfield.tau_min` | 0.9 | Lowest ρ that a risk configuration can accept |
| `costfield.risk_lambda` | 0.0 | With 0, the lethal threshold is `tau_safe` |
| `costfield.risk_weight` | 4.0 | w: the cost multiplier at ρ = `tau_min` is 1 + w |
| `costfield.risk_power` | 1.0 | p: the exponent of φ between `tau_min` and `tau_safe` |
| `costfield.heading_interp` | `"linear"` | Interpolation of ρ between the data headings |
| `costfield.geometric_check` | `true` | Turns tighter than the turning radius of the model are not valid |
| `planner.non_straight_penalty` | 1.05 | Nav2 default |
| `planner.change_penalty` | 0.05 | Nav2 default |
| `planner.reverse_penalty` | 2.0 | Nav2 default |
| `planner.goal_tolerance_m` | 0.5 | m, position only |
| `planner.escape_check_m` | 30.0 | m, distance of the dead-end check |
| `planner.escape_check_max_nodes` | 20000 | Node limit of the dead-end check |
| `planner.max_expansions` | 300000 | Expansion limit of one search |
| `lattice.grid_resolution` | 0.1 | m |
| `lattice.num_of_headings` | 16 | |
| `lattice.check_step_m` | 0.01 | m, sample step along a primitive |
| `vehicle.speed_kmh` | 20.0 | km/h, v_target at the start of a run |

The values of the vehicle are in [data.md](data.md).

### Vehicle values

Since 2026-11-19, all checks use one set of vehicle values: model 1b (steady-state turning radius), model 3 (rollover), and the tilt check. The values of mass and center of gravity are those of the Gazebo box vehicle (`mrzr_box.urdf.xacro`, all links, at rest). They are not the placeholders of `vehicle.toml`, which are those of a passenger car with the engine at the front (Wong, Example 5.1). The MRZR has its engine at the rear, as the box vehicle.

| Value | Loop | `vehicle.toml` | Source |
|---|---|---|---|
| Mass | 1242 kg | 2049.5 kg | The links of `mrzr_box.urdf.xacro`. Polaris gives a curb weight of 856 kg (MRZR D2) and 952.5 kg (MRZR D4). |
| CG height h | 0.6139 m | 0.7 m | `mrzr_box.urdf.xacro`. The springs have a preload, so the body is at q = 0 at rest. No published value for the MRZR. |
| CG to the front axle a_1 | 1.1069 m | 0.94943 m | `mrzr_box.urdf.xacro` (a_2 = L − a_1 = 0.9349 m) |
| Track s | 1.2 m | 1.2 m | Placeholder in all files. The PRMM (ρ_lr) uses 1.2 m. Polaris gives an overall width of 151.1 cm, thus the track is about 1.28 m. |
| Wheelbase L | 2.04178 m | 2.04178 m | The project table. Polaris gives 79.5 in (2.019 m) for the MRZR D2 and 107 in (2.719 m) for the MRZR D4. |
| Tire radius r | 0.318853 m | 0.318853 m | The project table. Polaris gives 26 × 9 R14 tires (r = 0.330 m). |
| C_αf, C_αr | 38920, 38250 N/rad | the same | Placeholders (Wong, Example 5.1). The box vehicle uses them too. |

The Polaris values are from the brochure "MRZR D2 & D4" (Polaris Government and Defense). With these values, K_us = −0.015 rad (the vehicle oversteers a little), and model 1b gives a turning radius of 5.72 m at 20 km/h (5.99 m with the values of `vehicle.toml`). a_y^T = 9.59 m/s² (8.41 m/s²). At μ ≤ 0.7, μ g < a_y^T with the two sets, so the dynamic check gives the same result. The new radii need new lattices ([setup.md](setup.md), "Lattice generator").

### Keys of the tilt check

The section `tilt` is a section of the loop, not of `ssp`. `ssp_overrides`, `--ssp`, and the keys of a sweep change it in the same way, for example `{"tilt.enabled": true}`.

| Key | Default | Meaning |
|---|---|---|
| `tilt.enabled` | `false` | The tilt check ([planner.md](planner.md), "Tilt check") |
| `tilt.m_min` | 1.0 | Lowest margin that a risk configuration can accept |
| `tilt.m_safe` | 1.5 | Margin at and above which there is no tilt cost |
| `tilt.risk_lambda` | 0.5 | m_lethal = m_safe − `risk_lambda` (m_safe − m_min) |
| `tilt.r_fit_m` | 1.0 | Radius of the plane fit of the slope layer [m] |
| `tilt.start_exempt_m` | 0.5 | Radius of the start exemption of the tilt check [m] |
| `tilt.risk_weight` | not set | Weight w of the tilt cost. If it is not set, the tilt cost uses `costfield.risk_weight`. Use it to change the weight of the ρ cost and keep the weight of the tilt cost. |

## Flags of the scripted runner

The scripted runner is `python3 -m lattice_loop.scripted SCENARIO`. Operate it in `src/lattice_loop`.

| Flag | Default | Meaning |
|---|---|---|
| `--mu` | `0.7` | Ground friction μ |
| `--start-mode` | `committed` | `committed` or `snapped`. The default is the default of the loop. |
| `--window` | `20.0` | Side of the search window [m] |
| `--out` | None | JSON file for the summary and each tick |
| `--rho-point` | `leading` | As `rho_point` |
| `--prmm-heading` | `ccw_from_x` | As `prmm_heading` |
| `--footprint` | `underbody` | As `footprint` |
| `--margin` | `0.1` | As `footprint_margin_m` [m] |
| `--vehicle` | `box` | As `vehicle` |
| `--no-reuse` | Off | No plan cache. With `--start-mode snapped`, this flag has no effect. |
| `--heuristic-cell` | `1.0` | As `heuristic_cell_m` [m] |
| `--ssp` | `{}` | As `ssp_overrides` |
| `--max-ticks` | `4000` | Ticks of 0.05 s before the run stops. The Level7 routes of 400 m need more than 4000 ticks. |
| `-v` | Off | Write a line each 20 ticks |

The scripted runner has these fixed values: a tick of 0.05 s, a limit of 4000 ticks, a crop margin of 10 m, and an acceleration of 3 m/s².
