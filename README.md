# Topographical Planner in Gazebo

The PRMM state-lattice planner (`vendor/basic-simulation-planner`, imported, not copied) in a closed loop with Gazebo Harmonic and the MRZR model (`vendor/ros2_simulation`), on ROS 2 Jazzy:

```
Gazebo (paused) → true pose/twist → stepper → perception stub (PRMM crop) → planner → pure pursuit → /cmd_vel → Gazebo
```

Gazebo is lock-stepped: 50 physics steps (50 ms) per tick, then perception, planning and control run on that state before the next step. Planning time therefore never costs sim time.

- **Results, findings and open questions:** [`RESULTS.md`](RESULTS.md).
- **The task:** [`BRIEF.md`](BRIEF.md).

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

- It ends on its own (goal, stuck, no progress, or time limit). SW→NE without rocks reaches the goal in about 25 s of sim time, 2 min of wall time.
- Output goes to `results/runs/demo/`:
  - `run.png`: path and plans over the PRMM, with tracking error, speed and v_plan;
  - `metrics.json` and `summary.json`;
  - `bag/` and `gzlog/`.
- Scenarios: `terrain_0100_sw_ne`, `terrain_0100_nw_se`. μ: 0.7, 0.5 or 0.3 (make those worlds first). Rocks: `true` / `false`.
- Useful launch args:
  - `rho_point:=leading|rear_axle`: where ρ is read. `leading` (the default) is the front of the tyres driving forward and the back in reverse; `rear_axle` is what stage 4 used.
  - `prmm_heading:=cw_from_y|ccw_from_x`: how the PRMM's heading index is read. `cw_from_y` is the brief's ψ = 90° − yaw (the default); `ccw_from_x` is index = yaw (see RESULTS.md, follow-up).
  - `steer_p_gain:=1.0`: the Ackermann plugin's default steering, about 1 s lag.
  - `start_mode:=snapped`: the snapped search start.
  - `window_m:=10`, `bag:=false`, `gzlog:=false`.
- To watch a run started without `gui:=true`, attach a window from another terminal:
  ```bash
  GZ_PARTITION=loop_demo GZ_SIM_RESOURCE_PATH=$PWD/worlds/terrain_0100_norocks_mu07 \
    gz sim -g --gui-config worlds/terrain_0100_norocks_mu07/gui.config
  ```
  (`loop_<NAME>` is the run's Gazebo partition. Use the `terrain_0100_mu07` folder for rocks.)

All 12 stage 4 runs, 1–2 min each: `src/lattice_loop_gz/scripts/run_all.sh lead` (or `rear`, `leadyaw`). Then `python3 results/make_report.py > results/tables.md` and `python3 results/compare_rho_point.py > results/rho_point_compare.md`.

### Without Gazebo

```bash
# planner core only, a perfect follower on a scripted pose (seconds)
(cd src/lattice_loop && python3 -m lattice_loop.scripted terrain_0100_sw_ne --start-mode committed)
# the ROS loop on the kinematic bicycle stand-in instead of Gazebo (~1 min)
ros2 launch lattice_loop bicycle_loop.launch.py scenario:=terrain_0100_nw_se run_dir:=/tmp/bike
```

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
| Slide test on a flat world (stage 1) | `ros2 launch lattice_loop_gz vehicle_world.launch.py world:=flat flat_mu:=0.7 paused:=false &` then `ros2 run lattice_loop_gz slide_test --ros-args -p out:=slide.json` |
| Rock survey: which passable-rated spikes stop the vehicle | `ros2 run lattice_loop_gz rock_cases cases.json`, then `ros2 run lattice_loop_gz rock_survey cases.json out.json [--part K --parts N]` (about 10 s of wall time per drive; 965 drives took about 50 min on 3 processes), then `python3 results/rock_survey/report.py out.json` |
| PRMM footprint around isolated spikes (heading convention) | `python3 results/prmm_heading/footprint.py` |
| Basic sim on the same settings | Write `vendor/basic-simulation-planner/config/paths.toml` (see its `setup.sh`: `nav2_dir`, `prmmlib_dir = vendor/prmmlib`, `prmm_data_dir = vendor/prmm`), then `results/basic_sim/run_basic_sim.sh [lead]` |
| `ssp`'s tests | `cd vendor/basic-simulation-planner && PYTHONPATH=.:../prmmlib/src python3 -m pytest -q tests` |

The Nav2 lattice generator is only needed when `ssp` must generate a lattice that is not in its cache (`vendor/basic-simulation-planner/cache/lattice`). Every setting used here is cached.

### Troubleshooting

- **`gz: command not found`:** ROS's Gazebo lives in `/opt/ros/jazzy/opt/gz_tools_vendor/bin` and is on `PATH` only after `source /opt/ros/jazzy/setup.bash`, in every terminal (add it to the box's `~/.bashrc`). distrobox starts your host shell: on zsh or fish, run `bash` first. If `ls /opt/ros/jazzy/opt/gz_tools_vendor/bin/gz` finds nothing, `ros-jazzy-ros-gz` did not install; rerun its `apt install`.
- **`rclpy` import error / `_rclpy_pybind11` not found:** `python3` is not 3.12 (conda, pyenv, or a distro default of 3.13). Run `which python3`; inside the box it must be `/usr/bin/python3`.
- **The run never starts (`waiting for /world/.../control`):** another Gazebo with the same partition is running, or Gazebo failed to load the world. Check `results/runs/<name>/launch.log`, and run `make_worlds.sh` if the world is missing.
- **Two runs at once:** fine. `run_loop.sh` gives each run its own `ROS_DOMAIN_ID` and `GZ_PARTITION`. Planning times are wall-clock, though, so they inflate when runs share the CPU.
- **Leftover processes after Ctrl-C:** `pkill -f "[g]z sim"; pkill -f "[i]nstall/lattice_loop"`.

## Layout

| Path | What |
|---|---|
| `src/lattice_loop_msgs` | Messages: `LocalMap`, `SpeedCap`, `PlannerStatus`, `ControllerDebug` |
| `src/lattice_loop` | No Gazebo: perception stub, planner node (around `ssp`), pure-pursuit controller, bicycle stand-in, run monitor, analysis, scripted test |
| `src/lattice_loop_gz` | The Gazebo side: world builder, Gazebo + spawn + bridge launch, lock-step stepper, slide test, rock survey, run scripts |
| `vendor/` | The planner (`basic-simulation-planner`, `prmmlib`), the PRMM and terrain data, the teammate's Gazebo package (`ros2_simulation`). Changes to vendored code are listed in `RESULTS.md`. |
| `results/` | Runs, tables, plots, the slide test, the rock survey, basic-sim references |
