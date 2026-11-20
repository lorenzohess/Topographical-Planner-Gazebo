# Tasks

This page gives the tasks for later work. The user selects when each task starts. [status.md](status.md) gives the measurements and the decided questions.

## 1. Make the runs faster

Priority: high. From 2026-11-18, `run_loop.sh` stops a run after 300 s of wall time. A run that takes longer needs optimization.

- On 2026-11-18 on the desktop computer, the full lock-step run without rocks took 98 s for 1107 ticks (0.089 s for each tick). A run with `max_sim_time_s:=240` has up to 4760 ticks. For 300 s, the mean must be less than 0.063 s for each tick.
- In the scripted runner on 2026-11-18, 94 % of the search time was the evaluation of edges: the footprint check took 7.2 s, and the ρ and cost values took 4.7 s, of 13.5 s for 72 searches.
- The first search of a run takes 4.5 s to 4.7 s. The later searches took 1.42 s or less.

## 2. Graph cache

Keep the edges that a search evaluated, with their costs, for the next searches. A new search then evaluates only the edges that it did not see before.

- On 2026-11-18 in the scripted runner, 35 % of the node expansions (11019 of 31168) had the same node and the same speed as an earlier expansion.
- Condition: the cost of an edge must not depend on other conditions of the planning, the control, the perception, or the simulation. With the full perception data, the length, the weight, and the passability of an edge do not change, if the edge is fully in the perception map.
- If the cost function changes, the cached costs are not correct. Then calculate them again.
- Examine these items first: an edge near the border of the crop, the start exemption at the search start, and the check speed of the search.
- The edge loop is `successors` in `vendor/basic-simulation-planner/ssp/search.py`. A change there is a change to `vendor/`. Write it in [vendored-code.md](vendored-code.md).

## 3. Questions for the author of the PRMM data

Open question 8 of [status.md](status.md). On 2026-11-18, the user selected `ccw_from_x` as the default. The answers to questions 1 to 3 can confirm this decision.

1. A vehicle reads the channel h = 0°. In which direction does it face: to a larger column (+x) or to a larger row (+y)?
2. When h increases, does the vehicle turn from +x to +y, or from +y to +x?
3. Is row 0 of the grid at y = 0 (at the bottom), or at the top as in an image?
4. Why do the data of h = 0° and h = 180° differ? Does ρ depend on the direction of travel (forward or backward on the same line)? The planner uses the heading modulo 180°.
5. Why is there no channel at h = 120°?
6. Which point of the vehicle is at the center of the cell: the rear axle, the center of the vehicle, or another point?
7. Does the PRMM put the lowest point of the underbody at the height of the wheel centers (assumption A1 of `prmm-generation.md`)? The repository does not have this document.

## 4. Level7 data in the loop

Done on 2026-11-18. Open question 10 of [status.md](status.md) gives the decision and the runs.

## 5. Maps of 1 km × 1 km

Partly done on 2026-11-19. The maps are in `maps/level7/` and `maps/env1km/` ([data.md](data.md), "Maps of 1 km × 1 km"). Their worlds have no visual mesh. The Level7 map operates in the loop and in the sweeps. These items stay open:

- The routes of `env1km` can start where the vehicle cannot move forward (`INFO.md` of the map). Make a check that keeps only the routes with a forward plan from the start.
- The Gazebo window shows no terrain in the worlds of the 1 km maps. A coarser visual mesh can show it.
- The tree trunks are not in the heightmaps. The author of the data has a mask of the trunks.

The text below is the plan of 2026-11-18.

- On 2026-11-18, Gazebo loaded a test heightmap of 10001 × 10001 cells (1 km, 0.1 m) in 1.5 s with 541 MB. The time for each step was the same as on 100 m ([status.md](status.md)).
- `terrain_to_world` writes a visual mesh with all cells. At 0.1 m, the mesh of 1 km has about 20 GB. A world for the runs of a sweep needs no visual mesh. The Gazebo window needs a coarser mesh.
- The cache of the PRMM of 1 km at 0.1 m has about 5.3 GB. The pages of a crop are rows of the full map. A cache in tiles or in float16 needs less memory.

## 6. Time of the nodes in each tick

Partly done on 2026-11-19: the perception stub sends only the bounds of the crop. With `window_m` 60, the nodes then took 41 ms to 44 ms of each tick, not 189 ms to 200 ms ([status.md](status.md)). The other items stay open.

On 2026-11-18, the nodes took 42 ms to 67 ms of each tick on Level7, but the searches took 7 ms on average. Examine these items:

- The bridge of `/clock` used 7 s of CPU time in a run of 58 s. No node of the loop uses `/clock`.
- The perception stub sends a crop of 12 channels each tick.
- The planner used 16 s of CPU time outside the searches in a run of 58 s.

## 7. Harness for parameter sweeps

Done on 2026-11-19. [sweeps.md](sweeps.md) gives the sweep runner, the two modes, the frontier, and the metrics. The first sweep `l7_fixed_hard3` (648 runs) started on 2026-11-19 at 01:27.

## 8. Tilt check

Started on 2026-11-19. The plan is in [tilt-plan.md](tilt-plan.md). Done: the slope layer, the tilt margin, the tilt check in the planner, the metrics, the `tilt` colors of the recording worlds, the route search (`lattice_loop.route_search`). To do: the tilt-table test in Gazebo (tilt-plan.md, Section 9.1), and the crest term (Section 11).
