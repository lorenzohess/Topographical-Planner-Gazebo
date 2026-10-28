# Static Simulation Planner: Plan

A state-lattice local planner on Passability Ratio Mobility Maps (PRMMs), run in a static simulation harness with no vehicle in the loop. It has two jobs:

1. **Understand**: pause anywhere and see the lattice search: the graph overlaid on the bird's-eye view, and how edge costs are summed.
2. **Benchmark**: verify it avoids obstacles, show it exploits heading-dependent passability, and show a single risk knob trades path efficiency against passability margin.

Status: **v1 implemented 2026-09-30** (M0–M6; M7, the grid A* baseline, not started). See §13 for what was built, the results, and where the implementation departs from this plan. How to run: `README.md`.

---

## 1. Sources read

| Source | What it gives this plan |
|---|---|
| `../simran-data-processing/prmm-generation.md` | ρ = terrain radius / mobility radius; `min` fusion; the Fan Eq. (11) worst-heading map; the heading-dependent share (15.27% of terrain_0100) |
| `../simran-data-processing/prmm-format.md` | Array keys, index convention, censoring at the 5.0 m clip, missing 120°, what not to decide alone |
| `../simran-data-processing/terrain-source.md` | Heightmap and bump mask for a viewer; every ρ < 1 cell is within 1 m of a rock |
| `../prmm-tools/README.md`, `prmmlib` | Loader API; prmmlib refuses headings it doesn't have, so interpolation must live here |
| `../terrain-prmm-data/README.md` | Sanity numbers for terrain_0100 |
| `../state-lattice-viz/plan.md` | Nav2 lattice generator design choices, and the finding that Nav2's pruning is not a decomposition test (§8 there) |
| Nav2 `nav2_smac_planner` (C++) | Search, traversal cost, validity check and parameter defaults to copy (§6) |

Facts from those that shape the design:

- **Data:** `prmm-tools/.stage/data/prmm/terrain_0100/`. 1000 × 1000 cells at 0.1 m, so **99.9 m × 99.9 m** (confirmed as the intended dataset). Headings **0, 30, 60, 90, 150, 180°**; 120° is missing. `array[row = y/0.1, col = x/0.1]`, cell (0, 0) centred at the origin.
- **Censoring:** ρ is capped at 3.39 (longitudinal) and 9.37 (lateral) by the 5.0 m clip; 82% of longitudinal cells sit at the cap. Values above the cap can't be ranked.
- **Provisional channel:** ρ_lr depends on the placeholder track width `t_b` = 1.2 m.
- **Multi-heading:** the worst-heading map (min over headings and both axes) is passable on 80.05% of terrain_0100. 15.27% of cells are **heading-dependent**: passable from some headings only. Those cells are what the planner exploits.

---

## 2. Vehicle and operating point

MRZR geometry is in `README.md`. Derived for the planner:

| Quantity | Value | Source |
|---|---|---|
| Speed v | 20 km/h = 5.56 m/s | Given |
| Friction μ | 0.7 **(confirm)** | "On-road" given; 0.7 is a typical dry-asphalt value, my assumption |
| Friction-limited turning radius | R_μ = v² / (μg) = **4.49 m** | Lateral acceleration ≤ μg |
| Max steering angle δ_max | 20° | README |
| Steering-limited turning radius | R_δ = L / tan δ_max = **5.61 m** | Bicycle model |
| **Minimum turning radius** | R_min = max(R_δ, R_μ) = **5.61 m** (steering binds) | Feeds the lattice generator |

Speed is used only for R_min and for time metrics; there are no dynamics.

---

## 3. Architecture

Python, reusing `prmmlib` for loading and the Nav2 generator for primitives.

```
static-simulation-planner/
  README.md                vehicle parameters (ground truth for this repo)
  plan.md
  config/
    vehicle.toml           geometry, v, μ, δ_max -> derived R_min (printed, never hand-edited)
    lattice.toml           Nav2 generator inputs (turning_radius derived, grid_resolution, headings, ...)
    costfield.toml         map source, heading interpolation, thresholds
    planner.toml           search + cost weights (Nav2 names where they exist)
    sim.toml               step, replan policy, window, goal tolerance
    scenarios/*.toml       deterministic scenarios; random mode = seed + sampler settings
  ssp/
    vehicle.py             R_min derivation
    lattice.py             run Nav2 generator -> cache output.json keyed by config hash; motion table
    costfield.py           PRMM -> ρ̃(x, y, ψ) for the chosen map source (§4)
    cost.py                edge validity + edge cost + risk knob (§5)
    search.py              A* over lattice nodes; records a search trace (§6)
    heuristic.py           2D cost-to-go over the whole map + distance heuristic
    sim.py                 step / replan loop (§7)
    scenarios.py           synthetic PRMM generator + seeded random start/goal (§9)
    metrics.py, bench.py   benchmark runner -> CSV + resolved-config snapshot
    viz/                   debug viewer (§8)
  tests/
```

**Config:** TOML, read with the stdlib `tomllib`. Every run writes the fully resolved config, seed, git hash and Nav2 generator commit next to its results, so any number can be traced to its settings.

**Seam for other planners:** the harness calls `plan(costfield, start, goal, trace) -> path`. A plain grid A* later only needs that signature. It isn't built now.

---

## 4. Cost field: from the PRMM to ρ̃(x, y, ψ)

Two map sources, selected in `costfield.toml`:

| `map_source` | ρ̃ | Meaning |
|---|---|---|
| `worst` (default) | min over the data headings of min(ρ_lg, ρ_lr) | Fan Eq. (11) as a margin. Heading-independent. Planning to ρ̃ ≥ τ with it is safe at **any** heading. |
| `heading` | min(ρ_lg(ψ), ρ_lr(ψ)), with each channel interpolated in ψ | Heading-aware. Lets the planner cross cells that are passable only at some headings. |

**Heading interpolation** (`heading` source):

- **Heading convention:** ψ = 0° points "up" on screen. prmmviz renders world +y upward (`layers.py` flips PNG rows "so world +y renders upward"; columns are +x to the right), so ψ = 0° is **+y**. Whether ψ increases clockwise (90° = +x) or counter-clockwise (90° = −x) is still open (Q3). The lattice's own heading (Nav2: 0 rad = +x, counter-clockwise) must be converted, and a test must pin the conversion.
- **Direction symmetry (decided):** vehicle headings 180–360° reuse the data at ψ mod 180.
- **Linear per channel, then fuse:** interpolate ρ_lg and ρ_lr separately between the neighbouring data headings, then take the min. This matches prmmlib's rule that fusion happens at query time.
- **The 90–150° gap (decided):** there's no 120° data, so linear interpolation spans 60° there. Approved for this planner (the `prmm-format.md` §5 directive predates it). A `conservative` mode (min of the two neighbours) stays available for comparison.
- **Implementation:** keep the 12 arrays (48 MB) resident and interpolate per sample on the fly, vectorised over a primitive's samples. No per-heading precomputed maps are needed.

**Where ρ is sampled (Q7):** ρ is a vehicle-level quantity (the mobility radius already folds in wheelbase and track), so I propose sampling it along the vehicle reference path only, with no footprint sweep. Which vehicle point ρ refers to is undocumented.

---

## 5. Edge validity, edge cost, and the risk knob

A primitive applied at a node gives samples k = 1…n at spacing Δs ≈ 0.1 m, with pose (x_k, y_k, ψ_k), where ψ_k is the heading along the curve, not the node's bin. Let ρ_k = ρ̃(x_k, y_k, ψ_k).

**Thresholds:**
- τ_safe: at or above this, a cell carries no risk cost. 1.5 **(confirm; you mentioned 1.5 or 2, Q6)**.
- τ_min: the most any risk setting may accept. 0.9 **(confirm)**.

**Risk knob λ ∈ [0, 1]:**
- Lethal threshold τ_lethal(λ) = τ_safe − λ (τ_safe − τ_min). If any ρ_k < τ_lethal, the edge is invalid.
- Penalty φ(ρ) = clamp((τ_safe − ρ) / (τ_safe − τ_min), 0, 1)^p: 0 at τ_safe and above, 1 at τ_min.
- Edge cost C = Σ_k Δs · (1 + w · φ(ρ_k)), times Nav2's turn penalties (§6).

**Properties:**
- **λ = 0 is the no-risk case:** τ_lethal = τ_safe, and every allowed sample has φ = 0. The planner reduces to binary obstacles plus path length, as you asked.
- **Raising λ admits cells down to τ_min,** priced by w. Proposed defaults: w = 4, p = 1 **(confirm)**. So λ decides what is *allowed*, and w decides how reluctant the planner is to use it.
- **Censoring is irrelevant here:** φ saturates at τ_safe, which is below both caps (3.39, 9.37), so every censored cell costs the same. That's correct, because they can't be ranked.
- **Not a probability:** φ is a cost shape, not a probability of passing (README.org's "stochasticity" remains out of scope).

**The four configurations** (map source × λ):

| | λ = 0 | λ > 0 |
|---|---|---|
| `worst` | **Baseline**: provably safe, binary | Risk on the conservative map |
| `heading` | **Heading-exploitation check** (wall with a hole, §9) | Full planner |

**How this differs from Nav2:** Nav2 charges a primitive `length × (1 − retrospective_penalty + cost_penalty × max_cell_cost / 252)`, using the **max** cost over the primitive's samples, which are checked only every √2 cells (`node_lattice.cpp` `isNodeValid`, `getTraversalCost`). We integrate along every sample instead, because ρ varies with heading along the curve. Keeping `max × length` as a switchable mode would reproduce Nav2's behaviour for comparison.

---

## 6. Search (ported from Nav2 SMAC lattice)

Copied in behaviour, re-implemented in Python:

- **Nodes and successors:** nodes are (i, j, heading bin); successors are the primitives keyed by the node's bin; end node = node + the primitive's end cell (`node_lattice.cpp` `getNeighbors`).
- **Reverse:** `allow_reverse_expansion` = false by default **(confirm, Q12)**. When on, it applies the opposite bin's primitives driven backwards, with a reverse penalty.
- **Penalties** (Nav2 defaults from `smac_planner_lattice_impl.hpp`): `non_straight_penalty` 1.05, `change_penalty` 0.05, `reverse_penalty` 2.0, `retrospective_penalty` 0.015.
- **Iteration and time caps:** `max_iterations` 1e6 and `max_planning_time` 5 s, both logged when hit.
- **Heuristic:** h = max(h_2D, h_dist). This is admissible when C ≥ length, which §5 guarantees:
  - h_2D is a Dijkstra cost-to-go over the whole map, computed once per scenario since the map is static. On the `heading` source it must use the **most permissive heading per cell** (max ρ̃ over ψ) to stay a lower bound.
  - h_dist is the Dubins distance, or Euclidean in v1.
- **Not ported in v1:** analytic expansion (the Dubins/Reeds-Shepp shot to the goal) and the path smoother.

**Local window:** search is limited to a W × W window around the vehicle (30 m **(confirm, Q11)**).
- If the goal is inside the window, A* plans to it.
- Otherwise, nodes on the window boundary act as pseudo-goals with terminal cost h_2D, and A* returns the best one. That gives a local plan that still heads the right way globally.

**The lattice:** the Nav2 generator (`lattice_primitives`, unmodified) with turning_radius = R_min = 5.61 m, 16 headings, ackermann, distinctness 0.9, **grid_resolution = 0.1 m** to match the PRMM, and **stopping_threshold = 8** (Nav2 ships 5).

**Why the threshold matters.** Measured 2026-09-30, R = 5.61 m:

| grid_resolution | stopping_threshold | Primitives | Turns from 0° / 90° | Length | Time |
|---|---|---|---|---|---|
| 0.1 m | 5 (Nav2 default) | 32 | **none** | 1.8–2.6 m | 0.5 s |
| 0.1 m | 8, 10, 12, 16 (identical sets) | 56 | ±26.6° | 1.8–3.7 m | 1.5–4.7 s |
| 0.25 m | 5 → 8 | 56 → 72 | ±26.6° | up to 7.2 m | 0.6–2.2 s |
| 0.5 m | 5 or 8 (identical) | 56 | ±26.6° | 2.0–5.7 m | 0.6–0.8 s |

The generator searches outward in square rings of candidate end points and stops after `stopping_threshold` consecutive rings add nothing.
- Its first ring comes from R × the smallest heading gap anywhere (18.43°, between 26.57° and 45°): ring 18 at 0.1 m. The straight primitive is accepted there.
- From an axis-aligned heading the smallest turn is 26.57°, whose end point is about R sin 26.57° = 2.5 m away: ring 25.
- Rings 19–24 (at least six) are empty, so with a threshold of 5 the search stops before any turn from 0°, 90° or 180° becomes feasible.

**Rule of thumb:** stopping_threshold > R (sin θ₁ − Δθ_min) / grid_resolution, where θ₁ = 26.57° and Δθ_min = 18.43° (16 headings). That gives ≈ 7 here, ≈ 6 at R = 4.49 m (where 5 also failed), and ≈ 1.3 for Nav2’s own 0.5 m / 0.05 m defaults, which is why they're fine. The 0.25 m row shows a higher threshold can also add primitives beyond the first turns. So M1 checks the set, not just the threshold.

**Consequences of 0.1 m:**
- Lattice nodes coincide with PRMM cells, so no resampling decisions are needed.
- A 30 m window holds 300 × 300 × 16 = 1.44 M states, 25× more than at 0.5 m. If Python replans are too slow, the 0.5 m lattice (with costs still sampled every 0.1 m) is the fallback. It's a config change, since our port decouples lattice spacing from cost sampling.
- Heading changes of 45° or more take two or more primitives (there's no single 0° → 45° primitive at 0.1 m).
- Known limitation: Nav2's pruning keeps every state reachable but not every motion (`../state-lattice-viz/plan.md` §8). The benchmark records the lattice used.

---

## 7. Simulation loop

The loop repeats until the goal is reached or a stop condition fires:
1. Plan from the start state.
2. Advance the vehicle 0.1 m along the plan (`step_m`), with no dynamics.
3. Replan.

**The replanning start state.** After 0.1 m the vehicle is usually partway along a primitive, between heading bins. Options:
- (a) **Nav2's approach:** keep x, y continuous and snap the heading to the nearest bin. The heading error is up to half a bin (11.25° at 16 headings), so plans can jitter.
- (b) Replan only at primitive boundaries. This changes the replan rate you specified.
- (c) **Commit to the current primitive:** replan every 0.1 m, but start the search at the end of the primitive being executed. The start is always a lattice state, and the committed stretch is at most one primitive. **Recommended.**

**Stop conditions:** reached the goal (position tolerance 0.5 m and heading tolerance 1 bin **(confirm)**); no path; oscillation (no progress in h_2D over N replans); step cap.

**Cost:** about 1000 replans per 100 m. In pure Python each replan may take seconds, so `replan_every_m` is configurable, and every replan's planning time is reported. If it's too slow, the fix is vectorising edge costs first, then Numba; porting to C++ is out of scope.

---

## 8. Visualisation

**Recommended: our own debug viewer,** a browser page served by a small Python server, like `state-lattice-viz`. prmmviz can render a path, but not search internals, and it wasn't built for fast redraws.

**Layers:** ρ̃ worst, ρ̃ at a chosen heading, the heading-dependent mask, heightmap hillshade, bump mask. Colours use a diverging scale anchored at ρ = 1, like the PRMM figures.

**Simulation:** vehicle, executed trail, current plan, committed segment. Play, pause, step, and "step one replan".

**Paused, for any replan:**
- The search tree: expanded nodes coloured by expansion order or by g, and the open list.
- An **expansion replay** that steps through the A* pops.
- **Click a node:** g, h (h_2D vs h_dist, which one won), f, parent edge.
- **Click an edge:** a table of its samples (x, y, ψ, ρ_lg, ρ_lr, ρ̃, φ, the term Δs(1 + wφ)) with a **running sum** that steps sample by sample to the edge cost, then the turn penalties, then g.

**prmmviz sink (optional):** `PUT /api/path/{name}` with the executed path's cells (and `PUT /api/vehicle`), so results can also be checked in the team's standard viewer. It can't show synthetic scenarios unless they're added to its dataset (Q9).

---

## 9. Scenarios and benchmark

**Deterministic scenarios.** Synthetic PRMMs are written in the real `.npz` + `.json` format, so the same loader reads them:

Only two scenarios for now.

| ID | Map | Checks |
|---|---|---|
| W | **Wall with a hole:** the wall is impassable at every heading; the hole is impassable except near the heading perpendicular to the wall | `heading` goes through the hole at a permissive heading; `worst` goes around the wall or fails. Put the wall so the permissive heading lies in well-sampled data (0° or 90°), not in the 90–150° gap. |
| B | Risk band: a strip at ρ = 1.2 (below τ_safe, above τ_min) with a long detour around it | Sweeping λ: the path crosses the band once λ admits 1.2. Length should fall and minimum ρ should fall, monotonically. |

**Random mode (proposed, Q14):** a seed jitters each scenario's start pose, goal and obstacle placement within ranges set in the scenario file. The same seed must give identical results. Deterministic mode uses the scenario file as written.

**Metrics per run:**

| Category | Metrics |
|---|---|
| Outcome | Success; failure reason |
| Path | Executed length; time at 20 km/h; summed heading change |
| Safety, scored against the **heading-aware ground truth** regardless of the planner's map source | Minimum true ρ; length with true ρ < 1; length with true ρ < τ_safe |
| Exploitation | Length on cells where ρ_worst < τ but ρ_heading(ψ) ≥ τ |
| Compute | Replan count; planning time (mean, p95); expansions per replan |

**Headline benchmark:** for each mode, run W and B (deterministic, plus N seeded variants), then sweep λ and plot length vs minimum true ρ. The claim to show is that λ trades efficiency for margin monotonically and degenerates to the baseline at λ = 0.

---

## 10. Lifecycle

| Milestone | Deliverable | Verified by |
|---|---|---|
| M0 | Repo skeleton, configs, R_min derivation, README update | R_min printed from config; unit test of the formulas |
| M1 | MRZR lattice via the Nav2 generator, cached | Load it in `state-lattice-viz`; assert every heading has a left and a right turn (the threshold failure in §6) |
| M2 | Cost field + synthetic scenario writer | Interpolation tests (at data headings it returns data exactly; ψ mod 180), threshold tests, prmmlib loads the synthetic maps |
| M3 | Single-shot lattice A* + trace | W by hand, in the viewer's static mode |
| M4 | Simulation loop + metrics | W and B end to end; determinism test on a seed |
| M5 | Viewer: pause, tree, cost inspector; prmmviz sink | Demo |
| M6 | Benchmark runner, λ sweep, report | Monotonicity on B; baseline equivalence at λ = 0 |
| M7 | Grid A* baseline through the same harness | Same metrics table |

---

## 11. Known limitations (by design)

- No dynamics or tracking error. The path is followed exactly.
- Static, fully known map; "local" means only the search window.
- Nav2's lattice is heading-continuous but not curvature-continuous, and its pruning isn't complete up to equivalence.
- The ρ semantics inherit the PRMM's assumptions A1–A5 (`prmm-generation.md`), including the placeholder track width.

---

## 12. Questions (as of the brainstorm; §13 has the current state)

**Answered 2026-09-30:** δ_max = 20°, so R_min = 5.61 m (Q1). ψ = 0° is screen-up = +y (Q3, partly). ψ mod 180 for headings 180–360° (Q4). Interpolating across 90–150° is fine (Q5). 99.9 m is the right terrain (Q8). Lattice resolution: 0.1 m with stopping_threshold 8 (Q13, §6). Scenarios: wall and risk band only.

**Open:**

2. **μ = 0.7 for "on-road"?** It no longer affects R_min (steering binds), only the friction check.
3. **Heading direction of increase:** is ψ = 90° toward +x (clockwise, compass-style) or −x (counter-clockwise)? A curvature-vs-ρ test on terrain_0100 was inconclusive: every direction correlates at 0.43–0.47.
6. **τ_safe:** 1.5 or 2? And τ_min = 0.9?
7. **Which vehicle point does ρ describe,** and is sampling it along the reference path (no footprint sweep) correct?
9. **Synthetic scenarios in prmmviz:** add them to `terrain-prmm-data` so prmmviz can load them, or keep them only in our viewer?
10. **Nav2 code:** vendor a pinned copy of `lattice_primitives` into this repo (Apache-2.0, with attribution), or reference the `ext.d/navigation2` clone by path in `lattice.toml`?
11. **Window size and goal tolerance:** 30 m window, 0.5 m and 1 bin?
12. **Reverse:** allow it (MRZR can reverse) or keep forward-only for v1?
14. **Random mode:** is seeded jitter of the two scenarios what you meant by random mode, now that terrain_0100 scenarios are out?

---

## 13. Implementation (v1, 2026-09-30)

**Decided since the brainstorm:** ψ increases clockwise, so lattice θ (Nav2: 0 = +x, counter-clockwise) maps to ψ = 90° − θ. τ_safe = 1.5, τ_min = 0.9. Scenarios: terrain_0100 (two corner-to-corner runs; the main test), `wall_door`, `risk_band`. Random maps are tabled. Friction is a per-cell μ grid on the PRMM grid, built from scenario patches (rect, circle, polygon), exportable to PNG and shown as a viewer layer.

**Built:**

| Piece | Where | Notes |
|---|---|---|
| Configs | `config/*.toml`, `config/scenarios/` | Every run stores its resolved config; `--set section.key=value` overrides |
| Lattice | `ssp/lattice.py` | Nav2 generator, unmodified (reached via a `.pth` file, not vendored). R = 5.61 m, 0.1 m, 16 headings, stopping_threshold 8: 56 primitives, 1.8–3.7 m, a left and a right turn at every heading |
| Cost field | `ssp/costfield.py` | §4–5 as planned, plus the friction check v² κ ≤ μ g per cell |
| Heuristic | `ssp/heuristic.py` | Whole-map 8-connected Dijkstra at the most permissive heading, divided by 1.0824 so it never overestimates; max with Euclidean |
| Search | `ssp/search.py` | Lattice A* with Nav2's successor rule and turn penalties; the local window's exits are terminal nodes |
| Simulation, metrics | `ssp/sim.py` | Commit to the current primitive, replan at its end node, record every 0.1 m |
| Synthetic maps | `ssp/synth.py` | Written in the real PRMM format; prmmlib loads them unchanged |
| Viewer | `ssp/server.py`, `web/` | Layers, playback, search-tree replay, per-cell cost inspector, prmmviz export |
| Benchmark, tests | `ssp/bench.py`, `tests/` | 14 tests: conventions, lattice, interpolation, λ = 0, friction, heuristic bound, scenarios, determinism |

**Departures from the plan, with reasons:**
1. **Every crossed cell is checked,** not just Nav2's poses (about one per cell). A diagonal path can clip a cell corner between poses; with pose sampling, a λ = 0 run crossed 0.1 m of true ρ < 1. The primitive is resampled every 1 cm, and each cell it crosses is costed by the length inside it. Consecutive edges partition the path exactly. Nav2 checks even less (every √2 cells).
2. **Window 60 m, not 30 m.** At 30 m, one terrain_0100 run on the worst map committed into a pocket that a 5.6 m turning radius can't leave: no path at step 76. The 2D heuristic can't see kinematic dead ends beyond the window. At 60 m all runs succeed, with p95 plan time ≤ 0.4 s. A whole-map window hits the expansion cap on one run.
3. **Plan once per node.** Replanning every 0.1 m from the same committed node, on a static map, returns the same plan, so the sim plans at each node and records every 0.1 m step for playback.
4. **Change penalty only between two arcs.** Nav2 also applies it after a straight whose `left_turn` flag defaults to true, which penalises right turns but not left.
5. **No `retrospective_penalty`.** It makes edge cost < length, which would make the heuristic overestimate.
6. **Reverse not implemented** (Q12).

**Results** (`python -m ssp bench …`; length in m; "unsafe" = length at true ρ < τ_safe; "heading-only" = length on cells unsafe on the worst map but safe at the heading driven):

| Scenario | worst, λ 0 | heading, λ 0 | Notes |
|---|---|---|---|
| terrain_0100 SW→NE | 129.7 | 118.7 (8.4 heading-only) | 0 unsafe in both |
| terrain_0100 NW→SE | 151.5 | 119.5 (12.6 heading-only) | 0 unsafe in both |
| wall_door | 103.2 (round the end) | 43.4 (through the door, 1.1 heading-only) | Enters the door at ψ ≈ 19°, ρ = 1.57 |
| risk_band | 102.7 | 102.7 | At λ ≥ 0.5: 39.6 m straight across, 8.1 m unsafe, min ρ 1.2 |

- λ has no effect in heading mode on terrain_0100 at w = 4: no risky cell is worth its penalty.
- In worst mode, path length isn't monotone in λ (129.7, 135.4, 132.4 m). The planner minimises cost, not length, and replans with a local horizon.
- The risk band is a single ρ value, so the λ sweep is a step at λ = 0.5 (where τ_lethal reaches 1.2).

**Still open:** Q2 (μ = 0.7; it only matters for the friction check now), Q7 (which vehicle point ρ describes; we sample the reference path only), Q9 (synthetic maps in prmmviz: not added; the viewer's prmmviz export is terrain-only), Q12 (reverse).

### 2026-10-01 additions

- **Reverse** (`planner.allow_reverse`, default off; `reverse_penalty` 2.0 from Nav2). From bin k, the planner also applies bin k + N/2's primitives driven backwards, so the child faces the primitive's end bin + N/2. PRMM data is ψ mod 180, so ρ along a reverse move equals ρ forwards. On terrain_0100 NW→SE (worst map, 30 m window), reverse turns the dead end into success: 140.1 m, 4.9 m reversing, 4 gear changes, 0 m below τ_safe.
- **Wall test 2, `wall_door_diagonal`:** the door is an obstacle at every data heading except ψ = 60. Heading-aware: 45.3 m through the door at the 45° lattice heading (ρ 1.95, interpolated from the 60° data); worst map: 95.1 m around the wall's end. Interpolation widens "one heading" to about 40–80° at τ_safe = 1.5.
- **Wall test 3, `wall_doors_risk`:** doors at ρ 1.0 (on the straight line), 1.2 and 1.4 (farthest), plus a no-risk gap. Measured: λ ≤ 0.1 → gap, 137.7 m; 0.2–0.4 → ρ 1.4 door, 79.9 m; 0.5–0.7 → ρ 1.2, 51.2 m; ≥ 0.85 → ρ 1.0, 39.6 m.
- **Heading in edge cost:** already in place since v1. Every cell an edge crosses is costed at the heading driven through it, each axis interpolated linearly between data headings.
- **Viewer:**
  - Vehicle drawn as its wheel envelope around the rear-axle reference, with a front marker.
  - Global goal (magenta, labelled), local goal (orange diamond, with earlier local goals as dots), local plan in orange, reverse segments dashed.
  - Legend with colour bars for the tree colouring and the ρ layer.
  - Map-source explanation; the heading-aware source switches the layer to "ρ at the vehicle's heading", which follows playback.
  - "Compare with λ = 0": the no-risk run's full path (dashed purple), and at each replan the λ = 0 plan from the same node (solid purple), with a note when λ = 0 has no plan from there.
- **Server memory:** caches capped (3 worlds, 6 runs; runs are dropped with their world). Flat at about 350 MB over 10 terrain runs; unbounded caches had grown until the process was killed.
- **Tests:** 18, adding reverse (dead-end escape, successor heading) and both new wall tests.

**Open questions from this round:**
1. **Footprint:** body dimensions aren't documented. The viewer draws the wheel envelope (front L + r, rear r, width t_b + w_t) around the rear axle, the bicycle-model reference. Is the rear axle also the point ρ describes (Q7)? If ρ refers to the vehicle centre, the path should be shifted by L/2.
2. **Reverse default:** off, so the benchmark numbers above stay comparable. Should it be on for the MRZR, and is Nav2's ×2 penalty right?
3. **Wall test 2:** with linear interpolation, the "one passable heading" covers about 40–80°. Is that the intended demo, or should that test use `heading_interp = "conservative"` (about 60° only)?
4. **λ = 0 comparison from risky spots:** once the risky run has entered cells λ = 0 forbids, λ = 0 has no plan from there, and the viewer says so. Should it instead plan from the nearest node λ = 0 allows?
5. Still open from before: μ = 0.7, synthetic maps in prmmviz.
