# Brief: PRMM state-lattice planner in the loop with Gazebo

Overnight task for a cloud agent. The human reviews the results tomorrow morning and presents them at a weekly update. This is a proof of concept: it works out the ROS plumbing before the team moves to a custom off-road simulator. Keep the planner, perception stub and controller independent of Gazebo. Only the stepping and the bridge should know about Gazebo.

Read first: `vendor/basic-simulation-planner/README.md` (the planner), `vendor/ros2_simulation/README.md` and `CLAUDE.md` (the vehicle and world), `context/old-ros2-README.md` and `context/gazebo-notes.md` (an earlier attempt at the same loop, and its interface notes; the old package's code is not included).

## The loop

Gazebo (terrain, MRZR, physics) → true pose and twist → perception stub (PRMM and friction around the pose) → planner (path + speed cap) → controller → `/cmd_vel` → Gazebo.

## Decisions already made

- **Stack:** ROS 2 Jazzy and Gazebo Harmonic on Ubuntu 24.04, as in `vendor/ros2_simulation`. New packages go in `src/`.
- **Planner:** import `ssp` and `prmmlib` from `vendor/`. Do not copy the planner core. Keep every current feature: dead-end check, goal-plan following, geometric and dynamic checks.
- **Planner settings:**
  - `map_source = "heading"`
  - `allow_reverse = true`
  - `window_m = 20`
  - `geometric_model = "steady_state"` (model 1b)
  - `dynamic_check = true`
  - all other settings as in `vendor/basic-simulation-planner/config/`
- **If search is too slow, shrink the window first (20 → 10 m), before optimizing code.** With reverse on and the heading map, the planner reaches the goal at 10 m and 20 m windows.
- **Pose and twist:** use ground truth from Gazebo's OdometryPublisher system (`gz-sim-odometry-publisher-system`). Do not use `/odom`: that is wheel odometry, and it over-reads on this terrain (55 m reported vs 38 m driven, per `ros2_simulation/CLAUDE.md`).
- **Lock-step:** Gazebo stays paused.
  - A stepper advances 50 physics steps (50 ms at the world's 1 ms step) through the world's control service with `multi_step`.
  - The service is bridged as `ros_gz_interfaces/srv/ControlWorld`.
  - After each step: perception stub, then planner, then controller. Then step again.
  - Planning time therefore never costs sim time.
- **Replanning:** at every step (20 Hz sim time), from the vehicle's current pose snapped to the nearest lattice node (x, y to 0.1 m, heading to the nearest 22.5° bin).
  - If plans flicker between routes, or the snapped heading makes the vehicle oscillate, start each search from the end node of the primitive the vehicle is on instead.
  - Primitives are 1.8–3.7 m long. Report which start you used.
- **Perception stub ("option A"):**
  - It hands the planner the PRMM and the friction map cropped to the window around the pose. The search stays inside the crop.
  - The heuristic (a cost-to-go computed from the goal over the whole map) and the dead-end check still read the whole map, treated as prior knowledge. This reproduces the basic sim's behaviour.
  - Keep the stub a separate component, so a stricter stub can replace it later.
- **Speed:**
  - The planner reads the measured speed from the twist.
  - It plans at `v_plan = max(v_measured, v_target)`, where `v_target` starts at 20 km/h.
  - It publishes `v_plan` as the controller's speed cap, and the controller never exceeds it.
  - Planning at the measured speed alone would deadlock: at start-up v = 0, so the cap would be 0.
  - Build the lattice once, at `v_target`, as `ssp` does today.
  - At each replan, set the cost field's speed to `v_plan`, so the model 1b radius check and the slide/rollover check use it. Today a cost field's speed is fixed when it is constructed; recomputing these checks is cheap (`CostField.prepare`).
  - One lattice per speed is later work. Above `v_target` the checks reject the lattice's tightest turns, which is the safe direction.
  - **Stretch:** if no plan exists at `v_target`, lower it in steps (e.g. 5 km/h), replan, and send the controller the new cap.
- **Controller:** pure pursuit for steering, PID on true speed. The priority is staying on the path.
  - It publishes `/cmd_vel` as a Twist with `linear.x = v` and `angular.z = v·κ`; the Ackermann plugin turns that into a steering angle.
  - Reverse must work. `nav_msgs/Path` has no gear field, so either infer the gear from path orientation vs direction of travel, or publish it separately.
- **Friction:**
  - One value feeds both Gazebo (`terrain_to_world --friction`) and the planner (`friction.default_mu` and `lattice.design_mu`).
  - Run μ = 0.7 first; if that works, 0.5, then 0.3.
  - Wheels set no μ today. Check how DART combines wheel and ground friction, and make sure the ground value is the one that applies.
- **Slip:**
  - Add Gazebo's WheelSlip system (`gz-sim-wheel-slip-system`) to the four wheels. The dartsim engine supports slip compliance.
  - A possible starting point for `slip_compliance_lateral` is F_z / C_α, about 0.08 with the placeholder C_α in `config/vehicle.toml`. This is unverified; check it against the plugin's definition.
  - Record the values you choose.
- **Worlds:** first `terrain_0100` without rocks, briefly; then with rocks. `vendor/terrain/terrain_0100` is the terrain source for `terrain_to_world --no-rocks`.
  - If the vehicle stops on cells the PRMM rates passable, log the position, ρ and the local heightmap, and move on. The human suspects heightmap artifacts.
  - Do not tune the planner around these stops.
- **Scenarios:**
  - `terrain_0100_sw_ne`: start (9.6, 5.0), heading ψ = 45° (yaw 45°), goal (92.4, 88.1).
  - `terrain_0100_nw_se`.
- **Out of scope:** Project Chrono, Nav2 controllers, spatially varying friction, full parameter sweeps.

## Frames

- Gazebo x, y equal PRMM metres. PRMM cell (row i, col j) is at (0.1 j, 0.1 i).
- PRMM heading ψ = 90° − ROS yaw: ψ = 0 is +y, clockwise.
- `base_link` is the rear-axle centre, the planner's reference point.

## Stages

Commit after each stage. Keep `RESULTS.md` current as you go: what works, what doesn't, the numbers, and the changes you made to vendored code.

0. **Environment** (time-box: 45 min).
   - Check the OS, CPU and RAM.
   - Install ROS 2 Jazzy, `ros-jazzy-ros-gz`, xacro and robot-state-publisher.
   - Build `vendor/ros2_simulation`. Launch it headless, drive it with `/cmd_vel`, and read the pose back.
   - Run `ssp`'s tests in the ROS Python.
   - The Nav2 lattice generator is in https://github.com/ros-navigation/navigation2 (public).
   - **If Gazebo cannot be installed,** do stages 2–3 against a kinematic bicycle-model stand-in that publishes the same topics, and say so at the top of `RESULTS.md`.
1. **Vehicle and world:** ground-truth odometry, friction parameter, WheelSlip.
   - Check on a flat world: at fixed steering, raise the speed until the vehicle slides, and compare the lateral acceleration there with μg.
2. **Planner node and perception stub,** tested with a scripted pose.
3. **Controller,** tested against the bicycle stand-in.
4. **Full loop, lock-stepped:**
   - without rocks, then with rocks
   - μ = 0.7, then 0.5, then 0.3
   - both scenarios
5. **Results:**
   - Per run: a plot of the driven path and the plans over the PRMM, plus tracking error, speed and `v_plan` over time.
   - Metrics table:
     - outcome
     - driven length
     - max and RMS tracking error
     - lowest ρ along the driven path at the driven heading
     - peak lateral acceleration
     - planning time per replan
     - sim time to goal
   - The basic sim's result on the same settings (`python -m ssp run`).
   - A rosbag and a Gazebo state log per run, for replay in the GUI.

## Known mismatches (note, don't fix)

- The Gazebo vehicle is about 1250 kg. The planner's mass, CG height (0.7 m) and cornering stiffness are placeholders from a passenger car.
- Track width 1.2 m is a placeholder on both sides.

## Rules

- Do not assume; list anything unresolved under "Open questions" in `RESULTS.md`.
- If you change vendored code (`ssp`, the teammate's package), list each change in `RESULTS.md` so it can be ported back.
