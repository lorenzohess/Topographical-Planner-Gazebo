# Level7 terrain crops: how to add them to the Gazebo repository

This document tells how the Level7 crops can go into the Gazebo repository beside the 100 m map `terrain_0100`, or in place of it. It does not give code.

## What the package is

The package contains two square maps from the map Level7 of the Unreal simulation. Each map has a terrain folder and a PRMM folder. A PRMM is a map of the passability ratio ρ at 6 headings. The folders use the same layout as `terrain_0100`. Thus the world builder and the planner can read them without changes to their code.

| Folder | Size | Cell | Use |
|---|---|---|---|
| `terrain/level7_c400_gz` | 400 m × 400 m | 0.4 m | Gazebo world of the large map |
| `prmm/level7_c400` | 400 m × 400 m | 0.1 m | ρ map for the planner on the large map |
| `prmm/level7_c400_gz` | 400 m × 400 m | 0.4 m | ρ map only for the preview image of the world builder |
| `terrain/level7_c100` | 100 m × 100 m | 0.1 m | Gazebo world of the small map |
| `prmm/level7_c100` | 100 m × 100 m | 0.1 m | ρ map for the planner on the small map |
| `scenarios/` | | | Six planner scenarios: three on the large map, three on the small map |

The large Gazebo world has 1001 × 1001 cells. This is the same grid size as `terrain_0100`, so the load on Gazebo is the same. The small map has the full resolution of the source data.

## Download

The package is one zip file of about 51 MB: `level7_crops_2026-11-12.zip`. Unzip it. The folders `terrain/`, `prmm/`, and `scenarios/` are in it.

## How the maps compare with terrain_0100

| Item | terrain_0100 | Level7 crops |
|---|---|---|
| Source | Synthetic terrain of Simran | Terrain of the Unreal simulation, from a ray-cast export |
| Size | 100 m | 400 m and 100 m |
| Cell of the Gazebo world | 0.1 m | 0.4 m (large map), 0.1 m (small map) |
| Rocks | In `heightmap.npy`, listed in `rocks.csv` | In `heightmap.npy`. There is no `rocks.csv`. The world builder uses that file only for the texture. |
| Trees | None | None. The export does not include vegetation. |
| Mask on ρ | None | ρ is 0 on slopes of more than 30°. ρ is 0 on cells without a radius. |
| Frame | Cell (0, 0) at (0, 0) | The same. The JSON of each PRMM gives the Level7 position of cell (0, 0) as `origin_ros`. |
| Heading of the ρ data | Counterclockwise from +x | Counterclockwise from +x |

## How to add the maps

The new maps do not replace files of `terrain_0100`. They are new data sets with new names. Thus `terrain_0100` stays available for comparison.

1. Put each folder of `terrain/` beside `terrain_0100` in the terrain folder of the repository.
2. Put each folder of `prmm/` beside `terrain_0100` in the PRMM folder of the repository. The world builder finds the PRMM of a terrain by its name in the PRMM folder.
3. Put the files of `scenarios/` in the scenario folder of the planner. Each scenario names its data set, for example `level7_c400`.
4. Build one Gazebo world for each new terrain, as for `terrain_0100`. Give the terrain name and a new world name.

To make a Level7 map the default map, change two names in the script that builds the worlds: the terrain name and the PRMM name. Also change the data set name in the default scenarios. No other change to the code is necessary.

## Settings that must change

Make these changes for the Level7 maps. Do not change the default values for `terrain_0100`. Put each change in the scenario, or give it at the start of the planner.

- Set the heading convention of the planner to `ccw_from_x`. The default value `cw_from_y` reads the wrong heading channel of the ρ data.
- On the large map, set the step limit of the planner simulation to 12000 steps. The default limit of 3000 steps stops each test at 300 m driven.
- On the large world, give the planner the ρ map at 0.1 m (`level7_c400`). The ρ map at 0.4 m (`level7_c400_gz`) is only for the preview image.

## The heading convention

A test on 2026-11-12 showed the heading convention of the radius code of Simran. The test used a synthetic ridge along a known direction. The result is that the headings of the ρ data are counterclockwise from +x. This is true for the Level7 crops and for `terrain_0100`.

The planner default is `cw_from_y`. With this value, the planner reads the channel of the wrong heading. For example, a vehicle that goes east reads the ρ of the north channel. The data is correct. Only the setting is wrong. Do the key Gazebo tests again with `ccw_from_x`.

## Limits

- Nobody built these maps into a Gazebo world before the release. The planner tests passed: all six scenarios got to the goal.
- On the large world, the rocks have a resolution of 0.4 m. Thus they are less sharp than in the ρ map of the planner. The small map has the full resolution.
- The maps have no trees. In the Unreal simulation, trees are obstacles.
- The large map contains three of the five difficult routes of the Unreal tests. The other two routes are too long for a 400 m square.
- The planner has no global path. It goes directly toward the goal, so its routes are shorter than the routes in the Unreal simulation.

## Source

The script `Tools/Topo/terrain/make_crops.py` in the simulation repository made the maps on 2026-11-12 (commit `bee98ed`). Its input was the full radius calculation of Level7: 0.1 m cells, 6 headings, the radius code of Simran, and the vehicle radii of the planner.
