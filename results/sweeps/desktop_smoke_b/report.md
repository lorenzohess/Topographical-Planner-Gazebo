# Sweep desktop_smoke_b (fixed mode)

Written 2026-11-19 01:26. Runs done: 6 of 6, 3 workers, 0.04 h.

## Outcomes

| route | runs | goal |
|---|---|---|
| hard3 | 6 | 6 |
| all | 6 | 6 |


## Goal rate per parameter value

| parameter | value | goal rate | mean length (goal) [m] | mean risk exposure (goal) [m] | median plan p95 [ms] | plan p95 <= 50 ms |
|---|---|---|---|---|---|---|
| mu | 0.7 | 100 % (6/6) | 166.8 | 0.0 | 40.2 | 67 % (4/6) |
| window_m | 10 | 100 % (2/2) | 167.0 | 0.0 | 11.8 | 100 % (2/2) |
| window_m | 30 | 100 % (2/2) | 166.8 | 0.0 | 40.2 | 100 % (2/2) |
| window_m | 60 | 100 % (2/2) | 166.7 | 0.0 | 144.8 | 0 % (0/2) |
| costfield.risk_lambda | 0.0 | 100 % (3/3) | 166.9 | 0.0 | 40.2 | 67 % (2/3) |
| costfield.risk_lambda | 1.0 | 100 % (3/3) | 166.8 | 0.0 | 31.0 | 67 % (2/3) |


## Frontier candidates (per route and mu)

Not dominated on path length, risk exposure and planning time p95 by another run that reaches the goal on the same route at the same mu.


### hard3, mu 0.7: 3 candidates; 6 of 6 runs reach the goal

| window_m | costfield.risk_lambda | length [m] | rel. length | risk exp. [m] | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 60 | 1.0 | 166.7 | 1.0 | 0.0 | 103.6 | 30.01 | 2.741 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 30 | 1.0 | 166.72 | 1.0 | 0.0 | 31.0 | 30.01 | 3.39 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 10 | 1.0 | 166.99 | 1.002 | 0.0 | 9.3 | 30.06 | 3.109 | 0.0 | 0.0 | 0.0 | 0 | 0 |


3 distinct candidates in frontier.json.
