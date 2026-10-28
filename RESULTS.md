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

## Changes to vendored code

Each item is meant to be ported back.

### `vendor/basic-simulation-planner` (ssp)

(filled in as stages complete)

### `vendor/ros2_simulation` (teammate's package)

(filled in as stages complete)

## Open questions

(filled in as stages complete)
