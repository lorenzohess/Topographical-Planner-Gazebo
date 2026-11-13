# Level7 terrain crops for the Gazebo loop and ssp (2026-11-12)

Two square crops of the Level7 map of the Unreal simulation, with ground-truth passability ratio ρ. They use the same layouts as `terrain_0100`. Nobody has built them into a Gazebo world yet. The `ssp` tests passed: all 6 scenarios got to the goal.

| Name | Size | Use |
|---|---|---|
| `level7_c400_gz` | 400 m at 0.4 m (1001 × 1001, the same size as terrain_0100) | Gazebo world. Rocks are kept by a block maximum of the 0.1 m heights. |
| `level7_c400` | 400 m at 0.1 m | ρ map for the planner on the 400 m world (same local frame as `level7_c400_gz`) |
| `level7_c100` | 100 m at 0.1 m (1001 × 1001) | Gazebo world and planner map at full resolution |

There are no trees in the terrain. ρ has a 30° slope mask, and cells without a radius are 0.

## Build the Gazebo worlds

Keep `terrain/` and `prmm/` side by side, then run:

```bash
ros2 run stateLattice terrain_to_world terrain/level7_c400_gz --output worlds --friction 0.7 --name level7_c400_mu07
ros2 run stateLattice terrain_to_world terrain/level7_c100 --output worlds --friction 0.7 --name level7_c100_mu07
```

## Planner

- Put `prmm/level7_c400` and `prmm/level7_c100` under `PRMM_DATA_DIR`, and the files of `scenarios/` in `config/scenarios/`.
- Set `costfield.prmm_heading = "ccw_from_x"`. The headings of this data (and of all data from the radius code of Simran) are counterclockwise from +x. A test on 2026-11-12 showed this. The default `cw_from_y` reads the wrong heading channel.
- On the 400 m map, set `sim.max_steps = 12000`. The default stops a test at 300 m driven.
- For the 400 m world, the planner uses `prmm/level7_c400` (0.1 m), not `prmm/level7_c400_gz` (only the preview of the world builder).

Scenarios: `level7_c400_hard1` to `hard3` (routes of the Unreal tests, 330 to 420 m in Unreal), `level7_c100_hard3_start`, `level7_c100_nw_se`, `level7_c100_sw_ne`.
