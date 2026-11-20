# Old tools

This folder has the tools of the study of 2026-10. [docs/history/RESULTS.md](../docs/history/RESULTS.md) gives their results. Do not use them for new work. On 2026-11-18, the user decided to move them here from the folders in the column "Before 2026-11-18".

The data of these tools stay in `results/`. Each tool reads and writes the same folders as before.

| Tool | Before 2026-11-18 | Function | Writes |
|---|---|---|---|
| `run_all.sh` | `src/lattice_loop_gz/scripts/` | The sets of 12 Gazebo runs of the study | `results/runs/` (writes over the runs of the study) |
| `run_basic_sim.sh` | `results/basic_sim/` | The runs of `ssp` with the settings of the loop | `results/basic_sim/` |
| `compare_basic.py` | `results/prmm_heading/` | Comparison of the runs of `run_basic_sim.sh` | `results/prmm_heading/basic_sim_compare.md`, `.json` |
| `compare_paths.py` | `results/` | Driven paths of Gazebo and of `ssp` | `results/paths_overview.png` |
| `compare_rho_point.py` | `results/` | Comparison of the sets `rear`, `lead`, and `leadyaw` | The output |
| `rock_survey/rock_cases.py` | `src/lattice_loop_gz/lattice_loop_gz/` | The test cases of the rock survey | The file that you give |
| `rock_survey/rock_survey.py` | `src/lattice_loop_gz/lattice_loop_gz/` | The drives of the rock survey in Gazebo | The file that you give |
| `rock_survey/report.py` | `results/rock_survey/` | The report of the rock survey | `results/rock_survey/` |

Facts of 2026-11-18:

- `compare_rho_point.py` operated in this folder and gave the same output as before.
- `run_basic_sim.sh` stops without `vendor/basic-simulation-planner/config/paths.toml`. The `setup.sh` of `ssp` writes this file. It needs a checkout of navigation2.
- The other tools did not operate after the move. The Python tools use the installed packages `lattice_loop` and `lattice_loop_gz`.
- The tools used the heading convention `cw_from_y`, or they give it in their configuration. The default of the loop is `ccw_from_x` from 2026-11-18.
