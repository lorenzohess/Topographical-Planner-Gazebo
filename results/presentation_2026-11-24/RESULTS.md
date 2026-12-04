# Risk-aware lattice planning in Gazebo: tilt risk and passability risk

Results brief for a LaTeX Beamer deck. Written 2026-11-23 from the measurements of 2026-11-19 to 2026-11-21
(desktop "faith", Topographical-Planner-Gazebo). All numbers come from `docs/status.md` and the sweep folders
`results/sweeps/<name>/` of the repository.

**For the agent that builds the deck**

- All figures are in `figures/` next to this file. Use `\graphicspath{{figures/}}`. The file names below are exact.
- `fig_*` figures were made for this deck (white background, large fonts). `sweep_*` and `plot_*` are the
  original plots of the sweep tools (smaller fonts, more detail). Prefer `fig_*` where both exist.
- `still_*.jpg` are frames of the Gazebo recordings. Their aspect ratio is wide (side by side, 3.6:1 or 5.4:1).
  Use the full slide width (`width=\textwidth`).
- `videos/` has the matching videos. Beamer can link them (`\href{run:videos/<file>.mp4}{...}`); do not embed them.
- A suggested slide plan is in Section 9. Speaker notes are under each section ("Say:").
- Notation: λ = `\lambda` (passability risk setting), λ_t = `\lambda_t` (tilt risk setting), ρ = `\rho`,
  μ = `\mu` (ground friction), φ = `\varphi`.

---

## 1. One-slide summary

1. **Tilt risk: shown.** On the 1 km map env1km (5 hard routes, 540 Gazebo runs), the tilt risk setting λ_t
   raised the goal rate from 16 % (λ_t 0) to 37 % (λ_t 0.5) and 41 % (λ_t 1). On Level7, λ_t 1 reached the goal on
   routes where λ_t 0 could not, and on one route it drove 25 % less. With the tilt check on, no run slid or rolled
   in the 7-run Level7 comparison; two flips became a goal or a safe stop.
2. **Passability (ρ) risk: shown, but only on maps that have wide areas of moderate ρ.** On env1km and Level7,
   λ had no effect (goal rate 32 / 32 / 31 %), because the moderate-ρ band is only a thin rim (0.26 % of env1km).
   On designed "showcase" maps with wide moderate-ρ areas, λ > 0 drove 9 % to 57 % shorter paths, and the
   ρ weight w set how much risk the planner took: for example 273 m with exposure 0 (λ 0), 235 m with 0.4 m
   (λ 1, w 4), 220 m with 27 m (λ 1, w 0.25).
3. **Gazebo recordings repeat the sweep runs exactly** (same length and exposure to 0.1 m), so the videos show
   the measured behaviour.

---

## 2. Background: the two risk terms in the planner

The planner is a state-lattice A* search with a receding horizon (window 20 m to 30 m), driving a box model of
an MRZR (1242 kg, CG height 0.61 m, track 1.2 m, wheelbase 2.04 m) in Gazebo, lock-stepped.

**Passability risk ρ (from the PRMM).** ρ is a per-cell, per-heading passability value (lower is worse).

| Class | ρ range | Planner behaviour |
|---|---|---|
| lethal | ρ < τ_min = 0.9 | never allowed |
| risk band | 0.9 ≤ ρ < τ_safe = 1.5 | allowed only if ρ ≥ τ_lethal; costs extra |
| safe | ρ ≥ 1.5 | no extra cost |

- τ_lethal = τ_safe − λ (τ_safe − τ_min). λ = 0 blocks the whole band; λ = 1 opens it down to 0.9.
- Cost per metre: 1 + w φ(ρ), with φ = clamp((τ_safe − ρ)/(τ_safe − τ_min), 0, 1) ∈ [0, 1] and
  w = `costfield.risk_weight` (default 4).
- **ρ exposure** (metric) = ∫ φ(ρ) ds along the driven path, at the vehicle heading [m]. 0 = never in the band.

**Tilt risk (tilt check, added 2026-11-19).** At each pose (every 0.1 m), the planner computes the tilt margin m
at the CG from the ground slope (least-squares plane of radius 1 m), speed and curvature. m is the smallest of
four margins: slide (μ f_n / |f_xy|), side tip, tip back, tip forward. m = 1 is at the physical limit.

- m_lethal = m_safe − λ_t (m_safe − m_min), with m_min 1.0, m_safe 1.5. λ_t = 0: m ≥ 1.5 everywhere;
  λ_t = 1: down to m = 1.0. Default λ_t 0.5 → m_lethal 1.25.
- Between m_lethal and m_safe each metre costs w_t r(m), r = clamp((m_safe − m)/(m_safe − m_min), 0, 1).
  w_t = `tilt.risk_weight` (4 in all sweeps).
- **Tilt exposure** = ∫ r(m) ds along the driven path [m].
- At rest, m = 1 at slopes of 35.0° (μ 0.7), 26.6° (μ 0.5), 16.7° (μ 0.3); with m = 1.5 the slide limit is
  25.0°, 18.4°, 11.3°.

Figure: `theory_tilt_3d.png` (from the tilt theory notes: vehicle on a slope, force components).

Say: λ and λ_t are the same rule on two different risk measures: how far into the "risky but possibly
passable" band the planner may go. The weight decides how much it pays to be there.

---

## 3. Tilt risk on Level7 (first evidence, 2026-11-19)

### 3.1 Seven earlier runs again, tilt check off vs on (Gazebo)

| Run | Tilt off | Tilt on (λ_t 0.5) | Tilt off: m_min, slide/roll | Tilt on: m_min, slide/roll |
|---|---|---|---|---|
| hard3, μ 0.7, 20 km/h | goal 166.35 m | goal 218.07 m | 2.22, 0 m | 2.33, 0 m |
| hard3, μ 0.3, 30 km/h, reverse on | no progress 277.81 m | no progress 125.56 m | 1.44, 0 m | 3.12, 0 m |
| hard3, μ 0.3, 30 km/h | goal 171.95 m | no progress 199.68 m | **0.32, 28.77 m** | 1.58, 0 m |
| rand11, μ 0.5, 30 km/h | **flipped** 127.97 m | no progress 211.97 m | 0.58, 22.54 m | 1.31, 0 m |
| rand17, μ 0.5, 10 km/h | **flipped** 57.29 m | **goal** 176.14 m | 2.23, 0 m | 4.23, 0 m |
| rand11, μ 0.5, 10 km/h | stuck 108.71 m | **goal** 168.38 m | 2.80, 0 m | 2.56, 0 m |
| rand4, μ 0.5, 10 km/h | goal 383.59 m | goal 383.59 m | 3.45, 0 m | 3.45, 0 m |

- With the tilt check, **no run slid, rolled or flipped**. Two flips and one "stuck" became goal or a safe stop.
  The one "goal" that slid/rolled for 28.8 m (m_min 0.32, below the physical limit) became a safe stop.
- rand17's flip was on a rock, not on a slope; with the tilt check, the path was different and missed the rock.
- The roll and pitch predicted by the slope layer agreed with Gazebo: RMS 0.18° to 2.35° (roll),
  0.78° to 2.17° (pitch), at less than 3 m/s.

Figures: `still_level7_rand17_tilt_off_vs_on_t24_flip.jpg` (left: tilt off, flipped after 57 m; right: tilt on,
still driving), `still_level7_rand17_tilt_off_vs_on_t22.jpg` (just before), `still_level7_hard3_tilt_off_vs_on_t50.jpg`.
Videos: `videos/level7_rand17_mu0p5_lam1_geo0_dyn0_v10_rev0_w10_tilt_off_vs_on_overlay.mp4`, `videos/level7_hard3_mu0p3_lam1_geo0_dyn1_v30_rev0_w30_tilt_off_vs_on_overlay.mp4`.

Say: the tilt check is first a safety layer: it removed every slide, roll and flip in this set.

### 3.2 λ_t opens routes (route search + Gazebo)

A route search looked for start–goal pairs where λ_t = 1 gives a different path from λ_t = 0. Scripted runner
(the same planner without Gazebo), tilt check on:

| Search | Candidates | Both reach goal | Only λ_t 1 reaches goal | Neither |
|---|---|---|---|---|
| Level7, μ 0.3 | 15 | 0 | 5 | 10 |
| Level7, μ 0.5 | 13 | 1 | 5 | 7 |

Gazebo recordings of three candidates (no run slid, sideslip 0 m):

| Route | λ_t | Outcome | Driven | m_min | Length with m < 1.5 |
|---|---|---|---|---|---|
| rstilts μ 0.3 #5 | 0 | no progress | 92.05 m | 1.50 | 0 m |
| rstilts μ 0.3 #5 | 1 | **goal** | 173.71 m | 1.06 | 53.31 m |
| rstilts μ 0.5 #9 | 0 | no progress | 141.40 m | 1.48 | 0.75 m |
| rstilts μ 0.5 #9 | 1 | **goal** | 279.64 m | 1.10 | 51.52 m |
| rstilts μ 0.5 #12 | 0 | goal | 324.78 m | 1.54 | 0 m |
| rstilts μ 0.5 #12 | 1 | goal | **243.85 m (−25 %)** | 1.45 | 16.84 m |

Figures: `plot_level7_lambda_t_pair_mu0p3.png` (top view, purple = slope too steep at rest for m ≥ 1.5;
λ_t 0 cannot leave the start area, λ_t 1 crosses the slope), `still_level7_rstilts12_lt0_vs_1_t40.jpg`,
`still_level7_rstilts5_lt0_vs_1_t30.jpg`.
Videos: `videos/level7_rstilts_mu0p5_12_lambda_t_0_vs_1_overlay.mp4`, `videos/level7_rstilts_mu0p3_5_lambda_t_0_vs_1_overlay.mp4`.

Say: accepting a margin down to about 1.05–1.1 (instead of 1.5) lets the vehicle cross slopes that the
conservative setting treats as walls. It still never went below 1.

---

## 4. Tilt risk on env1km: the 540-run sweep `e1_fixed_hard` (2026-11-20)

**Setup.** env1km (1 km × 1 km, 0.1 m cells). 5 hard routes (80 m to 220 m straight-line) from a route search
where only the risk-taking setting reached the goal. Full factorial: μ (0.3, 0.5, 0.7) × λ (0, 0.5, 1) ×
λ_t (0, 0.5, 1) × speed (10, 20 km/h) × window (20, 30 m) = 108 runs per route, 540 runs in Gazebo, 11 h.
Tilt, geometric and dynamic checks on; 5000 expansions per search.

**Outcomes.** 170 goal, 234 no progress, 109 limit, 12 stuck, 5 flipped, 10 wall-time limit.
μ 0.3: 0 of 180 reached the goal (too slippery for these routes).

| Setting | Goal rate |
|---|---|
| λ_t 0 / 0.5 / 1 | **16 % / 37 % / 41 %** |
| λ 0 / 0.5 / 1 | 32 % / 32 % / 31 % |
| 10 km/h / 20 km/h | 49 % / 14 % |
| window 20 m / 30 m | 26 % / 37 % |

At μ 0.5 and 0.7 (360 runs), goal rate by λ_t: 10 km/h 47 % / 85 % / 88 %; 20 km/h 2 % / 27 % / 35 %.

Runs with goal at μ 0.5 and 0.7, 10 km/h (of 20 per cell):

| | λ_t 0 | λ_t 0.5 | λ_t 1 |
|---|---|---|---|
| λ 0 | 10 | 16 | 18 |
| λ 0.5 | 9 | 17 | 19 |
| λ 1 | 9 | 18 | 16 |

Tilt values of the runs that reached the goal:

| λ_t | Runs with goal | Mean tilt exposure | Max tilt exposure | Median m_min | Smallest m_min |
|---|---|---|---|---|---|
| 0 | 29 | 0.01 m | 0.18 m | 1.62 | 1.36 |
| 0.5 | 67 | 0.61 m | 8.21 m | 1.48 | 0.78 |
| 1 | 74 | 0.75 m | 8.88 m | 1.47 | 0.78 |

**Frontier** (Pareto set over length, ρ exposure, tilt exposure, planning time p95, per route and μ): 49 runs;
47 used 10 km/h; 38 used λ_t 0.5 or 1. The setting μ 0.5, λ 1, λ_t 0.5, 10 km/h, window 30 m was on the
frontier of all 5 routes. Route #16 at μ 0.5: the frontier goes from 224 m with tilt exposure 1.39 m to 240 m
with 0.13 m (a real length-vs-tilt-risk trade-off).

**ρ on env1km.** The largest ρ exposure of any run with goal was 0.09 m: the planner almost never used the band.

**Flips (honest note).** 5 runs flipped, all at μ 0.7, 20 km/h, λ 1, λ_t 0.5 or 1. Four on #16 at the same place
(281.4, 135.4) m: the vehicle pitched 45° nose-up at 2.8 m/s on a spot where ρ at the heading dropped to 0.58
(lethal) over 0.5 m. The tilt margin of these runs stayed ≥ 1.60, so this is a ρ / tracking problem at
20 km/h, not a tilt-check failure. The same runs with λ 0 or 0.5 did not flip.

Figures:
- `fig_e1_goal_rate_tilt_vs_rho.png`: **main figure**, goal rate by λ_t vs by λ.
- `fig_e1_goal_rate_tilt_by_speed.png`: by λ_t and speed (μ 0.5, 0.7).
- `sweep_e1_fixed_hard_paths_rsbothh_mu0p5_16.png`: driven paths of the frontier on route #16 (background worst ρ,
  red < 1 < green).
- `sweep_e1_fixed_hard_frontier_rsbothh_mu0p5_16.png`: frontier, length vs tilt exposure (colour: planning time).
- `sweep_e1_fixed_hard_goal_rate.png`, `sweep_e1_fixed_hard_outcomes.png`: all parameters / all outcomes.

Say: on a realistic 1 km map, taking tilt risk more than doubles the goal rate on hard routes, and the
measured tilt margin stays at or above about 0.8 at worst. The passability setting λ does nothing here, which
led to the next question.

---

## 5. Why λ (ρ) did nothing on env1km and Level7: the band check

ρ on these maps jumps from ≥ 1.5 to < 0.9 in a rim about 0.3 m wide around obstacles. A vehicle about 1.2 m wide
cannot drive "in" such a rim. We defined a map measure:

**Wide band** = cells with 0.9 ≤ ρ < 1.5 (worst heading) that are at least 0.6 m (half the vehicle width) from
any lethal cell, as % of the map.

| Map | Size | Wide band | Patches ≥ 25 m² | Largest wide patch |
|---|---|---|---|---|
| Level7 | 1 km | 0.03 % | 0 | not recorded |
| env1km | 1 km | 0.26 % | 0 | 6.7 m² |
| Simran rock fields, 30° slope mask (m30_terrain_0018) | 100 m | 2.90 % | 0 | 2.3 m² |
| show_iso_0001 (isotropic roughness) | 250 m | 1.79 % | 0 | 8.9 m² |
| ssw_terrain_0027 (rough ground, no rocks) | 100 m | 6.17 % | 0 | 2.9 m² |
| show_ridge_0005 (concentric ridges) | 450 m | 5.78 % | 76 | 347.9 m² |
| show_ridge_0001 (concentric ridges) | 250 m | 5.88 % | 23 | 250.9 m² |
| show_stripe_0001 (straight rough band) | 250 m | 10.84 % | 31 | 225.1 m² |

The size of the patches matters as much as the percentage: ssw_terrain_0027 has 6 % wide band, but in patches of
less than 3 m², and λ changed its paths by only 7 % to 14 %. The ridge and stripe maps have patches of hundreds
of m², and λ changed their paths by up to 57 %.

A second agent on another computer (with Unreal and the PRMM tools) searched its datasets with this check
overnight and then generated new terrains for it. The "showcase" maps were designed for this demonstration:
a rough zone (ridges or roughness) with wide band ρ, a smooth ring around it, and routes across it.

Figure: `fig_band_check.png`.

Say: it is not that λ does not work. These maps simply offer no moderate-risk ground wide enough to drive on.
"Harder" maps would not help; maps with wide moderate-risk areas do.

Weight ladder on env1km (scripted runner, 13 routes, w = 4, 1, 0.25, 0.05): lowering w changed only 2 routes;
the sweep `e1_rho_fixed` (60 Gazebo runs) confirmed: ρ exposure 0.0 m on all runs with goal, no effect of λ or w.
Figure: `sweep_e1_rho_goal_rate.png`.

---

## 6. ρ risk on synthetic terrains (intermediate steps, 2026-11-21)

### 6.1 Simran rock fields (100 m, without slope mask) — `simran_rho_fixed`, 120 runs

- Goal rate by λ: **0 % (λ 0), 40 % (λ 0.5), 50 % (λ 1)**. With λ 0, the first search hit the expansion limit
  (no path through the rock field without the band).
- But 48 of 120 runs got **stuck** on rocks in Gazebo: the PRMM rates these small rocks as passable
  (a known PRMM limitation).
- **Correction:** these PRMMs had no 30° slope mask (25.7 % of cells steeper than 30° in a median terrain). With
  the masked PRMMs, the effect of λ shrank to 4 % to 14 % shorter paths. Do not present the 0 % → 50 % as the
  main ρ result.

Figure: `sweep_simran_goal_rate.png` (optional, with the caveat).

### 6.2 Rough ground without rocks, slope mask (ssw terrains) — `ssw_rho_fixed`, 60 runs

- 54 goal, 6 limit; no stuck, no flip.
- λ 0: 20/20 goal, mean 82.5 m, ρ exposure 0.0 m. λ 1: 18/20, mean 73.0 m, 0.09 m (**7 % to 14 % shorter**).
- The weight changed exposure at equal length: route 4, λ ≥ 0.5, 66 m in all runs: exposure 0.00 m (w 4)
  vs 0.23 m to 0.30 m (w 0.25).

Figures: `sweep_ssw_paths_rsrhobandt_mu0p7_4.png`, `sweep_ssw_frontier_rsrhobandt_mu0p7_4.png`.

Say: the first clean ρ effect, but small, because the terrains are small (100 m) and the band patches are small.

---

## 7. ρ risk on the showcase maps: the main ρ result

### 7.1 `showcase_rho_fixed` (show_ridge_0001 and show_iso_0001, 250 m), 144 runs

8 routes × μ (0.5, 0.7) × λ (0, 0.5, 1) × w (4, 1, 0.25), 10 km/h, window 30 m, tilt check on (λ_t 0.5, w_t 4).
123 goal, 12 no progress, 4 limit, 3 stuck, 2 wall-time limit, 0 flipped.

show_ridge_0001 at μ 0.7 (length, ρ exposure):

| Route | λ 0 | λ 1, w 4 | λ 1, w 1 | λ 1, w 0.25 |
|---|---|---|---|---|
| west–east | 147 m, 0.1 m | 128 m, 0.7 m | 126 m, 2.0 m | 123 m, 14.0 m |
| south–north | 147 m, 0.1 m | 129 m, 0.7 m | 127 m, 1.4 m | 121 m, 14.8 m |
| southwest–northeast | 155 m, 0.2 m | 125 m, 3.4 m | 124 m, 4.2 m | 121 m, 13.6 m |
| northwest–southeast | no goal (stopped at 101 m) | 124 m, 1.7 m | 121 m, 3.0 m | 120 m, 5.4 m |

- Means of the runs with goal on show_ridge_0001 (both μ): λ 0 153.3 m / 0.06 m; λ 1 w 4 141.7 m / 0.97 m;
  λ 1 w 0.25 138.9 m / 6.91 m.
- At μ 0.5 the picture is mixed (the ridge flanks reach 29.5°, so the tilt check also acts): on two routes only
  λ > 0 reached the goal, on one only λ 0.
- show_iso_0001 (smaller band patches): west–east λ 0 186 m vs λ 1 123 m; other routes differ by ≤ 10 m.
- Frontier: λ 1 settings are candidates on 30 (route, μ) groups, λ 0.5 on 12, λ 0 on 10.

Figure: `fig_ridge0001_length_by_setting.png`, `sweep_showcase_frontier_show_ridge_0001_west_east.png`.

### 7.2 `showcase2_rho_fixed` (ridge spacings 3–5 m, a 450 m map, stripe maps), 90 runs — cleanest result

5 routes × μ (0.5, 0.7) × λ (0, 0.5, 1) × w (4, 1, 0.25). **87 goal, 3 no progress, 0 stuck, 0 flipped.**

Length and ρ exposure at μ 0.7 (λ 0.5 and λ 1 equal unless two values given):

| Route | λ 0 (any w) | λ > 0, w 4 | λ > 0, w 1 | λ > 0, w 0.25 |
|---|---|---|---|---|
| ridge_0002 west–east | 145 m, 0.0 m | 127 m, 0.6 m | 124 m, 4.0 m | 120 m, 15.9 m (λ 1) |
| ridge_0003 west–east | 138 m, 0.0 m | 125 m, 0.5 m | 124 m, 1.4 m | 120 m, 13.8 m (λ 1) |
| **ridge_0005 west–east (450 m map)** | **273 m, 0.0 m** | **235 m, 0.4 m** | 224 m, 10.3 m | **220 m, 27.0 m** (λ 1) |
| stripe_0001 west–east | 186 m, 0.0 m | 85 m, 1.6 m (λ 1) | 83 m, 4.0 m (λ 1) | 80 m, 8.4 m (λ 1) |
| stripe_0002 southwest–northeast | 180 m, 0.0 m | 119 m, 4.0 m | 115 m, 7.1 m | 113 m, 8.1 m |

- **λ decides whether the band is usable; w decides how much of it is used.** λ = 0 always drove around
  (exposure 0); λ > 0 cut 9 % to 57 % of the length; lowering w moved along a clean length-vs-exposure trade-off.
- The effect held at μ 0.5 too: λ 0 141 m to 286 m with exposure 0.0 m, λ > 0 w 0.25 117 m to 225 m with
  5.6 m to 25.3 m.

Figures:
- `fig_showcase_length_vs_rho_exposure.png`: **main ρ figure**, one panel per route, length vs exposure;
  blue = λ 0, orange = λ 1 with w 4 → 1 → 0.25.
- `sweep_showcase2_frontier_show_ridge_0005_west_east.png`: frontier of ridge_0005 at both μ (colour = planning time).
- `sweep_showcase2_paths_show_stripe_0001_west_east.png`, `sweep_showcase2_paths_show_stripe_0002_southwest_northeast.png`:
  paths over the stripe maps (λ 0 drives around the stripe end, λ > 0 crosses it).
- `sweep_showcase2_goal_rate.png`.

Say: this is the clean demonstration: same map, same route, three settings, three different behaviours,
each one measured and repeatable.

### 7.3 Recordings (Gazebo, chase camera, overlay)

Each recording repeats a sweep run; the numbers agree with the sweep:

| Recording | Driven, ρ exposure (recording) | Sweep |
|---|---|---|
| show_ridge_0005 W–E, λ 0 | 273.33 m, 0.00 m | 273.33 m, 0.00 m |
| show_ridge_0005 W–E, λ 1, w 4 | 234.66 m, 0.38 m | 234.66 m, 0.38 m |
| show_ridge_0005 W–E, λ 1, w 0.25 | 220.09 m, 27.01 m | 220.09 m, 27.01 m |
| show_ridge_0001 W–E, λ 0 | 147.06 m, 0.06 m | 147.06 m, 0.06 m |
| show_ridge_0001 W–E, λ 1, w 4 | 128.29 m, 0.70 m | 128.28 m, 0.71 m |
| show_ridge_0001 W–E, λ 1, w 0.25 | 123.23 m, 14.61 m | 123.31 m, 14.03 m |

(show_ridge_0001 differs slightly because its recording used a smaller collision-only world.)

Overlay in the videos: planned path (blue line), gauges for speed, planner speed cap, controller command,
tilt margin, and "ρ at the vehicle (heading)" with marks at 0.9 and 1.5; label chips "tilt check on · λt 0.5"
and "ρ risk · λ · weight". Ground colour: red ρ < 0.9, amber/yellow band, green ρ ≥ 1.5.

Figures:
- `fig_paths_show_ridge_0005_three_settings.png`: **top view of the three recorded paths** on ridge_0005.
- `fig_paths_show_ridge_0001_three_settings.png`: the same for ridge_0001.
- `still_ridge0005_three_way_t45.jpg`, `still_ridge0005_three_way_t85.jpg` (λ 0 | λ 1 w 4 | λ 1 w 0.25; at 85 s
  the w 0.25 run has already reached the goal after 220 m), `still_ridge0001_three_way_t28.jpg`.
- Videos: `videos/showcase2_ridge0005_we_mu0p7_three_way_overlay.mp4` (108 s),
  `videos/showcase_ridge0001_we_mu0p7_three_way_overlay.mp4` (61 s),
  `videos/showcase2_ridge0005_we_mu0p7_lambda_0_vs_1_overlay.mp4`.

**Note for the path figures:** the background is the *worst-heading* ρ. ρ depends on the heading: driving
*along* a ridge is safe (ρ ≥ 1.5 at that heading), driving *across* it is in the band. The λ 0 paths therefore
cross yellow rings in the top view but drive along the rings, with exposure 0.0 m. The λ 1, w 0.25 path on
ridge_0005 goes straight across all ridges (27 m of exposure).

---

## 8. Conclusions, limitations, next steps

**Conclusions**
- The tilt risk setting λ_t is effective on realistic terrain: +25 percentage points goal rate on hard env1km
  routes, up to 25 % shorter paths on Level7, no slides or rolls caused by tilt in the compared runs.
- The passability risk setting λ is effective when the terrain offers wide moderate-risk ground: up to 57 %
  shorter paths, and the risk weight gives a monotone, controllable length-vs-exposure trade-off.
- A simple map statistic (wide-band %) predicts whether λ can matter on a map. env1km 0.26 %, showcase maps 6–11 %.
- Recordings reproduce the sweep runs, so the videos are evidence, not illustrations.

**Limitations**
- The showcase maps are designed terrains (no rocks, slopes ≤ about 25°), not field data.
- On the Simran rock fields, the PRMM rated small rocks as passable, so 40 % of runs got stuck in Gazebo.
- 20 km/h runs flipped on env1km where ρ at the heading fell below 0.9 (tracking/ρ, not tilt).
- μ 0.3 on env1km: no setting reached the goal.
- The 0.05 m-cell terrains (`simran_singlehead6h`) were not swept: the loop assumes 0.1 m cells.

**Next steps (suggested)**
- Field-like maps with wide moderate-ρ areas (or a PRMM that better separates small rocks).
- Random-route sweeps on the showcase maps to test how the frontier settings generalize.
- Combined λ / λ_t sweeps on one map that has both wide ρ band and slopes near the tilt limit.

---

## 9. Suggested slide plan (about 14 slides)

| # | Title | Content | Figure |
|---|---|---|---|
| 1 | Title | Risk-aware lattice planning: tilt and passability risk in Gazebo | – |
| 2 | Summary | Section 1, three bullets | – |
| 3 | Two risk terms | Section 2 table + rule τ_lethal / m_lethal | `theory_tilt_3d.png` |
| 4 | Tilt check as safety layer | Table 3.1 (shortened) | `still_level7_rand17_tilt_off_vs_on_t24_flip.jpg` |
| 5 | λ_t opens routes (Level7) | Table 3.2 | `plot_level7_lambda_t_pair_mu0p3.png` |
| 6 | 540-run sweep on env1km | setup + goal rates | `fig_e1_goal_rate_tilt_vs_rho.png` |
| 7 | Speed and the frontier | λ_t × speed, frontier on #16 | `fig_e1_goal_rate_tilt_by_speed.png`, `sweep_e1_fixed_hard_frontier_rsbothh_mu0p5_16.png` |
| 8 | Why λ did nothing | band check | `fig_band_check.png` |
| 9 | Designed showcase maps | ridge / stripe description | `still_ridge0005_three_way_t45.jpg` |
| 10 | Three settings, three paths | ridge_0005 numbers | `fig_paths_show_ridge_0005_three_settings.png` |
| 11 | λ opens, w tunes | Table 7.2 | `fig_showcase_length_vs_rho_exposure.png` |
| 12 | Repeatable in Gazebo | recordings table, link to video | `still_ridge0005_three_way_t85.jpg` |
| 13 | Limitations | Section 8 | – |
| 14 | Next steps | Section 8 | – |

Backup slides: Table 4 (λ × λ_t), Simran/ssw intermediate results (Section 6), show_ridge_0001 table (7.1)
with `fig_ridge0001_length_by_setting.png`, `fig_paths_show_ridge_0001_three_settings.png`.

---

## 10. File list

`figures/`

| File | Content |
|---|---|
| `fig_e1_goal_rate_tilt_vs_rho.png` | env1km goal rate by λ_t vs by λ (540 runs) |
| `fig_e1_goal_rate_tilt_by_speed.png` | env1km goal rate by λ_t and speed (μ 0.5, 0.7) |
| `fig_band_check.png` | wide-band % per map |
| `fig_showcase_length_vs_rho_exposure.png` | showcase2: length vs ρ exposure, 5 routes, μ 0.7 |
| `fig_ridge0001_length_by_setting.png` | show_ridge_0001: length per route and setting, μ 0.7 |
| `fig_paths_show_ridge_0005_three_settings.png` | top view, 3 recorded paths, ridge_0005 |
| `fig_paths_show_ridge_0001_three_settings.png` | top view, 3 recorded paths, ridge_0001 |
| `plot_level7_lambda_t_pair_mu0p3.png` | Level7 λ_t 0 vs 1, two routes, μ 0.3 |
| `sweep_e1_fixed_hard_*.png` | original sweep plots of e1_fixed_hard (paths, frontier on #16, goal rate, outcomes) |
| `sweep_e1_rho_goal_rate.png` | e1_rho_fixed goal rate (no effect of λ, w) |
| `sweep_simran_goal_rate.png` | simran_rho_fixed goal rate (unmasked PRMMs; see caveat) |
| `sweep_ssw_*.png` | ssw_rho_fixed route 4 paths and frontier |
| `sweep_showcase_frontier_show_ridge_0001_west_east.png` | showcase_rho_fixed frontier |
| `sweep_showcase2_*.png` | showcase2_rho_fixed frontier (ridge_0005), stripe paths, goal rate |
| `still_*.jpg` | frames of the side-by-side Gazebo videos |
| `theory_tilt_3d.png` | tilt geometry (from the theory notes) |

`videos/` (side-by-side recordings with overlay, H.264 mp4):

| File | Content |
|---|---|
| `showcase2_ridge0005_we_mu0p7_three_way_overlay.mp4` | λ 0 \| λ 1 w 4 \| λ 1 w 0.25, ridge_0005 |
| `showcase2_ridge0005_we_mu0p7_lambda_0_vs_1_overlay.mp4` | λ 0 vs λ 1 (w 4), ridge_0005 |
| `showcase_ridge0001_we_mu0p7_three_way_overlay.mp4` | the three settings, ridge_0001 |
| `level7_rstilts_mu0p5_12_lambda_t_0_vs_1_overlay.mp4` | Level7 λ_t 0 vs 1 (325 m vs 244 m) |
| `level7_rstilts_mu0p3_5_lambda_t_0_vs_1_overlay.mp4` | Level7 λ_t 0 (no progress) vs 1 (goal) |
| `level7_rand17_mu0p5_lam1_geo0_dyn0_v10_rev0_w10_tilt_off_vs_on_overlay.mp4` | tilt check off (flip) vs on (goal) |
| `level7_hard3_mu0p3_lam1_geo0_dyn1_v30_rev0_w30_tilt_off_vs_on_overlay.mp4` | tilt off (slides 28.8 m) vs on (safe stop) |
