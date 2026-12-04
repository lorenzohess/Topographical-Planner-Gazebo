# Final videos (2026-11-30)

Written: 2026-11-30 15:53.

These videos show runs of the `final_*` sweeps. Each video is a new recording of one sweep run, with the same settings in lock-step mode. Lock-step mode is deterministic, thus the recording repeats the sweep run. The column "Check" compares the outcome and the driven length of the recording with the sweep run (SAME: the outcome is the same and the length is less than 0.5 m different).

Each single video (`single/`) has an overlay: the planned path and gauges. Each side-by-side video (`side_by_side/`) shows two runs of the same route on the same world. The left run is the first setting in the name, the right run is the second setting.

Terms: λ is the ρ (passability) risk weight. λ_t is the tilt-margin risk weight. μ is the ground friction. "exp." is the exposure: the length driven where the margin is low.

The source data of each video is in `results/recordings/<recording name>/` (metrics.json, run.npz, stills). The frames/ and frames_overlay/ folders there are only working files.

Contents: 32 side-by-side videos and 82 single videos, 994 MB in total. Check: 82 of 82 recordings are SAME as the sweep run.

## Groups

- **A_l7_tilt**: Level7, selected tilt routes (rstilts, hard3). λ_t 0 against λ_t 1, with all other settings the same. Color: tilt margin.
- **D_small_rho**: Small designed maps. λ 0 against λ 1 (the ρ term), μ 0.7. Two extra single runs at λ 0.25. Color: ρ.
- **B_e1_tilt**: env1km, hard routes (rsbothh). λ_t 0 against λ_t 1. Color: tilt margin.
- **E_e1_speed**: env1km, hard routes. 10 km/h against 20 km/h. Two extra single runs at 15 km/h from final_e1_speed.
- **C_rand_tilt**: Random routes (final_l7_tilt_rand, final_e1_tilt_rand) where λ_t 0 and λ_t 1 give a different result.
- **H_budget**: env1km. Search budget 5000 expansions against 10000 or 20000 (final_e1_budget).
- **F_fail**: Runs that do not get to the goal: examples of each failure type.
- **G_good**: Long runs that get to the goal with good numbers.

## Side-by-side videos

### A_l7_tilt

| File | Left | Right | Length | Size |
|---|---|---|---|---|
| `A_l7_tilt_01_hard3_mu0.3_v20_w20_lt0_vs_lt1.mp4` | no_progress, 276.8 m, tilt margin min 1.39, tilt exp. 0.25 m, ρ min 1.80, ρ exp. 0.00 m | goal, 235.3 m, tilt margin min 1.28, tilt exp. 4.15 m, ρ min 2.19, ρ exp. 0.00 m | 87 s | 4.5 MB |
| `A_l7_tilt_02_hard3_mu0.7_v20_w20_lt0_vs_lt1.mp4` | no_progress, 246.6 m, tilt margin min 2.62, tilt exp. 0.00 m, ρ min 3.39, ρ exp. 0.00 m | goal, 171.3 m, tilt margin min 1.32, tilt exp. 0.34 m, ρ min 2.15, ρ exp. 0.00 m | 83 s | 3.9 MB |
| `A_l7_tilt_03_rstilts_mu0p3_5_mu0.3_v20_w20_lt0_vs_lt1.mp4` | no_progress, 92.0 m, tilt margin min 1.50, tilt exp. 0.00 m, ρ min 3.39, ρ exp. 0.00 m | goal, 173.7 m, tilt margin min 1.06, tilt exp. 25.33 m, ρ min 3.00, ρ exp. 0.00 m | 55 s | 2.5 MB |
| `A_l7_tilt_04_rstilts_mu0p3_5_mu0.3_v10_w20_lt0_vs_lt1.mp4` | no_progress, 63.1 m, tilt margin min 1.73, tilt exp. 0.00 m, ρ min 2.80, ρ exp. 0.00 m | goal, 205.9 m, tilt margin min 1.21, tilt exp. 5.55 m, ρ min 2.78, ρ exp. 0.00 m | 84 s | 4.6 MB |
| `A_l7_tilt_05_rstilts_mu0p3_7_mu0.3_v20_w30_lt0_vs_lt1.mp4` | no_progress, 100.9 m, tilt margin min 1.53, tilt exp. 0.00 m, ρ min 2.46, ρ exp. 0.00 m | goal, 249.6 m, tilt margin min 1.04, tilt exp. 29.44 m, ρ min 2.14, ρ exp. 0.00 m | 66 s | 3.3 MB |
| `A_l7_tilt_06_rstilts_mu0p3_7_mu0.3_v10_w20_lt0_vs_lt1.mp4` | no_progress, 123.3 m, tilt margin min 1.69, tilt exp. 0.00 m, ρ min 3.27, ρ exp. 0.00 m | goal, 221.4 m, tilt margin min 1.01, tilt exp. 13.70 m, ρ min 2.61, ρ exp. 0.00 m | 88 s | 4.9 MB |
| `A_l7_tilt_07_rstilts_mu0p5_12_mu0.3_v20_w30_lt0_vs_lt1.mp4` | no_path, 0.0 m, tilt margin min 1.25, tilt exp. 0.00 m, ρ min 3.39, ρ exp. 0.00 m | goal, 429.5 m, tilt margin min 1.07, tilt exp. 11.68 m, ρ min 2.64, ρ exp. 0.00 m | 119 s | 5.3 MB |
| `A_l7_tilt_08_rstilts_mu0p5_12_mu0.5_v20_w30_lt0_vs_lt1.mp4` | limit, 5.9 m, tilt margin min 2.01, tilt exp. 0.00 m, ρ min 3.39, ρ exp. 0.00 m | goal, 238.2 m, tilt margin min 1.45, tilt exp. 0.67 m, ρ min 3.38, ρ exp. 0.00 m | 51 s | 1.9 MB |
| `A_l7_tilt_09_rstilts_mu0p5_9_mu0.5_v10_w20_lt0_vs_lt1.mp4` | no_progress, 142.3 m, tilt margin min 1.34, tilt exp. 1.40 m, ρ min 2.33, ρ exp. 0.00 m | goal, 250.7 m, tilt margin min 1.02, tilt exp. 27.47 m, ρ min 3.27, ρ exp. 0.00 m | 97 s | 5.5 MB |
| `A_l7_tilt_10_rstilts_mu0p5_9_mu0.5_v20_w30_lt0_vs_lt1.mp4` | no_progress, 152.7 m, tilt margin min 1.11, tilt exp. 3.39 m, ρ min 3.38, ρ exp. 0.00 m | goal, 258.1 m, tilt margin min 1.01, tilt exp. 27.17 m, ρ min 2.19, ρ exp. 0.00 m | 63 s | 4.4 MB |

### D_small_rho

| File | Left | Right | Length | Size |
|---|---|---|---|---|
| `D_small_rho_01_show_stripe_0001_west_east_lam0_vs_lam1.mp4` | goal, 186.2 m, tilt margin min 1.31, tilt exp. 1.06 m, ρ min 1.45, ρ exp. 0.02 m | goal, 85.3 m, tilt margin min 1.54, tilt exp. 0.00 m, ρ min 1.26, ρ exp. 1.62 m | 89 s | 9.2 MB |
| `D_small_rho_02_show_stripe_0002_southwest_northeast_lam0_vs_lam1.mp4` | goal, 179.6 m, tilt margin min 1.60, tilt exp. 0.00 m, ρ min 1.88, ρ exp. 0.00 m | goal, 118.9 m, tilt margin min 1.63, tilt exp. 0.00 m, ρ min 1.26, ρ exp. 4.01 m | 75 s | 10.5 MB |
| `D_small_rho_03_show_ridge_0005_west_east_lam0_vs_lam1.mp4` | goal, 273.3 m, tilt margin min 1.53, tilt exp. 0.00 m, ρ min 1.53, ρ exp. 0.00 m | goal, 234.7 m, tilt margin min 1.34, tilt exp. 0.21 m, ρ min 1.31, ρ exp. 0.38 m | 108 s | 20.6 MB |
| `D_small_rho_04_ssw_terrain_0027_rsrhobandt_mu0p7_4_lam0_vs_lam1.mp4` | goal, 76.7 m, tilt margin min 1.85, tilt exp. 0.00 m, ρ min 1.78, ρ exp. 0.00 m | goal, 66.1 m, tilt margin min 1.61, tilt exp. 0.00 m, ρ min 1.60, ρ exp. 0.00 m | 36 s | 20.6 MB |
| `D_small_rho_05_show_ridge_0002_west_east_lam0_vs_lam1.mp4` | goal, 145.4 m, tilt margin min 1.84, tilt exp. 0.00 m, ρ min 1.47, ρ exp. 0.00 m | goal, 126.7 m, tilt margin min 1.70, tilt exp. 0.00 m, ρ min 1.32, ρ exp. 0.59 m | 60 s | 10.3 MB |
| `D_small_rho_06_show_ridge_0003_west_east_lam0_vs_lam1.mp4` | goal, 137.7 m, tilt margin min 1.54, tilt exp. 0.00 m, ρ min 1.53, ρ exp. 0.00 m | goal, 125.1 m, tilt margin min 1.56, tilt exp. 0.00 m, ρ min 1.28, ρ exp. 0.52 m | 57 s | 9.9 MB |

### B_e1_tilt

| File | Left | Right | Length | Size |
|---|---|---|---|---|
| `B_e1_tilt_01_rsbothh_mu0p5_10_mu0.5_v10_w20_lt0_vs_lt1.mp4` | limit, 25.9 m, tilt margin min 1.50, tilt exp. 0.00 m, ρ min 2.44, ρ exp. 0.00 m | goal, 278.0 m, tilt margin min 1.14, tilt exp. 1.73 m, ρ min 2.42, ρ exp. 0.00 m | 110 s | 7.0 MB |
| `B_e1_tilt_02_rsbothh_mu0p5_10_mu0.5_v10_w30_lt0_vs_lt1.mp4` | limit, 102.2 m, tilt margin min 1.51, tilt exp. 0.00 m, ρ min 2.29, ρ exp. 0.00 m | goal, 272.4 m, tilt margin min 1.11, tilt exp. 1.60 m, ρ min 2.26, ρ exp. 0.00 m | 106 s | 8.1 MB |
| `B_e1_tilt_03_rsbothh_mu0p5_14_mu0.5_v10_w30_lt0_vs_lt1.mp4` | limit, 54.5 m, tilt margin min 1.76, tilt exp. 0.00 m, ρ min 2.97, ρ exp. 0.00 m | goal, 223.0 m, tilt margin min 1.43, tilt exp. 0.09 m, ρ min 2.14, ρ exp. 0.00 m | 88 s | 7.2 MB |
| `B_e1_tilt_04_rsbothh_mu0p5_16_mu0.5_v10_w20_lt0_vs_lt1.mp4` | no_progress, 178.9 m, tilt margin min 1.53, tilt exp. 0.00 m, ρ min 2.44, ρ exp. 0.00 m | goal, 249.3 m, tilt margin min 1.20, tilt exp. 1.40 m, ρ min 1.50, ρ exp. 0.00 m | 101 s | 10.4 MB |
| `B_e1_tilt_05_rsbothh_mu0p5_18_mu0.5_v10_w30_lt0_vs_lt1.mp4` | limit, 97.9 m, tilt margin min 1.81, tilt exp. 0.00 m, ρ min 2.57, ρ exp. 0.00 m | goal, 268.7 m, tilt margin min 1.15, tilt exp. 0.89 m, ρ min 1.75, ρ exp. 0.00 m | 105 s | 7.4 MB |
| `B_e1_tilt_06_rsbothh_mu0p5_24_mu0.5_v10_w30_lt0_vs_lt1.mp4` | limit, 69.7 m, tilt margin min 1.96, tilt exp. 0.00 m, ρ min 3.07, ρ exp. 0.00 m | goal, 229.1 m, tilt margin min 1.44, tilt exp. 0.23 m, ρ min 2.38, ρ exp. 0.00 m | 91 s | 7.4 MB |

### E_e1_speed

| File | Left | Right | Length | Size |
|---|---|---|---|---|
| `E_e1_speed_01_rsbothh_mu0p5_16_mu0.7_v10_vs_v20.mp4` | goal, 230.2 m, tilt margin min 1.70, tilt exp. 0.00 m, ρ min 2.52, ρ exp. 0.00 m | flipped, 33.8 m, tilt margin min 1.59, tilt exp. 0.00 m, ρ min 0.58, ρ exp. 0.64 m | 95 s | 6.0 MB |
| `E_e1_speed_02_rsbothh_mu0p5_24_mu0.7_v10_vs_v20.mp4` | goal, 227.5 m, tilt margin min 1.68, tilt exp. 0.00 m, ρ min 1.50, ρ exp. 0.00 m | flipped, 108.2 m, tilt margin min 1.70, tilt exp. 0.00 m, ρ min 0.58, ρ exp. 0.89 m | 91 s | 7.7 MB |
| `E_e1_speed_03_rsbothh_mu0p5_14_mu0.5_v10_vs_v20.mp4` | goal, 223.5 m, tilt margin min 1.48, tilt exp. 0.02 m, ρ min 2.15, ρ exp. 0.00 m | stuck, 114.7 m, tilt margin min 1.41, tilt exp. 0.22 m, ρ min 2.01, ρ exp. 0.00 m | 88 s | 8.2 MB |

### C_rand_tilt

| File | Left | Right | Length | Size |
|---|---|---|---|---|
| `C_rand_tilt_01_l7_rand1_mu0.3_lt0_vs_lt1.mp4` | no_progress, 131.8 m, tilt margin min 1.46, tilt exp. 0.07 m, ρ min 1.94, ρ exp. 0.00 m | goal, 266.2 m, tilt margin min 1.22, tilt exp. 3.97 m, ρ min 3.36, ρ exp. 0.00 m | 104 s | 6.5 MB |
| `C_rand_tilt_02_e1_rand19_mu0.5_lt0_vs_lt1.mp4` | limit, 23.0 m, tilt margin min 2.34, tilt exp. 0.00 m, ρ min 2.90, ρ exp. 0.00 m | goal, 360.0 m, tilt margin min 1.39, tilt exp. 0.19 m, ρ min 2.07, ρ exp. 0.00 m | 137 s | 8.5 MB |
| `C_rand_tilt_03_e1_rand5_mu0.5_lt0_vs_lt1.mp4` | limit, 126.5 m, tilt margin min 2.06, tilt exp. 0.00 m, ρ min 2.65, ρ exp. 0.00 m | goal, 292.9 m, tilt margin min 1.42, tilt exp. 0.24 m, ρ min 1.89, ρ exp. 0.00 m | 112 s | 9.8 MB |
| `C_rand_tilt_04_e1_rand5_mu0.7_lt0_vs_lt1.mp4` | goal, 283.9 m, tilt margin min 1.60, tilt exp. 0.00 m, ρ min 2.08, ρ exp. 0.00 m | limit, 147.0 m, tilt margin min 1.41, tilt exp. 0.07 m, ρ min 1.95, ρ exp. 0.00 m | 109 s | 10.1 MB |
| `C_rand_tilt_05_e1_rand8_mu0.5_lt0_vs_lt1.mp4` | limit, 113.2 m, tilt margin min 1.56, tilt exp. 0.00 m, ρ min 1.98, ρ exp. 0.00 m | goal, 206.3 m, tilt margin min 1.17, tilt exp. 1.27 m, ρ min 1.98, ρ exp. 0.00 m | 81 s | 6.9 MB |

### H_budget

| File | Left | Right | Length | Size |
|---|---|---|---|---|
| `H_budget_01_rsbothh_mu0p5_10_exp5000_vs_exp10000.mp4` | limit, 177.7 m, tilt margin min 1.23, tilt exp. 0.86 m, ρ min 2.20, ρ exp. 0.00 m | goal, 278.1 m, tilt margin min 1.23, tilt exp. 1.03 m, ρ min 1.73, ρ exp. 0.00 m | 111 s | 9.6 MB |
| `H_budget_02_rand2_exp5000_vs_exp20000.mp4` | limit, 184.8 m, tilt margin min 2.06, tilt exp. 0.00 m, ρ min 1.88, ρ exp. 0.00 m | goal, 349.7 m, tilt margin min 1.34, tilt exp. 0.25 m, ρ min 1.88, ρ exp. 0.00 m | 133 s | 7.2 MB |

## Single videos

### A_l7_tilt

| File | Sweep | Note | Result | Check | Length | Size |
|---|---|---|---|---|---|---|
| `A_l7_tilt__l7f_hard3_mu0p3_lam0_tlam0_v20_w20.mp4` | final_l7_fixed | hard3_mu0.3_v20_w20 lt0 vs lt1 (left) | no_progress, 276.8 m, tilt margin min 1.39, tilt exp. 0.25 m, ρ min 1.80, ρ exp. 0.00 m | SAME | 87 s | 5.9 MB |
| `A_l7_tilt__l7f_hard3_mu0p3_lam0_tlam1_v20_w20.mp4` | final_l7_fixed | hard3_mu0.3_v20_w20 lt0 vs lt1 (right) | goal, 235.3 m, tilt margin min 1.28, tilt exp. 4.15 m, ρ min 2.19, ρ exp. 0.00 m | SAME | 63 s | 5.3 MB |
| `A_l7_tilt__l7f_hard3_mu0p7_lam1_tlam0_v20_w20.mp4` | final_l7_fixed | hard3_mu0.7_v20_w20 lt0 vs lt1 (left) | no_progress, 246.6 m, tilt margin min 2.62, tilt exp. 0.00 m, ρ min 3.39, ρ exp. 0.00 m | SAME | 83 s | 5.7 MB |
| `A_l7_tilt__l7f_hard3_mu0p7_lam1_tlam1_v20_w20.mp4` | final_l7_fixed | hard3_mu0.7_v20_w20 lt0 vs lt1 (right) | goal, 171.3 m, tilt margin min 1.32, tilt exp. 0.34 m, ρ min 2.15, ρ exp. 0.00 m | SAME | 42 s | 3.7 MB |
| `A_l7_tilt__l7f_rstilts_mu0p3_5_mu0p3_lam0_tlam0_v20_w20.mp4` | final_l7_fixed | rstilts_mu0p3_5_mu0.3_v20_w20 lt0 vs lt1 (left) | no_progress, 92.0 m, tilt margin min 1.50, tilt exp. 0.00 m, ρ min 3.39, ρ exp. 0.00 m | SAME | 55 s | 3.4 MB |
| `A_l7_tilt__l7f_rstilts_mu0p3_5_mu0p3_lam0_tlam1_v20_w20.mp4` | final_l7_fixed | rstilts_mu0p3_5_mu0.3_v20_w20 lt0 vs lt1 (right) | goal, 173.7 m, tilt margin min 1.06, tilt exp. 25.33 m, ρ min 3.00, ρ exp. 0.00 m | SAME | 39 s | 2.9 MB |
| `A_l7_tilt__l7f_rstilts_mu0p3_5_mu0p3_lam0_tlam0_v10_w20.mp4` | final_l7_fixed | rstilts_mu0p3_5_mu0.3_v10_w20 lt0 vs lt1 (left) | no_progress, 63.1 m, tilt margin min 1.73, tilt exp. 0.00 m, ρ min 2.80, ρ exp. 0.00 m | SAME | 53 s | 3.8 MB |
| `A_l7_tilt__l7f_rstilts_mu0p3_5_mu0p3_lam0_tlam1_v10_w20.mp4` | final_l7_fixed | rstilts_mu0p3_5_mu0.3_v10_w20 lt0 vs lt1 (right) | goal, 205.9 m, tilt margin min 1.21, tilt exp. 5.55 m, ρ min 2.78, ρ exp. 0.00 m | SAME | 84 s | 7.1 MB |
| `A_l7_tilt__l7f_rstilts_mu0p3_7_mu0p3_lam0_tlam0_v20_w30.mp4` | final_l7_fixed | rstilts_mu0p3_7_mu0.3_v20_w30 lt0 vs lt1 (left) | no_progress, 100.9 m, tilt margin min 1.53, tilt exp. 0.00 m, ρ min 2.46, ρ exp. 0.00 m | SAME | 53 s | 3.3 MB |
| `A_l7_tilt__l7f_rstilts_mu0p3_7_mu0p3_lam0_tlam1_v20_w30.mp4` | final_l7_fixed | rstilts_mu0p3_7_mu0.3_v20_w30 lt0 vs lt1 (right) | goal, 249.6 m, tilt margin min 1.04, tilt exp. 29.44 m, ρ min 2.14, ρ exp. 0.00 m | SAME | 66 s | 5.1 MB |
| `A_l7_tilt__l7f_rstilts_mu0p3_7_mu0p3_lam0_tlam0_v10_w20.mp4` | final_l7_fixed | rstilts_mu0p3_7_mu0.3_v10_w20 lt0 vs lt1 (left) | no_progress, 123.3 m, tilt margin min 1.69, tilt exp. 0.00 m, ρ min 3.27, ρ exp. 0.00 m | SAME | 75 s | 5.0 MB |
| `A_l7_tilt__l7f_rstilts_mu0p3_7_mu0p3_lam0_tlam1_v10_w20.mp4` | final_l7_fixed | rstilts_mu0p3_7_mu0.3_v10_w20 lt0 vs lt1 (right) | goal, 221.4 m, tilt margin min 1.01, tilt exp. 13.70 m, ρ min 2.61, ρ exp. 0.00 m | SAME | 88 s | 6.9 MB |
| `A_l7_tilt__l7f_rstilts_mu0p5_12_mu0p3_lam0_tlam0_v20_w30.mp4` | final_l7_fixed | rstilts_mu0p5_12_mu0.3_v20_w30 lt0 vs lt1 (left) | no_path, 0.0 m, tilt margin min 1.25, tilt exp. 0.00 m, ρ min 3.39, ρ exp. 0.00 m | SAME | 15 s | 0.5 MB |
| `A_l7_tilt__l7f_rstilts_mu0p5_12_mu0p3_lam0_tlam1_v20_w30.mp4` | final_l7_fixed | rstilts_mu0p5_12_mu0.3_v20_w30 lt0 vs lt1 (right) | goal, 429.5 m, tilt margin min 1.07, tilt exp. 11.68 m, ρ min 2.64, ρ exp. 0.00 m | SAME | 119 s | 11.9 MB |
| `A_l7_tilt__l7f_rstilts_mu0p5_12_mu0p5_lam0_tlam0_v20_w30.mp4` | final_l7_fixed | rstilts_mu0p5_12_mu0.5_v20_w30 lt0 vs lt1 (left) | limit, 5.9 m, tilt margin min 2.01, tilt exp. 0.00 m, ρ min 3.39, ρ exp. 0.00 m | SAME | 10 s | 0.5 MB |
| `A_l7_tilt__l7f_rstilts_mu0p5_12_mu0p5_lam0_tlam1_v20_w30.mp4` | final_l7_fixed | rstilts_mu0p5_12_mu0.5_v20_w30 lt0 vs lt1 (right) | goal, 238.2 m, tilt margin min 1.45, tilt exp. 0.67 m, ρ min 3.38, ρ exp. 0.00 m | SAME | 51 s | 3.9 MB |
| `A_l7_tilt__l7f_rstilts_mu0p5_9_mu0p5_lam0_tlam0_v10_w20.mp4` | final_l7_fixed | rstilts_mu0p5_9_mu0.5_v10_w20 lt0 vs lt1 (left) | no_progress, 142.3 m, tilt margin min 1.34, tilt exp. 1.40 m, ρ min 2.33, ρ exp. 0.00 m | SAME | 73 s | 5.6 MB |
| `A_l7_tilt__l7f_rstilts_mu0p5_9_mu0p5_lam0_tlam1_v10_w20.mp4` | final_l7_fixed | rstilts_mu0p5_9_mu0.5_v10_w20 lt0 vs lt1 (right) | goal, 250.7 m, tilt margin min 1.02, tilt exp. 27.47 m, ρ min 3.27, ρ exp. 0.00 m | SAME | 97 s | 7.5 MB |
| `A_l7_tilt__l7f_rstilts_mu0p5_9_mu0p5_lam0_tlam0_v20_w30.mp4` | final_l7_fixed | rstilts_mu0p5_9_mu0.5_v20_w30 lt0 vs lt1 (left) | no_progress, 152.7 m, tilt margin min 1.11, tilt exp. 3.39 m, ρ min 3.38, ρ exp. 0.00 m | SAME | 63 s | 5.0 MB |
| `A_l7_tilt__l7f_rstilts_mu0p5_9_mu0p5_lam0_tlam1_v20_w30.mp4` | final_l7_fixed | rstilts_mu0p5_9_mu0.5_v20_w30 lt0 vs lt1 (right) | goal, 258.1 m, tilt margin min 1.01, tilt exp. 27.17 m, ρ min 2.19, ρ exp. 0.00 m | SAME | 56 s | 5.0 MB |

### D_small_rho

| File | Sweep | Note | Result | Check | Length | Size |
|---|---|---|---|---|---|---|
| `D_small_rho__sml_show_stripe_0001_west_east_mu0p7_lam0.mp4` | final_small_lambda | show_stripe_0001_west_east lam0 vs lam1 (left) | goal, 186.2 m, tilt margin min 1.31, tilt exp. 1.06 m, ρ min 1.45, ρ exp. 0.02 m | SAME | 89 s | 11.3 MB |
| `D_small_rho__sml_show_stripe_0001_west_east_mu0p7_lam1.mp4` | final_small_lambda | show_stripe_0001_west_east lam0 vs lam1 (right) | goal, 85.3 m, tilt margin min 1.54, tilt exp. 0.00 m, ρ min 1.26, ρ exp. 1.62 m | SAME | 38 s | 6.4 MB |
| `D_small_rho__sml_show_stripe_0002_southwest_northeast_mu0p7_lam0.mp4` | final_small_lambda | show_stripe_0002_southwest_northeast lam0 vs lam1 (left) | goal, 179.6 m, tilt margin min 1.60, tilt exp. 0.00 m, ρ min 1.88, ρ exp. 0.00 m | SAME | 75 s | 11.2 MB |
| `D_small_rho__sml_show_stripe_0002_southwest_northeast_mu0p7_lam1.mp4` | final_small_lambda | show_stripe_0002_southwest_northeast lam0 vs lam1 (right) | goal, 118.9 m, tilt margin min 1.63, tilt exp. 0.00 m, ρ min 1.26, ρ exp. 4.01 m | SAME | 50 s | 9.6 MB |
| `D_small_rho__sml_show_ridge_0005_west_east_mu0p7_lam0.mp4` | final_small_lambda | show_ridge_0005_west_east lam0 vs lam1 (left) | goal, 273.3 m, tilt margin min 1.53, tilt exp. 0.00 m, ρ min 1.53, ρ exp. 0.00 m | SAME | 108 s | 21.3 MB |
| `D_small_rho__sml_show_ridge_0005_west_east_mu0p7_lam1.mp4` | final_small_lambda | show_ridge_0005_west_east lam0 vs lam1 (right) | goal, 234.7 m, tilt margin min 1.34, tilt exp. 0.21 m, ρ min 1.31, ρ exp. 0.38 m | SAME | 94 s | 21.4 MB |
| `D_small_rho__sml_ssw_terrain_0027_rsrhobandt_mu0p7_4_mu0p7_lam0.mp4` | final_small_lambda | ssw_terrain_0027_rsrhobandt_mu0p7_4 lam0 vs lam1 (left) | goal, 76.7 m, tilt margin min 1.85, tilt exp. 0.00 m, ρ min 1.78, ρ exp. 0.00 m | SAME | 36 s | 35.5 MB |
| `D_small_rho__sml_ssw_terrain_0027_rsrhobandt_mu0p7_4_mu0p7_lam1.mp4` | final_small_lambda | ssw_terrain_0027_rsrhobandt_mu0p7_4 lam0 vs lam1 (right) | goal, 66.1 m, tilt margin min 1.61, tilt exp. 0.00 m, ρ min 1.60, ρ exp. 0.00 m | SAME | 32 s | 31.3 MB |
| `D_small_rho__sml_show_ridge_0002_west_east_mu0p7_lam0.mp4` | final_small_lambda | show_ridge_0002_west_east lam0 vs lam1 (left) | goal, 145.4 m, tilt margin min 1.84, tilt exp. 0.00 m, ρ min 1.47, ρ exp. 0.00 m | SAME | 60 s | 10.6 MB |
| `D_small_rho__sml_show_ridge_0002_west_east_mu0p7_lam1.mp4` | final_small_lambda | show_ridge_0002_west_east lam0 vs lam1 (right) | goal, 126.7 m, tilt margin min 1.70, tilt exp. 0.00 m, ρ min 1.32, ρ exp. 0.59 m | SAME | 54 s | 10.4 MB |
| `D_small_rho__sml_show_ridge_0003_west_east_mu0p7_lam0.mp4` | final_small_lambda | show_ridge_0003_west_east lam0 vs lam1 (left) | goal, 137.7 m, tilt margin min 1.54, tilt exp. 0.00 m, ρ min 1.53, ρ exp. 0.00 m | SAME | 57 s | 9.9 MB |
| `D_small_rho__sml_show_ridge_0003_west_east_mu0p7_lam1.mp4` | final_small_lambda | show_ridge_0003_west_east lam0 vs lam1 (right) | goal, 125.1 m, tilt margin min 1.56, tilt exp. 0.00 m, ρ min 1.28, ρ exp. 0.52 m | SAME | 53 s | 10.0 MB |
| `D_small_rho__sml_show_stripe_0001_west_east_mu0p7_lam0p25.mp4` | final_small_lambda | lambda 0.25 | goal, 114.2 m, tilt margin min 1.82, tilt exp. 0.00 m, ρ min 1.39, ρ exp. 0.60 m | SAME | 49 s | 6.8 MB |
| `D_small_rho__sml_show_stripe_0002_southwest_northeast_mu0p7_lam0p25.mp4` | final_small_lambda | lambda 0.25 | goal, 169.8 m, tilt margin min 1.55, tilt exp. 0.00 m, ρ min 1.30, ρ exp. 1.59 m | SAME | 79 s | 15.1 MB |

### B_e1_tilt

| File | Sweep | Note | Result | Check | Length | Size |
|---|---|---|---|---|---|---|
| `B_e1_tilt__e1f_rsbothh_mu0p5_10_mu0p5_lam0_tlam0_v10_w20.mp4` | final_e1_fixed | rsbothh_mu0p5_10_mu0.5_v10_w20 lt0 vs lt1 (left) | limit, 25.9 m, tilt margin min 1.50, tilt exp. 0.00 m, ρ min 2.44, ρ exp. 0.00 m | SAME | 18 s | 2.1 MB |
| `B_e1_tilt__e1f_rsbothh_mu0p5_10_mu0p5_lam0_tlam1_v10_w20.mp4` | final_e1_fixed | rsbothh_mu0p5_10_mu0.5_v10_w20 lt0 vs lt1 (right) | goal, 278.0 m, tilt margin min 1.14, tilt exp. 1.73 m, ρ min 2.42, ρ exp. 0.00 m | SAME | 110 s | 12.9 MB |
| `B_e1_tilt__e1f_rsbothh_mu0p5_10_mu0p5_lam0_tlam0_v10_w30.mp4` | final_e1_fixed | rsbothh_mu0p5_10_mu0.5_v10_w30 lt0 vs lt1 (left) | limit, 102.2 m, tilt margin min 1.51, tilt exp. 0.00 m, ρ min 2.29, ρ exp. 0.00 m | SAME | 46 s | 5.6 MB |
| `B_e1_tilt__e1f_rsbothh_mu0p5_10_mu0p5_lam0_tlam1_v10_w30.mp4` | final_e1_fixed | rsbothh_mu0p5_10_mu0.5_v10_w30 lt0 vs lt1 (right) | goal, 272.4 m, tilt margin min 1.11, tilt exp. 1.60 m, ρ min 2.26, ρ exp. 0.00 m | SAME | 106 s | 12.5 MB |
| `B_e1_tilt__e1f_rsbothh_mu0p5_14_mu0p5_lam0p5_tlam0_v10_w30.mp4` | final_e1_fixed | rsbothh_mu0p5_14_mu0.5_v10_w30 lt0 vs lt1 (left) | limit, 54.5 m, tilt margin min 1.76, tilt exp. 0.00 m, ρ min 2.97, ρ exp. 0.00 m | SAME | 27 s | 4.0 MB |
| `B_e1_tilt__e1f_rsbothh_mu0p5_14_mu0p5_lam0p5_tlam1_v10_w30.mp4` | final_e1_fixed | rsbothh_mu0p5_14_mu0.5_v10_w30 lt0 vs lt1 (right) | goal, 223.0 m, tilt margin min 1.43, tilt exp. 0.09 m, ρ min 2.14, ρ exp. 0.00 m | SAME | 88 s | 12.2 MB |
| `B_e1_tilt__e1f_rsbothh_mu0p5_16_mu0p5_lam1_tlam0_v10_w20.mp4` | final_e1_fixed | rsbothh_mu0p5_16_mu0.5_v10_w20 lt0 vs lt1 (left) | no_progress, 178.9 m, tilt margin min 1.53, tilt exp. 0.00 m, ρ min 2.44, ρ exp. 0.00 m | SAME | 94 s | 11.1 MB |
| `B_e1_tilt__e1f_rsbothh_mu0p5_16_mu0p5_lam1_tlam1_v10_w20.mp4` | final_e1_fixed | rsbothh_mu0p5_16_mu0.5_v10_w20 lt0 vs lt1 (right) | goal, 249.3 m, tilt margin min 1.20, tilt exp. 1.40 m, ρ min 1.50, ρ exp. 0.00 m | SAME | 101 s | 12.4 MB |
| `B_e1_tilt__e1f_rsbothh_mu0p5_18_mu0p5_lam0_tlam0_v10_w30.mp4` | final_e1_fixed | rsbothh_mu0p5_18_mu0.5_v10_w30 lt0 vs lt1 (left) | limit, 97.9 m, tilt margin min 1.81, tilt exp. 0.00 m, ρ min 2.57, ρ exp. 0.00 m | SAME | 43 s | 4.7 MB |
| `B_e1_tilt__e1f_rsbothh_mu0p5_18_mu0p5_lam0_tlam1_v10_w30.mp4` | final_e1_fixed | rsbothh_mu0p5_18_mu0.5_v10_w30 lt0 vs lt1 (right) | goal, 268.7 m, tilt margin min 1.15, tilt exp. 0.89 m, ρ min 1.75, ρ exp. 0.00 m | SAME | 105 s | 11.8 MB |
| `B_e1_tilt__e1f_rsbothh_mu0p5_24_mu0p5_lam0p5_tlam0_v10_w30.mp4` | final_e1_fixed | rsbothh_mu0p5_24_mu0.5_v10_w30 lt0 vs lt1 (left) | limit, 69.7 m, tilt margin min 1.96, tilt exp. 0.00 m, ρ min 3.07, ρ exp. 0.00 m | SAME | 33 s | 4.8 MB |
| `B_e1_tilt__e1f_rsbothh_mu0p5_24_mu0p5_lam0p5_tlam1_v10_w30.mp4` | final_e1_fixed | rsbothh_mu0p5_24_mu0.5_v10_w30 lt0 vs lt1 (right) | goal, 229.1 m, tilt margin min 1.44, tilt exp. 0.23 m, ρ min 2.38, ρ exp. 0.00 m | SAME | 91 s | 12.6 MB |

### E_e1_speed

| File | Sweep | Note | Result | Check | Length | Size |
|---|---|---|---|---|---|---|
| `E_e1_speed__e1f_rsbothh_mu0p5_16_mu0p7_lam1_tlam0p5_v10_w20.mp4` | final_e1_fixed | rsbothh_mu0p5_16_mu0.7 v10 vs v20 (left) | goal, 230.2 m, tilt margin min 1.70, tilt exp. 0.00 m, ρ min 2.52, ρ exp. 0.00 m | SAME | 95 s | 11.1 MB |
| `E_e1_speed__e1f_rsbothh_mu0p5_16_mu0p7_lam1_tlam0p5_v20_w20.mp4` | final_e1_fixed | rsbothh_mu0p5_16_mu0.7 v10 vs v20 (right) | flipped, 33.8 m, tilt margin min 1.59, tilt exp. 0.00 m, ρ min 0.58, ρ exp. 0.64 m | SAME | 16 s | 2.2 MB |
| `E_e1_speed__e1f_rsbothh_mu0p5_24_mu0p7_lam1_tlam0p5_v10_w20.mp4` | final_e1_fixed | rsbothh_mu0p5_24_mu0.7 v10 vs v20 (left) | goal, 227.5 m, tilt margin min 1.68, tilt exp. 0.00 m, ρ min 1.50, ρ exp. 0.00 m | SAME | 91 s | 12.3 MB |
| `E_e1_speed__e1f_rsbothh_mu0p5_24_mu0p7_lam1_tlam0p5_v20_w20.mp4` | final_e1_fixed | rsbothh_mu0p5_24_mu0.7 v10 vs v20 (right) | flipped, 108.2 m, tilt margin min 1.70, tilt exp. 0.00 m, ρ min 0.58, ρ exp. 0.89 m | SAME | 35 s | 5.4 MB |
| `E_e1_speed__e1f_rsbothh_mu0p5_14_mu0p5_lam1_tlam0p5_v10_w30.mp4` | final_e1_fixed | rsbothh_mu0p5_14_mu0.5 v10 vs v20 (left) | goal, 223.5 m, tilt margin min 1.48, tilt exp. 0.02 m, ρ min 2.15, ρ exp. 0.00 m | SAME | 88 s | 12.3 MB |
| `E_e1_speed__e1f_rsbothh_mu0p5_14_mu0p5_lam1_tlam0p5_v20_w30.mp4` | final_e1_fixed | rsbothh_mu0p5_14_mu0.5 v10 vs v20 (right) | stuck, 114.7 m, tilt margin min 1.41, tilt exp. 0.22 m, ρ min 2.01, ρ exp. 0.00 m | SAME | 51 s | 6.5 MB |
| `E_e1_speed__e1sp_rsbothh_mu0p5_14_mu0p5_v15_w30.mp4` | final_e1_speed | flipped at 15 km/h | flipped, 98.0 m, tilt margin min 1.05, tilt exp. 1.56 m, ρ min 1.72, ρ exp. 0.00 m | SAME | 36 s | 6.2 MB |
| `E_e1_speed__e1sp_rsbothh_mu0p5_14_mu0p7_v15_w20.mp4` | final_e1_speed | flipped at 15 km/h | flipped, 89.0 m, tilt margin min 1.82, tilt exp. 0.00 m, ρ min 1.43, ρ exp. 0.01 m | SAME | 30 s | 4.8 MB |

### C_rand_tilt

| File | Sweep | Note | Result | Check | Length | Size |
|---|---|---|---|---|---|---|
| `C_rand_tilt__l7tr_rand1_mu0p3_tlam0.mp4` | final_l7_tilt_rand | l7_rand1_mu0.3 lt0 vs lt1 (left) | no_progress, 131.8 m, tilt margin min 1.46, tilt exp. 0.07 m, ρ min 1.94, ρ exp. 0.00 m | SAME | 74 s | 7.7 MB |
| `C_rand_tilt__l7tr_rand1_mu0p3_tlam1.mp4` | final_l7_tilt_rand | l7_rand1_mu0.3 lt0 vs lt1 (right) | goal, 266.2 m, tilt margin min 1.22, tilt exp. 3.97 m, ρ min 3.36, ρ exp. 0.00 m | SAME | 104 s | 8.2 MB |
| `C_rand_tilt__e1tr_rand19_mu0p5_tlam0.mp4` | final_e1_tilt_rand | e1_rand19_mu0.5 lt0 vs lt1 (left) | limit, 23.0 m, tilt margin min 2.34, tilt exp. 0.00 m, ρ min 2.90, ρ exp. 0.00 m | SAME | 16 s | 1.8 MB |
| `C_rand_tilt__e1tr_rand19_mu0p5_tlam1.mp4` | final_e1_tilt_rand | e1_rand19_mu0.5 lt0 vs lt1 (right) | goal, 360.0 m, tilt margin min 1.39, tilt exp. 0.19 m, ρ min 2.07, ρ exp. 0.00 m | SAME | 137 s | 17.3 MB |
| `C_rand_tilt__e1tr_rand5_mu0p5_tlam0.mp4` | final_e1_tilt_rand | e1_rand5_mu0.5 lt0 vs lt1 (left) | limit, 126.5 m, tilt margin min 2.06, tilt exp. 0.00 m, ρ min 2.65, ρ exp. 0.00 m | SAME | 54 s | 7.2 MB |
| `C_rand_tilt__e1tr_rand5_mu0p5_tlam1.mp4` | final_e1_tilt_rand | e1_rand5_mu0.5 lt0 vs lt1 (right) | goal, 292.9 m, tilt margin min 1.42, tilt exp. 0.24 m, ρ min 1.89, ρ exp. 0.00 m | SAME | 112 s | 16.4 MB |
| `C_rand_tilt__e1tr_rand5_mu0p7_tlam0.mp4` | final_e1_tilt_rand | e1_rand5_mu0.7 lt0 vs lt1 (left) | goal, 283.9 m, tilt margin min 1.60, tilt exp. 0.00 m, ρ min 2.08, ρ exp. 0.00 m | SAME | 109 s | 16.0 MB |
| `C_rand_tilt__e1tr_rand5_mu0p7_tlam1.mp4` | final_e1_tilt_rand | e1_rand5_mu0.7 lt0 vs lt1 (right) | limit, 147.0 m, tilt margin min 1.41, tilt exp. 0.07 m, ρ min 1.95, ρ exp. 0.00 m | SAME | 61 s | 8.9 MB |
| `C_rand_tilt__e1tr_rand8_mu0p5_tlam0.mp4` | final_e1_tilt_rand | e1_rand8_mu0.5 lt0 vs lt1 (left) | limit, 113.2 m, tilt margin min 1.56, tilt exp. 0.00 m, ρ min 1.98, ρ exp. 0.00 m | SAME | 49 s | 5.7 MB |
| `C_rand_tilt__e1tr_rand8_mu0p5_tlam1.mp4` | final_e1_tilt_rand | e1_rand8_mu0.5 lt0 vs lt1 (right) | goal, 206.3 m, tilt margin min 1.17, tilt exp. 1.27 m, ρ min 1.98, ρ exp. 0.00 m | SAME | 81 s | 11.2 MB |

### H_budget

| File | Sweep | Note | Result | Check | Length | Size |
|---|---|---|---|---|---|---|
| `H_budget__e1f_rsbothh_mu0p5_10_mu0p5_lam1_tlam1_v10_w30.mp4` | final_e1_fixed | rsbothh_mu0p5_10 exp5000 vs exp10000 (left) | limit, 177.7 m, tilt margin min 1.23, tilt exp. 0.86 m, ρ min 2.20, ρ exp. 0.00 m | SAME | 73 s | 8.7 MB |
| `H_budget__e1b_rsbothh_mu0p5_10_exp10000.mp4` | final_e1_budget | rsbothh_mu0p5_10 exp5000 vs exp10000 (right) | goal, 278.1 m, tilt margin min 1.23, tilt exp. 1.03 m, ρ min 1.73, ρ exp. 0.00 m | SAME | 111 s | 13.1 MB |
| `H_budget__e1tr_rand2_mu0p5_tlam1.mp4` | final_e1_tilt_rand | rand2 exp5000 vs exp20000 (left) | limit, 184.8 m, tilt margin min 2.06, tilt exp. 0.00 m, ρ min 1.88, ρ exp. 0.00 m | SAME | 75 s | 6.3 MB |
| `H_budget__e1b_rand2_exp20000.mp4` | final_e1_budget | rand2 exp5000 vs exp20000 (right) | goal, 349.7 m, tilt margin min 1.34, tilt exp. 0.25 m, ρ min 1.88, ρ exp. 0.00 m | SAME | 133 s | 11.5 MB |

### F_fail

| File | Sweep | Note | Result | Check | Length | Size |
|---|---|---|---|---|---|---|
| `F_fail__e1f_rsbothh_mu0p5_10_mu0p3_lam1_tlam1_v10_w20.mp4` | final_e1_fixed | mu 0.3, no_progress | no_progress, 167.9 m, tilt margin min 1.38, tilt exp. 0.12 m, ρ min 2.27, ρ exp. 0.00 m | SAME | 90 s | 10.9 MB |
| `F_fail__e1f_rsbothh_mu0p5_10_mu0p3_lam1_tlam1_v10_w30.mp4` | final_e1_fixed | mu 0.3, limit | limit, 95.5 m, tilt margin min 1.41, tilt exp. 0.10 m, ρ min 2.28, ρ exp. 0.00 m | SAME | 44 s | 5.3 MB |
| `F_fail__e1f_rsbothh_mu0p5_14_mu0p5_lam1_tlam1_v20_w20.mp4` | final_e1_fixed | stuck | stuck, 96.4 m, tilt margin min 1.16, tilt exp. 2.09 m, ρ min 1.01, ρ exp. 0.17 m | SAME | 44 s | 6.3 MB |
| `F_fail__e1tr_rand7_mu0p5_tlam1.mp4` | final_e1_tilt_rand | search limit on a random route | limit, 166.3 m, tilt margin min 1.50, tilt exp. 0.00 m, ρ min 2.33, ρ exp. 0.00 m | SAME | 68 s | 9.3 MB |
| `F_fail__l7r_rand10_mu0p3_lam0_tlam1_v20_w30.mp4` | final_l7_random | goal, slide/roll 1.05 m | goal, 262.7 m, tilt margin min 0.93, tilt exp. 11.20 m, ρ min 1.98, ρ exp. 0.00 m, slide/roll 1.05 m | SAME | 65 s | 5.2 MB |
| `F_fail__l7r_rand3_mu0p3_lam1_tlam1_v20_w20.mp4` | final_l7_random | no_progress, slide/roll 3.22 m | no_progress, 416.8 m, tilt margin min 0.83, tilt exp. 8.66 m, ρ min 2.15, ρ exp. 0.00 m, slide/roll 3.22 m | SAME | 107 s | 8.9 MB |
| `F_fail__l7r_rand6_mu0p5_lam1_tlam0_v20_w20.mp4` | final_l7_random | flipped, slide/roll 0.81 m | flipped, 108.8 m, tilt margin min 0.98, tilt exp. 2.00 m, ρ min 0.93, ρ exp. 0.64 m, slide/roll 0.81 m | SAME | 27 s | 3.3 MB |
| `F_fail__l7f_rstilts_mu0p5_12_mu0p3_lam0_tlam0_v10_w20.mp4` | final_l7_fixed | no_path | no_path, 0.0 m, tilt margin min 1.25, tilt exp. 0.00 m, ρ min 3.39, ρ exp. 0.00 m | SAME | 16 s | 0.3 MB |

### G_good

| File | Sweep | Note | Result | Check | Length | Size |
|---|---|---|---|---|---|---|
| `G_good__l7tr_rand15_mu0p3_tlam1.mp4` | final_l7_tilt_rand | mu 0.3, uses the tilt margin on a random route | goal, 191.2 m, tilt margin min 1.30, tilt exp. 3.56 m, ρ min 2.14, ρ exp. 0.00 m | SAME | 76 s | 6.1 MB |
| `G_good__l7r_rand3_mu0p5_lam0_tlam1_v20_w30.mp4` | final_l7_random | 20 km/h, long route | goal, 413.6 m, tilt margin min 1.26, tilt exp. 1.18 m, ρ min 2.56, ρ exp. 0.00 m | SAME | 86 s | 7.3 MB |
| `G_good__l7r_rand4_mu0p3_lam1_tlam1_v20_w30.mp4` | final_l7_random | 20 km/h, long route | goal, 375.2 m, tilt margin min 1.16, tilt exp. 3.79 m, ρ min 2.11, ρ exp. 0.00 m | SAME | 87 s | 7.0 MB |
| `G_good__e1tr_rand1_mu0p5_tlam1.mp4` | final_e1_tilt_rand | env1km random route, goal | goal, 431.6 m, tilt margin min 1.39, tilt exp. 0.11 m, ρ min 2.08, ρ exp. 0.00 m | SAME | 163 s | 22.0 MB |
| `G_good__e1tr_rand13_mu0p5_tlam1.mp4` | final_e1_tilt_rand | env1km random route, goal | goal, 404.6 m, tilt margin min 1.27, tilt exp. 0.33 m, ρ min 1.95, ρ exp. 0.00 m | SAME | 154 s | 21.5 MB |
| `G_good__e1tr_rand18_mu0p5_tlam1.mp4` | final_e1_tilt_rand | env1km random route, goal | goal, 384.0 m, tilt margin min 1.26, tilt exp. 0.44 m, ρ min 2.19, ρ exp. 0.00 m | SAME | 146 s | 14.5 MB |

