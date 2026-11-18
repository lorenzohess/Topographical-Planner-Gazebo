# Theory

This folder has copies of three presentations of the literature review. These presentations are the ground truth for the theory of the loop. The other pages of `docs/` refer to them by the slide number. The slide number is the page number of `slides.pdf`.

## Presentations

| Folder | Title | Source folder | Date of the source | Date of the copy | Pages |
|---|---|---|---|---|---|
| `vehicle-dynamics/` | Geometric and Lateral Dynamic Constraints | `lit-review/vehicle-dynamics/presentation/` | 2026-11-11 | 2026-11-18 | 22 |
| `tilt-angle/` | Safer Paths on Slopes: Planner Changes for Vehicle Tilt | `lit-review/vehicle-dynamics/tilt-presentation/` | 2026-11-12 | 2026-11-18 | 6 |
| `state-lattice/` | Intro to the State Lattice Graph Search-Based Planner | `lit-review/state-lattice/presentation/` | 2026-09-28 | 2026-11-18 | 41 |

The source folders are in `/home/lh/nextcloud-sync/wpi/avmi/topographical-planner/`, outside the repository. Each folder of a copy has `slides.pdf`, `slides.tex`, and `figures/`. The copies are the same as the sources, byte for byte.

### Vehicle dynamics

| Slides | Topic |
|---|---|
| 3 to 5 | The problem: can the vehicle stay on the path, and the two checks |
| 6 to 7 | Geometric feasibility, and the turning radius along a path |
| 8 to 9 | Model 1a: Ackermann steering geometry and the minimum kinematic turning radius |
| 10 to 13 | Model 1b: tire slip at speed and the minimum steady-state turning radius |
| 14 to 15 | Dynamic feasibility and the lateral acceleration on a curved path |
| 16 | Model 2: sliding (friction) |
| 17 | Model 3: rollover (static stability) |
| 18 to 20 | The check of dynamic feasibility, and a summary of the models |
| 21 | The velocity is also a choice: a lower speed can make a path feasible |
| 22 | References |

### Tilt angle

| Slides | Topic |
|---|---|
| 2 | The planner does not use tilt today |
| 3 | Tilt decreases the slide limit and the rollover limit |
| 4 | Proposed change 1: a tilt map |
| 5 | Proposed change 2: remove the cells that are too steep |
| 6 | Proposed changes 3 and 4: tilt in the turn checks and in the cost |

The code of the loop has none of the four proposed changes.

### State lattice

| Slides | Topic |
|---|---|
| 3 to 7 | Architecture of the autonomy stack, and the representation of the world |
| 8 to 11 | Graphs, graph search, and A* |
| 12 to 20 | The state lattice, motion primitives, and heading layers |
| 22 | How to build the lattice |
| 24 to 26 | Costs on the lattice, along the primitive |
| 28 | Search as you build |
| 29 to 32 | How to generate motion primitives, and the design choices |
| 33 to 35 | A state lattice for the PRMM: the proposed planning architecture and the global path |
| 36 to 39 | Options for the turning radius R_min(μ, V_x, δ) and for the velocity |
| 40 to 41 | Summary and references |

## Rules for the copies

- Do not change the copied files. They are not in Simplified Technical English.
- Do not remove the `% CLAUDE` markers from the `.tex` files. An agent wrote each marked passage, and the user did not examine it.

| Presentation | Lines with a marker | Examples of the content |
|---|---|---|
| Vehicle dynamics | 5 | A derivation from Wong Fig. 5.2, an unknown credit for a GIF, two citations to make sure of |
| Tilt angle | 7 | The cross-slope limits (derived, not printed in Rill), the slide and tip rows, the extension to pitch and roll, three drawings |
| State lattice | 18 | Unknown credits for images, a roadmap slide, reworded text |

The copies do not include the `.latexmkrc` files, the recordings, the drafts, or the build files of LaTeX. You cannot build the copies in the repository. The `.latexmkrc` of each source folder finds the AVMI Beamer theme outside the repository:

| Presentation | Theme folder in `.latexmkrc` |
|---|---|
| Vehicle dynamics | `../../../../lab-management/avmi-slide-decks/beamer` |
| Tilt angle | `../../../../lab-management/avmi-slide-decks/beamer` |
| State lattice | `../../../../avmi-slide-decks/beamer` |

`tilt-angle/figures/tilt-3d.py` makes `tilt-3d.pdf` and `tilt-3d.png`.
