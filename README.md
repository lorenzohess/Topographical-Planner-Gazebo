# Topographical Planner in Gazebo

This repository has the state-lattice planner on the PRMM in a closed loop with Gazebo Harmonic, on ROS 2 Jazzy. The PRMM (Passability Ratio Mobility Map) is a map of the passability ratio ρ for each cell and each heading. The planner is `ssp`, in `vendor/basic-simulation-planner`. The loop imports it and does not copy it. The vehicle is an MRZR: a box body on four wheels (the default), or the detailed model of the teammate.

The loop is the set of nodes in `src/`: perception stub, planner, controller, stepper, and run monitor. In the default step mode `lockstep`, Gazebo stays paused. At each tick, the stepper advances Gazebo by 50 ms of sim time. Then the nodes plan and control on the new state. Thus the planning time does not add sim time. With `step_mode:=realtime`, Gazebo operates at real time, and the planning time adds sim time.

```
Gazebo ──▶ stepper ──▶ perception stub ──▶ planner ──▶ controller ──▶ Gazebo
```

Figure 1. The loop. Legend: each arrow is the data of one tick, from one part to the next. [docs/architecture.md](docs/architecture.md) gives the topics.

## Quick start

This procedure is for a computer with the installation of [docs/setup.md](docs/setup.md). Do the steps in the shell of the container, or on Ubuntu 24.04, in the repository.

1. Source ROS:

   ```bash
   source /opt/ros/jazzy/setup.bash
   ```

2. Build the workspace:

   ```bash
   colcon build --symlink-install --base-paths src vendor/ros2_simulation/src
   ```

3. Source the workspace:

   ```bash
   source install/setup.bash
   ```

4. Make the two worlds for μ 0.7:

   ```bash
   src/lattice_loop_gz/scripts/make_worlds.sh "" 0.7
   ```

5. Keep the Gazebo discovery on the local computer:

   ```bash
   export GZ_IP=127.0.0.1
   ```

6. Operate one run of 20 s of sim time, with the name `first_run`:

   ```bash
   src/lattice_loop_gz/scripts/run_loop.sh first_run terrain_0100_sw_ne 0.7 false max_sim_time_s:=20 bag:=false gzlog:=false
   ```

7. Examine the results in `results/runs/first_run/`. `run.png` shows the driven path and the plans. `summary.json` gives the outcome.

For a run of 20 s, the outcome is `timeout` after 361 ticks. To open the Gazebo window, add `gui:=true`.

## Pages

| Page | Type | Content |
|---|---|---|
| [docs/setup.md](docs/setup.md) | Procedure | Requirements, installation on Ubuntu 24.04, on Ubuntu 22.04 with a container, and on other Linux, and the speed test |
| [docs/operation.md](docs/operation.md) | Procedure | Worlds, runs, the Gazebo window, prmmviz, batch runs, scripted runner, bicycle loop, replay, other tools, troubleshooting |
| [docs/sweeps.md](docs/sweeps.md) | Procedure and reference | Parameter sweeps: modes, frontier candidates, metrics, spec files, operation, and output |
| [docs/configuration.md](docs/configuration.md) | Reference | Each launch argument and node parameter, with its default value |
| [docs/architecture.md](docs/architecture.md) | Reference | Packages, nodes, topics, messages, the sequence of a tick, QoS, and launch files |
| [docs/planner.md](docs/planner.md) | Explanation and reference | Perception stub, search, start of the search, speed rule, footprint check, plan cache, controller, and run monitor |
| [docs/data.md](docs/data.md) | Reference | Terrains, PRMM datasets, scenarios, worlds, grid layout, heading convention, vehicle, and the files of a run |
| [docs/vendored-code.md](docs/vendored-code.md) | Reference | The folders of `vendor/` and each change to them |
| [docs/status.md](docs/status.md) | Reference | Measurements with their dates, reports, known problems, and open questions |
| [docs/tasks.md](docs/tasks.md) | Reference | Tasks for later work |
| [docs/theory/README.md](docs/theory/README.md) | Reference | The three presentations of the literature review, with their topics |
| [docs/history/RESULTS.md](docs/history/RESULTS.md) | History | The results of the cloud agent of 2026-10-28 |
| [docs/deploy-brief.md](docs/deploy-brief.md) | Procedure for an agent | Installation of the loop on the Ubuntu 22.04 desktop computer |
| [docs/handoff-2026-11-18.md](docs/handoff-2026-11-18.md) | Reference | State of the repository after the documentation task, and the open items |
| [old/README.md](old/README.md) | Reference | The tools of the study of 2026-10 |
| [CLAUDE.md](CLAUDE.md) | Procedure for agents | Environment, build, tests, and the rules for changes |

## Layout

| Folder | Content |
|---|---|
| `src/lattice_loop_msgs` | The messages of the loop |
| `src/lattice_loop` | The nodes without Gazebo, the bicycle stand-in, the analysis, the scripted runner, and the unit tests |
| `src/lattice_loop_gz` | The box vehicle, the Gazebo launch files, the stepper, the slide test, the rock survey, and the run scripts |
| `vendor/` | The planner `ssp`, `prmmlib`, the data of `terrain_0100`, and the package of the teammate |
| `level7_crops_2026-11-12/` | The Level7 data: terrains, PRMM datasets, and scenarios |
| `results/` | Runs, reports, and the scripts that made the reports |
| `docs/` | The documentation |
| `worlds/` | The Gazebo worlds. Git ignores this folder. |
