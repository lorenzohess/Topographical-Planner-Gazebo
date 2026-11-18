# Results: PRMM state-lattice planner in the loop with Gazebo

> Status: this file is the report of a cloud agent of 2026-10-28. On 2026-11-18, it moved from the root of the repository to `docs/history/`. Only the paths of its links changed. Its runs do not use the current defaults. The current documentation is in `docs/`.

Status: all five stages done (overnight, 2026-10-28). Gazebo ran headless in the cloud container, so the bicycle-model stand-in was used only to test the controller (stage 3), as the brief asks.

**Summary**

- **The lock-stepped loop runs end to end:** Gazebo Harmonic (paused) → ground-truth odometry → stepper → perception stub → planner (vendored `ssp`, imported, not copied) → pure pursuit → `/cmd_vel` → Gazebo, 50 physics steps per tick. Planning time never costs sim time.
- **Without rocks, 6 of 6 runs reach the goal** (μ 0.7, 0.5, 0.3 × SW→NE, NW→SE).
  - Driven lengths are within 0.22 m of the basic sim's on the same settings.
  - Tracking error max 0.12–0.27 m, RMS 0.04–0.08 m.
  - Planning 17–39 ms per replan on average, every tick; the longest single search took 1.0 s.
- **With rocks, 6 of 6 runs stop on rocks** after 6–46 m. All stops are logged; the planner was not tuned around them.
  - SW→NE: a 0.38–0.45 m spike under a wheel, where the PRMM's worst ρ is 3.39 (the suspected heightmap artifact).
  - NW→SE: the front wheel, 2 m ahead in a turn, runs onto a 0.69 m rock that the PRMM marks lethal. ρ at the rear-axle reference point, the only point the planner checks, is 3.39.
- **Search start:** the end node of the primitive the vehicle is on (`committed`). Snapped starts flicker between forward and back-up-first plans: 104 gear changes in 66 m in Gazebo.
- **Changes beyond the brief:**
  - The Gazebo runs use `steer_p_gain = 10`. With the plugin's default of 1 (about 1 s steering lag) the vehicle cannot follow the lattice's full-lock arcs at 20 km/h (stage 3).
  - The controller tracks min(v_plan, v_target) and slows for tight arcs.
  - The planner does not accept a gear change inside the stopping distance.
  - Each is listed under Open questions.
- **Follow-up (rock spikes, where ρ is read; details in "Follow-up" below):**
  - **Rock survey:** 965 straight drives at 20 km/h on lines the PRMM rates passable at every pose. **32 % of them stopped** on a rock spike.
  - Targets rated passable stopped the vehicle in 5 % of wheel drives. None did below 0.2 m; 11–21 % did at 0.32–0.50 m.
  - The PRMM's rating did not predict which ones: 3 % at every ρ band.
  - Most stops were on taller spikes on the same lines (median 0.45 m), under the cabin floor or a front tyre.
  - **ρ describes the vehicle centred on the cell** (mid-wheelbase), as suspected.
  - **The PRMM's heading index looks like yaw (0 along +x, counter-clockwise), not the brief's 90° − yaw.** The two agree only at 45° and 135°, the scenarios' start headings. Open question 14.
  - **ρ can now be read at the leading edge** (front driving forward, rear in reverse; the loop's new default). The rear-axle runs above are unchanged.
- **Vendored code:** `ssp` has 3 small changes, plus an option for where ρ is read (off by default); the MRZR xacro gains ground-truth odometry, WheelSlip, tire friction and a `steer_p_gain` arg. Defaults are unchanged except that ground-truth odometry is on. See "Changes to vendored code".

## How to run

A step-by-step guide for running this on your own machine (Ubuntu 24.04, or a distrobox on any Linux; disk needs; the Gazebo window) is in [`README.md`](../../README.md). In short:

```bash
# once: ROS 2 Jazzy + Gazebo Harmonic on Ubuntu 24.04, with python3 = 3.12
sudo apt install ros-jazzy-ros-base ros-jazzy-ros-gz ros-jazzy-xacro ros-jazzy-robot-state-publisher \
    ros-jazzy-rosbag2-storage-mcap python3-colcon-common-extensions python3-scipy python3-matplotlib python3-rtree
source /opt/ros/jazzy/setup.bash
colcon build --symlink-install --base-paths src vendor/ros2_simulation/src
source install/setup.bash
src/lattice_loop_gz/scripts/make_worlds.sh        # worlds/terrain_0100{,_norocks}_mu{07,05,03} (gitignored, ~430 MB)

# one lock-stepped Gazebo run -> results/runs/NAME/ (metrics.json, run.png, bag/, gzlog/); gui:=true opens Gazebo
src/lattice_loop_gz/scripts/run_loop.sh swne_rocks_mu07 terrain_0100_sw_ne 0.7 true
src/lattice_loop_gz/scripts/run_all.sh lead       # the 12 stage 4 runs with rho at the leading edge, ~25 min
src/lattice_loop_gz/scripts/run_all.sh rear       # the first set: rho at the rear axle, plus 2 comparisons
python3 results/make_report.py > results/tables.md

# the same loop on the bicycle stand-in, and the planner core with a scripted pose
ros2 launch lattice_loop bicycle_loop.launch.py scenario:=terrain_0100_nw_se run_dir:=/tmp/bike
(cd src/lattice_loop && python3 -m lattice_loop.scripted terrain_0100_sw_ne --start-mode committed)

# replay a run
ros2 bag play results/runs/NAME/bag               # /vehicle/state, /planner/path, ... (RViz: fixed frame map)
GZ_SIM_RESOURCE_PATH=$PWD/worlds/terrain_0100_mu07 gz sim --playback results/runs/NAME/gzlog
```

- The bags use `lattice_loop_msgs` for the speed cap, status and controller debug, so source this workspace before `ros2 bag play`.
- The Gazebo log needs its world folder on `GZ_SIM_RESOURCE_PATH`, for `heightmap.png` and `terrain.obj` (rebuild them with `make_worlds.sh`). The world name is in `results/runs/NAME/summary.json`.
- The loop reads the PRMM from `vendor/prmm` and `ssp`'s lattice cache. The Nav2 generator is only needed on a cache miss: set `NAV2_DIR` to a navigation2 checkout.

Packages (`src/`):

| Package | Knows Gazebo? | Contents |
|---|---|---|
| `lattice_loop_msgs` | no | `LocalMap`, `SpeedCap`, `PlannerStatus`, `ControllerDebug` |
| `lattice_loop` | no | perception stub, planner node (ssp), controller, bicycle stand-in, run monitor, analysis, scripted test |
| `lattice_loop_gz` | yes | world builder, Gazebo + spawn + bridge launch, lock-step stepper, slide test, rock survey, run scripts |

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

![slide test](../../results/stage1_slide/slide_test.png)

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
  - v_plan = max(v_measured, v_target). A measured speed up to v_target + 0.1 m/s counts as v_target (open question 2); above that it is rounded up to 0.05 m/s.
  - Before each search, `CostField.set_speed(v_plan)`, a new `ssp` method, re-prepares the bins: model 1b's radius and v² for the slide/rollover check.
  - Stretch, implemented: if no plan exists, v_target is lowered in 5 km/h steps down to 5 km/h. The cap sent is that plan's v_plan, or the lowest target when none is found. There is no retry after a search ran out of its time or expansion budget.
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
| NW→SE μ 0.3, **window 10 m**, steering gain 10 | no_progress (cycles near a pocket) | 131.30 | 32.1 / 17 | 0.853 / 0.106 | 2.142 | 2.50 | — |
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
  - The planner now refuses a gear change closer than v²/(2·2 m/s²) + 0.3 m. Instead it commits the next primitive of the current plan and searches again from its end, as long as that end is within 3.5 m of the vehicle (open question 3).
  - The 3.5 m limit matters: the stub's crop is centred on the vehicle with a 4 m margin around the 20 m window. In an earlier version, a start 7.5 m ahead put the goal inside the window but outside the crop. That search could end only at the goal, so it ran into `ssp`'s 60 s time cap; the speed-lowering retries then repeated it, and the run stalled.
  - The retries now stop after a `time_cap` or `expansion_cap`. They are for "no plan exists", not "out of search budget".
  - **Limitation: small windows.** With a 10 m window (5 m ahead of the start) at μ 0.3, pockets come into view closer than the vehicle can stop. The vehicle cycles: forward into a pocket, back out, forward again. The basic sim, whose vehicle stops instantly, reaches the goal with 41 m of reverse.
    - An earlier version of the rule (no 3.5 m limit) made it worse: 297 m driven, 51 gear changes.
    - The run monitor ends such runs as `no_progress` (not 1 m closer to the goal in 40 s), the counterpart of the sim's `loop`.
  - With the brief's 20 m window none of the Gazebo runs reversed, and the basic sim never reverses on these scenarios. The window did not need shrinking: searches took 17–39 ms on average.

## Stage 4: the full loop, lock-stepped with Gazebo

```
Gazebo (paused) --/ground_truth/odom--> gz_stepper --/vehicle/state--> perception_stub --/perception/local_map--> planner
      ^                                     |  (ControlWorld multi_step 50)                                         |
      |                                     +<-- /controller/ack <-- controller <-- /planner/path, /planner/speed_cap
      +---------------------------------------- /cmd_vel (bridge) <-----+
```

- Gazebo stays paused. Only `gz_stepper` and the bridge (`vehicle_world.launch.py`) know about Gazebo.
- Each tick (50 ms of sim time):
  1. The stepper publishes the true state stamped t.
  2. The perception stub, the planner and the controller each run once, on stamps.
  3. The controller acks.
  4. The stepper sleeps 5 ms of wall time so the bridge forwards `/cmd_vel`.
  5. It calls `/world/<name>/control` (bridged `ros_gz_interfaces/srv/ControlWorld`, `multi_step = 50`, `pause = true`).
  6. It waits for the ground-truth sample stamped t + 50 ms.
- Before the first tick, the vehicle settles for 2 s with no command. The stepper does not step until the model exists, so the 100 Hz samples land on multiples of 10 ms.
- Same-stamp messages are matched in each node, and every loop topic is reliable and transient-local. A node that starts late (the planner needs about 3 s for the heuristic) still gets the current tick.
- Wall time: about 190 ms per tick (Gazebo 100 ms for 50 physics steps, nodes 80–100 ms). A 25 s run takes about 2 min.
- Runs: `src/lattice_loop_gz/scripts/run_loop.sh NAME SCENARIO MU ROCKS [launch args]` for one run; `run_all.sh` for all 14, in order.
- Settings:
  - Planner: the brief's (heading map, reverse, 20 m window, model 1b, dynamic check), committed start.
  - Controller: lookahead 1.5 m + 0.25 s·v, a_lat_max 2.5 m/s².
  - Vehicle: WheelSlip on, `steer_p_gain` 10.
  - μ as listed, the same value in Gazebo and the planner.

Results are tabulated in stage 5. In short:

- **No rocks: all six runs reach the goal** (μ 0.7, 0.5, 0.3 × both scenarios).
  - Driven lengths match the basic sim's to within 0.22 m.
  - Tracking error max 0.12–0.27 m, RMS 0.04–0.08 m.
  - Planning: mean 17–39 ms per replan, 20 Hz, every tick. The longest single search was 1.0 s (NW→SE μ 0.3, near the goal); planning time never costs sim time.
  - Sim time to goal 24.4–27.4 s. At a constant 20 km/h the basic sim needs 21.5–23.5 s; the loop adds the start from rest and the curvature speed limit.
  - Lowest ρ along the driven path: ≥ 1.07 in four runs. Two runs cut briefly below 1: NW→SE μ 0.7 (0.94, for 0.1 m) and SW→NE μ 0.3 (0.49, for 0.1 m, at (11.9, 18.6)).
- **With rocks: all six runs stop on rocks**, the case the brief anticipated:
  - SW→NE after 6–7 m (μ 0.7, 0.5); NW→SE after about 14 m (all μ).
  - SW→NE at μ 0.3 takes another route (the lattice's turns are wider at that friction) and stops after 46 m.
  - Each stop is logged: position, ρ at the heading and worst, the heightmap around it (`stop_0.npz`, `stop_0.png`).
  - A diagnostic (`results/stop_diagnostics.py` → `impact.png`, `impact.json`) finds the first impact (an uncommanded speed drop) and puts the wheel footprint over the rock heights and the PRMM.
  - **SW→NE (μ 0.7, 0.5):** a 0.38–0.45 m rock spike under a right-hand wheel, on cells whose worst ρ is **3.39** at all four wheels. The PRMM rates a rock taller than the tire radius (0.32 m) as passable: the teammate's "thin spikes" finding, i.e. the suspected heightmap artifact.
  - **NW→SE (all μ):** the rear-axle path, the planner's reference, stays on ρ = 3.39. In a turn the **front-right wheel, 2 m ahead, runs onto a 0.69 m rock** where worst ρ is 0.53–0.90 (lethal). The planner checks ρ only along the rear-axle path; which vehicle point ρ describes is open question 11.
  - **SW→NE μ 0.3:** after tracking error up to 1.05 m in a turn, the rear-left wheel hits a 1.07 m rock where worst ρ is 0.43.
  - The planner was not changed around these stops.
- **Friction:**
  - At μ 0.3 the lattice adds the dynamic radius at design μ 0.3 (10.5 m), and the slide check removes the tighter turns, so routes change.
  - SW→NE: 130.6 m against the basic sim's 130.4 m.
  - Downhill on SW→NE μ 0.3 the vehicle overshot to 6.1 m/s. v_plan followed, no lattice turn passed the slide check at that speed, and the planner found no plan for 3 ticks. The lowered cap (5 km/h) slowed the vehicle and planning resumed: the stretch goal at work.
  - The same run has a short yaw slide (yaw rate 0.85 rad/s on a 0.097 1/m path, roll −6°) that the controller recovered from. v·r overstates a_lat there (3.95 m/s² peak against μ g = 2.94).
- **Comparisons** (SW→NE, no rocks, μ 0.7):
  - **Steering gain 1** (the plugin default; see stage 3): `no_progress` after 197 m. 57 m in reverse, 21 gear changes, tracking error max 4.0 m / RMS 0.87 m, and it crosses lethal cells (ρ 0.07).
  - **Snapped starts:** `no_progress` after 66 m, with **104 gear changes** and 35 m in reverse: plans flicker between forward and back-up-first from one tick to the next. This confirms the scripted test's finding, so all other runs use committed starts.

## Stage 5: results

Per run, in `results/runs/<run>/`:
- `run.png`: driven path and plans (every 5th tick) over worst ρ, with tracking error, speed / v_plan / v_target / v_cmd, lateral acceleration and planning time over time.
- `metrics.json` and `summary.json`.
- `run.npz`: every tick, and every published path.
- `bag/`: rosbag, mcap, Git LFS.
- `gzlog/state.tlog`: Gazebo state log at 50 Hz, Git LFS.
- For stops: `stop_0.*`, `impact.*`.

Definitions are in `src/lattice_loop/lattice_loop/analyze.py`:
- **Tracking error:** distance from the true rear-axle position to the path published at the previous tick, i.e. the path the controller followed during that step.
- **Lowest ρ:** heading-aware ρ (linear in ψ) along the driven path every 0.1 m, at the heading the vehicle faced.
- **Peak a_lat:** max |v·r| of the true twist. It includes impacts and slides.
- **Planning time:** the wall time of a tick's searches.
- **Sim time to goal:** from the first tick to `goal_reached`.

![paths](../../results/paths_overview.png)

`results/paths_overview.png`: Gazebo driven paths (solid: no rocks; dotted: rocks; × = stop) against the basic sim's (dashed) at a 20 m window.

### Loop runs (Gazebo, lock-stepped)

| Run | Scenario | Rocks | μ | Outcome | Driven [m] | Track. err max / RMS [m] | Min ρ at heading | Peak a_lat [m/s²] | Plan time mean / p95 / max [s] | Sim time to goal [s] | Reverse [m] | Wall [s] |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| [nwse_norocks_mu03](../../results/runs/nwse_norocks_mu03/run.png) | NW→SE | no | 0.3 | **goal** | 120.87 | 0.27 / 0.081 | 1.624 | 3.57 | 0.0244 / 0.0565 / 1.0263 | 24.35 | 0.0 | 98 |
| [nwse_norocks_mu05](../../results/runs/nwse_norocks_mu05/run.png) | NW→SE | no | 0.5 | **goal** | 120.18 | 0.137 / 0.045 | 1.373 | 2.68 | 0.0166 / 0.0389 / 0.0787 | 26.6 | 0.0 | 105 |
| [nwse_norocks_mu07](../../results/runs/nwse_norocks_mu07/run.png) | NW→SE | no | 0.7 | **goal** | 120.28 | 0.149 / 0.049 | 0.942 | 2.79 | 0.0166 / 0.04 / 0.0683 | 27.0 | 0.0 | 103 |
| [nwse_rocks_mu03](../../results/runs/nwse_rocks_mu03/run.png) | NW→SE | yes | 0.3 | **stuck** | 13.88 | 0.314 / 0.242 | 2.201 | 2.21 | 0.0084 / 0.0137 / 0.024 | — | 0.0 | 61 |
| [nwse_rocks_mu05](../../results/runs/nwse_rocks_mu05/run.png) | NW→SE | yes | 0.5 | **stuck** | 14.26 | 0.289 / 0.245 | 2.201 | 1.47 | 0.0136 / 0.0213 / 0.029 | — | 0.0 | 68 |
| [nwse_rocks_mu07](../../results/runs/nwse_rocks_mu07/run.png) | NW→SE | yes | 0.7 | **stuck** | 14.27 | 0.289 / 0.245 | 2.201 | 1.34 | 0.0117 / 0.0181 / 0.0297 | — | 0.0 | 64 |
| [swne_norocks_mu03](../../results/runs/swne_norocks_mu03/run.png) | SW→NE | no | 0.3 | **goal** | 130.55 | 0.191 / 0.063 | 0.491 | 3.95 | 0.0206 / 0.07 / 0.1835 | 27.35 | 0.0 | 103 |
| [swne_norocks_mu05](../../results/runs/swne_norocks_mu05/run.png) | SW→NE | no | 0.5 | **goal** | 119.64 | 0.119 / 0.041 | 1.659 | 2.68 | 0.0392 / 0.2236 / 0.4149 | 25.55 | 0.0 | 108 |
| [swne_norocks_mu07](../../results/runs/swne_norocks_mu07/run.png) | SW→NE | no | 0.7 | **goal** | 119.4 | 0.146 / 0.048 | 1.069 | 2.72 | 0.0187 / 0.0675 / 0.1882 | 25.7 | 0.0 | 98 |
| [swne_norocks_mu07_snapped](../../results/runs/swne_norocks_mu07_snapped/run.png) | SW→NE | no | 0.7 | **no_progress** | 66.06 | 0.241 / 0.066 | 0.102 | 1.85 | 0.0205 / 0.0405 / 0.0742 | — | 35.39 | 160 |
| [swne_norocks_mu07_steergain1](../../results/runs/swne_norocks_mu07_steergain1/run.png) | SW→NE | no | 0.7 | **no_progress** | 197.49 | 4.007 / 0.866 | 0.065 | 3.67 | 0.0214 / 0.0584 / 0.2174 | — | 56.75 | 374 |
| [swne_rocks_mu03](../../results/runs/swne_rocks_mu03/run.png) | SW→NE | yes | 0.3 | **stuck** | 45.7 | 1.054 / 0.228 | 0.159 | 6.03 | 0.02 / 0.087 / 0.6317 | — | 0.0 | 100 |
| [swne_rocks_mu05](../../results/runs/swne_rocks_mu05/run.png) | SW→NE | yes | 0.5 | **stuck** | 6.83 | 0.801 / 0.602 | 3.023 | 2.25 | 0.0127 / 0.0195 / 0.0257 | — | 0.0 | 63 |
| [swne_rocks_mu07](../../results/runs/swne_rocks_mu07/run.png) | SW→NE | yes | 0.7 | **stuck** | 6.27 | 0.476 / 0.379 | 2.879 | 1.37 | 0.0178 / 0.027 / 0.0373 | — | 0.0 | 54 |

### Stops logged

| Run | Kind | t [s] | x, y [m] | ψ [deg] | ρ at heading | ρ worst | Heightmap range [m] | Files |
|---|---|---|---|---|---|---|---|---|
| nwse_rocks_mu03 | stuck | 15.95 | 14.882, 75.613 | 146.4 | 3.39 | 3.39 | 0.046 … 1.232 | [npz](../../results/runs/nwse_rocks_mu03/stop_0.npz), [png](../../results/runs/nwse_rocks_mu03/stop_0.png) |
| nwse_rocks_mu05 | stuck | 16.0 | 15.201, 75.296 | 149.0 | 3.39 | 3.39 | 0.046 … 1.232 | [npz](../../results/runs/nwse_rocks_mu05/stop_0.npz), [png](../../results/runs/nwse_rocks_mu05/stop_0.png) |
| nwse_rocks_mu07 | stuck | 16.0 | 15.203, 75.294 | 149.0 | 3.39 | 3.39 | 0.046 … 1.232 | [npz](../../results/runs/nwse_rocks_mu07/stop_0.npz), [png](../../results/runs/nwse_rocks_mu07/stop_0.png) |
| swne_norocks_mu07_snapped | no_progress | 45.8 | 15.366, 9.015 | 56.1 | 3.39 | 3.39 | 0.15 … 0.357 | [npz](../../results/runs/swne_norocks_mu07_snapped/stop_0.npz), [png](../../results/runs/swne_norocks_mu07_snapped/stop_0.png) |
| swne_norocks_mu07_steergain1 | no_progress | 114.2 | 87.233, 80.499 | 335.0 | 3.39 | 3.39 | 0.012 … 0.18 | [npz](../../results/runs/swne_norocks_mu07_steergain1/stop_0.npz), [png](../../results/runs/swne_norocks_mu07_steergain1/stop_0.png) |
| swne_rocks_mu03 | stuck | 24.25 | 23.297, 44.397 | 26.7 | 3.39 | 0.562 | 0.074 … 0.732 | [npz](../../results/runs/swne_rocks_mu03/stop_0.npz), [png](../../results/runs/swne_rocks_mu03/stop_0.png) |
| swne_rocks_mu05 | stuck | 16.95 | 14.193, 9.401 | 83.7 | 3.39 | 3.39 | 0.15 … 1.211 | [npz](../../results/runs/swne_rocks_mu05/stop_0.npz), [png](../../results/runs/swne_rocks_mu05/stop_0.png) |
| swne_rocks_mu07 | stuck | 14.9 | 14.198, 9.06 | 72.2 | 3.39 | 3.39 | 0.15 … 1.211 | [npz](../../results/runs/swne_rocks_mu07/stop_0.npz), [png](../../results/runs/swne_rocks_mu07/stop_0.png) |

### Basic sim (`python -m ssp run`, same settings)

| Scenario | μ | Window [m] | Outcome | Length [m] | Replans | Plan time mean / p95 / max [s] | Min ρ (true) | Max a_lat [m/s²] | Reverse [m] | Time at 20 km/h [s] |
|---|---|---|---|---|---|---|---|---|---|---|
| NW→SE | 0.3 | 10 | goal | 152.288 | 34 | 0.006 / 0.024 / 0.043 | 1.5249 | 2.937 | 41.103 | 27.41 |
| NW→SE | 0.3 | 20 | goal | 120.762 | 28 | 0.006 / 0.011 / 0.055 | 1.6408 | 2.937 | 0.0 | 21.74 |
| NW→SE | 0.5 | 10 | goal | 121.625 | 47 | 0.012 / 0.035 / 0.048 | 1.5461 | 4.858 | 0.0 | 21.89 |
| NW→SE | 0.5 | 20 | goal | 120.397 | 45 | 0.011 / 0.025 / 0.039 | 1.5659 | 4.858 | 0.0 | 21.67 |
| NW→SE | 0.7 | 10 | goal | 119.727 | 47 | 0.005 / 0.01 / 0.027 | 1.5447 | 5.113 | 0.0 | 21.55 |
| NW→SE | 0.7 | 20 | goal | 120.327 | 49 | 0.015 / 0.045 / 0.053 | 1.6618 | 5.06 | 0.0 | 21.66 |
| SW→NE | 0.3 | 10 | goal | 130.417 | 29 | 0.004 / 0.008 / 0.008 | 1.6806 | 2.915 | 0.0 | 23.48 |
| SW→NE | 0.3 | 20 | goal | 130.417 | 29 | 0.004 / 0.008 / 0.008 | 1.6806 | 2.915 | 0.0 | 23.48 |
| SW→NE | 0.5 | 10 | goal | 128.219 | 46 | 0.025 / 0.135 / 0.238 | 1.6971 | 4.858 | 5.011 | 23.08 |
| SW→NE | 0.5 | 20 | goal | 119.628 | 43 | 0.026 / 0.155 / 0.234 | 1.6971 | 4.858 | 0.0 | 21.53 |
| SW→NE | 0.7 | 10 | goal | 119.018 | 46 | 0.012 / 0.048 / 0.174 | 1.7236 | 5.113 | 0.0 | 21.42 |
| SW→NE | 0.7 | 20 | goal | 119.42 | 45 | 0.011 / 0.047 / 0.092 | 1.6971 | 5.113 | 0.0 | 21.5 |

The basic sim's 10 m-window runs are in `results/basic_sim/` (`run_basic_sim.sh`). All 12 reach the goal; NW→SE μ 0.3 at 10 m reverses 41 m.

## Follow-up: rock spikes rated passable, and where ρ is read

Asked after stage 5:
- How many rock spikes that the PRMM rates passable actually stop the vehicle?
- Read ρ at the part of the vehicle that hits first: the front driving forward, the rear in reverse.

### What a PRMM cell describes (`results/prmm_heading/`)

`footprint.py` plots both PRMM channels around isolated rock spikes at every data heading (`footprint.png`, `footprint.json`).

![PRMM footprint](../../results/prmm_heading/footprint.png)

- **ρ_lg is low along one axis, ρ_lr across it.**
  - ρ_lg is low over about ±1.1 m along one axis and only about ±0.25 m (the spike itself) across it.
  - ρ_lr is the reverse: about ±0.9–1.15 m across, the spike's width along.
  - Both low regions are centred on the spike.
- **The spans are the wheelbase and the track.**
  - R_v_lg / R_v_lr = 2.76, close to (L / t_b)² = 2.90.
  - (L/2)² / (2 R_v_lg) and (t_b/2)² / (2 R_v_lr) both give a clearance of 0.34–0.35 m.
  - So ρ_lg is the terrain's curvature over the wheelbase along the vehicle; ρ_lr is over the track, across it.
- **ρ_lg's long axis turns counter-clockwise from +x.** At data heading h = 0, 30, 60, 90, 150° it lies at 179°, 28°, 62°, 91°, 148° from +x. Both spikes agree.
- **The whole map agrees.**
  - Take the terrain's bending over ±L/2, |z − (z(+d·u) + z(−d·u)) / 2|, along a direction u every 15°.
  - At every data heading h, ρ_lg's rank correlation with it is strongest exactly along h from +x: r ≈ −0.32 at all five headings.
  - Along the brief's 90° − h it is weaker: r = −0.24 to −0.27.

What follows:

1. **ρ at a cell rates the vehicle with its mid-wheelbase on that cell**, as suspected. The low region is symmetric about the spike; with a rear-axle reference it would lie wholly on one side.
2. **The PRMM's heading index is the vehicle's yaw** (h = 0 along +x, counter-clockwise).
   - The brief and `ssp` use ψ = 90° − yaw (0 along +y, clockwise). `ssp`'s own `plan.md` lists the direction as open (Q3).
   - The two agree at yaw 45° and 135°, which are exactly both scenarios' start headings. Along the axes they are 90° apart.
   - Read the brief's way, the angle between ρ_lg's span and the vehicle would be 90°, 30°, 30°, 90°, 30° at the five headings, which no fixed footprint can do.
   - New `ssp` option `costfield.prmm_heading = "ccw_from_x"` reads it as yaw (launch arg `prmm_heading:=ccw_from_x`). The default is unchanged.
   - Open question 14.
3. **ρ_lg only senses the centre line.** A spike under a wheel track (0.6 m off the centre line) shows up only in ρ_lr, and weakly: about 1.6–2.0 with a 0.49 m spike under one wheel track, against ρ_lg 0.4 with it under the centre. Open question 15.
4. **3.39, seen at most stops so far, is the ceiling.** It is R_ceiling / R_v_lg = 5.0 / 1.475, i.e. the PRMM measured no curvature there at all.

### Rock survey: which spikes rated passable stop the vehicle (`results/rock_survey/`)

**Method** (`lattice_loop_gz.rock_cases`, `rock_survey`, `results/rock_survey/report.py`):
- **Spikes:** connected cells of the rock layer (`heightmap` − `heightmap_base`) more than 5 cm high: 2172 of them. 531 are rated passable at every heading: worst ρ at the peak ≥ 1.
- **Drives:** spikes come in clusters, so few can be driven over alone. Each test is therefore a straight drive at 20 km/h (5.56 m/s), starting 8 m before the target.
  - The drive line is rated ρ ≥ 1 at the drive's heading at every point, from 8.4 m before the target to 3.4 m past it. Every pose of the drive is rated passable, whichever vehicle point ρ refers to.
  - The target passes under the left wheels, the right wheels, or the centre line (under the 0.30 m cabin floor).
  - Of 12 headings, each case uses the one with the lowest other spikes before the target.
  - 965 drives; no such line exists for 628 spike/alignment pairs.
- **Gazebo:** headless, lock-stepped through gz-transport. The loop's vehicle (WheelSlip, `steer_p_gain` 10, ground μ 0.7) is respawned for every drive, with a heading and lateral P controller.
- **Outcomes:**
  - passed: rear axle 1.2 m past the target.
  - stopped: below 0.2 m/s for 1.5 s.
  - flipped: roll or pitch over 50°.
  - timeout: 15 s.
- **Attribution:** a stop goes to the tallest spike under a tyre (0.35 m around each wheel centre) or under the cabin floor (0.36–1.64 m ahead of the rear axle, ±0.70 m) where the vehicle stopped. "Target" if that is the target, "other spike" if a taller one, "terrain" if none.

**Results** (917 valid drives; 48 were spawned onto something):

- **294 of 917 drives (32 %) stopped, although every pose of every drive is rated passable.**
  - 39 stopped on the target, 250 on a taller spike on the same line, 5 with no spike under the vehicle.
  - 7 of the stops flipped.
- **Of 368 targets driven over by a wheel, 17 (5 %) stopped the vehicle.** By target height:

  | Target height | Under a wheel: stopped by the target | Under the centre line: stopped by the target |
  |---|---|---|
  | 0.05–0.20 m | 0 of 256 | 1 of 116 |
  | 0.20–0.32 m | 1 of 231 | 6 of 97 (6 %) |
  | 0.32–0.50 m | 16 of 141 (11 %) | 12 of 57 (21 %) |
  | ≥ 0.50 m | 2 of 13 (15 %) | 1 of 6 |

  - Spikes up to 0.2 m never stop it.
  - Stops start where the spike is taller than the tyre radius (0.32 m) or the floor clearance (0.30 m), and only in some drives.
- **The PRMM's rating does not predict which targets stop it.** Wheel drives stop on the target 3 % of the time at worst ρ 1–1.5, 1.5–3 and ≥ 3 alike.
- **202 distinct spikes stopped a drive**, 0.12–0.93 m tall, median 0.45 m. 47 of them are rated passable at every heading, 35 at worst ρ ≥ 1.5.
- **Where the stopping spike was:** under a front tyre 101, under a rear tyre 18, under the cabin floor 170.
- **The PRMM sees most stopping spikes, but too late.**
  - With the vehicle centred on the stopping spike, at the drive heading, ρ < 1 for 56–63 % of them, whichever heading convention is used.
  - At the pose where the vehicle actually stopped, ρ is ≥ 1 for 88 % of stops and 3.39 (the ceiling) for over half.
  - The tyre meets the spike before the spike is inside the wheelbase the PRMM rates: about 1.3 m ahead of mid-wheelbase for the front tyre.
  - This supports reading ρ at the leading edge.

![survey](../../results/rock_survey/survey.png)

**Heading convention against the survey.** For each convention, ρ is read along every drive line with the vehicle centred on the line:

| PRMM heading index | Lines with min ρ < 1: stopped | Lines with min ρ ≥ 1.5: stopped |
|---|---|---|
| h = 90° − yaw (the brief; lines chosen with it) | — (none below 1) | 27 % of 662 |
| h = yaw | 56 % of 177 | 23 % of 627 |
| h = yaw + 90° | 49 % of 363 | 16 % of 395 |

- Both alternatives separate stopping lines better than the brief's convention.
- The rotated reading (yaw + 90°) separates them best. That is not evidence for it: it lays ρ_lg's ±1.1 m span across the vehicle, where the wheel tracks are, which is what the centre-line footprint misses (point 3 above).
- Full table: `results/rock_survey/summary.md`.

### ρ at the leading edge

**What changed:**
- **Planner:** `rho_point:=leading`, the loop's new default.
  - Forward primitives are checked 2.36 m (L + r, the front of `ssp`'s footprint) ahead of the rear axle; reverse primitives 0.32 m (r) behind it.
  - Both points are 1.34 m from mid-wheelbase, the PRMM's reference, so the check is symmetric in the two gears.
  - Costs and curvature checks stay the rear-axle path's.
  - The `ssp` change is listed under "Changes to vendored code" (item 3).
- **Crop margin:** the perception stub's margin is now 10 m (`crop_margin_m`; it was 4 m). A committed start can lie 3.7 m ahead and a primitive can end 3.7 m beyond the window, and the leading point adds 2.36 m.
- **Metrics:** the run tables report min ρ along both the rear-axle path and the leading-edge path.
- **Driving the rear-axle set again:** `run_all.sh rear` (4 m margin) reproduces stage 4.

**Basic sim** (`results/basic_sim/*_lead`, `*_yaw`, `*_leadyaw`; `results/prmm_heading/basic_sim_compare.md`):
- All 24 runs reach the goal: 6 cases × {rear axle, leading edge} × {brief, h = yaw}.
- `compare_basic.py` measures each driven path by what lies under it: the rock layer under the tyres and the cabin floor.

  | ρ read at | PRMM heading | Length [m] | Rock > r under a tyre [m of path] | Rock > 0.30 m under the floor [m of path] |
  |---|---|---|---|---|
  | rear axle | brief | 731.0 | 171.2 | 119.3 |
  | leading edge | brief | 736.2 | 159.3 | 109.3 |
  | rear axle | h = yaw | 733.7 | 180.2 | 128.8 |
  | leading edge | h = yaw | 759.2 | 198.6 | 145.8 |

  - About a quarter of every route has a rock taller than the tyre radius under a tyre, whichever way ρ is read.
  - With the brief's heading, reading at the leading edge trims that by 7–8 %.
  - Read as h = yaw it grows: +5–8 % at the rear axle, +25–33 % at the leading edge. Most of that is NW→SE μ 0.3, where the leading-edge run reverses 33 m.
  - The PRMM does not see most of what is under the tyres, so moving the read point or turning the heading changes the route, not the exposure.

**Gazebo:**

Runs `<run>_lead` and `<run>_leadyaw` are in progress; the comparison follows in `results/rho_point_compare.md`.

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
3. Where ρ is read (follow-up; off by default):
   - `config/costfield.toml`: new keys `rho_point_front_m` and `rho_point_rear_m`, both 0.0, which keeps the rear-axle centre.
   - `ssp/lattice.py`:
     - `trace_cells(..., offset_m=0.0)` traces the point `offset_m` ahead of the polyline along its direction. Lengths and curvatures stay those of the polyline.
     - `MotionTable(..., front_m=0.0, rear_m=0.0)`: `bins` are traced `front_m` ahead, for driving forward. The new `rev_bins` holds the same primitives traced `rear_m` ahead, for driving them in reverse. With equal offsets, `rev_bins` is `bins`. New `all_batches()`.
     - `load()` passes the two keys.
   - `ssp/costfield.py`, `prepare()`: iterates `motion.all_batches()`.
   - `ssp/search.py`, `successors()`, and `ssp/server.py`: reverse options use `motion.rev_bins` for the opposite bin.
   - The loop sets them from the vehicle: front = wheelbase + tire radius (2.36 m), rear = tire radius (0.32 m), the ends of `ssp`'s footprint.
4. Which way the PRMM's heading index turns (follow-up; off by default):
   - `config/costfield.toml`: new key `prmm_heading`, default `"cw_from_y"` (ψ = 90° − yaw, as `ssp` was written). `"ccw_from_x"` reads the data at heading index = yaw.
   - `ssp/costfield.py`: `CostField.interp_params()` applies it. Every heading lookup goes through it.
5. New lattice cache files: none. All lattices the loop needs were already in `cache/lattice/`.
6. Not changed, but noted: `tests/test_planner.py::test_deterministic` fails on a wall-clock field (stage 0).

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
11. **Which vehicle point ρ describes.** In stages 4 and 5 the planner read ρ along the rear-axle path, per the brief's frame contract (`base_link` = rear-axle centre).
    - On NW→SE with rocks, the front-right wheel, 2 m ahead in a turn, ran onto a 0.69 m rock where worst ρ is 0.90, while ρ at the rear axle was 3.39.
    - The PRMM footprint (follow-up) shows that ρ rates the vehicle centred on the cell, at mid-wheelbase.
    - The loop now reads it at the leading edge (`rho_point:=leading`): 1.34 m ahead of mid-wheelbase forward, 1.34 m behind it in reverse.
    - Should the check instead be at mid-wheelbase plus the leading edge, or per wheel?
12. **Rock spikes rated passable.** 0.38–0.45 m spikes sit on cells with ρ = 3.39 (SW→NE start), and the MRZR cannot climb them in Gazebo.
    - The survey (follow-up) puts numbers on it: 32 % of drives on lines rated passable throughout stopped, on spikes 0.12–0.93 m tall.
    - Spikes taller than the tyre radius or the floor clearance stop the vehicle in some drives. The PRMM's rating does not tell which.
    - Heightmap artifact, or a PRMM issue (step height and per-wheel clearance are not in ρ)?
13. **Overspeed and the dynamic check at low μ.** At μ 0.3, a downhill overshoot to 6.1 m/s left no lattice turn feasible for 3 ticks. Should the controller hold a margin below v_target, or should the cap stay at v_target and the checks take the measured speed only up to a limit?
14. **PRMM heading convention.** Around isolated spikes, ρ_lg's span (the wheelbase) lies along h degrees counter-clockwise from +x at data heading h. That makes the heading index the vehicle's yaw, not the brief's ψ = 90° − yaw.
    - The planner can read it either way (`prmm_heading:=ccw_from_x`); the default is still the brief's.
    - Can whoever generated the PRMM confirm the convention?
15. **ρ_lg senses only the centre line.** Its low region around a spike is about ±0.25 m wide. A spike under a wheel track shows up only in ρ_lr, and weakly. Should the PRMM sample each wheel track?
