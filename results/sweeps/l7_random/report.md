# Sweep l7_random (random mode)

Written 2026-11-19 11:27. Runs done: 320 of 320, 3 workers, 3.59 h.

## Outcomes

| route | runs | flipped | goal | limit | no_path | no_progress | stuck |
|---|---|---|---|---|---|---|---|
| rand1 | 16 | 0 | 15 | 0 | 1 | 0 | 0 |
| rand10 | 16 | 0 | 16 | 0 | 0 | 0 | 0 |
| rand11 | 16 | 1 | 10 | 0 | 2 | 0 | 3 |
| rand12 | 16 | 0 | 16 | 0 | 0 | 0 | 0 |
| rand13 | 16 | 0 | 16 | 0 | 0 | 0 | 0 |
| rand14 | 16 | 1 | 10 | 0 | 1 | 1 | 3 |
| rand15 | 16 | 0 | 14 | 0 | 0 | 1 | 1 |
| rand16 | 16 | 0 | 13 | 0 | 0 | 1 | 2 |
| rand17 | 16 | 2 | 14 | 0 | 0 | 0 | 0 |
| rand18 | 16 | 0 | 15 | 1 | 0 | 0 | 0 |
| rand19 | 16 | 0 | 15 | 0 | 0 | 1 | 0 |
| rand2 | 16 | 0 | 16 | 0 | 0 | 0 | 0 |
| rand20 | 16 | 1 | 13 | 0 | 0 | 0 | 2 |
| rand3 | 16 | 0 | 15 | 0 | 0 | 0 | 1 |
| rand4 | 16 | 0 | 13 | 0 | 0 | 1 | 2 |
| rand5 | 16 | 0 | 16 | 0 | 0 | 0 | 0 |
| rand6 | 16 | 1 | 14 | 0 | 0 | 0 | 1 |
| rand7 | 16 | 0 | 16 | 0 | 0 | 0 | 0 |
| rand8 | 16 | 0 | 16 | 0 | 0 | 0 | 0 |
| rand9 | 16 | 0 | 16 | 0 | 0 | 0 | 0 |
| all | 320 | 6 | 289 | 1 | 4 | 5 | 15 |


## Goal rate per parameter value

| parameter | value | goal rate | mean length (goal) [m] | mean risk exposure (goal) [m] | median plan p95 [ms] | plan p95 <= 50 ms |
|---|---|---|---|---|---|---|
| mu | 0.3 | 87 % (87/100) | 246.9 | 0.01 | 23.7 | 85 % (85/100) |
| mu | 0.5 | 86 % (69/80) | 244.9 | 0.0 | 26.4 | 80 % (64/80) |
| mu | 0.7 | 95 % (133/140) | 244.7 | 0.0 | 21.5 | 82 % (115/140) |
| costfield.risk_lambda | 0.0 | 97 % (58/60) | 247.2 | 0.01 | 24.4 | 80 % (48/60) |
| costfield.risk_lambda | 0.5 | 94 % (150/160) | 247.2 | 0.01 | 17.1 | 91 % (145/160) |
| costfield.risk_lambda | 1.0 | 81 % (81/100) | 240.8 | 0.0 | 30.7 | 71 % (71/100) |
| costfield.geometric_check | False | 85 % (119/140) | 241.1 | 0.01 | 31.7 | 68 % (95/140) |
| costfield.geometric_check | True | 94 % (170/180) | 248.4 | 0.0 | 15.7 | 94 % (169/180) |
| costfield.dynamic_check | False | 88 % (229/260) | 244.3 | 0.01 | 24.4 | 80 % (209/260) |
| costfield.dynamic_check | True | 100 % (60/60) | 249.8 | 0.0 | 15.3 | 92 % (55/60) |
| vehicle.speed_kmh | 10 | 93 % (130/140) | 248.1 | 0.0 | 20.5 | 84 % (117/140) |
| vehicle.speed_kmh | 20 | 94 % (75/80) | 248.0 | 0.01 | 17.5 | 90 % (72/80) |
| vehicle.speed_kmh | 30 | 84 % (84/100) | 238.9 | 0.01 | 30.7 | 75 % (75/100) |
| planner.allow_reverse | False | 90 % (217/240) | 247.4 | 0.01 | 23.7 | 81 % (194/240) |
| planner.allow_reverse | True | 90 % (72/80) | 239.2 | 0.0 | 20.2 | 88 % (70/80) |
| window_m | 10 | 91 % (237/260) | 246.4 | 0.0 | 19.2 | 86 % (223/260) |
| window_m | 30 | 87 % (52/60) | 240.7 | 0.01 | 34.3 | 68 % (41/60) |


## Candidates on the random routes

| mu | costfield.risk_lambda | costfield.geometric_check | costfield.dynamic_check | vehicle.speed_kmh | planner.allow_reverse | window_m | goal rate | mean rel. length | mean risk exp. [m] | max plan p95 [ms] |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.3 | 0.0 | True | False | 10 | False | 10 | 100 % (20/20) | 1.073 | 0.0 | 32.7 |
| 0.5 | 1.0 | True | False | 10 | False | 10 | 100 % (20/20) | 1.044 | 0.0 | 31.2 |
| 0.7 | 0.0 | False | True | 20 | True | 10 | 100 % (20/20) | 1.004 | 0.0 | 75.1 |
| 0.7 | 0.5 | True | False | 10 | True | 10 | 100 % (20/20) | 1.013 | 0.0 | 47.1 |
| 0.7 | 0.5 | True | True | 10 | False | 10 | 100 % (20/20) | 1.058 | 0.0 | 52.4 |
| 0.7 | 0.5 | True | True | 20 | False | 10 | 100 % (20/20) | 1.058 | 0.0 | 42.6 |
| 0.3 | 0.5 | True | False | 20 | False | 10 | 95 % (19/20) | 1.043 | 0.0 | 54.2 |
| 0.7 | 0.5 | True | False | 30 | False | 30 | 95 % (19/20) | 1.001 | 0.0 | 153.7 |
| 0.3 | 0.5 | False | False | 10 | False | 10 | 90 % (18/20) | 1.003 | 0.0 | 178.5 |
| 0.5 | 0.5 | True | False | 30 | True | 10 | 90 % (18/20) | 1.013 | 0.0 | 107.8 |
| 0.7 | 0.0 | False | False | 30 | False | 30 | 90 % (18/20) | 1.007 | 0.03 | 836.8 |
| 0.3 | 0.5 | False | False | 20 | False | 10 | 80 % (16/20) | 1.005 | 0.05 | 1450.5 |
| 0.5 | 1.0 | False | False | 10 | False | 10 | 80 % (16/20) | 1.001 | 0.0 | 190.7 |
| 0.7 | 1.0 | False | False | 10 | False | 10 | 80 % (16/20) | 1.001 | 0.0 | 140.8 |
| 0.5 | 1.0 | False | False | 30 | False | 30 | 75 % (15/20) | 1.012 | 0.0 | 500.5 |
| 0.3 | 1.0 | True | False | 30 | True | 10 | 70 % (14/20) | 1.0 | 0.0 | 119.1 |
