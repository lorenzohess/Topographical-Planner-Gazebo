# Basic sim: rho read four ways, and what ends up under the vehicle

Window 20 m, the loop's settings. "Rock under a tyre / the floor": the tallest rock-layer cell under any tyre (0.35 m around its centre) or under the cabin floor along the driven path; "length over": path length with a rock taller than the tyre radius (0.32 m) under a tyre, or taller than the floor clearance (0.30 m) under the floor. Min ρ: vehicle centred at mid-wheelbase, read at PRMM heading h = yaw and the brief's h = 90° − yaw.

| Scenario | μ | ρ read at | PRMM heading | Outcome | Length [m] | Reverse [m] | Rock under a tyre: max [m] / length over r [m] | Rock under the floor: max [m] / length over 0.30 m [m] | Min ρ centred, h = yaw / brief |
|---|---|---|---|---|---|---|---|---|---|
| SW→NE | 0.7 | rear axle | brief | goal | 119.42 | 0.0 | 1.02 / 24.1 | 0.83 / 17.4 | 1.67 / 1.7 |
| SW→NE | 0.7 | leading edge | brief | goal | 118.802 | 0.0 | 1.09 / 23.0 | 0.75 / 15.1 | 1.5 / 0.86 |
| SW→NE | 0.7 | rear axle | h = yaw | goal | 118.723 | 0.0 | 0.82 / 22.7 | 0.75 / 15.9 | 1.42 / 0.84 |
| SW→NE | 0.7 | leading edge | h = yaw | goal | 120.088 | 0.0 | 1.02 / 31.8 | 0.83 / 23.9 | 1.67 / 0.96 |
| SW→NE | 0.5 | rear axle | brief | goal | 119.628 | 0.0 | 0.98 / 26.1 | 0.83 / 17.9 | 1.6 / 1.7 |
| SW→NE | 0.5 | leading edge | brief | goal | 119.088 | 0.0 | 0.92 / 20.8 | 0.75 / 13.8 | 1.3 / 1.31 |
| SW→NE | 0.5 | rear axle | h = yaw | goal | 119.271 | 0.0 | 0.98 / 25.5 | 0.83 / 18.1 | 1.53 / 1.15 |
| SW→NE | 0.5 | leading edge | h = yaw | goal | 119.271 | 0.0 | 0.98 / 25.5 | 0.83 / 18.1 | 1.53 / 1.15 |
| SW→NE | 0.3 | rear axle | brief | goal | 130.417 | 0.0 | 0.98 / 19.4 | 0.5 / 10.6 | 1.71 / 1.39 |
| SW→NE | 0.3 | leading edge | brief | goal | 126.894 | 4.182 | 0.98 / 23.1 | 0.83 / 18.8 | 0.73 / 1.0 |
| SW→NE | 0.3 | rear axle | h = yaw | goal | 120.455 | 0.0 | 1.02 / 24.5 | 0.98 / 20.0 | 0.55 / 0.96 |
| SW→NE | 0.3 | leading edge | h = yaw | goal | 127.853 | 4.808 | 0.82 / 22.0 | 0.75 / 15.9 | 1.27 / 1.25 |
| NW→SE | 0.7 | rear axle | brief | goal | 120.327 | 0.0 | 0.91 / 37.3 | 0.91 / 25.2 | 0.72 / 1.37 |
| NW→SE | 0.7 | leading edge | brief | goal | 120.238 | 0.0 | 1.04 / 37.9 | 0.69 / 25.0 | 0.39 / 1.33 |
| NW→SE | 0.7 | rear axle | h = yaw | goal | 122.684 | 0.0 | 1.2 / 36.4 | 0.99 / 24.3 | 0.89 / 0.35 |
| NW→SE | 0.7 | leading edge | h = yaw | goal | 121.207 | 0.0 | 1.2 / 41.2 | 1.2 / 27.3 | 0.16 / 0.35 |
| NW→SE | 0.5 | rear axle | brief | goal | 120.397 | 0.0 | 0.95 / 38.6 | 0.91 / 29.5 | 0.56 / 1.2 |
| NW→SE | 0.5 | leading edge | brief | goal | 119.558 | 0.0 | 0.97 / 26.3 | 0.69 / 20.3 | 1.44 / 1.51 |
| NW→SE | 0.5 | rear axle | h = yaw | goal | 123.134 | 0.0 | 0.91 / 36.2 | 0.91 / 26.1 | 0.63 / 0.2 |
| NW→SE | 0.5 | leading edge | h = yaw | goal | 119.196 | 0.0 | 0.86 / 25.1 | 0.86 / 20.0 | 0.19 / 0.19 |
| NW→SE | 0.3 | rear axle | brief | goal | 120.762 | 0.0 | 0.92 / 25.7 | 0.92 / 18.7 | 0.47 / 1.68 |
| NW→SE | 0.3 | leading edge | brief | goal | 131.639 | 3.801 | 0.7 / 28.2 | 0.7 / 16.3 | 0.83 / 0.34 |
| NW→SE | 0.3 | rear axle | h = yaw | goal | 129.392 | 3.801 | 0.84 / 34.9 | 0.84 / 24.4 | 0.53 / 0.41 |
| NW→SE | 0.3 | leading edge | h = yaw | goal | 151.574 | 32.668 | 1.2 / 53.0 | 0.99 / 40.6 | 0.47 / 0.16 |

**Totals over the six cases**

| ρ read at | PRMM heading | Length [m] | Length with a rock > r under a tyre [m] | Length with a rock > 0.30 m under the floor [m] |
|---|---|---|---|---|
| rear axle | brief | 731.0 | 171.2 | 119.3 |
| leading edge | brief | 736.2 | 159.3 | 109.3 |
| rear axle | h = yaw | 733.7 | 180.2 | 128.8 |
| leading edge | h = yaw | 759.2 | 198.6 | 145.8 |
