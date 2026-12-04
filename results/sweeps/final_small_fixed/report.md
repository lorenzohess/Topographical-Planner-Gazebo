# Sweep final_small_fixed (fixed mode)

Written 2026-11-28 15:47. Runs done: 160 of 160, 3 workers, 1.81 h.

## Outcomes

| route | runs | goal | no_progress |
|---|---|---|---|
| show_iso_0001_west_east | 16 | 16 | 0 |
| show_ridge_0001_southwest_northeast | 16 | 14 | 2 |
| show_ridge_0001_west_east | 16 | 14 | 2 |
| show_ridge_0002_west_east | 16 | 16 | 0 |
| show_ridge_0003_west_east | 16 | 12 | 4 |
| show_ridge_0005_west_east | 16 | 12 | 4 |
| show_stripe_0001_west_east | 16 | 10 | 6 |
| show_stripe_0002_southwest_northeast | 16 | 16 | 0 |
| ssw_terrain_0027_rsrhobandt_mu0p7_2 | 16 | 16 | 0 |
| ssw_terrain_0027_rsrhobandt_mu0p7_4 | 16 | 16 | 0 |
| all | 160 | 142 | 18 |


## Goal rate per parameter value

| parameter | value | goal rate | mean length (goal) [m] | mean risk exposure (goal) [m] | mean tilt exposure (goal) [m] | median plan p95 [ms] | plan p95 <= 50 ms |
|---|---|---|---|---|---|---|---|
| mu | 0.5 | 78 % (62/80) | 140.7 | 1.74 | 2.53 | 285.5 | 2 % (2/80) |
| mu | 0.7 | 100 % (80/80) | 137.8 | 2.78 | 0.25 | 289.9 | 12 % (10/80) |
| costfield.risk_lambda | 0.0 | 88 % (70/80) | 156.1 | 0.01 | 1.06 | 585.6 | 0 % (0/80) |
| costfield.risk_lambda | 1.0 | 90 % (72/80) | 122.5 | 4.57 | 1.43 | 92.0 | 15 % (12/80) |
| costfield.risk_weight | 0.25 | 89 % (71/80) | 138.0 | 4.16 | 1.25 | 294.4 | 15 % (12/80) |
| costfield.risk_weight | 4.0 | 89 % (71/80) | 140.1 | 0.48 | 1.24 | 278.9 | 0 % (0/80) |
| tilt.risk_lambda | 0.0 | 80 % (64/80) | 139.9 | 2.0 | 0.22 | 290.5 | 8 % (6/80) |
| tilt.risk_lambda | 1.0 | 98 % (78/80) | 138.4 | 2.59 | 2.08 | 279.9 | 8 % (6/80) |


## Frontier candidates (per route and mu)

Not dominated on path length, risk exposure, tilt exposure, planning time p95 by another run that reaches the goal on the same route at the same mu.


### show_iso_0001_west_east, mu 0.5: 4 candidates; 8 of 8 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 4.0 | 1.0 | 124.87 | 1.0 | 0.31 | 2.14 | 0.877 | 54.7 | 44.95 | 1.286 | 0.0 | 0.0 | 0.0 | 0 | 15 |
| 1.0 | 0.25 | 0.0 | 135.46 | 1.085 | 1.13 | 1.17 | 0.877 | 92.0 | 48.76 | 1.119 | 0.0 | 0.0 | 2.13 | 2 | 158 |
| 1.0 | 4.0 | 0.0 | 135.84 | 1.088 | 0.47 | 1.17 | 0.877 | 81.7 | 48.9 | 1.185 | 0.0 | 0.0 | 2.13 | 2 | 155 |
| 0.0 | 0.25 | 0.0 | 170.27 | 1.364 | 0.0 | 0.03 | 1.461 | 399.6 | 61.3 | 1.554 | 0.0 | 0.0 | 2.13 | 2 | 451 |


### show_iso_0001_west_east, mu 0.7: 3 candidates; 8 of 8 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.25 | 0.0 | 123.07 | 1.0 | 0.35 | 0.22 | 1.228 | 51.4 | 44.3 | 1.294 | 0.0 | 0.0 | 0.0 | 0 | 10 |
| 1.0 | 4.0 | 1.0 | 123.77 | 1.006 | 0.16 | 0.22 | 1.228 | 51.5 | 44.56 | 1.308 | 0.0 | 0.0 | 0.0 | 0 | 6 |
| 0.0 | 0.25 | 0.0 | 164.43 | 1.336 | 0.0 | 0.0 | 1.636 | 389.1 | 59.19 | 1.606 | 0.0 | 0.0 | 0.0 | 0 | 349 |


### show_ridge_0001_southwest_northeast, mu 0.5: 4 candidates; 6 of 8 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.25 | 1.0 | 127.54 | 1.0 | 5.57 | 10.79 | 1.048 | 195.8 | 45.92 | 1.134 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 4.0 | 1.0 | 131.19 | 1.029 | 0.64 | 8.86 | 0.984 | 60.7 | 47.23 | 1.257 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | 0.25 | 1.0 | 152.37 | 1.195 | 0.0 | 5.85 | 1.015 | 128.5 | 54.85 | 1.679 | 0.0 | 0.0 | 1.71 | 2 | 0 |
| 0.0 | 4.0 | 0.0 | 169.02 | 1.325 | 0.0 | 0.0 | 1.512 | 224.4 | 60.85 | 2.446 | 0.0 | 0.0 | 0.0 | 0 | 7 |


### show_ridge_0001_southwest_northeast, mu 0.7: 6 candidates; 8 of 8 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.25 | 0.0 | 121.08 | 1.0 | 14.88 | 0.32 | 1.339 | 83.7 | 43.59 | 1.08 | 0.0 | 0.0 | 0.0 | 0 | 26 |
| 1.0 | 0.25 | 1.0 | 121.36 | 1.002 | 13.64 | 0.15 | 1.361 | 97.9 | 43.69 | 1.102 | 0.0 | 0.0 | 0.0 | 0 | 5 |
| 1.0 | 4.0 | 0.0 | 124.43 | 1.028 | 3.37 | 0.53 | 1.375 | 64.0 | 44.79 | 1.213 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 4.0 | 1.0 | 124.72 | 1.03 | 3.36 | 0.33 | 1.378 | 78.1 | 44.9 | 1.215 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | 0.25 | 0.0 | 154.03 | 1.272 | 0.1 | 1.29 | 1.189 | 4591.7 | 55.45 | 1.393 | 0.0 | 0.0 | 20.06 | 2 | 9 |
| 0.0 | 0.25 | 1.0 | 154.68 | 1.278 | 0.2 | 1.21 | 1.13 | 5281.1 | 55.69 | 1.368 | 0.0 | 0.0 | 23.42 | 2 | 0 |


### show_ridge_0001_west_east, mu 0.5: 4 candidates; 6 of 8 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 4.0 | 1.0 | 133.27 | 1.0 | 0.57 | 11.55 | 0.869 | 254.4 | 47.98 | 1.241 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 0.25 | 1.0 | 134.45 | 1.009 | 4.87 | 8.55 | 1.062 | 156.2 | 48.4 | 1.107 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | 0.25 | 1.0 | 154.98 | 1.163 | 0.0 | 7.03 | 1.111 | 585.6 | 55.79 | 1.593 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 4.0 | 0.0 | 178.66 | 1.341 | 0.0 | 0.01 | 1.467 | 110.7 | 64.32 | 1.992 | 0.0 | 0.0 | 8.46 | 2 | 12 |


### show_ridge_0001_west_east, mu 0.7: 6 candidates; 8 of 8 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.25 | 1.0 | 123.31 | 1.0 | 14.03 | 1.05 | 1.087 | 52.5 | 44.39 | 1.03 | 0.0 | 0.0 | 0.0 | 0 | 8 |
| 1.0 | 0.25 | 0.0 | 125.22 | 1.015 | 7.77 | 0.51 | 1.299 | 57.6 | 45.08 | 1.095 | 0.0 | 0.0 | 0.0 | 0 | 36 |
| 1.0 | 4.0 | 1.0 | 128.28 | 1.04 | 0.71 | 1.17 | 1.227 | 62.1 | 46.18 | 1.354 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 4.0 | 0.0 | 128.84 | 1.045 | 1.15 | 0.45 | 1.33 | 63.2 | 46.38 | 1.21 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | 0.25 | 1.0 | 147.06 | 1.193 | 0.06 | 0.68 | 1.195 | 740.4 | 52.94 | 1.436 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | 4.0 | 0.0 | 150.37 | 1.219 | 0.08 | 1.81 | 1.156 | 358.3 | 54.13 | 1.412 | 0.0 | 0.0 | 0.0 | 0 | 1 |


### show_ridge_0002_west_east, mu 0.5: 5 candidates; 8 of 8 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.25 | 0.0 | 119.6 | 1.0 | 15.93 | 0.0 | 1.533 | 19.7 | 43.06 | 1.155 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 4.0 | 1.0 | 127.83 | 1.069 | 0.62 | 0.25 | 1.291 | 59.6 | 46.02 | 1.275 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 4.0 | 0.0 | 128.74 | 1.076 | 1.09 | 0.24 | 1.373 | 69.5 | 46.35 | 1.273 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | 4.0 | 1.0 | 141.19 | 1.181 | 0.0 | 0.13 | 1.387 | 275.2 | 50.83 | 1.508 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | 4.0 | 0.0 | 145.79 | 1.219 | 0.0 | 0.13 | 1.387 | 268.7 | 52.49 | 1.508 | 0.0 | 0.0 | 0.0 | 0 | 1 |


### show_ridge_0002_west_east, mu 0.7: 3 candidates; 8 of 8 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.25 | 0.0 | 119.6 | 1.0 | 15.93 | 0.0 | 2.146 | 30.5 | 43.06 | 1.155 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 4.0 | 0.0 | 126.74 | 1.06 | 0.59 | 0.0 | 1.695 | 75.0 | 45.63 | 1.318 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | 4.0 | 0.0 | 145.4 | 1.216 | 0.0 | 0.0 | 1.841 | 523.8 | 52.34 | 1.474 | 0.0 | 0.0 | 0.0 | 0 | 1 |


### show_ridge_0003_west_east, mu 0.5: 3 candidates; 4 of 8 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.25 | 1.0 | 120.53 | 1.0 | 12.41 | 6.97 | 1.046 | 69.5 | 43.39 | 1.18 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 4.0 | 1.0 | 126.69 | 1.051 | 0.34 | 5.23 | 1.157 | 88.5 | 45.61 | 1.32 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | 0.25 | 1.0 | 153.12 | 1.27 | 0.0 | 4.76 | 1.165 | 776.1 | 55.12 | 1.554 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### show_ridge_0003_west_east, mu 0.7: 4 candidates; 8 of 8 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.25 | 0.0 | 119.58 | 1.0 | 13.84 | 0.0 | 1.782 | 26.2 | 43.05 | 1.18 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 4.0 | 1.0 | 125.07 | 1.046 | 0.52 | 0.0 | 1.563 | 71.7 | 45.02 | 1.283 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | 4.0 | 1.0 | 137.65 | 1.151 | 0.0 | 0.0 | 1.543 | 279.9 | 49.55 | 1.531 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | 0.25 | 0.0 | 139.4 | 1.166 | 0.0 | 0.0 | 1.562 | 259.9 | 50.19 | 1.568 | 0.0 | 0.0 | 0.0 | 0 | 4 |


### show_ridge_0005_west_east, mu 0.5: 3 candidates; 4 of 8 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.25 | 1.0 | 220.39 | 1.0 | 25.29 | 10.32 | 1.275 | 62.8 | 79.34 | 1.178 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 4.0 | 1.0 | 237.22 | 1.076 | 1.37 | 8.78 | 1.157 | 97.7 | 85.4 | 1.242 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | 4.0 | 1.0 | 286.13 | 1.298 | 0.0 | 9.48 | 1.161 | 1199.2 | 103.01 | 1.544 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### show_ridge_0005_west_east, mu 0.7: 4 candidates; 8 of 8 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.25 | 0.0 | 220.09 | 1.0 | 27.01 | 0.0 | 1.785 | 28.8 | 79.23 | 1.176 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 4.0 | 0.0 | 234.66 | 1.066 | 0.38 | 0.21 | 1.336 | 61.7 | 84.48 | 1.306 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | 4.0 | 1.0 | 273.33 | 1.242 | 0.0 | 0.0 | 1.527 | 3171.2 | 98.4 | 1.529 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | 4.0 | 0.0 | 273.34 | 1.242 | 0.0 | 0.0 | 1.527 | 860.4 | 98.4 | 1.529 | 0.0 | 0.0 | 0.0 | 0 | 1 |


### show_stripe_0001_west_east, mu 0.5: 2 candidates; 2 of 8 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.25 | 1.0 | 79.66 | 1.0 | 8.42 | 3.39 | 1.282 | 61.2 | 28.68 | 1.181 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 4.0 | 1.0 | 86.55 | 1.086 | 1.75 | 4.13 | 1.242 | 144.9 | 31.16 | 1.216 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### show_stripe_0001_west_east, mu 0.7: 4 candidates; 8 of 8 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.25 | 1.0 | 79.66 | 1.0 | 8.42 | 0.0 | 1.794 | 30.4 | 28.68 | 1.181 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 4.0 | 0.0 | 85.34 | 1.071 | 1.62 | 0.0 | 1.539 | 81.4 | 30.72 | 1.263 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | 4.0 | 1.0 | 186.24 | 2.338 | 0.02 | 1.06 | 1.306 | 6796.7 | 67.05 | 1.449 | 0.0 | 0.0 | 33.5 | 10 | 0 |
| 0.0 | 0.25 | 0.0 | 190.5 | 2.391 | 0.02 | 1.06 | 1.306 | 4803.0 | 68.58 | 1.461 | 0.0 | 0.0 | 33.5 | 10 | 0 |


### show_stripe_0002_southwest_northeast, mu 0.5: 5 candidates; 8 of 8 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.25 | 1.0 | 117.24 | 1.0 | 5.62 | 4.01 | 1.239 | 187.4 | 42.21 | 1.232 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 4.0 | 1.0 | 121.12 | 1.033 | 3.21 | 4.09 | 1.154 | 126.2 | 43.6 | 1.273 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | 0.25 | 1.0 | 191.61 | 1.634 | 0.0 | 0.51 | 1.163 | 1719.3 | 68.98 | 2.02 | 0.0 | 0.0 | 7.24 | 2 | 2 |
| 1.0 | 0.25 | 0.0 | 239.8 | 2.045 | 0.0 | 0.26 | 1.333 | 315.3 | 86.33 | 2.147 | 0.0 | 0.0 | 10.07 | 8 | 31 |
| 0.0 | 0.25 | 0.0 | 251.11 | 2.142 | 0.0 | 0.0 | 1.624 | 1122.3 | 90.4 | 1.721 | 0.0 | 0.0 | 8.83 | 2 | 2 |


### show_stripe_0002_southwest_northeast, mu 0.7: 4 candidates; 8 of 8 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.25 | 1.0 | 112.74 | 1.0 | 8.07 | 0.0 | 1.777 | 35.8 | 40.59 | 1.224 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 4.0 | 1.0 | 118.93 | 1.055 | 4.01 | 0.0 | 1.629 | 240.7 | 42.82 | 1.262 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 4.0 | 0.0 | 120.78 | 1.071 | 3.7 | 0.0 | 1.55 | 195.8 | 43.48 | 1.258 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | 4.0 | 0.0 | 179.64 | 1.593 | 0.0 | 0.0 | 1.652 | 817.6 | 64.67 | 1.883 | 0.0 | 0.0 | 7.26 | 2 | 2 |


### ssw_terrain_0027_rsrhobandt_mu0p7_2, mu 0.5: 4 candidates; 8 of 8 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.25 | 1.0 | 75.74 | 1.0 | 0.0 | 0.06 | 1.404 | 172.4 | 27.27 | 1.475 | 0.0 | 0.0 | 2.18 | 1 | 54 |
| 1.0 | 4.0 | 1.0 | 75.76 | 1.0 | 0.0 | 0.06 | 1.414 | 162.1 | 27.27 | 1.606 | 0.0 | 0.0 | 2.18 | 1 | 54 |
| 1.0 | 0.25 | 0.0 | 76.64 | 1.012 | 0.18 | 0.02 | 1.43 | 125.7 | 27.59 | 1.296 | 0.0 | 0.0 | 2.57 | 1 | 41 |
| 1.0 | 4.0 | 0.0 | 80.79 | 1.067 | 0.0 | 0.0 | 1.556 | 210.1 | 29.08 | 1.506 | 0.0 | 0.0 | 2.57 | 1 | 100 |


### ssw_terrain_0027_rsrhobandt_mu0p7_2, mu 0.7: 4 candidates; 8 of 8 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.25 | 0.0 | 78.02 | 1.0 | 0.03 | 0.0 | 1.974 | 155.2 | 28.09 | 1.424 | 0.0 | 0.0 | 2.18 | 1 | 83 |
| 1.0 | 4.0 | 0.0 | 78.02 | 1.0 | 0.03 | 0.0 | 1.974 | 155.2 | 28.09 | 1.424 | 0.0 | 0.0 | 2.18 | 1 | 84 |
| 1.0 | 4.0 | 1.0 | 78.92 | 1.012 | 0.0 | 0.02 | 1.447 | 225.5 | 28.41 | 1.599 | 0.0 | 0.0 | 2.18 | 1 | 70 |
| 0.0 | 4.0 | 0.0 | 86.62 | 1.11 | 0.0 | 0.0 | 1.804 | 605.1 | 31.18 | 1.544 | 0.0 | 0.0 | 2.18 | 1 | 627 |


### ssw_terrain_0027_rsrhobandt_mu0p7_4, mu 0.5: 5 candidates; 8 of 8 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 4.0 | 1.0 | 66.1 | 1.0 | 0.0 | 0.41 | 1.147 | 287.4 | 23.79 | 1.597 | 0.0 | 0.0 | 1.79 | 1 | 16 |
| 1.0 | 4.0 | 0.0 | 66.34 | 1.004 | 0.21 | 0.13 | 1.248 | 1423.9 | 23.88 | 1.275 | 0.0 | 0.0 | 1.79 | 1 | 19 |
| 1.0 | 0.25 | 1.0 | 66.48 | 1.006 | 0.23 | 0.0 | 1.494 | 980.2 | 23.93 | 1.275 | 0.0 | 0.0 | 1.79 | 1 | 40 |
| 1.0 | 0.25 | 0.0 | 66.49 | 1.006 | 0.23 | 0.0 | 1.546 | 710.1 | 23.94 | 1.275 | 0.0 | 0.0 | 1.79 | 1 | 34 |
| 0.0 | 4.0 | 1.0 | 71.36 | 1.08 | 0.0 | 0.0 | 1.608 | 410.8 | 25.69 | 1.564 | 0.0 | 0.0 | 3.93 | 3 | 54 |


### ssw_terrain_0027_rsrhobandt_mu0p7_4, mu 0.7: 1 candidates; 8 of 8 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 4.0 | 1.0 | 66.1 | 1.0 | 0.0 | 0.0 | 1.606 | 215.9 | 23.79 | 1.597 | 0.0 | 0.0 | 1.79 | 1 | 18 |


16 distinct candidates in frontier.json.
