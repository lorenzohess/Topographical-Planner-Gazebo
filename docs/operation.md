# Operation

This page tells how to make the worlds, operate runs, and examine the results. The installation is in [setup.md](setup.md). The arguments of the commands are in [configuration.md](configuration.md). The files of a run are in [data.md](data.md).

## Before you start

Do these steps in each new shell. On Ubuntu 22.04 or another Linux, do them in the container (`distrobox enter jazzy`).

1. Go to the folder of the repository.
2. Source ROS and the workspace:

   ```bash
   source /opt/ros/jazzy/setup.bash && source install/setup.bash
   ```

3. Keep the Gazebo discovery on the local computer:

   ```bash
   export GZ_IP=127.0.0.1
   ```

   Without this step, on some networks, the Gazebo processes of a run do not find each other. Then the run stops before the first tick.

## Make the worlds of terrain_0100

The worlds are in `worlds/`. Git ignores this folder. Each new clone needs the worlds before the first run.

1. Make the two worlds for μ 0.7, with and without rocks:

   ```bash
   src/lattice_loop_gz/scripts/make_worlds.sh "" 0.7
   ```

   On 2026-11-18, this step took 48 s and used 424 MB.
2. If you need other μ values, give them after `""`. Without arguments, the script makes the worlds for μ 0.7, 0.5, and 0.3. The script makes hard links between the large files of the worlds of one terrain.

Do not make the worlds again while a run operates. The script writes the files of the world that the run uses.

## Make the worlds of Level7

The loop cannot operate on the Level7 worlds. [status.md](status.md) gives the reasons. You can make the worlds and see them in Gazebo.

1. Make the world of the small map:

   ```bash
   ros2 run stateLattice terrain_to_world level7_crops_2026-11-12/terrain/level7_c100 --output worlds --friction 0.7 --name level7_c100_mu07
   ```

2. Make the world of the large map:

   ```bash
   ros2 run stateLattice terrain_to_world level7_crops_2026-11-12/terrain/level7_c400_gz --output worlds --friction 0.7 --name level7_c400_mu07
   ```

The world builder finds the PRMM for the preview image in `level7_crops_2026-11-12/prmm/`, next to the terrain folder. On 2026-11-18, the two steps took 49 s and used 423 MB.

You can see a Level7 world in Gazebo with the vehicle. Give the launch its own ROS domain and Gazebo partition. This example puts the vehicle at (5, 5) m with yaw 45°:

```bash
GZ_PARTITION=level7_view ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST ROS_DOMAIN_ID=9 ros2 launch lattice_loop_gz vehicle_world.launch.py world:=worlds/level7_c100_mu07/level7_c100_mu07.sdf x:=5.0 y:=5.0 yaw_deg:=45 paused:=false gui:=true
```

The launch writes the URDF of the vehicle to `/tmp/lattice_loop`. To stop it, push Ctrl+C.

## Operate one run

`run_loop.sh` operates one lock-stepped Gazebo run and then the analysis of the run.

1. Select a new name for the run. `run_loop.sh NAME` removes `results/runs/NAME` before the run starts.
2. Operate the run:

   ```bash
   src/lattice_loop_gz/scripts/run_loop.sh NAME terrain_0100_sw_ne 0.7 false max_sim_time_s:=20 bag:=false gzlog:=false
   ```

   The positional arguments are the name, the scenario, μ, and the rocks. On 2026-11-18, this run took 60 s of wall time.
3. Read the outcome in the last line of the output, or in `results/runs/NAME/summary.json`.

The run ends with one of the outcomes of [planner.md](planner.md): `goal`, `stuck`, `no_path`, `no_progress`, `flipped`, `timeout`, or `interrupted`. Without `max_sim_time_s`, the sim-time limit is 300 s. Without `bag:=false gzlog:=false`, the run also writes a rosbag and a Gazebo state log.

The scenarios are `terrain_0100_sw_ne` and `terrain_0100_nw_se`. The world for μ must exist in `worlds/`. The output folder has the files of [data.md](data.md). `run.png` shows the driven path, the plans, the tracking error, the speeds, and the planning time.

You can operate two runs at the same time. Each run has its own ROS domain and Gazebo partition. On 2026-11-18, two equal runs at the same time gave the same data. Only the planning time, which is wall time, was different.

## See a run in the Gazebo window

To open the Gazebo window with the run, add `gui:=true`:

```bash
src/lattice_loop_gz/scripts/run_loop.sh NAME terrain_0100_sw_ne 0.7 true max_sim_time_s:=20 gui:=true
```

If you close the window, the run continues.

To open a window for a run that operates without one, do these steps in a second shell:

1. Do the steps of "Before you start".
2. Open the window in the Gazebo partition `loop_NAME` of the run. For a world without rocks, use the folder `terrain_0100_norocks_mu07`:

   ```bash
   GZ_PARTITION=loop_NAME GZ_SIM_RESOURCE_PATH=$PWD/worlds/terrain_0100_mu07 gz sim -g --gui-config worlds/terrain_0100_mu07/gui.config
   ```

[Screenshot: the Gazebo window during a run on terrain_0100 with rocks].

## See a run in prmmviz

prmmviz shows the PRMM from the top, with the vehicle outline, the plan (`plan`), and the driven trail (`driven`). The script `prmmviz.sh` needs prmm-tools in the folder `prmm-tools` next to the repository. Another folder of prmm-tools can go in the variable `PRMMVIZ_TOOLS`.

1. In a second shell, do the steps of "Before you start". Then start prmmviz:

   ```bash
   src/lattice_loop_gz/scripts/prmmviz.sh
   ```

   The first start makes a Python environment in `.venv/prmmviz`. It needs the Ubuntu package `python3.12-venv`.
2. Open `http://localhost:8000` in a browser.
3. In the first shell, operate a run with `prmmviz:=true`:

   ```bash
   src/lattice_loop_gz/scripts/run_loop.sh NAME terrain_0100_sw_ne 0.7 true max_sim_time_s:=20 gui:=true prmmviz:=true
   ```

4. In prmmviz, select "Follow vehicle". Then zoom in on the vehicle.
5. After the run, stop prmmviz with Ctrl+C.

If port 8000 is not free, start prmmviz with `PORT=8001` before the script. Then give `prmmviz_url:=http://localhost:8001` to the run.

[Screenshot: prmmviz with the vehicle outline, the plan, and the driven trail].

## Batch runs

`run_all.sh SET [NAME_FILTER]` operates the 12 runs of a set, one after the other: two scenarios, three μ values, with and without rocks. Each run has `max_sim_time_s:=240.0`. The worlds for μ 0.7, 0.5, and 0.3 must exist. With `NAME_FILTER`, the script operates only the runs with this text in their name.

| Set | Configuration | Names of the runs |
|---|---|---|
| `footprint` | The current defaults | `<name>_fp` |
| `lead` | `vehicle:=detailed footprint:=point reuse_same_start:=false rho_point:=leading crop_margin_m:=10.0` | `<name>_lead` |
| `rear` | The same as `lead`, but `rho_point:=rear_axle crop_margin_m:=4.0`. Two more runs: `steer_p_gain:=1.0` and `start_mode:=snapped`. | `<name>` |
| `rear10` | The same as `rear`, but `crop_margin_m:=10.0` | `<name>_rear10` |
| `leadyaw` | The same as `lead`, and `prmm_heading:=ccw_from_x` | `<name>_leadyaw` |

The names are `swne_norocks_mu07`, `nwse_rocks_mu03`, and the other combinations. The sets `lead`, `rear`, `rear10`, and `leadyaw` have the configuration of `docs/history/RESULTS.md`. They write over the runs of that file in `results/runs/`.

This example operates one run of the set `footprint`:

```bash
src/lattice_loop_gz/scripts/run_all.sh footprint swne_norocks_mu07
```

On 2026-11-18, this run got to the goal after 146 s of wall time.

## Scripted runner

The scripted runner tests the planner without ROS and without a vehicle model. A perfect follower moves the pose along each plan, and the planner plans again at the new pose. It stops at each gear change.

1. Operate the runner in `src/lattice_loop`:

   ```bash
   cd src/lattice_loop && python3 -m lattice_loop.scripted terrain_0100_sw_ne --start-mode committed && cd ../..
   ```

2. Read the line of JSON that the runner writes. It gives the outcome, the driven distance, and the planning times.

On 2026-11-18, this command got to the goal after 196.5 m, in 22 s of wall time. The flags are in [configuration.md](configuration.md).

## Bicycle loop

The bicycle loop operates the nodes of the loop with the kinematic bicycle stand-in in place of Gazebo. `bicycle_loop.launch.py` uses the ROS domain of the shell. Thus give it its own domain.

1. Operate the bicycle loop:

   ```bash
   ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST ROS_DOMAIN_ID=7 ros2 launch lattice_loop bicycle_loop.launch.py scenario:=terrain_0100_sw_ne run_dir:=results/runs/bicycle_swne
   ```

2. Operate the analysis of the run:

   ```bash
   cd src/lattice_loop && python3 -m lattice_loop.analyze ../../results/runs/bicycle_swne && cd ../..
   ```

On 2026-11-18, the bicycle loop got to the goal after 197.0 m, in 122 s of wall time. The analysis writes `metrics.json` and `run.png` in the run folder.

## Replay a run

A run with `bag:=true` (the default) has a rosbag in `bag/`. A run with `gzlog:=true` (the default) has a Gazebo state log in `gzlog/`. The messages of the bag use `lattice_loop_msgs`. Thus source the workspace first.

1. Play the bag in its own ROS domain:

   ```bash
   ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST ROS_DOMAIN_ID=8 ros2 bag play results/runs/NAME/bag
   ```

   To see the bag in RViz, use the fixed frame `map` and the topics `/planner/path` and `/vehicle/state`.
2. Play the Gazebo state log. The world folder of the run must exist. `summary.json` gives the world of the run in the field `world`.

   ```bash
   GZ_PARTITION=playback GZ_SIM_RESOURCE_PATH=$PWD/worlds/terrain_0100_mu07 gz sim --playback results/runs/NAME/gzlog
   ```

A clone without the Git LFS files has no bags and no state logs of the old runs. It has only the pointer files of Git LFS.

## Other tools

### Slide test

The slide test drives the vehicle on a flat world with a fixed steering angle. It increases the speed until the vehicle slides.

1. In the first shell, start the flat world with its own ROS domain and Gazebo partition:

   ```bash
   GZ_PARTITION=slide_test ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST ROS_DOMAIN_ID=10 ros2 launch lattice_loop_gz vehicle_world.launch.py world:=flat flat_mu:=0.7 paused:=false
   ```

2. In a second shell, do the steps of "Before you start". Then operate the slide test with the same domain and partition:

   ```bash
   GZ_PARTITION=slide_test ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST ROS_DOMAIN_ID=10 ros2 run lattice_loop_gz slide_test --ros-args -p radius_m:=10.0 -p out:=FILE.json
   ```

3. After the slide test, stop the flat world with Ctrl+C in the first shell.

On 2026-11-18, the slide test took 50 s of wall time. It writes a summary line to the output and all samples to `FILE.json`.

### Tests of ssp

Operate the tests of `ssp` in `vendor/basic-simulation-planner`:

```bash
cd vendor/basic-simulation-planner && PYTHONPATH=.:../prmmlib/src python3 -m pytest -q tests && cd ../..
```

On 2026-11-18, 38 tests passed, and `test_deterministic` failed. [vendored-code.md](vendored-code.md) gives the cause. These tests read `vendor/basic-simulation-planner/config/paths.toml`, which git ignores. The `setup.sh` of `ssp` writes it.

### Rock survey and reports

The rock survey (`rock_cases` and `rock_survey` in `lattice_loop_gz`) drives the vehicle over each rock spike that the PRMM rates passable. Its results are in `results/rock_survey/`. The scripts in `results/` made the reports of [status.md](status.md).

## Troubleshooting

| Problem | Action |
|---|---|
| The stepper writes `model mrzr_d4 did not appear`, and `create` waits for the service `/world/<name>/create` | Do `export GZ_IP=127.0.0.1` and start the run again. |
| The launch stops with `... .sdf not found: run src/lattice_loop_gz/scripts/make_worlds.sh` | Make the worlds for this μ. |
| `gz: command not found` | Source `/opt/ros/jazzy/setup.bash`. The `gz` command is in `/opt/ros/jazzy/opt/gz_tools_vendor/bin`. |
| `rclpy` cannot load | Make sure that `which python3` gives `/usr/bin/python3`. |
| A run folder is not there | `run_loop.sh NAME` removed it. Use a new name for each run. |
| The stepper writes that a command `did not show on Gazebo's /cmd_vel` | The bridge did not send the command of a tick to Gazebo in 5 s. The stepper stepped with the previous command. Its last log line gives the number of these ticks. |
| The first ticks are slow | The first search of a run takes some seconds: 4.5 s to 6.5 s on 2026-11-18. |
| Processes stay after Ctrl+C | Find them with `pgrep -af "[g]z sim"`. Stop each process of your run with `kill PID`. |

Do not stop processes with `pkill` while other runs operate. The pattern also finds the processes of the other runs. If you use `pkill -f`, put the first letter of the pattern in brackets, for example `pkill -f "[g]z sim"`. Without the brackets, the pattern also finds the shell of the command.
