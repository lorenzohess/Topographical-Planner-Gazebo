# Sweep l7_fixed_hard3 (fixed mode)

Written 2026-11-19 07:52. Runs done: 648 of 648, 3 workers, 6.41 h.

## Outcomes

| route | runs | goal | limit | no_path | no_progress |
|---|---|---|---|---|---|
| hard3 | 648 | 570 | 42 | 12 | 24 |
| all | 648 | 570 | 42 | 12 | 24 |


## Goal rate per parameter value

| parameter | value | goal rate | mean length (goal) [m] | mean risk exposure (goal) [m] | median plan p95 [ms] | plan p95 <= 50 ms |
|---|---|---|---|---|---|---|
| mu | 0.3 | 85 % (183/216) | 172.0 | 0.0 | 70.9 | 44 % (94/216) |
| mu | 0.5 | 89 % (192/216) | 167.1 | 0.0 | 42.5 | 54 % (117/216) |
| mu | 0.7 | 90 % (195/216) | 169.9 | 0.0 | 39.4 | 56 % (122/216) |
| costfield.risk_lambda | 0.0 | 88 % (190/216) | 169.9 | 0.0 | 47.9 | 52 % (112/216) |
| costfield.risk_lambda | 0.5 | 88 % (190/216) | 169.4 | 0.0 | 48.7 | 51 % (111/216) |
| costfield.risk_lambda | 1.0 | 88 % (190/216) | 169.6 | 0.0 | 47.5 | 51 % (110/216) |
| costfield.geometric_check | False | 82 % (267/324) | 169.6 | 0.0 | 76.8 | 44 % (142/324) |
| costfield.geometric_check | True | 94 % (303/324) | 169.7 | 0.0 | 35.1 | 59 % (191/324) |
| costfield.dynamic_check | False | 91 % (294/324) | 166.9 | 0.0 | 41.7 | 52 % (169/324) |
| costfield.dynamic_check | True | 85 % (276/324) | 172.5 | 0.0 | 49.2 | 51 % (164/324) |
| vehicle.speed_kmh | 10 | 83 % (180/216) | 166.5 | 0.0 | 59.3 | 50 % (108/216) |
| vehicle.speed_kmh | 20 | 97 % (210/216) | 169.2 | 0.0 | 39.6 | 59 % (127/216) |
| vehicle.speed_kmh | 30 | 83 % (180/216) | 173.2 | 0.0 | 60.3 | 45 % (98/216) |
| planner.allow_reverse | False | 88 % (285/324) | 170.2 | 0.0 | 39.6 | 55 % (177/324) |
| planner.allow_reverse | True | 88 % (285/324) | 169.0 | 0.0 | 55.9 | 48 % (156/324) |
| window_m | 10 | 86 % (186/216) | 167.7 | 0.0 | 18.3 | 89 % (192/216) |
| window_m | 30 | 97 % (210/216) | 171.7 | 0.0 | 40.7 | 61 % (131/216) |
| window_m | 60 | 81 % (174/216) | 169.3 | 0.0 | 126.8 | 5 % (10/216) |


## Frontier candidates (per route and mu)

Not dominated on path length, risk exposure and planning time p95 by another run that reaches the goal on the same route at the same mu.


### hard3, mu 0.3: 5 candidates; 183 of 216 runs reach the goal

| costfield.risk_lambda | costfield.geometric_check | costfield.dynamic_check | vehicle.speed_kmh | planner.allow_reverse | window_m | length [m] | rel. length | risk exp. [m] | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | False | False | 10 | False | 10 | 166.08 | 1.0 | 0.0 | 24.0 | 59.79 | 2.137 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | True | False | 30 | True | 10 | 166.53 | 1.0 | 0.0 | 21.0 | 19.98 | 2.37 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.5 | False | False | 20 | False | 10 | 166.57 | 1.0 | 0.0 | 10.6 | 29.98 | 2.794 | 0.0 | 6.22 | 0.0 | 0 | 1 |
| 0.5 | True | False | 20 | False | 10 | 166.76 | 1.001 | 0.0 | 9.8 | 30.02 | 2.611 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | True | False | 10 | False | 10 | 166.89 | 1.005 | 0.0 | 8.4 | 60.08 | 3.098 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### hard3, mu 0.5: 4 candidates; 192 of 216 runs reach the goal

| costfield.risk_lambda | costfield.geometric_check | costfield.dynamic_check | vehicle.speed_kmh | planner.allow_reverse | window_m | length [m] | rel. length | risk exp. [m] | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | False | False | 10 | False | 10 | 166.17 | 1.0 | 0.0 | 25.9 | 59.82 | 2.178 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | False | False | 30 | False | 30 | 166.46 | 1.0 | 0.0 | 24.8 | 19.98 | 3.06 | 0.0 | 0.89 | 0.0 | 0 | 0 |
| 0.5 | True | False | 30 | True | 10 | 166.53 | 1.0 | 0.0 | 11.0 | 19.98 | 2.657 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 1.0 | True | False | 10 | False | 10 | 166.89 | 1.004 | 0.0 | 9.3 | 60.08 | 3.098 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### hard3, mu 0.7: 7 candidates; 195 of 216 runs reach the goal

| costfield.risk_lambda | costfield.geometric_check | costfield.dynamic_check | vehicle.speed_kmh | planner.allow_reverse | window_m | length [m] | rel. length | risk exp. [m] | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | False | False | 10 | False | 10 | 166.12 | 1.0 | 0.0 | 26.4 | 59.8 | 3.371 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.0 | False | False | 30 | False | 30 | 166.23 | 1.0 | 0.0 | 25.2 | 19.95 | 3.054 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.5 | True | False | 30 | False | 30 | 166.46 | 1.001 | 0.0 | 19.3 | 19.97 | 1.922 | 0.0 | 0.0 | 0.0 | 0 | 1 |
| 0.0 | False | True | 20 | True | 10 | 166.68 | 1.0 | 0.0 | 17.6 | 30.0 | 2.866 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.5 | True | False | 10 | True | 10 | 166.89 | 1.005 | 0.0 | 10.1 | 60.08 | 3.098 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.5 | True | True | 10 | False | 10 | 166.89 | 1.005 | 0.0 | 10.1 | 60.08 | 3.098 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.5 | True | True | 20 | False | 10 | 166.99 | 1.002 | 0.0 | 8.5 | 30.06 | 3.109 | 0.0 | 0.0 | 0.0 | 0 | 0 |


16 distinct candidates in frontier.json.
