# Final sweeps for the project report, 2026-11-27 to 2026-11-29

This file gives the results of the five `final_*` sweeps. They show where the planner works well and where it does not, and they show that the planner uses the ρ band (passability) and the tilt margin. Each sweep folder has `report.md`, `results.csv`, `frontier.json`, and the figures in `plots/`.

## What ran

All runs: Gazebo, lock-step, rocks, 3 runs at the same time, `planner.max_expansions` 5000, tilt check, geometric check, and dynamic check on. The method is the same as before: a `fixed` sweep (full grid on fixed routes), then its frontier candidates on random routes (`random` mode).

| Sweep | Map | Mode | Routes | Runs | Wall time | Start |
|---|---|---|---|---|---|---|
| `final_l7_fixed` | Level7 | fixed | `hard3`, `rstilts_mu0p3_5`, `rstilts_mu0p3_7`, `rstilts_mu0p5_9`, `rstilts_mu0p5_12` | 540 | 8.0 h | 2026-11-27 19:24 |
| `final_e1_fixed` | env1km | fixed | `rsbothh_mu0p5_10`, `_14`, `_16`, `_18`, `_24` (the routes of `e1_fixed_hard`) | 540 | 10.5 h | 2026-11-28 03:27 |
| `final_small_fixed` | showcase, showcase2, ssw_terrain_0027 | fixed | 10 routes of the ρ-band sweeps of 2026-11-21 | 160 | 1.8 h | 2026-11-28 13:58 |
| `final_l7_random` | Level7 | random | 48 candidates of `final_l7_fixed` × `rand1` to `rand10` | 480 | 8.7 h | 2026-11-28 15:47 |
| `final_e1_random` | env1km | random | 28 candidates of `final_e1_fixed` × `rand1` to `rand16` | 448 | 11.2 h | 2026-11-29 00:29 |

In total: 2168 runs, 40.3 h. No run had the outcome `failed`, and no sweep needed a second attempt.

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
- `limit` (the search is at 5000 expansions for 3 s): 116 runs of `final_e1_fixed`, 86 of them with window 30 m.

## Limits of these data

- In `random` mode, the candidates are not a full grid. Thus the goal rates for each parameter value in the random reports are not a balanced comparison. Use the `fixed` sweeps for the effect of a parameter.
- The random routes of `final_l7_random` are `rand1` to `rand10` only (48 candidates × 10 routes), and of `final_e1_random` `rand1` to `rand16` (28 × 16), to keep each map at about 1000 runs.
- The sweeps have one run for each setting and route. I did not measure how much a run changes when it is done again.

## Figures

| Figure | Content |
|---|---|
| `final_*/plots/goal_rate.png`, `outcomes.png` | Goal rate and outcomes for each value of each parameter |
| `final_*_fixed/plots/frontier_<route>.png` | Length and tilt exposure of the runs with `goal`, one panel for each μ |
| `final_*_fixed/plots/paths_<route>.png` | Driven paths of the frontier candidates over the worst ρ |
| `final_*_random/plots/candidates.png`, `routes.png` | Results of each candidate and of each route |
| `final_*/plots/plan_time.png` | Planning time p95 for each window, with the line of 50 ms |

The tables of this file come from `results.csv` of each sweep (scripts `summary.py` and `pairs.py` in the scratchpad of the session of 2026-11-29).
