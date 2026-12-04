# Sweep e1_rho_fixed (fixed mode)

Written 2026-11-21 06:24. Runs done: 60 of 60, 3 workers, 1.69 h.

## Outcomes

| route | runs | flipped | goal | limit | stuck |
|---|---|---|---|---|---|
| rsrhoband_mu0p7_1 | 12 | 0 | 12 | 0 | 0 |
| rsrhoband_mu0p7_11 | 12 | 0 | 4 | 8 | 0 |
| rsrhoband_mu0p7_12 | 12 | 5 | 6 | 0 | 1 |
| rsrhoband_mu0p7_5 | 12 | 0 | 0 | 12 | 0 |
| rsrhoband_mu0p7_6 | 12 | 0 | 0 | 12 | 0 |
| all | 60 | 5 | 22 | 32 | 1 |


## Goal rate per parameter value

| parameter | value | goal rate | mean length (goal) [m] | mean risk exposure (goal) [m] | mean tilt exposure (goal) [m] | median plan p95 [ms] | plan p95 <= 50 ms |
|---|---|---|---|---|---|---|---|
| mu | 0.5 | 53 % (16/30) | 236.8 | 0.0 | 0.21 | 1552.4 | 0 % (0/30) |
| mu | 0.7 | 20 % (6/30) | 243.7 | 0.0 | 0.02 | 4797.9 | 0 % (0/30) |
| costfield.risk_lambda | 0.0 | 40 % (8/20) | 241.6 | 0.0 | 0.21 | 4537.2 | 0 % (0/20) |
| costfield.risk_lambda | 0.5 | 40 % (8/20) | 241.0 | 0.0 | 0.15 | 4381.4 | 0 % (0/20) |
| costfield.risk_lambda | 1.0 | 30 % (6/20) | 231.7 | 0.0 | 0.1 | 4660.8 | 0 % (0/20) |
| costfield.risk_weight | 0.25 | 37 % (11/30) | 238.7 | 0.0 | 0.16 | 4381.4 | 0 % (0/30) |
| costfield.risk_weight | 4.0 | 37 % (11/30) | 238.7 | 0.0 | 0.16 | 4423.3 | 0 % (0/30) |


## Frontier candidates (per route and mu)

Not dominated on path length, risk exposure, planning time p95 by another run that reaches the goal on the same route at the same mu.


### rsrhoband_mu0p7_1, mu 0.5: 2 candidates; 6 of 6 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | 4.0 | 242.48 | 1.0 | 0.0 | 0.21 | 1.313 | 197.0 | 87.29 | 2.048 | 0.0 | 0.0 | 0.0 | 0 | 33 |
| 0.5 | 0.25 | 243.58 | 1.005 | 0.0 | 0.3 | 1.382 | 194.3 | 87.69 | 2.234 | 0.0 | 0.0 | 0.0 | 0 | 27 |


### rsrhoband_mu0p7_1, mu 0.7: 2 candidates; 6 of 6 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 4.0 | 242.39 | 1.0 | 0.0 | 0.0 | 1.599 | 230.8 | 87.26 | 2.189 | 0.0 | 0.0 | 0.0 | 0 | 145 |
| 0.5 | 4.0 | 243.12 | 1.003 | 0.0 | 0.0 | 1.599 | 209.0 | 87.52 | 2.189 | 0.0 | 0.0 | 0.0 | 0 | 142 |


### rsrhoband_mu0p7_11, mu 0.5: 2 candidates; 4 of 6 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 0.25 | 267.87 | 1.0 | 0.0 | 0.3 | 1.34 | 1511.5 | 96.43 | 2.084 | 0.0 | 0.0 | 0.0 | 0 | 502 |
| 0.0 | 4.0 | 268.82 | 1.004 | 0.0 | 0.58 | 1.368 | 1258.0 | 96.77 | 2.084 | 0.0 | 0.0 | 0.0 | 0 | 454 |


### rsrhoband_mu0p7_11, mu 0.7: 0 candidates; 0 of 6 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### rsrhoband_mu0p7_12, mu 0.5: 1 candidates; 6 of 6 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.25 | 209.08 | 1.0 | 0.0 | 0.0 | 1.662 | 225.4 | 75.27 | 2.044 | 0.0 | 0.0 | 0.0 | 0 | 74 |


### rsrhoband_mu0p7_12, mu 0.7: 0 candidates; 0 of 6 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### rsrhoband_mu0p7_5, mu 0.5: 0 candidates; 0 of 6 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### rsrhoband_mu0p7_5, mu 0.7: 0 candidates; 0 of 6 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### rsrhoband_mu0p7_6, mu 0.5: 0 candidates; 0 of 6 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### rsrhoband_mu0p7_6, mu 0.7: 0 candidates; 0 of 6 runs reach the goal

| costfield.risk_lambda | costfield.risk_weight | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


5 distinct candidates in frontier.json.
