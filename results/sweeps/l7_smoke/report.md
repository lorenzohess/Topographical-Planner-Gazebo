# Sweep l7_smoke (fixed mode)

Written 2026-11-19 01:23. Runs done: 4 of 4, 2 workers, 0.07 h.

## Outcomes

| route | runs | goal |
|---|---|---|
| hard3 | 4 | 4 |
| all | 4 | 4 |


## Goal rate per parameter value

| parameter | value | goal rate | mean length (goal) [m] | mean risk exposure (goal) [m] | median plan p95 [ms] | plan p95 <= 50 ms |
|---|---|---|---|---|---|---|
| mu | 0.7 | 100 % (4/4) | 166.8 | 0.0 | 80.0 | 50 % (2/4) |
| window_m | 10 | 100 % (2/2) | 167.0 | 0.0 | 8.1 | 100 % (2/2) |
| window_m | 60 | 100 % (2/2) | 166.7 | 0.0 | 91.8 | 0 % (0/2) |
| costfield.risk_lambda | 0.0 | 100 % (2/2) | 166.8 | 0.0 | 91.8 | 50 % (1/2) |
| costfield.risk_lambda | 1.0 | 100 % (2/2) | 166.8 | 0.0 | 80.0 | 50 % (1/2) |


## Frontier candidates (per route and mu)

Not dominated on path length, risk exposure and planning time p95 by another run that reaches the goal on the same route at the same mu.


### hard3, mu 0.7: 2 candidates; 4 of 4 runs reach the goal

| window_m | costfield.risk_lambda | length [m] | rel. length | risk exp. [m] | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 60 | 1.0 | 166.7 | 1.0 | 0.0 | 80.0 | 30.01 | 2.741 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 10 | 0.0 | 166.99 | 1.002 | 0.0 | 7.6 | 30.06 | 3.109 | 0.0 | 0.0 | 0.0 | 0 | 0 |


2 distinct candidates in frontier.json.
