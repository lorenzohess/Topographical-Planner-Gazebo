# Sweep final_l7_realtime (fixed mode)

Written 2026-11-30 00:17. Runs done: 40 of 40, 2 workers, 0.6 h.

## Outcomes

| route | runs | goal |
|---|---|---|
| hard3 | 8 | 8 |
| rstilts_mu0p3_5 | 8 | 8 |
| rstilts_mu0p3_7 | 8 | 8 |
| rstilts_mu0p5_12 | 8 | 8 |
| rstilts_mu0p5_9 | 8 | 8 |
| all | 40 | 40 |


## Goal rate per parameter value

| parameter | value | goal rate | mean length (goal) [m] | mean risk exposure (goal) [m] | mean tilt exposure (goal) [m] | median plan p95 [ms] | plan p95 <= 50 ms |
|---|---|---|---|---|---|---|---|
| mu | 0.5 | 100 % (20/20) | 208.6 | 0.0 | 5.61 | 33.5 | 70 % (14/20) |
| mu | 0.7 | 100 % (20/20) | 206.4 | 0.0 | 0.43 | 32.2 | 80 % (16/20) |
| vehicle.speed_kmh | 10 | 100 % (20/20) | 205.4 | 0.0 | 2.84 | 37.0 | 70 % (14/20) |
| vehicle.speed_kmh | 20 | 100 % (20/20) | 209.5 | 0.0 | 3.2 | 28.1 | 80 % (16/20) |
| window_m | 20 | 100 % (20/20) | 208.7 | 0.0 | 2.83 | 28.0 | 85 % (17/20) |
| window_m | 30 | 100 % (20/20) | 206.3 | 0.0 | 3.21 | 47.3 | 65 % (13/20) |


## Frontier candidates (per route and mu)

Not dominated on path length, risk exposure, tilt exposure, planning time p95 by another run that reaches the goal on the same route at the same mu.


### hard3, mu 0.5: 1 candidates; 4 of 4 runs reach the goal

| vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 10 | 20 | 166.68 | 1.0 | 0.0 | 0.0 | 2.729 | 29.1 | 60.01 | 2.69 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### hard3, mu 0.7: 2 candidates; 4 of 4 runs reach the goal

| vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 10 | 30 | 166.67 | 1.0 | 0.0 | 0.0 | 3.688 | 54.6 | 60.0 | 1.973 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 10 | 20 | 166.69 | 1.0 | 0.0 | 0.0 | 3.816 | 37.0 | 60.01 | 1.972 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### rstilts_mu0p3_5, mu 0.5: 3 candidates; 4 of 4 runs reach the goal

| vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 10 | 30 | 171.31 | 1.0 | 0.0 | 0.0 | 1.744 | 44.3 | 61.67 | 2.581 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 10 | 20 | 171.6 | 1.002 | 0.0 | 0.0 | 1.727 | 29.2 | 61.78 | 3.003 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 20 | 20 | 171.92 | 1.0 | 0.0 | 0.0 | 1.594 | 21.9 | 30.95 | 2.477 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### rstilts_mu0p3_5, mu 0.7: 2 candidates; 4 of 4 runs reach the goal

| vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 10 | 30 | 171.31 | 1.0 | 0.0 | 0.0 | 2.441 | 48.0 | 61.67 | 2.581 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 20 | 20 | 171.44 | 1.0 | 0.0 | 0.0 | 1.98 | 29.9 | 30.86 | 2.517 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### rstilts_mu0p3_7, mu 0.5: 2 candidates; 4 of 4 runs reach the goal

| vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 10 | 20 | 196.92 | 1.0 | 0.0 | 0.0 | 1.748 | 27.9 | 70.89 | 2.8 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 20 | 20 | 198.43 | 1.0 | 0.0 | 0.0 | 1.563 | 24.7 | 35.72 | 2.702 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### rstilts_mu0p3_7, mu 0.7: 3 candidates; 4 of 4 runs reach the goal

| vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 10 | 30 | 196.57 | 1.0 | 0.0 | 0.0 | 2.24 | 53.7 | 70.76 | 2.605 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 10 | 20 | 196.93 | 1.002 | 0.0 | 0.0 | 2.242 | 33.8 | 70.9 | 2.749 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 20 | 20 | 198.84 | 1.0 | 0.0 | 0.0 | 2.071 | 23.2 | 35.79 | 2.657 | 0.0 | 0.0 | 0.0 | 0 | 1 |


### rstilts_mu0p5_12, mu 0.5: 2 candidates; 4 of 4 runs reach the goal

| vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 10 | 30 | 238.02 | 1.0 | 0.0 | 0.68 | 1.441 | 24.0 | 85.69 | 3.385 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 20 | 30 | 238.27 | 1.0 | 0.0 | 0.67 | 1.449 | 20.7 | 42.89 | 3.369 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### rstilts_mu0p5_12, mu 0.7: 2 candidates; 4 of 4 runs reach the goal

| vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 10 | 30 | 238.02 | 1.0 | 0.0 | 0.0 | 2.018 | 23.6 | 85.69 | 3.385 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 20 | 20 | 238.25 | 1.0 | 0.0 | 0.0 | 2.028 | 19.3 | 42.89 | 3.372 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### rstilts_mu0p5_9, mu 0.5: 4 candidates; 4 of 4 runs reach the goal

| vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 10 | 20 | 250.71 | 1.0 | 0.0 | 27.49 | 1.017 | 110.8 | 90.26 | 2.716 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 20 | 30 | 258.62 | 1.0 | 0.0 | 32.12 | 0.665 | 63.8 | 46.55 | 2.185 | 0.0 | 1.01 | 0.0 | 0 | 1 |
| 10 | 30 | 259.15 | 1.034 | 0.0 | 26.08 | 1.07 | 760.0 | 93.29 | 3.336 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 20 | 20 | 277.08 | 1.071 | 0.0 | 23.81 | 1.101 | 20.3 | 49.87 | 2.185 | 0.0 | 0.0 | 5.33 | 4 | 0 |


### rstilts_mu0p5_9, mu 0.7: 4 candidates; 4 of 4 runs reach the goal

| vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 10 | 30 | 249.98 | 1.0 | 0.0 | 0.79 | 1.334 | 44.9 | 89.99 | 2.774 | 0.0 | 0.0 | 0.0 | 0 | 3 |
| 10 | 20 | 252.76 | 1.011 | 0.0 | 1.03 | 1.331 | 28.0 | 90.99 | 3.298 | 0.0 | 0.0 | 1.07 | 2 | 8 |
| 20 | 30 | 257.1 | 1.0 | 0.0 | 3.85 | 0.935 | 25.6 | 46.28 | 3.18 | 0.0 | 0.0 | 0.0 | 0 | 2 |
| 20 | 20 | 260.25 | 1.012 | 0.0 | 2.9 | 1.104 | 24.6 | 46.84 | 2.903 | 0.0 | 0.0 | 0.0 | 0 | 3 |


8 distinct candidates in frontier.json.
