# Sweep final_e1_tilt_rand (fixed mode)

Written 2026-11-30 08:16. Runs done: 120 of 120, 3 workers, 3.39 h.

## Outcomes

| route | runs | goal | limit | no_progress | stuck |
|---|---|---|---|---|---|
| rand1 | 6 | 6 | 0 | 0 | 0 |
| rand10 | 6 | 0 | 0 | 0 | 6 |
| rand11 | 6 | 6 | 0 | 0 | 0 |
| rand12 | 6 | 0 | 6 | 0 | 0 |
| rand13 | 6 | 6 | 0 | 0 | 0 |
| rand14 | 6 | 6 | 0 | 0 | 0 |
| rand15 | 6 | 0 | 6 | 0 | 0 |
| rand16 | 6 | 0 | 6 | 0 | 0 |
| rand17 | 6 | 0 | 6 | 0 | 0 |
| rand18 | 6 | 6 | 0 | 0 | 0 |
| rand19 | 6 | 5 | 1 | 0 | 0 |
| rand2 | 6 | 0 | 6 | 0 | 0 |
| rand20 | 6 | 6 | 0 | 0 | 0 |
| rand3 | 6 | 6 | 0 | 0 | 0 |
| rand4 | 6 | 0 | 6 | 0 | 0 |
| rand5 | 6 | 3 | 3 | 0 | 0 |
| rand6 | 6 | 0 | 6 | 0 | 0 |
| rand7 | 6 | 0 | 6 | 0 | 0 |
| rand8 | 6 | 4 | 2 | 0 | 0 |
| rand9 | 6 | 0 | 1 | 5 | 0 |
| all | 120 | 54 | 55 | 5 | 6 |


## Goal rate per parameter value

| parameter | value | goal rate | mean length (goal) [m] | mean risk exposure (goal) [m] | mean tilt exposure (goal) [m] | median plan p95 [ms] | plan p95 <= 50 ms |
|---|---|---|---|---|---|---|---|
| mu | 0.5 | 43 % (26/60) | 322.4 | 0.0 | 0.18 | 3299.4 | 0 % (0/60) |
| mu | 0.7 | 47 % (28/60) | 310.8 | 0.0 | 0.04 | 953.7 | 2 % (1/60) |
| tilt.risk_lambda | 0.0 | 42 % (17/40) | 317.9 | 0.0 | 0.0 | 3908.8 | 0 % (0/40) |
| tilt.risk_lambda | 0.5 | 45 % (18/40) | 318.8 | 0.0 | 0.12 | 3111.2 | 0 % (0/40) |
| tilt.risk_lambda | 1.0 | 48 % (19/40) | 312.7 | 0.0 | 0.18 | 934.0 | 2 % (1/40) |


## Frontier candidates (per route and mu)

Not dominated on path length, risk exposure, tilt exposure, planning time p95 by another run that reaches the goal on the same route at the same mu.


### rand1, mu 0.5: 3 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | 430.35 | 1.0 | 0.0 | 0.04 | 1.441 | 760.0 | 154.93 | 2.099 | 0.0 | 0.0 | 0.0 | 0 | 2413 |
| 1.0 | 431.55 | 1.003 | 0.0 | 0.11 | 1.393 | 526.4 | 155.36 | 2.079 | 0.0 | 0.0 | 0.0 | 0 | 1296 |
| 0.5 | 434.38 | 1.009 | 0.0 | 0.0 | 1.487 | 841.5 | 156.38 | 2.89 | 0.0 | 0.0 | 0.0 | 0 | 1710 |


### rand1, mu 0.7: 2 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 420.61 | 1.0 | 0.0 | 0.0 | 1.688 | 611.1 | 151.42 | 2.645 | 0.0 | 0.0 | 0.0 | 0 | 1392 |
| 0.0 | 427.9 | 1.017 | 0.0 | 0.0 | 1.655 | 589.4 | 154.04 | 2.222 | 0.0 | 0.0 | 0.0 | 0 | 1858 |


### rand10, mu 0.5: 0 candidates; 0 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### rand10, mu 0.7: 0 candidates; 0 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### rand11, mu 0.5: 2 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 364.16 | 1.0 | 0.0 | 0.0 | 1.505 | 73.1 | 131.1 | 1.924 | 0.0 | 0.0 | 0.0 | 0 | 53 |
| 1.0 | 364.82 | 1.002 | 0.0 | 0.0 | 1.506 | 71.5 | 131.34 | 1.924 | 0.0 | 0.0 | 0.0 | 0 | 19 |


### rand11, mu 0.7: 2 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 363.14 | 1.0 | 0.0 | 0.03 | 1.463 | 66.8 | 130.73 | 1.924 | 0.0 | 0.0 | 0.0 | 0 | 12 |
| 0.0 | 364.24 | 1.003 | 0.0 | 0.0 | 1.525 | 70.9 | 131.13 | 1.924 | 0.0 | 0.0 | 0.0 | 0 | 21 |


### rand12, mu 0.5: 0 candidates; 0 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### rand12, mu 0.7: 0 candidates; 0 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### rand13, mu 0.5: 2 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 404.59 | 1.0 | 0.0 | 0.33 | 1.272 | 341.5 | 145.65 | 1.953 | 0.0 | 0.0 | 0.0 | 0 | 218 |
| 0.0 | 405.14 | 1.001 | 0.02 | 0.0 | 1.496 | 339.2 | 145.85 | 1.383 | 0.0 | 0.0 | 0.0 | 0 | 192 |


### rand13, mu 0.7: 2 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 381.24 | 1.0 | 0.0 | 0.11 | 1.429 | 201.5 | 137.24 | 1.953 | 0.0 | 0.0 | 0.0 | 0 | 106 |
| 0.0 | 403.8 | 1.059 | 0.0 | 0.0 | 1.965 | 333.2 | 145.37 | 1.953 | 0.0 | 0.0 | 0.0 | 0 | 247 |


### rand14, mu 0.5: 2 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 269.22 | 1.0 | 0.0 | 0.18 | 1.372 | 124.4 | 96.92 | 2.829 | 0.0 | 0.0 | 1.7 | 2 | 451 |
| 0.0 | 271.56 | 1.009 | 0.0 | 0.0 | 1.552 | 120.6 | 97.76 | 2.692 | 0.0 | 0.0 | 2.14 | 2 | 483 |


### rand14, mu 0.7: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 266.79 | 1.0 | 0.0 | 0.0 | 1.506 | 95.9 | 96.05 | 2.218 | 0.0 | 0.0 | 0.0 | 0 | 450 |


### rand15, mu 0.5: 0 candidates; 0 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### rand15, mu 0.7: 0 candidates; 0 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### rand16, mu 0.5: 0 candidates; 0 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### rand16, mu 0.7: 0 candidates; 0 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### rand17, mu 0.5: 0 candidates; 0 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### rand17, mu 0.7: 0 candidates; 0 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### rand18, mu 0.5: 2 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 384.02 | 1.0 | 0.0 | 0.44 | 1.264 | 173.3 | 138.25 | 2.187 | 0.0 | 0.0 | 0.0 | 0 | 95 |
| 0.0 | 384.45 | 1.001 | 0.0 | 0.0 | 1.518 | 187.2 | 138.4 | 1.822 | 0.0 | 0.0 | 0.0 | 0 | 89 |


### rand18, mu 0.7: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 383.49 | 1.0 | 0.0 | 0.0 | 1.651 | 154.1 | 138.06 | 1.869 | 0.0 | 0.0 | 0.0 | 0 | 92 |


### rand19, mu 0.5: 1 candidates; 2 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 359.99 | 1.0 | 0.0 | 0.19 | 1.387 | 469.1 | 129.6 | 2.067 | 0.0 | 0.0 | 0.0 | 0 | 181 |


### rand19, mu 0.7: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | 356.31 | 1.0 | 0.0 | 0.0 | 1.654 | 375.0 | 128.27 | 1.981 | 0.0 | 0.0 | 2.75 | 2 | 152 |


### rand2, mu 0.5: 0 candidates; 0 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### rand2, mu 0.7: 0 candidates; 0 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### rand20, mu 0.5: 3 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 207.77 | 1.0 | 0.0 | 0.07 | 1.466 | 486.9 | 74.8 | 2.294 | 0.0 | 0.0 | 0.0 | 0 | 419 |
| 0.5 | 210.05 | 1.011 | 0.0 | 0.0 | 1.515 | 466.8 | 75.62 | 1.943 | 0.0 | 0.0 | 0.0 | 0 | 302 |
| 0.0 | 211.43 | 1.018 | 0.0 | 0.0 | 1.507 | 419.8 | 76.11 | 2.294 | 0.0 | 0.0 | 0.0 | 0 | 408 |


### rand20, mu 0.7: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | 193.26 | 1.0 | 0.0 | 0.0 | 1.535 | 155.5 | 69.57 | 1.979 | 0.0 | 0.0 | 0.0 | 0 | 220 |


### rand3, mu 0.5: 2 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 224.14 | 1.0 | 0.0 | 0.02 | 1.467 | 104.8 | 80.69 | 2.402 | 0.0 | 0.0 | 2.12 | 1 | 8 |
| 0.0 | 225.13 | 1.004 | 0.0 | 0.0 | 1.54 | 166.1 | 81.05 | 2.402 | 0.0 | 0.0 | 2.12 | 1 | 20 |


### rand3, mu 0.7: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 222.78 | 1.0 | 0.0 | 0.0 | 1.637 | 42.3 | 80.2 | 2.402 | 0.0 | 0.0 | 2.12 | 1 | 6 |


### rand4, mu 0.5: 0 candidates; 0 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### rand4, mu 0.7: 0 candidates; 0 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### rand5, mu 0.5: 2 candidates; 2 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 291.61 | 1.0 | 0.0 | 0.53 | 1.27 | 383.0 | 104.98 | 1.781 | 0.0 | 0.0 | 0.0 | 0 | 627 |
| 1.0 | 292.87 | 1.004 | 0.0 | 0.24 | 1.422 | 678.0 | 105.43 | 1.892 | 0.0 | 0.0 | 0.0 | 0 | 1072 |


### rand5, mu 0.7: 1 candidates; 1 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | 283.91 | 1.0 | 0.0 | 0.0 | 1.604 | 225.5 | 102.21 | 2.076 | 0.0 | 0.0 | 0.0 | 0 | 601 |


### rand6, mu 0.5: 0 candidates; 0 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### rand6, mu 0.7: 0 candidates; 0 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### rand7, mu 0.5: 0 candidates; 0 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### rand7, mu 0.7: 0 candidates; 0 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### rand8, mu 0.5: 1 candidates; 1 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 206.27 | 1.0 | 0.0 | 1.27 | 1.168 | 338.5 | 74.26 | 1.977 | 0.0 | 0.0 | 0.0 | 0 | 136 |


### rand8, mu 0.7: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 205.1 | 1.0 | 0.0 | 0.0 | 1.56 | 224.4 | 73.84 | 1.977 | 0.0 | 0.0 | 0.0 | 0 | 106 |


### rand9, mu 0.5: 0 candidates; 0 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### rand9, mu 0.7: 0 candidates; 0 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


6 distinct candidates in frontier.json.
