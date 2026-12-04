# Sweep final_e1_fixed (fixed mode)

Written 2026-11-28 13:58. Runs done: 540 of 540, 3 workers, 10.52 h.

## Outcomes

| route | runs | flipped | goal | limit | no_progress | stuck |
|---|---|---|---|---|---|---|
| rsbothh_mu0p5_10 | 108 | 0 | 29 | 28 | 51 | 0 |
| rsbothh_mu0p5_14 | 108 | 0 | 39 | 20 | 44 | 5 |
| rsbothh_mu0p5_16 | 108 | 4 | 33 | 35 | 35 | 1 |
| rsbothh_mu0p5_18 | 108 | 0 | 28 | 13 | 65 | 2 |
| rsbothh_mu0p5_24 | 108 | 1 | 42 | 20 | 41 | 4 |
| all | 540 | 5 | 171 | 116 | 236 | 12 |


## Goal rate per parameter value

| parameter | value | goal rate | mean length (goal) [m] | mean risk exposure (goal) [m] | mean tilt exposure (goal) [m] | median plan p95 [ms] | plan p95 <= 50 ms |
|---|---|---|---|---|---|---|---|
| mu | 0.3 | 0 % (0/180) |  |  |  | 1016.4 | 0 % (0/180) |
| mu | 0.5 | 38 % (68/180) | 257.6 | 0.0 | 1.37 | 639.7 | 0 % (0/180) |
| mu | 0.7 | 57 % (103/180) | 249.8 | 0.0 | 0.04 | 721.9 | 0 % (0/180) |
| costfield.risk_lambda | 0.0 | 32 % (57/180) | 254.1 | 0.0 | 0.39 | 908.6 | 0 % (0/180) |
| costfield.risk_lambda | 0.5 | 32 % (58/180) | 252.2 | 0.0 | 0.68 | 804.3 | 0 % (0/180) |
| costfield.risk_lambda | 1.0 | 31 % (56/180) | 252.4 | 0.0 | 0.63 | 631.5 | 0 % (0/180) |
| tilt.risk_lambda | 0.0 | 17 % (30/180) | 247.9 | 0.0 | 0.01 | 1550.8 | 0 % (0/180) |
| tilt.risk_lambda | 0.5 | 37 % (67/180) | 256.5 | 0.01 | 0.61 | 672.2 | 0 % (0/180) |
| tilt.risk_lambda | 1.0 | 41 % (74/180) | 251.7 | 0.0 | 0.75 | 524.9 | 0 % (0/180) |
| vehicle.speed_kmh | 10 | 49 % (133/270) | 244.6 | 0.0 | 0.2 | 1003.1 | 0 % (0/270) |
| vehicle.speed_kmh | 20 | 14 % (38/270) | 281.8 | 0.01 | 1.86 | 672.2 | 0 % (0/270) |
| window_m | 20 | 26 % (71/270) | 249.8 | 0.0 | 0.24 | 356.4 | 0 % (0/270) |
| window_m | 30 | 37 % (100/270) | 255.1 | 0.0 | 0.8 | 1634.6 | 0 % (0/270) |


## Frontier candidates (per route and mu)

Not dominated on path length, risk exposure, tilt exposure, planning time p95 by another run that reaches the goal on the same route at the same mu.


### rsbothh_mu0p5_10, mu 0.3: 0 candidates; 0 of 36 runs reach the goal

| costfield.risk_lambda | tilt.risk_lambda | vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### rsbothh_mu0p5_10, mu 0.5: 8 candidates; 12 of 36 runs reach the goal

| costfield.risk_lambda | tilt.risk_lambda | vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.0 | 10 | 30 | 267.33 | 1.0 | 0.0 | 0.18 | 1.364 | 2257.3 | 96.24 | 1.868 | 0.0 | 0.0 | 2.17 | 1 | 815 |
| 1.0 | 1.0 | 20 | 30 | 271.77 | 1.0 | 0.0 | 1.86 | 1.054 | 1067.6 | 48.92 | 1.977 | 0.0 | 0.0 | 16.36 | 5 | 508 |
| 0.0 | 1.0 | 10 | 30 | 272.41 | 1.019 | 0.0 | 1.6 | 1.114 | 1003.1 | 98.07 | 2.259 | 0.0 | 0.0 | 0.0 | 0 | 1240 |
| 0.5 | 1.0 | 10 | 30 | 274.75 | 1.028 | 0.0 | 1.12 | 1.214 | 1127.3 | 98.91 | 1.961 | 0.0 | 0.0 | 0.0 | 0 | 1269 |
| 1.0 | 0.5 | 10 | 30 | 275.69 | 1.031 | 0.0 | 0.36 | 1.254 | 855.9 | 99.25 | 1.833 | 0.0 | 0.0 | 2.17 | 1 | 733 |
| 0.0 | 1.0 | 10 | 20 | 278.04 | 1.04 | 0.0 | 1.73 | 1.137 | 219.1 | 100.09 | 2.423 | 0.0 | 0.0 | 2.04 | 2 | 546 |
| 0.5 | 1.0 | 10 | 20 | 280.5 | 1.049 | 0.0 | 1.4 | 1.122 | 234.7 | 100.98 | 2.234 | 0.0 | 0.0 | 1.71 | 2 | 554 |
| 1.0 | 0.5 | 10 | 20 | 315.31 | 1.179 | 0.0 | 0.45 | 1.311 | 472.7 | 113.51 | 1.924 | 0.0 | 0.0 | 6.54 | 5 | 314 |


### rsbothh_mu0p5_10, mu 0.7: 3 candidates; 17 of 36 runs reach the goal

| costfield.risk_lambda | tilt.risk_lambda | vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 1.0 | 10 | 30 | 272.25 | 1.0 | 0.0 | 0.0 | 1.714 | 1223.4 | 98.01 | 1.943 | 0.0 | 0.0 | 0.0 | 0 | 1063 |
| 0.0 | 1.0 | 10 | 30 | 272.41 | 1.001 | 0.0 | 0.0 | 1.56 | 1052.9 | 98.07 | 2.259 | 0.0 | 0.0 | 0.0 | 0 | 1056 |
| 0.5 | 0.0 | 10 | 20 | 282.03 | 1.036 | 0.0 | 0.0 | 1.646 | 211.2 | 101.53 | 1.836 | 0.0 | 0.0 | 1.71 | 2 | 548 |


### rsbothh_mu0p5_14, mu 0.3: 0 candidates; 0 of 36 runs reach the goal

| costfield.risk_lambda | tilt.risk_lambda | vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### rsbothh_mu0p5_14, mu 0.5: 6 candidates; 15 of 36 runs reach the goal

| costfield.risk_lambda | tilt.risk_lambda | vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 1.0 | 10 | 30 | 223.03 | 1.0 | 0.0 | 0.09 | 1.434 | 273.3 | 80.29 | 2.142 | 0.0 | 0.0 | 0.0 | 0 | 55 |
| 1.0 | 0.5 | 10 | 30 | 223.52 | 1.002 | 0.0 | 0.02 | 1.479 | 272.0 | 80.47 | 2.146 | 0.0 | 0.0 | 0.0 | 0 | 44 |
| 1.0 | 1.0 | 10 | 30 | 224.22 | 1.005 | 0.0 | 0.01 | 1.481 | 351.9 | 80.72 | 2.488 | 0.0 | 0.0 | 0.0 | 0 | 29 |
| 0.5 | 0.5 | 10 | 20 | 224.43 | 1.006 | 0.0 | 0.28 | 1.388 | 129.1 | 80.79 | 1.546 | 0.0 | 0.0 | 0.0 | 0 | 115 |
| 1.0 | 1.0 | 10 | 20 | 225.01 | 1.009 | 0.0 | 0.08 | 1.473 | 88.2 | 81.0 | 2.374 | 0.0 | 0.0 | 0.0 | 0 | 30 |
| 0.0 | 1.0 | 10 | 20 | 229.02 | 1.027 | 0.0 | 0.0 | 1.496 | 111.6 | 82.45 | 2.76 | 0.0 | 0.0 | 2.04 | 2 | 61 |


### rsbothh_mu0p5_14, mu 0.7: 3 candidates; 24 of 36 runs reach the goal

| costfield.risk_lambda | tilt.risk_lambda | vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 1.0 | 10 | 30 | 220.89 | 1.0 | 0.0 | 0.0 | 1.507 | 183.1 | 79.52 | 1.549 | 0.0 | 0.0 | 0.0 | 0 | 70 |
| 0.0 | 1.0 | 10 | 20 | 221.54 | 1.003 | 0.0 | 0.0 | 1.562 | 91.1 | 79.76 | 2.406 | 0.0 | 0.0 | 0.0 | 0 | 37 |
| 1.0 | 1.0 | 10 | 20 | 222.94 | 1.009 | 0.0 | 0.0 | 1.621 | 82.6 | 80.26 | 1.754 | 0.0 | 0.0 | 0.0 | 0 | 45 |


### rsbothh_mu0p5_16, mu 0.3: 0 candidates; 0 of 36 runs reach the goal

| costfield.risk_lambda | tilt.risk_lambda | vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### rsbothh_mu0p5_16, mu 0.5: 6 candidates; 12 of 36 runs reach the goal

| costfield.risk_lambda | tilt.risk_lambda | vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.5 | 10 | 30 | 223.75 | 1.0 | 0.0 | 1.38 | 1.281 | 588.2 | 80.55 | 2.143 | 0.0 | 0.0 | 2.12 | 2 | 206 |
| 0.0 | 0.5 | 10 | 20 | 230.36 | 1.03 | 0.0 | 0.66 | 1.362 | 242.3 | 82.93 | 2.248 | 0.0 | 0.0 | 4.42 | 4 | 712 |
| 0.5 | 0.5 | 10 | 30 | 240.25 | 1.074 | 0.0 | 0.13 | 1.462 | 834.9 | 86.49 | 1.905 | 0.0 | 0.0 | 0.0 | 0 | 649 |
| 0.0 | 1.0 | 10 | 20 | 247.6 | 1.107 | 0.0 | 0.93 | 1.33 | 208.1 | 89.13 | 2.218 | 0.0 | 0.0 | 0.0 | 0 | 454 |
| 1.0 | 0.5 | 10 | 20 | 249.29 | 1.114 | 0.0 | 1.4 | 1.197 | 154.8 | 89.74 | 1.5 | 0.0 | 0.0 | 1.7 | 2 | 277 |
| 0.5 | 0.5 | 10 | 20 | 255.21 | 1.141 | 0.0 | 0.19 | 1.36 | 208.2 | 91.88 | 1.773 | 0.0 | 0.0 | 3.74 | 4 | 352 |


### rsbothh_mu0p5_16, mu 0.7: 2 candidates; 21 of 36 runs reach the goal

| costfield.risk_lambda | tilt.risk_lambda | vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.0 | 10 | 30 | 216.81 | 1.0 | 0.0 | 0.0 | 1.644 | 391.7 | 78.05 | 2.508 | 0.0 | 0.0 | 2.12 | 2 | 621 |
| 1.0 | 0.0 | 10 | 20 | 230.18 | 1.062 | 0.0 | 0.0 | 1.704 | 127.9 | 82.87 | 2.52 | 0.0 | 0.0 | 7.96 | 4 | 367 |


### rsbothh_mu0p5_18, mu 0.3: 0 candidates; 0 of 36 runs reach the goal

| costfield.risk_lambda | tilt.risk_lambda | vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### rsbothh_mu0p5_18, mu 0.5: 8 candidates; 13 of 36 runs reach the goal

| costfield.risk_lambda | tilt.risk_lambda | vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 1.0 | 10 | 30 | 258.01 | 1.0 | 0.0 | 0.42 | 1.257 | 2799.9 | 92.88 | 2.028 | 0.0 | 0.0 | 0.0 | 0 | 1455 |
| 1.0 | 0.5 | 10 | 30 | 268.24 | 1.04 | 0.0 | 0.45 | 1.255 | 1324.7 | 96.57 | 2.116 | 0.0 | 0.0 | 0.0 | 0 | 788 |
| 1.0 | 1.0 | 10 | 30 | 268.62 | 1.041 | 0.0 | 0.36 | 1.257 | 1362.3 | 96.7 | 2.312 | 0.0 | 0.0 | 0.0 | 0 | 786 |
| 0.5 | 0.5 | 10 | 30 | 271.11 | 1.051 | 0.0 | 0.49 | 1.277 | 1287.7 | 97.6 | 2.501 | 0.0 | 0.0 | 0.0 | 0 | 1366 |
| 0.0 | 0.5 | 10 | 30 | 271.24 | 1.051 | 0.0 | 0.35 | 1.334 | 1634.6 | 97.65 | 1.755 | 0.0 | 0.0 | 0.0 | 0 | 1300 |
| 1.0 | 1.0 | 10 | 20 | 275.41 | 1.067 | 0.0 | 0.56 | 1.24 | 236.5 | 99.15 | 1.825 | 0.0 | 0.0 | 0.0 | 0 | 616 |
| 0.5 | 1.0 | 10 | 20 | 275.97 | 1.07 | 0.0 | 0.61 | 1.214 | 235.4 | 99.35 | 2.163 | 0.0 | 0.0 | 0.0 | 0 | 552 |
| 1.0 | 0.5 | 10 | 20 | 283.83 | 1.1 | 0.0 | 0.38 | 1.25 | 256.4 | 102.18 | 1.799 | 0.0 | 0.0 | 1.72 | 2 | 631 |


### rsbothh_mu0p5_18, mu 0.7: 3 candidates; 15 of 36 runs reach the goal

| costfield.risk_lambda | tilt.risk_lambda | vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | 0.0 | 10 | 30 | 268.05 | 1.0 | 0.0 | 0.0 | 1.727 | 1888.0 | 96.5 | 2.5 | 0.0 | 0.0 | 0.0 | 0 | 1354 |
| 0.5 | 0.5 | 10 | 30 | 269.3 | 1.005 | 0.0 | 0.0 | 1.745 | 1157.7 | 96.95 | 2.485 | 0.0 | 0.0 | 0.0 | 0 | 1405 |
| 0.0 | 1.0 | 20 | 20 | 284.53 | 1.0 | 0.0 | 0.0 | 1.606 | 318.7 | 51.22 | 1.803 | 0.0 | 0.0 | 2.24 | 2 | 889 |


### rsbothh_mu0p5_24, mu 0.3: 0 candidates; 0 of 36 runs reach the goal

| costfield.risk_lambda | tilt.risk_lambda | vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### rsbothh_mu0p5_24, mu 0.5: 8 candidates; 16 of 36 runs reach the goal

| costfield.risk_lambda | tilt.risk_lambda | vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.5 | 10 | 30 | 228.3 | 1.0 | 0.0 | 0.23 | 1.44 | 218.2 | 82.19 | 2.419 | 0.0 | 0.0 | 0.0 | 0 | 141 |
| 1.0 | 1.0 | 10 | 30 | 228.36 | 1.0 | 0.0 | 0.02 | 1.48 | 167.2 | 82.21 | 2.028 | 0.0 | 0.0 | 0.0 | 0 | 97 |
| 0.5 | 0.5 | 10 | 20 | 229.32 | 1.004 | 0.0 | 0.27 | 1.369 | 106.4 | 82.56 | 1.836 | 0.0 | 0.0 | 0.0 | 0 | 184 |
| 0.0 | 0.5 | 10 | 20 | 229.86 | 1.007 | 0.0 | 0.26 | 1.438 | 106.8 | 82.75 | 2.485 | 0.0 | 0.0 | 0.0 | 0 | 181 |
| 1.0 | 1.0 | 10 | 20 | 230.17 | 1.008 | 0.0 | 0.06 | 1.438 | 87.6 | 82.86 | 1.865 | 0.0 | 0.0 | 0.0 | 0 | 57 |
| 0.0 | 1.0 | 10 | 20 | 235.99 | 1.034 | 0.0 | 0.03 | 1.438 | 108.2 | 84.96 | 2.778 | 0.0 | 0.0 | 2.04 | 2 | 75 |
| 1.0 | 0.0 | 10 | 20 | 266.05 | 1.165 | 0.0 | 0.0 | 1.546 | 1617.5 | 95.78 | 2.034 | 0.0 | 0.0 | 51.24 | 8 | 8948 |
| 0.0 | 0.0 | 10 | 20 | 267.11 | 1.17 | 0.0 | 0.0 | 1.509 | 825.8 | 96.16 | 2.45 | 0.0 | 0.0 | 44.81 | 6 | 2018 |


### rsbothh_mu0p5_24, mu 0.7: 4 candidates; 26 of 36 runs reach the goal

| costfield.risk_lambda | tilt.risk_lambda | vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.0 | 10 | 30 | 226.52 | 1.0 | 0.01 | 0.0 | 1.686 | 162.2 | 81.55 | 1.436 | 0.0 | 0.0 | 0.0 | 0 | 35 |
| 0.5 | 0.0 | 10 | 30 | 226.65 | 1.001 | 0.0 | 0.0 | 1.625 | 153.8 | 81.59 | 1.575 | 0.0 | 0.0 | 0.0 | 0 | 51 |
| 1.0 | 1.0 | 10 | 20 | 227.49 | 1.004 | 0.0 | 0.0 | 1.68 | 77.5 | 81.9 | 1.503 | 0.0 | 0.0 | 0.0 | 0 | 20 |
| 0.5 | 1.0 | 10 | 20 | 227.63 | 1.005 | 0.0 | 0.0 | 1.681 | 68.6 | 81.95 | 1.513 | 0.0 | 0.0 | 0.0 | 0 | 23 |


28 distinct candidates in frontier.json.
