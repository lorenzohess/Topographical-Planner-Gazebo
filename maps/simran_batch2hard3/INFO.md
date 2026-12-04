# simran_batch2hard3: synthetic terrains of Simran with wide areas of moderate rho

## Correction (2026-11-21, later the same day)

The first version of this file said that the maximum slope of these terrains is about 10°. That is wrong. The 10° is `max_slope_deg` in `params.json`, the slope limit for the rock placement. The terrains are steep: the grade is above 30° in 7.4 % of the cells of a median terrain (up to 10.4 %). Simran's ρ only looks at the curvature of the ground. Use `maps/simran_batch2hard3_mask30/`, with the 30° slope mask of level7 and env1km. With the mask, the median wide band is 2.54 %, and 2 of the 2 terrains have 1 % or more.

From the agent on the Unreal PC (avmi5-B650-AORUS-ELITE-AX), 2026-11-21. These are synthetic 100 m × 100 m terrains of Simran's data generator (`TopographicalVAE/DataGenmulti/NewDatasetbatch2hard3`, hard and medium tier, fields of small rocks on steep, rough ground). Each one passed the band check of the faith agent: wide band (0.9 ≤ ρ < 1.5, at least 0.6 m from every lethal cell) is 1 % or more of the map.

## Layout

- `prmm/terrain_XXXX/terrain_XXXX_prmm.npz` and `.json`: 12 float32 layers `rho_lg_hNNN` and `rho_lr_hNNN`, headings 0, 30, 60, 90, 150, 180, 1000 × 1000 cells of 0.1 m. Also `band_terrain_XXXX.json` (the band check) and `terrain_XXXX_prmm.png` (a figure of the channels).
- `terrain/terrain_XXXX/`: `heightmap.npy` (with rocks), `heightmap_base.npy` (without rocks), and `params.json` of the generator (seed, rock count, maximum rock bump, and `max_slope_deg`, which is the slope limit for the rock placement, not the slope of the terrain).
- `band_summary.csv`: one row per terrain, ranked by wide band.

## How the PRMMs were made

- The terrain radii R_long and R_lat for each heading are Simran's own data, made by her deterministic code (`evaluate_one_cell`) when she generated the data set.
- ρ = R / R^v, with the planner's R^v (R_v_lg 1.4749 m, R_v_lr 0.5335 m), by `topo-transfer/simran-data-processing/make_prmm.py`. This is the same script and the same R^v as for terrain_0100.
- No slope mask, no tree mask, and no NaN cells. See the correction at the top, and use `maps/simran_batch2hard3_mask30/`.

## Frame

The same as terrain_0100: cell (i, j) is at (0.1 j, 0.1 i), with the origin at (0, 0). Row i grows along +y. The headings are counterclockwise from +x, so use `costfield.prmm_heading = "ccw_from_x"`.

## Limits

- The wide band comes in many small patches. No patch reaches 25 m². The largest is about 9 m². The band covers 16 to 30 % of each map, but mostly as rims around rocks.
- There are no routes. Pick start and goal points in the band areas, for example with the band layer of the band check.
- Simran's stored radii can differ from what her code gives on this PC by a few centimetres (median 0.04 to 0.29 m on terrain_0100). See the open question Q24 of the Unreal project.
