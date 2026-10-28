# Results: PRMM state-lattice planner in the loop with Gazebo

Status: **in progress** (overnight run, 2026-10-28). Gazebo installed and runs headless, so no
bicycle-model stand-in is needed for Gazebo itself; the stand-in is used only to test the
controller (stage 3), as the brief asks.

## Stage 0: environment

| Item | Value |
|---|---|
| OS | Ubuntu 24.04.5 LTS (cloud container), kernel 6.18 |
| CPU | 4 × Intel Xeon @ 2.80 GHz, no GPU |
| RAM | 15 GiB, no swap |
| ROS | ROS 2 Jazzy (`ros-jazzy-ros-base` 0.11.0), `ros-jazzy-ros-gz` 1.0.24, xacro, robot-state-publisher, rosbag2 + mcap |
| Gazebo | Gazebo Sim 8.15.0 (Harmonic, from the ROS vendor packages), DART 6.13.2 |
| Python | 3.12.3 (the ROS one): numpy 1.26.4, scipy 1.11.4, matplotlib 3.6.3, rtree |
| Nav2 lattice generator | `ros-navigation/navigation2` @ 44f83e7, sparse checkout of `nav2_smac_planner/lattice_primitives` (outside the repo; only needed on a lattice cache miss) |

- The container's `python3` pointed at 3.13, which ROS Jazzy cannot use (rclpy is built for 3.12). I pointed `/usr/bin/python3` at 3.12.
- `vendor/ros2_simulation` builds with colcon (`colcon build --base-paths vendor/ros2_simulation/src`).
- Headless launch, drive and read-back work:
  - `empty.sdf`: 2 m/s on `/cmd_vel`, `/odom` and `gz model -p` agree.
  - `terrain_0100` (μ = 0.7 world, see stage 1): runs at a real-time factor of 0.84–1.1 on this CPU.
- `ssp` tests in the ROS Python: **38 passed, 1 failed**. The failure is `test_deterministic`. It compares `plan_over_drive_ratio_max`, a wall-clock ratio that the test does not exclude (it only skips keys starting with `plan_time`). This is a test bug, not a planner difference.
- `config/paths.toml` for `ssp` points at `vendor/prmmlib`, `vendor/prmm` and the Nav2 checkout. It is gitignored, as in the planner repo.

## Stage 1: vehicle and world

### Ground-truth pose and twist

- `gz-sim-odometry-publisher-system` is on the MRZR (xacro arg `gt_odom`, default on), gz topic `/ground_truth/odom`, bridged to ROS as `nav_msgs/Odometry`.
  - Frame `map` (= Gazebo world), child `base_link`.
  - The model frame is `base_footprint`, so `<xyz_offset>0 0 r</xyz_offset>` lifts the pose to `base_link`, the rear-axle centre.
  - 3D, 100 Hz of sim time. With 1 ms steps the samples land exactly on multiples of 10 ms, so every 50 ms tick has one.
- Checked on `terrain_0100` at the SW start:
  - `/ground_truth/odom` = (9.615, 4.989, 0.519).
  - `gz model -p` = (9.600, 5.001, 0.201), with roll 3.4°.
  - The difference is the wheel-radius offset rotated by that roll, as expected.
- Twist (from the plugin source): finite differences of the pose over each 1 ms step, averaged over the last 10 steps, in `base_link` axes. So it lags by about 5 ms.
- `/odom` (wheel odometry) is unchanged and unused.

### Friction

- One μ per run. It feeds both sides:
  - Gazebo: `terrain_to_world --friction μ`, run by `src/lattice_loop_gz/scripts/make_worlds.sh`, which writes `worlds/terrain_0100{,_norocks}_mu{07,05,03}`.
  - Planner: `scenario.friction.default_mu` and `lattice.design_mu` (`lattice_loop/maps.py`).
- How DART combines friction: DART 6.13 takes `min(μ_A, μ_B)` of the two shapes, separately for the primary and secondary directions.
- The tires now set μ = 1.0 explicitly (xacro arg `wheel_mu`). Before, they set no value, and sdformat's default is also 1. The ground value (≤ 1) is therefore the one that applies.
- Measured: ground 0.7 with tires at 0.5 slides at 0.54 g; ground 0.7 with tires at 1.0 slides at 0.72 g. So the smaller value applies.

### WheelSlip

- `gz-sim-wheel-slip-system` is on all four wheels (xacro arg `wheel_slip`; default off in the xacro, on in the loop's launch).
- The plugin defines `slip_compliance` as unitless: slip ratio per force ratio (tangential / normal force). See `WheelSlip.hh`.
- A linear tire, F_y = C_α α, therefore gives compliance = F_z / C_α. The brief's estimate is consistent with the plugin's definition.
- Values used (the xacro computes them):

| Tire | F_z (static, from the model's masses) | C_α (planner placeholder) | Compliance, lateral = longitudinal |
|---|---|---|---|
| front | 2787 N | 38 920 N/rad | 0.0716 |
| rear | 3305 N | 38 250 N/rad | 0.0864 |

- There is no longitudinal stiffness anywhere, so the longitudinal compliance uses the same value. This is an assumption.
- The plugin needs `fdir1` along the axle, so the tires set `fdir1 = 0 0 1` (the collision cylinder's axis).
- The plugin turns the compliance into ODE-style slip by multiplying it by the wheel spin speed and dividing by `wheel_normal_force`. At low wheel speed the tire is therefore stiff.

### Slide test (flat world, fixed steering for R = 10 m, speed ramped at 0.1 m/s²)

`ros2 run lattice_loop_gz slide_test`. Data and plot: `results/stage1_slide/`.

![slide test](results/stage1_slide/slide_test.png)

| Case | Radius within 4 % of 10 m up to | Sliding: lateral accel. v r | μ g |
|---|---|---|---|
| ground 0.7, tire 1.0, no slip | 6.27 m/s² at 7.9 m/s | 7.08 m/s² (0.72 g), sideslip −28° (the rear breaks away) | 6.87 |
| ground 0.7, tire 0.5, no slip | 4.84 m/s² at 7.0 m/s | 5.20 m/s² (0.53 g), sideslip −27° | (4.91 for μ = 0.5) |
| ground 0.7, WheelSlip | 5.84 m/s² at 7.8 m/s | 6.22 m/s² at 10.5 m/s and still rising (0.63 g), sideslip −10° | 6.87 |
| ground 0.5, WheelSlip | 4.50 m/s² at 6.8 m/s | 4.93 m/s² (0.50 g), sideslip −17° | 4.91 |
| ground 0.3, WheelSlip | 2.86 m/s² at 5.4 m/s | 3.3–3.5 m/s² transient, no steady plateau before the run ended (the rear breaks away at 6 m/s) | 2.94 |

- Without slip, the vehicle grips until about √(μ g R) and then slides at 3 % above μ g.
- With WheelSlip, the radius grows smoothly with speed, as a linear tire would make it. The lateral acceleration then levels off at about μ g: 0.90 μ g at 0.7, 1.0 μ g at 0.5.
- The planner's lateral checks are well inside these limits. At 20 km/h on the tightest lattice turn (R_1b = 5.99 m), a_y = 5.15 m/s².
- Roll stays below 7°, with no rollover. The sprung mass's CG is 0.67 m above the ground (`gz model -l`), close to the planner's placeholder of 0.7 m.

## Stage 2: planner node and perception stub

Package `src/lattice_loop` (no Gazebo). The planner core imports `ssp` and `prmmlib` from `vendor/` (`lattice_loop/vendor.py`); none of the planner core is copied.

- `planner_core.py`, no ROS: `LoopPlanner.tick(x, y, yaw, v, local_map)`.
  - `ssp.search.plan` runs on a `CropCostField`: the full cost field's settings over the stub's crop. Cells outside the crop are invalid, so the search stays inside it.
  - The heuristic (`cost_to_go` from the goal, whole map) and the dead-end check (`escape_cf` = the full cost field) read the whole map, as prior knowledge.
  - Lattice: built once, at v_target = 20 km/h, and taken from `ssp`'s cache.
  - Settings: `ssp`'s `config/*.toml` plus the brief's overrides (heading map, reverse, window 20 m, model 1b, dynamic check on).
- Speed:
  - v_plan = max(v_measured, v_target), with v_measured rounded up to 0.1 m/s.
  - Before each search, `CostField.set_speed(v_plan)`, a new `ssp` method, re-prepares the bins: model 1b's radius and v² for the slide/rollover check.
  - Stretch, implemented: if no plan exists, v_target is lowered in 5 km/h steps down to 5 km/h. The cap sent is that plan's v_plan, or the lowest target when none is found.
- Goal-plan following and the dead-end memo (`trapped` sets, kept per check speed) work as in the sim.
- No plan: the published path is the rest of the primitive the vehicle is on, ending in a stop.
- Perception stub (`perception_stub_node.py`, option A):
  - Cuts the ground-truth PRMM (6 headings × 2 channels) and the friction grid to a square of half-size window/2 + 4 m around the pose: 281 × 281 cells, 4.1 MB per message.
  - Publishes `lattice_loop_msgs/LocalMap` once per tick. The 4 m margin covers primitives that leave the window (up to 3.7 m) and the pose's offset from its node.
- Messages (`src/lattice_loop_msgs`): `LocalMap`, `SpeedCap` (v_plan, v_target, v_measured, stop_at_end), `PlannerStatus`, `ControllerDebug`.

### Scripted-pose test (`python3 -m lattice_loop.scripted`)

A perfect follower moves the pose along each published path by v·dt (dt = 0.05 s), and the planner replans at every tick from the new pose. Settings are the brief's, with μ = 0.7.

| Scenario | Start | Outcome | Driven | Plan time mean / p95 / max | Basic sim (`ssp run`, same settings) |
|---|---|---|---|---|---|
| SW → NE | **snapped** | **flicker**: at (12.8, 8.1), after 33 ticks, plans alternate every tick between "forward" and "reverse first"; the vehicle never gets past it | — | 0.021 / 0.037 / 0.076 s | goal, 119.4 m |
| SW → NE | committed | goal | 119.2 m | 0.014 / 0.046 / 0.17 s | goal, 119.4 m |
| NW → SE | committed | goal | 120.3 m | 0.014 / 0.038 / 0.050 s | goal, 120.3 m |

- **Start used: the end node of the primitive the vehicle is on (`start_mode = committed`), searched at every tick.**
  - The snapped start flickered as the brief anticipated. Snapping the pose to a node moves the search start by up to 0.05 m and 11.25°. Two snapped starts 0.28 m apart then give different first moves (forward, or back up first).
  - Committed starts reproduce the sim's lengths to within 0.2 m.
  - Committed mode falls back to a snapped start when there is no plan yet, or when the vehicle is more than 1.0 m from the plan (`max_tracking_error_m`).
  - Both modes stay in the code (`start_mode` parameter).
- Search time is not a problem at a 20 m window: mean 14 ms, max 0.17 s, every tick. There was no need to shrink the window.

## Changes to vendored code

Each item is meant to be ported back.

### `vendor/basic-simulation-planner` (ssp)

1. `ssp/costfield.py`:
   - `CostField` keeps its vehicle dict (`self.vehicle`).
   - New `set_speed(speed_mps, motion=None)`: sets v² and, for model 1b, `R_geom` at that speed. With `motion`, it also calls `prepare(motion)`, which recomputes the bins' a_lat and too-tight flags.
   - Nothing else changes; the lattice stays the one built at `vehicle.speed_kmh`.
2. `ssp/search.py`, `plan()`:
   - New optional argument `escape_cf` (default `cf`): the cost field the dead-end check uses. The loop searches on a crop and checks dead ends on the whole map.
   - The heuristic's bounds test uses `h2d.shape` instead of `cf.rows`/`cf.cols`. These are the same in the sim; on a crop, node indices stay global.
3. New lattice cache files: none. All lattices the loop needs were already in `cache/lattice/`.
4. Not changed, but noted: `tests/test_planner.py::test_deterministic` fails on a wall-clock field (stage 0).

### `vendor/ros2_simulation` (teammate's package)

1. `src/stateLattice/urdf/mrzr_d4.urdf.xacro`:
   - New xacro args: `gt_odom` (default true), `gt_odom_rate` (100), `wheel_slip` (default **false**, so behaviour is unchanged unless asked for), `slip_scale` (1.0) and `wheel_mu` (1.0).
   - OdometryPublisher block (ground truth; see stage 1).
   - WheelSlip block, with per-tire F_z computed from the model's masses and the planner's placeholder C_α.
   - Per-tire `<gazebo reference>` with `mu1`/`mu2` = `wheel_mu` and `fdir1 = 0 0 1`.
2. The launch files and `terrain_to_world.py` are not changed. The loop has its own launch (`src/lattice_loop_gz/launch/vehicle_world.launch.py`), which runs xacro with these args and starts Gazebo paused.

## Open questions

(filled in as stages complete)
