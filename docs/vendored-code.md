# Vendored code

The folder `vendor/` has code and data from other repositories. The loop imports the code from `vendor/` and does not copy it into `src/`. This page gives the folders and each change to the vendored code. A cloud agent made all changes on 2026-10-28. Each change is for a port back to its source repository.

A comparison of `vendor/` between commit `91769de` (the import) and commit `cfc3bd5` (2026-11-18) shows only the changes on this page.

## Folders

| Folder | Content |
|---|---|
| `vendor/basic-simulation-planner` | `ssp`: the state-lattice planner on the PRMM and its basic simulation, with its configuration files, scenarios, and the cache of lattices |
| `vendor/prmmlib` | `prmmlib`: the reader of the PRMM files |
| `vendor/prmm/terrain_0100` | The PRMM of `terrain_0100` |
| `vendor/terrain/terrain_0100` | The terrain `terrain_0100` |
| `vendor/ros2_simulation` | `stateLattice`: the ROS 2 package of the teammate, with the detailed MRZR model and the world builder `terrain_to_world` |

## Changes to ssp

1. `ssp/costfield.py`, the speed of the checks:
   - The cost field keeps the vehicle values of its configuration.
   - A new method sets the speed at which the cost field examines edges. It sets v² for the dynamic check and, for model 1b, the turning radius at this speed.
   - If the method gets the motion table, it also prepares the bins again. The preparation calculates the lateral acceleration and the flags for turns that are too tight.
   - The lattice does not change. `ssp` builds it at `vehicle.speed_kmh`.
2. `ssp/search.py`, the search:
   - A new optional argument gives the cost field of the dead-end check. Its default is the cost field of the search. The loop searches on the crop and does the dead-end check on the full map.
   - The bounds test of the heuristic uses the shape of the heuristic grid. Before, it used the size of the cost field. In the basic simulation the two sizes are the same. On a crop, the node indices stay those of the full map.
3. The point where `ssp` reads ρ. With the default values, `ssp` does not change.
   - `config/costfield.toml`: two new keys, `rho_point_front_m` and `rho_point_rear_m`. Both are 0.0, which is the rear-axle center.
   - `ssp/lattice.py`: the trace of the cells of a primitive can use a point at a distance ahead of the primitive, along its direction. The lengths and the curvatures stay those of the primitive.
   - `ssp/lattice.py`: the motion table traces the forward bins at `rho_point_front_m`. A second set of bins traces the same primitives at `rho_point_rear_m`, for travel in reverse. With equal values, the two sets are the same object. A new method gives all bins.
   - `ssp/costfield.py`: the preparation uses all bins.
   - `ssp/search.py` and `ssp/server.py`: for a primitive in reverse, the search and the server use the second set of bins.
4. The direction of the heading index of the PRMM. With the default value, `ssp` does not change.
   - `config/costfield.toml`: a new key, `prmm_heading`, with the default `"cw_from_y"` (h = ψ = 90° − yaw). The value `"ccw_from_x"` reads the data at h = yaw.
   - `ssp/costfield.py`: each heading lookup uses this key.
5. The cache of lattices (`cache/lattice/`) has no new file. The cache had all lattices that the loop uses.
6. `tests/test_planner.py::test_deterministic` (2026-11-27): the test also ignores the field `plan_over_drive_ratio_max`. This field is a ratio of wall times (planning time / drive time), the same as the fields that start with `plan_time`. Before this change, the test failed because this field was different between the two searches. The other fields were equal.

## New lattices in the cache of ssp

From 2026-11-19, the loop adds lattices to `vendor/basic-simulation-planner/cache/lattice/`. The loop uses other vehicle values than `vehicle.toml` and a different `design_mu` with the tilt check ([configuration.md](configuration.md), "Vehicle values"), thus other turning radii. The Nav2 generator in `cache/nav2/` made these files ([setup.md](setup.md), "Lattice generator"). The files are data. The code of `ssp` does not change.

## Changes to ros2_simulation

`src/stateLattice/urdf/mrzr_d4.urdf.xacro` has these changes:

- New xacro arguments:

  | Argument | Default | Meaning |
  |---|---|---|
  | `gt_odom` | `true` | Ground-truth odometry |
  | `gt_odom_rate` | `100` | Rate of the ground-truth odometry [Hz of sim time] |
  | `wheel_slip` | `false` | WheelSlip on the four tires |
  | `slip_scale` | `1.0` | Factor on the slip compliances |
  | `wheel_mu` | `1.0` | Tire friction coefficient |
  | `steer_p_gain` | `1.0` | P gain of the steering in the AckermannSteering plugin [1/s] |

- An OdometryPublisher system publishes the true pose and twist of `base_link` on the Gazebo topic `/ground_truth/odom`, in the frame `map`. An offset of the wheel radius lifts the pose from `base_footprint` to `base_link`.
- A WheelSlip system on the four tires. The compliance of each tire is F_z / C_α, times `slip_scale`. The lateral compliance and the longitudinal compliance are the same.
- Each tire sets `mu1` and `mu2` to `wheel_mu`, and `fdir1` to `0 0 1` (along the axle).
- The AckermannSteering plugin gets `steer_p_gain`.

| Tire | F_z | C_α (placeholder of the planner) | Compliance |
|---|---|---|---|
| Front | 2787 N | 38920 N/rad | 0.0716 |
| Rear | 3305 N | 38250 N/rad | 0.0864 |

With the default values, the model does not change, but the ground-truth odometry is on. The launch files and `terrain_to_world.py` of the package have no change. The loop starts Gazebo with its own launch file, `vehicle_world.launch.py`. The box vehicle of the loop, `mrzr_box.urdf.xacro`, has the same arguments and the same plugins. The two vehicles have a total mass of 1242 kg.
