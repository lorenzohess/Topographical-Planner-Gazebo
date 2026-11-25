# simran_unique: unique dataset names for Simran terrains (symbolic links)

Made on faith on 2026-11-21. The packages of the Unreal computer use the dataset names `terrain_XXXX` more than one time, and the loop uses the first data root that has a name. This package has only symbolic links, with unique names:

| Dataset | PRMM | Terrain |
|---|---|---|
| `ssw_terrain_XXXX` | `simran_sweep_2026-11-21/prmm/terrain_XXXX` (30° slope mask) | `simran_sweep_2026-11-21/terrain/terrain_XXXX` |
| `m30_terrain_XXXX` | `simran_ds15sep_mask30/prmm/terrain_XXXX` (30° slope mask) | `simran_ds15sep/terrain/terrain_XXXX` |
| `m30b_terrain_XXXX` | `simran_batch2hard3_mask30/prmm/terrain_XXXX` (30° slope mask) | `simran_batch2hard3/terrain/terrain_XXXX` |

`scenarios/` has the scenarios of `route_search`.
