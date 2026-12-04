# Sweep final_l7_fixed (fixed mode)

Written 2026-11-28 03:27. Runs done: 540 of 540, 3 workers, 8.04 h.

## Outcomes

| route | runs | goal | limit | no_path | no_progress |
|---|---|---|---|---|---|
| hard3 | 108 | 102 | 0 | 0 | 6 |
| rstilts_mu0p3_5 | 108 | 93 | 0 | 0 | 15 |
| rstilts_mu0p3_7 | 108 | 90 | 0 | 0 | 18 |
| rstilts_mu0p5_12 | 108 | 72 | 6 | 24 | 6 |
| rstilts_mu0p5_9 | 108 | 60 | 3 | 0 | 45 |
| all | 540 | 417 | 9 | 24 | 90 |


## Goal rate per parameter value

| parameter | value | goal rate | mean length (goal) [m] | mean risk exposure (goal) [m] | mean tilt exposure (goal) [m] | median plan p95 [ms] | plan p95 <= 50 ms |
|---|---|---|---|---|---|---|---|
| mu | 0.3 | 42 % (75/180) | 220.4 | 0.0 | 7.23 | 104.8 | 29 % (52/180) |
| mu | 0.5 | 92 % (165/180) | 213.0 | 0.0 | 2.53 | 39.6 | 70 % (126/180) |
| mu | 0.7 | 98 % (177/180) | 210.1 | 0.0 | 0.2 | 33.1 | 75 % (135/180) |
| costfield.risk_lambda | 0.0 | 77 % (139/180) | 213.2 | 0.0 | 2.38 | 42.1 | 58 % (104/180) |
| costfield.risk_lambda | 0.5 | 77 % (139/180) | 213.2 | 0.0 | 2.38 | 42.9 | 58 % (104/180) |
| costfield.risk_lambda | 1.0 | 77 % (139/180) | 212.9 | 0.0 | 2.39 | 43.7 | 58 % (105/180) |
| tilt.risk_lambda | 0.0 | 63 % (114/180) | 215.2 | 0.0 | 0.02 | 46.9 | 53 % (96/180) |
| tilt.risk_lambda | 0.5 | 80 % (144/180) | 212.4 | 0.0 | 1.32 | 39.0 | 64 % (115/180) |
| tilt.risk_lambda | 1.0 | 88 % (159/180) | 212.2 | 0.0 | 5.04 | 44.1 | 57 % (102/180) |
| vehicle.speed_kmh | 10 | 81 % (219/270) | 204.1 | 0.0 | 1.46 | 43.0 | 60 % (162/270) |
| vehicle.speed_kmh | 20 | 73 % (198/270) | 223.0 | 0.0 | 3.4 | 42.7 | 56 % (151/270) |
| window_m | 20 | 76 % (204/270) | 211.4 | 0.0 | 2.45 | 33.1 | 70 % (190/270) |
| window_m | 30 | 79 % (213/270) | 214.7 | 0.0 | 2.32 | 52.8 | 46 % (123/270) |


## Frontier candidates (per route and mu)

Not dominated on path length, risk exposure, tilt exposure, planning time p95 by another run that reaches the goal on the same route at the same mu.


### hard3, mu 0.3: 1 candidates; 33 of 36 runs reach the goal

| costfield.risk_lambda | tilt.risk_lambda | vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 1.0 | 10 | 20 | 166.44 | 1.0 | 0.0 | 0.0 | 1.79 | 28.0 | 59.92 | 3.167 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### hard3, mu 0.5: 5 candidates; 36 of 36 runs reach the goal

| costfield.risk_lambda | tilt.risk_lambda | vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 1.0 | 10 | 30 | 166.66 | 1.0 | 0.0 | 0.0 | 2.639 | 57.0 | 60.0 | 3.161 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 0.5 | 10 | 20 | 166.67 | 1.0 | 0.0 | 0.0 | 2.784 | 36.7 | 60.0 | 2.686 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.5 | 1.0 | 10 | 20 | 166.94 | 1.002 | 0.0 | 0.0 | 2.231 | 33.9 | 60.1 | 3.167 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 0.5 | 20 | 30 | 167.5 | 1.0 | 0.0 | 0.0 | 1.927 | 33.2 | 30.15 | 3.39 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 0.5 | 20 | 20 | 173.88 | 1.038 | 0.0 | 0.0 | 1.927 | 24.7 | 31.3 | 2.338 | 0.0 | 0.0 | 2.96 | 1 | 0 |


### hard3, mu 0.7: 3 candidates; 33 of 36 runs reach the goal

| costfield.risk_lambda | tilt.risk_lambda | vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.0 | 10 | 30 | 166.66 | 1.0 | 0.0 | 0.0 | 3.695 | 54.6 | 60.0 | 3.161 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 0.5 | 10 | 20 | 166.67 | 1.0 | 0.0 | 0.0 | 3.897 | 29.5 | 60.0 | 2.686 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.5 | 0.0 | 10 | 20 | 166.94 | 1.002 | 0.0 | 0.0 | 3.123 | 27.8 | 60.1 | 3.167 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### rstilts_mu0p3_5, mu 0.3: 7 candidates; 21 of 36 runs reach the goal

| costfield.risk_lambda | tilt.risk_lambda | vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 1.0 | 20 | 20 | 173.71 | 1.0 | 0.0 | 25.33 | 1.06 | 14.7 | 31.27 | 3.003 | 0.0 | 0.0 | 0.0 | 0 | 2 |
| 0.5 | 1.0 | 10 | 30 | 193.71 | 1.0 | 0.0 | 7.79 | 1.098 | 246.7 | 69.73 | 2.806 | 0.0 | 0.0 | 0.0 | 0 | 8 |
| 0.0 | 1.0 | 20 | 30 | 195.49 | 1.125 | 0.0 | 22.06 | 1.101 | 78.2 | 35.19 | 2.875 | 0.0 | 0.0 | 9.35 | 4 | 2 |
| 1.0 | 0.5 | 10 | 30 | 198.81 | 1.026 | 0.0 | 3.53 | 1.25 | 93.6 | 71.57 | 2.129 | 0.0 | 0.0 | 0.0 | 0 | 383 |
| 0.5 | 0.5 | 10 | 20 | 199.12 | 1.028 | 0.0 | 3.8 | 1.24 | 57.8 | 71.68 | 2.543 | 0.0 | 0.0 | 0.0 | 0 | 77 |
| 0.0 | 0.0 | 10 | 30 | 227.66 | 1.175 | 0.0 | 0.0 | 1.515 | 309.6 | 81.96 | 2.32 | 0.0 | 0.0 | 1.01 | 2 | 555 |
| 1.0 | 0.0 | 10 | 30 | 231.15 | 1.193 | 0.0 | 0.0 | 1.515 | 259.8 | 83.21 | 2.144 | 0.0 | 0.0 | 1.01 | 2 | 551 |


### rstilts_mu0p3_5, mu 0.5: 4 candidates; 36 of 36 runs reach the goal

| costfield.risk_lambda | tilt.risk_lambda | vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.0 | 10 | 30 | 171.3 | 1.0 | 0.0 | 0.0 | 1.743 | 43.0 | 61.67 | 2.586 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.5 | 0.5 | 10 | 20 | 171.59 | 1.002 | 0.0 | 0.0 | 1.727 | 28.2 | 61.77 | 3.003 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 0.0 | 20 | 20 | 171.67 | 1.0 | 0.0 | 0.0 | 1.642 | 18.4 | 30.9 | 2.475 | 0.0 | 0.0 | 0.0 | 0 | 1 |
| 0.5 | 0.5 | 20 | 20 | 171.89 | 1.001 | 0.0 | 0.0 | 1.642 | 17.2 | 30.94 | 2.475 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### rstilts_mu0p3_5, mu 0.7: 2 candidates; 36 of 36 runs reach the goal

| costfield.risk_lambda | tilt.risk_lambda | vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | 0.5 | 10 | 30 | 171.3 | 1.0 | 0.0 | 0.0 | 2.441 | 39.7 | 61.67 | 2.586 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.5 | 1.0 | 20 | 20 | 171.42 | 1.0 | 0.0 | 0.0 | 2.143 | 26.2 | 30.86 | 2.518 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### rstilts_mu0p3_7, mu 0.3: 4 candidates; 18 of 36 runs reach the goal

| costfield.risk_lambda | tilt.risk_lambda | vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | 1.0 | 10 | 30 | 220.49 | 1.0 | 0.0 | 6.31 | 1.133 | 137.1 | 79.38 | 2.259 | 0.0 | 0.0 | 0.0 | 0 | 2 |
| 1.0 | 1.0 | 10 | 20 | 221.44 | 1.004 | 0.0 | 13.7 | 1.014 | 37.5 | 79.72 | 2.607 | 0.0 | 0.0 | 2.19 | 1 | 0 |
| 0.0 | 0.5 | 10 | 20 | 224.57 | 1.019 | 0.0 | 1.58 | 1.306 | 33.4 | 80.84 | 1.754 | 0.0 | 0.0 | 0.0 | 0 | 43 |
| 1.0 | 0.5 | 10 | 20 | 224.57 | 1.019 | 0.0 | 1.58 | 1.306 | 33.4 | 80.84 | 1.754 | 0.0 | 0.0 | 0.0 | 0 | 44 |


### rstilts_mu0p3_7, mu 0.5: 3 candidates; 36 of 36 runs reach the goal

| costfield.risk_lambda | tilt.risk_lambda | vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | 0.5 | 10 | 20 | 196.91 | 1.0 | 0.0 | 0.0 | 1.745 | 27.6 | 70.89 | 2.8 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.5 | 1.0 | 20 | 20 | 198.41 | 1.0 | 0.0 | 0.0 | 1.571 | 24.6 | 35.71 | 2.703 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 0.0 | 20 | 20 | 198.66 | 1.001 | 0.0 | 0.0 | 1.688 | 15.9 | 35.76 | 3.305 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### rstilts_mu0p3_7, mu 0.7: 4 candidates; 36 of 36 runs reach the goal

| costfield.risk_lambda | tilt.risk_lambda | vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | 0.5 | 10 | 30 | 196.56 | 1.0 | 0.0 | 0.0 | 2.246 | 38.1 | 70.76 | 2.599 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.5 | 0.5 | 10 | 20 | 196.93 | 1.002 | 0.0 | 0.0 | 2.246 | 27.6 | 70.89 | 2.748 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 1.0 | 20 | 20 | 198.83 | 1.0 | 0.0 | 0.0 | 2.083 | 22.7 | 35.79 | 2.654 | 0.0 | 0.0 | 0.0 | 0 | 1 |
| 0.5 | 0.0 | 20 | 20 | 207.59 | 1.044 | 0.0 | 0.0 | 2.432 | 18.2 | 37.37 | 2.29 | 0.0 | 0.0 | 3.94 | 4 | 0 |


### rstilts_mu0p5_12, mu 0.3: 1 candidates; 3 of 36 runs reach the goal

| costfield.risk_lambda | tilt.risk_lambda | vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 1.0 | 20 | 30 | 429.5 | 1.0 | 0.0 | 11.68 | 1.068 | 190.8 | 77.31 | 2.639 | 0.0 | 0.0 | 62.88 | 9 | 178 |


### rstilts_mu0p5_12, mu 0.5: 6 candidates; 33 of 36 runs reach the goal

| costfield.risk_lambda | tilt.risk_lambda | vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 0.5 | 10 | 30 | 238.01 | 1.0 | 0.0 | 0.68 | 1.441 | 23.4 | 85.68 | 3.384 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | 1.0 | 20 | 30 | 238.24 | 1.0 | 0.0 | 0.67 | 1.447 | 20.9 | 42.88 | 3.377 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.5 | 0.5 | 10 | 20 | 238.29 | 1.001 | 0.0 | 0.68 | 1.441 | 16.5 | 85.79 | 3.39 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.5 | 0.5 | 20 | 20 | 243.85 | 1.024 | 0.0 | 0.67 | 1.447 | 16.1 | 43.89 | 3.377 | 0.0 | 0.0 | 4.31 | 4 | 0 |
| 0.5 | 0.0 | 10 | 30 | 247.66 | 1.041 | 0.0 | 0.0 | 1.507 | 39.4 | 89.16 | 2.823 | 0.0 | 0.0 | 1.76 | 1 | 45 |
| 1.0 | 0.0 | 10 | 20 | 248.56 | 1.044 | 0.0 | 0.0 | 1.507 | 25.5 | 89.48 | 2.862 | 0.0 | 0.0 | 1.76 | 1 | 47 |


### rstilts_mu0p5_12, mu 0.7: 3 candidates; 36 of 36 runs reach the goal

| costfield.risk_lambda | tilt.risk_lambda | vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 0.0 | 10 | 30 | 238.01 | 1.0 | 0.0 | 0.0 | 2.018 | 21.0 | 85.68 | 3.384 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 1.0 | 20 | 20 | 238.19 | 1.0 | 0.0 | 0.0 | 2.026 | 19.9 | 42.87 | 3.377 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 1.0 | 10 | 20 | 238.29 | 1.001 | 0.0 | 0.0 | 2.018 | 16.4 | 85.79 | 3.39 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### rstilts_mu0p5_9, mu 0.3: 0 candidates; 0 of 36 runs reach the goal

| costfield.risk_lambda | tilt.risk_lambda | vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### rstilts_mu0p5_9, mu 0.5: 9 candidates; 24 of 36 runs reach the goal

| costfield.risk_lambda | tilt.risk_lambda | vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | 1.0 | 10 | 20 | 250.67 | 1.0 | 0.0 | 27.47 | 1.018 | 105.2 | 90.24 | 3.273 | 0.0 | 0.0 | 0.0 | 0 | 1 |
| 1.0 | 1.0 | 20 | 30 | 258.12 | 1.0 | 0.0 | 27.17 | 1.008 | 59.8 | 46.46 | 2.185 | 0.0 | 0.0 | 0.0 | 0 | 1 |
| 1.0 | 1.0 | 10 | 30 | 273.56 | 1.091 | 0.0 | 19.4 | 1.111 | 3392.9 | 98.48 | 2.32 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | 1.0 | 20 | 20 | 275.27 | 1.066 | 0.0 | 23.71 | 1.102 | 25.3 | 49.55 | 2.185 | 0.0 | 0.0 | 4.91 | 2 | 0 |
| 0.0 | 1.0 | 20 | 20 | 279.64 | 1.083 | 0.0 | 23.71 | 1.102 | 24.1 | 50.33 | 2.185 | 0.0 | 0.0 | 6.21 | 2 | 0 |
| 0.5 | 0.5 | 20 | 30 | 303.41 | 1.175 | 0.0 | 12.95 | 1.261 | 39.9 | 54.61 | 2.185 | 0.0 | 0.0 | 0.0 | 0 | 34 |
| 0.0 | 0.5 | 20 | 20 | 305.23 | 1.183 | 0.0 | 12.95 | 1.261 | 23.6 | 54.94 | 2.185 | 0.0 | 0.0 | 0.0 | 0 | 14 |
| 1.0 | 0.5 | 10 | 30 | 310.52 | 1.239 | 0.0 | 4.9 | 1.35 | 445.3 | 111.79 | 1.934 | 0.0 | 0.0 | 0.0 | 0 | 89 |
| 0.5 | 0.5 | 10 | 20 | 320.7 | 1.279 | 0.0 | 4.95 | 1.38 | 71.5 | 115.45 | 1.871 | 0.0 | 0.0 | 0.0 | 0 | 84 |


### rstilts_mu0p5_9, mu 0.7: 5 candidates; 36 of 36 runs reach the goal

| costfield.risk_lambda | tilt.risk_lambda | vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 0.5 | 10 | 30 | 249.93 | 1.0 | 0.0 | 0.79 | 1.333 | 38.8 | 89.98 | 2.774 | 0.0 | 0.0 | 0.0 | 0 | 3 |
| 1.0 | 0.5 | 10 | 20 | 252.68 | 1.011 | 0.0 | 1.03 | 1.331 | 30.3 | 90.97 | 3.299 | 0.0 | 0.0 | 1.11 | 2 | 8 |
| 0.0 | 0.0 | 10 | 30 | 256.27 | 1.025 | 0.0 | 0.0 | 1.543 | 38.8 | 92.26 | 2.29 | 0.0 | 0.0 | 0.0 | 0 | 58 |
| 0.5 | 0.0 | 10 | 20 | 256.29 | 1.025 | 0.0 | 0.0 | 1.543 | 24.2 | 92.26 | 2.29 | 0.0 | 0.0 | 0.0 | 0 | 28 |
| 0.0 | 1.0 | 20 | 30 | 256.93 | 1.0 | 0.0 | 2.4 | 1.033 | 21.7 | 46.25 | 3.286 | 0.0 | 0.0 | 0.0 | 0 | 2 |


48 distinct candidates in frontier.json.
