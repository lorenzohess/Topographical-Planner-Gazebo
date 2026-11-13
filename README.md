# Topographical Planner in Gazebo

The PRMM state-lattice planner (`vendor/basic-simulation-planner`, imported, not copied) in a closed loop with Gazebo Harmonic, on ROS 2 Jazzy. The vehicle is an MRZR: by default a box body on four wheels (`src/lattice_loop_gz/urdf/mrzr_box.urdf.xacro`), or the teammate's detailed model (`vendor/ros2_simulation`).

```
Gazebo (paused) → true pose/twist → stepper → perception stub (PRMM crop) → planner → pure pursuit → /cmd_vel → Gazebo
```

- **Lock-step:** Gazebo runs 50 physics steps (50 ms) per tick, then perception, planning and control run on that state before the next step. Planning time never costs sim time. The stepper steps only once Gazebo's `/cmd_vel` carries the tick's command, so runs with the same settings are identical, however busy the machine.
- **Footprint:** an edge is valid only if every cell under the vehicle's body is non-lethal at the vehicle's heading, at every pose along it, and the whole vehicle stays on the map.
- **Replanning:** the search starts at the end node of the primitive the vehicle is on, and runs again only when that node, or the speed it is checked at, changes.

- **Results, findings and open questions:** [`RESULTS.md`](RESULTS.md). Its runs predate the box vehicle and the footprint check: they used `vehicle:=detailed footprint:=point`.
- **The task:** [`BRIEF.md`](BRIEF.md).
- **How the nodes connect:** [ROS 2 architecture](#ros-2-architecture), below.

## Running it on your machine

### What you need

| | |
|---|---|
| OS | Ubuntu 24.04 (ROS 2 Jazzy's platform): native, a VM, WSL2, or a container (distrobox, Docker; see below) |
| CPU / RAM | 4 cores and 8 GB are enough. Runs are lock-stepped, so a slow machine only makes them take longer. |
| GPU | Only for the Gazebo window; everything else runs headless |
| Disk | About 5 GB, see below |

| Disk use | Size |
|---|---|
| ROS 2 Jazzy base + Gazebo Harmonic (apt) | ~3–4 GB |
| This repo, without the LFS run logs | ~60 MB |
| Run logs (rosbags, Gazebo state logs; Git LFS, optional) | ~230 MB |
| Worlds (`make_worlds.sh`): rocks + no rocks at one μ | ~420 MB (each further μ: ~1 MB, the files are hard-linked) |
| Build | ~50 MB |
| Each new run | 10–15 MB |

### On Arch (or any Linux): distrobox with Ubuntu 24.04

distrobox shares your home directory, display and network with the container, so the Gazebo window works and the repo can live in your normal home.

```bash
distrobox create --name jazzy --image ubuntu:24.04          # add --nvidia on an NVIDIA GPU
distrobox enter jazzy
```

Inside the box, everything below is the same as on Ubuntu.
- `python3` must be the box's Python 3.12. If your shell rc activates conda or pyenv, deactivate it in the box, or rclpy fails to import.
- If the Gazebo window stays black or crashes: on Intel/AMD the box needs Mesa (`sudo apt install -y mesa-utils libgl1-mesa-dri`); on NVIDIA, recreate the box with `--nvidia`. The runs themselves do not need the window.

### Install (Ubuntu 24.04, or inside the box)

```bash
sudo apt update && sudo apt install -y curl gnupg git git-lfs build-essential cmake
sudo curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key -o /usr/share/keyrings/ros-archive-keyring.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] http://packages.ros.org/ros2/ubuntu noble main" \
  | sudo tee /etc/apt/sources.list.d/ros2.list
sudo apt update
sudo apt install -y ros-jazzy-ros-base ros-jazzy-ros-gz ros-jazzy-xacro ros-jazzy-robot-state-publisher \
  ros-jazzy-rosbag2-storage-mcap python3-colcon-common-extensions python3-scipy python3-matplotlib python3-rtree
# optional, to look at bags: sudo apt install -y ros-jazzy-rviz2
```

`ros-jazzy-ros-gz` brings Gazebo Harmonic, including its GUI, from the ROS repository; no separate Gazebo repository is needed.

### Get the code, build, make the worlds

```bash
# without the run logs (saves ~230 MB); fetch one run's logs later with: git lfs pull --include "results/runs/<run>/**"
GIT_LFS_SKIP_SMUDGE=1 git clone -b claude/modest-fermi-g2y7o5 https://github.com/lorenzohess/Topographical-Planner-Gazebo
cd Topographical-Planner-Gazebo

source /opt/ros/jazzy/setup.bash
colcon build --symlink-install --base-paths src vendor/ros2_simulation/src
source install/setup.bash

src/lattice_loop_gz/scripts/make_worlds.sh "" 0.7      # worlds/terrain_0100{,_norocks}_mu07, ~1–2 min
# all three frictions: src/lattice_loop_gz/scripts/make_worlds.sh
```

Every new terminal needs `source /opt/ros/jazzy/setup.bash && source install/setup.bash` (inside the box, in the repo).

### Run

One lock-stepped run, with the Gazebo window:

```bash
src/lattice_loop_gz/scripts/run_loop.sh demo terrain_0100_sw_ne 0.7 false gui:=true
#                                       NAME SCENARIO           MU  ROCKS  [launch args]
```

- It ends on its own (goal, stuck, no path, no progress, flipped, or time limit).
  - SW→NE without rocks reaches the goal after 198 m (9.7 m of it in reverse): 55 s of sim time, about 5 min of wall time headless.
  - With rocks, SW→NE gets stuck on a rock at about (70, 52) m.
- Output goes to `results/runs/demo/`:
  - `run.png`: path and plans over the PRMM, with tracking error, speed and v_plan;
  - `metrics.json` and `summary.json`;
  - `bag/` and `gzlog/`.
- Scenarios: `terrain_0100_sw_ne`, `terrain_0100_nw_se`. μ: 0.7, 0.5 or 0.3 (make those worlds first). Rocks: `true` / `false`.
- Useful launch args:
  - `vehicle:=box|detailed`: the Gazebo vehicle. `box` (the default) is four wheels and one box body whose underside is at wheel-center height, as the PRMM's mobility radii assume (`src/lattice_loop_gz/urdf/mrzr_box.urdf.xacro`). `detailed` is the teammate's MRZR D4 model, body 0.30 m above the ground with a nose overhang; the runs in RESULTS.md used it. Both have the same wheels, suspension, steering, mass and center of mass. The planner's footprint uses the same body.
  - `footprint:=underbody|full|point`: which cells an edge is checked on (`src/lattice_loop/lattice_loop/footprint.py`).
    - `underbody` (the default): every cell under the body, at every pose along the edge, must be non-lethal at the vehicle's heading. For `box` the body is rear axle to front axle, between the tyres.
    - `full`: the body and the four tyres.
    - With either, the whole outline (body and tyres) must also stay on the map, so a tyre cannot hang off the world's edge.
    - `point`: one line of cells, at `rho_point`; the runs in RESULTS.md used it.
    - `footprint_margin_m:=0.1` grows the footprint on every side.
    - If the footprint at a search start already covers lethal cells (after tracking error, say), that search ignores them so the vehicle can drive off. The planner logs it, and `run.npz` counts them per tick (`start_exempt_cells`).
  - `rho_point:=leading|rear_axle` (`footprint:=point` only): where ρ is read. `leading` (the default) is the front of the tyres driving forward and the back in reverse; `rear_axle` is what stage 4 used.
  - `prmm_heading:=cw_from_y|ccw_from_x`: how the PRMM's heading index is read. `cw_from_y` is the brief's ψ = 90° − yaw (the default); `ccw_from_x` is index = yaw (see RESULTS.md, follow-up).
  - `steer_p_gain:=1.0`: the Ackermann plugin's default steering, about 1 s lag.
  - `start_mode:=snapped`: the snapped search start.
  - `reuse_same_start:=false`: search every tick. By default a committed start searches only when its start node (or v_plan) changes; the same start on the same map gives the same plan, so this only saves time.
  - `window_m:=10`, `bag:=false`, `gzlog:=false`.
- To watch the vehicle on the PRMM, top down: start prmmviz (from `../prmm-tools`, no Docker) in another terminal, open http://localhost:8000, and add `prmmviz:=true` to the run:
  ```bash
  src/lattice_loop_gz/scripts/prmmviz.sh
  src/lattice_loop_gz/scripts/run_loop.sh demo terrain_0100_sw_ne 0.7 true gui:=true prmmviz:=true
  ```
  The run streams the vehicle outline (body and wheels, front wheels at the commanded steering angle), the current plan (`plan`) and the driven trail (`driven`) a few times a second; tick "Follow vehicle" and zoom in. The map shows the heading picked in prmmviz's panel, not the vehicle's. The first `prmmviz.sh` makes a venv in `.venv/prmmviz` and needs `sudo apt install python3.12-venv`.
- To watch a run started without `gui:=true`, attach a window from another terminal:
  ```bash
  GZ_PARTITION=loop_demo GZ_SIM_RESOURCE_PATH=$PWD/worlds/terrain_0100_norocks_mu07 \
    gz sim -g --gui-config worlds/terrain_0100_norocks_mu07/gui.config
  ```
  (`loop_<NAME>` is the run's Gazebo partition. Use the `terrain_0100_mu07` folder for rocks.)

All 12 scenario × μ × rocks runs, one after another: `src/lattice_loop_gz/scripts/run_all.sh SET`.

| SET | Settings | Run names |
|---|---|---|
| `footprint` | the current defaults | `<name>_fp` |
| `lead`, `rear`, `rear10`, `leadyaw` | the RESULTS.md sets: `vehicle:=detailed footprint:=point reuse_same_start:=false`, with that set's `rho_point`, `crop_margin_m` and `prmm_heading` | `<name>_lead`, `<name>`, `<name>_rear10`, `<name>_leadyaw` |

`run_loop.sh` deletes a run's folder before it starts, so the RESULTS.md sets overwrite the runs in `results/runs`. After those: `python3 results/make_report.py > results/tables.md` and `python3 results/compare_rho_point.py > results/rho_point_compare.md`.

### Without Gazebo

```bash
# planner core only, a perfect follower on a scripted pose: SW→NE reaches the goal in about 1.5 min
# (--footprint point for the old check, --no-reuse to search every tick)
(cd src/lattice_loop && python3 -m lattice_loop.scripted terrain_0100_sw_ne --start-mode committed)
# the ROS loop on the kinematic bicycle stand-in instead of Gazebo: SW→NE reaches the goal in about 2.5 min
ros2 launch lattice_loop bicycle_loop.launch.py scenario:=terrain_0100_sw_ne run_dir:=/tmp/bike
```

With the footprint check, NW→SE does not reach the goal: near it, the 20 m window keeps picking dead ends. Gazebo and the bicycle loop end with `no_progress`; the scripted runner drives until its tick limit.

### Replay a recorded run

```bash
git lfs pull --include "results/runs/swne_norocks_mu07/**"
ros2 bag play results/runs/swne_norocks_mu07/bag            # RViz: fixed frame "map", /planner/path, /vehicle/state
GZ_SIM_RESOURCE_PATH=$PWD/worlds/terrain_0100_norocks_mu07 gz sim --playback results/runs/swne_norocks_mu07/gzlog
```

The world a run used is in its `summary.json` (`world`); `make_worlds.sh` rebuilds it.

### Other tools

| What | Command |
|---|---|
| Slide test on a flat world (stage 1; it used `vehicle:=detailed`) | `ros2 launch lattice_loop_gz vehicle_world.launch.py world:=flat flat_mu:=0.7 paused:=false &` then `ros2 run lattice_loop_gz slide_test --ros-args -p out:=slide.json` |
| Rock survey: which passable-rated spikes stop the vehicle (detailed vehicle) | `ros2 run lattice_loop_gz rock_cases cases.json`, then `ros2 run lattice_loop_gz rock_survey cases.json out.json [--part K --parts N]` (about 10 s of wall time per drive; 965 drives took about 50 min on 3 processes), then `python3 results/rock_survey/report.py out.json` |
| PRMM footprint around isolated spikes (heading convention) | `python3 results/prmm_heading/footprint.py` |
| Basic sim (`ssp run`): the loop's settings, but `ssp`'s own check on one line of cells (no footprint) and a vehicle that follows the plan exactly | Write `vendor/basic-simulation-planner/config/paths.toml` (see its `setup.sh`: `nav2_dir`, `prmmlib_dir = vendor/prmmlib`, `prmm_data_dir = vendor/prmm`; git ignores it), then `results/basic_sim/run_basic_sim.sh [lead]` |
| The loop's own tests | `cd src/lattice_loop && python3 -m pytest -q test` |
| `ssp`'s tests | `cd vendor/basic-simulation-planner && PYTHONPATH=.:../prmmlib/src python3 -m pytest -q tests` |

The Nav2 lattice generator is only needed when `ssp` must generate a lattice that is not in its cache (`vendor/basic-simulation-planner/cache/lattice`). Every setting used here is cached.

### Troubleshooting

- **`gz: command not found`:** ROS's Gazebo lives in `/opt/ros/jazzy/opt/gz_tools_vendor/bin` and is on `PATH` only after `source /opt/ros/jazzy/setup.bash`, in every terminal (add it to the box's `~/.bashrc`). distrobox starts your host shell: on zsh or fish, run `bash` first. If `ls /opt/ros/jazzy/opt/gz_tools_vendor/bin/gz` finds nothing, `ros-jazzy-ros-gz` did not install; rerun its `apt install`.
- **`rclpy` import error / `_rclpy_pybind11` not found:** `python3` is not 3.12 (conda, pyenv, or a distro default of 3.13). Run `which python3`; inside the box it must be `/usr/bin/python3`.
- **The run never starts (`waiting for /world/.../control`):** another Gazebo with the same partition is running, or Gazebo failed to load the world. Check `results/runs/<name>/launch.log`, and run `make_worlds.sh` if the world is missing.
- **Two runs at once:** fine, also started together. `run_loop.sh` gives each run its own `ROS_DOMAIN_ID` and `GZ_PARTITION`. Planning times are wall-clock, so they inflate when runs share the CPU; the runs themselves do not change.
- **A run's folder disappeared:** `run_loop.sh NAME ...` deletes `results/runs/NAME` first. Use a new NAME to keep a run.
- **The first seconds are slow:** SW→NE starts boxed in under the footprint, 5 m from the map's edge, and its first plan is a three-point turn. The first search takes 6–11 s, and the first 100 ticks about 0.5 s each.
- **The stepper warns "did not show on Gazebo's /cmd_vel":** a tick's command did not reach Gazebo within `cmd_timeout_s` (5 s), and the stepper stepped anyway. Its last line counts these ticks.
- **Leftover processes after Ctrl-C:** `pkill -f "[g]z sim"; pkill -f "[i]nstall/lattice_loop"`.

## ROS 2 architecture

### One tick

```
┌───────────────────── Gazebo (gz sim, paused) ◀────────────────────┐
│ /ground_truth/odom       ▲ /world/<name>/control                  │ /cmd_vel
│ /gz/cmd_vel              │ (service call)                         │
▼                          │                                        │
gz_stepper ────────────────┘                                        │
│ /vehicle/state                                                    │
▼                                                                   │
perception_stub                                                     │
│ /perception/local_map                                             │
▼                                                                   │
planner                                                             │
│ /planner/path, /planner/speed_cap                                 │
▼                                                                   │
controller ─────────────────────────────────────────────────────────┘
│ /controller/ack, /controller/debug
▼
gz_stepper
```

Arrows are topics, from publisher to subscriber, except the one service call. `/vehicle/state` also goes to the planner, the controller and the run monitor. The ROS–Gazebo bridges are not drawn.

1. `gz_stepper` publishes `/vehicle/state`: the ground-truth sample at sim time t.
2. `perception_stub` cuts the PRMM and friction around the vehicle and publishes `/perception/local_map`, stamped t.
3. `planner`, once it has the state and the local map stamped t, searches (or reuses the result for an unchanged start node and speed). It publishes `/planner/path`, `/planner/speed_cap` and `/planner/status`, stamped t.
4. `controller`, once it has the state, path and speed cap stamped t, publishes `/cmd_vel` and `/controller/debug`, then `/controller/ack`, stamped t.
5. `gz_stepper`, on the ack, waits until `/gz/cmd_vel` (Gazebo's `/cmd_vel`, bridged back) equals the command in `/controller/debug` stamped t. It then calls `/world/<name>/control` (multi_step 50, pause) and waits for `/ground_truth/odom` stamped t + 50 ms.
6. `run_monitor` records each tick. When the run ends (goal, stuck, no path, no progress, flipped, time limit) it writes `run.npz` and `summary.json` and publishes `/loop/done`; the stepper stops and the launch shuts down.

### Nodes

| Node | Package | Subscribes | Publishes |
|---|---|---|---|
| `gz sim` (server) | Gazebo | Gazebo `/cmd_vel` (AckermannSteering) | Gazebo `/ground_truth/odom` (OdometryPublisher, 100 Hz sim time), `/clock`; serves `/world/<name>/control` |
| `loop_bridge` | `ros_gz_bridge` | Gazebo `/clock`, `/ground_truth/odom`; ROS `/cmd_vel` | ROS `/clock`, `/ground_truth/odom`; Gazebo `/cmd_vel`. Also bridges the `/world/<name>/control` service |
| `cmd_echo_bridge` | `ros_gz_bridge` | Gazebo `/cmd_vel` | `/gz/cmd_vel` |
| `create` | `ros_gz_sim` | — | spawns the vehicle at the scenario's start, once |
| `gz_stepper` | `lattice_loop_gz` | `/ground_truth/odom`, `/controller/ack`, `/controller/debug`, `/gz/cmd_vel`, `/loop/done` | `/vehicle/state`; calls `/world/<name>/control` |
| `perception_stub` | `lattice_loop` | `/vehicle/state` | `/perception/local_map` |
| `planner` | `lattice_loop` | `/vehicle/state`, `/perception/local_map`, `/goal_pose` | `/planner/path`, `/planner/speed_cap`, `/planner/status` |
| `controller` | `lattice_loop` | `/vehicle/state`, `/planner/path`, `/planner/speed_cap` | `/cmd_vel`, `/controller/debug`, `/controller/ack` |
| `run_monitor` | `lattice_loop` | `/vehicle/state`, `/planner/path`, `/planner/speed_cap`, `/planner/status`, `/controller/debug`, `/cmd_vel` | `/loop/done` |
| `prmmviz_bridge` (`prmmviz:=true`) | `lattice_loop` | `/vehicle/state`, `/planner/path`, `/controller/debug` | HTTP to prmmviz |
| `ros2 bag record` (`bag:=true`) | `rosbag2` | the topics below except `/perception/local_map`, `/gz/cmd_vel` and `/goal_pose` | `bag/` |
| `gz sim -g` (`gui:=true`) | Gazebo | the world's state | — |

### Topics

| Topic | Type | Content |
|---|---|---|
| `/vehicle/state` | `nav_msgs/Odometry` | true pose and twist of `base_link` (rear-axle centre), frame `map` |
| `/perception/local_map` | `lattice_loop_msgs/LocalMap` | ρ_lg and ρ_lr at every PRMM data heading, and μ, on a square crop around the vehicle (half-size `window_m` / 2 + `crop_margin_m`) |
| `/planner/path` | `nav_msgs/Path` | the published plan; orientation = the way the vehicle faces |
| `/planner/speed_cap` | `lattice_loop_msgs/SpeedCap` | v_plan (the speed the plan was checked at), v_target, v_measured, stop_at_end |
| `/planner/status` | `lattice_loop_msgs/PlannerStatus` | search outcome, start mode and node, plan time, searches, expansions, dead-end rejections, speeds, tracking error, goal distance, `start_exempt_cells` |
| `/cmd_vel` | `geometry_msgs/Twist` | linear.x = v, angular.z = v κ |
| `/controller/debug` | `lattice_loop_msgs/ControllerDebug` | gear, v_ref, v_cmd, κ, lookahead, cross-track and heading error, lookahead point |
| `/controller/ack` | `std_msgs/Header` | the tick's stamp |
| `/gz/cmd_vel` | `geometry_msgs/Twist` | Gazebo's `/cmd_vel` |
| `/ground_truth/odom` | `nav_msgs/Odometry` | OdometryPublisher's pose and twist of `base_link` |
| `/clock` | `rosgraph_msgs/Clock` | Gazebo's sim time |
| `/loop/done` | `std_msgs/String` | the run's outcome |
| `/goal_pose` | `geometry_msgs/PoseStamped` | a new goal (optional; default: the scenario's) |

### Clocks, stamps and QoS

- Every stamped message of a tick carries the stamp of the state it was computed from, in sim time.
- The loop's nodes run on the wall clock (`use_sim_time` false) and take time only from message stamps. `/clock` feeds the bag (`--use-sim-time`).
- The tick topics use one QoS profile: reliable, transient local, depth 5.

### Launch files

| Launch file | Starts |
|---|---|
| `lattice_loop_gz/gz_loop.launch.py` | `vehicle_world.launch.py`, `gz_stepper`, `nodes.launch.py`, and optionally `prmmviz_bridge` and the bag |
| `lattice_loop_gz/vehicle_world.launch.py` | `gz sim` (server, and the window with `gui:=true`), `create`, `loop_bridge`, `cmd_echo_bridge` |
| `lattice_loop/nodes.launch.py` | `perception_stub`, `planner`, `controller`, `run_monitor` |
| `lattice_loop/bicycle_loop.launch.py` | `nodes.launch.py` and `bicycle_sim`, which replaces Gazebo, the bridges and the stepper: it subscribes `/cmd_vel`, `/controller/ack` and `/loop/done`, and publishes `/clock` and `/vehicle/state` |

## Layout

| Path | What |
|---|---|
| `src/lattice_loop_msgs` | Messages: `LocalMap`, `SpeedCap`, `PlannerStatus`, `ControllerDebug` |
| `src/lattice_loop` | No Gazebo: perception stub, planner node (around `ssp`) with the footprint check, pure-pursuit controller, bicycle stand-in, run monitor, prmmviz bridge, analysis, scripted test, unit tests |
| `src/lattice_loop_gz` | The Gazebo side: box vehicle model, world builder, Gazebo + spawn + bridge launch, lock-step stepper, slide test, rock survey, run scripts, prmmviz launcher |
| `vendor/` | The planner (`basic-simulation-planner`, `prmmlib`), the PRMM and terrain data, the teammate's Gazebo package (`ros2_simulation`). Changes to vendored code are listed in `RESULTS.md`. |
| `results/` | Runs, tables, plots, the slide test, the rock survey, basic-sim references |
