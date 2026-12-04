# Sweep final_e1_budget (fixed mode)

Written 2026-11-30 11:35. Runs done: 24 of 24, 3 workers, 1.29 h.

## Outcomes

| route | runs | goal | interrupted | limit | no_progress |
|---|---|---|---|---|---|
| rand12 | 2 | 0 | 0 | 2 | 0 |
| rand15 | 2 | 0 | 1 | 1 | 0 |
| rand16 | 2 | 0 | 2 | 0 | 0 |
| rand2 | 2 | 1 | 0 | 1 | 0 |
| rand4 | 2 | 0 | 0 | 1 | 1 |
| rand6 | 2 | 0 | 0 | 1 | 1 |
| rand7 | 2 | 0 | 1 | 1 | 0 |
| rsbothh_mu0p5_10 | 2 | 2 | 0 | 0 | 0 |
| rsbothh_mu0p5_14 | 2 | 2 | 0 | 0 | 0 |
| rsbothh_mu0p5_16 | 2 | 2 | 0 | 0 | 0 |
| rsbothh_mu0p5_18 | 2 | 2 | 0 | 0 | 0 |
| rsbothh_mu0p5_24 | 2 | 2 | 0 | 0 | 0 |
| all | 24 | 11 | 4 | 7 | 2 |


## Goal rate per parameter value

| parameter | value | goal rate | mean length (goal) [m] | mean risk exposure (goal) [m] | mean tilt exposure (goal) [m] | median plan p95 [ms] | plan p95 <= 50 ms |
|---|---|---|---|---|---|---|---|
| planner.max_expansions | 10000 | 42 % (5/12) | 245.2 | 0.0 | 0.56 | 11758.9 | 0 % (0/12) |
| planner.max_expansions | 20000 | 50 % (6/12) | 262.6 | 0.0 | 0.51 | 1983.4 | 0 % (0/12) |


## Frontier candidates (per route and mu)

Not dominated on path length, risk exposure, tilt exposure, planning time p95 by another run that reaches the goal on the same route at the same mu.


### rand12, mu 0.5: 0 candidates; 0 of 2 runs reach the goal

| planner.max_expansions | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### rand15, mu 0.5: 0 candidates; 0 of 2 runs reach the goal

| planner.max_expansions | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### rand16, mu 0.5: 0 candidates; 0 of 2 runs reach the goal

| planner.max_expansions | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### rand2, mu 0.5: 1 candidates; 1 of 2 runs reach the goal

| planner.max_expansions | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 20000 | 349.71 | 1.0 | 0.0 | 0.25 | 1.34 | 986.7 | 125.9 | 1.876 | 0.0 | 0.0 | 0.0 | 0 | 245 |


### rand4, mu 0.5: 0 candidates; 0 of 2 runs reach the goal

| planner.max_expansions | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### rand6, mu 0.5: 0 candidates; 0 of 2 runs reach the goal

| planner.max_expansions | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### rand7, mu 0.5: 0 candidates; 0 of 2 runs reach the goal

| planner.max_expansions | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### rsbothh_mu0p5_10, mu 0.5: 1 candidates; 2 of 2 runs reach the goal

| planner.max_expansions | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 20000 | 278.13 | 1.0 | 0.0 | 1.03 | 1.225 | 1983.4 | 100.13 | 1.733 | 0.0 | 0.0 | 2.14 | 2 | 1329 |


### rsbothh_mu0p5_14, mu 0.5: 1 candidates; 2 of 2 runs reach the goal

| planner.max_expansions | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 10000 | 224.17 | 1.0 | 0.0 | 0.01 | 1.481 | 325.0 | 80.7 | 2.488 | 0.0 | 0.0 | 0.0 | 0 | 28 |


### rsbothh_mu0p5_16, mu 0.5: 1 candidates; 2 of 2 runs reach the goal

| planner.max_expansions | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 10000 | 226.49 | 1.0 | 0.0 | 1.38 | 1.186 | 1490.0 | 81.54 | 1.981 | 0.0 | 0.0 | 2.75 | 2 | 766 |


### rsbothh_mu0p5_18, mu 0.5: 1 candidates; 2 of 2 runs reach the goal

| planner.max_expansions | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 10000 | 268.62 | 1.0 | 0.0 | 0.36 | 1.257 | 1472.4 | 96.7 | 2.312 | 0.0 | 0.0 | 0.0 | 0 | 786 |


### rsbothh_mu0p5_24, mu 0.5: 1 candidates; 2 of 2 runs reach the goal

| planner.max_expansions | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 20000 | 228.36 | 1.0 | 0.0 | 0.02 | 1.48 | 215.1 | 82.21 | 2.028 | 0.0 | 0.0 | 0.0 | 0 | 97 |


2 distinct candidates in frontier.json.
