# Setup

This page tells how to install the loop on a computer. There are three procedures:

- Procedure A: Ubuntu 24.04.
- Procedure B: Ubuntu 22.04 with a distrobox container of Ubuntu 24.04.
- Procedure C: other Linux with a distrobox container of Ubuntu 24.04.
- Procedure D: Linux with Docker or podman: the image of the `Dockerfile`, with the demo.

After the installation, do the procedure "Make sure that the installation works" and the speed test.

## Requirements

| Item | Requirement |
|---|---|
| Operating system | Ubuntu 24.04, or a container with Ubuntu 24.04. ROS 2 Jazzy has Debian packages for Ubuntu 24.04. It has no Debian packages for Ubuntu 22.04. On 2026-11-18, REP 2000 (`https://github.com/ros-infrastructure/rep/blob/master/rep-2000.rst`) gave Ubuntu 22.04 as Tier 3 for Jazzy, with a build from source only. |
| GPU | Only for the Gazebo window. The runs operate without a window. |
| Repository | `git@github.com:lorenzohess/Topographical-Planner-Gazebo.git` (`origin`) |
| prmm-tools | `git@gitlab03.wpi.edu:rbe-550/passability-ratio-mobility-map-tools.git`, in a folder `prmm-tools` next to the repository. Only prmmviz uses it. |
| Network | No network for the runs. Gazebo discovery must stay on the local computer (`GZ_IP=127.0.0.1`). |

The disk use on 2026-11-18:

| Item | Size |
|---|---|
| All packages of the jazzy box (Ubuntu 24.04, ROS 2 Jazzy, Gazebo) | 3.7 GB |
| `/opt/ros/jazzy` | 447 MB |
| Repository without `.git`, `results/runs`, `worlds`, and the build | 157 MB |
| `.git` | 539 MB |
| `results/runs` with the Git LFS files | 507 MB |
| Two worlds of one μ (`make_worlds.sh "" 0.7`) | About 420 MB |
| `build`, `install`, and `log` | 12 MB |
| `.venv/prmmviz` | 57 MB |

The processes of a container use the kernel of the host. Thus a container does not decrease the speed of the CPU.

## Procedure A: Ubuntu 24.04

Do these steps in a shell on Ubuntu 24.04. For procedures B and C, do them in the shell of the container.

1. Install the base packages:

   ```bash
   sudo apt update && sudo apt install -y curl gnupg git git-lfs build-essential cmake
   ```

2. Add the key of the ROS repository:

   ```bash
   sudo curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key -o /usr/share/keyrings/ros-archive-keyring.gpg
   ```

3. Add the ROS repository:

   ```bash
   echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] http://packages.ros.org/ros2/ubuntu noble main" | sudo tee /etc/apt/sources.list.d/ros2.list
   ```

4. Install ROS 2 Jazzy, Gazebo, and the Python packages:

   ```bash
   sudo apt update && sudo apt install -y ros-jazzy-ros-base ros-jazzy-ros-gz ros-jazzy-xacro ros-jazzy-robot-state-publisher ros-jazzy-rosbag2-storage-mcap python3-colcon-common-extensions python3-scipy python3-matplotlib python3-rtree python3-pil python3-pytest python3.12-venv mesa-utils
   ```

   `ros-jazzy-ros-gz` installs Gazebo Harmonic and its window. Gazebo does not need a separate repository.
5. Go to the parent folder of the repository. Clone the repository into the folder `avmi-gazebo`:

   ```bash
   git clone git@github.com:lorenzohess/Topographical-Planner-Gazebo.git avmi-gazebo
   ```

   Without Git LFS, add `GIT_LFS_SKIP_SMUDGE=1` before `git clone`. The clone then has no rosbags and no Gazebo logs.
6. In the same parent folder, clone prmm-tools:

   ```bash
   git clone git@gitlab03.wpi.edu:rbe-550/passability-ratio-mobility-map-tools.git prmm-tools
   ```

7. Go to the folder of the repository. Then build the workspace:

   ```bash
   source /opt/ros/jazzy/setup.bash
   colcon build --symlink-install --base-paths src vendor/ros2_simulation/src
   ```

8. Make the worlds. The procedure is in [operation.md](operation.md).
9. Do the procedure "Make sure that the installation works".

Each new shell needs the two `source` commands of [operation.md](operation.md), in the repository.

## Procedure B: Ubuntu 22.04 with a distrobox container

This procedure is for a computer with Ubuntu 22.04, ROS 2 Humble, and an NVIDIA GPU. The container is a distrobox container with the name `jazzy` and Ubuntu 24.04. distrobox shares the home folder, the display, and the network of the host with the container.

1. On the host, make sure that the NVIDIA driver operates. `nvidia-smi` must show the GPU:

   ```bash
   nvidia-smi
   ```

2. Install a container tool for distrobox, for example podman:

   ```bash
   sudo apt install -y podman
   ```

3. Install distrobox. Then make sure that `distrobox create` has the flag `--nvidia`:

   ```bash
   distrobox create --help | grep -- --nvidia
   ```

   If the output is empty, install a current release of distrobox. The installation methods are in the documentation of distrobox, at `https://distrobox.it`.
4. Examine `~/.bashrc`. The container uses the same `~/.bashrc` as the host. If a line sources ROS 2 Humble, replace it with this line:

   ```bash
   if [ -z "$CONTAINER_ID" ]; then source /opt/ros/humble/setup.bash; fi
   ```

   distrobox sets `CONTAINER_ID` in the container. Thus the container does not source Humble.
5. Make the container with the NVIDIA drivers of the host:

   ```bash
   distrobox create --name jazzy --image ubuntu:24.04 --nvidia
   ```

6. Open a shell in the container:

   ```bash
   distrobox enter jazzy
   ```

7. In the container, do the steps of procedure A.
8. In the container, make sure that the container uses the GPU. `nvidia-smi` must show the GPU:

   ```bash
   nvidia-smi
   ```

9. In the container, make sure that the renderer is NVIDIA. The output must not show `llvmpipe`:

   ```bash
   glxinfo -B
   ```

   With `llvmpipe`, the CPU draws the Gazebo window, and the runs with a window are slower.

`run_loop.sh` gives each run its own ROS domain, from 40 to 189. It also keeps the ROS discovery on the local computer. Thus the Humble nodes of the host on the default domain 0 do not see a run.

## Procedure C: other Linux with a distrobox container

This procedure is for a computer with another Linux, for example Arch Linux. The jazzy box of 2026-11-18 is a container of this type, with distrobox 1.8.2.5.

1. Install distrobox and a container tool with the package manager of the Linux.
2. Make the container. On a computer with an NVIDIA GPU, add `--nvidia`:

   ```bash
   distrobox create --name jazzy --image ubuntu:24.04
   ```

3. Open a shell in the container:

   ```bash
   distrobox enter jazzy
   ```

4. In the container, do the steps of procedure A.
5. If the host shell is zsh or fish, start `bash` in the container before you source the ROS files.

## Procedure D: Docker

The `Dockerfile` makes an image with Ubuntu 24.04, ROS 2 Jazzy, Gazebo Harmonic, the packages of procedure A, the built workspace, the Nav2 lattice generator ("Lattice generator"), and the worlds of `level7_c100` at μ 0.7. The script `docker/demo.sh` operates the demo in the container: one lock-stepped run of the route `level7_c100_nw_se` with the Gazebo window, and the settings of the final sweeps. The script `docker/run_demo.sh` starts the container on the host, with the Gazebo window on the display of the host.

1. In the repository, make the image:

   ```bash
   docker build -t topo-planner .
   ```

   With podman, use `podman build -t topo-planner .`.
2. Operate the demo:

   ```bash
   docker/run_demo.sh
   ```

   With podman, use `ENGINE=podman docker/run_demo.sh`.

The script writes the outcome at the end. If the outcome is not `goal`, the exit status is 1. The options of `docker/run_demo.sh` are environment variables:

| Variable | Effect |
|---|---|
| `ENGINE=podman` | Use podman in place of docker |
| `GPUS=all` | Give the NVIDIA GPU to the container. The host must have the NVIDIA Container Toolkit. |
| `SCENARIO=<name>` | Operate another route. If the image has no world for the dataset of the route, `docker/demo.sh` makes the world (about 1 min). The tilt check needs `heightmap_base.npy` of the dataset. |
| `HEADLESS=1` | No Gazebo window. The run is the same, because lock-step does not depend on the window. |

`docker/run_demo.sh bash` gives a shell in the container. The workspace is in `/ws`. The demo writes the run to `/ws/results/runs/demo_<route>/` in the container. The script removes the container at the end (`--rm`).

`docker/run_demo.sh` gives `/dev/dri` (Intel and AMD GPUs) to the container if the host has it. Without a GPU, Gazebo renders in software. Then the window is slow, but the run is the same. The script uses `xhost +local:`, so that the container can open a window on the display, and `xhost -local:` at the end. In the window, the camera follows the vehicle: `docker/demo.sh` sends the topic `/gui/track` (mode `FOLLOW_LOOK_AT`, gain 0.5). The service `/gui/follow` uses a gain of 0.01 for each frame of the window. With software rendering, the camera then did not get to the vehicle before the end of the run.

Results on 2026-12-05 on the desktop computer, with podman 3.4.4 (the computer has no Docker):

- `podman build -t topo-planner .` made an image of 4.18 GB. The base image `ros:jazzy-ros-base-noble` has 919 MB.
- `ENGINE=podman HEADLESS=1 docker/run_demo.sh`: outcome `goal`, 125.19 m, 46.2 s of sim time, 66 s of wall time. The same run on the host (distrobox container `jazzy`) gave the same path and the same metrics.
- The Gazebo window was tested in the container with Xvfb and software rendering (`LIBGL_ALWAYS_SOFTWARE=1`): the window opened, the camera followed the vehicle, and the run got to the goal (125.2 m). The computer had no display, and its NVIDIA driver did not operate. Thus `docker/run_demo.sh` with a real display and a GPU is not tested.
- The route `level7_c400_hard3` cannot be the demo: `level7_c400` has no `heightmap_base.npy`, thus the planner with the tilt check stops at the start. The routes `level7_c100_nw_se` and `level7_c100_sw_ne` got to the goal (125.2 m and 127.3 m).

## Make sure that the installation works

Do these steps in the container, or on Ubuntu 24.04, in the repository.

1. Make sure that `python3` is the Python 3.12 of Ubuntu. The output must be `/usr/bin/python3`:

   ```bash
   which python3
   ```

   If conda or pyenv gives another `python3`, `rclpy` cannot load.
2. Source ROS and the workspace:

   ```bash
   source /opt/ros/jazzy/setup.bash && source install/setup.bash
   ```

3. Make sure that the `gz` command exists:

   ```bash
   ls /opt/ros/jazzy/opt/gz_tools_vendor/bin/gz
   ```

4. Do the unit tests. On 2026-11-21 the output was `35 passed`:

   ```bash
   cd src/lattice_loop && python3 -m pytest -q test && cd ../..
   ```

5. Do the speed test.

## Lattice generator

The planner reads its lattice (the set of motion primitives) from the cache of `ssp`, `vendor/basic-simulation-planner/cache/lattice/`. A configuration with a new turning radius needs a new lattice, for example a new speed with `geometric_model = "steady_state"`, a new vehicle value, or the tilt check (a new `design_mu`). The generator of Nav2 (`nav2_smac_planner/lattice_primitives`, Python) makes the new lattice. The loop finds it in `NAV2_DIR` (a navigation2 checkout) or in `cache/nav2/`. Git ignores `cache/`.

The lattices in the cache come from the generator of Nav2 `main` at commit `0d17014` (2026-01-27, "Parallelize motion primitive generation and add trajectory_distinctness_ratio"). On 2026-11-19 this generator made the cached lattice `lattice_4e980827b25c.json` again with the same 80 primitives. The generator of the branch `jazzy` (commit `c704655`) made 88 different primitives from the same configuration. Thus use commit `0d17014`.

On 2026-11-19, on the desktop, these commands put the generator in `cache/nav2/`. Operate them on the host, in the repository:

```bash
git clone -q --depth 1 --branch jazzy --filter=blob:none --sparse https://github.com/ros-navigation/navigation2 cache/nav2
cd cache/nav2 && git sparse-checkout set nav2_smac_planner/lattice_primitives
git fetch -q --depth 1 --filter=blob:none origin 0d17014fbb1b1a66e316017b6bab8ef18d243159
git checkout -q 0d17014fbb1b1a66e316017b6bab8ef18d243159 && cd ../..
```

The generator uses a process pool. Parallel runs that need the same new lattice each make it. Thus make the lattices before a sweep: `lattice_loop_gz.sweep` does this (`Sweep.prepare`). [status.md](status.md), "Tilt check", gives the time of the lattices of 2026-11-19.

## Speed test

The speed test is one run of 20 s of sim time, with rocks. The time of the run depends on the speed of one CPU core. If no wall-clock limit applies, the results of a run do not depend on the computer. [status.md](status.md) gives the wall-clock limits as open question 5.

1. Operate the run:

   ```bash
   src/lattice_loop_gz/scripts/run_loop.sh speedtest terrain_0100_sw_ne 0.7 true max_sim_time_s:=20 bag:=false gzlog:=false
   ```

2. Read the lines of the stepper:

   ```bash
   grep "ms/tick" results/runs/speedtest/launch.log
   ```

Each line gives the mean wall time of all ticks from the first tick, and then the mean of the last 100 ticks. Each mean also gives the part of Gazebo and the part of the nodes. The first ticks are slower, because the first search of a run takes some seconds.

| Line on 2026-11-18 (desktop computer, i5-7600K) | Mean from the first tick | Mean of the last 100 ticks |
|---|---|---|
| `t = 7.00 s, 100 ticks` | 200 ms (Gazebo 33, nodes 166) | 200 ms (Gazebo 33, nodes 166) |
| `t = 12.00 s, 200 ticks` | 127 ms (Gazebo 32, nodes 94) | 54 ms (Gazebo 31, nodes 22) |
| `t = 17.00 s, 300 ticks` | 107 ms (Gazebo 32, nodes 75) | 68 ms (Gazebo 31, nodes 38) |

On the desktop computer, the run took 40 s of wall time. The lines of the laptop are from before the change of 2026-11-18, and do not have the mean of the last 100 ticks:

| Line on 2026-11-18 (i5-1135G7) | Mean from the first tick |
|---|---|
| `t = 7.00 s, 100 ticks` | 207 ms (Gazebo 51, nodes 156) |
| `t = 12.00 s, 200 ticks` | 150 ms (Gazebo 52, nodes 98) |
| `t = 17.00 s, 300 ticks` | 134 ms (Gazebo 52, nodes 82) |

The last line of `launch.log` gives the wall time of the run: 53 s on the laptop on 2026-11-18. The run gives the outcome `timeout` after 361 ticks.
