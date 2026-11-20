# Vehicle tilt in the planner: implementation plan

Status: 2026-11-19. The user confirmed the decisions on 2026-11-19, with a change to D4 (Section 3). Steps 1 to 5 and the `tilt` colors of step 7 are implemented ([planner.md](planner.md), "Tilt check"; [tasks.md](tasks.md), task 8). The theory is in the preliminary plan "Vehicle tilt in the Gazebo planner" (2026-11-19, here called "the brief"). This file tells where and how to put the brief into this repository, in which order, and how to test each step.

## 1. Summary

1. **Tilt layer.** Before the runs, for each map, fit a plane to the base heights within a disk of 1.0 m around each cell. Keep the slope z_x, z_y as two float32 layers in a memory-mapped cache, the same way as the PRMM cache.
2. **Tilt margin.** Add a vectorized function that gives the margin m, and the limit that sets it (slide, side tip, tip back, tip forward), at many poses at once. Use the closed form of Section 5.
3. **Planner.** Do the check in the loop's cost field (`LoopCostField`), not in `ssp`. Each primitive gets a precomputed table of poses, with the position of the center of gravity (CG), the facing direction, the signed curvature and the gear. An edge is not valid if m is below the lethal threshold at a pose. Between the thresholds, a risk term adds cost. When tilt is on, the tilt check replaces the flat dynamic check (models 2 and 3).
4. **Metrics and validation.** Add tilt metrics to `analyze.py`. Compare the roll and pitch that the layer predicts with the roll and pitch that Gazebo measures. Do a tilt-table test in Gazebo to measure the real slide and tip angles of the box vehicle.
5. **Experiments.** First an A/B test with the scripted runner on the 50 routes of Level7 and env1km. Then a Gazebo sweep with tilt off and on at μ 0.3, 0.5 and 0.7. Then recordings with the terrain colored by the tilt margin.

`vendor/` does not change. Thus `docs/vendored-code.md` does not change.

## 2. Facts that the plan uses (measured on 2026-11-19)

### 2.1 Heights

`heightmap_base.npy` (the terrain without rocks) is on the PRMM grid for each map that the loop uses:

| Map | Base heights | Grid |
|---|---|---|
| `terrain_0100` | `vendor/terrain/terrain_0100/heightmap_base.npy` | 1000 × 1000 |
| Level7 | `maps/level7/terrain/level7_full/heightmap_base.npy` | 9691 × 9691 |
| env1km | `maps/env1km/terrain/env1km_full/heightmap_base.npy` | 10238 × 10238 |

### 2.2 Slopes

An estimate of the slope at vehicle scale: the mean gradient over 2 m × 2 m, on a grid of 0.2 m. Each value is the percentage of cells whose slope is above the angle in the column.

| Cells | > 11.3° | > 16.7° | > 18.4° | > 25° |
|---|---|---|---|---|
| Level7, near the routes, ρ ≥ 1.5 | 10.1 % | 4.7 % | 3.4 % | 1.2 % |
| Level7, near the routes, 0.9 ≤ ρ < 1.5 | 2.6 % | 0.07 % | 0.03 % | 0 % |
| Level7, whole map, ρ ≥ 1.5 | 25.4 % | 15.6 % | 13.1 % | 5.5 % |
| env1km, whole map, ρ ≥ 1.5 | 17.4 % | 6.9 % | 5.1 % | 1.4 % |
| `terrain_0100`, all cells | 0.03 % | 0 % | 0 % | 0 % |

The angles are the static limits at rest. With slide only, m_slide = μ / tan σ:

- 11.3°: m = 1.5 at μ 0.3.
- 16.7°: m = 1 at μ 0.3.
- 18.4°: m = 1.5 at μ 0.5.
- 25°: m = 1.5 at μ 0.7.

Thus:

- Much of the ground that ρ allows is too steep for the vehicle at μ 0.3. Tilt changes the planner on Level7 and env1km, mainly at low μ. This is different from λ, which had no effect on Level7.
- The PRMM already has a mask for slopes above 30°. The tilt layer adds what depends on μ, the speed and the curvature.
- On `terrain_0100` (at most about 10°), tilt changes almost nothing. It is a good regression map.

### 2.3 The Gazebo box vehicle

These values come from the URDF that the loop spawns (`mrzr_box.urdf.xacro`, all links with mass, at rest):

| Value | Gazebo box vehicle | `ssp` `vehicle.toml` (placeholders) |
|---|---|---|
| Mass | 1242 kg | 2049.5 kg |
| CG height h | 0.614 m | 0.7 m |
| CG to the rear axle a_2 | 0.935 m | 1.092 m |
| CG to the front axle a_1 | 1.107 m | 0.949 m |
| Track s | 1.2 m | 1.2 m |

The springs have a preload, so the body is at q = 0 at rest, and h does not decrease at rest.

The static limits of the Gazebo box vehicle at m = 1:

| Limit | Angle |
|---|---|
| Slide | atan μ: 35.0° at μ 0.7, 26.6° at μ 0.5, 16.7° at μ 0.3 |
| Side tip | 44.3° |
| Tip back | 56.7° |
| Tip forward | 61.0° |

At μ ≤ 0.7, the vehicle slides before it tips at rest. Thus a tilt-table test in Gazebo can show side tip only at a high μ (Section 9.1).

### 2.4 Code

- `ssp`'s `CostField.evaluate` (`vendor/basic-simulation-planner/ssp/costfield.py`) checks each cell that a primitive crosses. It uses `|κ|` without a sign, and the heading of travel (`BinBatch.theta`). The dynamic check is `v²|κ| > min(μ g, a_y^T)`.
- `LoopCostField.evaluate` (`planner_core.py`) adds the footprint check after `ssp`'s check. The search, the dead-end check (`escape_cf = self.full`) and the scripted runner all use `LoopCostField`. Thus a check in `LoopCostField` applies everywhere.
- Reverse: `search.successors` calls `cf.evaluate(i, j, batch)` with no gear flag. The gear is known only through the batch: `motion.rev_bins` versus `motion.bins`. `footprint.attach` already gives the reverse primitives their own batches.
- `trapped` sets are kept for each check speed (`LoopPlanner.trapped[v]`). A check that depends on the speed is safe with them.
- `ssp_config._set` refuses keys of a section that does not exist. Thus `load_config` must add the `tilt` section before it applies the overrides.
- The run monitor already logs `roll`, `pitch`, `vy` and `wz` (`run_monitor.COLUMNS`).
- `LocalMap.msg` has no tilt fields. With the default `send_layers:=false`, the planner reads the layers from its own memory map (`MapSource.fill`), so the message needs the new fields only for `send_layers:=true`.

## 3. Decisions (recommendations, for the user to confirm)

| # | Question | Recommendation | Reason |
|---|---|---|---|
| D1 | Plane fit: a disk with R_fit = 1.0 m, or the four-point plane for each heading (Change 1)? | Disk, R_fit = 1.0 m | 2 layers in place of 16 pairs. No heading channels. The brief says the two give nearly the same pitch and roll on the base terrain. |
| D2 | Where along the vehicle is m evaluated? | At the CG: a_2 ahead of the rear axle, in the direction the vehicle faces | The plane fit is at vehicle scale. The rear axle is 0.94 m from the CG. |
| D3 | Vehicle values | Those of the Gazebo box vehicle (Section 2.3), in a new `tilt` section. `vehicle.toml` does not change. | Brief Section 7. Model 1b and the runs with tilt off stay the same as in the earlier sweeps. |
| D4 | Tilt and the dynamic check | **Decision of the user: both checks stay on, with one set of vehicle values, the values that are nearest to the MRZR.** The loop uses the values of the Gazebo box vehicle for all checks ([configuration.md](configuration.md), "Vehicle values"). | The recommendation was that the tilt check replaces the dynamic check. The user did not agree: the two checks do not exclude each other. |
| D5 | Lethal threshold and cost | The rule that the code uses for ρ (`costfield.py`): lethal below m_lethal = m_safe − λ_tilt (m_safe − m_min). The cost of each pose is ds · w · r(m), with w = `costfield.risk_weight` and r(m) = clamp((m_safe − m) / (m_safe − m_min), 0, 1). | The brief says "the same rule as for ρ", but its text differs from the code. In the brief, any λ_tilt > 0 moves the threshold to m_min, and λ_tilt is the cost weight. In the code for ρ, λ moves the threshold step by step, and `risk_weight` is the cost weight. With the rule of the code, λ_tilt and λ have the same meaning in the sweeps. Note: with λ_tilt = 0 and m_safe = 1.5, the turns on flat ground are stricter than the dynamic check of today (a_y ≤ limit / 1.5). With m_min = m_safe = 1.0, flat ground gives the dynamic check exactly. This is the regression test (Section 9.3). |
| D6 | Defaults | m_min 1.0, m_safe 1.5, λ_tilt 0.5, R_fit 1.0 m, `tilt.enabled` false | Brief 6.3. Off by default, so all current runs do not change. |
| D7 | Crest term (brief 5.4) | Later (step 8), not in the first version | It needs three more layers, and the first version shows the effect without it. |
| D8 | Heuristic | Block the cells where the vehicle slides at rest at every heading: μ / tan σ < lethal threshold. Ignore the other tilt limits in h_2D. | At rest, m_slide does not depend on the heading, so this keeps h_2D a lower bound. The tip limits and the speed depend on the heading. |
| D9 | Detailed vehicle (`mrzr_d4`) | Not in the first version. A second set of values, the same way as `footprint.body(vehicle)`. | The sweeps use the box vehicle. |

## 4. Step 1: the tilt layer

New module `src/lattice_loop/lattice_loop/tilt.py`. It has no ROS.

- `fit_slopes(z, cell_m, r_fit)`: the least-squares plane over the disk around each cell. The disk is symmetric, so the plane fit splits into two correlations:
  - z_x = Σ w x z / Σ w x²
  - z_y = Σ w y z / Σ w y²
  - w = 1 in the disk.

  Use FFT correlation (`scipy.signal.fftconvolve`) on bands of rows with a halo of R_fit, because the 1 km maps do not fit in memory as float64. At the edge of the map, use the cells that exist in the disk (a correlation of the mask gives Σ w x²).
- Cache: `cache/tilt/<dataset>_r<R_fit>/` with `zx.npy`, `zy.npy` (float32) and `stamp.json` (source file, size, mtime, R_fit, version). Use a file lock, the same way as `maps._mapped_layers`. Git already ignores `/cache/`. Size: 2 × 4 bytes for each cell, which is 750 MB for Level7 and 840 MB for env1km.
- `MappedTilt(dataset, r_fit)` gives `zx`, `zy` memory-mapped. `load_tilt(cfg)` takes the dataset from the scenario. It finds the base heights with `maps._data_dir("terrain", dataset)`, and the shape must equal the PRMM shape. For crops like `level7_c400`, use the same lookup as `terrain_grid`.
- CLI: `python3 -m lattice_loop.tilt DATASET [--r-fit 1.0]` writes the cache and prints the time and the slope percentiles. The first run also builds the cache, the same way as the PRMM cache.

Tests (`test/test_tilt.py`):

- A plane z = a x + b y gives z_x = a, z_y = b exactly, also at the edges.
- The frame: a ramp along +x (columns) gives z_x > 0, and a ramp along +y (rows) gives z_y > 0. The row of the heights grows along +y, as the PRMM (`env1km` `INFO.md` Section 3).
- The banded result equals the result in one piece.

## 5. Step 2: the margin

In `tilt.py`, with `p = z_x`, `q = z_y`, and `c, s = cos, sin` of the yaw that the vehicle faces:

```
N   = sqrt(1 + p² + q²)          e_n,z = 1 / N
s_f = p c + q s                  D = sqrt(1 + s_f²)
e_x,z = s_f / D                  e_y,z = (q c - p s) / (N D)
a_y = dir · v² · κ               dir = +1 forward, -1 reverse; κ signed, left > 0
f_x = g e_x,z                    (a_x = 0)
f_y = a_y + g e_y,z
f_n = g / N                      (+ v² κ_v with the crest term, step 8)
m_slide = μ f_n / hypot(f_x, f_y)
m_side  = s f_n / (2 h |f_y|)
m_back  = a_2 f_n / (h f_x)      if f_x > 0
m_fwd   = a_1 f_n / (h |f_x|)    if f_x < 0
m = min(...); m = 0 if f_n ≤ 0; a zero demand gives inf
```

`margin(zx, zy, mu, cos_yaw, sin_yaw, a_y, veh) -> (m, which)`, all NumPy arrays, float32. `which` (0 to 3) is for the metrics and the cost inspector.

Reverse: the vehicle faces the travel heading + π, and `dir = −1`. The curvature is the change of the facing yaw for each metre of travel. It is the same as the change of the travel heading, so κ keeps the sign of the primitive. Then `a_y = −v² κ`, the same as the brief's `v_x |v_x| κ` with `v_x = −v`.

Tests:

- Flat ground: m = min(μ g, (s / 2h) g) / |a_y|, the same as `ssp.vehicle.lateral_accel_limit`.
- At rest with the values of `vehicle.toml`: m = 1 at 35.0° (slide, μ 0.7), 40.6°, 57.3° and 53.6°. These are the angles of slide 5 of the deck.
- At rest with the Gazebo box vehicle: 44.3°, 56.7° and 61.0°.
- Left side up and a left turn: the two terms add (the brief, Section 5.2). Right side up and a left turn: they subtract.
- Forward and reverse on the same line: the same |f_y|, and f_x changes sign.
- With the facing yaw, the pitch θ = asin(e_x,z) and the roll φ = asin(e_y,z / cos θ) agree with the roll and pitch of a Gazebo pose on a known ramp (step 6).

## 6. Step 3: configuration

- `maps.py`: `TILT_DEFAULTS` with:
  - `enabled` false, `m_min` 1.0, `m_safe` 1.5, `risk_lambda` 0.5, `r_fit_m` 1.0, `crest` false.
  - Vehicle values: `cg_height_m` 0.614, `track_m` 1.2, `cg_to_rear_axle_m` 0.935, `cg_to_front_axle_m` 1.107.
  - `start_exempt_m` 0.5.

  `load_config` adds `cfg["tilt"] = dict(TILT_DEFAULTS)` before the overrides. Thus `--ssp '{"tilt.enabled": true}'`, `ssp_overrides:=...` and the sweep grid keys `tilt.enabled` and `tilt.risk_lambda` work with no new plumbing.
- If `tilt.enabled`, `load_config` divides `lattice.design_mu` by m_safe, so that the lattice has turns with no tilt risk on flat ground (by m_lethal at first; [planner.md](planner.md), "Tilt check", tells why this changed). The dynamic check stays as it is (D4, as decided).
- `sweep.py` `SHORT`: `tilt.enabled` → `tilt`, `tilt.risk_lambda` → `tlam`. Run names then look like `desktop_hard3_mu0p3_..._tilt1_tlam0p5`.
- Docs: `configuration.md` (the keys, the defaults, and the rule of D4), `planner.md` (the check, the cost, and the start exemption).

## 7. Step 4: the planner

### 7.1 Tilt tables on the primitives

New `tilt.attach(motion, veh, step_m)`. It works the same way as `footprint.attach`:

- It gives the reverse primitives their own batches if they share them (the same code as `footprint.attach`).
- For each batch and each primitive, it takes the poses every `check_step` along the primitive (`footprint._poses`). For each pose it computes:
  - the facing yaw: θ, or θ + π in reverse;
  - the cell of the CG, a_2 ahead along the facing yaw, as offsets from the start node;
  - cos and sin of the facing yaw;
  - the signed κ: |κ| of the polyline, with + for a left arc, − for a right arc, and 0 on straight parts;
  - ds, the length of travel that the pose stands for.
- It stores the table in `b.extra["tilt"]` with `starts` for `reduceat`.

### 7.2 The check and the cost in `LoopCostField.evaluate`

After `ssp`'s check and the footprint check:

1. Read z_x and z_y at the CG cells, and μ at the same cells. Cells off the crop are already invalid, through ssp's check of the rear-axle cells and the outline check of the footprint. A CG cell off the crop makes the edge invalid.
2. a_y = dir · v2 · κ. v2 is the cost field's current `v2`, so the speed rule (20, 15, 10, 5 km/h) and `set_speed` apply with no new code.
3. m = margin(...). `tilt_bad = reduceat(m < m_lethal)`, with m_lethal = m_safe − λ_tilt (m_safe − m_min) (D5). `valid &= ~tilt_bad`.
4. cost += w · reduceat(ds · r(m)), with w = `costfield.risk_weight` and r(m) = clamp((m_safe − m) / (m_safe − m_min), 0, 1). The cost of a cell is then ds (1 + w φ(ρ) + w r(m)): ρ and tilt are on one scale. With λ_tilt = 0, r(m) is 0 on all valid edges, the same as φ for ρ. The search then multiplies the cost by the turn and reverse penalties, as for ρ.
5. Evaluate only the primitives that are still valid (`valid.any()`), the same way as the footprint check.

`CropCostField`: add `zx` and `zy` views of the crop, through `MapSource.fill`, with the same origin as ρ. `LoopPlanner.__init__` loads `MappedTilt` if `tilt.enabled`, calls `tilt.attach`, and gives the full field the whole-map layers (for the dead-end check).

### 7.3 Start exemption

If the vehicle is already on a pose with m below the lethal threshold, for example after a tracking error on a slope, every edge out of the start fails, and the result is `no_path`. Thus `_start_exempt` also marks the CG cells within `tilt.start_exempt_m` (0.5 m) of the start CG. The tilt check skips them. `TickResult` gets `tilt_exempt` (a count), and the run monitor gets a column `tilt_exempt`, the same way as `start_exempt_cells`.

### 7.4 Heuristic (D8)

`heuristic.coarse_cost_to_go`: if tilt is on, a cell is also blocked when μ / tan σ < tilt lethal threshold, with tan σ = hypot(z_x, z_y). Read the layers in bands, as for ρ. Do not change the multiplier: the tilt cost is ≥ 0, so h_2D stays a lower bound.

### 7.5 Cost inspector

`edge_detail`, if it is used: add m, `which`, pitch and roll for each pose. This is optional.

### 7.6 Tests

- `test_crops_routes.py`: with tilt on, the crop field and the full field give the same `valid` and `cost` for edges inside the crop.
- On a flat map with m_min = m_safe = 1.0, the tilt check on gives the same `valid` for every batch, at 5, 10, 20 and 30 km/h and μ 0.3, 0.5 and 0.7, as `dynamic_check` on with the same h and s (D5). This is the regression test.
- On a synthetic cross slope of 20° at μ 0.5: forward along the contour is lethal at λ_tilt = 0 (m_slide = 0.5 / tan 20° = 1.37 < 1.5), and valid with a cost at λ_tilt = 0.5 (m_lethal = 1.25) and at λ_tilt = 1 (m_lethal = 1.0).
- Reverse up a slope gives the same m as forward down the same line. The vehicle faces the same way, but the motion is opposite. At a_x = 0, only the facing direction counts.
- The time of the planner: the scripted runner on Level7 `hard3`, tilt off and on. Record the tick time p95 in `status.md`. If the tilt check makes the tick more than 1.5 times slower, add a fast path the same way as the footprint check: a padded grid of the cells that are safe at every heading at the largest |a_y| of the lattice, so that most edges need no margin computation.

## 8. Step 5: metrics

`analyze.metrics`, for each run (the driven path, measured):

| Metric | Meaning |
|---|---|
| `tilt_margin_min` | The smallest m along the driven path. It uses the measured pose, v, wz (a_y = v · wz) and the layer at the CG. |
| `tilt_lethal_m` | Metres with m < 1 |
| `tilt_risk_m` | Metres with m < m_safe |
| `tilt_exposure_m` | ∫ r(m) ds, the same form as `risk_exposure_m` |
| `max_roll_deg`, `max_pitch_deg` | Measured by Gazebo |
| `tilt_layer_err_deg` | RMS of (predicted − measured) roll and pitch, for poses at v < 3 m/s, where the attitude follows the ground. It checks the layer and the frame. |
| `sideslip_m` | Metres with \|vy\| > 0.5 m/s: a slide that Gazebo really did |

Keep `slide_roll_m` (flat model) as it is, so that the old sweeps stay comparable. Add the new columns to `sweep_report.write_table`. The frontier does not change. It stays on driven_m, risk_exposure_m and plan_time_p95_s.

## 9. Step 6: validation in Gazebo

### 9.1 Tilt table

A small new world builder makes a flat plane at angle σ. Use `collision_world.build` with a ramp height array, or a box tilted in the SDF. The vehicle spawns on it at rest with `v_ref` = 0.

- Do σ in steps of 1°, at headings 0°, 90° and 180° to the fall line, and at μ 0.3, 0.5, 0.7 and 1.5.
- The vehicle slides if it moves more than 0.2 m in 10 s of sim time. It tips if |roll| or |pitch| > 30°.
- Compare the result with Section 2.3: atan μ, 44.3°, 56.7° and 61.0°. Side tip can be seen only at μ 1.5.
- Before the test, find out if the drive plugin holds the vehicle at `v_ref` = 0. If it does not hold the vehicle, the slide angle is the angle of the drive, not of the friction.
- If the measured angles differ, for example because the suspension lets the body roll, put the effective h into `tilt.cg_height_m` and record why in `status.md`.

### 9.2 Turn on a cross slope

On a plane of 10° to 15°, drive circles at 10, 15 and 20 km/h, left and right. Compare the measured sideslip and the lift of the inner wheels with m_slide and m_side. This test is optional. It shows the dynamic part of m.

### 9.3 Regression

- `terrain_0100`, tilt off: the result of the default run must not change (`goal` and the driven length of `status.md`).
- Flat test of 7.6.
- 5 Level7 routes, tilt off, in Gazebo: the same outcome and driven length as `l7_random` (the lock-step runs are deterministic).

## 10. Step 7: experiments

1. **Scripted A/B (minutes).** Use the 25 Level7 routes and the 25 env1km routes, at μ 0.3, 0.5 and 0.7, with tilt off, tilt on at λ_tilt 0, and tilt on at λ_tilt 0.5. That is 450 runs of the scripted runner. Record the goal rate, the path length, the plan time p95 and the predicted `tilt_lethal_m`. This shows quickly how much tilt changes the paths, and at which μ.
2. **Gazebo sweep.** A random-mode sweep, `sweeps/l7_tilt.toml`. Use a few frontier candidates of `l7_random`, crossed with `tilt.enabled` × `tilt.risk_lambda` and μ, on the 20 random routes. Size it after the scripted A/B. For example, 4 candidates × 3 tilt settings × 3 μ × 20 routes = 720 runs, about 8 h. The main results: flips, `sideslip_m`, `tilt_lethal_m` measured, the goal rate and the length, with tilt off versus tilt on.
3. **Recordings.** `visual_world.build` gets a new color "tilt": the static margin at rest, μ / tan σ, in the same three bands (red below m_min, amber to yellow, green above m_safe). Record one pair on the same route: tilt off (slides or flips on a slope), and tilt on (goes around it).

## 11. Step 8 (later): crest term and the four-point plane

- Crest: quadratic fit over the same disk gives z_xx, z_xy and z_yy (3 more layers). κ_v = uᵀ H u / (1 + s_f²)^(3/2), and f_n += v² κ_v.
- The four-point plane for each heading (D1, other option): only if the measured roll and pitch error of step 5 is large on rough ground.

## 12. Order of work and stops

| Step | Work | Stop for the user? |
|---|---|---|
| 0 | Confirm D1 to D9 | Yes |
| 1 | Tilt layer, cache, tests. Build the cache for the 3 maps. | No |
| 2 | Margin function and tests | No |
| 3 | Configuration, sweep names | No |
| 4 | Planner, tests, time of the tick | No |
| 5 | Metrics | No |
| 6 | Gazebo tilt table and regression | Yes, if the measured angles differ from Section 2.3 |
| 7.1 | Scripted A/B | Yes: the user chooses the size of the Gazebo sweep |
| 7.2, 7.3 | Gazebo sweep, recordings | No |
| 8 | Crest term, four-point plane | Only if the user wants them |

Each step updates `docs/` in the same change:

- `planner.md`, `configuration.md` and `architecture.md`: the check, the keys, and the layer in `LocalMap`.
- `data.md`: `cache/tilt/`.
- `sweeps.md`: the new grid keys.
- `status.md`: the measurements with their dates.
- `tasks.md`, and the code map of `CLAUDE.md` (`tilt.py`).
