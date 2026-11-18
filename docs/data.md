# Data

This page gives the terrains, the PRMM datasets, the scenarios, and the worlds of the loop. It also gives the grid layout, the heading convention, the values of the vehicle, and the files of a run.

## Terms

| Term | Meaning |
|---|---|
| PRMM | Passability Ratio Mobility Map: a map of ρ for each cell and each data heading |
| ρ | Passability ratio: the radius of the terrain divided by the mobility radius of the vehicle |
| ρ_lg, ρ_lr | The longitudinal channel and the lateral channel of ρ |
| Data heading | One of the headings at which the PRMM has data |
| Lethal cell | A cell with ρ less than 1.5 at the heading of the vehicle |
| Scenario | A file of `ssp` with a start pose, a goal, a PRMM dataset, and a friction value |
| World | A Gazebo world that `terrain_to_world` made from a terrain |

## terrain_0100

`terrain_0100` is a synthetic terrain of 99.9 m × 99.9 m, with cells of 0.1 m. Its rocks are part of `heightmap.npy`.

| File in `vendor/terrain/terrain_0100/` | Content |
|---|---|
| `heightmap.npy` | Heights with rocks, 1000 × 1000, float32 [m] |
| `heightmap_base.npy` | Heights without rocks, 1000 × 1000 [m] |
| `rocks.csv` | 391 rocks: index, x, y, yaw, scale, radius, and height |
| `params.json` | Parameters of the terrain generator |
| `passability_h000.npy` to `passability_h180.npy` | Passability of the source data at the 6 data headings |
| `valid_mask.npy` | Mask of the valid cells of the source data |

| File in `vendor/prmm/terrain_0100/` | Content |
|---|---|
| `terrain_0100_prmm.npz` | 12 arrays of 1000 × 1000: `rho_lg_hXXX` and `rho_lr_hXXX` for each data heading XXX |
| `terrain_0100_prmm.json` | Data headings, cell size, vehicle values of the PRMM, mobility radii, and the ceiling radius |

| Value in `terrain_0100_prmm.json` | Value |
|---|---|
| Data headings | 0°, 30°, 60°, 90°, 150°, 180° |
| Cell size | 0.1 m |
| R_v_lg (mobility radius, longitudinal) | 1.4749 m |
| R_v_lr (mobility radius, lateral) | 0.5335 m |
| R_ceiling | 5.0 m |
| Track width | 1.2 m, marked as a placeholder |

The largest ρ_lg is R_ceiling / R_v_lg = 3.39. The planner uses the PRMM of the terrain with rocks, also on the world without rocks. There is only one PRMM for `terrain_0100`.

## Grid layout

Cell (row i, column j) of a heightmap or a PRMM is at (x, y) = (0.1 j, 0.1 i) m. The row is y, and the column is x. There is no offset of a half cell. The `map` frame of ROS is the world frame of Gazebo. Thus the x and y of Gazebo are the meters of the PRMM. `base_link` is the rear-axle center of the vehicle.

The world builder pads the grid to 1025 × 1025 cells (102.4 m). It adds cells at the +x edge and at the +y edge, with the edge heights. The data covers 0 m to 99.9 m in x and in y.

## Heading convention

| Angle | Zero direction | Positive direction |
|---|---|---|
| ROS yaw | +x | Counterclockwise |
| ψ of `ssp` | +y | Clockwise |

The relation is ψ = 90° − yaw. The scenario files give the start heading as ψ.

The configuration `prmm_heading` sets how the planner reads the heading index h of the PRMM:

| `prmm_heading` | Index that the planner reads |
|---|---|
| `cw_from_y` (default) | h = ψ |
| `ccw_from_x` | h = yaw |

ψ and ψ + 180° use the same data. Between two data headings, the planner interpolates ρ linearly. The two conventions give the same index only at yaw 45° and 135°. `docs/history/RESULTS.md` (follow-up) and the notes of the Level7 data say that the index of the data is the yaw. The default of the code is `cw_from_y`. [status.md](status.md) gives this conflict as an open question.

## Scenarios

The scenario files are in `vendor/basic-simulation-planner/config/scenarios/`. The loop accepts only scenarios with a map of the kind `prmm`.

| Scenario | Start (x, y) | Start ψ | Start yaw | Goal (x, y) | μ in the file |
|---|---|---|---|---|---|
| `terrain_0100_sw_ne` | (9.6, 5.0) m | 45° | 45° | (92.4, 88.1) m | 0.7 |
| `terrain_0100_nw_se` | (5.0, 85.1) m | 135° | −45° | (94.9, 10.6) m | 0.7 |

The loop replaces the μ of the file with the launch argument `mu`.

## Worlds

`src/lattice_loop_gz/scripts/make_worlds.sh` makes the worlds of `terrain_0100` in `worlds/`. Git ignores this folder. The script makes one world with rocks and one world without rocks for each μ. The default μ values are 0.7, 0.5, and 0.3.

| World name | Terrain | μ of the ground |
|---|---|---|
| `terrain_0100_mu07` | With rocks | 0.7 |
| `terrain_0100_norocks_mu07` | Without rocks (`heightmap_base.npy`) | 0.7 |
| `terrain_0100_mu05`, `terrain_0100_norocks_mu05` | With and without rocks | 0.5 |
| `terrain_0100_mu03`, `terrain_0100_norocks_mu03` | With and without rocks | 0.3 |

The worlds of one terrain differ only in the friction. The script makes hard links between the large files of these worlds.

| File in a world folder | Content |
|---|---|
| `<name>.sdf` | The world. Physics step 1 ms, real-time factor 1.0. |
| `<name>_loop.sdf` | The copy for the loop. Real-time factor 0, no Sensors or IMU system. Each run writes it again. |
| `terrain.obj`, `terrain.mtl` | Terrain mesh (208 MB for `terrain_0100`) |
| `heightmap.png`, `terrain_color.png` | Height image and ground texture |
| `heights.npy`, `slope.npy` | Grids of the height and the slope |
| `preview.png` | ρ of the PRMM over a hillshade. Only the worlds with rocks have it. |
| `metadata.json` | Source, grid layout, origin, friction, and PRMM coverage |
| `gui.config` | Start camera of the Gazebo window |

The xacro files of the vehicles set the tire μ to 1.0. DART uses the smaller μ of the two surfaces. Stage 1 of `docs/history/RESULTS.md` gives the measurement.

## Level7 data

The folder `level7_crops_2026-11-12/` has two square crops of the map Level7 of the Unreal simulation. The script `Tools/Topo/terrain/make_crops.py` of the simulation repository made them on 2026-11-12, at commit `bee98ed`. They use the same file layout as `terrain_0100`.

| Folder | Size | Cell | Use |
|---|---|---|---|
| `terrain/level7_c400_gz` | 400 m × 400 m (1001 × 1001) | 0.4 m | Gazebo world of the large map. Each height is the block maximum of the 0.1 m heights. |
| `prmm/level7_c400` | 400 m × 400 m (4001 × 4001) | 0.1 m | ρ for the planner on the large map |
| `prmm/level7_c400_gz` | 400 m × 400 m (1001 × 1001) | 0.4 m | ρ only for the preview image of the world builder |
| `terrain/level7_c100` | 100 m × 100 m (1001 × 1001) | 0.1 m | Gazebo world of the small map |
| `prmm/level7_c100` | 100 m × 100 m (1001 × 1001) | 0.1 m | ρ for the planner on the small map |
| `scenarios/` | | | Six scenarios of `ssp` |

| Item | Value |
|---|---|
| Data headings | 0°, 30°, 60°, 90°, 150°, 180°, counterclockwise from +x |
| Slope mask | ρ_lg = ρ_lr = 0 at all headings where the grade of the base terrain is more than 30° |
| Cells without a radius | ρ = 0 |
| Level7 position of cell (0, 0) | `origin_ros` in the PRMM file: (595.0, −515.0) m for `level7_c100`, (400.0, −785.0) m for `level7_c400` |
| Rocks | In `heightmap.npy`. There is no `rocks.csv`. |
| Trees | None. The export has no vegetation. |
| Size of `level7_c400_prmm.npz` | 39 MB, in git without Git LFS |

| Scenario | Dataset | Start (x, y) | Start ψ | Goal (x, y) |
|---|---|---|---|---|
| `level7_c100_sw_ne` | `level7_c100` | (5.0, 5.0) m | 45° | (95.0, 95.0) m |
| `level7_c100_nw_se` | `level7_c100` | (5.0, 95.0) m | 135° | (91.3, 4.5) m |
| `level7_c100_hard3_start` | `level7_c100` | (50.0, 50.0) m | 180° | (50.0, 5.0) m |
| `level7_c400_hard1` | `level7_c400` | (265.0, 390.0) m | 141.7° | (95.0, 120.0) m |
| `level7_c400_hard2` | `level7_c400` | (165.0, 10.0) m | 45° | (285.0, 390.0) m |
| `level7_c400_hard3` | `level7_c400` | (245.0, 320.0) m | 180° | (115.0, 220.0) m |

The scenarios `level7_c400_hard1` to `level7_c400_hard3` are three of the five difficult routes of the Unreal tests. The other two routes are too long for a square of 400 m. On the large world, the rocks have a resolution of 0.4 m.

The notes of the Level7 data give these configurations for `ssp`:

- `costfield.prmm_heading = "ccw_from_x"`.
- `sim.max_steps = 12000` on the 400 m map. With the default of 3000 steps of 0.1 m, a test of `ssp` stops after 300 m.
- The dataset `level7_c400` for the planner on the 400 m world. `level7_c400_gz` is only for the preview image.

The loop cannot use the Level7 data without changes. [status.md](status.md) gives the reasons.

## Vehicle

The planner uses the values in `vendor/basic-simulation-planner/config/vehicle.toml`.

| Symbol | Value in the planner | Note in the file |
|---|---|---|
| L (wheelbase) | 2.04178 m | |
| r (tire radius) | 0.318853 m | |
| w_t (tire width) | 0.22319 m | |
| t_b (track width) | 1.2 m | Placeholder |
| δ_max (steering limit) | 20° | Bicycle equivalent. Not confirmed. |
| v (speed) | 20 km/h | v_target at the start of a run |
| h (CG height) | 0.7 m | Placeholder |
| m (mass) | 2049.5 kg | Placeholder (Wong, Example 5.1) |
| l_1 (CG to front axle) | 0.94943 m | Placeholder (Wong, Example 5.1) |
| C_αf, C_αr (cornering stiffness of each tire) | 38920 N/rad, 38250 N/rad | Placeholders (Wong, Example 5.1) |

The two Gazebo vehicles have the same wheels, suspension, steering, drive, and plugins. They differ in the body.

| Item | `box` | `detailed` |
|---|---|---|
| File | `src/lattice_loop_gz/urdf/mrzr_box.urdf.xacro` | `vendor/ros2_simulation/src/stateLattice/urdf/mrzr_d4.urdf.xacro` |
| Body | One box, from the rear axle to the front axle, 0.937 m wide, 0.60 m high | The MRZR D4 model of the teammate |
| Underside of the body | At the height of the wheel centers: 0.319 m above the ground | 0.30 m above the ground. The body extends in front of the front axle. |
| Planform of the body for the footprint (x forward from the rear axle) | x = 0 m to 2.042 m, y = ±0.468 m | x = −0.84 m to 2.442 m, y = ±0.70 m |
| Sprung mass | 1032 kg, with the same center of mass and inertia as the chassis, roll cage, and steering wheel of `detailed` | |

The PRMM mobility radii also put the lowest point of the underbody at the height of the wheel centers. The comment in `mrzr_box.urdf.xacro` gives this assumption and its source.

## Files of a run

`run_loop.sh` writes these files to `results/runs/NAME/`:

| File | Content |
|---|---|
| `launch.log` | Output of all nodes. The last line gives the wall time of the run. |
| `mrzr_d4.urdf` | The URDF of the vehicle of the run |
| `run.npz` | Each tick and each published path |
| `summary.json` | Outcome, configuration of the run, and the stops |
| `metrics.json` | Metrics from the analysis |
| `run.png` | Driven path and plans over the worst ρ, with tracking error, speeds, lateral acceleration, and planning time |
| `stop_N.npz`, `stop_N.png` | At the stop N: the heightmap and the worst ρ in 3 m around the vehicle |
| `bag/` | The rosbag (mcap). Git LFS keeps `*.mcap`. |
| `gzlog/` | The Gazebo state log, `state.tlog`. Git LFS keeps `*.tlog`. |

The run monitor writes `run.npz` and `summary.json` each 200 ticks with the outcome `running`. If the run stops early, the data of these ticks stays.

The arrays in `run.npz`:

| Array | Content |
|---|---|
| `ticks` | One row for each tick, one column for each name in `columns` |
| `columns` | The 33 column names. The list follows this table. |
| `status` | The status of the planner at each tick |
| `paths` | One row for each pose of each published path: tick index, x, y, yaw |

The columns of `ticks`, in sequence:

```
t x y z roll pitch yaw v vy wz
v_plan v_target stop_at_end plan_time_s searches expansions rejected
tracking_error_m goal_distance_m start_i start_j start_k
gear v_ref v_cmd kappa cross_track_m heading_error_rad remaining_m target_x target_y
path_len_m start_exempt_cells
```

The fields of `summary.json`:

```
outcome scenario mu rocks t_goal ticks stops
vehicle vehicle_model world window_m start_mode rho_point prmm_heading
crop_margin_m footprint footprint_margin_m wheel_slip slip_scale steer_p_gain
```

The run monitor writes the fields of the first line. `gz_loop.launch.py` adds the fields of the second and third lines.

The analysis calculates these metrics in `metrics.json`:

| Metric | Definition |
|---|---|
| `driven_m`, `reverse_m` | Sum of the distances between the ticks of the true pose, all and in reverse |
| `gear_changes` | Number of changes between forward and reverse |
| `tracking_error_max_m`, `tracking_error_rms_m` | Distance from the vehicle to the path of the previous tick |
| `cross_track_max_m` | Largest lateral distance to the current path |
| `min_rho_heading` | Lowest ρ along the driven path of the rear-axle center, at the heading of the vehicle, each 0.1 m |
| `min_rho_lead` | Lowest ρ along the path of the leading edge: L + r ahead in forward, r behind in reverse |
| `min_rho_worst` | Lowest ρ along the driven path, at the worst heading |
| `length_rho_lt_1_m`, `length_rho_lt_tau_safe_m` | Driven length with ρ less than 1 and less than 1.5 |
| `peak_lat_accel_mps2`, `p99_lat_accel_mps2` | Largest and 99th percentile of \|v × yaw rate\| |
| `max_speed_mps`, `max_v_plan_mps`, `max_over_cap_mps` | Largest speed, largest v_plan, and largest \|v_cmd\| − v_plan |
| `replans`, `searches` | Ticks with a search, and number of searches |
| `plan_time_mean_s`, `plan_time_p95_s`, `plan_time_max_s` | Wall time of the searches of a tick, for the ticks with a search |
| `no_plan_ticks`, `lowered_target_ticks` | Ticks without a plan, and ticks with a decreased v_target |
| `sim_time_to_goal_s`, `sim_time_s` | Sim time from the first tick to `goal_reached`, and to the last tick |
| `final_goal_distance_m` | Distance from the last pose to the goal |
