# Results about the planner, from the final sweeps (2026-12-04)

This file gives the main results of the 13 `final_*` sweeps (2026-11-27 to 2026-11-30) for the project report and the presentation. Each result has a figure. The details of each sweep are in [../sweeps/FINAL_SUMMARY_2026-11-29.md](../sweeps/FINAL_SUMMARY_2026-11-29.md).

## Files

| Folder | Content |
|---|---|
| `figures/report/` | Each figure as PDF (vector) and PNG (300 dpi), 6.5 in wide, for one text column |
| `figures/slides/` | Each figure as PNG, 12 in wide, larger text, for a 16:9 slide |
| `figures/data/` | The numbers of each figure (CSV). `routes.csv`: start, goal, and goal rate of each route. |
| `figures/screenshots/` | Views from Gazebo (JPG, 1100 × 620 px), one file for each view of Figure 14, for slides |
| `figures/slides/maps/` | Each map alone, without the routes (PNG, `map_level7.png` and so on), for slides |
| `scripts/data.py` | Reads `results.csv` of the 13 sweeps, and adds the fixed settings of `spec.toml` |
| `scripts/figures.py` | Makes Figures 1 to 11 |
| `scripts/maps.py` | Makes Figures 12 to 14 (the maps), the files in `figures/screenshots/`, and the maps without the routes: `fig12_maps_clean`, `fig13_small_maps_clean` (each small map in full) and `figures/slides/maps/` (added 2026-12-05) |

To make the figures again (host Python 3.10 with numpy, pandas, scipy, matplotlib, and Pillow; about 1 min for each script):

```bash
python3 results/report_2026-12-04/scripts/figures.py
python3 results/report_2026-12-04/scripts/maps.py
```

Figure 11 also reads the slope layer in `cache/tilt/` (git ignores it). Figures 12 and 13 read the heightmaps in `maps/` (the versions without the routes read only the heightmaps; `maps.py clean each` makes only these) and the `run.npz` file of each run in `results/sweeps/final_*/runs/`. Figure 14 reads the frames in `results/recordings/final_*/frames/`. If these frames are not there, it uses the files in `figures/screenshots/`. The colors of the plots are the reference palette of the dataviz method. A check with `validate_palette.js` on a white surface passed for the six outcome colors, the three map colors, and the blue ramp for λ_t.

## The data

- 13 sweeps, 2,732 Gazebo runs: 2,652 in lock-step mode and 80 in real time. The sweeps used 52.6 h of wall time.
- One code version for all runs: the review fixes of 2026-11-27 (commit `4c7f303`, sweep code hash `bd25eb51c1`).
- Maps: Level7, env1km, and the small designed maps (showcase maps and `ssw_terrain_0027`).
- Selected routes: routes from the route search, where λ_t or λ changes the result. Random routes: `rand1` to `rand20`, with a random start and goal.
- A lock-step run gives the same result when it is done again. 20 of 20 repeated runs (`final_l7_repeat`) had the same outcome, length, sim time, exposures, and smallest tilt margin. Thus a difference between two paired lock-step runs comes from the setting, and one run for each point is sufficient.

Terms:

| Term | Meaning |
|---|---|
| μ | Ground friction of the run |
| λ | ρ risk setting (`costfield.risk_lambda`). λ 0 makes all of the ρ band (0.9 ≤ ρ < 1.5) lethal. λ 1 lets the planner use the band at a cost. |
| λ_t | Tilt risk setting (`tilt.risk_lambda`). m_lethal = 1.5 − 0.5 λ_t: λ_t 0 gives 1.5, λ_t 0.5 gives 1.25, λ_t 1 gives 1.0. |
| m | Tilt margin. At m = 1 the vehicle starts to slide or tip. |
| ρ | Passability of a cell. A cell with ρ < 1 is not passable. |
| Exposure | Length driven on cells with a risk cost, weighted with the cost (tilt: ∫ r(m) ds; ρ: ∫ φ(ρ) ds) |
| Outcomes | `goal`; `no_progress` (no progress for a time); `limit` (the search stops at its budget); `no_path`; `stuck`; `flipped` |

## The maps

![Maps](figures/report/fig12_maps.png)

*Figure 12. Level7 and env1km. Background: shaded relief of the heightmap (light from the northwest; a darker tint is higher). Lines: the driven paths of all lock-step runs. Relief: the 1st to the 99th percentile of the height.*

- Level7: 969 m × 969 m. Most of the map is almost flat, with fields of rocks. The hill in the west and the edges of the map are higher. All 25 routes are in the middle of the map. The straight distance from the start to the goal is 150 m to 331 m.
- env1km: 1024 m × 1024 m. A valley goes from west to east across the map, and there are many large boulders. All 25 routes are south of the valley (y < 370 m). The straight distance from the start to the goal is 155 m to 400 m.

![Small maps](figures/report/fig13_small_maps.png)

*Figure 13. The small maps, cropped to the routes. Each designed map (`iso`, `ridge`, `stripe`) has a zone of small features (bumps, rings, or stripes) in a smooth terrain. The features make bands of ρ in the risk band (0.9 ≤ ρ < 1.5). `terrain 0027` is a generated rough terrain of 100 m × 100 m. The vertical scale of the shading is larger than in Figure 12, and it is different for each map. Relief: as in Figure 12, in the view.*

![Gazebo views](figures/report/fig14_gazebo_views.png)

*Figure 14. Views from the chase camera in Gazebo, from the recordings of 2026-11-30. The terrain color shows the worst ρ over the headings, in the bands of the cost function. In the recordings of the tilt routes, the color also shows the tilt margin at rest at the worst heading, where ρ is not lethal (`visual_world.py`). The planner does not use these colors: they are only for the recordings. On Level7 at μ 0.3, a large part of the slope has a tilt margin at rest below 1.5 (purple). λ_t 0 cannot use these cells. λ_t 1 can use the cells with a margin of 1 or more (light purple).*

## Results

### R1. The planner gets to the goal in most runs on Level7 and on the small maps. env1km is hard.

![Outcomes](figures/report/fig01_outcomes.png)

*Figure 1. Outcomes of the five main sweeps (2,168 runs).*

- Goal: Level7 77 % (selected routes) and 92 % (random routes). Small maps 89 %. env1km 32 % (selected) and 40 % (random).
- On env1km, most other runs stop with `no_progress` (44 % on the selected routes) or at the search limit (21 % selected, 33 % random).

### R2. Friction has the largest effect. Then the tilt setting λ_t, and on env1km the speed.

![Main effects](figures/report/fig02_main_effects.png)

*Figure 2. Goal rate for each value of each setting, on the full grids of `final_l7_fixed` and `final_e1_fixed` (540 runs each). "range": the largest goal rate minus the smallest.*

| Setting | Level7 | env1km |
|---|---|---|
| Friction μ (0.3 / 0.5 / 0.7) | 42 / 92 / 98 % (range 57 pp) | 0 / 38 / 57 % (57 pp) |
| Tilt risk λ_t (0 / 0.5 / 1) | 63 / 80 / 88 % (25 pp) | 17 / 37 / 41 % (24 pp) |
| Speed (10 / 20 km/h) | 81 / 73 % (8 pp) | 49 / 14 % (35 pp) |
| Window (20 / 30 m) | 76 / 79 % (3 pp) | 26 / 37 % (11 pp) |
| ρ risk λ (0 / 0.5 / 1) | 77 % for each value (0 pp) | 32 / 32 / 31 % (1 pp) |

- On env1km, μ 0.3 gave no goal in 180 runs.

### R3. With λ_t 1, the planner gets to the goal in many runs where λ_t 0 does not.

![Tilt pairs](figures/report/fig03_tilt_pairs.png)

*Figure 3. Paired runs: the same route and the same other settings, with λ_t 0 and with λ_t 1. p: exact McNemar test on the pairs with different results.*

| Routes | Pairs | Only λ_t 1 got to the goal | Only λ_t 0 got to the goal | p |
|---|---|---|---|---|
| Level7, selected | 180 | 45 | 0 | 6 × 10⁻¹⁴ |
| env1km, selected | 180 | 45 | 1 | 1 × 10⁻¹² |
| Small maps, selected | 80 | 14 | 0 | 1 × 10⁻⁴ |
| Level7, random (`final_l7_tilt_rand`) | 60 | 1 | 0 | 1.0 |
| env1km, random (`final_e1_tilt_rand`) | 40 | 3 | 1 | 0.62 |

- On the selected routes, the effect is large and significant. These routes need a slope with a tilt margin between 1.0 and 1.5.
- On the random routes, the difference is small and not significant. Most random routes do not need such a slope. λ_t 1 seldom makes the result worse: only λ_t 0 got to the goal in 1 of the 100 random pairs.
- When both runs got to the goal on Level7, the λ_t 1 path was 5.7 % shorter on average, and more than 5 % shorter in 38 of 114 pairs.

### R4. The planner uses the tilt margin that the setting permits. At 10 km/h, the vehicle stays above m = 1.

![Tilt margin](figures/report/fig04_tilt_margin.png)

*Figure 4. Smallest tilt margin of each run in `final_l7_fixed` and `final_e1_fixed` (1,080 runs), for each λ_t and speed. Gray line: m_lethal of the setting. Red line: m = 1.*

- With a higher λ_t, the smallest margin goes down (median at 10 km/h: 1.66 for λ_t 0, 1.50 for λ_t 0.5, 1.49 for λ_t 1). Thus the planner uses the slopes that the setting opens.
- At 10 km/h, no run of these two sweeps went below m = 1 (0 of 540). At 20 km/h, 28 of 540 runs did (λ_t 0.5 and λ_t 1).
- On the small maps, 14 runs at 10 km/h and μ 0.5 had a smallest margin of 0.87 to 0.98, with no slide or roll.
- The measured margin can be below the m_lethal of the setting: for example, in 59 of the 360 runs with λ_t 0. The tilt check uses the planned path and speed. We think that the tracking error and the speed of the vehicle cause the difference. We did not do a test of this cause.

![Example paths](figures/report/fig11_example_paths.png)

*Figure 11. Two pairs of runs, λ_t 0 (orange) and λ_t 1 (blue). Background: slide margin at rest, μ / tan(slope), from the slope layer of the tilt check. The tilt check of the planner also uses the speed, the curvature, and the tip limits. Left: on Level7 at μ 0.3, λ_t 0 stops at the band of 1 ≤ m < 1.5 (`no_progress`, 101 m), and λ_t 1 crosses it (`goal`, 250 m, smallest margin 1.04). Right: on env1km at μ 0.5, λ_t 0 stops at a gully (`limit`, 102 m), and λ_t 1 crosses it (`goal`, 272 m, smallest margin 1.11).*

### R5. The ρ setting λ makes the paths shorter where the map has a wide ρ band, and the paths do not go on ρ < 1.

![Steps of lambda](figures/report/fig05_rho_lambda_steps.png)

*Figure 5. Steps of λ on the 10 small-map routes (`final_small_lambda`, μ 0.5 and 0.7, λ_t 1). Gray: one route and μ. Green: mean (right panel: median). Runs where both λ 0 and the λ of the point got to the goal.*

| λ | 0 | 0.25 | 0.5 | 0.75 | 1 |
|---|---|---|---|---|---|
| Mean length change against λ 0 | 0 % | −11.9 % | −19.3 % | −19.7 % | −19.7 % |
| Mean ρ exposure | 0.02 m | 0.46 m | 1.04 m | 0.97 m | 0.97 m |
| Median of the smallest ρ | 1.55 | 1.38 | 1.31 | 1.29 | 1.29 |

- The effect stops at about λ 0.5 on these routes.
- No run of the lock-step sweeps at 10 km/h drove on a cell with ρ < 1 (0 of 1,860 runs).

![Lambda by map](figures/report/fig06_rho_by_map.png)

*Figure 6. Path length of λ 1 against λ 0, pairs where both runs got to the goal. Right: the part of the map with a wide ρ band (band cells at 0.6 m or more from a cell with ρ < 0.9; docs/status.md, 2026-11-21).*

- Small maps: median −16.5 % (68 pairs). env1km: −0.2 % (45 pairs). Level7: 0.0 % (139 pairs).
- On Level7 and env1km, the planner has almost no ρ band to use. Thus λ has no effect on these maps (also in R2).

### R6. Speed sets the safety: no slide, roll, or flip at 10 km/h. 10 km/h is also the best speed on env1km.

![Speed](figures/report/fig07_speed.png)

*Figure 7. Left: outcomes for each speed on the five env1km selected routes, μ 0.5 and 0.7, λ 1, λ_t 1 (`final_e1_fixed` and `final_e1_speed`, 20 runs for each speed). Right: lock-step runs with a slide, roll, or flip, at 10 and 20 km/h.*

- env1km goals of 20: 12 at 5 km/h, 16 at 10 km/h, 13 at 15 km/h, 6 at 20 km/h. Flips start at 15 km/h. At 5 km/h, 3 runs were `stuck`.
- All lock-step runs: 0 of 1,860 runs at 10 km/h had a slide, roll, or flip. 26 of 752 runs at 20 km/h had one. The 12 lock-step runs that drove on ρ < 1 were all at 20 km/h.

### R7. On env1km, the route decides the result more than the settings do.

![Route against settings](figures/report/fig08_route_vs_settings.png)

*Figure 8. Each cell is one run of the random sweeps: a route (row) with one candidate setting (column). Rows and columns are sorted by goal rate. Explained variance: the share of the variance of the goal result that the route alone, or the setting alone, explains (η²).*

- env1km (`final_e1_random`): the route explains 76 % of the variance, the settings 2 %. 4 routes got to the goal with each of the 28 candidates, and 6 routes with none. The best candidate got to the goal on 8 of 16 routes.
- Level7 (`final_l7_random`): route 21 %, settings 17 %. Each route got to the goal with 58 % or more of the candidates.

### R8. Planning is fast on Level7 and slow on env1km. In real time, the slow planning causes more flips on env1km.

![Planning time and real time](figures/report/fig09_plan_time_realtime.png)

*Figure 9. Left: p95 of the planning time of each lock-step run. Right: the same 40 points of each map in lock-step and in real time (`final_l7_realtime`, `final_e1_realtime`).*

- Median p95 of the planning time: Level7 48 ms, small maps 0.24 s, env1km 0.69 s. A p95 of 50 ms or less (20 Hz): 53 % of the Level7 runs, 5 % of the small-map runs, 2 % of the env1km runs.
- Lock-step mode does not add the planning time to the sim time. Thus the lock-step runs on env1km are not a test at real time.
- Real time, Level7: the same 40 of 40 goals as in lock-step.
- Real time, env1km: 19 goals (lock-step 22) and 9 flipped runs (lock-step 2). In real time, the vehicle drives on the last plan while the planner searches, for up to 2 s. We think that this causes the flips. We did not do a test of this cause.

### R9. A larger search budget gives few new goals and makes each search much slower.

![Budget](figures/report/fig10_budget.png)

*Figure 10. 12 env1km routes (5 selected, 7 random routes with `limit`), μ 0.5, λ 1, λ_t 1, 10 km/h, window 30 m. Left: outcomes for each budget (5,000 from `final_e1_fixed` and `final_e1_tilt_rand`; 10,000 and 20,000 from `final_e1_budget`). Right: p95 of the planning time of the runs without a result.*

- Goals: 4 of 12 at 5,000 expansions, 5 at 10,000, 6 at 20,000.
- Median p95 of the planning time of the runs without a result: 4.3 s, 12.5 s, 18.9 s. 4 runs got to the wall-time limit of the sweep (`interrupted`).

## Suggested slides

| Slide | Title | Figure |
|---|---|---|
| 1 | The test maps: Level7, env1km, and the small maps | 12, 13 |
| 2 | The maps in Gazebo, and the terrain colors | 14, or the files in `figures/screenshots/` |
| 3 | Where the planner works: Level7 and small maps; env1km is hard | 1 |
| 4 | Friction, tilt risk, and speed decide the result | 2 |
| 5 | Tilt risk λ_t opens routes: 104 pairs against 1 | 3 |
| 6 | Example: λ_t 1 crosses the slope that λ_t 0 cannot use | 11 (and a side-by-side video) |
| 7 | The planner uses the tilt margin, and stays safe at 10 km/h | 4 |
| 8 | ρ risk λ: up to 20 % shorter paths where the map has a ρ band | 5, 6 |
| 9 | Speed: 10 km/h is safe and the best on env1km | 7 |
| 10 | On env1km, the route decides | 8 |
| 11 | Planning time and real time | 9 |
| 12 | A larger budget does not solve env1km | 10 |

Videos for slides 6 and 9: `results/recordings/final_videos_2026-11-30/side_by_side/` (`A_l7_tilt_05`, `B_e1_tilt_02`, `E_e1_speed_01`), and `index.md` in that folder.

## Limits of these results

- Each point has one run. A lock-step run gives the same result again, but the result can change with a small change of the route or the settings. The figures show the spread over routes and settings, not over repeats.
- The selected routes come from a route search for routes where λ_t or λ changes the result. Thus the effects on the selected routes are larger than on usual routes (R3).
- In the random sweeps (`final_*_random`), the candidates are not a full grid. Use the `fixed` sweeps for the effect of one setting (R2).
- The real-time sweeps have 40 runs on each map, and a real-time run does not give the same result again.
- Figure 11 shows the slide margin at rest. The planner uses the full tilt check (speed, curvature, slide, and tip).
