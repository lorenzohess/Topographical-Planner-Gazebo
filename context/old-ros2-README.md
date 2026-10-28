# ROS 2 Lattice Planner

The state-lattice local planner from `../basic-simulation-planner` as a ROS 2 package, `prmm_lattice_planner`. It reads the vehicle pose from TF, plans on a PRMM to a goal waypoint, and publishes `nav_msgs/Path`. Drop this directory into a workspace's `src/`.

Status: written 2026-10-15; never built or run under ROS (see Verification).

## Layout

```
prmm_lattice_planner/
  prmm_lattice_planner/
    lattice.py costfield.py heuristic.py search.py vehicle.py friction.py   from ssp (see Port)
    prmm.py          PRMM reader (*_prmm.npz + .json)
    replanner.py     replanning policy for a pose from outside; no ROS
    node.py          the ROS 2 node; the only file that imports rclpy
  config/mrzr.yaml   parameters (values from basic-simulation-planner/config/*.toml)
  lattices/mrzr.json the sim's cached Nav2 lattice: R 5.6097 m, 0.1 m, 16 headings, stopping threshold 8, 56 primitives
  launch/planner.launch.py
  test/              ROS-free tests, and a parity test against ssp
```

## Build and run

```bash
colcon build --packages-select prmm_lattice_planner
```

```bash
ros2 launch prmm_lattice_planner planner.launch.py prmm_path:=/path/to/prmm/terrain_0100
```

Without a vehicle, a static transform stands in for the pose (terrain_0100 SW→NE start, yaw = 45°):

```bash
ros2 run tf2_ros static_transform_publisher --x 9.6 --y 5.0 --yaw 0.785 --frame-id map --child-frame-id base_link
```

```bash
ros2 topic pub --once /goal_pose geometry_msgs/msg/PoseStamped "{header: {frame_id: map}, pose: {position: {x: 92.4, y: 88.1}}}"
```

```bash
ros2 param set /prmm_lattice_planner costfield.risk_lambda 0.5
```

Tests, without ROS (numpy, scipy, pytest):

```bash
cd prmm_lattice_planner && python -m pytest test
```

## Interfaces

| Name | Type | Direction |
|---|---|---|
| TF `map_frame` → `base_frame` | x, y, yaw (z, roll, pitch ignored) | in |
| `goal_pose` | `geometry_msgs/PoseStamped`, any frame TF can bring into `map_frame`; orientation ignored | in |
| `~/clear_goal` | `std_srvs/Trigger` | service |
| `~/plan` | `nav_msgs/Path` in `map_frame`, from the vehicle's projection onto the plan onward | out |
| `~/status` | `std_msgs/String`, JSON: status, reason, last search (status, start node, time, expansions) | out |
| `~/cost_grid/worst`, `~/cost_grid/best` | `nav_msgs/OccupancyGrid`, transient local; 100 = lethal, else 99 φ(ρ); ρ at the least / most permissive heading | out |

Statuses: `idle`, `following`, `goal_reached`, `no_path`, `loop`.

Path orientation is the way the vehicle faces, so a reverse segment points against its direction of travel, as in Nav2's smac planners. The message has no gear flag.

PRMM frame: `map_frame` translated so PRMM cell (0, 0) is at (`map_origin_x_m`, `map_origin_y_m`). PRMM +x and +y are `map_frame` +x and +y. ROS yaw equals the lattice θ (0 = +x, counter-clockwise); the PRMM heading is ψ = 90° − θ.

Parameters: `config/mrzr.yaml`. The `vehicle`, `lattice`, `costfield` and `planner` sections use the sim's names and values. `costfield.*`, `planner.*`, `friction.*` and `replan.*` can be changed at run time; the cost field is rebuilt and the plan dropped on the next update. The other parameters are read once at start-up.

## Behaviour

The node runs the replanner at `update_rate_hz` on the latest TF pose.

- **First plan, and after leaving the plan:** the pose snaps to the nearest lattice node: x, y to the nearest cell, heading to the nearest of the 16 bins, as Nav2 does. The heading error is at most half a bin, 11.25°. **Not in the sim, whose start is always a node.**
- **Commit and replan:** the vehicle is committed to the primitive it is on. Each time that primitive changes, the planner searches from the committed primitive's end node, and the published path is the committed primitive followed by the new plan. On an exactly followed path this gives the same searches as the sim's once-per-node replanning (test/test_parity.py).
- **Locating the vehicle:** the closest point on the next three primitives, ties to the earlier one. **Not in the sim:** a primitive after a gear change is entered only within `replan.cusp_tolerance_m` of the cusp, because a reverse primitive starts by retracing the forward one. A pose farther than `replan.max_tracking_error_m` from the plan drops the plan.
- **Goal:** reached when the pose is within `planner.goal_tolerance_m` of the goal's cell, the search's own test, or at the end of a plan whose last search ended at the goal. A goal outside the PRMM is refused.
- **No path, loop:** as in the sim, a failed search from the committed end node, or a second search from the same node for one goal, ends the plan after the committed primitive. No search is retried until the goal, the settings, or the snapped start node change.
- **Heuristic:** computed once per goal and per cost-field setting (0.42 s on terrain_0100, measured in the sim).

## Port

`search.py`, `heuristic.py` and `costfield.py` are copies of the sim's files; only their docstrings differ. `lattice.py` is the sim's file without the generator call. `vehicle.py` lacks the viewer-only footprint.

- **The lattice is not generated at run time.** `lattice_file` names a Nav2 generator output; the default is `lattices/mrzr.json`. The node warns if `vehicle.*` and `lattice.design_mu` give a different radius, and refuses a lattice whose resolution differs from the PRMM cell.
- **The PRMM is read by `prmm.py`, not prmmlib,** because prmmlib requires Python ≥ 3.12 and ROS 2 Humble uses 3.10. It applies prmmlib's layout checks and returns the arrays only: no censoring, fusion choices or track-width rescaling.
- **Friction polygons use an even-odd test instead of matplotlib's.** A cell centre exactly on a polygon edge may be classified differently. No current scenario has a polygon.
- Friction patches come from `friction.patches_file`: YAML with `patch:`, a list with the sim's `[[friction.patch]]` keys.

## Verification

Run on 2026-10-15 with basic-simulation-planner's venv (Python 3.14, numpy 2.5, scipy 1.18):

- `test/test_core.py`, 15 passed: frames, the packaged lattice, the PRMM reader, λ = 0 cost, friction (rect, polygon), wall_door (heading through the door, worst around the wall), commit-and-replan, leaving the plan, goal handling, no-path retries, reversing out of a dead-end corridor across a cusp, and run-time reconfiguration.
- `test/test_parity.py`, 8 passed: identical cost-field arrays, heuristic and search start nodes to the sim on wall_door (both map sources), wall_door_diagonal, risk_band, wall_doors_risk, terrain_0100 SW→NE, terrain_0100 NW→SE with reverse, and the sim's terrain_0100 NW→SE no-path. It is skipped when ssp is not importable; set `SSP_DIR` to point at it.

Not run: `node.py` and the launch file. This machine's `/opt/ros/humble` was built for Python 3.13 and the system Python is 3.14, so rclpy does not import. They were only compiled and checked for Python 3.10 syntax. Nothing has been checked on Python 3.10 or with Ubuntu 22.04's numpy 1.21 and scipy 1.8.

## Open questions

1. **ROS 2 distribution and vehicle computer:** Humble (Python 3.10) or Jazzy (3.12)?
2. **PRMM georeferencing on the vehicle:** the node supports a translation only. Is PRMM +y north, and does the field map need a rotation?
3. **`base_frame`:** which vehicle point does ρ describe (the sim's open Q7)? The lattice's bicycle model uses the rear axle.
4. **PRMM source:** a file per test area (supported), or a topic from perception? If a topic, which message type?
5. **Downstream controller (grip-mobility MPC):** is `nav_msgs/Path` with facing orientation enough, or does it need explicit gear flags, speeds or timestamps?
6. **Goals at the map edge:** the global go-cell waypoint may lie on or beyond the PRMM's edge. Refuse (current), or clamp to the map?
7. **Real-time budget:** `max_planning_time_s` = 60 and `max_expansions` = 300 000 are the sim's values. At 20 km/h a 1.8–3.7 m primitive takes 0.3–0.7 s, and a search blocks the node's single thread. Lower caps, a planning thread, or a C++ port?
8. **No path / loop:** the vehicle stops after the committed primitive, as the sim does. Is that the behaviour wanted on the vehicle?
9. **`replan.cusp_tolerance_m` = 0.3 and `replan.max_tracking_error_m` = 1.0** are placeholders.
10. **Two copies of the planner core** (ssp and this package). Should one import the other? The parity test catches drift only when it is run against ssp.
11. **Licence** in `package.xml` is `TODO`.
