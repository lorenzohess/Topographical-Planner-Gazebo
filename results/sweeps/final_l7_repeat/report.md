# Sweep final_l7_repeat (fixed mode)

Written 2026-11-29 23:41. Runs done: 20 of 20, 3 workers, 0.42 h.

## Outcomes

| route | runs | goal | no_path | no_progress |
|---|---|---|---|---|
| hard3 | 4 | 4 | 0 | 0 |
| rstilts_mu0p3_5 | 4 | 3 | 0 | 1 |
| rstilts_mu0p3_7 | 4 | 3 | 0 | 1 |
| rstilts_mu0p5_12 | 4 | 2 | 1 | 1 |
| rstilts_mu0p5_9 | 4 | 1 | 0 | 3 |
| all | 20 | 13 | 1 | 6 |


## Goal rate per parameter value

| parameter | value | goal rate | mean length (goal) [m] | mean risk exposure (goal) [m] | mean tilt exposure (goal) [m] | median plan p95 [ms] | plan p95 <= 50 ms |
|---|---|---|---|---|---|---|---|
| mu | 0.3 | 40 % (4/10) | 190.2 | 0.0 | 4.81 | 109.9 | 30 % (3/10) |
| mu | 0.5 | 90 % (9/10) | 200.9 | 0.0 | 3.13 | 45.6 | 60 % (6/10) |
| tilt.risk_lambda | 0.0 | 50 % (5/10) | 190.1 | 0.0 | 0.0 | 41.5 | 60 % (6/10) |
| tilt.risk_lambda | 1.0 | 80 % (8/10) | 202.3 | 0.0 | 5.92 | 91.2 | 30 % (3/10) |


## Frontier candidates (per route and mu)

Not dominated on path length, risk exposure, tilt exposure, planning time p95 by another run that reaches the goal on the same route at the same mu.


### hard3, mu 0.3: 1 candidates; 2 of 2 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 166.67 | 1.0 | 0.0 | 0.0 | 1.727 | 40.4 | 60.0 | 2.917 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### hard3, mu 0.5: 1 candidates; 2 of 2 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | 166.67 | 1.0 | 0.0 | 0.0 | 2.784 | 37.2 | 60.0 | 2.686 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### rstilts_mu0p3_5, mu 0.3: 1 candidates; 1 of 2 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 205.92 | 1.0 | 0.0 | 5.55 | 1.21 | 109.9 | 74.13 | 2.78 | 0.0 | 0.0 | 3.7 | 2 | 12 |


### rstilts_mu0p3_5, mu 0.5: 1 candidates; 2 of 2 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 171.59 | 1.0 | 0.0 | 0.0 | 1.727 | 34.1 | 61.77 | 3.003 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### rstilts_mu0p3_7, mu 0.3: 1 candidates; 1 of 2 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 221.44 | 1.0 | 0.0 | 13.7 | 1.014 | 54.5 | 79.72 | 2.607 | 0.0 | 0.0 | 2.19 | 1 | 0 |


### rstilts_mu0p3_7, mu 0.5: 1 candidates; 2 of 2 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | 196.91 | 1.0 | 0.0 | 0.0 | 1.745 | 38.1 | 70.89 | 2.8 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### rstilts_mu0p5_12, mu 0.3: 0 candidates; 0 of 2 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### rstilts_mu0p5_12, mu 0.5: 2 candidates; 2 of 2 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 238.29 | 1.0 | 0.0 | 0.68 | 1.441 | 58.8 | 85.79 | 3.39 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | 248.56 | 1.043 | 0.0 | 0.0 | 1.507 | 26.4 | 89.48 | 2.862 | 0.0 | 0.0 | 1.76 | 1 | 47 |


### rstilts_mu0p5_9, mu 0.3: 0 candidates; 0 of 2 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### rstilts_mu0p5_9, mu 0.5: 1 candidates; 1 of 2 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 250.69 | 1.0 | 0.0 | 27.47 | 1.018 | 118.0 | 90.25 | 2.623 | 0.0 | 0.0 | 0.0 | 0 | 0 |


3 distinct candidates in frontier.json.
