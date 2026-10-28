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

## Stage 3: controller, tested against the bicycle stand-in

`lattice_loop/pure_pursuit.py` (no ROS) and `controller_node.py`. Unit tests (forward, reverse, cusp) are in `src/lattice_loop/test/test_pure_pursuit.py`: 4 pass.

- **Steering.** Pure pursuit on the rear-axle centre: κ = 2 y_l / (x_l² + y_l²) to a lookahead point 1.5 m + 0.25 s·|v| ahead (6 m at most), clamped to tan 20° / L. The command is `linear.x = v`, `angular.z = v·κ`.
- **Gear.** Inferred from the path. A pose faces the way the vehicle faces, so a segment pointing against the facing is driven in reverse; segments under 1 cm take the next segment's gear.
  - The tracker follows the first run of one gear and stops at its end before switching.
  - It remembers a cusp it has passed, so a path that still starts before that cusp does not send it back.
- **Speed.** The reference is min(v_plan, v_target): the cap is never exceeded, and an overshoot decays (open question 1).
  - Reverse: at most 2 m/s.
  - Stops (cusps, the goal, the end of a no-plan path): the reference drops to sqrt(2 a d) with a = 2 m/s².
  - **Curvature preview:** the vehicle reaches every point of the next 15 m no faster than sqrt(a_lat_max / κ), with a_lat_max = 2.5 m/s², so about 3.9 m/s on the tightest arcs.
  - A PID on the true speed (kp 0.5, ki 0.4) runs on top of the plugin's own wheel-speed control.
- **Projection.** The vehicle is placed on a path at the *first* local minimum of distance along it, not the global one (`first_local_min`). With the global minimum, a vehicle 0.17 m off its lane snapped onto a later, parallel diagonal lane of the same plan, and the plans jumped 0.28 m sideways every tick.
- **Bicycle stand-in** (`bicycle_sim.py`): same topics and lock-step protocol as the Gazebo side. It reproduces the AckermannSteering plugin's command path: rate limits of ±3 on v and ω, R ≥ L / tan 20°, and the steering angle moving at `steer_p_gain`·(target − angle), at most 1 rad/s.

| Bicycle run (lock-step, 20 m window unless noted) | Outcome | Driven [m] | Reverse [m] / gear changes | Tracking error max / RMS [m] | Min ρ (heading) | Peak a_lat [m/s²] | Sim time to goal [s] |
|---|---|---|---|---|---|---|---|
| SW→NE μ 0.7, no steering lag, no curvature limit (early version) | goal | 118.93 | 0 / 0 | 0.229 / 0.052 | 1.697 | 5.25 | 23.45 |
| SW→NE μ 0.7, steering gain 10 (final controller) | goal | 119.12 | 0 / 0 | 0.115 / 0.028 | 1.697 | 2.64 | 25.35 |
| NW→SE μ 0.7, steering gain 10 (final controller) | goal | 120.03 | 0 / 0 | 0.098 / 0.030 | 1.492 | 2.37 | 26.70 |
| NW→SE μ 0.3, **window 10 m**, steering gain 10 | timeout (cycles at (90, 40)) | 296.65 | 100.3 / 51 | 0.169 / 0.023 | 1.431 | 3.93 | — |
| SW→NE μ 0.7, **steering gain 1** (plugin default) | goal | 207.09 | 58.8 / 23 | 1.721 / 0.455 | **0.11** | 3.10 | 81.0 |
| SW→NE μ 0.7, steering gain 1, curvature feedback K = 4 | goal | 184.58 | 32.3 / 19 | 1.68 / 0.419 | 0.155 | 4.82 | 70.2 |

Basic sim on the same settings: SW→NE 119.42 m, NW→SE 120.33 m, NW→SE μ 0.3 at a 10 m window 152.29 m (41.1 m reverse). Plots: `results/stage3_bicycle/*/run.png`.

What these runs showed:
- **Steering lag dominates tracking.** With the plugin's default steering gain (1/s, about 1 s lag) the stand-in cannot follow the lattice's curvature jumps at 20 km/h.
  - The tightest arcs need full lock, and switching from left to right lock takes ≥ 0.7 s, about 4 m of travel.
  - The errors trigger snapped restarts, reverse manoeuvres and passes over lethal cells (ρ 0.11).
  - A curvature feedback loop (κ_des + K(κ_des − r/v)) helped only a little, so it is off by default (`steer_feedback`).
  - With gain 10, which leaves the 1 rad/s rate limit as the only constraint, tracking error is under 0.12 m.
  - **The Gazebo runs below use `steer_p_gain = 10`** (new xacro arg; the xacro default stays 1.0). Gazebo run "steering gain 1" in stage 4 shows the default.
- **Stopping distance.** The sim's vehicle stops instantly; this one does not. A new plan that starts with reverse while the vehicle does 5.6 m/s forward overshoots the cusp.
  - The planner now refuses a gear change closer than v²/(2·2 m/s²) + 0.3 m. Instead it commits the next primitive of the current plan and searches again from its end (open question 3).
  - In the 10 m-window, μ = 0.3 case this rule makes the vehicle cycle: it commits deeper into a pocket the planner wanted to back out of, then drives back in.
  - The run monitor now ends such runs as `no_progress` (not 1 m closer to the goal in 40 s), the counterpart of the sim's `loop`.
  - With the brief's 20 m window, the basic sim never reverses on these scenarios.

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
   - New xacro args: `gt_odom` (default true), `gt_odom_rate` (100), `wheel_slip` (default **false**, so behaviour is unchanged unless asked for), `slip_scale` (1.0), `wheel_mu` (1.0) and `steer_p_gain` (1.0).
   - `steer_p_gain` is written into the AckermannSteering plugin; 1.0 is the plugin's own default, so the default behaviour is unchanged. The loop runs with 10 (stage 3).
   - OdometryPublisher block (ground truth; see stage 1).
   - WheelSlip block, with per-tire F_z computed from the model's masses and the planner's placeholder C_α.
   - Per-tire `<gazebo reference>` with `mu1`/`mu2` = `wheel_mu` and `fdir1 = 0 0 1`.
2. The launch files and `terrain_to_world.py` are not changed. The loop has its own launch (`src/lattice_loop_gz/launch/vehicle_world.launch.py`), which runs xacro with these args and starts Gazebo paused.

## Open questions

1. **Controller speed reference.** The brief has v_plan = max(v_measured, v_target) as the controller's cap.
   - If the controller tracks the cap itself, any overshoot (downhill, PID) raises the next cap, so the speed never comes back down. It also rejects the lattice's tightest turns, as the first Gazebo run showed.
   - The controller now tracks min(v_plan, v_target) and never exceeds v_plan.
   - Is that the intended reading?
2. **Speed noise against model 1b.** The lattice's tightest turn is exactly R_1b(v_target), and `ssp`'s too-tight check has 0.1 % slack. Any measured speed above v_target therefore drops those turns.
   - I count a measured speed up to v_target + 0.1 m/s as v_target (`v_meas_tolerance`). Is a tolerance acceptable, and how large?
3. **Gear changes within the stopping distance.** The sim's vehicle stops instantly; the Gazebo vehicle needs v²/(2a), 7.7 m at 20 km/h and 2 m/s².
   - In committed mode, a new plan that changes gear closer than that is replaced by a search from the next committed primitive's end node.
   - Otherwise the vehicle overshoots the cusp, sometimes onto lethal cells.
   - Is this rule acceptable, or should the planner know about stopping distance?
4. **Steering response.** The plugin's `steer_p_gain` defaults to 1.0. The xacro never set it, so the steering angle follows the command with about a 1 s time constant, inside the joints' 1 rad/s limit.
   - What does the real MRZR's steering do?
   - A new xacro arg (`steer_p_gain`, default 1.0, unchanged) lets the team change it.
5. **Lattice turns at full lock.** At 20 km/h with model 1b, the tightest lattice turns (R = 5.99 m) need full steering lock on the Gazebo vehicle. With WheelSlip they need slightly more, which leaves no steering to correct errors (`context/gazebo-notes.md` §5 predicted this).
   - The controller slows to sqrt(a_lat_max / κ) ahead of tight arcs (a_lat_max = 2.5 m/s²).
   - Should the lattice be built at a larger radius than the vehicle's limit instead?
6. **PRMM on the no-rocks world.** The only PRMM is computed from the rocky terrain. On `terrain_0100_norocks` the planner therefore still avoids rocks that are not there. Is a no-rocks PRMM wanted?
7. **WheelSlip.**
   - The longitudinal compliance uses the lateral value; there is no longitudinal stiffness.
   - C_α is the planner's passenger-car placeholder, scaled to the Gazebo vehicle's F_z.
   - At low wheel speed the plugin makes the tire stiff (the slip is proportional to spin speed).
8. **DART friction pyramid.** Without slip, the sliding plateau was 3 % above μ g; DART limits the two friction directions separately.
9. **Local map not in the rosbags.** The local map is 4.1 MB per tick (281 × 281 cells × 13 float32 layers), about 2 GB per run. The bags therefore leave it out; it can be regenerated from the pose and the PRMM.
10. **`ssp` test `test_deterministic`** fails on a wall-clock field (stage 0). Should the test exclude `plan_over_drive_ratio_max`?
