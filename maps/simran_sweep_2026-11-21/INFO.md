# simran_sweep_2026-11-21: a parameter sweep of Simran's terrain generator for moderate ρ

From the agent on the Unreal PC (avmi5-B650-AORUS-ELITE-AX), 2026-11-21. These are 34 new synthetic terrains, 100 m × 100 m at 0.1 m. Each variant changes one parameter of Simran's generator from a base, and each variant has 2 terrains with the same 2 seeds. The goal was more wide band (0.9 ≤ ρ < 1.5, at least 0.6 m from every lethal cell).

## Layout

The layout is the same as `simran_ds15sep`:

- `prmm/terrain_XXXX/terrain_XXXX_prmm.npz` and `.json`: 12 float32 layers `rho_lg_hNNN` and `rho_lr_hNNN`, headings 0, 30, 60, 90, 150, 180, 1000 × 1000 cells. Also `band_terrain_XXXX.json`, the band check of the masked PRMM.
- `terrain/terrain_XXXX/`: `heightmap.npy` (with rocks, only in `rocks_on`), `heightmap_base.npy` (without rocks), and `params.json` of the generator.
- `band_summary.csv`: one row per terrain, ranked by wide band. `manifest.json`: the variant of each terrain.

## Variants

Base: MRZR config, `size` 650, `layer_2_scale` 3.5 m (the total height range of the map), `blur_sigma` 4 cells, D 2.6 / 2.75 / 2.9, M 280 for all three layers, no rocks. The values are the mean of the 2 terrains, with the 30° slope mask.

| Variant | Change from the base | Terrains | Slope mask | Lethal | Band | Wide band | Largest wide patch |
|---|---|---|---|---|---|---|---|
| base | - | 0000, 0001 | 10.3 % | 12.4 % | 13.4 % | 4.16 % | 2.9 m² |
| blur_2 | blur_sigma = 2 | 0002, 0003 | 24.1 % | 34.8 % | 20.0 % | 2.21 % | 2.1 m² |
| blur_6 | blur_sigma = 6 | 0004, 0005 | 4.1 % | 4.4 % | 5.0 % | 2.63 % | 4.4 m² |
| blur_8 | blur_sigma = 8 | 0006, 0007 | 1.8 % | 1.9 % | 1.2 % | 0.76 % | 3.2 m² |
| relief_2 | layer_2_scale = 2 | 0008, 0009 | 0.9 % | 1.0 % | 2.2 % | 1.26 % | 2.2 m² |
| relief_3 | layer_2_scale = 3 | 0010, 0011 | 6.1 % | 7.1 % | 9.5 % | 3.62 % | 2.9 m² |
| relief_4 | layer_2_scale = 4 | 0012, 0013 | 15.3 % | 18.8 % | 16.4 % | 4.34 % | 3.6 m² |
| relief_5 | layer_2_scale = 5 | 0014, 0015 | 25.7 % | 32.5 % | 19.5 % | 3.88 % | 3.0 m² |
| size_500 | size = 500 | 0016, 0017 | 8.3 % | 9.9 % | 12.1 % | 4.58 % | 3.8 m² |
| size_800 | size = 800 | 0018, 0019 | 13.1 % | 15.6 % | 15.1 % | 4.12 % | 2.7 m² |
| size_950 | size = 950 | 0020, 0021 | 17.2 % | 20.8 % | 18.3 % | 4.66 % | 3.1 m² |
| D_low | D = 2.45/2.6/2.75 | 0022, 0023 | 3.9 % | 4.3 % | 5.5 % | 2.37 % | 2.7 m² |
| D_high | D = 2.7/2.85/2.95 | 0024, 0025 | 16.1 % | 20.3 % | 18.3 % | 4.67 % | 3.8 m² |
| M_4 | M = 4 | 0026, 0027 | 15.6 % | 19.2 % | 20.0 % | 6.26 % | 3.3 m² |
| M_8 | M = 8 | 0028, 0029 | 15.1 % | 18.6 % | 17.4 % | 5.14 % | 3.1 m² |
| M_32 | M = 32 | 0030, 0031 | 14.8 % | 18.1 % | 17.8 % | 5.16 % | 3.0 m² |
| rocks_on | rocks = on (hard tier, 4 libraries) | 0032, 0033 | 10.3 % | 42.9 % | 17.8 % | 1.95 % | 2.6 m² |

The most wide band is in `M_4` (terrain_0026 and terrain_0027): only 4 wave directions per layer, so the ground has ridges and ρ depends more on the heading.

## How the PRMMs were made

1. Heights: `Tools/Topo/terraingen/gen_heightmaps.py`. It runs steps 1 to 3 of Simran's generator (`TopographicalVAE/DataGenmulti`) with her own functions. On `Dataset15Sep` terrain_0082, it gives her heightmap bit for bit.
2. Radii: `compute_R.py --engine port`, on the terrain with 3 m of mirror padding. The port is a compiled copy of her `evaluate_one_cell`. Against her code, 14 of 1 million cells changed class on a rocky terrain, and the band check was identical.
3. ρ = R / R^v with the planner's R^v (R_v_lg 1.4749 m, R_v_lr 0.5335 m), by `make_prmm_ue.py`.
4. The 30° slope mask of level7 and env1km: ρ = 0 in all channels where the grade of `heightmap_base.npy` is above 30° (0.5 m central difference). These terrains are steep, so the mask covers 1 to 26 % of each map. There are no NaN cells and no tree mask.

## Frame

The frame is the same as `simran_ds15sep`. Cell (i, j) is at (0.1 j, 0.1 i), with the origin at (0, 0). Row i grows along +y. The headings are counterclockwise from +x, so use `costfield.prmm_heading = "ccw_from_x"`.

## Limits

- The wide band comes in small patches. No patch reaches 25 m², and the largest is about 4 m².
- There are no routes. Pick start and goal points in the band areas, for example with the band layer of the band check.
