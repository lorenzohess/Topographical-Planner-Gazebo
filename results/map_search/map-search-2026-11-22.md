# Finding a map that shows the effect of risk: problems and actions

Summary for a slide deck, 2026-11-22. The work ran from 2026-11-19 to 2026-11-21, between the Unreal PC (this computer) and the Gazebo PC "faith". The agent on faith runs the planner tests in Gazebo. This file lists each problem, what we did, and the result, including the tests that did not help.

## Terms

| Term | Meaning |
|---|---|
| ρ (passability ratio) | R_terrain / R_vehicle for each 10 cm cell and heading. Below 0.9 is lethal, 0.9 to 1.5 is the risk band, and 1.5 or more is safe. |
| PRMM | The map of ρ for 6 headings (0, 30, 60, 90, 150, 180°) and two directions (longitudinal and lateral). |
| λ (risk setting) | λ = 0 blocks every cell with ρ below 1.5. λ = 1 accepts cells down to ρ 0.9, at a cost. |
| ρ weight | When λ is above 0, the cost per metre of band cells. |
| Wide band | Band cells at least 0.6 m from every lethal cell, so the vehicle centre can drive on them. |
| Patch | A connected area of wide band. Faith asked for patches of 25 m² or more. |
| `best_ub` | The ρ of the best heading of a cell. A cell with `best_ub` in the band is in the band for every heading. |
| Slope mask | ρ = 0 where the ground is steeper than 30°, the same rule as on the Unreal maps. |

## The goal

We want a map where the choice of λ changes the route in a clear way. With λ = 0, the vehicle must go around the risky ground. With λ = 1, it can cross. The ρ weight then sets how much risk it takes. Without such a map, the planner tests cannot show what the risk setting does.

## Result in short

- After seven attempts, the first clean result came on 2026-11-21, from a designed map with concentric ridges (`show_ridge_0001`).
- In Gazebo at μ 0.7, λ = 0 drove around (147 to 155 m), and λ = 1 crossed (120 to 129 m). A lower ρ weight gave more risk at almost the same length: 14 to 15 m of band against 0.7 to 3.4 m.
- Six more maps of this type are on faith (`showcase2_2026-11-21`), and their results are not in yet.

## Problems and actions

### 1. The existing Unreal maps show almost no effect of λ

- Problem: on Level7 and Environment_1x1km2, ρ jumps from 1.5 or more to below 0.9 in a rim of about 0.3 m. There is almost no wide band to drive on. The wide band is 0.03 % of Level7 and 0.26 % of Environment_1x1km2, and the largest patch is 6.7 m².
- What we did: we exported both full maps (1 km × 1 km at 10 cm) with their PRMMs and routes, and sent them to faith (2026-11-19). Faith then wrote a band check to measure the wide band.
- Result: this confirmed the problem and gave us a measure for the search (wide band, largest patch).
- Helped: no, for the goal. It gave the starting point and the measure.

### 2. Search of the existing datasets

- Problem: we needed maps with wide areas of band (ρ from 0.9 to 1.5).
- What we did:
  - We screened 5 777 synthetic terrains of Simran's generator from their stored radii.
  - We recomputed 24 terrains that had only 1 heading with 6 headings overnight.
  - We sent the best 98 terrains to faith (`simran_ds15sep`, `simran_batch2hard3`, `simran_singlehead6h`, 2026-11-21).
- Result: the hard tier of Dataset15Sep has a wide band of 1 to 6.3 % (median 2.8 %). But the band comes only in small patches of 9 m² or less. At first, faith saw λ = 1 drive up to 50 % shorter on these maps. That turned out to be wrong, because of problem 5.
- Helped: partly. These were the first maps with a measurable band.

### 3. Computing ρ was too slow for a real search

- Problem: the original Python code took 16.9 hours for the 1 km² Level7 map, and 997 s for one 50 × 50 m terrain. That is too slow to try many terrain types.
- What we did:
  - We sped up the original code without any change in its results (×2.4 to ×3.0).
  - We wrote a compiled copy of it (numba, with the spline library compiled from the SciPy source code).
  - We rebuilt the first three steps of Simran's terrain generator in our own script. It makes her terrains bit for bit, in 1.3 s each.
- Result:
  - One cell and heading takes 95 to 157 µs on one core, against 1.8 to 1.9 ms before.
  - A 100 × 100 m map with 6 headings takes 57 s on the desktop, against 720 s.
  - Against the original code, 0.0014 % of the cells change class.
  - This made the sweeps below possible. A sweep of 34 terrains took about 30 minutes.
- Helped: yes. All the later work depends on it.

### 4. Which generator parameters give a wide band?

- Problem: Simran's generator has many parameters (relief, fractal dimension D, number of wave directions M, blur, horizontal scale, rocks). We did not know which values give moderate ρ.
- What we did:
  - We compared the parameters and the band of 192 existing terrains (10 cm, 6 headings).
  - Then we ran a sweep: 17 variants with 2 terrains each, changing one parameter at a time from the best Dataset15Sep terrains.
- Result:
  - More blur gives more wide band. This is the opposite of our first guess, because blur turns lethal spots into band.
  - The best total relief of the map is 2.7 to 3.8 m.
  - The best fractal dimension D is 2.5 to 2.76.
  - Rocks reduce the wide band.
  - The best variant had 4 wave directions (`M_4`), with 13.6 % wide band before the slope mask and 6.3 % after it.
  - No terrain had a patch of 25 m² or more.
- Helped: partly. The band grew, but the patches stayed small.

### 5. Simran's terrains are steep, and ρ does not see slope

- Problem: in a median Dataset15Sep terrain, 25.7 % of the cells are steeper than 30° (up to 76°). ρ only measures the curvature of the ground, so it rated these steep cells as band or safe. We also made an error: the first package notes said that the maximum slope was about 10°. That number was the limit for rock placement, not the slope of the terrain.
- What we did: we applied the 30° slope mask of the Unreal maps to all synthetic PRMMs. We sent masked copies and corrected notes to faith (`*_mask30`, 2026-11-21).
- Result:
  - With the mask, the median wide band of Dataset15Sep fell from 2.8 % to 1.05 %. 46 of 82 terrains kept 1 % or more.
  - On faith, λ = 1 was then only 4 to 11 % shorter, against up to 50 % without the mask. The large effect came from cells that are too steep to drive.
  - Since then, every synthetic map gets the slope mask before a band check or a transfer.
- Helped: yes, for correct results. The maps looked worse, but the numbers became true.

### 6. Rocks make the vehicle stuck in Gazebo

- Problem: in 48 of 120 Gazebo runs, the vehicle got stuck on rocks that the PRMM rates as passable.
- What we did: we removed rocks from all later maps. A test on one terrain confirmed that rocks also hurt the band: with rocks, the wide band was 6.0 %, and without rocks 10.7 % (before the slope mask).
- Helped: yes, as a rule for the later maps.

### 7. The best sweep map shows only a small effect

- Problem: on `M_4` (ridge-like ground with 4 wave directions), λ of 0.5 or more drove only 7 to 14 % shorter than λ = 0.
- Reason: ρ depends strongly on the heading on this map. With λ = 0, the planner drives along the ridges, where ρ stays at 1.5 or more, so it rarely needs a long detour.
- Helped: partly. It was the cleanest result at that time, and it showed that the heading matters.

### 8. A zone where no heading escapes the band is not possible

- Problem: faith asked for a designed map. It has a rough zone where ρ is in the band for every heading (`best_ub` in the band), and a smooth ring around it.
- What we did: we tested 12 rough test tiles. The roughness was the same in all directions, and we varied its scale and height.
- Result: `best_ub` was in the band for 3.8 % of the cells or less, with a largest patch of 0.6 m². That was true even on a tile where 31 % of the cells were lethal for their worst heading.
- Reason: ρ rates a dip as safe, because the vehicle bridges it. Almost every cell has some heading along which it is not on a crest. Only the tops of bumps are in the band for all headings. A top with a radius of 2 m is steeper than 30° about 1 m from its centre.
- What we learned: a per-cell measure cannot show the effect. The vehicle cannot change its heading from cell to cell (its turning radius is at least 5.6 m). The route length for λ = 0 is the right test.
- Helped: no, but it changed the design.

### 9. The designed maps: the first clean result

- What we did: we made two maps of 250 × 250 m. Each has a rough zone of 100 m diameter in the middle and a smooth ring around it. They have no rocks, and the 30° mask removes almost nothing.
  - `show_iso_0001`: roughness that is the same in all directions.
  - `show_ridge_0001`: concentric ridges, spaced 4 m apart. Across a ridge, ρ is in the band. Along a ridge, ρ is safe. λ = 0 can cross only at 60° or more from straight across, which is a long spiral.
- Result in the planner (faith, μ 0.7, 64 scripted runs, all reached the goal):
  - Ridge map: λ = 0 took 139 to 154 m, and λ = 1 took 120 to 128 m.
  - Isotropic map: only the west-to-east route showed a large effect (181 m against 123 m). The other routes differed by a few metres.
- Result in Gazebo: 144 runs with the tilt check on. 123 reached the goal, 3 got stuck on the isotropic map, and none flipped. On the ridge map at μ 0.7:

| Setting | Route length | Distance on band cells |
|---|---|---|
| λ = 0 | 147 to 155 m (goes around) | about 0.1 m |
| λ = 1, ρ weight 4 | 124 to 129 m (crosses) | 0.7 to 3.4 m |
| λ = 1, ρ weight 0.25 | 120 to 123 m (crosses) | 14 to 15 m |

- Helped: yes. λ sets whether the vehicle crosses, and the ρ weight sets how much risk it takes at almost the same length. It is the first map where both settings show clearly. The ridge map also has wide-band patches up to 251 m², with 23 patches of 25 m² or more.

### 10. At lower friction (μ 0.5), the ridge map is not clean

- Problem: at μ 0.5, every setting drove the same 163 m on one route. On the other routes, some runs ended in `no_progress`.
- What we did: we added a friction limit to our route estimate. At μ 0.5, the steepest slope that the vehicle can climb is atan(0.5) = 26.6°.
- Result: the ridge flanks of `show_ridge_0001` reach 29.5° near the centre. The limit blocks 9.3 % of the zone in rings. In our estimate, the λ = 1 route then grows from 125 m to 151 m, close to the 177 m of λ = 0. This fits faith's result, but faith has not confirmed its friction check yet.
- Helped: yes, it gave the likely cause and the fix for the next maps.

### 11. More ridge maps (sent 2026-11-21, results pending)

- What we did: we made six maps that stay at about 25° of slope or less. They work at μ 0.5 too.

| Dataset | Layout | Ridge spacing | Notes |
|---|---|---|---|
| `show_ridge_0002` | concentric, 250 m map | 3 m | strong barrier |
| `show_ridge_0003` | concentric, 250 m map | 4 m | strong barrier |
| `show_ridge_0004` | concentric, 250 m map | 5 m | weaker barrier: λ = 0 can cross at 30° |
| `show_ridge_0005` | concentric, 450 m map, zone radius 100 m | 4 m | longer routes: estimate 342 m for λ = 0 and 220 m for λ = 1 |
| `show_stripe_0001` | straight band 60 m wide across the map | 4 m | ridges parallel to the band, no way around |
| `show_stripe_0002` | straight band 60 m wide across the map | 4 m | ridges at 45° to the band |

- What we learned: at a fixed maximum slope, wider ridge spacing gives larger crest radii. A spacing of 6 m gives no band at 25° or less. Strong barriers need a spacing of about 4.5 m or less.

## Tests that did not reach the goal, and what each one taught us

| Test | Why it did not work | What we learned |
|---|---|---|
| Existing Unreal maps (problem 1) | ρ changes from safe to lethal in a 0.3 m rim | A measure for the search: wide band and patch size |
| Existing synthetic datasets (problem 2) | Band only in small patches | Where the band comes from: rims around rocks and crests |
| Unmasked synthetic maps (problem 5) | The large λ effect came from cells steeper than 30° | Always apply the slope mask |
| Rocks (problem 6) | The vehicle gets stuck on rocks that ρ rates as passable | No rocks in test maps |
| Generator sweep (problems 4 and 7) | More band, but small patches and a small λ effect | Blur, relief, and wave directions matter. Heading matters a lot. |
| "No heading escapes" zone (problem 8) | Not possible with this ρ | Use the route length, not a per-cell measure |
| Isotropic designed map (problem 9) | Only one route showed a large effect | Ridges work better than uniform roughness |
| Ridge map at μ 0.5 (problem 10) | Steep flanks block the crossing | Keep the slope below about 25° |

## Tools that we built for this work

All tools are in the `OffRoadSimulation` repository, branch `lorenzo/topo-planner`, under `Tools/Topo/`.

| Tool | Purpose |
|---|---|
| `terrain/compute_R.py --engine port` (with `terrain/rport/`) | Compiled computation of the terrain radius, about 12 to 18 times faster |
| `terraingen/gen_heightmaps.py` | Simran's terrain generator, steps 1 to 3, with a parameter override |
| `terraingen/run_terrains.sh` | Radius, PRMM, and band check for many terrains in one run |
| `terraingen/sweep_band.py` | One-parameter-at-a-time sweep of the generator |
| `terraingen/mask_package.py` | 30° slope mask, band check, and a package for faith |
| `terraingen/showcase.py` | Designed maps (rough zone in a smooth ring: isotropic, concentric ridges, straight ridge bands) and route estimates for λ = 0 and λ = 1 |

## Open points

- The results of the six maps of `showcase2_2026-11-21` are not in yet.
- Faith has not confirmed the friction check at μ 0.5.
- Our route estimate uses the worst heading of each cell, so it cannot see angled crossings. The planner on faith finds shorter λ = 0 routes, for example 139 to 154 m against our 177 m on the first ridge map.
- The designed maps are artificial. A next step can be ridge-like ground inside a natural terrain.

## Possible slide outline

1. The goal: a map where λ changes the route.
2. Why the existing maps do not work (problem 1).
3. Search of existing datasets, and the faster computation that made a real search possible (problems 2 and 3).
4. Generator sweep: what helps the band (problem 4).
5. Three lessons: steep slopes, rocks, and heading (problems 5, 6, and 7).
6. Why a per-cell measure fails, and the switch to route length (problem 8).
7. The designed ridge map: the Gazebo results table (problem 9).
8. Friction and the next six maps (problems 10 and 11).
9. Summary table of the tests that did not reach the goal.
