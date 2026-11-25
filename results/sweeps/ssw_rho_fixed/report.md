# Sweep ssw_rho_fixed (fixed mode)

Written 2026-11-21 13:32. Runs done: 60 of 60, 3 workers, 0.48 h.

## Outcomes

| route | runs | goal | limit |
|---|---|---|---|
| rsrhoband_mu0p7_1 | 12 | 6 | 6 |
| rsrhobandt_mu0p7_1 | 12 | 12 | 0 |
| rsrhobandt_mu0p7_2 | 12 | 12 | 0 |
| rsrhobandt_mu0p7_3 | 12 | 12 | 0 |
| rsrhobandt_mu0p7_4 | 12 | 12 | 0 |
| all | 60 | 54 | 6 |


## Goal rate per parameter value

| parameter | value | goal rate | mean length (goal) [m] | mean risk exposure (goal) [m] | mean tilt exposure (goal) [m] | median plan p95 [ms] | plan p95 <= 50 ms |
|---|---|---|---|---|---|---|---|
| mu | 0.5 | 87 % (26/30) | 74.1 | 0.03 | 0.18 | 279.0 | 0 % (0/30) |
| mu | 0.7 | 93 % (28/30) | 76.3 | 0.07 | 0.0 | 228.8 | 0 % (0/30) |
| costfield.risk_lambda | 0.0 | 100 % (20/20) | 82.5 | 0.0 | 0.16 | 341.3 | 0 % (0/20) |
| costfield.risk_lambda | 0.5 | 80 % (16/20) | 68.7 | 0.08 | 0.05 | 273.3 | 0 % (0/20) |
| costfield.risk_lambda | 1.0 | 90 % (18/20) | 73.0 | 0.09 | 0.04 | 210.7 | 0 % (0/20) |
| costfield.risk_weight | 0.25 | 90 % (27/30) | 75.2 | 0.07 | 0.07 | 280.0 | 0 % (0/30) |
| costfield.risk_weight | 4.0 | 90 % (27/30) | 75.2 | 0.03 | 0.1 | 232.9 | 0 % (0/30) |


## Frontier candidates (per route and mu)

Not dominated on path length, risk exposure, planning time p95 by another run that reaches the goal on the same route at the same mu.


### rsrhoband_mu0p7_1, mu 0.5: 1 candidates; 2 of 6 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | 0.25 | 111.09 | 1.0 | 0.0 | 1.07 | 1.241 | 892.4 | 39.99 | 1.503 | 0.0 | 0.0 | 2.11 | 1 | 111 |


### rsrhoband_mu0p7_1, mu 0.7: 2 candidates; 4 of 6 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.25 | 107.08 | 1.0 | 0.13 | 0.0 | 1.491 | 1569.9 | 38.55 | 1.335 | 0.0 | 0.0 | 2.11 | 1 | 784 |
| 0.0 | 4.0 | 113.27 | 1.058 | 0.0 | 0.0 | 1.712 | 2594.3 | 40.78 | 1.517 | 0.0 | 0.0 | 2.18 | 1 | 292 |


### rsrhobandt_mu0p7_1, mu 0.5: 2 candidates; 6 of 6 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 4.0 | 70.02 | 1.0 | 0.1 | 0.05 | 1.431 | 184.0 | 25.21 | 1.31 | 0.0 | 0.0 | 0.0 | 0 | 223 |
| 0.0 | 0.25 | 75.22 | 1.074 | 0.0 | 0.02 | 1.457 | 206.7 | 27.08 | 1.544 | 0.0 | 0.0 | 1.72 | 2 | 134 |


### rsrhobandt_mu0p7_1, mu 0.7: 2 candidates; 6 of 6 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 4.0 | 70.23 | 1.0 | 0.02 | 0.0 | 1.828 | 190.1 | 25.28 | 1.446 | 0.0 | 0.0 | 0.0 | 0 | 250 |
| 0.0 | 0.25 | 74.6 | 1.062 | 0.0 | 0.0 | 1.603 | 205.8 | 26.86 | 1.489 | 0.0 | 0.0 | 1.13 | 2 | 161 |


### rsrhobandt_mu0p7_2, mu 0.5: 2 candidates; 6 of 6 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.25 | 75.74 | 1.0 | 0.0 | 0.07 | 1.405 | 175.4 | 27.27 | 1.475 | 0.0 | 0.0 | 2.18 | 1 | 86 |
| 0.5 | 4.0 | 75.76 | 1.0 | 0.0 | 0.06 | 1.413 | 168.1 | 27.27 | 1.606 | 0.0 | 0.0 | 2.18 | 1 | 76 |


### rsrhobandt_mu0p7_2, mu 0.7: 2 candidates; 6 of 6 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.25 | 78.02 | 1.0 | 0.03 | 0.0 | 1.974 | 161.8 | 28.09 | 1.424 | 0.0 | 0.0 | 2.18 | 1 | 85 |
| 1.0 | 4.0 | 78.92 | 1.012 | 0.0 | 0.02 | 1.447 | 144.1 | 28.41 | 1.599 | 0.0 | 0.0 | 2.18 | 1 | 70 |


### rsrhobandt_mu0p7_3, mu 0.5: 1 candidates; 6 of 6 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | 0.25 | 65.02 | 1.0 | 0.0 | 0.05 | 1.426 | 164.9 | 23.41 | 1.577 | 0.0 | 0.0 | 0.0 | 0 | 184 |


### rsrhobandt_mu0p7_3, mu 0.7: 3 candidates; 6 of 6 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 4.0 | 57.56 | 1.0 | 0.26 | 0.0 | 1.729 | 108.2 | 20.72 | 1.213 | 0.0 | 0.0 | 0.0 | 0 | 12 |
| 0.5 | 0.25 | 57.57 | 1.0 | 0.25 | 0.0 | 1.729 | 112.9 | 20.73 | 1.26 | 0.0 | 0.0 | 0.0 | 0 | 11 |
| 0.0 | 4.0 | 64.44 | 1.12 | 0.0 | 0.01 | 1.47 | 156.8 | 23.2 | 1.618 | 0.0 | 0.0 | 0.0 | 0 | 49 |


### rsrhobandt_mu0p7_4, mu 0.5: 2 candidates; 6 of 6 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 4.0 | 66.1 | 1.0 | 0.0 | 0.41 | 1.147 | 373.3 | 23.79 | 1.597 | 0.0 | 0.0 | 1.79 | 1 | 17 |
| 1.0 | 0.25 | 66.48 | 1.006 | 0.23 | 0.0 | 1.494 | 280.0 | 23.93 | 1.275 | 0.0 | 0.0 | 1.79 | 1 | 44 |


### rsrhobandt_mu0p7_4, mu 0.7: 1 candidates; 6 of 6 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 4.0 | 66.1 | 1.0 | 0.0 | 0.0 | 1.606 | 210.7 | 23.79 | 1.597 | 0.0 | 0.0 | 1.79 | 1 | 18 |


10 distinct candidates in frontier.json.
