# Sweep e1_smoke (fixed mode)

Written 2026-11-20 10:52. Runs done: 1 of 1, 1 workers, 0.02 h.

## Outcomes

| route | runs | goal |
|---|---|---|
| rsbothh_mu0p5_24 | 1 | 1 |
| all | 1 | 1 |


## Goal rate per parameter value

| parameter | value | goal rate | mean length (goal) [m] | mean risk exposure (goal) [m] | median plan p95 [ms] | plan p95 <= 50 ms |
|---|---|---|---|---|---|---|
| mu | 0.5 | 100 % (1/1) | 255.3 | 0.0 | 128.9 | 0 % (0/1) |
| costfield.risk_lambda | 1.0 | 100 % (1/1) | 255.3 | 0.0 | 128.9 | 0 % (0/1) |
| tilt.risk_lambda | 1.0 | 100 % (1/1) | 255.3 | 0.0 | 128.9 | 0 % (0/1) |
| vehicle.speed_kmh | 20 | 100 % (1/1) | 255.3 | 0.0 | 128.9 | 0 % (0/1) |
| window_m | 30 | 100 % (1/1) | 255.3 | 0.0 | 128.9 | 0 % (0/1) |


## Frontier candidates (per route and mu)

Not dominated on path length, risk exposure and planning time p95 by another run that reaches the goal on the same route at the same mu.


### rsbothh_mu0p5_24, mu 0.5: 1 candidates; 1 of 1 runs reach the goal

| costfield.risk_lambda | tilt.risk_lambda | vehicle.speed_kmh | window_m | length [m] | rel. length | risk exp. [m] | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 1.0 | 20 | 30 | 255.35 | 1.0 | 0.0 | 128.9 | 45.96 | 2.651 | 0.0 | 0.0 | 0.0 | 0 | 92 |


1 distinct candidates in frontier.json.
