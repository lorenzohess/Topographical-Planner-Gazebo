# Sweep simran_rho_fixed (fixed mode)

Written 2026-11-21 04:42. Runs done: 120 of 120, 3 workers, 1.64 h.

## Outcomes

| route | runs | goal | limit | stuck |
|---|---|---|---|---|
| terrain_0001_rsrhoband_mu0p7_2 | 24 | 8 | 16 | 0 |
| terrain_0018_rsrhoband_mu0p7_1 | 24 | 0 | 4 | 20 |
| terrain_0018_rsrhoband_mu0p7_3 | 24 | 5 | 4 | 15 |
| terrain_0018_rsrhoband_mu0p7_4 | 24 | 8 | 4 | 12 |
| terrain_0103_rsrhoband_mu0p7_4 | 24 | 15 | 8 | 1 |
| all | 120 | 36 | 36 | 48 |


## Goal rate per parameter value

| parameter | value | goal rate | mean length (goal) [m] | mean risk exposure (goal) [m] | mean tilt exposure (goal) [m] | median plan p95 [ms] | plan p95 <= 50 ms |
|---|---|---|---|---|---|---|---|
| mu | 0.5 | 27 % (16/60) | 72.5 | 0.09 | 1.71 | 1426.8 | 0 % (0/60) |
| mu | 0.7 | 33 % (20/60) | 57.3 | 0.16 | 0.1 | 360.7 | 0 % (0/60) |
| costfield.risk_lambda | 0.0 | 0 % (0/40) |  |  |  | 6986.3 | 0 % (0/40) |
| costfield.risk_lambda | 0.5 | 40 % (16/40) | 73.0 | 0.04 | 0.8 | 676.3 | 0 % (0/40) |
| costfield.risk_lambda | 1.0 | 50 % (20/40) | 56.9 | 0.2 | 0.83 | 288.4 | 0 % (0/40) |
| costfield.risk_weight | 0.05 | 27 % (8/30) | 64.0 | 0.2 | 0.94 | 676.3 | 0 % (0/30) |
| costfield.risk_weight | 0.25 | 30 % (9/30) | 63.6 | 0.19 | 0.88 | 619.7 | 0 % (0/30) |
| costfield.risk_weight | 1.0 | 30 % (9/30) | 63.7 | 0.07 | 0.85 | 646.5 | 0 % (0/30) |
| costfield.risk_weight | 4.0 | 33 % (10/30) | 64.9 | 0.06 | 0.64 | 792.4 | 0 % (0/30) |


## Frontier candidates (per route and mu)

Not dominated on path length, risk exposure, planning time p95 by another run that reaches the goal on the same route at the same mu.


### terrain_0001_rsrhoband_mu0p7_2, mu 0.5: 0 candidates; 0 of 12 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### terrain_0001_rsrhoband_mu0p7_2, mu 0.7: 2 candidates; 8 of 12 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.05 | 51.38 | 1.0 | 1.12 | 0.42 | 1.283 | 151.8 | 18.5 | 0.946 | 0.4 | 0.0 | 0.0 | 0 | 2 |
| 1.0 | 1.0 | 52.4 | 1.02 | 0.03 | 0.13 | 1.288 | 160.6 | 18.86 | 1.436 | 0.0 | 0.0 | 0.0 | 0 | 3 |


### terrain_0018_rsrhoband_mu0p7_1, mu 0.5: 0 candidates; 0 of 12 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### terrain_0018_rsrhoband_mu0p7_1, mu 0.7: 0 candidates; 0 of 12 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### terrain_0018_rsrhoband_mu0p7_3, mu 0.5: 1 candidates; 4 of 12 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 4.0 | 110.45 | 1.0 | 0.06 | 0.61 | 1.278 | 1352.5 | 39.76 | 1.405 | 0.0 | 0.0 | 11.79 | 9 | 235 |


### terrain_0018_rsrhoband_mu0p7_3, mu 0.7: 1 candidates; 1 of 12 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 4.0 | 70.76 | 1.0 | 0.04 | 0.28 | 1.289 | 153.8 | 25.47 | 1.38 | 0.0 | 0.0 | 0.0 | 0 | 8 |


### terrain_0018_rsrhoband_mu0p7_4, mu 0.5: 1 candidates; 4 of 12 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 4.0 | 53.31 | 1.0 | 0.06 | 1.0 | 1.235 | 62.8 | 19.19 | 1.379 | 0.0 | 0.0 | 1.77 | 1 | 3 |


### terrain_0018_rsrhoband_mu0p7_4, mu 0.7: 1 candidates; 4 of 12 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.25 | 53.25 | 1.0 | 0.06 | 0.0 | 1.729 | 88.9 | 19.17 | 1.379 | 0.0 | 0.0 | 1.77 | 1 | 9 |


### terrain_0103_rsrhoband_mu0p7_4, mu 0.5: 3 candidates; 8 of 12 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 1.0 | 61.91 | 1.0 | 0.23 | 3.29 | 0.648 | 535.5 | 22.29 | 1.324 | 0.0 | 0.0 | 0.0 | 0 | 34 |
| 1.0 | 0.25 | 61.92 | 1.0 | 0.23 | 3.25 | 0.647 | 355.3 | 22.29 | 1.324 | 0.0 | 0.0 | 0.0 | 0 | 32 |
| 0.5 | 0.05 | 63.2 | 1.021 | 0.01 | 2.49 | 0.701 | 257.8 | 22.75 | 1.465 | 0.0 | 0.0 | 0.0 | 0 | 79 |


### terrain_0103_rsrhoband_mu0p7_4, mu 0.7: 2 candidates; 7 of 12 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 4.0 | 60.17 | 1.0 | 0.05 | 0.02 | 1.463 | 215.4 | 21.66 | 1.384 | 0.0 | 0.0 | 0.0 | 0 | 38 |
| 0.5 | 0.05 | 60.28 | 1.002 | 0.02 | 0.0 | 1.514 | 936.2 | 21.7 | 1.446 | 0.0 | 0.0 | 0.0 | 0 | 65 |


10 distinct candidates in frontier.json.
