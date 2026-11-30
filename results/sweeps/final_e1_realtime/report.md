# Sweep final_e1_realtime (fixed mode)

Written 2026-11-30 00:57. Runs done: 40 of 40, 2 workers, 0.66 h.

## Outcomes

| route | runs | flipped | goal | limit | no_path | no_progress | stuck |
|---|---|---|---|---|---|---|---|
| rsbothh_mu0p5_10 | 8 | 2 | 2 | 1 | 0 | 3 | 0 |
| rsbothh_mu0p5_14 | 8 | 2 | 5 | 0 | 1 | 0 | 0 |
| rsbothh_mu0p5_16 | 8 | 1 | 5 | 0 | 0 | 0 | 2 |
| rsbothh_mu0p5_18 | 8 | 3 | 2 | 1 | 0 | 2 | 0 |
| rsbothh_mu0p5_24 | 8 | 1 | 5 | 0 | 0 | 1 | 1 |
| all | 40 | 9 | 19 | 2 | 1 | 6 | 3 |


## Goal rate per parameter value

| parameter | value | goal rate | mean length (goal) [m] | mean risk exposure (goal) [m] | mean tilt exposure (goal) [m] | median plan p95 [ms] | plan p95 <= 50 ms |
|---|---|---|---|---|---|---|---|
| mu | 0.5 | 55 % (11/20) | 269.6 | 0.37 | 5.18 | 405.7 | 0 % (0/20) |
| mu | 0.7 | 40 % (8/20) | 243.5 | 0.0 | 0.17 | 345.1 | 0 % (0/20) |
| vehicle.speed_kmh | 10 | 65 % (13/20) | 232.6 | 0.0 | 0.19 | 262.6 | 0 % (0/20) |
| vehicle.speed_kmh | 20 | 30 % (6/20) | 315.0 | 0.68 | 9.29 | 455.0 | 0 % (0/20) |
| window_m | 20 | 50 % (10/20) | 263.7 | 0.0 | 0.45 | 253.1 | 0 % (0/20) |
| window_m | 30 | 45 % (9/20) | 253.0 | 0.46 | 5.97 | 710.1 | 0 % (0/20) |


## Frontier candidates (per route and mu)

Not dominated on path length, risk exposure, tilt exposure, planning time p95 by another run that reaches the goal on the same route at the same mu.


### rsbothh_mu0p5_10, mu 0.5: 1 candidates; 1 of 4 runs reach the goal

| vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 20 | 30 | 341.8 | 1.0 | 0.0 | 19.08 | 0.608 | 463.6 | 61.52 | 1.583 | 0.0 | 3.35 | 15.27 | 7 | 306 |


### rsbothh_mu0p5_10, mu 0.7: 1 candidates; 1 of 4 runs reach the goal

| vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 20 | 20 | 304.63 | 1.0 | 0.0 | 1.3 | 1.224 | 345.1 | 54.83 | 2.486 | 0.0 | 0.0 | 3.16 | 2 | 408 |


### rsbothh_mu0p5_14, mu 0.5: 2 candidates; 2 of 4 runs reach the goal

| vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 10 | 30 | 224.28 | 1.0 | 0.0 | 0.01 | 1.487 | 262.0 | 80.74 | 2.465 | 0.0 | 0.0 | 0.0 | 0 | 29 |
| 10 | 20 | 225.04 | 1.003 | 0.0 | 0.08 | 1.473 | 85.1 | 81.02 | 2.299 | 0.0 | 0.0 | 0.0 | 0 | 30 |


### rsbothh_mu0p5_14, mu 0.7: 2 candidates; 3 of 4 runs reach the goal

| vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 10 | 30 | 220.96 | 1.0 | 0.0 | 0.0 | 1.487 | 262.6 | 79.54 | 1.563 | 0.0 | 0.0 | 0.0 | 0 | 70 |
| 10 | 20 | 222.97 | 1.009 | 0.0 | 0.0 | 1.627 | 103.7 | 80.27 | 1.709 | 0.0 | 0.0 | 0.0 | 0 | 44 |


### rsbothh_mu0p5_16, mu 0.5: 3 candidates; 3 of 4 runs reach the goal

| vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 10 | 30 | 246.8 | 1.0 | 0.0 | 0.41 | 1.459 | 1470.7 | 88.85 | 2.04 | 0.0 | 0.0 | 0.0 | 0 | 588 |
| 10 | 20 | 249.33 | 1.01 | 0.0 | 1.4 | 1.203 | 158.7 | 89.76 | 1.497 | 0.0 | 0.0 | 1.72 | 2 | 266 |
| 20 | 20 | 374.88 | 1.0 | 0.0 | 1.14 | 1.314 | 221.8 | 67.48 | 1.892 | 0.0 | 0.0 | 193.86 | 5 | 112 |


### rsbothh_mu0p5_16, mu 0.7: 2 candidates; 2 of 4 runs reach the goal

| vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 10 | 30 | 218.71 | 1.0 | 0.0 | 0.01 | 1.484 | 644.1 | 78.73 | 2.508 | 0.0 | 0.0 | 2.11 | 2 | 660 |
| 10 | 20 | 227.8 | 1.042 | 0.0 | 0.0 | 1.69 | 133.2 | 82.01 | 2.074 | 0.0 | 0.0 | 2.11 | 2 | 141 |


### rsbothh_mu0p5_18, mu 0.5: 1 candidates; 2 of 4 runs reach the goal

| vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 10 | 20 | 275.5 | 1.0 | 0.0 | 0.54 | 1.238 | 210.8 | 99.18 | 1.824 | 0.0 | 0.0 | 0.0 | 0 | 616 |


### rsbothh_mu0p5_18, mu 0.7: 0 candidates; 0 of 4 runs reach the goal

| vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### rsbothh_mu0p5_24, mu 0.5: 2 candidates; 3 of 4 runs reach the goal

| vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 10 | 30 | 228.4 | 1.0 | 0.0 | 0.01 | 1.485 | 169.1 | 82.22 | 2.031 | 0.0 | 0.0 | 0.0 | 0 | 97 |
| 10 | 20 | 230.21 | 1.008 | 0.0 | 0.06 | 1.437 | 81.4 | 82.88 | 1.81 | 0.0 | 0.0 | 0.0 | 0 | 57 |


### rsbothh_mu0p5_24, mu 0.7: 2 candidates; 2 of 4 runs reach the goal

| vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 10 | 30 | 226.57 | 1.0 | 0.01 | 0.0 | 1.707 | 172.2 | 81.57 | 1.437 | 0.0 | 0.0 | 0.0 | 0 | 35 |
| 10 | 20 | 227.53 | 1.004 | 0.0 | 0.0 | 1.67 | 74.5 | 81.91 | 1.507 | 0.0 | 0.0 | 0.0 | 0 | 20 |


7 distinct candidates in frontier.json.
