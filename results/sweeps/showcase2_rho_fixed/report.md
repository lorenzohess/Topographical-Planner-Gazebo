# Sweep showcase2_rho_fixed (fixed mode)

Written 2026-11-21 19:15. Runs done: 90 of 90, 3 workers, 1.05 h.

## Outcomes

| route | runs | goal | no_progress |
|---|---|---|---|
| show_ridge_0002_west_east | 18 | 18 | 0 |
| show_ridge_0003_west_east | 18 | 18 | 0 |
| show_ridge_0005_west_east | 18 | 18 | 0 |
| show_stripe_0001_west_east | 18 | 15 | 3 |
| show_stripe_0002_southwest_northeast | 18 | 18 | 0 |
| all | 90 | 87 | 3 |


## Goal rate per parameter value

| parameter | value | goal rate | mean length (goal) [m] | mean risk exposure (goal) [m] | mean tilt exposure (goal) [m] | median plan p95 [ms] | plan p95 <= 50 ms |
|---|---|---|---|---|---|---|---|
| mu | 0.5 | 93 % (42/45) | 153.4 | 4.33 | 4.2 | 106.6 | 7 % (3/45) |
| mu | 0.7 | 100 % (45/45) | 151.2 | 4.24 | 0.08 | 125.1 | 16 % (7/45) |
| costfield.risk_lambda | 0.0 | 90 % (27/30) | 188.5 | 0.0 | 1.62 | 909.6 | 0 % (0/30) |
| costfield.risk_lambda | 0.5 | 100 % (30/30) | 136.7 | 5.33 | 2.22 | 81.1 | 7 % (2/30) |
| costfield.risk_lambda | 1.0 | 100 % (30/30) | 135.2 | 7.09 | 2.33 | 72.1 | 27 % (8/30) |
| costfield.risk_weight | 0.25 | 97 % (29/30) | 149.9 | 8.08 | 2.11 | 65.3 | 33 % (10/30) |
| costfield.risk_weight | 1.0 | 97 % (29/30) | 152.2 | 3.77 | 2.0 | 135.2 | 0 % (0/30) |
| costfield.risk_weight | 4.0 | 97 % (29/30) | 154.6 | 1.01 | 2.11 | 106.9 | 0 % (0/30) |


## Frontier candidates (per route and mu)

Not dominated on path length, risk exposure, planning time p95 by another run that reaches the goal on the same route at the same mu.


### show_ridge_0002_west_east, mu 0.5: 6 candidates; 9 of 9 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.25 | 119.6 | 1.0 | 15.93 | 0.0 | 1.533 | 21.7 | 43.06 | 1.155 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.5 | 0.25 | 121.88 | 1.019 | 9.9 | 0.0 | 1.504 | 51.0 | 43.88 | 1.211 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 1.0 | 124.04 | 1.037 | 6.77 | 0.03 | 1.448 | 92.0 | 44.65 | 1.198 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.5 | 1.0 | 124.87 | 1.044 | 3.95 | 0.33 | 1.276 | 78.8 | 44.95 | 1.241 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.5 | 4.0 | 127.83 | 1.069 | 0.62 | 0.25 | 1.291 | 53.9 | 46.02 | 1.275 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | 1.0 | 141.19 | 1.181 | 0.0 | 0.13 | 1.387 | 222.8 | 50.83 | 1.508 | 0.0 | 0.0 | 0.0 | 0 | 1 |


### show_ridge_0002_west_east, mu 0.7: 6 candidates; 9 of 9 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.25 | 119.6 | 1.0 | 15.93 | 0.0 | 2.146 | 30.5 | 43.06 | 1.155 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.5 | 0.25 | 121.8 | 1.018 | 9.38 | 0.0 | 1.897 | 65.3 | 43.85 | 1.211 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 1.0 | 123.83 | 1.035 | 4.05 | 0.0 | 1.83 | 131.3 | 44.58 | 1.239 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.5 | 1.0 | 123.84 | 1.035 | 4.05 | 0.0 | 1.833 | 121.5 | 44.58 | 1.24 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.5 | 4.0 | 126.74 | 1.06 | 0.59 | 0.0 | 1.695 | 81.1 | 45.63 | 1.318 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | 0.25 | 145.4 | 1.216 | 0.0 | 0.0 | 1.841 | 531.1 | 52.34 | 1.474 | 0.0 | 0.0 | 0.0 | 0 | 1 |


### show_ridge_0003_west_east, mu 0.5: 4 candidates; 9 of 9 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.25 | 120.87 | 1.0 | 12.42 | 6.91 | 1.041 | 53.5 | 43.51 | 1.18 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.5 | 0.25 | 121.92 | 1.009 | 7.08 | 4.7 | 1.203 | 60.0 | 43.89 | 1.213 | 0.0 | 0.0 | 0.0 | 0 | 15 |
| 0.5 | 4.0 | 126.69 | 1.048 | 0.34 | 5.23 | 1.157 | 58.5 | 45.61 | 1.32 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | 1.0 | 146.35 | 1.211 | 0.0 | 3.84 | 1.198 | 297.6 | 52.69 | 1.565 | 0.0 | 0.0 | 0.0 | 0 | 1 |


### show_ridge_0003_west_east, mu 0.7: 6 candidates; 9 of 9 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.25 | 119.58 | 1.0 | 13.84 | 0.0 | 1.782 | 29.3 | 43.05 | 1.18 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.5 | 0.25 | 120.67 | 1.009 | 9.01 | 0.0 | 1.708 | 43.9 | 43.44 | 1.211 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 1.0 | 124.11 | 1.038 | 1.42 | 0.0 | 1.587 | 105.6 | 44.68 | 1.281 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.5 | 4.0 | 125.07 | 1.046 | 0.52 | 0.0 | 1.563 | 75.2 | 45.02 | 1.283 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 4.0 | 125.07 | 1.046 | 0.52 | 0.0 | 1.563 | 75.2 | 45.02 | 1.283 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | 0.25 | 137.65 | 1.151 | 0.0 | 0.0 | 1.543 | 270.5 | 49.55 | 1.531 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### show_ridge_0005_west_east, mu 0.5: 5 candidates; 9 of 9 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.25 | 220.39 | 1.0 | 25.29 | 10.32 | 1.275 | 45.0 | 79.34 | 1.178 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.5 | 0.25 | 224.94 | 1.021 | 16.61 | 9.84 | 1.192 | 56.5 | 80.98 | 1.203 | 0.0 | 0.0 | 0.0 | 0 | 8 |
| 1.0 | 1.0 | 227.76 | 1.033 | 9.28 | 9.04 | 1.115 | 64.6 | 82.0 | 1.219 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 4.0 | 237.58 | 1.078 | 1.82 | 9.7 | 1.165 | 66.8 | 85.53 | 1.25 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | 1.0 | 286.13 | 1.298 | 0.0 | 9.48 | 1.161 | 614.6 | 103.01 | 1.544 | 0.0 | 0.0 | 0.0 | 0 | 2 |


### show_ridge_0005_west_east, mu 0.7: 5 candidates; 9 of 9 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.25 | 220.09 | 1.0 | 27.01 | 0.0 | 1.785 | 25.2 | 79.23 | 1.176 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.5 | 0.25 | 221.75 | 1.008 | 20.33 | 0.0 | 1.614 | 58.2 | 79.83 | 1.203 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 1.0 | 224.41 | 1.02 | 10.33 | 0.0 | 1.494 | 120.7 | 80.79 | 1.219 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 4.0 | 234.66 | 1.066 | 0.38 | 0.21 | 1.336 | 65.3 | 84.48 | 1.306 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | 1.0 | 273.33 | 1.242 | 0.0 | 0.0 | 1.527 | 3094.1 | 98.4 | 1.529 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### show_stripe_0001_west_east, mu 0.5: 3 candidates; 6 of 9 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.25 | 79.66 | 1.0 | 8.42 | 3.39 | 1.282 | 50.0 | 28.68 | 1.181 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 1.0 | 83.5 | 1.048 | 5.49 | 4.11 | 1.087 | 71.3 | 30.06 | 1.189 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 4.0 | 88.73 | 1.114 | 1.31 | 3.81 | 1.23 | 72.1 | 31.94 | 1.245 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### show_stripe_0001_west_east, mu 0.7: 7 candidates; 9 of 9 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.25 | 79.66 | 1.0 | 8.42 | 0.0 | 1.794 | 24.4 | 28.68 | 1.181 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 1.0 | 83.38 | 1.047 | 3.96 | 0.0 | 1.505 | 161.4 | 30.02 | 1.187 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.5 | 1.0 | 83.74 | 1.051 | 3.6 | 0.01 | 1.475 | 187.2 | 30.14 | 1.223 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.5 | 0.25 | 84.04 | 1.055 | 3.32 | 0.0 | 1.544 | 100.0 | 30.25 | 1.213 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 4.0 | 85.34 | 1.071 | 1.62 | 0.0 | 1.539 | 84.7 | 30.72 | 1.263 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.5 | 4.0 | 86.59 | 1.087 | 1.31 | 0.0 | 1.556 | 112.7 | 31.17 | 1.271 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | 4.0 | 186.24 | 2.338 | 0.02 | 1.06 | 1.306 | 6480.3 | 67.05 | 1.449 | 0.0 | 0.0 | 33.5 | 10 | 0 |


### show_stripe_0002_southwest_northeast, mu 0.5: 4 candidates; 9 of 9 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.25 | 117.24 | 1.0 | 5.62 | 4.01 | 1.239 | 137.8 | 42.21 | 1.232 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 1.0 | 118.99 | 1.015 | 4.57 | 3.85 | 1.234 | 133.9 | 42.84 | 1.243 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 4.0 | 121.64 | 1.038 | 3.64 | 4.06 | 1.191 | 106.9 | 43.79 | 1.261 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | 0.25 | 200.61 | 1.711 | 0.0 | 0.04 | 1.422 | 2097.0 | 72.22 | 1.721 | 0.0 | 0.0 | 8.83 | 2 | 2 |


### show_stripe_0002_southwest_northeast, mu 0.7: 4 candidates; 9 of 9 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.25 | 112.74 | 1.0 | 8.07 | 0.0 | 1.777 | 34.4 | 40.59 | 1.224 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.5 | 1.0 | 114.54 | 1.016 | 7.13 | 0.0 | 1.552 | 223.5 | 41.23 | 1.232 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 4.0 | 118.93 | 1.055 | 4.01 | 0.0 | 1.629 | 204.2 | 42.82 | 1.262 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | 4.0 | 179.64 | 1.593 | 0.0 | 0.0 | 1.602 | 909.6 | 64.67 | 1.883 | 0.0 | 0.0 | 7.26 | 2 | 2 |


17 distinct candidates in frontier.json.
