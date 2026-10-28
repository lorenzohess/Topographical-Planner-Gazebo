# Rock survey: spikes the PRMM rates passable, driven over in Gazebo

- Rock layer: 2172 spikes (connected cells more than 5 cm above `heightmap_base`).
  - 531 are rated passable (worst ρ at the peak ≥ 1.0, i.e. at every heading).
  - 965 test drives (one per spike and alignment). No line the PRMM rates passable was found for 188 left, 201 right, 239 centre.
- Drives: 965 run, 917 valid; 48 start-blocked (spawned onto something), 0 errors.
- Every pose on every line is rated passable (ρ ≥ 1 at the drive heading). **294 of 917 valid drives (32 %) still stopped** (7 flipped, 0 timed out): 39 on the target, 250 on a taller spike on the same line, 5 with no spike under the vehicle.
  - Where the spike that stopped it was: under a front wheel 101, under a rear wheel 18, under the cabin floor 170.
  - ρ at the stop pose (drive heading, the lower of rear axle and front): median 3.08, 88 % ≥ 1, 78 % ≥ 1.5 (the planner's τ_safe).
- **Target spikes driven over by a wheel: 368. Stopped the vehicle: 17 (5 %).**
- Distinct spikes that stopped a drive (target or not): 202; 47 of them rated passable at every heading (worst ρ ≥ 1), 35 with worst ρ ≥ 1.5. Heights 0.12–0.93 m, median 0.45 m.

**Target under the left or right wheels (one drive per side)**

| Spike height | Drives | Passed | Stopped on the target | Stopped on another spike | Stopped, no spike under it | Stopped on the target, % of drives |
|---|---|---|---|---|---|---|
| 0.05–0.10 m | 70 | 55 | 0 | 15 | 0 | 0 % |
| 0.10–0.20 m | 186 | 144 | 0 | 42 | 0 | 0 % |
| 0.20–0.32 m | 231 | 152 | 1 | 78 | 0 | 0 % |
| 0.32–0.50 m | 141 | 94 | 16 | 31 | 0 | 11 % |
| 0.50–2.00 m | 13 | 6 | 2 | 5 | 0 | 15 % |
| all | 641 | 451 | 19 | 171 | 0 | 3 % |

**Target under the centre line (between the wheels, under the 0.30 m cabin floor)**

| Spike height | Drives | Passed | Stopped on the target | Stopped on another spike | Stopped, no spike under it | Stopped on the target, % of drives |
|---|---|---|---|---|---|---|
| 0.05–0.10 m | 33 | 22 | 0 | 11 | 0 | 0 % |
| 0.10–0.20 m | 83 | 59 | 1 | 23 | 0 | 1 % |
| 0.20–0.32 m | 97 | 63 | 6 | 27 | 1 | 6 % |
| 0.32–0.50 m | 57 | 27 | 12 | 15 | 3 | 21 % |
| 0.50–2.00 m | 6 | 1 | 1 | 3 | 1 | 17 % |
| all | 276 | 172 | 20 | 79 | 5 | 7 % |

**By the PRMM rating of the target (wheel drives)**

| Worst ρ at the peak | Drives | Stopped on the target | % |
|---|---|---|---|
| 1.0–1.5 | 171 | 5 | 3 % |
| 1.5–3.0 | 255 | 8 | 3 % |
| 3.0–max | 215 | 6 | 3 % |

**Which PRMM heading convention predicts the stops?**

ρ read at PRMM heading index h, with the vehicle centred on each point of the drive line (the lines were chosen with the brief's convention, so all are ≥ 1 under it).

| Convention | min ρ on the line < 0.5 | 0.5–1 | 1–1.5 | ≥ 1.5 | Stopping spike, vehicle centred on it: ρ < 1 |
|---|---|---|---|---|---|
| h = 90° − yaw (the brief, ssp) | — | — | 44 % of 255 | 27 % of 662 | 56 % of 289 |
| h = yaw | 56 % of 63 | 57 % of 114 | 42 % of 113 | 23 % of 627 | 60 % of 289 |
| h = yaw + 90° | 53 % of 187 | 45 % of 176 | 32 % of 159 | 16 % of 395 | 63 % of 289 |
| h = −yaw | 56 % of 177 | 40 % of 154 | 25 % of 95 | 22 % of 491 | 61 % of 289 |

Cells: share of drives that stopped, of the drives in that bin.
