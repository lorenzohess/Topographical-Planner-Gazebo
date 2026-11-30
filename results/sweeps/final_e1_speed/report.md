# Sweep final_e1_speed (fixed mode)

Written 2026-11-30 10:17. Runs done: 40 of 40, 3 workers, 0.91 h.

## Outcomes

| route | runs | flipped | goal | limit | no_progress | stuck |
|---|---|---|---|---|---|---|
| rsbothh_mu0p5_10 | 8 | 0 | 4 | 2 | 2 | 0 |
| rsbothh_mu0p5_14 | 8 | 2 | 4 | 0 | 1 | 1 |
| rsbothh_mu0p5_16 | 8 | 0 | 7 | 0 | 1 | 0 |
| rsbothh_mu0p5_18 | 8 | 0 | 5 | 0 | 3 | 0 |
| rsbothh_mu0p5_24 | 8 | 0 | 5 | 0 | 1 | 2 |
| all | 40 | 2 | 25 | 2 | 8 | 3 |


## Goal rate per parameter value

| parameter | value | goal rate | mean length (goal) [m] | mean risk exposure (goal) [m] | mean tilt exposure (goal) [m] | median plan p95 [ms] | plan p95 <= 50 ms |
|---|---|---|---|---|---|---|---|
| mu | 0.5 | 45 % (9/20) | 258.9 | 0.0 | 0.85 | 395.9 | 0 % (0/20) |
| mu | 0.7 | 80 % (16/20) | 247.2 | 0.01 | 0.01 | 249.6 | 0 % (0/20) |
| vehicle.speed_kmh | 15 | 65 % (13/20) | 264.7 | 0.01 | 0.31 | 335.7 | 0 % (0/20) |
| vehicle.speed_kmh | 5 | 60 % (12/20) | 237.1 | 0.0 | 0.31 | 317.0 | 0 % (0/20) |
| window_m | 20 | 45 % (9/20) | 255.2 | 0.01 | 0.41 | 249.0 | 0 % (0/20) |
| window_m | 30 | 80 % (16/20) | 249.3 | 0.0 | 0.26 | 1185.7 | 0 % (0/20) |


## Frontier candidates (per route and mu)

Not dominated on path length, risk exposure, tilt exposure, planning time p95 by another run that reaches the goal on the same route at the same mu.


### rsbothh_mu0p5_10, mu 0.5: 1 candidates; 1 of 4 runs reach the goal

| vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 15 | 20 | 315.44 | 1.0 | 0.0 | 1.38 | 1.15 | 416.7 | 75.71 | 1.796 | 0.0 | 0.0 | 8.49 | 8 | 425 |


### rsbothh_mu0p5_10, mu 0.7: 2 candidates; 3 of 4 runs reach the goal

| vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 30 | 271.85 | 1.0 | 0.0 | 0.0 | 1.79 | 1364.2 | 195.73 | 1.945 | 0.0 | 0.0 | 0.0 | 0 | 1052 |
| 15 | 20 | 289.32 | 1.0 | 0.0 | 0.04 | 1.453 | 259.9 | 69.44 | 2.237 | 0.0 | 0.0 | 0.98 | 2 | 596 |


### rsbothh_mu0p5_14, mu 0.5: 2 candidates; 2 of 4 runs reach the goal

| vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 30 | 222.88 | 1.0 | 0.0 | 0.35 | 1.386 | 317.0 | 160.48 | 2.347 | 0.0 | 0.0 | 0.0 | 0 | 27 |
| 5 | 20 | 226.1 | 1.014 | 0.0 | 0.41 | 1.354 | 120.4 | 162.79 | 1.651 | 0.0 | 0.0 | 1.89 | 1 | 28 |


### rsbothh_mu0p5_14, mu 0.7: 1 candidates; 2 of 4 runs reach the goal

| vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 30 | 220.79 | 1.0 | 0.0 | 0.0 | 1.598 | 193.2 | 158.97 | 1.618 | 0.0 | 0.0 | 0.0 | 0 | 71 |


### rsbothh_mu0p5_16, mu 0.5: 3 candidates; 3 of 4 runs reach the goal

| vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 30 | 223.59 | 1.0 | 0.0 | 0.43 | 1.402 | 1387.4 | 160.99 | 2.535 | 0.0 | 0.0 | 1.72 | 2 | 657 |
| 5 | 20 | 243.44 | 1.089 | 0.0 | 1.81 | 1.234 | 220.9 | 175.28 | 2.212 | 0.0 | 0.0 | 4.74 | 4 | 304 |
| 15 | 30 | 292.88 | 1.0 | 0.0 | 0.07 | 1.431 | 3546.6 | 70.29 | 1.949 | 0.0 | 0.0 | 0.0 | 0 | 44 |


### rsbothh_mu0p5_16, mu 0.7: 2 candidates; 4 of 4 runs reach the goal

| vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 30 | 216.63 | 1.0 | 0.0 | 0.0 | 1.758 | 745.7 | 155.98 | 2.508 | 0.0 | 0.0 | 2.11 | 2 | 687 |
| 5 | 20 | 227.45 | 1.05 | 0.0 | 0.0 | 1.853 | 144.8 | 163.76 | 2.082 | 0.0 | 0.0 | 2.11 | 2 | 145 |


### rsbothh_mu0p5_18, mu 0.5: 2 candidates; 2 of 4 runs reach the goal

| vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 30 | 269.14 | 1.0 | 0.0 | 0.68 | 1.272 | 1250.1 | 193.78 | 2.059 | 0.0 | 0.0 | 0.0 | 0 | 762 |
| 15 | 30 | 283.14 | 1.0 | 0.0 | 0.49 | 1.242 | 1185.7 | 67.95 | 2.033 | 0.0 | 0.0 | 2.69 | 2 | 1301 |


### rsbothh_mu0p5_18, mu 0.7: 2 candidates; 3 of 4 runs reach the goal

| vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 30 | 269.15 | 1.0 | 0.0 | 0.0 | 1.781 | 1354.9 | 193.79 | 2.059 | 0.0 | 0.0 | 0.0 | 0 | 767 |
| 15 | 20 | 284.34 | 1.0 | 0.0 | 0.01 | 1.485 | 249.0 | 68.24 | 2.113 | 0.0 | 0.0 | 0.0 | 0 | 679 |


### rsbothh_mu0p5_24, mu 0.5: 1 candidates; 1 of 4 runs reach the goal

| vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 15 | 30 | 253.07 | 1.0 | 0.0 | 2.0 | 1.11 | 229.8 | 60.74 | 1.673 | 0.0 | 0.0 | 0.0 | 0 | 122 |


### rsbothh_mu0p5_24, mu 0.7: 3 candidates; 4 of 4 runs reach the goal

| vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 30 | 226.41 | 1.0 | 0.0 | 0.0 | 1.822 | 176.3 | 163.02 | 1.612 | 0.0 | 0.0 | 0.0 | 0 | 35 |
| 5 | 20 | 227.44 | 1.005 | 0.01 | 0.0 | 1.843 | 76.5 | 163.75 | 1.431 | 0.0 | 0.0 | 0.0 | 0 | 20 |
| 15 | 20 | 234.65 | 1.0 | 0.0 | 0.0 | 1.541 | 85.2 | 56.32 | 1.76 | 0.0 | 0.0 | 6.35 | 2 | 55 |


7 distinct candidates in frontier.json.
