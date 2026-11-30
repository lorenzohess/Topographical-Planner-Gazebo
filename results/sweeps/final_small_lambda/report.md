# Sweep final_small_lambda (fixed mode)

Written 2026-11-30 09:23. Runs done: 100 of 100, 3 workers, 1.11 h.

## Outcomes

| route | runs | goal | limit | no_progress |
|---|---|---|---|---|
| show_iso_0001_west_east | 10 | 9 | 1 | 0 |
| show_ridge_0001_southwest_northeast | 10 | 10 | 0 | 0 |
| show_ridge_0001_west_east | 10 | 10 | 0 | 0 |
| show_ridge_0002_west_east | 10 | 10 | 0 | 0 |
| show_ridge_0003_west_east | 10 | 10 | 0 | 0 |
| show_ridge_0005_west_east | 10 | 10 | 0 | 0 |
| show_stripe_0001_west_east | 10 | 9 | 0 | 1 |
| show_stripe_0002_southwest_northeast | 10 | 9 | 0 | 1 |
| ssw_terrain_0027_rsrhobandt_mu0p7_2 | 10 | 10 | 0 | 0 |
| ssw_terrain_0027_rsrhobandt_mu0p7_4 | 10 | 10 | 0 | 0 |
| all | 100 | 97 | 1 | 2 |


## Goal rate per parameter value

| parameter | value | goal rate | mean length (goal) [m] | mean risk exposure (goal) [m] | mean tilt exposure (goal) [m] | median plan p95 [ms] | plan p95 <= 50 ms |
|---|---|---|---|---|---|---|---|
| mu | 0.5 | 94 % (47/50) | 131.7 | 0.64 | 4.25 | 219.0 | 0 % (0/50) |
| mu | 0.7 | 100 % (50/50) | 131.2 | 0.79 | 0.21 | 188.4 | 0 % (0/50) |
| costfield.risk_lambda | 0.0 | 95 % (19/20) | 157.8 | 0.01 | 1.73 | 811.5 | 0 % (0/20) |
| costfield.risk_lambda | 0.25 | 90 % (18/20) | 133.7 | 0.46 | 2.14 | 381.2 | 0 % (0/20) |
| costfield.risk_lambda | 0.5 | 100 % (20/20) | 122.9 | 1.04 | 2.2 | 140.6 | 0 % (0/20) |
| costfield.risk_lambda | 0.75 | 100 % (20/20) | 122.2 | 1.01 | 2.37 | 122.2 | 0 % (0/20) |
| costfield.risk_lambda | 1.0 | 100 % (20/20) | 122.2 | 1.01 | 2.37 | 116.0 | 0 % (0/20) |


## Frontier candidates (per route and mu)

Not dominated on path length, risk exposure, tilt exposure, planning time p95 by another run that reaches the goal on the same route at the same mu.


### show_iso_0001_west_east, mu 0.5: 3 candidates; 4 of 5 runs reach the goal

| costfield.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 124.87 | 1.0 | 0.31 | 2.14 | 0.877 | 57.3 | 44.95 | 1.286 | 0.0 | 0.0 | 0.0 | 0 | 15 |
| 0.5 | 131.46 | 1.053 | 0.13 | 0.55 | 1.19 | 303.3 | 47.32 | 1.373 | 0.0 | 0.0 | 1.72 | 2 | 45 |
| 0.0 | 188.83 | 1.512 | 0.0 | 1.56 | 1.011 | 1749.1 | 67.98 | 1.688 | 0.0 | 0.0 | 2.75 | 2 | 314 |


### show_iso_0001_west_east, mu 0.7: 4 candidates; 5 of 5 runs reach the goal

| costfield.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 123.77 | 1.0 | 0.16 | 0.22 | 1.228 | 53.9 | 44.56 | 1.308 | 0.0 | 0.0 | 0.0 | 0 | 6 |
| 0.5 | 130.4 | 1.054 | 0.19 | 0.0 | 1.51 | 228.4 | 46.94 | 1.372 | 0.0 | 0.0 | 1.72 | 2 | 41 |
| 0.25 | 147.34 | 1.19 | 0.0 | 0.21 | 1.271 | 1142.6 | 53.04 | 1.663 | 0.0 | 0.0 | 4.84 | 2 | 218 |
| 0.0 | 185.7 | 1.5 | 0.0 | 0.07 | 1.415 | 1760.9 | 66.85 | 1.547 | 0.0 | 0.0 | 7.71 | 6 | 467 |


### show_ridge_0001_southwest_northeast, mu 0.5: 4 candidates; 5 of 5 runs reach the goal

| costfield.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 130.52 | 1.0 | 2.04 | 7.23 | 1.084 | 140.6 | 46.99 | 1.208 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 131.19 | 1.005 | 0.64 | 8.86 | 0.984 | 78.2 | 47.23 | 1.257 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.25 | 147.74 | 1.132 | 0.76 | 7.86 | 1.084 | 236.0 | 53.19 | 1.25 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | 152.37 | 1.167 | 0.0 | 5.85 | 1.015 | 159.9 | 54.85 | 1.679 | 0.0 | 0.0 | 1.71 | 2 | 0 |


### show_ridge_0001_southwest_northeast, mu 0.7: 3 candidates; 5 of 5 runs reach the goal

| costfield.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 124.72 | 1.0 | 3.36 | 0.33 | 1.378 | 81.5 | 44.9 | 1.215 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.25 | 141.07 | 1.131 | 1.66 | 0.44 | 1.378 | 188.4 | 50.79 | 1.24 | 0.0 | 0.0 | 0.0 | 0 | 1 |
| 0.0 | 154.68 | 1.24 | 0.2 | 1.21 | 1.13 | 5884.9 | 55.69 | 1.368 | 0.0 | 0.0 | 23.42 | 2 | 0 |


### show_ridge_0001_west_east, mu 0.5: 4 candidates; 5 of 5 runs reach the goal

| costfield.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 132.67 | 1.0 | 0.97 | 11.39 | 0.869 | 513.8 | 47.76 | 1.242 | 0.0 | 0.0 | 0.0 | 0 | 1 |
| 0.75 | 133.27 | 1.005 | 0.57 | 11.55 | 0.869 | 234.5 | 47.98 | 1.241 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.25 | 138.76 | 1.046 | 0.0 | 12.39 | 0.892 | 381.2 | 49.95 | 1.495 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | 154.98 | 1.168 | 0.0 | 7.03 | 1.111 | 568.7 | 55.79 | 1.593 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### show_ridge_0001_west_east, mu 0.7: 3 candidates; 5 of 5 runs reach the goal

| costfield.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 128.28 | 1.0 | 0.71 | 1.17 | 1.227 | 74.8 | 46.18 | 1.354 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.25 | 128.37 | 1.001 | 0.59 | 1.25 | 1.228 | 116.2 | 46.21 | 1.355 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | 147.06 | 1.146 | 0.06 | 0.68 | 1.195 | 763.4 | 52.94 | 1.436 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### show_ridge_0002_west_east, mu 0.5: 3 candidates; 5 of 5 runs reach the goal

| costfield.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 127.83 | 1.0 | 0.62 | 0.25 | 1.291 | 67.4 | 46.02 | 1.275 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.25 | 128.6 | 1.006 | 0.52 | 0.25 | 1.291 | 105.4 | 46.29 | 1.373 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | 141.19 | 1.105 | 0.0 | 0.13 | 1.387 | 325.7 | 50.83 | 1.508 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### show_ridge_0002_west_east, mu 0.7: 3 candidates; 5 of 5 runs reach the goal

| costfield.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 126.74 | 1.0 | 0.59 | 0.0 | 1.695 | 93.4 | 45.63 | 1.318 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.25 | 127.35 | 1.005 | 0.49 | 0.0 | 1.695 | 165.3 | 45.85 | 1.358 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | 145.4 | 1.147 | 0.0 | 0.0 | 1.841 | 674.8 | 52.34 | 1.474 | 0.0 | 0.0 | 0.0 | 0 | 1 |


### show_ridge_0003_west_east, mu 0.5: 3 candidates; 5 of 5 runs reach the goal

| costfield.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.75 | 126.69 | 1.0 | 0.34 | 5.23 | 1.157 | 83.4 | 45.61 | 1.32 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.25 | 128.77 | 1.016 | 0.05 | 4.0 | 1.222 | 223.0 | 46.36 | 1.411 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | 153.12 | 1.209 | 0.0 | 4.76 | 1.165 | 770.1 | 55.12 | 1.554 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### show_ridge_0003_west_east, mu 0.7: 3 candidates; 5 of 5 runs reach the goal

| costfield.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.75 | 125.07 | 1.0 | 0.52 | 0.0 | 1.563 | 75.3 | 45.02 | 1.283 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.25 | 126.18 | 1.009 | 0.08 | 0.02 | 1.477 | 92.8 | 45.42 | 1.417 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | 137.65 | 1.101 | 0.0 | 0.0 | 1.543 | 298.8 | 49.55 | 1.531 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### show_ridge_0005_west_east, mu 0.5: 3 candidates; 5 of 5 runs reach the goal

| costfield.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 237.22 | 1.0 | 1.37 | 8.78 | 1.157 | 116.0 | 85.4 | 1.242 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.25 | 262.73 | 1.108 | 0.74 | 8.11 | 1.107 | 1183.7 | 94.58 | 1.372 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | 286.13 | 1.206 | 0.0 | 9.48 | 1.161 | 1230.8 | 103.01 | 1.544 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### show_ridge_0005_west_east, mu 0.7: 3 candidates; 5 of 5 runs reach the goal

| costfield.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.75 | 234.66 | 1.0 | 0.38 | 0.21 | 1.336 | 65.9 | 84.48 | 1.306 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.25 | 240.06 | 1.023 | 0.59 | 0.0 | 1.535 | 169.5 | 86.42 | 1.378 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | 273.33 | 1.165 | 0.0 | 0.0 | 1.527 | 3417.3 | 98.4 | 1.529 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### show_stripe_0001_west_east, mu 0.5: 3 candidates; 4 of 5 runs reach the goal

| costfield.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.75 | 86.55 | 1.0 | 1.75 | 4.13 | 1.242 | 127.6 | 31.16 | 1.216 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.5 | 87.28 | 1.008 | 1.06 | 4.25 | 1.181 | 215.4 | 31.42 | 1.262 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.25 | 114.24 | 1.32 | 0.58 | 3.74 | 1.257 | 863.3 | 41.13 | 1.408 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### show_stripe_0001_west_east, mu 0.7: 4 candidates; 5 of 5 runs reach the goal

| costfield.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 85.34 | 1.0 | 1.62 | 0.0 | 1.539 | 97.1 | 30.72 | 1.263 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.5 | 86.59 | 1.015 | 1.31 | 0.0 | 1.556 | 116.3 | 31.17 | 1.271 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.25 | 114.25 | 1.339 | 0.6 | 0.0 | 1.819 | 1141.8 | 41.13 | 1.393 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | 186.24 | 2.182 | 0.02 | 1.06 | 1.306 | 6998.2 | 67.05 | 1.449 | 0.0 | 0.0 | 33.5 | 10 | 0 |


### show_stripe_0002_southwest_northeast, mu 0.5: 3 candidates; 4 of 5 runs reach the goal

| costfield.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 121.12 | 1.0 | 3.21 | 4.09 | 1.154 | 138.5 | 43.6 | 1.273 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 121.12 | 1.0 | 3.21 | 4.09 | 1.154 | 138.5 | 43.6 | 1.273 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | 191.61 | 1.582 | 0.0 | 0.51 | 1.163 | 1818.1 | 68.98 | 2.02 | 0.0 | 0.0 | 7.24 | 2 | 2 |


### show_stripe_0002_southwest_northeast, mu 0.7: 3 candidates; 5 of 5 runs reach the goal

| costfield.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.75 | 118.93 | 1.0 | 4.01 | 0.0 | 1.629 | 214.0 | 42.82 | 1.262 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.25 | 169.76 | 1.427 | 1.59 | 0.0 | 1.551 | 3504.5 | 61.11 | 1.304 | 0.0 | 0.0 | 58.55 | 1 | 4 |
| 0.0 | 179.64 | 1.51 | 0.0 | 0.0 | 1.602 | 964.0 | 64.67 | 1.883 | 0.0 | 0.0 | 7.26 | 2 | 2 |


### ssw_terrain_0027_rsrhobandt_mu0p7_2, mu 0.5: 1 candidates; 5 of 5 runs reach the goal

| costfield.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 75.76 | 1.0 | 0.0 | 0.06 | 1.414 | 154.1 | 27.27 | 1.606 | 0.0 | 0.0 | 2.18 | 1 | 54 |


### ssw_terrain_0027_rsrhobandt_mu0p7_2, mu 0.7: 2 candidates; 5 of 5 runs reach the goal

| costfield.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 78.92 | 1.0 | 0.0 | 0.02 | 1.447 | 176.2 | 28.41 | 1.599 | 0.0 | 0.0 | 2.18 | 1 | 70 |
| 0.25 | 79.82 | 1.011 | 0.0 | 0.0 | 2.096 | 240.6 | 28.73 | 1.512 | 0.0 | 0.0 | 2.18 | 1 | 39 |


### ssw_terrain_0027_rsrhobandt_mu0p7_4, mu 0.5: 3 candidates; 5 of 5 runs reach the goal

| costfield.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.25 | 65.96 | 1.0 | 0.0 | 0.17 | 1.353 | 928.0 | 23.74 | 1.599 | 0.0 | 0.0 | 1.79 | 1 | 11 |
| 1.0 | 66.1 | 1.002 | 0.0 | 0.41 | 1.147 | 290.5 | 23.79 | 1.597 | 0.0 | 0.0 | 1.79 | 1 | 16 |
| 0.0 | 71.36 | 1.082 | 0.0 | 0.0 | 1.608 | 503.4 | 25.69 | 1.564 | 0.0 | 0.0 | 3.93 | 3 | 54 |


### ssw_terrain_0027_rsrhobandt_mu0p7_4, mu 0.7: 2 candidates; 5 of 5 runs reach the goal

| costfield.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.25 | 65.95 | 1.0 | 0.0 | 0.0 | 1.897 | 874.3 | 23.74 | 1.6 | 0.0 | 0.0 | 1.79 | 1 | 16 |
| 1.0 | 66.1 | 1.002 | 0.0 | 0.0 | 1.606 | 235.4 | 23.79 | 1.597 | 0.0 | 0.0 | 1.79 | 1 | 18 |


10 distinct candidates in frontier.json.
