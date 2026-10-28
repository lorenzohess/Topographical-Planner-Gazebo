# Basic Simulation Planner

A state-lattice local planner on Passability Ratio Mobility Maps, run in a basic simulation harness: no vehicle in the loop, no dynamics. The vehicle is moved by 0.1m along the plan and the planner replans. 

## Install

Clone the Nav2 Github repo from `https://github.com/ros-navigation/navigation2.git`.

## Run

```bash
./setup.sh                                   # .venv + links to prmmlib, the Nav2 generator, PRMM data
.venv/bin/python -m ssp serve                # viewer: http://127.0.0.1:8770
.venv/bin/python -m ssp run wall_door --set 'costfield.map_source="heading"'
.venv/bin/python -m ssp bench risk_band wall_door terrain_0100_sw_ne --lambdas 0 0.5 1
.venv/bin/python -m ssp layers terrain_0100_sw_ne    # PNGs: rho per heading, worst, friction
.venv/bin/python -m ssp lattice              # generate/check the MRZR lattice
.venv/bin/python -m pytest -q tests
```

Before the first run, set the three paths at the top of `setup.sh`, or export them: `NAV2_DIR` (a navigation2 checkout), `PRMMLIB_DIR` (prmm-tools/prmmlib) and `PRMM_DATA_DIR` (PRMM datasets, one folder per terrain). setup.sh checks each one and writes `config/paths.toml`, which is not committed. Scenarios name a dataset relative to `PRMM_DATA_DIR`.

Settings live in `config/*.toml`. Any key can be overridden per run with `--set section.key=value`. Scenarios live in `config/scenarios/`:
- `terrain_0100_sw_ne`, `terrain_0100_nw_se`: the main test, corner to corner on terrain_0100.
- `wall_door`: a door passable only straight through (ψ = 0/180).
- `wall_door_diagonal`: a door that is an obstacle at every data heading except ψ = 60, so it must be crossed diagonally.
- `wall_doors_risk`: three doors of decreasing risk farther from the straight line, plus a no-risk gap. λ picks the door.
- `risk_band`: one band at ρ = 1.2. Friction patches are defined per scenario (`[[friction.patch]]`: rect, circle or polygon) on the PRMM grid.
- `lateral_limits`: open ground with a μ = 0.3 patch on the turn and a μ = 1.0 patch where rollover binds before sliding. Shows the lateral feasibility checks.

Viewer: run a scenario, then scrub the steps or step through replans. To compare two runs, open "Dual pane" (`/dual.html`): two viewers side by side, each with its own settings and run. "Link view and playback" (on by default there) keeps their pan, zoom and step together; equal steps are equal distances driven (0.1 m each). It links ordinary tabs too. "Panel" hides the settings to widen the map. "Compare with λ = 0" also draws the no-risk planner's full path and, at each replan, the local plan it would choose from the same spot. "Allow reverse" enables Nav2-style reverse primitives (×2 cost). The search tree of the active plan can be replayed expansion by expansion. Click a node to see its g, h and the cost of the edge into it, cell by cell, with a running sum. Map layers: worst ρ, ρ at any heading, heading-dependent cells, cells lethal at every heading, friction.

Lateral feasibility (`config/costfield.toml`; models numbered as in `../lit-review/vehicle-dynamics/presentation/slides.tex`):
- **Geometric check**, model 1a (kinematic, Ackermann) or 1b (steady-state, Wong Eq. 5.17 at the vehicle speed). On: the lattice is generated at that model's R_min and every crossed cell is checked against it. Off: the lattice is generated at `lattice.free_turning_radius_m` (3 m), tighter than the vehicle can steer.
- **Dynamic check**: rejects a cell when v²κ > min(μ g, a_y^T), i.e. the vehicle would slide (model 2) or roll over (model 3). A filter only: it never changes the lattice.
- **Dead-end check** (`planner.escape_check_m`, 30 m; 0 = off): a node on the window edge becomes the local goal only if the vehicle can get that far from it driving forward (also when reverse is allowed). Otherwise it is in a pocket the vehicle cannot turn around in at its turning radius; it is rejected, drawn as a grey ✕, and the search takes the next-best exit. The pocket is remembered for the rest of the run.
- When the goal is inside the window, only the goal ends the search, which may leave the window to reach it. Once a plan reaches the goal, the vehicle follows it to the end without replanning.
- Speed is constant (`vehicle.speed_kmh`). The metrics report the tightest turn driven, the peak a_y, and the length that would be too tight, slide or roll over, whichever checks were on. The inspector shows R, a_y and the limit per cell.

## Parameter sweeps

```bash
.venv/bin/python -m ssp sweep fixed                          # every combination, on the scenario's start and goal
.venv/bin/python -m ssp sweep random --candidates frontier   # frontier of the latest fixed sweep, 20 random pairs
.venv/bin/python -m ssp sweep random --candidates feasible   # every combination with both lateral checks on
.venv/bin/python -m ssp sweep report runs/sweep_fixed_<time> # rewrite summary.md and the figures
```

Grid (`ssp/sweep.py` GRID): allow reverse (no, yes) × risk λ (0, 0.5, 1) × window (10, 30, 60 m) × geometric check (off, on) × turning-radius model (1a, 1b) × dynamic check (off, on) × map source (worst, heading) × speed (10, 20, 30 km/h) × μ (0.3, 0.5, 0.7). With the geometric check off the lattice uses `free_turning_radius_m` and no model, so the model is swept only with it on. μ sets the scenario's background friction and `lattice.design_mu` together, so the lattice has turns that do not slide on that ground (at 30 km/h on μ 0.3 the tightest is 23.6 m). Both lateral checks off makes the planner ignore friction and is by far the slowest setting, so it runs only at 20 km/h, μ 0.7 unless `--all-unchecked`: 1656 runs. `--grid NAME=v1,v2` changes the values of a parameter (`--grid speed_kmh=20 --grid mu=0.7` for one operating point) or adds a config key; `--set` applies to every run. Default scenario `terrain_0100_sw_ne`. Frontiers and relative lengths compare settings at the same speed and friction.

- **fixed**: one run per combination, on the scenario's start and goal.
- **random**: each candidate parameter set drives the same pairs (`--pairs 20 --seed 0`): start and goal in different quadrants, at least 40 m apart, 2 m from any cell with worst ρ < τ_safe, 3 m from the edge, goal reachable on the grid of the strictest setting (λ 0, worst map); start heading towards the goal. Candidates: `frontier` (per speed and friction, successful fixed-sweep runs with both lateral checks on that no other beats on length, risk exposure and p95 planning time; repeat `--from` to combine scenarios, where a setting must reach the goal in each and lengths add up), `feasible`, `all`, or a CSV with one column per parameter (parameters it lacks are crossed with their grid values).

Output in `runs/sweep_<mode>_<time>/`: `results.csv` (one row per run: parameters, then metrics), `paths.npz` (executed path per run), `pairs.csv`, `meta.json` (resolved base config), `summary.md` and figures. Metrics are scored on the heading-aware ρ whatever map the planner used, and against every lateral limit whatever checks it used. Beyond those of a single run: **risk exposure** ∫φ(ρ) ds (the risk term of the edge cost without its weight: 0 per metre at ρ ≥ τ_safe, 1 at ρ ≤ τ_min), length tighter than model 1a and than 1b, and **plans over drive time** (replans slower than driving the primitive committed before them). Planning times are wall clock and rise when the workers (`--workers`, default 4) share the CPU.

## Vehicle Parameters

| Symbol  | Parameter                               | Value (m)                          |
|---------|-----------------------------------------|------------------------------------|
| `r`     | Tire radius                             | 0.318853                           |
| `w_t`   | Tire width                              | 0.22319                            |
| `L`     | Wheelbase                               | 2.04178                            |
| `t_b`   | Track width                             | 1.2 — placeholder                  |
| `h_g`   | Ground clearance                        | 0.26750 — unused                   |
| `a_lg`  | Half wheel-center spacing, longitudinal | 0.702037 (computed), 1.289 (paper) |
| `a_lr`  | Half wheel-center spacing, lateral      | 0.488405 (computed), 0.629 (paper) |
| `s`     | Suspension travel                       | ±0.254 — unused, see A4            |
| `δ_max` | Maximum steering angle                  | 20 degree — bicycle-equivalent or inner wheel unconfirmed (`max_steer_is`) |
| `h`     | CG height above ground                  | 0.7 — placeholder                  |
| `m`     | Mass (kg)                               | 2049.5 — placeholder, Wong Example 5.1 |
| `l_1`   | CG to front axle                        | 0.94943 (0.465 L) — placeholder, Wong Example 5.1 |
| `C_αf`, `C_αr` | Cornering stiffness, each front, rear tire (N/rad) | 38920, 38250 — placeholders, Wong Example 5.1 |

## Operating point

| Symbol | Parameter | Value | Status |
|---|---|---|---|
| `v` | Speed | 20 km/h = 5.56 m/s | Given |
| `μ` | Tire–road friction | 0.7 | Assumed "on-road" value; confirm |
| `g` | Gravity | 9.81 m/s² | |

## Derived

| Symbol | Quantity | Formula | Value |
|---|---|---|---|
| `R_1a` | Kinematic turning radius, rear-axle centre (model 1a) | L / tan δ_max | **5.61 m** |
| `K_us` | Understeer coefficient | W_f / C_αf − W_r / C_αr (Wong Eq. 5.10) | 0.016 rad (placeholders) |
| `R_1b` | Steady-state turning radius at v (model 1b) | (L + K_us v² / g) / δ_max (Wong Eq. 5.17) | 5.99 m (placeholders) |
| `a_y^T` | Rollover lateral acceleration (model 3) | (t_b / 2) / h · g (Rill Eq. 9.62) | 8.41 m/s² (placeholders) |
| `R_dyn` | Tightest turn that neither slides nor rolls over, at μ | v² / min(μ g, a_y^T) | 4.49 m at μ = 0.7 |
| Lattice radii | Nav2 sets, merged | geometric check on: R_1a or R_1b (+ R_dyn if larger); off: 3 m and R_dyn | 5.61 m by default |
| `R_v_lg`, `R_v_lr` | Mobility radii | see `../simran-data-processing/prmm-generation.md` | 1.4749 m, 0.5335 m (lateral provisional on `t_b`) |
