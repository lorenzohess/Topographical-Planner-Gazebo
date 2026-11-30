# Parameter sweeps

This page tells how to operate a parameter sweep of the Gazebo loop and how to read its results. The sweep runner is `src/lattice_loop_gz/lattice_loop_gz/sweep.py`. The table and the report come from `src/lattice_loop_gz/lattice_loop_gz/sweep_report.py`.

## Modes

A sweep has one of two modes.

| Mode | Runs | Result |
|---|---|---|
| `fixed` | Each route of the spec (a fixed start and a fixed goal) with each point of the grid (full factorial) | The frontier candidates of each route and each friction μ |
| `random` | The frontier candidates of a `fixed` sweep (`candidates_from`) on other routes (random starts and goals). Each candidate uses the μ of its frontier. | How well the candidates generalize |

A candidate is one set of values of the grid parameters.

## Frontier candidates

In `fixed` mode, the report finds the frontier for each route and each μ. It uses only the runs that reach the goal. A run is a frontier candidate if no other run of the same route and μ dominates it on these three criteria. For each criterion, a lower value is better.

| Criterion | Metric |
|---|---|
| Path length | `driven_m` |
| Risk exposure | `risk_exposure_m` |
| Planning time | `plan_time_p95_s` |

Run b dominates run a if b is as good as a or better on all three criteria, and better on one criterion or more.

## Metrics of each run

`lattice_loop.analyze` writes `metrics.json` for each run. `results.csv` has these columns, plus the parameters of the run.

| Column | Meaning |
|---|---|
| `outcome` | `goal`, `no_path`, `limit` (the search got to its expansion limit), `stuck`, `no_progress`, `flipped`, `timeout`, `interrupted`, `running`, or `failed` ([planner.md](planner.md), "Run monitor"). `interrupted`: the launch stopped before an outcome, for example at the wall-time limit. Since 2026-11-27, a run whose search is at its limit for 3 s gets `limit` before the wall-time limit (`limit_streak_s`, [configuration.md](configuration.md)). `running`: the launch was killed at the wall-time limit, and `summary.json` is the last checkpoint of the run monitor (each 200 ticks). `failed`: the run had no ticks in two attempts (Gazebo or a node did not start); the other columns are empty. |
| `driven_m` | Path length: the distance that the vehicle drove |
| `relative_length` | `driven_m` divided by the shortest `driven_m` of the reference runs with the same route, speed, and μ. In `fixed` mode, the reference runs are the frontier candidates. In `random` mode, they are all runs that reach the goal. |
| `time_to_goal_s` | `driven_m` divided by the speed of the planner (`vehicle.speed_kmh`). Only for the runs that reach the goal. |
| `sim_time_to_goal_s` | Sim time from the first tick to the goal |
| `risk_exposure_m` | The integral of φ(ρ) ds along the driven path. ρ is at the heading of the vehicle, at the center of the rear axle, each 0.1 m. φ = clamp((τ_safe − ρ) / (τ_safe − τ_min), 0, 1)^p is the risk term of the cost of `ssp`. φ does not change with `risk_lambda`. |
| `min_rho_heading` | The lowest ρ on the driven path |
| `length_rho_lt_1_m` | The driven length on cells with ρ < 1 |
| `slide_roll_m` | The driven length where \|v × yaw rate\| > min(μ g, a_y^T): the vehicle slides (model 2) or rolls over (model 3) |
| `tilt_margin_min` | The smallest tilt margin m on the driven path ([planner.md](planner.md), "Tilt check"), with the measured pose, v, and yaw rate. Also when the planner did not use the tilt check. |
| `tilt_lethal_m`, `tilt_risk_m` | The driven length with m < 1 (the vehicle slides or tips) and with m < `tilt.m_safe` |
| `tilt_exposure_m` | The integral of r(m) ds along the driven path, the tilt risk term without its weight |
| `max_roll_deg`, `max_pitch_deg` | The largest roll and pitch that Gazebo measured |
| `roll_err_rms_deg`, `pitch_err_rms_deg` | RMS of the roll and pitch that the slope layer predicts at the rear-axle center minus the measured values, at less than 3 m/s |
| `sideslip_m` | The driven length with a measured lateral speed \|vy\| > 0.5 m/s |
| `tilt_enabled`, `tilt_risk_lambda` | The settings of the tilt check of the run |
| `plan_time_mean_s`, `plan_time_p95_s`, `plan_time_max_s` | Wall time of the searches of a tick. 20 Hz needs 0.05 s or less. |
| `reverse_m` | The driven length in reverse |
| `gear_changes` | The number of gear changes |
| `dead_end_rejections` | The number of window-edge nodes that the dead-end check rejected, for all searches |
| `final_goal_distance_m` | Distance from the vehicle to the goal at the end of the run |
| `wall_s` | Wall time of the run |
| `frontier` | `True` for a frontier candidate |
| `code` | Hash of the files of the code when the run started: the Python files and the `.xacro` files of `src/`, the Python files of `ssp`, the TOML files in `vendor/basic-simulation-planner/config/` (not `paths.toml`), and the scenario file of the run. Since 2026-11-27; before, the hash had only the Python files, and the runner calculated it one time when the sweep started. |

## Spec file

A sweep is a TOML file in `sweeps/`. The repository has these specs:

| File | Mode | Runs |
|---|---|---|
| `sweeps/l7_smoke.toml` | `fixed` | 4 runs on `level7_full_hard3`, a test of the harness |
| `sweeps/l7_fixed_hard3.toml` | `fixed` | 648 runs on `level7_full_hard3` |
| `sweeps/l7_random.toml` | `random` | The candidates of `l7_fixed_hard3` on `level7_full_rand1` to `level7_full_rand20` |

| Key | Meaning |
|---|---|
| `name` | Name of the sweep. The output folder is `results/sweeps/<name>/`. |
| `mode` | `fixed` or `random` |
| `routes` | Scenario names |
| `workers` | Number of runs at the same time (default 2) |
| `seed` | Seed of the run order. The runner shuffles the runs. Thus a sweep that is not complete has runs from all of the grid. |
| `candidates_from` | `random` mode: the name of the `fixed` sweep. The runner reads its `frontier.json`. |
| `[fixed]` | Parameters with the same value in each run |
| `[grid]` | `fixed` mode: a list of values for each parameter |

A key with a dot (for example `"costfield.risk_lambda"`) is a setting of `ssp`. The runner gives these settings to the nodes in the launch argument `ssp_overrides`. A key without a dot (for example `mu` or `window_m`) is a launch argument of `gz_loop.launch.py`. By default, the runs have `bag:=false` and `gzlog:=false`.

The grid of `l7_fixed_hard3`:

| Parameter | Values |
|---|---|
| `mu` | 0.3, 0.5, 0.7 |
| `costfield.risk_lambda` | 0, 0.5, 1 |
| `costfield.geometric_check` | true, false |
| `costfield.dynamic_check` | true, false |
| `vehicle.speed_kmh` | 10, 20, 30 |
| `planner.allow_reverse` | true, false |
| `window_m` | 10, 30, 60 |

All runs of the three specs have `planner.max_expansions = 5000`, not the default of 300000. A search of 5000 expansions takes about 2.5 s on Level7. The same limit for all configurations gives the same search budget to each configuration.

### Frontier criteria

By default, the frontier uses three criteria: `driven_m`, `risk_exposure_m`, and `plan_time_p95_s`. The key `frontier` of a spec gives other criteria, for example `frontier = ["driven_m", "risk_exposure_m", "tilt_exposure_m", "plan_time_p95_s"]` in `sweeps/e1_fixed_hard.toml`. A run without one of the criteria in its `metrics.json` is not a frontier candidate, for example a run before the tilt metrics (2026-11-19).

`report.md` gives the criteria of the spec. If the runs have tilt metrics, the tables of the frontier candidates have the columns "tilt exp." (`tilt_exposure_m`) and "min tilt m" (`tilt_margin_min`), and the table of the goal rate has the mean tilt exposure of the runs that reach the goal and have tilt metrics. If the criteria have `tilt_exposure_m`, the y-axis of `plots/frontier_<route>.png` is the tilt exposure, not the ρ risk exposure.

## Limits of each run

| Limit | Value |
|---|---|
| `max_sim_time_s` | 60 s + 3 × (the straight distance from the start to the goal) / (the speed of the planner) |
| Wall time | 3 × `max_sim_time_s` + 180 s (`WALL_TIMEOUT` of `run_loop.sh`) |
| ROS domain | 91 + the number of the worker |

If a run has no ticks (Gazebo or a node did not start), the runner tries the run one more time. If the second attempt also has no ticks, the run has the outcome `failed` in `results.csv`. When the sweep starts again, the runner operates the run again.

## Operate a sweep

Operate the commands in the container, in the repository, after `source install/setup.bash`. Make the worlds of the dataset of the routes for each μ of the grid before the sweep ([operation.md](operation.md), "Make the worlds").

1. Examine the runs of the spec:

   ```bash
   python3 -m lattice_loop_gz.sweep sweeps/l7_fixed_hard3.toml --dry-run
   ```

2. Start the sweep:

   ```bash
   python3 -m lattice_loop_gz.sweep sweeps/l7_smoke.toml
   ```

3. To stop the sweep, push Ctrl+C. The runner stops only its own runs. `run_loop.sh` sends the signal to the launch, which stops in a few seconds. To continue the sweep, start the same command again. The runner does not operate a run again if the run has `sweep_run.json`. A run that the sweep stopped has no `sweep_run.json`, thus the runner operates it again (since 2026-11-27; before, the runs continued to their end after Ctrl+C, and they were not in `results.csv` after the resume).

4. To write the table and the report again from the runs:

   ```bash
   python3 -m lattice_loop_gz.sweep sweeps/l7_smoke.toml --report
   ```

5. After the `fixed` sweep, operate the `random` sweep. It reads `results/sweeps/l7_fixed_hard3/frontier.json`.

6. To make the figures of a sweep in `results/sweeps/<name>/plots/`:

   ```bash
   python3 -m lattice_loop_gz.sweep_plots results/sweeps/desktop_smoke_b
   ```

   | Figure | Content |
   |---|---|
   | `frontier_<route>.png` | Path length and risk exposure of the runs that reach the goal, one panel for each μ. The color is the planning time p95. A red ring shows a frontier candidate. |
   | `paths_<route>.png` | The driven paths of the frontier candidates over the worst ρ of the map |
   | `goal_rate.png` | The goal rate for each value of each grid parameter |
   | `outcomes.png` | The outcomes for each value of each grid parameter |
   | `plan_time.png` | The planning time p95 of the runs for each window, with the checks on and off (from the grid or from `[fixed]`), and the line of 50 ms (20 Hz) |

   On 2026-11-19, the command took about 10 s for the 6 runs of `desktop_smoke_b`.

Other flags: `--workers N` (number of runs at the same time), `--limit N` (operate N runs that are not done, then stop), `--no-plot` (no `run.png`).

## Output

| File in `results/sweeps/<name>/` | Content |
|---|---|
| `spec.toml` | A copy of the spec |
| `plan.json` | All runs, in the order of the runner |
| `runs/desktop_<route>_<tag>/` | The folder of each run, as `run_loop.sh` writes it, plus `sweep_run.json` (the parameters, the wall time, the code hash, and `failed` for a run without ticks). The runner writes `sweep_run.json` when the run is done. |
| `results.csv` | One row for each run. The runner writes it again after each run. |
| `progress.json` | Runs done, runs in total, and the time left |
| `sweep.log` | One line for each run |
| `frontier.json` | `fixed` mode: the frontier candidates, for a `random` sweep |
| `report.md` | Outcomes for each route, goal rate for each parameter value, the frontier candidates (`fixed`), or the results of each candidate (`random`) |

The tag of a run folder has the short names and the values of the grid parameters: `mu`, `lam` (`risk_lambda`), `geo`, `dyn`, `v` (km/h), `rev`, `w` (`window_m`), `tilt` (`tilt.enabled`), `tlam` (`tilt.risk_lambda`), `rw` (`costfield.risk_weight`), and `trw` (`tilt.risk_weight`). For example `desktop_hard3_mu0p7_lam1_geo1_dyn1_v20_rev1_w10`. `<route>` is the scenario name without the dataset name. If two routes of a spec then have the same name (routes of different datasets), `<route>` is the full scenario name.

## Code changes during a sweep

`colcon build --symlink-install` makes links to the Python files. Thus a change to a file of `src/` changes the next runs of a sweep that operates. The column `code` of `results.csv` shows which runs used which code. A sweep that continues after 2026-11-27 with runs from before has two values in `code`, because the hash has more files since then.
