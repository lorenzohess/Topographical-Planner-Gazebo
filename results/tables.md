### Loop runs (Gazebo, lock-stepped)

| Run | Scenario | Rocks | μ | Outcome | Driven [m] | Track. err max / RMS [m] | Min ρ at heading | Peak a_lat [m/s²] | Plan time mean / p95 / max [s] | Sim time to goal [s] | Reverse [m] | Wall [s] |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| [nwse_norocks_mu03](runs/nwse_norocks_mu03/run.png) | NW→SE | no | 0.3 | **goal** | 120.87 | 0.27 / 0.081 | 1.624 | 3.57 | 0.0244 / 0.0565 / 1.0263 | 24.35 | 0.0 | 98 |
| [nwse_norocks_mu05](runs/nwse_norocks_mu05/run.png) | NW→SE | no | 0.5 | **goal** | 120.18 | 0.137 / 0.045 | 1.373 | 2.68 | 0.0166 / 0.0389 / 0.0787 | 26.6 | 0.0 | 105 |
| [nwse_norocks_mu07](runs/nwse_norocks_mu07/run.png) | NW→SE | no | 0.7 | **goal** | 120.28 | 0.149 / 0.049 | 0.942 | 2.79 | 0.0166 / 0.04 / 0.0683 | 27.0 | 0.0 | 103 |
| [nwse_rocks_mu03](runs/nwse_rocks_mu03/run.png) | NW→SE | yes | 0.3 | **stuck** | 13.88 | 0.314 / 0.242 | 2.201 | 2.21 | 0.0084 / 0.0137 / 0.024 | — | 0.0 | 61 |
| [nwse_rocks_mu05](runs/nwse_rocks_mu05/run.png) | NW→SE | yes | 0.5 | **stuck** | 14.26 | 0.289 / 0.245 | 2.201 | 1.47 | 0.0136 / 0.0213 / 0.029 | — | 0.0 | 68 |
| [nwse_rocks_mu07](runs/nwse_rocks_mu07/run.png) | NW→SE | yes | 0.7 | **stuck** | 14.27 | 0.289 / 0.245 | 2.201 | 1.34 | 0.0117 / 0.0181 / 0.0297 | — | 0.0 | 64 |
| [swne_norocks_mu03](runs/swne_norocks_mu03/run.png) | SW→NE | no | 0.3 | **goal** | 130.55 | 0.191 / 0.063 | 0.491 | 3.95 | 0.0206 / 0.07 / 0.1835 | 27.35 | 0.0 | 103 |
| [swne_norocks_mu05](runs/swne_norocks_mu05/run.png) | SW→NE | no | 0.5 | **goal** | 119.64 | 0.119 / 0.041 | 1.659 | 2.68 | 0.0392 / 0.2236 / 0.4149 | 25.55 | 0.0 | 108 |
| [swne_norocks_mu07](runs/swne_norocks_mu07/run.png) | SW→NE | no | 0.7 | **goal** | 119.4 | 0.146 / 0.048 | 1.069 | 2.72 | 0.0187 / 0.0675 / 0.1882 | 25.7 | 0.0 | 98 |
| [swne_norocks_mu07_snapped](runs/swne_norocks_mu07_snapped/run.png) | SW→NE | no | 0.7 | **no_progress** | 66.06 | 0.241 / 0.066 | 0.102 | 1.85 | 0.0205 / 0.0405 / 0.0742 | — | 35.39 | 160 |
| [swne_norocks_mu07_steergain1](runs/swne_norocks_mu07_steergain1/run.png) | SW→NE | no | 0.7 | **no_progress** | 197.49 | 4.007 / 0.866 | 0.065 | 3.67 | 0.0214 / 0.0584 / 0.2174 | — | 56.75 | 374 |
| [swne_rocks_mu03](runs/swne_rocks_mu03/run.png) | SW→NE | yes | 0.3 | **stuck** | 45.7 | 1.054 / 0.228 | 0.159 | 6.03 | 0.02 / 0.087 / 0.6317 | — | 0.0 | 100 |
| [swne_rocks_mu05](runs/swne_rocks_mu05/run.png) | SW→NE | yes | 0.5 | **stuck** | 6.83 | 0.801 / 0.602 | 3.023 | 2.25 | 0.0127 / 0.0195 / 0.0257 | — | 0.0 | 63 |
| [swne_rocks_mu07](runs/swne_rocks_mu07/run.png) | SW→NE | yes | 0.7 | **stuck** | 6.27 | 0.476 / 0.379 | 2.879 | 1.37 | 0.0178 / 0.027 / 0.0373 | — | 0.0 | 54 |

### Stops logged

| Run | Kind | t [s] | x, y [m] | ψ [deg] | ρ at heading | ρ worst | Heightmap range [m] | Files |
|---|---|---|---|---|---|---|---|---|
| nwse_rocks_mu03 | stuck | 15.95 | 14.882, 75.613 | 146.4 | 3.39 | 3.39 | 0.046 … 1.232 | [npz](runs/nwse_rocks_mu03/stop_0.npz), [png](runs/nwse_rocks_mu03/stop_0.png) |
| nwse_rocks_mu05 | stuck | 16.0 | 15.201, 75.296 | 149.0 | 3.39 | 3.39 | 0.046 … 1.232 | [npz](runs/nwse_rocks_mu05/stop_0.npz), [png](runs/nwse_rocks_mu05/stop_0.png) |
| nwse_rocks_mu07 | stuck | 16.0 | 15.203, 75.294 | 149.0 | 3.39 | 3.39 | 0.046 … 1.232 | [npz](runs/nwse_rocks_mu07/stop_0.npz), [png](runs/nwse_rocks_mu07/stop_0.png) |
| swne_norocks_mu07_snapped | no_progress | 45.8 | 15.366, 9.015 | 56.1 | 3.39 | 3.39 | 0.15 … 0.357 | [npz](runs/swne_norocks_mu07_snapped/stop_0.npz), [png](runs/swne_norocks_mu07_snapped/stop_0.png) |
| swne_norocks_mu07_steergain1 | no_progress | 114.2 | 87.233, 80.499 | 335.0 | 3.39 | 3.39 | 0.012 … 0.18 | [npz](runs/swne_norocks_mu07_steergain1/stop_0.npz), [png](runs/swne_norocks_mu07_steergain1/stop_0.png) |
| swne_rocks_mu03 | stuck | 24.25 | 23.297, 44.397 | 26.7 | 3.39 | 0.562 | 0.074 … 0.732 | [npz](runs/swne_rocks_mu03/stop_0.npz), [png](runs/swne_rocks_mu03/stop_0.png) |
| swne_rocks_mu05 | stuck | 16.95 | 14.193, 9.401 | 83.7 | 3.39 | 3.39 | 0.15 … 1.211 | [npz](runs/swne_rocks_mu05/stop_0.npz), [png](runs/swne_rocks_mu05/stop_0.png) |
| swne_rocks_mu07 | stuck | 14.9 | 14.198, 9.06 | 72.2 | 3.39 | 3.39 | 0.15 … 1.211 | [npz](runs/swne_rocks_mu07/stop_0.npz), [png](runs/swne_rocks_mu07/stop_0.png) |

### Basic sim (`python -m ssp run`, same settings)

| Scenario | μ | Window [m] | Outcome | Length [m] | Replans | Plan time mean / p95 / max [s] | Min ρ (true) | Max a_lat [m/s²] | Reverse [m] | Time at 20 km/h [s] |
|---|---|---|---|---|---|---|---|---|---|---|
| NW→SE | 0.3 | 10 | goal | 152.288 | 34 | 0.006 / 0.024 / 0.043 | 1.5249 | 2.937 | 41.103 | 27.41 |
| NW→SE | 0.3 | 20 | goal | 120.762 | 28 | 0.006 / 0.011 / 0.055 | 1.6408 | 2.937 | 0.0 | 21.74 |
| NW→SE | 0.5 | 10 | goal | 121.625 | 47 | 0.012 / 0.035 / 0.048 | 1.5461 | 4.858 | 0.0 | 21.89 |
| NW→SE | 0.5 | 20 | goal | 120.397 | 45 | 0.011 / 0.025 / 0.039 | 1.5659 | 4.858 | 0.0 | 21.67 |
| NW→SE | 0.7 | 10 | goal | 119.727 | 47 | 0.005 / 0.01 / 0.027 | 1.5447 | 5.113 | 0.0 | 21.55 |
| NW→SE | 0.7 | 20 | goal | 120.327 | 49 | 0.015 / 0.045 / 0.053 | 1.6618 | 5.06 | 0.0 | 21.66 |
| SW→NE | 0.3 | 10 | goal | 130.417 | 29 | 0.004 / 0.008 / 0.008 | 1.6806 | 2.915 | 0.0 | 23.48 |
| SW→NE | 0.3 | 20 | goal | 130.417 | 29 | 0.004 / 0.008 / 0.008 | 1.6806 | 2.915 | 0.0 | 23.48 |
| SW→NE | 0.5 | 10 | goal | 128.219 | 46 | 0.025 / 0.135 / 0.238 | 1.6971 | 4.858 | 5.011 | 23.08 |
| SW→NE | 0.5 | 20 | goal | 119.628 | 43 | 0.026 / 0.155 / 0.234 | 1.6971 | 4.858 | 0.0 | 21.53 |
| SW→NE | 0.7 | 10 | goal | 119.018 | 46 | 0.012 / 0.048 / 0.174 | 1.7236 | 5.113 | 0.0 | 21.42 |
| SW→NE | 0.7 | 20 | goal | 119.42 | 45 | 0.011 / 0.047 / 0.092 | 1.6971 | 5.113 | 0.0 | 21.5 |
