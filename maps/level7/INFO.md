# Level7: full map for the Gazebo loop

Level7 is the main map of the lab's Unreal simulator (UE 5.4, MRZR vehicle). This package holds the full terrain, 969 × 969 m at 0.1 m cells. The layouts are the same as in the Level7 crops of 2026-11-12 (`level7_crops_2026-11-12.zip`). Paths in this file are relative to the package folder `level7/`.

## 1. Terrain heights

| File | Content |
|---|---|
| `terrain/level7_full/heightmap.npy` | float32, 9691 × 9691, metres. The first surface from above that is not vegetation: terrain, rocks, and stumps. |
| `terrain/level7_full/heightmap_base.npy` | float32, same grid. The terrain only, without rocks and stumps. |
| `terrain/level7_full/params.json` | Grid size, origin, frame, and the source of the data |

The cell size is 0.1 m, as in `level7_c100/heightmap.npy`. No cell is NaN. Rocks stand up to 3.7 m above the terrain (median 0.99 m).

## 2. PRMM

`prmm/level7_full/level7_full_prmm.npz` has 12 float32 arrays on the same grid as the heights: `rho_lg_hXXX` and `rho_lr_hXXX` for the headings XXX = 000, 030, 060, 090, 150, 180.

These are the same rules as the crops:

- 30° slope mask: ρ = 0 at every heading where the grade of the base terrain is more than 30° (0.5 m central difference).
- No tree mask.
- Cells without a radius (0.04 %, all at the edge of the map) are set to 0, which is lethal. The planner needs finite values.

`prmm/level7_full/level7_full_prmm.json` has these keys:

| Key | Value |
|---|---|
| `headings` | [0, 30, 60, 90, 150, 180] |
| `cell_m` | 0.1 |
| `r`, `w_t`, `L`, `t_b` | 0.318853, 0.22319, 2.04178, 1.2 (`t_b` is a placeholder) |
| `R_v_lg`, `R_v_lr` | 1.4749, 0.5335 m |
| `R_ceiling` | 5.0 m |
| `origin_ros` | [0.0, −969.0] |
| `slope_mask_deg` | 30 |

## 3. Frame

The frame is the ROS frame of the Unreal level: x = X_UE / 100, y = −Y_UE / 100, z = Z_UE / 100, in metres.

- The center of cell (row i, column j) is at (x0 + 0.1 j, y0 + 0.1 i). Here x0 = 0.0 and y0 = −969.0.
- Row i grows along +y. Row 0 is the smallest y.
- `terrain_to_world` puts cell (i, j) at (0.1 j, 0.1 i). Thus a local position equals the world position minus `origin_ros`.
- The headings of ρ are counterclockwise from +x. Use `costfield.prmm_heading = "ccw_from_x"`.

It is the same generator as the Level7 crops. The crops were cut from the same R work arrays of this full run.

## 4. Routes

These are the five difficult routes of the Unreal tests, in the world frame. The yaw is in degrees, counterclockwise from +x. For the local frame, subtract `origin_ros`: x stays the same, and y increases by 969 m.

| Route | Start x, y (m) | Start yaw | Goal x, y (m) | Global path (Unreal) |
|---|---|---|---|---|
| hard1 | 665.0, −395.0 | −51.7° | 495.0, −665.0 | 421 m |
| hard2 | 565.0, −775.0 | 45.0° | 685.0, −395.0 | 419 m |
| hard3 | 645.0, −465.0 | −90.0° | 515.0, −565.0 | 403 m |
| hard4 | 665.0, −595.0 | 90.0° | 665.0, −215.0 | 416 m |
| hard5 | 655.0, −195.0 | −45.0° | 655.0, −485.0 | 329 m |

`routes.json` holds these routes and 20 random routes (`rand1` to `rand20`). The yaw in that file is in radians.

Results in Unreal:

- With the default settings, the vehicle got to the goal on all five routes.
- The worst case was λ = 1, no geometric or dynamic check, 30 km/h, and low friction. In it, 3 of 10 tests got stuck and 7 of 10 had a collision. In one test on hard4, the vehicle fell on its side.
- In the parameter sweep, hard3 was the hardest route, with a goal rate of 67 %.

The Unreal routes used a global path on the 10 m go / no-go grid of the level. The Gazebo loop has no such grid.

## 5. What is not in the heightmap

- Trees. The export ignores all vegetation, so trees are not in the heights. A mask of the tree trunks exists: 1.3 million cells, about 33 800 trunks, where tree collision is 0.3 to 1.8 m above the surface. If you want trees as obstacles, we can add it to the package.
- Grass, ferns, bushes, and saplings. They are not in the heights, and no mask exists.

Rocks (2.2 % of the cells) and stumps (0.1 %) are in the heightmap. Level7 has no buildings or other objects.

## 6. Provenance

| Step | Tool | Repository commit |
|---|---|---|
| Heightmap export from Unreal | `Source/OffRoadSimulation/Private/Tools/TopoTerrainExport.cpp` (`topo.ExportHeightmap`), 2026-11-09 | `c27255e` |
| Conversion to `.npy` | `Tools/Topo/terrain/convert_export.py` | `c27255e` |
| Terrain radii | `Tools/Topo/terrain/compute_R.py`. It calls `evaluate_one_cell` of Simran's `passability_irregular_optimized_multi_vehicle.py` (vehicle MRZR, neighbors within 3 m). 16.9 h on 30 cores. | `c27255e` |
| ρ | `Tools/Topo/terrain/make_prmm_ue.py` (R^v from `topo-transfer/simran-data-processing/make_prmm.py`) | `c27255e` |
| Slope mask | `Tools/Topo/planner/prep_planner_data.py prmm --slope-deg 30` | `c27255e` |

The repository is `OffRoadSimulation` (branch `lorenzo/topo-planner`) on the Unreal PC. It is not on GitHub yet. If you need more detail, for example checksums or the exact command lines, ask Lorenzo.
