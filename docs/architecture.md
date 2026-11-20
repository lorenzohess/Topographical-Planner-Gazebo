# Architecture

This page gives the packages, the nodes, the topics, and the messages of the loop. It also gives the sequence of one tick. A tick is one step of the loop: 50 ms of sim time. The values of the parameters are in [configuration.md](configuration.md).

## Packages

The planner imports `ssp` and `prmmlib` from `vendor/`. The loop does not copy their code.

| Package | Folder | Uses Gazebo | Content |
|---|---|---|---|
| `lattice_loop_msgs` | `src/lattice_loop_msgs` | No | The messages `LocalMap`, `SpeedCap`, `PlannerStatus`, and `ControllerDebug` |
| `lattice_loop` | `src/lattice_loop` | No | Perception stub, planner, controller, run monitor, bicycle stand-in, prmmviz bridge, analysis, scripted runner, unit tests |
| `lattice_loop_gz` | `src/lattice_loop_gz` | Yes | Box vehicle model, Gazebo launch files, stepper, slide test, rock survey, run scripts |
| `stateLattice` | `vendor/ros2_simulation/src/stateLattice` | Yes | The package of the teammate: the detailed vehicle model and the world builder `terrain_to_world` |

## One tick

This section gives the default step mode `lockstep`. Gazebo stays paused. The stepper advances Gazebo by 50 physics steps of 1 ms at each tick. The nodes of the loop do their work between two steps. Thus the planning time does not add sim time. The section "Step modes" gives the mode `realtime`.

```
Gazebo (gz sim, paused) ◀────────────────────────────────┐
  │                    ▲                                 │
  │ /ground_truth/odom ║ /world/<name>/control           │
  │ /gz/cmd_vel        ║                                 │
  ▼                    ║                                 │
gz_stepper ════════════╝                                 │
  │                                                      │
  │ /vehicle/state                                       │
  ▼                                                      │
perception_stub                                          │
  │                                                      │
  │ /perception/local_map                                │
  ▼                                                      │
planner                                                  │
  │                                                      │
  │ /planner/path, /planner/speed_cap                    │
  ▼                                                      │ /cmd_vel
controller ──────────────────────────────────────────────┘
  │
  │ /controller/ack, /controller/debug
  ▼
gz_stepper
```

Figure 1. One tick. Legend: a single line with an arrow (`─`, `│`, `▼`, `◀`) is a topic, from the publisher to the subscriber. A double line (`═`, `║`, `▲`) is a service call. The diagram does not show the bridges. `/vehicle/state` also goes to the planner, the controller, and the run monitor.

The sequence of one tick:

1. The stepper publishes `/vehicle/state`. This is the ground-truth odometry sample at sim time t.
2. The perception stub calculates the crop of the PRMM and the friction map around the vehicle. It publishes `/perception/local_map` with the stamp t. By default, the message has only the bounds of the crop. The planner reads the cells of the crop from the shared PRMM cache ([data.md](data.md), "PRMM cache").
3. The planner waits until it has the state and the local map with the stamp t. Then it searches, or it uses a stored result. It publishes `/planner/path`, `/planner/speed_cap`, and `/planner/status` with the stamp t.
4. The controller waits until it has the state, the path, and the speed cap with the stamp t. It publishes `/cmd_vel` and `/controller/debug` with the stamp t. Then it publishes `/controller/ack` with the stamp t.
5. After the ack, the stepper waits until `/gz/cmd_vel` has a command with the stamp t. Then it waits 5 ms of wall time for the Ackermann plugin.
6. The stepper calls the service `/world/<name>/control` for 50 physics steps and a pause. It waits for the `/ground_truth/odom` sample with the stamp t + 50 ms.
7. The run monitor records each tick. At the end of the run, it writes `run.npz` and `summary.json` and publishes `/loop/done`. Then the stepper stops, and the launch stops all nodes.

The waits in steps 4 and 5 have no limit of wall time. While the stepper waits, it writes a log line each 10 s. Thus Gazebo does not step a tick with the command of an earlier tick. The parameter `ack_timeout_s` can set a limit for the wait in step 4. [configuration.md](configuration.md) gives it.

## Step modes

The launch argument `step_mode` selects how the stepper drives Gazebo.

| Mode | Gazebo | Planning time | Result |
|---|---|---|---|
| `lockstep` (default) | Paused. It steps only after the command of the tick is in Gazebo. | Does not add sim time. No time limit for a search. | The same on each computer |
| `realtime` | Operates at real time (real-time factor 1) after the first tick. It uses the latest command. | Adds sim time. A search stops after 2.0 s of wall time, from the second tick. | Depends on the speed of the computer |

With `step_mode:=realtime`, these steps occur:

1. The first tick is the same as a lock-step tick. Thus the nodes operate, and the first command is in Gazebo before the sim time starts. The first search of a run takes some seconds. Thus it has no time limit.
2. The stepper starts Gazebo with the service `/world/<name>/control`.
3. For each 50 ms of sim time, the stepper publishes the `/ground_truth/odom` sample on `/vehicle/state`. It does not wait for the nodes.
4. The nodes do their work on each state. The controller publishes a command only after the planner has a result for that state. Until then, Gazebo uses the last command.
5. The run monitor records a row only for a state with a result of each node. Thus `run.npz` has fewer rows than the stepper has ticks, and the time between two rows changes.

Each 100 ticks, the stepper writes the real-time factor and the command delay to `launch.log`. The command delay is the sim time at which the command of the state t gets to Gazebo, minus t.

## Start of a run

Before the first tick, the stepper waits until the vehicle model exists in Gazebo. This wait has a limit of 120 s of wall time. If the model does not exist after this time, the stepper writes `model mrzr_d4 did not appear` and stops. Then the stepper does 2.0 s of physics steps with no command. Thus the first tick is at sim time 2.0 s.

## Nodes

| Node | Package | Subscribes | Publishes |
|---|---|---|---|
| `gz sim` (server) | Gazebo | Gazebo `/cmd_vel` (Ackermann plugin) | Gazebo `/ground_truth/odom` (100 Hz of sim time) and `/clock`. It serves `/world/<name>/control`. |
| `loop_bridge` | `ros_gz_bridge` | Gazebo `/clock` and `/ground_truth/odom`, ROS `/cmd_vel` | ROS `/clock` and `/ground_truth/odom`, Gazebo `/cmd_vel`. It also bridges the service `/world/<name>/control`. |
| `cmd_echo_bridge` | `ros_gz_bridge` | Gazebo `/cmd_vel` | ROS `/gz/cmd_vel` |
| `create` | `ros_gz_sim` | | It spawns the vehicle at the start pose of the scenario, one time. |
| `gz_stepper` | `lattice_loop_gz` | `/ground_truth/odom`, `/controller/ack`, `/gz/cmd_vel`, `/loop/done` | `/vehicle/state`. It calls `/world/<name>/control`. |
| `perception_stub` | `lattice_loop` | `/vehicle/state` | `/perception/local_map` |
| `planner` | `lattice_loop` | `/vehicle/state`, `/perception/local_map`, `/goal_pose` | `/planner/path`, `/planner/speed_cap`, `/planner/status` |
| `controller` | `lattice_loop` | `/vehicle/state`, `/planner/path`, `/planner/speed_cap` | `/cmd_vel`, `/controller/debug`, `/controller/ack` |
| `run_monitor` | `lattice_loop` | `/vehicle/state`, `/planner/status`, `/planner/speed_cap`, `/planner/path`, `/controller/debug`, `/cmd_vel` | `/loop/done` |
| `prmmviz_bridge` (with `prmmviz:=true`) | `lattice_loop` | `/vehicle/state`, `/planner/path`, `/controller/debug` | HTTP requests to prmmviz, 4 times each second of wall time |
| `ros2 bag record` (with `bag:=true`) | `rosbag2` | The topics of the bag | `run_dir/bag` |
| `gz sim -g` (with `gui:=true`) | Gazebo | The state of the world | The Gazebo window. If you close it, the run continues. |

The prmmviz bridge uses a wall-clock timer outside the lock-step. It does not change the speed of a run.

## Topics

| Topic | Type | Content |
|---|---|---|
| `/vehicle/state` | `nav_msgs/Odometry` | True pose and twist of `base_link` (the rear-axle center), frame `map` |
| `/perception/local_map` | `lattice_loop_msgs/LocalMap` | ρ_lg and ρ_lr at each data heading of the PRMM, and μ, on a square crop around the vehicle |
| `/planner/path` | `nav_msgs/Path` | The plan, frame `map` |
| `/planner/speed_cap` | `lattice_loop_msgs/SpeedCap` | v_plan, v_target, v_measured, and `stop_at_end` |
| `/planner/status` | `lattice_loop_msgs/PlannerStatus` | Result of the tick |
| `/cmd_vel` | `geometry_msgs/TwistStamped` | `twist.linear.x` = v, `twist.angular.z` = v κ. The stamp of the tick. |
| `/controller/debug` | `lattice_loop_msgs/ControllerDebug` | Internal values of the controller |
| `/controller/ack` | `std_msgs/Header` | The stamp of the tick |
| `/gz/cmd_vel` | `geometry_msgs/TwistStamped` | The `/cmd_vel` of Gazebo, sent back to ROS with its stamp |
| `/ground_truth/odom` | `nav_msgs/Odometry` | Pose and twist of `base_link` from the OdometryPublisher system of Gazebo |
| `/clock` | `rosgraph_msgs/Clock` | Sim time of Gazebo |
| `/loop/done` | `std_msgs/String` | The outcome of the run |
| `/goal_pose` | `geometry_msgs/PoseStamped` | A new goal. Without it, the planner uses the goal of the scenario. |

In `/planner/path`, the orientation of each pose is the direction that the vehicle faces. Thus a reverse part of the path points against the direction of travel, as in the smac planners of Nav2. The message has no gear field. The controller finds the gear from the orientation and the direction of each segment.

The bag of `gz_loop.launch.py` records these topics: `/vehicle/state`, `/ground_truth/odom`, `/planner/path`, `/planner/speed_cap`, `/planner/status`, `/controller/debug`, `/controller/ack`, `/cmd_vel`, `/clock`, and `/loop/done`. It does not record `/perception/local_map`, `/gz/cmd_vel`, or `/goal_pose`. The bag of `bicycle_loop.launch.py` records the same topics without `/ground_truth/odom`.

## Messages

`LocalMap`: the PRMM and the friction map around the vehicle, cut from the full map. Cell (row r, column c) is at map position (x, y) = (`cell_m` × c, `cell_m` × r). At the edge of the map, the crop can be smaller than its configuration.

With the parameter `send_layers:=false` of the perception stub (the default), the fields `rho_lg`, `rho_lr`, and `mu` are empty. Then the message gives only the bounds of the crop (`origin_col`, `origin_row`, `rows`, `cols`). The planner reads these cells from its memory map of the PRMM. The values are the same. With `send_layers:=true`, the message has all fields, as a perception node gives them. On 2026-11-19 on the desktop computer with `window_m:=60`, the copy and the send of the layers took 90 ms to 120 ms in each tick.

| Field | Type | Content |
|---|---|---|
| `header` | `std_msgs/Header` | Stamp of the vehicle state. Frame `map`. |
| `cell_m` | `float64` | Cell size [m] |
| `origin_col`, `origin_row` | `int32` | PRMM column and row of column 0 and row 0 of the crop |
| `rows`, `cols` | `int32` | Size of the crop |
| `headings_deg` | `float32[]` | Data headings ψ of the PRMM (0 = +y, clockwise), one for each layer |
| `rho_lg` | `float32[]` | Longitudinal ratio, in the sequence [heading][row][column] |
| `rho_lr` | `float32[]` | Lateral ratio, in the same sequence |
| `mu` | `float32[]` | Friction coefficient, in the sequence [row][column] |

`SpeedCap`: the speed limit that the planner sends with each path, with the same stamp as the path.

| Field | Type | Content |
|---|---|---|
| `v_plan` | `float64` | The speed at which the planner examined the plan [m/s]. The controller does not go faster. |
| `v_target` | `float64` | Target speed of the planner [m/s] |
| `v_measured` | `float64` | Measured speed that the planner used [m/s] |
| `stop_at_end` | `bool` | The path ends with a stop: at the goal, or because no plan continues after it |

`PlannerStatus`: one message for each tick.

| Field | Type | Content |
|---|---|---|
| `status` | `string` | Result of the tick (table below) |
| `start_mode` | `string` | `snapped` or `committed` |
| `start_i`, `start_j`, `start_k` | `int32` | Start node of the search: column, row, heading bin |
| `plan_time_s` | `float64` | Wall time of the searches of this tick. 0 if the planner did not search. |
| `searches` | `int32` | Number of searches in this tick. If the planner decreased v_target, the number is more than 1. |
| `expansions` | `int32` | Node expansions of the searches |
| `rejected` | `int32` | Window exits that the dead-end check did not accept |
| `v_plan`, `v_target`, `v_measured` | `float64` | Speeds [m/s] |
| `tracking_error_m` | `float64` | Distance from the vehicle to the path of the previous tick |
| `goal_distance_m` | `float64` | Distance from the vehicle to the goal |
| `start_exempt_cells` | `int32` | Lethal cells under the footprint at the search start that the search did not use. 0 = none. |
| `tilt_exempt_cells` | `int32` | CG cells that the tilt check did not use at the search start. 0 = none. |

The planner publishes these values of `status`:

| Status | Meaning |
|---|---|
| `goal` | The search got to the goal. |
| `frontier` | The search ended at a local goal on the edge of the window. |
| `no_path` | No search found a plan. |
| `expansion_cap` | A search stopped at its expansion limit. |
| `time_cap` | A search stopped at its time limit. |
| `goal_plan` | The planner follows a plan to the goal without a search. |
| `goal_reached` | The vehicle is at the goal. |


`ControllerDebug`: one message for each tick.

| Field | Type | Content |
|---|---|---|
| `gear` | `int8` | +1 forward, −1 reverse, 0 stopped |
| `v_ref` | `float64` | Speed reference after the limits of the cap, the gear, and the stops [m/s] |
| `v_cmd` | `float64` | Speed command (`linear.x`) [m/s] |
| `v_measured` | `float64` | True speed with sign [m/s] |
| `kappa` | `float64` | Curvature command of the rear-axle path [1/m] |
| `lookahead_m` | `float64` | Lookahead distance [m] |
| `cross_track_m` | `float64` | Lateral distance to the path, positive on the left [m] |
| `heading_error_rad` | `float64` | Heading error [rad] |
| `remaining_m` | `float64` | Distance to the end of the current gear run [m] |
| `target_x`, `target_y` | `float64` | Lookahead point, frame `map` [m] |

## Clocks, stamps, and QoS

Each stamped message of a tick has the stamp of the state from which a node calculated it. The stamp is in sim time. The nodes of the loop use the wall clock (`use_sim_time` false), and they get time only from the stamps. `loop_bridge` uses `use_sim_time` true. The bag of `gz_loop.launch.py` records with `--use-sim-time`.

The topics of a tick use one QoS profile: reliable, transient local, depth 5. A node that starts late gets the message of the current tick. A node does not use a stamp that it used before. The stepper subscribes to `/ground_truth/odom` with depth 200, to `/gz/cmd_vel` with depth 50, and to `/loop/done` with depth 10. These three subscriptions are reliable and volatile.

## Launch files

| Launch file | Package | Starts |
|---|---|---|
| `gz_loop.launch.py` | `lattice_loop_gz` | `vehicle_world.launch.py`, `gz_stepper`, and `nodes.launch.py`. With `prmmviz:=true`, also `prmmviz_bridge`. With `bag:=true`, also `ros2 bag record`. |
| `vehicle_world.launch.py` | `lattice_loop_gz` | The `gz sim` server, `create`, `loop_bridge`, and `cmd_echo_bridge`. With `gui:=true`, also the Gazebo window. |
| `nodes.launch.py` | `lattice_loop` | `perception_stub`, `planner`, `controller`, and `run_monitor` |
| `bicycle_loop.launch.py` | `lattice_loop` | `nodes.launch.py` and `bicycle_sim`. With `bag:=true`, also `ros2 bag record`. |

If the run monitor, the stepper, or the Gazebo server stops, the launch stops all nodes.

## Separate runs

`run_loop.sh` gives each run its own ROS domain and its own Gazebo partition. It also sets the ROS discovery to the local computer. The values are in [configuration.md](configuration.md). `run_loop.sh` sets `GZ_IP=127.0.0.1` if the shell does not set `GZ_IP`. `bicycle_loop.launch.py` and `vehicle_world.launch.py` use the ROS domain and the Gazebo partition of the shell.

## Bicycle stand-in

The bicycle stand-in replaces Gazebo, the bridges, and the stepper. It publishes `/clock` and `/vehicle/state`. It subscribes to `/cmd_vel`, `/controller/ack`, and `/loop/done`.

The stand-in uses the same lock-step as the stepper. It publishes the state at t and waits for the ack with the stamp t. Then it integrates 50 ms with the last command, in steps of 1 ms. It does not wait for a command echo.

The model of the stand-in follows the command path of the AckermannSteering plugin of Gazebo:

- A rate limit applies to `linear.x` and to `angular.z`.
- The turning radius v / ω is at least L / tan(δ_max).
- The steering angle moves at `steer_p_gain` × (target − angle), with a rate limit.
- The speed is the limited command. The model has no slip, and the ground is flat.
