---
title: "Gazebo + lattice planner: plan and interface notes"
date: 2026-10-15
---

# 1. Where the planner package stands

- **Keep `ros2-lattice-planner/`; don't rewrite it.** The planner core is the sim's (search, heuristic, cost field). New: the ROS node, a PRMM reader, and a replanning policy for a pose that comes from outside.
- Tested in a ROS 2 Humble container (distrobox `ros-humble`: Ubuntu 22.04, Python 3.10, numpy 1.21, scipy 1.8). The package itself was not changed.
  - 15 of 15 ROS-free tests pass. The parity test against the sim was skipped because the sim needs Python 3.12 or later.
  - Node launched on terrain_0100. A scratch follower stood in for Gazebo and a controller: it moved TF `map → base_link` along the published path at 20 km/h.
- Not in the package: controller, vehicle model, map topic, gear flag in the path, Gazebo launch. These are this meeting's topics.

Runs on terrain_0100, worst map, λ = 0, forward only:

| Run | Tracking error injected | Outcome | Driven | Searches | Search time, mean / max |
|---|---|---|---|---|---|
| SW → NE | none | goal | 129.7 m | 55 | 0.039 / 0.154 s |
| NW → SE | none | goal | 151.5 m | 65 | 0.067 / 0.238 s |
| SW → NE | ±0.5 m lateral, ±8° yaw | goal | 129.7 m | | 0.037 / 0.186 s |
| SW → NE | ±0.9 m lateral, ±8° yaw | goal | 129.7 m | | 0.043 / 0.199 s |
| SW → NE | ±1.2 m lateral, ±8° yaw | no path after 12.8 m | | | |

- The sim's bench gives 129.747 m / 55 replans (SW → NE) and 151.507 m / 65 replans (NW → SE).
- Start-up: 0.21 s to load the PRMM and build the cost field. Each new goal: 0.48 s (whole-map heuristic).
- A primitive (1.8–3.7 m) takes 0.3–0.7 s at 20 km/h. The node's single thread blocks during a search.

**Found while testing**

- **Crash on `no_path` and `loop`.** The node dies the first time it logs either status. rclpy raises "Logger severity cannot be changed between calls" because one line logs at either warn or info. The fix is small. The tracking-error runs used a scratch copy with the fix.
- **Tracking error over 1.0 m drops the plan** (`replan.max_tracking_error_m`). The planner then plans from the nearest lattice node, with heading snapped to a 22.5° bin. In the ±1.2 m run that node had no path, so the vehicle stopped.
- **The start pose matters, forward only.** Of 121 start positions within ±0.5 m of the SW scenario start (heading 45°), 23 get a plan. With reverse allowed, 121 of 121 do.

# 2. The loop

![Boxes are nodes; page shapes are files. Solid arrows: ROS topics and TF at run time. Dashed arrows: files read at start-up.](loop.pdf){width=72%}

- **Gazebo package (colleague):** renders the terrain the PRMM was made from; vehicle; slip plugins; pose; `/clock`.
- **Planner package (this repo):** reads the PRMM file, the pose, and a goal; publishes the path.
- **Controller:** new. Tracks the path; sends the drive command.
- **Goal:** RViz's "2D Goal Pose" tool already publishes on `/goal_pose`; a script can do the same.

# 3. Interfaces

| What | From → to | Type | Notes |
|-----------|-------------|-------------------------------|------------------------------------|
| Vehicle pose | Gazebo → planner, controller | TF `map → base_link` | Planner uses x, y, yaw only. |
| Goal | RViz or script → planner | `/goal_pose`, `geometry_msgs/PoseStamped` | Orientation ignored. Must lie inside the PRMM. |
| Path | planner → controller | `/prmm_lattice_planner/plan`, `nav_msgs/Path`, frame `map` | 10 Hz while following. Starts at the vehicle's projection on the plan. Poses every 0.1 m; about 380 for a 38 m plan. Orientation is the way the vehicle faces. No gear, speed or time fields. |
| Status | planner → any | `~/status`, `std_msgs/String` (JSON) | `idle`, `following`, `goal_reached`, `no_path`, `loop`. |
| Cost grids | planner → RViz | `~/cost_grid/worst`, `~/cost_grid/best`, `nav_msgs/OccupancyGrid`, latched | 100 = lethal. |
| Drive command | controller → Gazebo | ? | Depends on the vehicle plugin. |
| Clock | Gazebo → all | `/clock` | `use_sim_time:=true`; the planner's launch file already takes it. |
| PRMM | file → planner | `*_prmm.npz` + `.json` | `prmm_path:=` at launch. |
| Terrain | file → Gazebo | ? | Must be the terrain directory the PRMM came from. |

# 4. Frame contract

- PRMM: 0.1 m cells; terrain_0100 is 1000 × 1000 cells (99.9 m). Cell (0, 0) is centred on the PRMM origin. Row is y, column is x.
- Planner: `map_origin_x_m`, `map_origin_y_m` give the `map` position of PRMM cell (0, 0). Translation only; no rotation.
- Heading: ROS yaw 0 is +x, counter-clockwise. PRMM heading ψ = 90° − yaw, so ψ = 0 is +y.
- `base_link` (the planner's `base_frame`) must be the rear-axle centre, the reference point of the lattice's bicycle model. If the vehicle model's `base_link` is elsewhere, the planner can use a separate rear-axle frame.
- The planner ignores z, roll and pitch.
- Alignment check: overlay `~/cost_grid/worst` on the Gazebo terrain in RViz. Lethal cells should sit on the rocks.

# 5. Controller options

| Option | Exercises | Leaves out | Effort |
|---|---|---|---|
| **A. Kinematic playback.** Moves the Gazebo model along the path at 20 km/h. | Frames, terrain alignment, timing, visualization | Physics, slip, tracking error | Small: the scratch follower does this with TF |
| **B. Pure pursuit, own node.** Path + pose → drive command. | Tracking error, replanning off the plan, slip | Speed planning | Medium |
| **B′. Nav2 Regulated Pure Pursuit.** | Same as B; reverses at cusps (`allow_reversing`) | Same as B | Needs Nav2's controller server, a costmap and the FollowPath action; outputs Twist |
| **C. Nav2 MPPI.** | Tracking with its own optimisation | The lattice plan itself: MPPI scores its own trajectories against its own costmap and is free to leave the path | Large: critics and costmap need tuning |

- **Proposal: A, then B.** A finds frame and terrain mismatches before physics hides them. B tracks the path and does not plan its own.
- The grip-mobility MPC stays out of scope (README).

**What the planner asks of any controller**

- Speed at most 20 km/h. The planner's lateral-acceleration check assumes 20 km/h; its tightest arcs give 0.56 g there.
- The tightest arcs are at the steering limit: R = 5.61 m = L / tan 20°. On them the controller has no steering left to correct an error. Either the Gazebo vehicle steers past 20°, or the lattice is built for a larger R.
- Lateral error under 1.0 m (§1).
- The path ahead changes at every replan, once per primitive (0.3–0.7 s at 20 km/h).
- On `no_path` or `loop` the path ends after the current primitive. The controller must stop at the path's end.
- Reverse is off by default. If it is turned on, the controller must infer the gear from orientation versus direction of travel, unless a gear field is added.

# 6. Map: file or window node?

- Now: the planner loads the whole PRMM at start, so it has perfect perception of the whole map. In the go-cell architecture the local map is one go-cell, so for a test inside one cell the file already is the window.
- A window node (crops the ground-truth PRMM around the vehicle and publishes it) is needed only to test a limited sensing range, or a test area larger than one PRMM.
- What a window node would cost:
  - A message for 12 float layers (6 headings × 2 channels), e.g. `grid_map_msgs/GridMap`.
  - A cost-field rebuild and a new heuristic per window (0.21 s + 0.48 s on the full map).
  - The heuristic sees nothing beyond the window. The sim needed a 60 m search window to avoid dead ends the heuristic cannot see.
- **Proposal: no window node for the first loop.**

# 7. Work items

| # | Item | Owner |
|--|--------------------------------------------------------|--------------------|
| 1 | Fix the `no_path` / `loop` logging crash | |
| 2 | Gazebo world from terrain_0100, placed in the PRMM frame | |
| 3 | Vehicle model: MRZR wheelbase and steering limit; rear-axle frame | |
| 4 | Pose → TF `map → base_link`; `/clock` | |
| 5 | Alignment check: cost grid over the Gazebo terrain in RViz | |
| 6 | Stage A: kinematic playback node | |
| 7 | Stage B: pure pursuit node | |
| 8 | Bringup launch: Gazebo + planner + controller + RViz, one workspace | |
| 9 | Scenario starts and goals; spawn on the start node | |
| 10 | Run metrics: outcome, driven length, min ρ along the driven path, max tracking error | |

# Open questions

1. **Gazebo version:** Classic 11 or Gazebo Fortress? Does the Gazebo package target ROS 2 Humble too?
2. **Terrain build:** `heightmap.npy` with rocks baked in, a mesh, or the base surface plus rock meshes from `rocks.csv`? If it is a Gazebo heightmap, is the 1000 × 1000 grid resampled (heightmap images are usually 2ⁿ + 1 pixels square)? A resample moves the rocks relative to the PRMM.
3. **Placement:** where does PRMM cell (0, 0) land in the Gazebo world?
4. **Vehicle model:** MRZR wheelbase 2.04178 m and steering limit 20°? Which track width? (1.2 m is still a placeholder in the PRMM.) Where is `base_link`?
5. **Drive interface:** Twist or Ackermann command? Does the plugin enforce the steering limit?
6. **Slip:** which plugins, and with what μ? The planner's design μ is 0.7.
7. **Pose source:** ground-truth odometry, or a simulated localization stack? Who publishes `map → odom → base_link`?
8. **Stage A first,** or straight to a controller?
9. **Controller:** own pure pursuit, Nav2 RPP, or MPPI?
10. **Reverse:** needed in Gazebo tests? Forward only fails from most starts near the SW start (§1). With reverse, the controller needs the gear.
11. **Spawn pose:** exactly on the scenario's start node, or anywhere?
12. **Real-time factor:** real time, or slowed down? The longest search here was 0.24 s, against 0.3–0.7 s per primitive.
13. **Window node:** needed for the first loop?
14. **Terrains:** terrain_0100 is the only PRMM in `terrain-prmm-data`, and its failures are almost all rocks. Generate PRMMs for others before Gazebo runs?
15. **Workspace:** one colcon workspace with both packages? Where does the shared bringup launch live?
16. **No path or loop on the vehicle:** stop after the current primitive, as in the sim? (Package README, question 8.)
