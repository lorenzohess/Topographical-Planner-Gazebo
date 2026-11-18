# Planner and controller

This page tells how the loop plans and drives in one tick. Each section first explains a part of the loop. A table at the end of the section gives the values. The theory is in the presentations in [theory/](theory/README.md), with the slide numbers on this page. The parameters are in [configuration.md](configuration.md).

## Terms

| Term | Meaning |
|---|---|
| Tick | One step of the loop: 50 ms of sim time |
| Crop | The square part of the PRMM and the friction map that the perception stub sends at each tick |
| Lethal cell | A cell with ρ less than 1.5 at the heading of the vehicle |
| Committed start | A search start at the end node of the primitive that the vehicle is on |
| Snapped start | A search start at the lattice node nearest to the pose of the vehicle |
| Committed part | The part of the published path from the vehicle to the committed start |
| Local goal | The node on the edge of the search window at which a search ends |
| Goal plan | A plan that gets to the goal |
| v_target | The target speed of the planner |
| v_plan | The speed at which the planner examines a plan. The controller does not go faster. |
| Footprint | The rectangle under the vehicle in which each cell must not be lethal |
| Outline | The rectangle around the body and the four tires, which must stay on the map |
| Start exemption | Lethal cells under the footprint at a search start, which this search does not use |
| Plan cache | The results of earlier searches, which the planner can use again |
| Gear run | A part of a path with one gear |
| Cusp | The point between two gear runs |
| Leading edge | The front of the front tires in forward travel, or the back of the rear tires in reverse |

## The tick of the planner

After the planner has the vehicle state and the local map with the same stamp, it starts a tick. Figure 1 shows the sequence of the decisions in one tick.

```
vehicle state and local map, stamp t
  │
  ▼
At the goal? ───────────────────yes──▶ status goal_reached, empty path
  │ no
  ▼
Goal plan, and the vehicle near it? ──yes──▶ status goal_plan, rest of the goal plan
  │ no
  ▼
Select the search start: committed or snapped
  │
  ▼
Search at v_plan. If no plan, decrease v_target and search again.
  │
  ▼
Gear change nearer than the stopping distance? ──yes──▶ commit one more primitive,
  │ no                                                  then search again
  ▼
Publish the path, the speed cap, and the status, stamp t
```

Figure 1. The tick of the planner. Legend: each arrow (`│`, `▼`, `──▶`) goes to the next step. A label on an arrow is the answer to the question before it.

## Perception stub

The perception stub sends the PRMM and the friction map around the vehicle to the planner. For each new vehicle state, it cuts a square around the position of the vehicle from the ground-truth data. The crop has both channels of ρ at all data headings, and μ. The stub adds no noise and has no sensor model. Another node that publishes the message `LocalMap` can replace the stub.

The crop margin covers the parts of a search that are outside its window, measured from the vehicle. A committed start can be ahead of the vehicle, and a primitive can extend outside the window. With `footprint:=point rho_point:=leading`, the planner also reads ρ ahead of the rear axle.

| Item | Value |
|---|---|
| Half-side of the crop | `window_m` / 2 + `crop_margin_m` = 20 m |
| Size of the crop | 401 × 401 cells. At the edge of the map, the crop is smaller. |
| Layers | 6 data headings × 2 channels, and μ: 13 layers of float32 |
| Size of one message | 8.4 MB |
| Largest distance of a committed start from the vehicle | 3.7 m |
| Largest distance of a primitive out of the window | 3.7 m |
| Largest distance at which the planner reads ρ ahead of the rear axle | 2.36 m |

## Search

The planner uses the lattice search of `ssp` without a change. The theory is on the state-lattice slides 12 to 26. `ssp` builds the lattice one time, at the start of the run, at v_target. The heuristic is the cost-to-go from the goal over the full map. The planner calculates it one time for each goal.

The search uses a square window around the start node. If the goal is in the window, the search ends only at the goal. Else it ends at a local goal on the edge of the window. The dead-end check of `ssp` examines each local goal. The vehicle must be able to get a distance away from it in forward travel. Else the node is in a pocket, and the search takes the next exit. The planner keeps the pockets in memory for each check speed.

A valid edge passes these checks at each cell that it crosses:

- ρ at the heading of the vehicle is not less than the lethal threshold.
- The curvature is not tighter than the steady-state turning radius of model 1b at v_plan (vehicle-dynamics slides 10 to 13).
- The lateral acceleration v_plan² κ is not more than the limit of model 2 (slide) or model 3 (rollover). The lower limit applies, at the μ of the cell (vehicle-dynamics slides 15 to 18).

The loop differs from the basic simulation of `ssp` in four points:

- The search uses only the cells of the crop. A cell outside the crop is not valid. In `ssp`, the search uses the full map.
- The heuristic and the dead-end check use the full map, as prior knowledge.
- The cost field examines edges at v_plan, which can change at each tick. In `ssp`, the speed is constant.
- The loop adds the footprint check.

| Item | Value |
|---|---|
| Lattice | 16 headings, cells of 0.1 m, primitives from the Nav2 generator |
| Turning radius of the lattice | R_1b at 20 km/h. If v² / min(μ g, a_y^T) at the design μ is larger, `ssp` adds a second set of primitives at that radius. |
| Search window | Square, 20 m side, centered on the start node |
| Lethal threshold | ρ = 1.5 (`tau_safe`, because `risk_lambda` is 0) |
| Dead-end check | 30 m, at most 20000 nodes |
| Reverse | The primitives of the opposite heading, driven backwards, with a cost factor of 2.0 |
| Penalties of Nav2 | 1.05 for a turn, 0.05 for a change of direction |
| Limits of one search | 300000 expansions, 60 s of wall time |

## Start of the search

The planner has two modes for the start of a search. In the committed mode, the start is the end node of the primitive that the vehicle is on. The committed part stays at the start of the published path. The basic simulation of `ssp` uses the same rule.

The planner finds the progress of the vehicle on its plan at each tick. It examines only a short distance ahead on the plan, in the current gear run. Near the cusp, it goes to the next gear run. If no plan exists, or the vehicle is too far from the plan, the planner uses a snapped start.

In the snapped mode, the planner rounds the pose to the nearest lattice node. The position goes to the cell, and the heading goes to the nearest of the 16 heading bins. In stage 2 and stage 4 of `docs/history/RESULTS.md`, snapped starts gave plans that changed between forward and reverse from one tick to the next.

| Item | Value |
|---|---|
| Default mode | `committed` |
| Distance ahead on the plan for the progress | 4.0 m |
| Distance to the cusp for the next gear run | 0.3 m |
| Largest distance from the plan for a committed start | 1.0 m (`max_tracking_error_m`) |
| Largest heading error of a snapped start | 11.25° |

## Speed rule

The planner examines each plan at v_plan, the larger of the measured speed and v_target. A measured speed that is only a little more than v_target counts as v_target. Before each search, the planner sets the speed of the cost field to v_plan. Thus the radius of model 1b and the dynamic check use v_plan. The lattice stays the lattice of the start of the run.

If no plan exists at v_target, the planner decreases v_target in steps and searches again. The vehicle-dynamics slide 21 gives this method. A search that stops at its expansion limit or its time limit ends the decrease. At each tick, the planner starts again at the first v_target.

The planner sends v_plan to the controller as the speed cap. If no plan exists at any v_target, the cap is the lowest v_target.

| Item | Value |
|---|---|
| First v_target | 20 km/h (5.56 m/s) |
| Steps of v_target | 20, 15, 10, 5 km/h. With `lower_speed:=false`, only 20 km/h. |
| Tolerance on the measured speed | 0.1 m/s |
| Rounding of a measured speed above the tolerance | Up, to 0.05 m/s |

## Gear-change rule

The vehicle of the `ssp` simulation stops at once. The Gazebo vehicle needs a distance to stop. In the committed mode, the planner does not accept a new plan that changes the gear nearer than this distance. The planner then commits one more primitive of the current plan and searches again from its end. It does this only while the committed part stays near the vehicle. This rule is not in `ssp`.

The stopping distance is v² / (2 a) + a margin, with the measured speed v.

| Item | Value |
|---|---|
| Deceleration a | 2.0 m/s² (`commit_decel`) |
| Margin | 0.3 m |
| Largest length of the committed part | 3.5 m |
| Stopping distance at 20 km/h | 8.0 m |

## Footprint check

The footprint check is an addition of the loop. `ssp` examines only one line of cells along the path of the rear axle. With `footprint:=underbody`, the planner also examines each cell under the body of the vehicle. A cell with its center in the rectangle is under the footprint. The planner examines the cells at each pose along an edge, at the heading that the vehicle faces. In reverse, the vehicle faces against the direction of the primitive. If one of these cells is lethal, the edge is not valid.

The edge must also pass the check of `ssp` on the line of cells of the rear axle. With `footprint:=full`, the rectangle covers the body and the four tires. With `footprint:=point`, there is no footprint, and `ssp` reads ρ on one line of cells at `rho_point`.

With `underbody` or `full`, the outline must stay on the map. If a part of the outline is outside the map, the edge is not valid. The outline is the `full` rectangle with the margin.

The primitives are the same at each node. Thus the planner traces each primitive one time at the start of the run. The log of the planner gives the number of traced entries.

If the footprint at a search start already covers lethal cells, the search does not use these cells. This start exemption lets the vehicle leave these cells after a tracking error. The dead-end check does not use the start exemption. The planner writes a warning for a start exemption, at most one each second of wall time. `/planner/status` and `run.npz` give the number of exempt cells at each tick.

The rectangles are in the vehicle frame: x forward from the rear-axle center, y to the left. The values include the margin of 0.1 m.

| Vehicle | Footprint | x | y |
|---|---|---|---|
| `box` | `underbody` | −0.10 m to 2.14 m | ±0.57 m |
| `box` | `full` | −0.42 m to 2.46 m | ±0.81 m |
| `detailed` | `underbody` | −0.94 m to 2.54 m | ±0.80 m |
| `detailed` | `full` | −0.94 m to 2.54 m | ±0.81 m |

| Item | Value |
|---|---|
| Distance between two poses along an edge | 0.01 m (`lattice.check_step_m`) |
| Resolution of the heading for the traced entries | 1° |
| Traced entries, `box` and `underbody` | 581640 |

## Plan cache

The map does not change during a run. Thus a search from the same start node at the same v_plan gives the same result. In the committed mode, with `reuse_same_start:=true`, the planner keeps the results of its searches. The key of a result is the start node, the start mode, and v_plan. If the key of a new search is in the cache, the planner uses the stored result. It does not search again.

The cache keeps the results that the planner used most recently. A result can be a plan or "no plan" (`no_path`). A search that stopped at its expansion limit or its time limit is not in the cache. During a run, the planner finds more pockets. Thus a new search from the same node can select another exit. In the snapped mode, the planner does not use the cache.

| Item | Value |
|---|---|
| Size | 64 results |
| Resolution of v_plan in the key | 0.001 m/s |

## Goal plan and no plan

If a search gets to the goal, the planner keeps this plan as the goal plan. The vehicle then follows the goal plan to its end without a search, as in `ssp`. If the vehicle goes too far from the goal plan, the planner searches again. The status is `goal_reached` near the goal, or at the end of the goal plan with a slow vehicle.

If no search finds a plan, the published path is the rest of the primitive that the vehicle is on. The path ends with a stop.

| Item | Value |
|---|---|
| Goal tolerance | 0.5 m, position only |
| End of the goal plan | Less than 0.3 m of path, speed less than 0.1 m/s |
| Largest distance from the goal plan | 1.0 m |

## Controller

The controller tracks the path with pure pursuit on the rear-axle center and a PID on the true speed. It is the controller of the loop, not a controller of Nav2.

The path has no gear field. The controller finds the gear of each segment from the orientation of the pose. If the segment points along the orientation, the gear is forward. If the segment points against it, the gear is reverse. A very short segment takes the gear of the next segment.

The controller splits the path into gear runs and follows the first run. If a second run or a stop follows, the vehicle stops at the end of the run. Near the end of the run and at a low speed, the controller changes the gear. It keeps the last cusp in memory, so that a new path that starts before this cusp does not send it back.

The controller finds the projection of the vehicle on the run at the first local minimum of the distance along the path. A path can be near the vehicle again at a later point, for example on a parallel lane.

The lookahead point is at the lookahead distance L_d ahead of the projection. If the run ends before this point, the point is on the extension of the last segment. The curvature command of the arc through this point is:

κ = 2 y_l / (x_l² + y_l²)

x_l and y_l are the position of the lookahead point in the vehicle frame. The same equation applies in reverse. The command on `/cmd_vel` is `linear.x` = v and `angular.z` = v κ. The Ackermann plugin changes v and ω into a steering angle. With `steer_feedback` more than 0, the command is κ_des + K (κ_des − κ_meas), with κ_meas = yaw rate / v after a filter.

The speed reference is min(v_plan, v_target). These limits decrease it:

- In reverse, a speed limit.
- Before a stop, √(2 a_brake d), with d the distance to the stop point.
- On the path ahead, the speed from which the vehicle can decrease its speed at a_brake to √(a_lat_max / κ) at each point.

A PID on the true speed adds to the reference. The command is never more than the cap v_plan.

| Item | Value |
|---|---|
| Lookahead distance L_d | 1.5 m + 0.25 s × \|v\|, from 1.5 m to 6.0 m |
| Curvature limit | \|κ\| ≤ tan(20°) / L = 0.178 1/m |
| Shortest segment with its own gear | 0.01 m |
| Change of gear | Less than 0.25 m to the end of the run and \|v\| less than 0.25 m/s |
| Distance for the cusp in memory | 0.3 m |
| Speed limit in reverse | 2.0 m/s |
| a_brake | 2.0 m/s² |
| Stop tolerance | 0.10 m |
| a_lat_max | 2.5 m/s² |
| Distance ahead for the curvature limit | 15 m |
| PID gains | kp 0.5, ki 0.4 1/s, integral limit 2.0 m/s |
| Feedback gain K | 0 (no feedback) |
| Filter on κ_meas | 0.1 s |

## Run monitor

The run monitor records each tick and decides the outcome of the run. At a stop of the kinds `stuck`, `no_path`, and `no_progress`, it saves the position, ρ, and the heightmap around the vehicle.

| Outcome | Condition |
|---|---|
| `goal` | The planner gives `goal_reached`. After the vehicle stops, or after 5 s, the run ends. |
| `stuck` | The command is faster than 0.3 m/s, but the vehicle is slower than 0.05 m/s for `stuck_time_s` (10 s) |
| `no_path` | No plan, and the vehicle is slower than 0.05 m/s for `stuck_time_s` (10 s) |
| `no_progress` | The vehicle does not get 1 m nearer to the goal in `progress_time_s` (40 s) |
| `flipped` | \|roll\| or \|pitch\| is more than 60° |
| `timeout` | The sim time gets to `max_sim_time_s` (300 s) |
| `interrupted` | The launch stops before an outcome |

The times in the table are sim time. The outcome `no_progress` is the counterpart of the outcome `loop` of the `ssp` simulation. The run monitor always reads the heightmap of `terrain_0100` for a stop.
