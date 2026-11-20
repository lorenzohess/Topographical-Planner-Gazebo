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

## Measurements of 2026-11-18 on the desktop computer

The computer was the desktop computer with an i5-7600K, 16 GB of RAM, and an RTX 2080 Ti, with Ubuntu 22.04 and the distrobox container `jazzy` (Ubuntu 24.04.5, ROS 2 Jazzy, Gazebo Sim 8.15.0). All runs used SW→NE, μ 0.7, and `GZ_IP=127.0.0.1`.

| Test | Configuration | Result |
|---|---|---|
| Unit tests of the loop | `python3 -m pytest -q test` | 17 passed |
| `make_worlds.sh "" 0.7` | | 32 s of wall time, 424 MB |
| Speed test | Rocks, `max_sim_time_s:=20`, no bag, no Gazebo log | 361 ticks, 42 s of wall time. Lines: 201 ms (Gazebo 33, nodes 168), 128 ms (Gazebo 32, nodes 95), 109 ms (Gazebo 32, nodes 77). |
| Speed test after the change of the "ms/tick" lines | The same, without `GZ_IP` in the shell | 361 ticks, 40 s of wall time. Means of the last 100 ticks: 200 ms, 54 ms, 68 ms. |
| Full run, no rocks | Default configuration, before the change of the step modes | Goal after 198.4 m (9.73 m in reverse), 55.0 s of sim time to the goal, 98 s of wall time |
| Full run, no rocks, `step_mode:=lockstep` | After the change of the step modes | All columns of `run.npz`, the statuses, and the paths were equal to the full run before the change, but not `plan_time_s` (wall time) |
| Full run, no rocks, `step_mode:=realtime` | After the change of the step modes | Goal after 233.6 m (49.2 m in reverse), 83.3 s of sim time to the goal. Real-time factor 0.91 to 0.93. |
| Bicycle loop | Default configuration | Goal after 197.0 m (9.45 m in reverse) |
| First search of a run | Runs without a time limit | 4.5 s to 4.7 s. The slowest later search was 1.42 s. |

## Measurements of the map size, 2026-11-18, desktop computer

The desktop computer has an Intel Core i5-7600K (4 cores) and 16 GB of memory.

Gazebo only, without the nodes of the loop: the box vehicle drove with a constant command on test worlds, unpaused, with real-time factor 0. The test worlds had the heights of `terrain_0100_norocks`, mirror-tiled to the size of the world, with 0.1 m cells. They had only the collision heightmap and no visual mesh. The values are from sim time 5 s to 35 s.

| Heightmap | Size | Load time | Memory of `gz sim` | Wall time for each 50 ms of sim time |
|---|---|---|---|---|
| 1025 × 1025 | 102 m | 1.0 s | 163 MB | 22.7 ms |
| 2049 × 2049 | 205 m | 1.0 s | 175 MB | 22.5 ms |
| 4097 × 4097 | 410 m | 1.0 s | 223 MB | 22.7 ms |
| 8193 × 8193 | 819 m | 1.5 s | 415 MB | 22.8 ms |
| 10001 × 10001 | 1000 m | 1.5 s | 541 MB | 21.8 ms |

- The time for each step does not change with the size of the heightmap. Gazebo accepted 10001 × 10001, which is not 2^n + 1.
- In each world, `base_link` was 0.30 m to 0.36 m above the height of `heights.npy` at the end pose. Thus the collision surface agrees with the heights.
- The same test on `terrain_0100_mu07` (rocks) gave 32.7 ms for each 50 ms. The vehicle hit a rock after about 7 m.
- The visual mesh `terrain.obj` of `terrain_0100` (100 m, 0.1 m) has 208 MB.

The full-map parts of the planner, at the start of a run (one process):

| Dataset | Cells | Load of the PRMM | `CostField` | `cost_to_go` (heuristic) |
|---|---|---|---|---|
| `terrain_0100` | 1000 × 1000 | 0.0 s | 0.1 s, 180 MB peak | 0.6 s, 447 MB peak |
| `level7_c400` | 4001 × 4001 | 0.1 s | 2.5 s, 1950 MB peak | 21.6 s, 5973 MB peak |

The PRMM of `level7_c400` has 12 channels of float32: 64 MB for each channel, 768 MB in total. The perception stub, the planner, and the run monitor each load the PRMM.

Full run `desktop_prof_swne2` (SW→NE, no rocks, lock-step, no other run at the same time): goal after 139.0 m, 34.5 s of sim time, 58 s of wall time. After the first 100 ticks, each tick took 63 ms to 68 ms: Gazebo 29 ms to 31 ms, the nodes 34 ms to 37 ms. CPU time of the processes in the run: `gz sim` 25 s, planner 21 s, `gz_stepper` 9 s, the bridge of `/clock` 7 s, perception stub 5 s, run monitor 5 s, controller 4 s. The 54 searches took 5.2 s of the 21 s of the planner. The earlier run `desktop_ccw_swne_norocks` (85 s of wall time) had a second Gazebo server on the computer at the same time.

## Measurements of 2026-11-19, desktop computer, 1 km maps and sweeps

The desktop computer has an i5-7600K (4 cores) and 16 GB of memory. The maps are in [data.md](data.md), "Maps of 1 km × 1 km". The worlds of `level7_full` have no visual mesh and a heightmap of 9691 × 9691 pixels at 0.1 m.

The unit tests of the loop gave `21 passed` (with the new file `test/test_crops_routes.py`).

Scripted runner on `level7_full_hard3` (μ 0.7, the default configuration, one process alone unless the table tells otherwise):

| Configuration | Result |
|---|---|
| Default, first process (it wrote the PRMM cache of 5.3 GB) | Goal after 166.53 m, 619 ticks, 30 s of wall time. Heuristic 1.5 s. Search mean 7.1 ms, p95 7.8 ms. Mean 14.8 expansions, max 35. The same distance as `level7_c400_hard3` on 2026-11-18. |
| `--window 60`, λ 1, 30 km/h, checks on (3 processes at the same time) | Goal after 167.38 m. Search mean 22 ms, p95 56 ms. Mean 55 expansions, max 306. |
| `--window 60`, λ 1, 30 km/h, geometric and dynamic checks off (3 processes) | Goal after 166.13 m. Search mean 66 ms, p95 95 ms. Mean 190 expansions, max 693. |
| `--window 10`, 10 km/h, checks off, no reverse (3 processes) | Goal after 165.72 m. Search mean 9.4 ms, p95 13.7 ms. Mean 34 expansions, max 54. |
| Crops as bounds only (`send_layers` false), default | Goal after 166.53 m, the same expansions as with the layers |
| Crops as bounds only, `--window 60`, λ 1, 30 km/h | Goal after 167.38 m, the same expansions as with the layers |

On these runs, the searches with the checks off had about 3.5 times the expansions of the searches with the checks on. One expansion took about 0.4 ms to 0.6 ms in the Level7 runs of 2026-11-18. Thus 5000 expansions (the limit of the sweeps) take about 2.5 s.

Gazebo runs of the sweep runner on `level7_full_hard3`, μ 0.7, rocks, `planner.max_expansions` 5000 (sweeps `l7_smoke` and `desktop_smoke_b`). All 10 runs got to the goal after 166.7 m to 167.0 m. The times are the means of the "ms/tick" lines at 600 ticks.

| Perception stub | Runs at the same time | `window_m` | Time for each tick | Gazebo | Nodes | Wall time of the run |
|---|---|---|---|---|---|---|
| Layers in the message | 2 | 10 | 83 ms | 37 ms | 46 ms | 74 s |
| Layers in the message | 2 | 60 | 226 ms to 238 ms | 37 ms to 39 ms | 189 ms to 200 ms | 170 s to 173 s |
| Bounds only | 2 | 10 | 54 ms | 39 ms | 15 ms | 56 s |
| Bounds only | 3 | 10 | 61 ms to 74 ms | 44 ms to 51 ms | 17 ms to 23 ms | 61 s to 70 s |
| Bounds only | 3 | 30 | 75 ms to 78 ms | 47 ms to 49 ms | 28 ms to 29 ms | 74 s |
| Bounds only | 3 | 60 | 86 ms to 93 ms | 45 ms to 48 ms | 41 ms to 44 ms | 79 s to 85 s |

With the layers in the message and `window_m` 60, the perception stub wrote "crop + publish took" 90 ms to 120 ms in each tick. With 3 runs at the same time, the 6 runs of `desktop_smoke_b` took 2.6 min of wall time in total, 26 s for each run. During the sweep `l7_fixed_hard3` with 3 runs, the computer had 6.3 GB of free memory.

Scripted runner on `level7_full_hard3`, μ 0.7, `--window 60`, 10 km/h, λ 0.5, geometric check off, at the same time as the sweep `l7_fixed_hard3` (3 runs), at low priority (`nice -n 19`), 200 ticks:

| `planner.max_expansions` | Result |
|---|---|
| 20000 | The first search stopped at the limit (`expansion_cap`) after 6.8 s. No motion. |
| 100000 | 21 searches, all `frontier`. Mean 17689 expansions, max 21024. Mean 6.5 s, max 7.4 s for each search. 26.6 m in 200 ticks. |

Thus with the geometric check off, 10 km/h, and `window_m` 60, a search needs about 20000 expansions. This is about 130 times the time of a search at 20 Hz (50 ms).

The ρ values of `level7_full` (PRMM cache, 2026-11-19), as fractions of the cells:

| Area | Layer | ρ < 0.9 | 0.9 ≤ ρ < 1.5 | ρ ≥ 1.5 |
|---|---|---|---|---|
| Around `hard3` (x 500 m to 660 m, y 390 m to 520 m) | worst | 0.027 | 0.006 | 0.966 |
| Around `hard3` | best_ub | 0.002 | 0.003 | 0.995 |
| All the map (each 7th cell) | worst | 0.234 | 0.010 | 0.756 |
| All the map | best_ub | 0.190 | 0.005 | 0.805 |

The risk term φ is more than 0 only for 0.9 ≤ ρ < 1.5 (`tau_min`, `tau_safe`). Few cells of Level7 have these values. Thus `risk_lambda` and the risk exposure change little on Level7. In the first 286 runs of `l7_fixed_hard3`, 285 runs had a risk exposure of 0, and the lowest ρ on a driven path was 1.44.

## Sweep l7_fixed_hard3, 2026-11-19

The sweep runner operated the 648 runs of `sweeps/l7_fixed_hard3.toml` (route `level7_full_hard3`, rocks, `planner.max_expansions` 5000) with 3 runs at the same time, from 01:27 to 07:52 (6.4 h, 36 s of wall time for each run). No run needed a second attempt. The report is `results/sweeps/l7_fixed_hard3/report.md`, the figures are in `results/sweeps/l7_fixed_hard3/plots/`.

| Outcome | Runs |
|---|---|
| `goal` | 570 (88 %) |
| `limit` | 42 |
| `no_progress` | 24 |
| `no_path` | 12 |

Goal rate and planning time for each parameter value (each value has 216 runs, or 324 runs for the parameters with two values):

| Parameter | Goal rate | Runs with planning time p95 ≤ 50 ms |
|---|---|---|
| μ 0.3 / 0.5 / 0.7 | 85 % / 89 % / 90 % | 44 % / 54 % / 56 % |
| `risk_lambda` 0 / 0.5 / 1 | 88 % / 88 % / 88 % | 52 % / 51 % / 51 % |
| `geometric_check` off / on | 82 % / 94 % | 44 % / 59 % |
| `dynamic_check` off / on | 91 % / 85 % | 52 % / 51 % |
| `speed_kmh` 10 / 20 / 30 | 83 % / 97 % / 83 % | 50 % / 59 % / 45 % |
| `allow_reverse` off / on | 88 % / 88 % | 55 % / 48 % |
| `window_m` 10 / 30 / 60 | 86 % / 97 % / 81 % | 89 % / 61 % / 5 % |

- All 42 runs with `limit` had the geometric check off and `window_m` 60. At 10 km/h, the search from the start needs about 20000 expansions (the scripted runner above).
- The runs with `no_progress` and `no_path` were at 30 km/h or at μ 0.3, mostly with `window_m` 10.
- The runs that got to the goal drove 166.1 m to 248.5 m. 646 of the 648 runs had a risk exposure of 0 ([the ρ values of Level7](#measurements-of-2026-11-19-desktop-computer-1-km-maps-and-sweeps)). Thus the frontier of this route depends almost only on the path length and the planning time. The path lengths of the frontier candidates differ by less than 1 m.
- The frontier has 5 candidates for μ 0.3, 4 for μ 0.5, and 7 for μ 0.7: 16 distinct candidates in `frontier.json`.

The sweep `l7_random` (the 16 candidates on the 20 random routes of Level7, 320 runs) started at 07:52.

## Sweep l7_random, 2026-11-19

The sweep runner operated the 320 runs of `sweeps/l7_random.toml`: the 16 frontier candidates of `l7_fixed_hard3`, each at its μ, on the routes `level7_full_rand1` to `level7_full_rand20` (rocks, `planner.max_expansions` 5000). 3 runs at the same time, from 07:52 to 11:28 (3.6 h, 40 s of wall time for each run). No run needed a second attempt. The report is `results/sweeps/l7_random/report.md`, the figures are in `results/sweeps/l7_random/plots/`.

| Outcome | Runs |
|---|---|
| `goal` | 289 (90 %) |
| `stuck` | 15 |
| `flipped` | 6 |
| `no_progress` | 5 |
| `no_path` | 4 |
| `limit` | 1 |

- 6 of the 16 candidates got to the goal on all 20 routes. All 6 had `window_m` 10 and 10 km/h or 20 km/h. 5 of the 6 had the geometric check on. The highest planning time p95 of a run of these candidates was 75.1 ms (the candidate with the geometric check off), else 52.4 ms or less ([candidates.png](../results/sweeps/l7_random/plots/candidates.png)).
- With the geometric check on, 170 of 180 runs got to the goal (94 %). With the geometric check off, 119 of 140 runs got to the goal (85 %).
- All 6 runs with `flipped` had the geometric check and the dynamic check off (4 at 30 km/h, 2 at 10 km/h).
- All 5 runs with `no_progress` had μ 0.3, 30 km/h, the geometric check on, the dynamic check off, and reverse on: the same candidate.
- The runs that got to the goal drove 151.7 m to 386.7 m. 10 of the 320 runs had a risk exposure more than 0. 62 runs had a slide or roll length more than 0.
- The goal rates for each parameter value in the report are not a balanced comparison: the 16 candidates are not a full grid.

## Recordings, 2026-11-19

`lattice_loop_gz.record` with the chase camera ([operation.md](operation.md), "Record a run"). The recording of `desktop_hard3_mu0p7_lam0p5_geo1_dyn1_v20_rev0_w10` got to the goal after 166.99 m, the same as the run of the sweep. It gave 976 frames (39 s of video) in about 2 min of wall time, with no lost frame. The recording world of this run has a visual mesh of 952 × 801 vertices (0.2 m) and an OBJ file of 190 MB.

The 7 recordings of 2026-11-19 in `results/recordings/` (`desktop_rec_<run>`). Each recording had the same outcome and the same driven length as its run in the sweep:

| Run | Outcome | Driven | Video |
|---|---|---|---|
| `hard3_mu0p7_lam0p5_geo1_dyn1_v20_rev0_w10` (a frontier candidate) | `goal` | 166.99 m | 39 s, 2.7 MB |
| `hard3_mu0p3_lam0p5_geo1_dyn1_v30_rev1_w30` (73 m in reverse, 21 gear changes) | `no_progress` | 277.81 m | 104 s, 6.9 MB |
| `hard3_mu0p3_lam1_geo0_dyn1_v30_rev0_w30` (28.8 m of slide or roll) | `goal` | 171.95 m | 36 s, 3.0 MB |
| `rand11_mu0p5_lam1_geo0_dyn0_v30_rev0_w30` | `flipped` | 127.97 m | 34 s, 3.9 MB |
| `rand17_mu0p5_lam1_geo0_dyn0_v10_rev0_w10` | `flipped` | 57.29 m | 27 s, 2.0 MB |
| `rand11_mu0p5_lam1_geo0_dyn0_v10_rev0_w10` | `stuck` | 108.71 m | 58 s, 5.3 MB |
| `rand4_mu0p5_lam1_geo1_dyn0_v10_rev0_w10` (the longest route) | `goal` | 383.59 m | 145 s, 11.2 MB |

The first 7 recordings had the camera 11 m behind and 6.5 m above the rear axle, 0.5 rad down, and the terrain colors. On 2026-11-19, the user asked for a lower camera that shows the obstacles ahead, and for the colors of ρ. The camera is now 6 m behind and 2.6 m above the rear axle, 0.12 rad down, 80° wide. The recording of `rand4_mu0p5_lam1_geo1_dyn0_v10_rev0_w10` with this camera and `--color rho` replaces its first recording: `goal` after 383.59 m, 3624 frames. Then the other 6 runs were recorded again with this camera and `--color rho` (recording worlds `worlds_vis/<run>_rho`). These recordings replace the first recordings. Each had the same outcome, the same driven length, and the same number of frames as its first recording, with no lost frame. The 6 recordings took 10 min of wall time. The table gives the sizes of the videos of the low camera.

In the Gazebo window of the 1 km worlds, `/gui/follow` with the vehicle `mrzr_d4` did not move the camera. The video recorder of Gazebo Harmonic has no service. Thus the videos come from a camera sensor on the vehicle, not from the Gazebo window.

## Start check of env1km, 2026-11-19

The scripted runner operated the 25 routes of `env1km` (`env1km_full_hard1` to `hard5`, `rand1` to `rand20`) with the default configuration: μ 0.7, 20 km/h, `window_m` 20, both checks on, `--max-ticks 6000` (300 s of sim time), 3 processes at the same time. The scripted runner has no vehicle model and no rock contact. The first process wrote the PRMM cache of `env1km_full` (1 min 3 s for the first route, cache included). Results: `results/env1km_start_check/` (`start_check.json`, `env1km_start_check.png`, `analyze_start.py`).

- All 25 routes left the start: the pose moved more than 1 m after 0.8 s of sim time. `INFO.md` of the map tells that in Unreal, in 3 of 4 tests, the vehicle did not move.
- 13 routes got to the goal: `hard3`, `hard5`, `rand1`, `rand2`, `rand3`, `rand5`, `rand8`, `rand11`, `rand13`, `rand14`, `rand18`, `rand19`, `rand20`.
- 12 routes did not get to the goal in 300 s. In 3 of them (`hard4`, `rand9`, `rand12`), the vehicle stayed within 12 m of the start and drove 650 m to 876 m. In the other 9, the vehicle drove 643 m to 995 m and stopped 12 m to 164 m from the goal.
- No tick had no plan. The planning time p95 was 11.6 ms to 5166 ms (`rand12`). 9 routes had a p95 of 50 ms or less.

## Tilt check, 2026-11-19

The tilt check of [tilt-plan.md](tilt-plan.md) is implemented ([planner.md](planner.md), "Tilt check"). The dynamic check stays on with it. All checks use the vehicle values of the Gazebo box vehicle ([configuration.md](configuration.md), "Vehicle values").

### Lattices

- The new vehicle values give new turning radii (model 1b), and the tilt check gives a new `design_mu`. Thus 14 new lattices were necessary. The Nav2 generator of `main` at commit `0d17014` made them in 2 s to 721 s each (radius 2.0 m: 6 s; 5.7 m: 6 s; 17.7 m: 83 s; 29.5 m: 431 s; 35.4 m: 721 s). This generator made the cached lattice `lattice_4e980827b25c.json` again with the same 80 primitives. The generator of the branch `jazzy` made 88 different primitives, and was not used ([setup.md](setup.md), "Lattice generator").
- At first, the loop divided `design_mu` by m_lethal. At 20 km/h and μ 0.7 the lattice then had only the turns of model 1b (5.72 m), with m = 1.27 on flat ground, just above m_lethal = 1.25. These turns failed on small slopes. On `hard3` the vehicle drove a loop at the start and got to the goal after 300.87 m. Since then, the loop divides `design_mu` by m_safe. The same run then got to the goal after 218.07 m.

### Seven runs again, with the tilt check

The 7 runs of the recordings ("Recordings") again, in Gazebo, with the new vehicle values. "Tilt off" is in `results/tilt_compare/runs/`; "tilt on" (`tilt.enabled`, λ_t 0.5) is a recording with `--ssp '{"tilt.enabled": true}' --color tilt` in `results/recordings/desktop_rec_<run>_tilt1/`. All runs are lock-stepped. m_min: the smallest tilt margin on the driven path (measured pose, speed and yaw rate). Slide or roll: `slide_roll_m`.

| Run | Sweep | Tilt off | Tilt on | Tilt off: m_min, slide or roll | Tilt on: m_min, slide or roll |
|---|---|---|---|---|---|
| `hard3_mu0p7_lam0p5_geo1_dyn1_v20_rev0_w10` | `goal` 166.99 m | `goal` 166.35 m | `goal` 218.07 m | 2.22, 0 m | 2.33, 0 m |
| `hard3_mu0p3_lam0p5_geo1_dyn1_v30_rev1_w30` | `no_progress` 277.81 m | `no_progress` 277.81 m | `no_progress` 125.56 m | 1.44, 0 m | 3.12, 0 m |
| `hard3_mu0p3_lam1_geo0_dyn1_v30_rev0_w30` | `goal` 171.95 m | `goal` 171.95 m | `no_progress` 199.68 m | 0.32, 28.77 m | 1.58, 0 m |
| `rand11_mu0p5_lam1_geo0_dyn0_v30_rev0_w30` | `flipped` 127.97 m | `flipped` 127.97 m | `no_progress` 211.97 m | 0.58, 22.54 m | 1.31, 0 m |
| `rand17_mu0p5_lam1_geo0_dyn0_v10_rev0_w10` | `flipped` 57.29 m | `flipped` 57.29 m | `goal` 176.14 m | 2.23, 0 m | 4.23, 0 m |
| `rand11_mu0p5_lam1_geo0_dyn0_v10_rev0_w10` | `stuck` 108.71 m | `stuck` 108.71 m | `goal` 168.38 m | 2.80, 0 m | 2.56, 0 m |
| `rand4_mu0p5_lam1_geo1_dyn0_v10_rev0_w10` | `goal` 383.59 m | `goal` 383.59 m | `goal` 383.59 m | 3.45, 0 m | 3.45, 0 m |

- With the geometric check off, the new vehicle values did not change the runs. With it on, `hard3_mu0p7` changed by 0.64 m.
- With the tilt check, no run slid, rolled, or flipped. Two flips and one `stuck` became `goal` or `no_progress`. One `goal` with 28.77 m of slide or roll became `no_progress`.
- The flip of `rand17` was not on a slope (m_min 2.23, roll 63.5°): the vehicle drove over a rock with both checks off. With the tilt check, the path was different and did not go over this rock.
- The roll and the pitch that the slope layer predicts agreed with Gazebo at less than 3 m/s: RMS 0.18° to 2.35° (roll) and 0.78° to 2.17° (pitch).
- The 7 pairs were recorded again on 2026-11-19 at 19:41 to 20:14, tilt off and tilt on in one recording world for the two paths (`worlds_vis/<run>_both`, `--color tilt`). Before, the recording world of a run covered only the path of the sweep: the run of `rand11_mu0p5_lam1_geo0_dyn0_v30_rev0_w30` with the tilt check drove out of it after 11 s, and the terrain was not visible. 13 of the 14 runs had the same outcome and driven length as before. `hard3_mu0p3_lam1_geo0_dyn1_v30_rev0_w30` with the tilt check drove 199.61 m in place of 199.68 m (`no_progress` both times). Side-by-side videos: `results/recordings/side_by_side/`.
- Frame times: a recording with `frames.json` (from 2026-11-19, 20:13) of `level7_full_rstilts_mu0p3_5` with λ_t 1 had its first frame at sim time 0.0, one frame each 0.04 s, and 974 frames, the same number as the recording of the same run without `frames.json`.
- Planning time p95, tilt off and tilt on: 0.03 s to 1.57 s and 0.02 s to 2.68 s. Other processes operated on the computer at the same time (lattice generator, scripted runs), so these times are not a measurement of the tilt check.

### Route search

`lattice_loop.route_search` searches a map for routes where the setting B (λ = 1) gives another path than A (λ = 0), with a coarse model on 1 m blocks ([operation.md](operation.md), "Search for routes"). The scripted runner then operated each candidate with A and B (20 km/h, window 20 m, 8000 ticks). Results in `results/route_search/<package>_<kind>_mu<mu>/` (`candidates.json`, `routes.png`, `confirm/`).

| Search | Candidates | Both get to the goal | Only B gets to the goal | Only A | Neither |
|---|---|---|---|---|---|
| `env1km`, ρ λ, μ 0.7, 150 m to 450 m | 8 | 4 (paths at most 4.2 m apart) | 1 (#5) | 0 | 3 |
| `env1km`, ρ λ, μ 0.7, 100 m to 250 m (`rhos`) | 8 | 3 (at most 13.7 m apart) | 0 | 0 | 5 |
| `level7`, tilt λ_t, μ 0.3, 100 m to 250 m (`tilts`) | 15 | 0 | 5 (#3, #5, #6, #7, #14) | 0 | 10 |
| `level7`, tilt λ_t, μ 0.5, 100 m to 250 m (`tilts`) | 13 | 1 (#12) | 5 (#1, #7, #9, #10, #11) | 0 | 7 |
| `env1km`, tilt λ_t, μ 0.5, 100 m to 250 m (`tilts`) | 15 | 0 | 0 | 0 | 15 |

- ρ λ: with λ = 1, no run of the ρ searches drove on cells with ρ < 1.5 (risk exposure 0.0 m). With `risk_weight` 4, the planner did not use the risk band on these routes.
- Tilt λ_t: on Level7, λ_t = 1 used slopes with a tilt margin at rest down to 1.04 (μ 0.3) and got to the goal where λ_t = 0 did not. On `level7_full_rstilts_mu0p5_12`, both got to the goal: λ_t = 0 after 322.25 m, λ_t = 1 after 237.77 m (26 % shorter, paths up to 48.5 m apart). Figure of #5 and #7 at μ 0.3: `results/route_search/level7_tilts_mu0p3/lambda_t_pair.png`.
- On `env1km`, the scripted runner did not get to the goal on most candidates with either setting. The coarse model has no headings and no turning radius, so it is a first filter only.

Gazebo recordings of three candidates, with the tilt check on (`results/recordings/desktop_rec_rstilts_<route>_tlam<λ_t>/`, specs in `results/tilt_compare/specs/`). No run slid (`slide_roll_m` and `sideslip_m` 0 m).

| Route | λ_t | Outcome | Driven | m_min | Length with m < 1.5 |
|---|---|---|---|---|---|
| `level7_full_rstilts_mu0p3_5` | 0 | `no_progress` | 92.05 m | 1.50 | 0 m |
| `level7_full_rstilts_mu0p3_5` | 1 | `goal` | 173.71 m | 1.06 | 53.31 m |
| `level7_full_rstilts_mu0p5_9` | 0 | `no_progress` | 141.40 m | 1.48 | 0.75 m |
| `level7_full_rstilts_mu0p5_9` | 1 | `goal` | 279.64 m | 1.10 | 51.52 m |
| `level7_full_rstilts_mu0p5_12` | 0 | `goal` | 324.78 m | 1.54 | 0 m |
| `level7_full_rstilts_mu0p5_12` | 1 | `goal` | 243.85 m | 1.45 | 16.84 m |

## Measurements of 2026-10-29

The user reported these measurements. The computer was a laptop with an i5-1135G7. All runs used μ 0.7. The column "2026-11-18" gives the result of a run of 2026-11-18 with the same scenario.

| Scenario | Result reported by the user | 2026-11-18 |
|---|---|---|
| Gazebo, SW→NE, no rocks | Goal after 198 m (9.7 m in reverse), 55 s of sim time, about 5 min of wall time | Same distances and sim time. Wall time 146 s. |
| Gazebo, SW→NE, rocks | Stuck on a rock at about (70, 52) m | The runs `demo` and `demo2` of commit `cfc3bd5` stopped at (71.5, 52.0) m and (70.4, 52.5) m. |
| Gazebo, NW→SE, rocks | `no_progress`, 16.5 m from the goal | `no_progress` at (80.8, 26.7) m, 24.3 m from the goal, after 173.7 m (28.5 m in reverse). Wall time 151 s. Run `desktop_nwse_rocks`. |
| Bicycle loop, SW→NE | Goal, 147 s of wall time | Goal after 197.0 m (9.45 m in reverse), 122 s of wall time |
| Bicycle loop, NW→SE | `no_progress` | `no_progress` at (80.8, 26.7) m, 21.4 m from the goal, after 173.5 m (30.7 m in reverse). Wall time 89 s. Run `desktop_bicycle_nwse`. |
| Scripted runner, SW→NE | Goal after 196.5 m, 78 s of wall time | Goal after 196.5 m, 22 s of wall time |
| Scripted runner, NW→SE | No goal in 4000 ticks | No goal in 4000 ticks (outcome `frontier`). The pose moved 502.7 m. Wall time 32 s. |
| Time for each tick, SW→NE | About 0.46 s for the first 100 ticks, about 0.13 s after them. The first search takes 6 s to 11 s. | 0.21 s for the first 100 ticks and about 0.1 s after them (speed test with rocks). First search 4.5 s to 6.5 s. |
| Equal runs | Two runs with the same configuration: 361 ticks, all values equal | Same result with two runs at the same time |

## Results of 2026-10-28

[history/RESULTS.md](history/RESULTS.md) gives the results of stages 0 to 5 and of the follow-ups, from a cloud agent. All its runs used `vehicle:=detailed footprint:=point reuse_same_start:=false`. Thus its runs do not use the current defaults.

## Reports from scripts

| Report | Script | Content |
|---|---|---|
| `results/tables.md` | `results/make_report.py` | Tables of the Gazebo runs in `results/runs/*/metrics.json` and of the basic simulation in `results/basic_sim/*.metrics.json` |
| `results/rock_survey/summary.md` | `old/rock_survey/report.py` | Rock survey: 965 straight drives over rock spikes that the PRMM rates passable |
| `results/prmm_heading/basic_sim_compare.md` | `old/compare_basic.py` | Basic simulation with ρ read in four ways, and the rocks under the tires and the floor |

The folders `results/stage1_slide/`, `results/stage3_bicycle/`, and `results/basic_sim/` have the data of stages 1 and 3 and of the basic simulation. `results/paths_overview.png` shows the driven paths of stage 4.

## Known problems

1. The PRMM rates some rocks that are taller than the ground clearance (0.32 m) as passable. The user reported ρ near 2.2 at these rocks. At the stop of the run `demo` (2026-11-18, rocks), ρ at the heading was 2.97, and the worst ρ was 2.81. A check that uses only the PRMM cannot find these rocks. The rock survey in `results/rock_survey/summary.md` gives more data.
2. On NW→SE, the search window of 20 m selects local goals in dead ends near the goal. The user reported this problem on 2026-10-29. On 2026-11-18 on the desktop computer, the Gazebo run with rocks and the bicycle loop stopped with `no_progress` at (80.8, 26.7) m. The scripted runner did not get to the goal in 4000 ticks. With `footprint:=full`, the Gazebo run stopped with `no_progress` at (85.0, 35.3) m, 26.7 m from the goal. These runs used `cw_from_y`. With `ccw_from_x` (open question 8), the scripted runner and the Gazebo run without rocks got to the goal on NW→SE.
3. With `footprint:=full`, a tracking error of 0.44 m put a tire on a lethal cell. The user reported this problem on 2026-10-29. The margin of the footprint is 0.1 m. The largest tracking error of the runs of 2026-11-18 with the default footprint was 0.42 m. On 2026-11-18 on the desktop computer, the run `desktop_fpfull_swne_rocks` (SW→NE, rocks, `footprint:=full`) stopped with `stuck` at (24.5, 44.8) m. Its tracking error was 0.448 m. The rear left tire was on a rock of 0.50 m, on a cell with ρ 0.156. In the run `desktop_fpfull_nwse_rocks`, the tracking error was up to 2.27 m. At t = 94.6 s, the footprint at the search start covered 1 lethal cell.
4. `gz_stepper` sometimes stops with exit code −6 at shutdown, after the run monitor saved the data. The user reported this problem. On 2026-11-18, the stepper stopped with exit code −6 after `model mrzr_d4 did not appear`. On 2026-11-18 on the desktop computer, the stepper stopped with exit code −2 at the end of each run, after the run monitor saved the data. The runs `desktop_nwse_rocks`, `desktop_fpfull_swne_rocks`, and `desktop_fpfull_nwse_rocks` also stopped with −2. Exit code −6 did not occur.
5. Solved on 2026-11-18: `run_loop.sh` sets `GZ_IP=127.0.0.1` if the shell does not set it. Before, on the WLAN of the laptop, runs without `GZ_IP=127.0.0.1` stopped before the first tick. Open question 9 gives the decision.
6. `run_loop.sh` stops a run after 300 s of wall time (1800 s before 2026-11-18). A run with `max_sim_time_s:=240` has up to 4760 ticks. At a mean of more than 0.063 s for each tick, the script stops this run before its sim-time limit. On 2026-11-18 on the desktop computer, the full lock-step run without rocks had a mean of 0.089 s for each tick (1107 ticks, 98 s). If the script stops a run, the run monitor writes `summary.json` with the outcome `interrupted`. From 2026-11-19, the environment variable `WALL_TIMEOUT` of `run_loop.sh` changes the limit. The sweep runner sets 3 × `max_sim_time_s` + 180 s.
7. Solved on 2026-11-18: the loop operates on the Level7 data. Before, `gz_loop.launch.py` accepted only the worlds of `terrain_0100`, the planner read scenarios and PRMM datasets only from `vendor/`, and the run monitor read the heightmap of `terrain_0100` at each stop. The data roots of [data.md](data.md) replace these limits.
8. Solved on 2026-11-18: the run monitor reads ρ for its stop logs with the `prmm_heading` of the run. Before, it always used `cw_from_y`.
9. The planner and the stop logs use one PRMM for the worlds with and without rocks. The PRMM has the rocks.
10. Solved on 2026-11-18: the run monitor writes the configuration of the planner to `summary.json`, also in the bicycle loop. Before, `bicycle_loop.launch.py` did not write the configuration of the run to `summary.json`. Thus the analysis writes its own defaults to `metrics.json`: `rho_point` `rear_axle`, `crop_margin_m` 4.0, and `prmm_heading` `cw_from_y`. The run of 2026-11-18 used `rho_point` `leading` and `crop_margin_m` 10.0.

## Open questions

Each question compares what the code does with an earlier plan. The person who decides selects one of the choices. The user decided questions 1, 2, 3, 4, 5, 6, 7, 9, and 11 on 2026-11-18. The code changed for questions 2, 3, 5, 6, 7, 9, and 11.

### 1. Scope of the plan cache (decided on 2026-11-18)

- The brief of 2026-11-18 says: if the start node and v_plan did not change, the planner uses a stored result.
- The code does: it keeps the 64 results that it used most recently. The key is the start node, the start mode, and v_plan. If the vehicle returns to an earlier start node, the planner also uses the stored result.
- Effect: the dead-end memory grows during a run. Thus a new search from an earlier node can give another plan than the stored result.
- Choices: keep the code, or keep only the result of the last start node.
- Decision of 2026-11-18: keep the code. A stored plan does not go through a node of the dead-end memory, and the next search uses the full dead-end memory. In the runs `desktop_full`, `desktop_rt_full`, `desktop_speedtest`, `demo`, `swne_rocks_mu07`, `nwse_rocks_mu07`, and `nwse_norocks_mu07`, the planner did not use a stored result of an earlier start node.

### 2. Limit on the log messages of the planner (decided on 2026-11-18)

- The brief of 2026-11-18 says: the planner writes a log message for each start exemption.
- The code did: it wrote at most one warning each second of wall time. The same limit applied to the warnings for ticks without a plan.
- Decision of 2026-11-18: the planner writes a warning for each tick with a start exemption and for each tick without a plan. In the run `desktop_rt_short3`, `launch.log` had 44 warnings for 44 ticks with a start exemption, and 41 warnings for 41 ticks without a plan.

### 3. Command timeout of the stepper (decided on 2026-11-18)

- The brief of 2026-11-18 says: the stepper steps Gazebo only after `/gz/cmd_vel` shows the command of the tick.
- The code did: after the ack of the controller, the stepper waited at most 5 s of wall time for the command on `/gz/cmd_vel`. After this time, it stepped and wrote a warning. The wait for the ack had its own limit of 300 s, which included the planning time.
- Decision: two step modes. `step_mode:=lockstep` (the default) has no timeout. The stepper steps only after `/gz/cmd_vel` has the command with the stamp of the tick. Thus `/cmd_vel` is now `geometry_msgs/TwistStamped`. `step_mode:=realtime` does not wait: Gazebo operates at real time and uses the latest command. [architecture.md](architecture.md) gives the two modes.

### 4. Shape of the full footprint (decided on 2026-11-18)

- The brief of 2026-11-18 says: `footprint:=full` adds the four tires.
- The code does: it uses one rectangle around the body and the four tires.
- Effect: the rectangle also covers the cells between the tires in front of the body and behind it.
- Choices: keep the code, or use one rectangle for each tire.
- Decision of 2026-11-18: keep the code. One rectangle is easier to calculate than five.

### 5. Wall-clock limits (decided on 2026-11-18)

- The brief of 2026-11-18 says: the results do not change between computers.
- The code did: four limits used wall time. A search stopped after 60 s (`time_cap`). The stepper stepped after 5 s without the command echo. The stepper stopped the run after 300 s without an ack. `run_loop.sh` stops the run after 1800 s.
- Effect: on a slow computer, a limit can change the result or stop the run. Gazebo stays paused during the work of the nodes. Thus the sim time does not move during a search. A limit in sim time thus does not apply to a search. The expansion limit of a search (300000) does not depend on the computer.
- Choices: keep the code, use only the expansion limit for a search, or mark each run in which a wall-clock limit applied.
- Decision of 2026-11-18: a lock-step run uses only the expansion limit for a search, and the stepper has no time limit. A real-time run has a time limit of 2.0 s for each search, from the second tick (`plan_time_cap_s`). The first search has no time limit, because it took 4.5 s to 4.7 s on the desktop computer. The limit in `run_loop.sh` is 300 s of wall time for the full run, from 2026-11-18 (known problem 6). A run that takes longer needs optimization.

### 6. Mean in the "ms/tick" lines

- The brief of 2026-11-18 says: the stepper writes "ms/tick" lines to `launch.log`.
- The code did: each 100 ticks, it wrote the mean wall time of all ticks from the first tick. The line also gave the parts of Gazebo and of the nodes. Thus the later lines included the slow first ticks.
- Decision of 2026-11-18: each line also gives the mean of the last 100 ticks, with the parts of Gazebo and of the nodes. [setup.md](setup.md) gives an example.

### 7. Default start mode of the scripted runner (decided on 2026-11-18)

- The brief of 2026-11-18 says: `--no-reuse` makes the scripted runner search at each tick.
- The code does: the default start mode of the scripted runner is `snapped`. The default of the loop is `committed`. The plan cache applies only to committed starts.
- Effect: without `--start-mode committed`, the scripted runner searches at each tick, and `--no-reuse` changes nothing. In stage 2 of `history/RESULTS.md`, snapped starts on SW→NE did not get to the goal.
- Choices: keep the code, or make `committed` the default of the scripted runner.
- Decision of 2026-11-18: `committed` with the plan cache is the default of the scripted runner, the same as the loop. Reason: a mobility controller downstream of the planner must react quickly, and the primitives of the lattice are short. Thus the planner does not need to search at each tick or at each lattice node.

### 8. Heading convention of the PRMM (decided on 2026-11-18)

- `history/RESULTS.md` (follow-up) and the notes of the Level7 data say: the heading index of the data is the yaw (`ccw_from_x`).
- The code did: the default was `cw_from_y` (h = ψ = 90° − yaw).
- Effect: the two conventions agree only at yaw 45° and 135°. Along the axes, the planner reads a channel that is 90° away.
- Choices: keep `cw_from_y`, or make `ccw_from_x` the default.
- Test of 2026-11-18: for each cell and each data heading h, the test calculated the height difference between two points 2.04 m apart (L) along the heading, and between two points 1.2 m apart (t_b) across the heading, on `heightmap.npy`. Then it calculated the Spearman correlation of ρ_lg with the first value and of ρ_lr with the second value, for four conventions. `ccw_from_x` (yaw = h) gave the most negative correlation at each of the 6 data headings. For example, at h = 0°: −0.30 and −0.24 with `ccw_from_x`, and −0.18 and −0.10 with `cw_from_y`. On `heightmap_base.npy`, no convention gave a correlation stronger than −0.04. The correlations are small, because ρ also depends on other values.
- The PRMM of `terrain_0100` has different data at h = 0° and at h = 180°: 19 % of the cells of ρ_lg and 20 % of the cells of ρ_lr are different. The planner uses ψ modulo 180°. Thus it does not use the data of 180° for a heading of 180°.
- Decision of 2026-11-18: `ccw_from_x` is the default of the loop and of the scripted runner (`LOOP_OVERRIDES` in `maps.py`). The default of `ssp` in `vendor/` stays `cw_from_y`. The user can still ask the author of the PRMM data. [tasks.md](tasks.md) gives the questions.
- Runs of 2026-11-18 on the desktop computer with `ccw_from_x`, μ 0.7:

  | Run | `ccw_from_x` | `cw_from_y` (before) |
  |---|---|---|
  | Scripted runner, SW→NE | Goal after 138.6 m, 51 searches | Goal after 196.5 m, 72 searches |
  | Scripted runner, NW→SE | Goal after 135.5 m, 48 searches | No goal in 4000 ticks |
  | Gazebo, SW→NE, no rocks (`desktop_ccw_swne_norocks`) | Goal after 139.0 m (4.4 m in reverse), 34.0 s of sim time, 85 s of wall time | Goal after 198.4 m (9.7 m in reverse), 55.0 s of sim time |
  | Gazebo, NW→SE, no rocks (`desktop_ccw_nwse_norocks`) | Goal after 137.9 m (2.0 m in reverse), 38.3 s of sim time, 73 s of wall time | Not operated |
  | Bicycle loop, SW→NE (`desktop_ccw_bicycle`) | Goal after 138.7 m (4.4 m in reverse). `summary.json` has the configuration of the planner. | Goal after 197.0 m (9.45 m in reverse) |
  | Gazebo, SW→NE, rocks (`desktop_ccw_swne_rocks`) | `stuck` at (58.2, 23.8) m after 95.4 m. The rear tires were on rocks of 0.24 m and 0.27 m with ρ 1.35. | `stuck` at (70.4, 52.5) m |
  | Gazebo, NW→SE, rocks (`desktop_ccw_nwse_rocks`) | `stuck` at (28.4, 66.3) m after 30.5 m. ρ was 3.39 at all headings. | `no_progress` at (80.8, 26.7) m |

  The runs with rocks stopped on rocks that the PRMM rates passable (known problem 1).

### 9. Gazebo discovery in run_loop.sh (decided on 2026-11-18)

- The code did: `run_loop.sh` kept the ROS discovery on the local computer, but it did not set `GZ_IP`.
- Effect: without `GZ_IP`, each Gazebo process uses the address of its first network interface that is not loopback. On the WLAN of the laptop (130.215.170.4), the Gazebo processes of a run did not find each other, and the run stopped before the first tick. On the desktop computer (WLAN, 130.215.210.29), a run without `GZ_IP` got to the outcome `timeout` after 361 ticks (`desktop_nogzip`). The cause on the laptop is not known. With `GZ_IP=127.0.0.1`, the Gazebo processes use only loopback.
- Decision of 2026-11-18: `run_loop.sh` sets `GZ_IP=127.0.0.1` if the shell does not set `GZ_IP`.

### 10. Level7 data in the loop (decided on 2026-11-18)

- The notes of the Level7 data say: put the PRMM datasets under the PRMM folder and the scenarios in the scenario folder of `ssp`. Then the loop can use them.
- The code did: known problem 7.
- Decision of 2026-11-18: the loop uses Level7 and other maps for the tests and the parameter sweeps. The maps of 1 km × 1 km come later. The loop finds the data in the data roots of [data.md](data.md), without a change to `vendor/`. The PRMM is memory-mapped, and the heuristic uses blocks of 1 m ([planner.md](planner.md)).
- Runs of 2026-11-18 on the desktop computer, μ 0.7, with rocks, default configuration:

  | Scenario | Scripted runner | Gazebo |
  |---|---|---|
  | `level7_c400_hard1` | Goal after 326.5 m, 131 searches, 17 s | Goal after 326.5 m, 65.8 s of sim time, 138 s of wall time (with `hard2` at the same time). Searches: mean 7.2 ms, p95 12.4 ms. |
  | `level7_c400_hard2` | Goal after 407.5 m, 182 searches, 16 s | Goal after 407.7 m, 81.5 s of sim time, 161 s of wall time (with `hard1` at the same time). Searches: mean 7.5 ms, p95 10.5 ms. |
  | `level7_c400_hard3` | Goal after 166.5 m, 63 searches, 12 s | Goal after 166.4 m, 34.6 s of sim time, 59 s of wall time (alone). Searches: mean 6.4 ms, p95 9.0 ms, max 25.4 ms. |
  | `level7_c100_sw_ne` | Goal after 127.2 m, 43 searches, 11 s | Not operated |
  | `level7_c100_nw_se` | Goal after 125.3 m, 42 searches, 11 s | Not operated |
  | `level7_c100_hard3_start` | Goal after 44.7 m, 20 searches, 10 s | Not operated |

  The scripted runs used `--max-ticks 12000`. In the Gazebo run of `hard3` alone, after the first 100 ticks, each tick took 68 ms to 70 ms: Gazebo 27 ms, the nodes 42 ms to 43 ms.

### 11. The status idle (decided on 2026-11-18)

- `PlannerStatus.msg` gave `idle` as a value of `status`.
- The code does: no node publishes `idle`.
- Decision of 2026-11-18: `idle` is not in the comment of `PlannerStatus.msg`.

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
