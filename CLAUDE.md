# Instructions for agents

This file is for agents that work in this repository. The pages in `docs/` are the ground truth for the repository. Read [README.md](README.md) and the page of `docs/` for your task before you change a file.

## Environment

ROS 2 and Gazebo are only in a container or on Ubuntu 24.04. On the laptop of 2026-11-18, the host is Arch Linux, and the container is the distrobox container `jazzy`. The Python of the host cannot import `rclpy`. Operate each ROS or Python command of the loop in the container, in the repository:

```bash
distrobox enter jazzy -- bash -c "cd REPOSITORY && source /opt/ros/jazzy/setup.bash && source install/setup.bash && COMMAND"
```

Replace `REPOSITORY` with the absolute path of the repository. Before the first build, leave out `source install/setup.bash`.

## Build and tests

1. Build the workspace:

   ```bash
   colcon build --symlink-install --base-paths src vendor/ros2_simulation/src
   ```

2. Do the unit tests of the loop. The result on 2026-11-21 was `35 passed`:

   ```bash
   cd src/lattice_loop && python3 -m pytest -q test
   ```

3. For a change to `vendor/basic-simulation-planner`, also do the tests of `ssp`. The result on 2026-11-18 was 38 passed and 1 failed (`test_deterministic`):

   ```bash
   cd vendor/basic-simulation-planner && PYTHONPATH=.:../prmmlib/src python3 -m pytest -q tests
   ```

## Runs

- `run_loop.sh` sets `GZ_IP=127.0.0.1` if the shell does not set it. For the other Gazebo commands, do `export GZ_IP=127.0.0.1`. Without it, on some networks, a launch stops with `model mrzr_d4 did not appear`.
- Use a new name for each run. `run_loop.sh NAME` removes `results/runs/NAME` before the run starts. Do not use the names of the runs in `results/runs/` that git tracks.
- For a short test, use `max_sim_time_s:=20 bag:=false gzlog:=false`. This run takes about 1 min of wall time.
- Give `bicycle_loop.launch.py` and `vehicle_world.launch.py` their own ROS domain and Gazebo partition: `ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST ROS_DOMAIN_ID=<n> GZ_PARTITION=<name>`. `run_loop.sh` does this itself.
- Do not stop processes that you did not start. The user can operate runs at the same time as you. Stop your process with `kill PID`.
- If you use `pkill -f`, put the first letter of the pattern in brackets: `pkill -f "[g]z sim"`. Without the brackets, the pattern also stops your own shell.
- Do not operate `make_worlds.sh` while a run operates. The script writes the files of the worlds.
- `colcon build --symlink-install` makes links to the Python files. A change to `src/` while a sweep operates changes the next runs of the sweep. The column `code` of `results.csv` shows the code of each run ([docs/sweeps.md](docs/sweeps.md)).
- The sets `lead`, `rear`, `rear10`, and `leadyaw` of `old/run_all.sh` write over the runs of `docs/history/RESULTS.md` in `results/runs/`.
- `old/` has the tools of the study of 2026-10. [old/README.md](old/README.md) gives them. Do not use them for new work.

## Rules for changes

- Update `docs/` in the same change as the code. A new default value, launch argument, topic, or outcome goes into `docs/configuration.md`, `docs/architecture.md`, or `docs/planner.md`.
- Write a change to `vendor/` in `docs/vendored-code.md`.
- Write the documentation in ASD-STE100 Simplified Technical English. Load the skill `simple-english:simple-english` in strict mode before you write.
- Write a command in the documentation only after you operated it one time.
- Write facts only, with the date of each measurement. Put measurements and problems in `docs/status.md`.
- Do not change the files in `docs/theory/`. Do not remove the `% CLAUDE` markers from the `.tex` files.
- Do not change `docs/history/RESULTS.md`. It is the report of 2026-10-28.
- The user commits and pushes. Do not commit, push, or change the git history.
- Get approval from the user before you remove, move, or rename a file.

## Code map

This table names the files and the functions for each topic of `docs/`.

| Topic | File | Functions and names |
|---|---|---|
| Launch arguments | `src/lattice_loop/lattice_loop/launch_args.py` | `ARGS` |
| Arguments of Gazebo, world selection | `src/lattice_loop_gz/launch/gz_loop.launch.py` | `GZ_ARGS`, `setup` |
| Gazebo server, spawn, bridges | `src/lattice_loop_gz/launch/vehicle_world.launch.py` | `VEHICLES`, `setup` |
| Copy of the world for the loop | `src/lattice_loop_gz/lattice_loop_gz/worlds.py` | `loop_copy`, `flat_world`, `terrain_height` |
| Lock-step and real-time mode | `src/lattice_loop_gz/lattice_loop_gz/stepper.py` | `Stepper.run`, `run_lockstep`, `run_realtime`, `wait_ack`, `wait_cmd`, `wait_model` |
| Configuration of `ssp`, overrides of the loop, heading convention | `src/lattice_loop/lattice_loop/maps.py` | `LOOP_OVERRIDES`, `load_config`, `MapSource.crop`, `yaw_to_psi` |
| Data roots, PRMM cache, cost field without copies | `src/lattice_loop/lattice_loop/maps.py` | `DATA_ROOTS`, `scenario_path`, `prmm_dir`, `gz_terrain_dir`, `MappedPRMM`, `cost_field`, `friction_map` |
| Heuristic on blocks | `src/lattice_loop/lattice_loop/heuristic.py` | `coarse_cost_to_go`, `BlockHeuristic` |
| Planner node | `src/lattice_loop/lattice_loop/planner_node.py` | `PlannerNode`, `try_tick` |
| Planner core (no ROS) | `src/lattice_loop/lattice_loop/planner_core.py` | `LoopPlanner.tick`, `_plan_from`, `_search`, `_start_exempt`, `_advance`, `_remember`, `CropCostField`, `LoopCostField` |
| Footprint check | `src/lattice_loop/lattice_loop/footprint.py` | `make`, `rect`, `attach`, `table`, `lethal` |
| Perception stub | `src/lattice_loop/lattice_loop/perception_stub_node.py` | `PerceptionStub` |
| Controller | `src/lattice_loop/lattice_loop/pure_pursuit.py`, `controller_node.py` | `TrackerParams`, `PathTracker.update`, `gear_runs`, `curvature_limit` |
| QoS and conversions | `src/lattice_loop/lattice_loop/ros_conv.py` | `TICK`, `declare`, `path_to_msg` |
| Run monitor | `src/lattice_loop/lattice_loop/run_monitor.py` | `COLUMNS`, `RunMonitor.check`, `log_stop`, `save` |
| Analysis | `src/lattice_loop/lattice_loop/analyze.py` | `metrics`, `plot`, `table` |
| Parameter sweeps | `src/lattice_loop_gz/lattice_loop_gz/sweep.py`, `sweep_report.py`, `sweep_plots.py`, `sweeps/*.toml` | `plan_runs`, `launch_args`, `Sweep.prepare`, `Sweep.one`, `mark_frontier`, `report`, `make_plots` |
| Scenarios from `routes.json` | `src/lattice_loop/lattice_loop/routes.py` | `write_scenarios` |
| World without a visual mesh (1 km maps) | `src/lattice_loop_gz/lattice_loop_gz/collision_world.py` | `build` |
| Tilt check: slope layer, margin, tables of the primitives | `src/lattice_loop/lattice_loop/tilt.py` | `fit_slopes`, `MappedTilt`, `margins`, `Params`, `attach`, `check`, `static_blocked` |
| Search for routes where λ changes the path | `src/lattice_loop/lattice_loop/route_search.py` | `Model`, `descend`, `main` |
| Recordings: chase camera, recording worlds | `src/lattice_loop_gz/lattice_loop_gz/record.py`, `visual_world.py`, `overlay.py`, `scripts/record_host.sh`, `scripts/overlay_host.sh`, `scripts/side_by_side.sh`, `urdf/mrzr_box.urdf.xacro` (`chase_camera`) | `FrameWriter`, `build`, `write_mesh`, `overlay`, `project` |
| Scripted runner | `src/lattice_loop/lattice_loop/scripted.py` | `run`, `main` |
| Bicycle stand-in | `src/lattice_loop/lattice_loop/bicycle_sim.py` | `BicycleSim.integrate`, `run` |
| prmmviz bridge | `src/lattice_loop/lattice_loop/prmmviz_bridge.py` | `PrmmvizBridge.tick`, `outline` |
| Import of `ssp` and `prmmlib` | `src/lattice_loop/lattice_loop/vendor.py` | `repo_root`, `add_paths` |
| Box vehicle | `src/lattice_loop_gz/urdf/mrzr_box.urdf.xacro` | |
| Changes in `ssp` | `vendor/basic-simulation-planner/ssp/costfield.py`, `search.py`, `lattice.py`, `server.py` | `CostField.set_speed`, `CostField.interp_params`, `plan(escape_cf=...)`, `trace_cells(offset_m=...)`, `MotionTable(front_m, rear_m)`, `MotionTable.rev_bins`, `MotionTable.all_batches` |

## Data

| Data | Folder |
|---|---|
| Terrain and PRMM of `terrain_0100` | `vendor/terrain/terrain_0100`, `vendor/prmm/terrain_0100` |
| Scenarios | `vendor/basic-simulation-planner/config/scenarios/` |
| Lattice cache | `vendor/basic-simulation-planner/cache/lattice/` |
| Level7 data | `level7_crops_2026-11-12/` |
| Other maps (data roots) | `maps/<name>/` with `prmm/`, `terrain/`, `scenarios/` |
| PRMM cache (memory-mapped) | `cache/prmm/<dataset>/` (git ignores it) |
| Slope layer cache | `cache/tilt/<dataset>_r<r_fit>/` (git ignores it) |
| Nav2 lattice generator | `cache/nav2/` (git ignores it), docs/setup.md "Lattice generator" |
| Route search | `results/route_search/<package>_<kind>_mu<mu>/` |
| Worlds | `worlds/` (git ignores it) |
| Runs | `results/runs/` |
| Sweeps | `results/sweeps/<name>/` |
| Recordings | `results/recordings/<name>/`, recording worlds in `worlds_vis/` (git ignores it) |
| Collision-only source worlds for recordings (`record.py --src-worlds`) | `worlds_col/` (git ignores it) |
