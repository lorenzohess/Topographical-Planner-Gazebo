# Status

This page gives the measurements with their dates, the reports that scripts made, the known problems, and the open questions. The configuration of each measurement is in its table.

## Measurements of 2026-11-18

The measurements of this section are from commit `cfc3bd5`. The computer was a laptop with an i5-1135G7 (8 threads) and 23 GB of RAM, with Arch Linux and the jazzy box. The jazzy box is the distrobox container `jazzy`, with Ubuntu 24.04.2, ROS 2 Jazzy, and Gazebo Sim 8.15.0.

All runs used SW→NE (`terrain_0100_sw_ne`), μ 0.7, the default configuration, and `GZ_IP=127.0.0.1`.

| Test | Configuration | Result |
|---|---|---|
| Unit tests of the loop | `python3 -m pytest -q test` | 17 passed |
| Tests of `ssp` | `python3 -m pytest -q tests` in `vendor/basic-simulation-planner` | 38 passed, 1 failed (`test_deterministic`) |
| Two equal runs at the same time | No rocks, `max_sim_time_s:=20`, no bag, no Gazebo log | 361 ticks each. All columns of `run.npz` were equal, but not `plan_time_s` (wall time). The statuses and the paths were equal. Wall time 60 s and 61 s. |
| Speed test | Rocks, `max_sim_time_s:=20`, no bag, no Gazebo log, one run alone | 361 ticks, 53 s of wall time. First search 4.5 s. |
| Full run of the set `footprint` | No rocks, bag and Gazebo log on | Goal after 198.4 m (9.73 m in reverse), 55.0 s of sim time to the goal, 1108 ticks, 146 s of wall time |
| Scripted runner | `--start-mode committed` | Goal after 196.5 m, 798 ticks, 22 s of wall time |
| Bicycle loop | Default configuration | Goal after 197.0 m (9.45 m in reverse), 1087 ticks, 122 s of wall time |
| `make_worlds.sh "" 0.7` | | 48 s of wall time, 424 MB |
| Rate of `/clock` | During the full run, after tick 100 | 875 to 880 messages each second of wall time |
| Rate of `/vehicle/state` | During the full run, after tick 100 | 10.3 messages each second of wall time |

The "ms/tick" lines of the speed test give the mean wall time of all ticks from the first tick:

| Line | Mean of all ticks | Ticks of this interval | Mean of the ticks of this interval |
|---|---|---|---|
| 100 ticks | 207 ms | 1 to 100 | 207 ms |
| 200 ticks | 150 ms | 101 to 200 | 93 ms |
| 300 ticks | 134 ms | 201 to 300 | 102 ms |

CPU use during the full run, in a sample of 5 s after tick 100:

| Process | CPU (percent of one core) |
|---|---|
| `gz_stepper` | 57 % |
| `gz sim` (server) | 56 % |
| `parameter_bridge` (`loop_bridge`) | 20 % |
| `ros2 bag record` | 19 % |
| `planner` | 17 % |
| `run_monitor` | 10 % |
| `perception_stub` | 9 % |
| `controller` | 9 % |

Without `GZ_IP`, three runs on this laptop stopped before the first tick. The laptop was on a WLAN with the address 130.215.170.4. The Gazebo server started, but no other Gazebo process found its services. After 120 s, the stepper wrote `model mrzr_d4 did not appear` and stopped with exit code −6. With `GZ_IP=127.0.0.1`, a second Gazebo process found the 41 services of the world.

## Measurements of 2026-10-29

The user reported these measurements. The computer was a laptop with an i5-1135G7. All runs used μ 0.7. The column "2026-11-18" gives the result of a run of 2026-11-18 with the same scenario.

| Scenario | Result reported by the user | 2026-11-18 |
|---|---|---|
| Gazebo, SW→NE, no rocks | Goal after 198 m (9.7 m in reverse), 55 s of sim time, about 5 min of wall time | Same distances and sim time. Wall time 146 s. |
| Gazebo, SW→NE, rocks | Stuck on a rock at about (70, 52) m | The runs `demo` and `demo2` of commit `cfc3bd5` stopped at (71.5, 52.0) m and (70.4, 52.5) m. |
| Gazebo, NW→SE, rocks | `no_progress`, 16.5 m from the goal | Not operated |
| Bicycle loop, SW→NE | Goal, 147 s of wall time | Goal after 197.0 m (9.45 m in reverse), 122 s of wall time |
| Bicycle loop, NW→SE | `no_progress` | Not operated |
| Scripted runner, SW→NE | Goal after 196.5 m, 78 s of wall time | Goal after 196.5 m, 22 s of wall time |
| Scripted runner, NW→SE | No goal in 4000 ticks | Not operated |
| Time for each tick, SW→NE | About 0.46 s for the first 100 ticks, about 0.13 s after them. The first search takes 6 s to 11 s. | 0.21 s for the first 100 ticks and about 0.1 s after them (speed test with rocks). First search 4.5 s to 6.5 s. |
| Equal runs | Two runs with the same configuration: 361 ticks, all values equal | Same result with two runs at the same time |

## Results of 2026-10-28

[history/RESULTS.md](history/RESULTS.md) gives the results of stages 0 to 5 and of the follow-ups, from a cloud agent. All its runs used `vehicle:=detailed footprint:=point reuse_same_start:=false`. Thus its runs do not use the current defaults.

## Reports from scripts

| Report | Script | Content |
|---|---|---|
| `results/tables.md` | `results/make_report.py` | Tables of the Gazebo runs in `results/runs/*/metrics.json` and of the basic simulation in `results/basic_sim/*.metrics.json` |
| `results/rock_survey/summary.md` | `results/rock_survey/report.py` | Rock survey: 965 straight drives over rock spikes that the PRMM rates passable |
| `results/prmm_heading/basic_sim_compare.md` | `results/prmm_heading/compare_basic.py` | Basic simulation with ρ read in four ways, and the rocks under the tires and the floor |

The folders `results/stage1_slide/`, `results/stage3_bicycle/`, and `results/basic_sim/` have the data of stages 1 and 3 and of the basic simulation. `results/paths_overview.png` shows the driven paths of stage 4.

## Known problems

1. The PRMM rates some rocks that are taller than the ground clearance (0.32 m) as passable. The user reported ρ near 2.2 at these rocks. At the stop of the run `demo` (2026-11-18, rocks), ρ at the heading was 2.97, and the worst ρ was 2.81. A check that uses only the PRMM cannot find these rocks. The rock survey in `results/rock_survey/summary.md` gives more data.
2. On NW→SE, the search window of 20 m selects local goals in dead ends near the goal. The user reported this problem on 2026-10-29.
3. With `footprint:=full`, a tracking error of 0.44 m put a tire on a lethal cell. The user reported this problem on 2026-10-29. The margin of the footprint is 0.1 m. The largest tracking error of the runs of 2026-11-18 was 0.42 m.
4. `gz_stepper` sometimes stops with exit code −6 at shutdown, after the run monitor saved the data. The user reported this problem. On 2026-11-18, the stepper stopped with exit code −6 after `model mrzr_d4 did not appear`.
5. `run_loop.sh` does not set `GZ_IP`. On the WLAN of 2026-11-18, runs without `GZ_IP=127.0.0.1` stopped before the first tick.
6. `run_loop.sh` stops a run after 1800 s of wall time. A run with `max_sim_time_s:=240` has up to 4760 ticks. At a mean of more than 0.378 s for each tick, the script stops this run before its sim-time limit.
7. The loop cannot operate on the Level7 data:
   - `gz_loop.launch.py` accepts only the worlds `terrain_0100_mu<MU>` and `terrain_0100_norocks_mu<MU>`.
   - The planner reads scenarios only from `vendor/basic-simulation-planner/config/scenarios/` and PRMM datasets only from `vendor/prmm/`.
   - The run monitor reads the heightmap of `terrain_0100` at each stop.
8. The run monitor reads ρ for its stop logs with `prmm_heading` `cw_from_y`, also in runs with `prmm_heading:=ccw_from_x`.
9. The planner and the stop logs use one PRMM for the worlds with and without rocks. The PRMM has the rocks.
10. `bicycle_loop.launch.py` does not write the configuration of the run to `summary.json`. Thus the analysis writes its own defaults to `metrics.json`: `rho_point` `rear_axle`, `crop_margin_m` 4.0, and `prmm_heading` `cw_from_y`. The run of 2026-11-18 used `rho_point` `leading` and `crop_margin_m` 10.0.

## Open questions

Each question compares what the code does with an earlier plan. The person who decides selects one of the choices. The code did not change for these questions.

### 1. Scope of the plan cache

- The brief of 2026-11-18 says: if the start node and v_plan did not change, the planner uses a stored result.
- The code does: it keeps the 64 results that it used most recently. The key is the start node, the start mode, and v_plan. If the vehicle returns to an earlier start node, the planner also uses the stored result.
- Effect: the dead-end memory grows during a run. Thus a new search from an earlier node can give another plan than the stored result.
- Choices: keep the code, or keep only the result of the last start node.

### 2. Limit on the log messages of the planner

- The brief of 2026-11-18 says: the planner writes a log message for each start exemption.
- The code does: it writes at most one warning each second of wall time. The same limit applies to the warnings for ticks without a plan.
- Effect: `launch.log` does not show each tick with a start exemption. `/planner/status`, the bag, and `run.npz` have the value of each tick.
- Choices: keep the code, or write a message for each tick.

### 3. Command timeout of the stepper

- The brief of 2026-11-18 says: the stepper steps Gazebo only after `/gz/cmd_vel` shows the command of the tick.
- The code does: after the ack of the controller, the stepper waits at most 5 s of wall time for the command on `/gz/cmd_vel`. After this time, it steps and writes a warning. The wait for the ack has its own limit of 300 s, which includes the planning time.
- Effect: if the bridge is late, the Ackermann plugin uses the command of the previous tick for all or a part of the 50 steps. The run then does not repeat exactly. The stepper counts these ticks only in its last log line. `run.npz` and `summary.json` do not record them. On 2026-11-18, the log of each run gave 0 late ticks.
- Choices: keep the code, record the count in `summary.json`, or stop the run with its own outcome.

### 4. Shape of the full footprint

- The brief of 2026-11-18 says: `footprint:=full` adds the four tires.
- The code does: it uses one rectangle around the body and the four tires.
- Effect: the rectangle also covers the cells between the tires in front of the body and behind it.
- Choices: keep the code, or use one rectangle for each tire.

### 5. Wall-clock limits

- The brief of 2026-11-18 says: the results do not change between computers.
- The code does: four limits use wall time. A search stops after 60 s (`time_cap`). The stepper steps after 5 s without the command echo. The stepper stops the run after 300 s without an ack. `run_loop.sh` stops the run after 1800 s.
- Effect: on a slow computer, a limit can change the result or stop the run. Gazebo stays paused during the work of the nodes. Thus the sim time does not move during a search. A limit in sim time thus does not apply to a search. The expansion limit of a search (300000) does not depend on the computer.
- Choices: keep the code, use only the expansion limit for a search, or mark each run in which a wall-clock limit applied.

### 6. Mean in the "ms/tick" lines

- The brief of 2026-11-18 says: the stepper writes "ms/tick" lines to `launch.log`.
- The code does: each 100 ticks, it writes the mean wall time of all ticks from the first tick. The line also gives the parts of Gazebo and of the nodes.
- Effect: the later lines include the slow first ticks. m_n is the mean on the line at n ticks. The mean of the last 100 ticks is:

  (n × m_n − (n − 100) × m_(n−100)) / 100
- Choices: keep the code, or also write the mean of the last 100 ticks.

### 7. Default start mode of the scripted runner

- The brief of 2026-11-18 says: `--no-reuse` makes the scripted runner search at each tick.
- The code does: the default start mode of the scripted runner is `snapped`. The default of the loop is `committed`. The plan cache applies only to committed starts.
- Effect: without `--start-mode committed`, the scripted runner searches at each tick, and `--no-reuse` changes nothing. In stage 2 of `history/RESULTS.md`, snapped starts on SW→NE did not get to the goal.
- Choices: keep the code, or make `committed` the default of the scripted runner.

### 8. Heading convention of the PRMM

- `history/RESULTS.md` (follow-up) and the notes of the Level7 data say: the heading index of the data is the yaw (`ccw_from_x`).
- The code does: the default is `cw_from_y` (h = ψ = 90° − yaw).
- Effect: the two conventions agree only at yaw 45° and 135°. Along the axes, the planner reads a channel that is 90° away.
- Choices: keep `cw_from_y`, or make `ccw_from_x` the default.

### 9. Gazebo discovery in run_loop.sh

- The code does: `run_loop.sh` keeps the ROS discovery on the local computer, but it does not set `GZ_IP`.
- Effect: on some networks, the Gazebo processes of a run do not find each other, and the run stops before the first tick.
- Choices: keep the code and set `GZ_IP` in the shell, or set `GZ_IP=127.0.0.1` in `run_loop.sh`.

### 10. Level7 data in the loop

- The notes of the Level7 data say: put the PRMM datasets under the PRMM folder and the scenarios in the scenario folder of `ssp`. Then the loop can use them.
- The code does: known problem 7.
- Choices: keep `terrain_0100` only, or change the launch file, the run monitor, and `vendor/` for Level7.

### 11. The status idle

- `PlannerStatus.msg` gives `idle` as a value of `status`.
- The code does: no node publishes `idle`.
- Choices: remove `idle` from the comment, or publish it.

### Questions of 2026-10-28

`history/RESULTS.md` has 15 open questions of 2026-10-28. This table gives the state of the code on 2026-11-18 for each question.

| Question in `history/RESULTS.md` | State of the code on 2026-11-18 |
|---|---|
| 1. Speed reference of the controller | No change: min(v_plan, v_target) |
| 2. Speed noise and model 1b | No change: tolerance of 0.1 m/s |
| 3. Gear changes in the stopping distance | No change: the gear-change rule |
| 4. Steering response | No change: `steer_p_gain` 10 in the loop |
| 5. Lattice turns at full lock | No change: curvature speed limit of the controller |
| 6. PRMM of the world without rocks | No change: known problem 9 |
| 7. WheelSlip | No change |
| 8. Friction pyramid of DART | No change |
| 9. Local map not in the bag | No change |
| 10. `ssp` test `test_deterministic` | No change. It failed on 2026-11-18. |
| 11. Point of the vehicle at which ρ applies | Changed: the footprint check of 2026-10-29 examines all cells under the body |
| 12. Rock spikes rated passable | Known problem 1 |
| 13. Overspeed and the dynamic check at low μ | No change |
| 14. Heading convention of the PRMM | Open question 8 |
| 15. ρ_lg senses only the center line | No change in the PRMM |
