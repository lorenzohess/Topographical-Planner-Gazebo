# Sweep showcase_rho_fixed (fixed mode)

Written 2026-11-21 16:44. Runs done: 144 of 144, 3 workers, 1.8 h.

## Outcomes

| route | runs | goal | interrupted | limit | no_progress | stuck |
|---|---|---|---|---|---|---|
| show_iso_0001_northwest_southeast | 18 | 18 | 0 | 0 | 0 | 0 |
| show_iso_0001_south_north | 18 | 18 | 0 | 0 | 0 | 0 |
| show_iso_0001_southwest_northeast | 18 | 18 | 0 | 0 | 0 | 0 |
| show_iso_0001_west_east | 18 | 12 | 0 | 3 | 0 | 3 |
| show_ridge_0001_northwest_southeast | 18 | 12 | 2 | 1 | 3 | 0 |
| show_ridge_0001_south_north | 18 | 12 | 0 | 0 | 6 | 0 |
| show_ridge_0001_southwest_northeast | 18 | 15 | 0 | 0 | 3 | 0 |
| show_ridge_0001_west_east | 18 | 18 | 0 | 0 | 0 | 0 |
| all | 144 | 123 | 2 | 4 | 12 | 3 |


## Goal rate per parameter value

| parameter | value | goal rate | mean length (goal) [m] | mean risk exposure (goal) [m] | mean tilt exposure (goal) [m] | median plan p95 [ms] | plan p95 <= 50 ms |
|---|---|---|---|---|---|---|---|
| mu | 0.5 | 75 % (54/72) | 142.0 | 0.12 | 2.39 | 175.8 | 1 % (1/72) |
| mu | 0.7 | 96 % (69/72) | 132.7 | 1.45 | 0.33 | 149.1 | 4 % (3/72) |
| costfield.risk_lambda | 0.0 | 75 % (36/48) | 145.9 | 0.03 | 1.11 | 549.3 | 0 % (0/48) |
| costfield.risk_lambda | 0.5 | 88 % (42/48) | 132.6 | 0.77 | 1.17 | 113.3 | 0 % (0/48) |
| costfield.risk_lambda | 1.0 | 94 % (45/48) | 133.4 | 1.63 | 1.39 | 90.6 | 8 % (4/48) |
| costfield.risk_weight | 0.25 | 85 % (41/48) | 136.3 | 1.61 | 1.24 | 163.1 | 4 % (2/48) |
| costfield.risk_weight | 1.0 | 85 % (41/48) | 136.5 | 0.58 | 1.21 | 166.3 | 2 % (1/48) |
| costfield.risk_weight | 4.0 | 85 % (41/48) | 137.6 | 0.4 | 1.25 | 162.4 | 2 % (1/48) |


## Frontier candidates (per route and mu)

Not dominated on path length, risk exposure, planning time p95 by another run that reaches the goal on the same route at the same mu.


### show_iso_0001_northwest_southeast, mu 0.5: 4 candidates; 9 of 9 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.25 | 125.2 | 1.0 | 0.17 | 1.0 | 1.117 | 108.0 | 45.07 | 1.366 | 0.0 | 0.0 | 0.0 | 0 | 111 |
| 0.5 | 0.25 | 125.6 | 1.003 | 0.02 | 0.37 | 1.312 | 189.4 | 45.22 | 1.464 | 0.0 | 0.0 | 0.0 | 0 | 114 |
| 1.0 | 4.0 | 131.36 | 1.049 | 0.07 | 0.91 | 1.117 | 153.5 | 47.29 | 1.394 | 0.0 | 0.0 | 2.09 | 2 | 130 |
| 0.0 | 4.0 | 137.03 | 1.094 | 0.0 | 0.23 | 1.316 | 382.6 | 49.33 | 1.639 | 0.0 | 0.0 | 2.04 | 2 | 355 |


### show_iso_0001_northwest_southeast, mu 0.7: 3 candidates; 9 of 9 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.25 | 124.9 | 1.0 | 0.13 | 0.02 | 1.454 | 208.4 | 44.97 | 1.38 | 0.0 | 0.0 | 0.0 | 0 | 164 |
| 0.5 | 4.0 | 125.39 | 1.004 | 0.01 | 0.0 | 1.746 | 309.3 | 45.14 | 1.459 | 0.0 | 0.0 | 0.0 | 0 | 164 |
| 1.0 | 4.0 | 126.0 | 1.009 | 0.0 | 0.0 | 1.891 | 162.9 | 45.36 | 1.539 | 0.0 | 0.0 | 0.0 | 0 | 53 |


### show_iso_0001_south_north, mu 0.5: 3 candidates; 9 of 9 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | 0.25 | 131.64 | 1.0 | 0.0 | 0.0 | 1.512 | 182.4 | 47.39 | 1.59 | 0.0 | 0.0 | 2.06 | 2 | 125 |
| 0.5 | 4.0 | 134.63 | 1.023 | 0.0 | 0.14 | 1.234 | 76.2 | 48.47 | 1.55 | 0.0 | 0.0 | 0.0 | 0 | 48 |
| 1.0 | 4.0 | 134.63 | 1.023 | 0.24 | 0.13 | 1.412 | 71.4 | 48.47 | 1.342 | 0.0 | 0.0 | 0.0 | 0 | 82 |


### show_iso_0001_south_north, mu 0.7: 4 candidates; 9 of 9 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | 1.0 | 127.13 | 1.0 | 0.0 | 0.0 | 1.932 | 101.9 | 45.77 | 1.668 | 0.0 | 0.0 | 0.0 | 0 | 43 |
| 1.0 | 1.0 | 131.0 | 1.03 | 0.32 | 0.0 | 1.558 | 67.6 | 47.16 | 1.303 | 0.0 | 0.0 | 0.0 | 0 | 30 |
| 1.0 | 4.0 | 131.34 | 1.033 | 0.23 | 0.0 | 1.558 | 70.4 | 47.28 | 1.366 | 0.0 | 0.0 | 0.0 | 0 | 48 |
| 0.5 | 4.0 | 133.02 | 1.046 | 0.0 | 0.0 | 1.552 | 100.5 | 47.89 | 1.604 | 0.0 | 0.0 | 0.0 | 0 | 64 |


### show_iso_0001_southwest_northeast, mu 0.5: 3 candidates; 9 of 9 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 0.25 | 124.33 | 1.0 | 0.09 | 0.9 | 0.987 | 86.3 | 44.76 | 1.368 | 0.0 | 0.0 | 0.0 | 0 | 18 |
| 1.0 | 4.0 | 125.47 | 1.009 | 0.12 | 0.57 | 1.308 | 85.0 | 45.17 | 1.379 | 0.0 | 0.0 | 0.0 | 0 | 23 |
| 0.0 | 1.0 | 134.09 | 1.079 | 0.0 | 1.26 | 1.191 | 128.5 | 48.27 | 1.623 | 0.0 | 0.0 | 0.0 | 0 | 146 |


### show_iso_0001_southwest_northeast, mu 0.7: 4 candidates; 9 of 9 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 0.25 | 124.21 | 1.0 | 0.22 | 0.08 | 1.365 | 163.1 | 44.72 | 1.383 | 0.0 | 0.0 | 0.0 | 0 | 23 |
| 1.0 | 4.0 | 125.05 | 1.007 | 0.12 | 0.05 | 1.439 | 149.1 | 45.02 | 1.402 | 0.0 | 0.0 | 0.0 | 0 | 25 |
| 0.5 | 4.0 | 126.24 | 1.016 | 0.03 | 0.0 | 1.511 | 173.0 | 45.45 | 1.437 | 0.0 | 0.0 | 0.0 | 0 | 25 |
| 0.0 | 1.0 | 137.02 | 1.103 | 0.0 | 0.0 | 1.717 | 143.8 | 49.33 | 1.559 | 0.0 | 0.0 | 0.0 | 0 | 77 |


### show_iso_0001_west_east, mu 0.5: 3 candidates; 3 of 9 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 1.0 | 124.8 | 1.0 | 0.43 | 2.06 | 0.877 | 51.7 | 44.93 | 1.221 | 0.0 | 0.0 | 0.0 | 0 | 63 |
| 1.0 | 4.0 | 124.87 | 1.001 | 0.31 | 2.14 | 0.877 | 58.4 | 44.95 | 1.286 | 0.0 | 0.0 | 0.0 | 0 | 49 |
| 1.0 | 0.25 | 126.93 | 1.017 | 1.2 | 3.93 | 0.877 | 50.2 | 45.69 | 1.11 | 0.0 | 0.0 | 0.0 | 0 | 19 |


### show_iso_0001_west_east, mu 0.7: 3 candidates; 9 of 9 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.25 | 123.07 | 1.0 | 0.35 | 0.22 | 1.228 | 45.7 | 44.3 | 1.294 | 0.0 | 0.0 | 0.0 | 0 | 6 |
| 1.0 | 4.0 | 123.77 | 1.006 | 0.16 | 0.22 | 1.228 | 44.9 | 44.56 | 1.308 | 0.0 | 0.0 | 0.0 | 0 | 6 |
| 0.0 | 4.0 | 185.7 | 1.509 | 0.0 | 0.07 | 1.415 | 1467.6 | 66.85 | 1.547 | 0.0 | 0.0 | 7.71 | 6 | 467 |


### show_ridge_0001_northwest_southeast, mu 0.5: 2 candidates; 6 of 9 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.25 | 144.08 | 1.0 | 0.37 | 4.44 | 1.16 | 68.0 | 51.87 | 1.361 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 1.0 | 144.7 | 1.004 | 0.12 | 4.29 | 1.16 | 49.1 | 52.09 | 1.358 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### show_ridge_0001_northwest_southeast, mu 0.7: 4 candidates; 6 of 9 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.25 | 120.45 | 1.0 | 5.39 | 0.03 | 1.443 | 70.6 | 43.36 | 1.097 | 0.0 | 0.0 | 0.0 | 0 | 26 |
| 1.0 | 1.0 | 121.35 | 1.007 | 3.05 | 0.09 | 1.419 | 107.3 | 43.69 | 1.237 | 0.0 | 0.0 | 0.0 | 0 | 12 |
| 0.5 | 1.0 | 121.36 | 1.008 | 3.0 | 0.04 | 1.456 | 113.5 | 43.69 | 1.264 | 0.0 | 0.0 | 0.0 | 0 | 12 |
| 1.0 | 4.0 | 124.0 | 1.029 | 1.71 | 0.39 | 1.348 | 108.5 | 44.64 | 1.249 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### show_ridge_0001_south_north, mu 0.5: 1 candidates; 3 of 9 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | 0.25 | 155.0 | 1.0 | 0.0 | 4.51 | 1.067 | 402.7 | 55.8 | 1.713 | 0.0 | 0.0 | 0.0 | 0 | 13 |


### show_ridge_0001_south_north, mu 0.7: 5 candidates; 9 of 9 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.25 | 121.42 | 1.0 | 14.78 | 0.31 | 1.401 | 44.7 | 43.71 | 1.058 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 1.0 | 126.57 | 1.042 | 1.41 | 0.82 | 1.343 | 106.8 | 45.57 | 1.144 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.5 | 1.0 | 127.21 | 1.048 | 0.74 | 0.76 | 1.233 | 69.9 | 45.79 | 1.244 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 4.0 | 128.57 | 1.059 | 0.72 | 1.32 | 1.302 | 61.8 | 46.29 | 1.214 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | 0.25 | 146.85 | 1.209 | 0.05 | 0.33 | 1.381 | 549.3 | 52.86 | 1.414 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### show_ridge_0001_southwest_northeast, mu 0.5: 2 candidates; 6 of 9 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 4.0 | 142.84 | 1.0 | 0.25 | 2.77 | 1.239 | 79.3 | 51.42 | 1.302 | 0.0 | 0.0 | 0.0 | 0 | 7 |
| 1.0 | 0.25 | 178.79 | 1.252 | 0.16 | 4.74 | 1.183 | 177.8 | 64.36 | 1.322 | 0.0 | 0.0 | 0.0 | 0 | 3 |


### show_ridge_0001_southwest_northeast, mu 0.7: 5 candidates; 9 of 9 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.25 | 121.36 | 1.0 | 13.64 | 0.15 | 1.361 | 93.5 | 43.69 | 1.102 | 0.0 | 0.0 | 0.0 | 0 | 5 |
| 0.5 | 0.25 | 123.26 | 1.016 | 6.3 | 0.3 | 1.38 | 75.2 | 44.37 | 1.172 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 1.0 | 123.94 | 1.021 | 4.23 | 0.52 | 1.263 | 82.8 | 44.62 | 1.202 | 0.0 | 0.0 | 0.0 | 0 | 1 |
| 1.0 | 4.0 | 124.72 | 1.028 | 3.36 | 0.33 | 1.378 | 83.3 | 44.9 | 1.215 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | 1.0 | 154.68 | 1.275 | 0.2 | 1.21 | 1.13 | 4787.6 | 55.69 | 1.368 | 0.0 | 0.0 | 23.42 | 2 | 1 |


### show_ridge_0001_west_east, mu 0.5: 1 candidates; 9 of 9 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 4.0 | 163.1 | 1.0 | 0.0 | 5.03 | 0.788 | 160.2 | 58.72 | 1.662 | 0.0 | 0.0 | 0.0 | 0 | 6 |


### show_ridge_0001_west_east, mu 0.7: 5 candidates; 9 of 9 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.25 | 123.31 | 1.0 | 14.03 | 1.05 | 1.087 | 53.2 | 44.39 | 1.03 | 0.0 | 0.0 | 0.0 | 0 | 13 |
| 1.0 | 1.0 | 126.02 | 1.022 | 2.02 | 0.5 | 1.296 | 99.9 | 45.37 | 1.191 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.5 | 1.0 | 127.24 | 1.032 | 0.98 | 1.3 | 1.182 | 81.0 | 45.81 | 1.242 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 4.0 | 128.28 | 1.04 | 0.71 | 1.17 | 1.227 | 59.6 | 46.18 | 1.354 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | 1.0 | 147.06 | 1.193 | 0.06 | 0.68 | 1.195 | 643.6 | 52.94 | 1.436 | 0.0 | 0.0 | 0.0 | 0 | 0 |


17 distinct candidates in frontier.json.
