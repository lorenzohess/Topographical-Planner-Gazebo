# Brief: install the loop on the desktop computer

You will install the loop of this repository on the desktop computer of the user. At the end of your task, the loop must be ready to test. Continue until each condition of the section "Ready to test" is true. If a step needs a decision of the user, stop.

An agent wrote this brief on 2026-11-18, on a laptop with Arch Linux. The laptop has no Ubuntu 22.04 and no NVIDIA GPU. Thus that agent did not operate the steps of Part 1 and Part 2 of this brief. Each step tells what the output must be. If the output is different, stop the step and tell the user.

## Terms

| Term | Meaning |
|---|---|
| Host | The desktop computer, with Ubuntu 22.04 and ROS 2 Humble |
| Container | The distrobox container `jazzy`, with Ubuntu 24.04 and ROS 2 Jazzy |
| Repository | The clone of this repository on the host. The user made it before your task. |
| Loop | The nodes in `src/`: perception stub, planner, controller, stepper, and run monitor |
| Run | One simulation in Gazebo, from the start pose to an end condition |

## The desktop computer

| Item | Value |
|---|---|
| CPU | Intel i5-7600K |
| GPU | NVIDIA RTX 2080 Ti |
| RAM | 32 GB |
| Operating system | Ubuntu 22.04 |
| ROS | ROS 2 Humble on the host |

ROS 2 Jazzy has Debian packages for Ubuntu 24.04. It has no Debian packages for Ubuntu 22.04. Thus the loop operates in a container with Ubuntu 24.04.

## Rules

Obey these rules for the full task:

1. Read `README.md`, `CLAUDE.md`, `docs/setup.md`, `docs/operation.md`, and `docs/handoff-2026-11-18.md` before the first step.
2. Get approval from the user before each of these actions:
   - An installation or a change of the NVIDIA driver.
   - An installation of distrobox or of a container tool.
   - A change to `~/.bashrc` or to another file outside the repository.
   - A command with `sudo` on the host.
3. Do not change code, launch files, scripts, tests, data, or files in `vendor/`.
4. Do not commit, push, or change the git history. The user does these steps.
5. Do not stop processes that you did not start. Stop your own processes with `kill PID`.
6. If you use `pkill -f`, put the first letter of the pattern in brackets: `pkill -f "[g]z sim"`.
7. Use a new name for each run. `run_loop.sh NAME` removes `results/runs/NAME` before the run starts. Start each name with `desktop_`.
8. Before each run, do `export GZ_IP=127.0.0.1` in the container.
9. If a step gives a result that this brief does not give, write the result in your report. Do not change the documentation without approval of the user.

## Procedure

### Part 1: the host

1. Find the folder of the repository. Write its absolute path in your report. The steps call it `REPOSITORY`.
2. Make sure that the NVIDIA driver operates on the host. `nvidia-smi` must show the RTX 2080 Ti:

   ```bash
   nvidia-smi
   ```

   If `nvidia-smi` does not show the GPU, stop and tell the user.
3. Make sure that a container tool is installed. One of these commands must give a version:

   ```bash
   podman --version
   ```

   ```bash
   docker --version
   ```

   If neither command gives a version, ask the user to approve `sudo apt install -y podman`.
4. Make sure that distrobox is installed and has the flag `--nvidia`. The output must show `--nvidia`:

   ```bash
   distrobox create --help | grep -- --nvidia
   ```

   If distrobox is not installed, or the output is empty, tell the user. A current release of distrobox is necessary. The installation methods are in the documentation of distrobox, at `https://distrobox.it`. Get approval for the method before you install it.
5. Examine `~/.bashrc` for a line that sources `/opt/ros/humble/setup.bash`. The container uses the same `~/.bashrc` as the host. If such a line exists, show it to the user. Ask for approval to replace it with this line:

   ```bash
   if [ -z "$CONTAINER_ID" ]; then source /opt/ros/humble/setup.bash; fi
   ```

6. Make sure that prmm-tools is next to the repository, in the folder `prmm-tools`. If it is not, ask the user to approve this clone in the parent folder of the repository:

   ```bash
   git clone git@gitlab03.wpi.edu:rbe-550/passability-ratio-mobility-map-tools.git prmm-tools
   ```

7. Make sure that the Git LFS files of the repository are in the clone. In `REPOSITORY`, this command must show the size of a binary file, not a size of about 130 bytes:

   ```bash
   ls -la results/runs/demo/bag/bag_0.mcap
   ```

   A file of about 130 bytes is a pointer file of Git LFS. Write the result in your report. The loop operates without these files.

### Part 2: the container

1. If the container `jazzy` does not exist, make it:

   ```bash
   distrobox create --name jazzy --image ubuntu:24.04 --nvidia
   ```

   `distrobox list` shows the containers.
2. Open a shell in the container:

   ```bash
   distrobox enter jazzy
   ```

3. In the container, make sure that the GPU is visible. `nvidia-smi` must show the RTX 2080 Ti.
4. In the container, do steps 1 to 4 of "Procedure A: Ubuntu 24.04" in `docs/setup.md`. These steps install ROS 2 Jazzy, Gazebo, and the Python packages.
5. In the container, make sure that the renderer is NVIDIA. The output of `glxinfo -B` must show NVIDIA and not `llvmpipe`:

   ```bash
   glxinfo -B
   ```

   If the output shows `llvmpipe`, stop and tell the user.
6. In the container, make sure that `which python3` gives `/usr/bin/python3`. Before you source ROS 2 Jazzy, `echo $ROS_DISTRO` must give nothing. A value `humble` means that `~/.bashrc` sources Humble in the container.

### Part 3: the loop

Do these steps in the container, in `REPOSITORY`.

1. Build the workspace:

   ```bash
   source /opt/ros/jazzy/setup.bash && colcon build --symlink-install --base-paths src vendor/ros2_simulation/src
   ```

   The output must give `4 packages finished`.
2. Source the workspace:

   ```bash
   source install/setup.bash
   ```

3. Do the unit tests. The output must be `17 passed`:

   ```bash
   cd src/lattice_loop && python3 -m pytest -q test && cd ../..
   ```

4. Make the worlds for μ 0.7. The output must end with the size of `worlds/`, about 424 MB:

   ```bash
   src/lattice_loop_gz/scripts/make_worlds.sh "" 0.7
   ```

5. Keep the Gazebo discovery on the local computer:

   ```bash
   export GZ_IP=127.0.0.1
   ```

6. Operate a short run. The last line of the output must give the outcome `timeout`:

   ```bash
   src/lattice_loop_gz/scripts/run_loop.sh desktop_short terrain_0100_sw_ne 0.7 false max_sim_time_s:=20 bag:=false gzlog:=false
   ```

   `results/runs/desktop_short/summary.json` must give `"ticks": 361`.
7. Do the speed test of `docs/setup.md`, with the name `desktop_speedtest` in place of `speedtest`. Write the "ms/tick" lines and the wall time in your report.
8. Operate a full run without rocks:

   ```bash
   src/lattice_loop_gz/scripts/run_loop.sh desktop_full terrain_0100_sw_ne 0.7 false
   ```

   On the laptop on 2026-11-18, the same configuration gave the outcome `goal`. `metrics.json` gave `driven_m` 198.4, `reverse_m` 9.73, and `sim_time_to_goal_s` 55.0. Write the values of the desktop computer in your report.
9. Operate a run with the Gazebo window:

   ```bash
   src/lattice_loop_gz/scripts/run_loop.sh desktop_gui terrain_0100_sw_ne 0.7 true max_sim_time_s:=20 gui:=true
   ```

   Ask the user to examine the window. The terrain with rocks and the vehicle must be visible, and the vehicle must move.
10. Do the procedure "See a run in prmmviz" of `docs/operation.md`, with the name `desktop_prmmviz`. If port 8000 is not free, use `PORT=8001` and `prmmviz_url:=http://localhost:8001`. Ask the user to examine prmmviz. The vehicle outline, the plan, and the driven trail must be visible. After the run, stop your prmmviz with `kill PID`.

## Ready to test

If all these conditions are true, the loop is ready to test:

1. `nvidia-smi` shows the GPU on the host and in the container.
2. `glxinfo -B` in the container shows an NVIDIA renderer.
3. The build gives `4 packages finished`, and the unit tests give `17 passed`.
4. `worlds/terrain_0100_mu07` and `worlds/terrain_0100_norocks_mu07` exist.
5. The short run gives `timeout` after 361 ticks.
6. The full run gives `goal`.
7. The user saw the Gazebo window and prmmviz during a run.

## Report

Give the user a report with these items:

- The absolute path of the repository.
- The versions of Ubuntu in the container, ROS 2, Gazebo (`gz sim --versions`), Python, and distrobox.
- Each change to the host: packages, `~/.bashrc`, the container, and the clone of prmm-tools.
- The result of each condition of "Ready to test".
- The lines and the wall time of the speed test.
- The metrics of the full run, and their difference from the values of the laptop.
- Each step that gave a different result than this brief, with the output.
- The run folders that you made in `results/runs/`.

## After the installation

`docs/status.md` has open questions about the code. Each question compares the code with an earlier plan and gives the choices. The user will decide them with your aid. Do not change code for these questions until the user decides.
