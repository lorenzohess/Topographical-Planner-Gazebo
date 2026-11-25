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

   Without this step, on some networks, the Gazebo processes do not find each other. `run_loop.sh` sets this value if the shell does not set it. The other Gazebo commands of this page, for example a second Gazebo window, need this step.

## Make the worlds

The worlds are in `worlds/`. Git ignores this folder. Each new clone needs the worlds before the first run.

1. Make the two worlds for μ 0.7, with and without rocks:

   ```bash
   src/lattice_loop_gz/scripts/make_worlds.sh "" 0.7
   ```

   On 2026-11-18, this step took 48 s and used 424 MB.
2. For the worlds of the Level7 data, give the dataset:

   ```bash
   DATASET=level7_c400 src/lattice_loop_gz/scripts/make_worlds.sh "" 0.7
   DATASET=level7_c100 src/lattice_loop_gz/scripts/make_worlds.sh "" 0.7
   ```

   On 2026-11-18, each command took about 30 s.
3. For the maps of 1 km × 1 km, make the scenarios from `routes.json` one time, then the worlds:

   ```bash
   cd src/lattice_loop && python3 -m lattice_loop.routes ../../maps/level7 && cd ../..
   DATASET=level7_full src/lattice_loop_gz/scripts/make_worlds.sh "" 0.7 0.5 0.3
   DATASET=env1km_full src/lattice_loop_gz/scripts/make_worlds.sh "" 0.7 0.5 0.3
   ```

   These worlds have no visual mesh ([data.md](data.md), "Worlds of the 1 km maps"). On 2026-11-19, each `make_worlds.sh` command took about 40 s. The first run on a 1 km map writes the PRMM cache of 5.3 GB.
4. If you need other μ values, give them after `""`. Without arguments, the script makes the worlds for μ 0.7, 0.5, and 0.3. The script makes hard links between the large files of the worlds of one terrain.

Do not make the worlds again while a run operates. The script writes the files of the world that the run uses.

## See a Level7 world

Make the worlds first (step 2 of "Make the worlds").

You can see a Level7 world in Gazebo with the vehicle. Give the launch its own ROS domain and Gazebo partition. This example puts the vehicle at (5, 5) m with yaw 45°:

```bash
GZ_PARTITION=level7_view ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST ROS_DOMAIN_ID=9 ros2 launch lattice_loop_gz vehicle_world.launch.py world:=worlds/level7_c100_mu07/level7_c100_mu07.sdf x:=5.0 y:=5.0 yaw_deg:=45 paused:=false gui:=true
```

The launch writes the URDF of the vehicle to `/tmp/lattice_loop`. To stop it, push Ctrl+C.

## Operate one run

`run_loop.sh` operates one lock-stepped Gazebo run and then the analysis of the run. The procedure "Operate a run in real time" gives the other step mode.

1. Select a new name for the run. `run_loop.sh NAME` removes `results/runs/NAME` before the run starts.
2. Operate the run:

   ```bash
   src/lattice_loop_gz/scripts/run_loop.sh NAME terrain_0100_sw_ne 0.7 false max_sim_time_s:=20 bag:=false gzlog:=false
   ```

   The positional arguments are the name, the scenario, μ, and the rocks. On 2026-11-18, this run took 60 s of wall time.
3. Read the outcome in the last line of the output, or in `results/runs/NAME/summary.json`.

The run ends with one of the outcomes of [planner.md](planner.md): `goal`, `stuck`, `no_path`, `no_progress`, `flipped`, `timeout`, or `interrupted`. Without `max_sim_time_s`, the sim-time limit is 300 s. Without `bag:=false gzlog:=false`, the run also writes a rosbag and a Gazebo state log.

The scenarios are `terrain_0100_sw_ne`, `terrain_0100_nw_se`, and the six scenarios of the Level7 data ([data.md](data.md)). The world of the dataset of the scenario and of μ must exist in `worlds/`.

This example operates the route `hard1` of Level7:

```bash
src/lattice_loop_gz/scripts/run_loop.sh NAME level7_c400_hard1 0.7 true bag:=false gzlog:=false
```

On 2026-11-18, this run got to the goal after 326.5 m and 65.8 s of sim time. It took 138 s of wall time, with a second run at the same time. The output folder has the files of [data.md](data.md). `run.png` shows the driven path, the plans, the tracking error, the speeds, and the planning time.

You can operate two runs at the same time. Each run has its own ROS domain and Gazebo partition. On 2026-11-18, two equal runs at the same time gave the same data. Only the planning time, which is wall time, was different.

## Operate a run in real time

In a real-time run, Gazebo does not wait for the nodes. Thus the planning time adds sim time, and the result depends on the speed of the computer. [architecture.md](architecture.md) gives the two step modes.

1. Select a new name for the run.
2. Operate the run with `step_mode:=realtime`:

   ```bash
   src/lattice_loop_gz/scripts/run_loop.sh NAME terrain_0100_sw_ne 0.7 false max_sim_time_s:=20 bag:=false gzlog:=false step_mode:=realtime
   ```

3. Read the real-time factor and the command delay in `launch.log`:

   ```bash
   grep "real-time factor" results/runs/NAME/launch.log
   ```

On 2026-11-18, on the desktop computer (i5-7600K), the results without rocks were:

| Run | Lock-step | Real time |
|---|---|---|
| 20 s of sim time | `timeout`, 58.3 m, 5.8 m in reverse, largest tracking error 0.42 m | `timeout`, 47.1 m, 16.2 m in reverse, largest tracking error 2.69 m, 30 ticks without a plan |
| Full run | `goal` after 198.4 m (9.73 m in reverse), 55.0 s of sim time | `goal` after 233.6 m (49.2 m in reverse), 83.3 s of sim time |

In the full real-time run, the real-time factor was 0.91 to 0.93. The mean command delay was 73 ms of sim time, and the largest delay was 2.07 s.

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

## Record a run

`lattice_loop_gz.record` operates a run of a sweep again and makes a video and still images from a camera behind the vehicle. The run uses the same parameters and lock-step mode. Thus it has the same result as the run of the sweep. On 2026-11-19, the recording of `desktop_hard3_mu0p7_lam0p5_geo1_dyn1_v20_rev0_w10` got to the goal after 166.99 m, the same as in the sweep.

1. On a computer with the distrobox container, operate this command on the host, in the repository. The script operates the recording in the container and makes the video with the `ffmpeg` of the host:

   ```bash
   src/lattice_loop_gz/scripts/record_host.sh results/sweeps/l7_fixed_hard3/runs/desktop_hard3_mu0p7_lam0p5_geo1_dyn1_v20_rev0_w10
   ```

   On a computer without a container, operate `python3 -m lattice_loop_gz.record RUN_DIR` after `source install/setup.bash`.
2. The output is in `results/recordings/desktop_rec_<run>/`:

   | File | Content |
   |---|---|
   | `video.mp4` | H.264, 1280 × 720, 25 frames for each second of sim time. Each frame has the route, the parameters, and the sim time. The last frame stays 3 s with the outcome. |
   | `still_start.jpg`, `still_middle.jpg`, `still_end.jpg` | Three frames of the video |
   | `frames/` | All frames as JPEG |
   | `run.npz`, `summary.json`, `metrics.json`, `run.png`, `launch.log` | The run, as `run_loop.sh` writes it |

The first recording of a run makes a recording world in `worlds_vis/<run>/` (git ignores it): the world of the run, with the same collision heightmap, and a visual mesh of the area of the run (the driven path, the start, and the goal, plus 30 m) with 0.2 m cells. `--color rho` colors this mesh with the worst ρ in the bands of the cost function, and not with the terrain colors: red for lethal cells (ρ < 0.9), amber to yellow for the risk band (0.9 ≤ ρ < 1.5), and green for safe cells (ρ ≥ 1.5). A recording world keeps its colors. For other colors, give a new `--worlds-dir`, for example:

```bash
src/lattice_loop_gz/scripts/record_host.sh results/sweeps/l7_random/runs/desktop_rand4_mu0p5_lam1_geo1_dyn0_v10_rev0_w10 \
    --worlds-dir worlds_vis/desktop_rand4_mu0p5_lam1_geo1_dyn0_v10_rev0_w10_rho --color rho
```

On 2026-11-19, this recording got to the goal after 383.59 m, the same as in the sweep, and gave 3624 frames. `--gui` also opens the Gazebo window and saves a screenshot with the driven path in `gui/` after the run. `python3 -m lattice_loop_gz.visual_world` makes a recording world for a box that you select.

The recording world copies the files of the world of the run in `worlds/`, and Gazebo renders its visual mesh. The worlds of `make_worlds.sh` with a visual mesh (`VISUAL=1`, for terrain grids of 4097 pixels or less) can have a large mesh: `terrain.obj` of `show_ridge_0001` (2501 × 2501 cells) is 3.78 GB, and on 2026-11-21 its recording stopped before the first frame because the computer had too little memory. `--src-worlds DIR` gives another folder for the source world, for example a world with only the collision heightmap (`lattice_loop_gz.collision_world` or `make_worlds.sh` with `VISUAL=0`). On 2026-11-21 these commands made a recording world of 66 MB for `show_ridge_0001`:

```bash
python3 -m lattice_loop_gz.collision_world maps/showcase_2026-11-21/terrain/show_ridge_0001 --output worlds_col --name show_ridge_0001_mu07 --friction 0.7
src/lattice_loop_gz/scripts/record_host.sh results/sweeps/showcase_rho_fixed/runs/desktop_show_ridge_0001_west_east_mu0p7_lam1_rw4 --color rho --src-worlds worlds_col
```

The world of `collision_world` has no padding (2501 pixels), and the world of `terrain_to_world` has padding to 4097 pixels. The recording drove 128.29 m, and the run of the sweep drove 128.28 m.

The camera is part of the box vehicle (`chase_camera:=true`). Gazebo renders it on sim time, so other windows on the screen do not change the video. On 2026-11-19, the recording of the run on `hard3` (34 s of sim time) took about 2 min of wall time and gave 976 frames.

`src/lattice_loop_gz/scripts/x11_capture.sh` records a window of the screen with `ffmpeg`, for example the Gazebo window: `x11_capture.sh start "Gazebo Sim" OUT.mkv PIDFILE`, then `x11_capture.sh stop PIDFILE`. The video has the wall-clock speed, and other windows on top of the Gazebo window are also in the video. In the Gazebo window of the 1 km worlds, the camera follow of the vehicle (`/gui/follow`) did not operate on 2026-11-19.

### Record a run with other settings

`--ssp` adds ssp settings to the settings of the run, for example the tilt check. The run is then not a repeat of the run of the sweep. With `--ssp`, `record_host.sh` needs `--name`. `--color tilt` colors the mesh as `--color rho`, and also colors the cells where the slope is too steep at rest for the tilt margin, with the μ of the world: purple for m < 1, lilac for 1 ≤ m < 1.5. On 2026-11-19 this command recorded `rand11` with the tilt check:

```bash
src/lattice_loop_gz/scripts/record_host.sh results/sweeps/l7_random/runs/desktop_rand11_mu0p5_lam1_geo0_dyn0_v30_rev0_w30 \
    --ssp '{"tilt.enabled": true}' --name desktop_rec_rand11_mu0p5_lam1_geo0_dyn0_v30_rev0_w30_tilt1 \
    --worlds-dir worlds_vis/desktop_rand11_mu0p5_lam1_geo0_dyn0_v30_rev0_w30_tilt --color tilt
```

The visual mesh of a recording world covers only the area of the run of the sweep (its driven path, start, and goal, plus 30 m). With `--ssp`, the vehicle can drive out of this area, and the terrain is then not visible. The collision heightmap stays the same, so the run does not change. On 2026-11-19 this occurred with `rand11_mu0p5_lam1_geo0_dyn0_v30_rev0_w30` and the tilt check: the run of the sweep flipped after 128 m, and the run with the tilt check drove 212 m. For two runs of one route, make one recording world for the two paths with `python3 -m lattice_loop_gz.visual_world` (`--box`), and give it to the two recordings with `--worlds-dir`.

### Two recordings side by side

`src/lattice_loop_gz/scripts/side_by_side.sh` puts two videos side by side in one video, with the `ffmpeg` of the host. Each half is 960 × 540. The shorter video stays on its last frame until the longer video ends. On 2026-11-19 this command made a video of 81 s:

```bash
src/lattice_loop_gz/scripts/side_by_side.sh results/recordings/desktop_rec_rstilts_mu0p5_12_tlam0/video.mp4 \
    results/recordings/desktop_rec_rstilts_mu0p5_12_tlam1/video.mp4 \
    results/recordings/side_by_side/level7_rstilts_mu0p5_12_lambda_t_0_vs_1.mp4
```

### Planned path and gauges

`lattice_loop_gz.overlay` draws on the frames of a recording, from its `run.npz`: the path that the planner published at the tick of each frame (blue, projected into the chase camera, hidden where the vehicle covers it), a label with the setting of the tilt check, a label with the ρ risk setting (`costfield.risk_lambda` and `costfield.risk_weight`), and gauges for the measured speed, the speed cap of the planner (`v_plan`), the speed command of the controller (`v_cmd`, "R" in reverse), the tilt margin ([planner.md](planner.md), "Tilt check"), and ρ at the pose and heading of the vehicle (marks at 0.9 and 1.5). The controller sends a speed command, not a throttle. The path is not hidden behind terrain or rocks. `scripts/overlay_host.sh` operates the module in the container and makes `video_overlay.mp4` in each recording folder with the `ffmpeg` of the host. On 2026-11-19 the script made the videos of 20 recordings in one call, with the folders as arguments, for example:

```bash
src/lattice_loop_gz/scripts/overlay_host.sh results/recordings/desktop_rec_rstilts_mu0p5_12_tlam0 results/recordings/desktop_rec_rstilts_mu0p5_12_tlam1
```

The recorder writes `frames.json` with the sim time of each frame since 2026-11-19, 20:13. For an older recording, the module uses 0.04 s × the frame number ([status.md](status.md), "Tilt check").

## Tilt check

1. Make the slope layer of a dataset. The first run with the tilt check also makes it:

   ```bash
   python3 -m lattice_loop.tilt level7_full
   ```

   On 2026-11-19 this took 19.9 s for `level7_full` ([data.md](data.md), "Slope layer cache").
2. Set `tilt.enabled` to `true`: `ssp_overrides:='{"tilt.enabled": true}'` for `run_loop.sh`, `--ssp '{"tilt.enabled": true}'` for the scripted runner, or `tilt.enabled` in the grid of a sweep ([configuration.md](configuration.md), "Keys of the tilt check").

## Search for routes

`lattice_loop.route_search` finds start and goal pairs where λ = 1 gives a clearly different and shorter path than λ = 0, with `--kind rho` (`costfield.risk_lambda`), `--kind tilt` (`tilt.risk_lambda`, tilt check on), or `--kind both` (the two λ together, tilt check on). The module docstring gives the coarse model. The search uses the area of the routes in `routes.json` plus 60 m. On 2026-11-19, this command took less than 1 min:

```bash
python3 -m lattice_loop.route_search maps/level7 --kind tilt --mu 0.5 --goals 40 --starts 15 --dist 100 250 --top 15 --tag s --write-scenarios
```

More options:

- `--set KEY=VALUE` adds a key to the two settings. You can use it more than one time.
- `--whole-map` searches the whole map without an edge of 10 m. The search also does this if the package has no `routes.json`. If the package has no scenario of its dataset, the search writes `scenarios/<dataset>_rsbase.toml` (the dataset and μ only).
- `--dataset NAME` selects the PRMM dataset of a package with more than one dataset (for example `maps/simran_ds15sep/`). The default is the first dataset by name.
- `--endpoints b` puts the starts and the goals on blocks that are free in setting B. Use it on maps where few blocks are free in setting A. `--b-only` also accepts a pair that only setting B can drive. `--spread M` (default 20 m) is the smallest distance between the starts or between the goals of two candidates.
- `--rank band` puts the candidates in sequence of their band metres: the metres of route B with cells of `tau_min` ≤ ρ < `tau_safe` under the vehicle body. `--min-band M` removes the candidates with less than M band metres.

On 2026-11-21, this command took less than 1 min:

```bash
python3 -m lattice_loop.route_search maps/env1km --kind rho --mu 0.7 --goals 60 --starts 15 --dist 80 220 --top 30 --min-saving 0.02 --rank band --tag band --set tilt.enabled=true --set tilt.risk_lambda=0.5 --set tilt.risk_weight=4.0 --set costfield.risk_weight=0.5 --write-scenarios
```

The output is in `results/route_search/level7_tilts_mu0p5/` for the first command: `pairs.csv`, `candidates.json`, and `routes.png`. `--write-scenarios` writes `maps/level7/scenarios/level7_full_rstilts_mu0p5_<n>.toml` for each candidate. The coarse model has no headings and no turning radius. Thus operate each candidate with the scripted runner or in Gazebo before you use it ([status.md](status.md), "Tilt check", "Route search").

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

For parameter sweeps, use the sweep runner. [sweeps.md](sweeps.md) gives the procedure.

`old/run_all.sh SET [NAME_FILTER]` is a tool of the study of 2026-10. It operates the 12 runs of a set, one after the other: two scenarios, three μ values, with and without rocks. Each run has `max_sim_time_s:=240.0`. The worlds for μ 0.7, 0.5, and 0.3 must exist. With `NAME_FILTER`, the script operates only the runs with this text in their name.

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
old/run_all.sh footprint swne_norocks_mu07
```

On 2026-11-18, this run got to the goal after 146 s of wall time. On that date, the script was in `src/lattice_loop_gz/scripts/`, and the default of `prmm_heading` was `cw_from_y`.

## Scripted runner

The scripted runner tests the planner without ROS and without a vehicle model. A perfect follower moves the pose along each plan, and the planner plans again at the new pose. It stops at each gear change.

1. Operate the runner in `src/lattice_loop`:

   ```bash
   cd src/lattice_loop && python3 -m lattice_loop.scripted terrain_0100_sw_ne && cd ../..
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

To get the files, install Git LFS (`git-lfs`), then do this command in the repository:

```bash
git lfs pull
```

On 2026-11-18 on the desktop computer, the clone had all the Git LFS files. `git lfs pull` gave no error and downloaded no file.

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

The rock survey (`old/rock_survey/rock_cases.py` and `old/rock_survey/rock_survey.py`) drives the vehicle over each rock spike that the PRMM rates passable. Its results are in `results/rock_survey/`. The scripts in `results/` made the reports of [status.md](status.md).

### Reports and diagnostics

Do the steps of "Before you start". Then operate these scripts in the repository. On 2026-11-18 on the desktop computer, each script took less than 1 min.

- To find where a vehicle hit a rock in a run that stopped, do this command. It writes `impact.json` and `impact.png` into the folder of the run:

  ```bash
  python3 results/stop_diagnostics.py results/runs/NAME
  ```

- To make the tables of all runs in `results/runs/` and `results/basic_sim/`, do this command. It writes the tables to the output. `results/tables.md` has the tables of 2026-10-28. Do not write over it:

  ```bash
  python3 results/make_report.py > FILE.md
  ```

- To compare the runs `NAME`, `NAME_lead`, and `NAME_leadyaw` of `docs/history/RESULTS.md`, do this command. `results/rho_point_compare.md` has its output of 2026-11-18:

  ```bash
  python3 old/compare_rho_point.py > FILE.md
  ```

  On 2026-11-18, the script was in `results/`.

`old/compare_paths.py` writes over `results/paths_overview.png`, which git tracks. `old/run_basic_sim.sh` needs `vendor/basic-simulation-planner/config/paths.toml`. On 2026-11-18 on the desktop computer, the file did not exist, and each run of the script stopped with `config/paths.toml is missing`. The `setup.sh` of `ssp` writes the file. It needs a checkout of navigation2.

## Troubleshooting

| Problem | Action |
|---|---|
| The stepper writes `model mrzr_d4 did not appear`, and `create` waits for the service `/world/<name>/create` | Make sure that `GZ_IP` is `127.0.0.1` or not set. `run_loop.sh` uses `127.0.0.1` if the shell does not set `GZ_IP`. For `vehicle_world.launch.py`, do `export GZ_IP=127.0.0.1`. Then start the run again. |
| The launch stops with `... .sdf not found: run src/lattice_loop_gz/scripts/make_worlds.sh` | Make the worlds for this μ. |
| `gz: command not found` | Source `/opt/ros/jazzy/setup.bash`. The `gz` command is in `/opt/ros/jazzy/opt/gz_tools_vendor/bin`. |
| `rclpy` cannot load | Make sure that `which python3` gives `/usr/bin/python3`. |
| A run folder is not there | `run_loop.sh NAME` removed it. Use a new name for each run. |
| The stepper writes that the command of a tick `is not on Gazebo's /cmd_vel` and that it is `still waiting` | The bridge did not send the command of the tick to Gazebo. The stepper does not step without the command. Examine `launch.log` for a stop of `loop_bridge` or `cmd_echo_bridge`. |
| The first ticks are slow | The first search of a run takes some seconds: 4.5 s to 6.5 s on 2026-11-18. |
| Processes stay after Ctrl+C | Find them with `pgrep -af "[g]z sim"`. Stop each process of your run with `kill PID`. |

Do not stop processes with `pkill` while other runs operate. The pattern also finds the processes of the other runs. If you use `pkill -f`, put the first letter of the pattern in brackets, for example `pkill -f "[g]z sim"`. Without the brackets, the pattern also finds the shell of the command.
