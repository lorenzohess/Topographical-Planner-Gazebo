# Final sweeps for the project report, 2026-11-27 to 2026-11-29

This file gives the results of the 13 `final_*` sweeps (five on 2026-11-27 to 2026-11-29, eight more on 2026-11-29 and 2026-11-30). They show where the planner works well and where it does not, and they show that the planner uses the ρ band (passability) and the tilt margin. Each sweep folder has `report.md`, `results.csv`, `frontier.json`, and the figures in `plots/`.

## What ran

All runs: Gazebo, lock-step, rocks, 3 runs at the same time, `planner.max_expansions` 5000, tilt check, geometric check, and dynamic check on. The method is the same as before: a `fixed` sweep (full grid on fixed routes), then its frontier candidates on random routes (`random` mode).

| Sweep | Map | Mode | Routes | Runs | Wall time | Start |
|---|---|---|---|---|---|---|
| `final_l7_fixed` | Level7 | fixed | `hard3`, `rstilts_mu0p3_5`, `rstilts_mu0p3_7`, `rstilts_mu0p5_9`, `rstilts_mu0p5_12` | 540 | 8.0 h | 2026-11-27 19:24 |
| `final_e1_fixed` | env1km | fixed | `rsbothh_mu0p5_10`, `_14`, `_16`, `_18`, `_24` (the routes of `e1_fixed_hard`) | 540 | 10.5 h | 2026-11-28 03:27 |
| `final_small_fixed` | showcase, showcase2, ssw_terrain_0027 | fixed | 10 routes of the ρ-band sweeps of 2026-11-21 | 160 | 1.8 h | 2026-11-28 13:58 |
| `final_l7_random` | Level7 | random | 48 candidates of `final_l7_fixed` × `rand1` to `rand10` | 480 | 8.7 h | 2026-11-28 15:47 |
| `final_e1_random` | env1km | random | 28 candidates of `final_e1_fixed` × `rand1` to `rand16` | 448 | 11.2 h | 2026-11-29 00:29 |

In total: 2168 runs, 40.3 h. No run had the outcome `failed`, and no sweep needed a second attempt. Eight more sweeps (564 runs, 12.3 h) followed on 2026-11-29 and 2026-11-30. The section "Extra sweeps of 2026-11-29 and 2026-11-30" gives them.

Grid of the two `fixed` sweeps on the large maps (the same as `e1_fixed_hard`): μ 0.3, 0.5, 0.7 × λ (`costfield.risk_lambda`) 0, 0.5, 1 × λ_t (`tilt.risk_lambda`) 0, 0.5, 1 × speed 10, 20 km/h × window 20, 30 m = 108 runs for each route. Grid of `final_small_fixed`: μ 0.5, 0.7 × λ 0, 1 × `costfield.risk_weight` 4, 0.25 × λ_t 0, 1 = 16 runs for each route (10 km/h, window 30 m). Frontier criteria: `driven_m`, `risk_exposure_m`, `tilt_exposure_m`, `plan_time_p95_s`.

λ and λ_t set the lethal limits ([../../docs/configuration.md](../../docs/configuration.md)): λ 0 makes all of the ρ band (0.9 ≤ ρ < 1.5) lethal, and λ 1 lets the planner use the band at a cost. λ_t 0 gives m_lethal = 1.5, and λ_t 1 gives m_lethal = 1.0. Thus a higher λ or λ_t lets the planner use more of the terrain.

Code: the review fixes of 2026-11-27. They are staged in git but not committed (git tree `857e9c131fb14f96268d3a99620e45627f3e4a7a`). The column `code` of `results.csv` has a different value for each route, because the hash includes the scenario file.

## Outcomes

| Sweep | goal | no_progress | limit | no_path | stuck | flipped |
|---|---|---|---|---|---|---|
| `final_l7_fixed` | 417 (77 %) | 90 | 9 | 24 | 0 | 0 |
| `final_l7_random` | 443 (92 %) | 33 | 1 | 0 | 2 | 1 |
| `final_e1_fixed` | 171 (32 %) | 236 | 116 | 0 | 12 | 5 |
| `final_e1_random` | 179 (40 %) | 112 | 148 | 0 | 9 | 0 |
| `final_small_fixed` | 142 (89 %) | 18 | 0 | 0 | 0 | 0 |

## The planner uses the tilt margin (λ_t)

Paired runs: the same route and the same other settings, λ_t 0 and λ_t 1.

| Sweep | Pairs | Only λ_t 1 got to the goal | Only λ_t 0 got to the goal | Both | Neither |
|---|---|---|---|---|---|
| `final_l7_fixed` | 180 | 45 | 0 | 114 | 21 |
| `final_e1_fixed` | 180 | 45 | 1 | 29 | 105 |
| `final_small_fixed` | 80 | 14 | 0 | 64 | 2 |

Goal rate and tilt values for each λ_t (runs with `goal`):

| Sweep | λ_t | Goal rate | Mean tilt exposure | Median of the smallest tilt margin |
|---|---|---|---|---|
| `final_l7_fixed` | 0 / 0.5 / 1 | 63 % / 80 % / 88 % | 0.02 m / 1.32 m / 5.04 m | 1.81 / 1.74 / 1.72 |
| `final_e1_fixed` | 0 / 0.5 / 1 | 17 % / 37 % / 41 % | 0.01 m / 0.61 m / 0.75 m | 1.62 / 1.48 / 1.47 |
| `final_small_fixed` | 0 / 1 | 80 % / 98 % | 0.22 m / 2.08 m | 1.53 / 1.31 |

- With a higher λ_t, the planner drives on slopes with a lower tilt margin, and it gets to the goal more often. In the paired runs, λ_t 1 got to the goal in 104 pairs where λ_t 0 did not. λ_t 0 got to the goal in 1 pair where λ_t 1 did not.
- On Level7, when both got to the goal, λ_t 1 was more than 5 % shorter in 38 of 114 pairs (mean −5.7 %).
- In `final_l7_fixed` and `final_small_fixed`, no run slid, rolled, or flipped (`slide_roll_m` 0, no `flipped`), also with λ_t 1. In `final_l7_random`, 3 runs did, all at 20 km/h: two runs with λ_t 1 at μ 0.3 (1.05 m and 3.22 m of slide or roll) and one `flipped` with λ_t 0 at μ 0.5.

## The planner uses the ρ band (λ), where the map has one

Paired runs, λ 0 and λ 1:

| Sweep | Pairs | Only λ 1 got to the goal | Only λ 0 got to the goal | Both: length change of λ 1 (median) | Both: more than 5 % shorter |
|---|---|---|---|---|---|
| `final_small_fixed` | 80 | 4 | 2 | −16.5 % (mean −20.1 %) | 65 of 68 |
| `final_e1_fixed` | 180 | 11 | 12 | −0.2 % | 6 of 45 |
| `final_l7_fixed` | 180 | 0 | 0 | 0.0 % | 1 of 139 |

- On the small designed maps (wide ρ band), λ 1 drove 122.5 m on average and λ 0 drove 156.1 m (runs with `goal`). The ρ exposure went from 0.01 m to 4.57 m. No run drove on cells with ρ < 1 (`length_rho_lt_1_m` 0).
- `costfield.risk_weight` 0.25 instead of 4 gave the same goal rate (71 of 80) and more ρ exposure (4.16 m against 0.48 m), at almost the same length (138.0 m against 140.1 m).
- On Level7 and env1km, λ has almost no effect. The wide ρ band (band cells at 0.6 m or more from a cell with ρ < 0.9) is 0.03 % of Level7 and 0.26 % of env1km (docs/status.md, 2026-11-21). The planner has no band to use there.

## Where the planner works well

- Level7 at μ 0.5 and μ 0.7: 92 % and 98 % goal in `final_l7_fixed`, 96 % and 97 % on the random routes.
- Level7 random routes: 27 of the 48 candidates got to the goal on all 10 routes. Each candidate got to the goal on 6 routes or more.
- Small designed maps: 100 % goal at μ 0.7.
- Planning time on Level7: median of the p95 43 ms. 313 of 540 runs (`fixed`) and 285 of 480 runs (`random`) had a p95 of 50 ms or less (20 Hz).

## Where the planner does not work well

- Low friction: μ 0.3 on env1km gave 0 of 180 goals (112 `no_progress`, 68 `limit`). μ 0.3 on Level7 gave 42 % (`fixed`) and 82 % (`random`).
- 20 km/h on env1km: 14 % goal (10 km/h: 49 %). All 5 `flipped`, all 12 `stuck`, and all 18 runs with a slide or roll (`slide_roll_m` > 0) of `final_e1_fixed` were at 20 km/h.
- env1km in general: 32 % goal on the hard routes and 40 % on the random routes. On the random routes, 6 of 16 routes had no goal with any candidate (`rand4`, `rand6`, `rand7`, `rand9`, `rand12`, `rand16`), and 4 routes had a goal with all 28 candidates (`rand3`, `rand11`, `rand13`, `rand14`). The route has a larger effect than the settings. The best candidates got to the goal on 8 of 16 routes.
- Planning time on env1km: median of the p95 757 ms (`fixed`) and 552 ms (`random`). 0 of 540 and 16 of 448 runs had a p95 of 50 ms or less. The lock-step mode does not add the planning time to the sim time, so these runs are not a test at real time.
- `limit` (the search is at 5000 expansions for 3 s): 116 runs of `final_e1_fixed`, 86 of them with window 30 m. A larger budget does not solve most of them (`final_e1_budget`, below).
- Real time on env1km: 9 of 40 runs flipped, against 2 of the same 40 points in lock-step (`final_e1_realtime`, below).

## Limits of these data

- In `random` mode, the candidates are not a full grid. Thus the goal rates for each parameter value in the random reports are not a balanced comparison. Use the `fixed` sweeps for the effect of a parameter.
- The random routes of `final_l7_random` are `rand1` to `rand10` only (48 candidates × 10 routes), and of `final_e1_random` `rand1` to `rand16` (28 × 16), to keep each map at about 1000 runs.
- The sweeps have one run for each setting and route. A lock-step run gives the same result when it is done again (`final_l7_repeat`, below). A real-time run does not.
- The routes of `final_l7_fixed` and `final_e1_fixed` are from a route search for routes where λ_t or λ changes the result. On the random routes, the effect of λ_t is much smaller (`final_l7_tilt_rand`, `final_e1_tilt_rand`, below).

## Extra sweeps of 2026-11-29 and 2026-11-30

The same code (code hash `bd25eb51c1`, the staged tree above). Lock-step runs, except in the two real-time sweeps.

| Sweep | Runs | Wall time | Start | Question |
|---|---|---|---|---|
| `final_l7_repeat` | 20 | 0.4 h | 2026-11-29 23:16 | Does a lock-step run give the same result again? |
| `final_l7_realtime` | 40 | 0.6 h | 2026-11-29 23:41 | Level7 in real time |
| `final_e1_realtime` | 40 | 0.7 h | 2026-11-30 00:17 | env1km in real time |
| `final_l7_tilt_rand` | 180 | 3.9 h | 2026-11-30 00:57 | λ_t on the random routes of Level7 |
| `final_e1_tilt_rand` | 120 | 3.4 h | 2026-11-30 04:53 | λ_t on the random routes of env1km |
| `final_small_lambda` | 100 | 1.1 h | 2026-11-30 08:16 | Steps of λ on the small maps |
| `final_e1_speed` | 40 | 0.9 h | 2026-11-30 09:23 | 5 and 15 km/h on env1km |
| `final_e1_budget` | 24 | 1.3 h | 2026-11-30 10:17 | 10000 and 20000 expansions on env1km |

### A lock-step run gives the same result again

`final_l7_repeat` did 20 points of `final_l7_fixed` again: 5 routes × μ 0.3, 0.5 × λ_t 0, 1, with λ 1, 10 km/h, and window 20 m. All 20 runs had the same outcome, `driven_m`, sim time, exposures, and smallest tilt margin as in `final_l7_fixed`. Thus a difference between two paired lock-step runs comes from the setting.

### Real time

`step_mode` `realtime`, 2 runs at the same time. The routes of the two `fixed` sweeps, μ 0.5 and 0.7, λ 1, λ_t 1, 10 and 20 km/h, window 20 and 30 m. The comparison is with the same 40 points of the lock-step sweeps.

- Level7: 40 of 40 runs got to the goal (lock-step: 40). Median length change 0 %. Real-time factor 0.84 to 0.92. One run had 1.01 m of slide or roll.
- env1km: 19 of 40 runs got to the goal (lock-step: 22). 9 runs flipped (lock-step: 2). 7 of the 9 flipped runs had window 30 m. At 10 km/h and window 30 m: 6 goals and 2 flipped runs (lock-step: 9 goals, no flipped run). In some runs, the p95 of the planning time was at the time limit of 2.0 s. Real-time factor 0.62 to 0.92.
- In real time, the vehicle drives on the last plan while the planner searches. On env1km one search takes up to 2 s. We think that this causes the flips. We did not do a test of this cause.
- A real-time run is not deterministic, and each point has one run.

### λ_t on random routes

- Level7 (`final_l7_tilt_rand`): `rand1` to `rand20` × μ 0.3, 0.5, 0.7 × λ_t 0, 0.5, 1, with λ 1, 10 km/h, window 30 m. 177 of 180 runs got to the goal. Goal rate for λ_t 0 / 0.5 / 1: 97 % / 100 % / 98 %. The tilt exposure was more than 0 only at μ 0.3 (mean 0.45 m for λ_t 0.5 and 0.59 m for λ_t 1). Pairs of λ_t 0 and 1: only λ_t 1 got to the goal in 1 pair, both in 58, neither in 1.
- env1km (`final_e1_tilt_rand`): `rand1` to `rand20` × μ 0.5, 0.7 × λ_t 0, 0.5, 1, with the same other settings. 54 of 120 runs got to the goal. Goal rate for λ_t 0 / 0.5 / 1: 42 % / 45 % / 48 %. Pairs: only λ_t 1 in 3, only λ_t 0 in 1, both in 16, neither in 20. 55 runs had the outcome `limit`. On 8 routes (`rand2`, `rand4`, `rand6`, `rand7`, `rand12`, `rand15`, `rand16`, `rand17`) each run had `limit`.
- Thus most random routes do not need a low tilt margin. The large effect of λ_t in `final_l7_fixed` and `final_e1_fixed` is on routes that need steep slopes. On the other routes, λ_t 1 seldom makes the result worse: in the 100 pairs of the two sweeps, only λ_t 0 got to the goal in 1 pair.

### Steps of λ on the small maps

`final_small_lambda`: the 10 routes of `final_small_fixed` × μ 0.5, 0.7 × λ 0, 0.25, 0.5, 0.75, 1, with λ_t 1, `costfield.risk_weight` 4, 10 km/h, window 30 m. 97 of 100 runs got to the goal. Runs with `goal`:

| λ | 0 | 0.25 | 0.5 | 0.75 | 1 |
|---|---|---|---|---|---|
| Mean length | 157.8 m | 133.7 m | 122.9 m | 122.2 m | 122.2 m |
| Mean ρ exposure | 0.01 m | 0.46 m | 1.04 m | 1.01 m | 1.01 m |
| Median of `min_rho_heading` | 1.55 | 1.39 | 1.29 | 1.28 | 1.28 |
| Median length change against λ 0 (same route and μ) | 0 % | −8.9 % | −14.3 % | −14.0 % | −14.0 % |

No run drove on cells with ρ < 1. From λ 0.5, the paths change little on these routes.

### Speed on env1km

`final_e1_speed`: the five hard routes × μ 0.5, 0.7 × 5, 15 km/h × window 20, 30 m, with λ 1 and λ_t 1. With the same points of `final_e1_fixed` at 10 and 20 km/h:

| Speed | 5 km/h | 10 km/h | 15 km/h | 20 km/h |
|---|---|---|---|---|
| Goal (of 20) | 12 | 16 | 13 | 6 |
| `flipped` | 0 | 0 | 2 | 2 |
| `stuck` | 3 | 0 | 0 | 5 |

The two flipped runs at 15 km/h were on `rsbothh_mu0p5_14`.

### Search budget on env1km

`final_e1_budget`: 12 routes (the five hard routes, and seven random routes with `limit` in `final_e1_tilt_rand`), μ 0.5, λ 1, λ_t 1, 10 km/h, window 30 m, `planner.max_expansions` 10000 and 20000. The runs with 5000 are in `final_e1_fixed` and `final_e1_tilt_rand`.

- Goals at 5000 / 10000 / 20000 expansions: 4 / 5 / 6 of 12. New goals: `rsbothh_mu0p5_10` from 10000, and `rand2` at 20000.
- On the routes that stayed at `limit`, the p95 of the planning time went from 4 to 5 s (5000) to 9 to 14 s (10000), and to 16 to 27 s (20000). 4 runs got to the wall-time limit of the sweep (`interrupted`): 1 at 10000, 3 at 20000.
- On `rand12` the vehicle did not move at each budget: the planner found no first plan.
- Thus a larger budget does not solve `limit` on most of these routes, and each search becomes slower.

## Videos

Recordings of selected runs (lock-step, the same result as in the sweep), with the planned path and gauges: `results/recordings/final_videos_2026-11-30/single/` and `side_by_side/`.

Status 2026-11-30 15:52: 82 single videos and 32 side-by-side videos (994 MB). All 82 recordings have the same outcome and length as the sweep run. The list of the videos, with the numbers of each run, is in `results/recordings/final_videos_2026-11-30/index.md`.

## Figures

| Figure | Content |
|---|---|
| `final_*/plots/goal_rate.png`, `outcomes.png` | Goal rate and outcomes for each value of each parameter |
| `final_*_fixed/plots/frontier_<route>.png` | Length and tilt exposure of the runs with `goal`, one panel for each μ |
| `final_*_fixed/plots/paths_<route>.png` | Driven paths of the frontier candidates over the worst ρ |
| `final_*_random/plots/candidates.png`, `routes.png` | Results of each candidate and of each route |
| `final_*/plots/plan_time.png` | Planning time p95 for each window, with the line of 50 ms |

The tables of this file come from `results.csv` of each sweep (scripts `summary.py` and `pairs.py` in the scratchpad of the session of 2026-11-29).
