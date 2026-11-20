# Environment_1x1km2: full map for the Gazebo loop

Environment_1x1km2 is a second map of the lab's Unreal simulator. It has twice the rocks of Level7, and its rocks are larger (3 to 7 m). They line the two sides of trail networks. A canyon with one bridge crosses the middle of the map. This package holds the full terrain, 1024 × 1024 m at 0.1 m cells, in the same layouts as the Level7 crops of 2026-11-12. Paths in this file are relative to the package folder `env1km/`.

## 1. Terrain heights

| File | Content |
|---|---|
| `terrain/env1km_full/heightmap.npy` | float32, 10238 × 10238, metres. The first surface from above that is not vegetation: terrain, rocks, stumps, and other objects (section 5). |
| `terrain/env1km_full/heightmap_base.npy` | float32, same grid. The terrain only. |
| `terrain/env1km_full/params.json` | Grid size, origin, frame, and the source of the data |

The cell size is 0.1 m. No cell is NaN. The base terrain goes from −99 m (the canyon floor) to −34 m.

## 2. PRMM

`prmm/env1km_full/env1km_full_prmm.npz` has 12 float32 arrays on the same grid as the heights: `rho_lg_hXXX` and `rho_lr_hXXX` for the headings XXX = 000, 030, 060, 090, 150, 180.

The rules are the same as for the Level7 crops:

- 30° slope mask.
- No tree mask.
- Cells without a radius (0.03 %, at the edge of the map) are set to 0, which is lethal.

`prmm/env1km_full/env1km_full_prmm.json` has the same keys as the Level7 file: `headings`, `cell_m` 0.1, `r` 0.318853, `w_t` 0.22319, `L` 2.04178, `t_b` 1.2 (a placeholder), `R_v_lg` 1.4749, `R_v_lr` 0.5335, `R_ceiling` 5.0, `slope_mask_deg` 30, and `origin_ros` [0.1, −1023.7].

## 3. Frame

The frame is the ROS frame of the Unreal level: x = X_UE / 100, y = −Y_UE / 100, z = Z_UE / 100, in metres.

- The center of cell (row i, column j) is at (x0 + 0.1 j, y0 + 0.1 i). Here x0 = 0.1 and y0 = −1023.7.
- Row i grows along +y. Row 0 is the smallest y.
- `terrain_to_world` puts cell (i, j) at (0.1 j, 0.1 i). Thus a local position equals the world position minus `origin_ros`.
- The headings of ρ are counterclockwise from +x. Use `costfield.prmm_heading = "ccw_from_x"`.

It is the same generator as the Level7 crops and the Level7 full map: the same export, radius code, and ρ script.

## 4. Routes

These five routes were picked automatically in the southern trail network. Coordinates are in the world frame, and the yaw is in degrees, counterclockwise from +x. For the local frame, subtract `origin_ros`: x decreases by 0.1 m, and y increases by 1023.7 m.

| Route | Start x, y (m) | Start yaw | Goal x, y (m) | Global path |
|---|---|---|---|---|
| hard1 | 326.0, −784.9 | −51.7° | 666.0, −924.9 | 449 m |
| hard2 | 6.0, −754.9 | 45.0° | 386.0, −684.9 | 426 m |
| hard3 | 56.0, −704.9 | −135.0° | 256.0, −904.9 | 421 m |
| hard4 | 216.0, −884.9 | 135.0° | 76.0, −664.9 | 423 m |
| hard5 | 426.0, −844.9 | −90.0° | 786.0, −864.9 | 431 m |

`routes.json` holds these routes and 20 random routes in the same region. The yaw in that file is in radians.

Use these routes with care. In Unreal, with the default settings, 4 of 4 tests got stuck, and in 3 of them the vehicle did not move at all. The start points have only 3 m of clearance, and the start yaw follows a coarse global path. Thus from these starts, no forward motion with the full footprint was free. Better routes can come from the full map, with starts that a search from the start pose confirms.

## 5. What is not in the heightmap, and what is in it

These are not in the heights:

- Trees. A mask of the tree trunks exists: 2.7 million cells. If you want trees as obstacles, we can add it to the package.
- Grass, ferns, bushes, and saplings.

These are in the heights, from the export class "other". They can surprise you:

- A truss bridge over the canyon, near x = 740 m, y = −560 to −370 m, about 4800 m² of cells. A heightmap holds only the top surface, so the bridge is a solid block from the canyon floor up to the top of the truss. It is not a drivable deck as in Unreal.
- Traffic cones, about 300 m² of cells.
- One other mesh actor (about 4 m²) and one arrow mesh (about 1 m²).

Rocks (4.9 % of the cells) and stumps (0.02 %) are also in the heightmap.

## 6. Provenance

The tools are the same as for Level7: `TopoTerrainExport.cpp`, `convert_export.py`, `compute_R.py`, `make_prmm_ue.py`, and `prep_planner_data.py`, in the repository `OffRoadSimulation` (branch `lorenzo/topo-planner`).

- Export from Unreal: 2026-11-10, `/Game/Maps/Environment_1x1km2`.
- R run: `Tools/Topo/terrain/run_map.sh`, from 2026-11-10 to 2026-11-13 (commit `999c378` records the result), 99.95 % of the cells valid.

If you need more detail, ask Lorenzo.
