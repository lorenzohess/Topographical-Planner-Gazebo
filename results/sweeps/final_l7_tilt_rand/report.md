# Sweep final_l7_tilt_rand (fixed mode)

Written 2026-11-30 04:53. Runs done: 180 of 180, 3 workers, 3.94 h.

## Outcomes

| route | runs | goal | no_progress |
|---|---|---|---|
| rand1 | 9 | 8 | 1 |
| rand10 | 9 | 9 | 0 |
| rand11 | 9 | 9 | 0 |
| rand12 | 9 | 9 | 0 |
| rand13 | 9 | 9 | 0 |
| rand14 | 9 | 9 | 0 |
| rand15 | 9 | 9 | 0 |
| rand16 | 9 | 9 | 0 |
| rand17 | 9 | 9 | 0 |
| rand18 | 9 | 9 | 0 |
| rand19 | 9 | 9 | 0 |
| rand2 | 9 | 9 | 0 |
| rand20 | 9 | 9 | 0 |
| rand3 | 9 | 7 | 2 |
| rand4 | 9 | 9 | 0 |
| rand5 | 9 | 9 | 0 |
| rand6 | 9 | 9 | 0 |
| rand7 | 9 | 9 | 0 |
| rand8 | 9 | 9 | 0 |
| rand9 | 9 | 9 | 0 |
| all | 180 | 177 | 3 |


## Goal rate per parameter value

| parameter | value | goal rate | mean length (goal) [m] | mean risk exposure (goal) [m] | mean tilt exposure (goal) [m] | median plan p95 [ms] | plan p95 <= 50 ms |
|---|---|---|---|---|---|---|---|
| mu | 0.3 | 95 % (57/60) | 239.9 | 0.0 | 0.36 | 77.7 | 17 % (10/60) |
| mu | 0.5 | 100 % (60/60) | 238.4 | 0.0 | 0.0 | 67.5 | 13 % (8/60) |
| mu | 0.7 | 100 % (60/60) | 238.4 | 0.0 | 0.0 | 61.7 | 27 % (16/60) |
| tilt.risk_lambda | 0.0 | 97 % (58/60) | 238.2 | 0.0 | 0.0 | 68.0 | 18 % (11/60) |
| tilt.risk_lambda | 0.5 | 100 % (60/60) | 241.4 | 0.0 | 0.15 | 67.5 | 18 % (11/60) |
| tilt.risk_lambda | 1.0 | 98 % (59/60) | 237.1 | 0.0 | 0.19 | 69.8 | 20 % (12/60) |


## Frontier candidates (per route and mu)

Not dominated on path length, risk exposure, tilt exposure, planning time p95 by another run that reaches the goal on the same route at the same mu.


### rand1, mu 0.3: 2 candidates; 2 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 266.17 | 1.0 | 0.0 | 3.97 | 1.221 | 89.7 | 95.82 | 3.362 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.5 | 316.21 | 1.188 | 0.0 | 2.95 | 1.261 | 114.3 | 113.83 | 2.629 | 0.0 | 0.0 | 9.08 | 8 | 16 |


### rand1, mu 0.5: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 265.59 | 1.0 | 0.0 | 0.0 | 2.034 | 53.9 | 95.61 | 2.533 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### rand1, mu 0.7: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 265.59 | 1.0 | 0.0 | 0.0 | 2.848 | 41.3 | 95.61 | 2.533 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### rand10, mu 0.3: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | 210.23 | 1.0 | 0.0 | 0.02 | 1.478 | 68.3 | 75.68 | 1.768 | 0.0 | 0.0 | 0.0 | 0 | 1 |


### rand10, mu 0.5: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 209.98 | 1.0 | 0.0 | 0.0 | 2.258 | 73.9 | 75.59 | 1.811 | 0.0 | 0.0 | 0.0 | 0 | 1 |


### rand10, mu 0.7: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | 209.98 | 1.0 | 0.0 | 0.0 | 3.161 | 52.1 | 75.59 | 1.811 | 0.0 | 0.0 | 0.0 | 0 | 1 |


### rand11, mu 0.3: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 171.96 | 1.0 | 0.0 | 0.0 | 2.073 | 209.1 | 61.91 | 2.704 | 0.0 | 0.0 | 0.0 | 0 | 14 |


### rand11, mu 0.5: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | 171.96 | 1.0 | 0.0 | 0.0 | 3.454 | 191.7 | 61.91 | 2.704 | 0.0 | 0.0 | 0.0 | 0 | 14 |


### rand11, mu 0.7: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 171.96 | 1.0 | 0.0 | 0.0 | 4.836 | 201.2 | 61.91 | 2.704 | 0.0 | 0.0 | 0.0 | 0 | 14 |


### rand12, mu 0.3: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | 186.62 | 1.0 | 0.02 | 0.0 | 2.412 | 50.4 | 67.18 | 1.422 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### rand12, mu 0.5: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 186.62 | 1.0 | 0.02 | 0.0 | 4.02 | 56.2 | 67.18 | 1.422 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### rand12, mu 0.7: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 186.62 | 1.0 | 0.02 | 0.0 | 5.628 | 58.4 | 67.18 | 1.422 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### rand13, mu 0.3: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 186.05 | 1.0 | 0.0 | 0.0 | 2.244 | 56.1 | 66.98 | 2.047 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### rand13, mu 0.5: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 186.05 | 1.0 | 0.0 | 0.0 | 3.739 | 46.4 | 66.98 | 2.047 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### rand13, mu 0.7: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 186.05 | 1.0 | 0.0 | 0.0 | 5.235 | 48.2 | 66.98 | 2.047 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### rand14, mu 0.3: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 216.75 | 1.0 | 0.0 | 0.0 | 1.995 | 110.5 | 78.03 | 2.354 | 0.0 | 0.0 | 0.0 | 0 | 82 |


### rand14, mu 0.5: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 216.75 | 1.0 | 0.0 | 0.0 | 3.325 | 89.3 | 78.03 | 2.354 | 0.0 | 0.0 | 0.0 | 0 | 82 |


### rand14, mu 0.7: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | 216.75 | 1.0 | 0.0 | 0.0 | 4.655 | 108.0 | 78.03 | 2.354 | 0.0 | 0.0 | 0.0 | 0 | 82 |


### rand15, mu 0.3: 3 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 191.19 | 1.0 | 0.0 | 3.56 | 1.301 | 140.7 | 68.83 | 2.144 | 0.0 | 0.0 | 0.0 | 0 | 3 |
| 0.5 | 212.11 | 1.109 | 0.0 | 0.35 | 1.382 | 188.8 | 76.36 | 2.513 | 0.0 | 0.0 | 0.0 | 0 | 3 |
| 0.0 | 232.51 | 1.216 | 0.0 | 0.0 | 1.54 | 120.2 | 83.7 | 2.762 | 0.0 | 0.0 | 2.11 | 2 | 40 |


### rand15, mu 0.5: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 184.44 | 1.0 | 0.0 | 0.0 | 1.911 | 51.8 | 66.4 | 2.513 | 0.0 | 0.0 | 0.0 | 0 | 1 |


### rand15, mu 0.7: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 184.44 | 1.0 | 0.0 | 0.0 | 2.675 | 61.2 | 66.4 | 2.513 | 0.0 | 0.0 | 0.0 | 0 | 1 |


### rand16, mu 0.3: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | 308.84 | 1.0 | 0.0 | 0.0 | 1.568 | 68.0 | 111.18 | 2.048 | 0.0 | 0.0 | 0.0 | 0 | 4 |


### rand16, mu 0.5: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 308.24 | 1.0 | 0.0 | 0.0 | 2.614 | 56.0 | 110.97 | 2.048 | 0.0 | 0.0 | 0.0 | 0 | 2 |


### rand16, mu 0.7: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 308.24 | 1.0 | 0.0 | 0.0 | 3.659 | 54.2 | 110.97 | 2.048 | 0.0 | 0.0 | 0.0 | 0 | 2 |


### rand17, mu 0.3: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 176.57 | 1.0 | 0.0 | 0.0 | 2.413 | 46.4 | 63.56 | 1.743 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### rand17, mu 0.5: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 176.57 | 1.0 | 0.0 | 0.0 | 4.021 | 47.1 | 63.56 | 1.743 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### rand17, mu 0.7: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | 176.57 | 1.0 | 0.0 | 0.0 | 5.63 | 47.9 | 63.56 | 1.743 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### rand18, mu 0.3: 2 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 177.12 | 1.0 | 0.0 | 0.8 | 1.27 | 85.3 | 63.76 | 2.967 | 0.0 | 0.0 | 0.0 | 0 | 0 |
| 0.5 | 182.8 | 1.032 | 0.0 | 0.0 | 1.627 | 77.5 | 65.81 | 2.967 | 0.0 | 0.0 | 2.71 | 2 | 4 |


### rand18, mu 0.5: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | 176.74 | 1.0 | 0.0 | 0.0 | 2.14 | 54.3 | 63.63 | 1.762 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### rand18, mu 0.7: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 176.74 | 1.0 | 0.0 | 0.0 | 2.996 | 50.0 | 63.63 | 1.762 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### rand19, mu 0.3: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | 310.63 | 1.0 | 0.0 | 0.0 | 1.911 | 47.3 | 111.83 | 2.315 | 0.0 | 0.0 | 0.0 | 0 | 1 |


### rand19, mu 0.5: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 310.63 | 1.0 | 0.0 | 0.0 | 3.185 | 42.0 | 111.83 | 2.315 | 0.0 | 0.0 | 0.0 | 0 | 1 |


### rand19, mu 0.7: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 310.63 | 1.0 | 0.0 | 0.0 | 4.459 | 45.7 | 111.83 | 2.315 | 0.0 | 0.0 | 0.0 | 0 | 1 |


### rand2, mu 0.3: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 333.14 | 1.0 | 0.0 | 0.0 | 1.858 | 42.5 | 119.93 | 2.145 | 0.0 | 0.0 | 0.0 | 0 | 1 |


### rand2, mu 0.5: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | 333.14 | 1.0 | 0.0 | 0.0 | 3.096 | 41.0 | 119.93 | 2.145 | 0.0 | 0.0 | 0.0 | 0 | 1 |


### rand2, mu 0.7: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 333.14 | 1.0 | 0.0 | 0.0 | 4.335 | 44.6 | 119.93 | 2.145 | 0.0 | 0.0 | 0.0 | 0 | 1 |


### rand20, mu 0.3: 3 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 328.91 | 1.0 | 0.0 | 2.95 | 1.167 | 95.0 | 118.41 | 2.168 | 0.0 | 0.0 | 0.97 | 2 | 12 |
| 0.5 | 354.38 | 1.077 | 0.0 | 0.67 | 1.376 | 121.6 | 127.58 | 2.651 | 0.0 | 0.0 | 0.0 | 0 | 105 |
| 0.0 | 373.87 | 1.137 | 0.0 | 0.0 | 1.516 | 190.2 | 134.59 | 2.562 | 0.0 | 0.0 | 2.11 | 2 | 465 |


### rand20, mu 0.5: 2 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 322.56 | 1.0 | 0.0 | 0.0 | 1.841 | 103.7 | 116.12 | 2.708 | 0.0 | 0.0 | 0.0 | 0 | 4 |
| 0.5 | 322.59 | 1.0 | 0.0 | 0.0 | 1.841 | 75.6 | 116.13 | 2.708 | 0.0 | 0.0 | 0.0 | 0 | 4 |


### rand20, mu 0.7: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | 322.59 | 1.0 | 0.0 | 0.0 | 2.578 | 65.7 | 116.13 | 2.708 | 0.0 | 0.0 | 0.0 | 0 | 4 |


### rand3, mu 0.3: 1 candidates; 1 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 391.01 | 1.0 | 0.0 | 5.07 | 1.258 | 857.3 | 140.76 | 2.02 | 0.0 | 0.0 | 13.96 | 10 | 17 |


### rand3, mu 0.5: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | 331.9 | 1.0 | 0.0 | 0.0 | 1.676 | 46.6 | 119.48 | 2.084 | 0.0 | 0.0 | 0.0 | 0 | 2 |


### rand3, mu 0.7: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | 331.9 | 1.0 | 0.0 | 0.0 | 2.346 | 45.5 | 119.48 | 2.084 | 0.0 | 0.0 | 0.0 | 0 | 2 |


### rand4, mu 0.3: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 338.14 | 1.0 | 0.0 | 0.0 | 1.957 | 72.1 | 121.73 | 1.993 | 0.0 | 0.0 | 2.13 | 2 | 11 |


### rand4, mu 0.5: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 338.14 | 1.0 | 0.0 | 0.0 | 3.262 | 73.2 | 121.73 | 1.993 | 0.0 | 0.0 | 2.13 | 2 | 11 |


### rand4, mu 0.7: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 338.14 | 1.0 | 0.0 | 0.0 | 4.566 | 49.3 | 121.73 | 1.993 | 0.0 | 0.0 | 2.13 | 2 | 11 |


### rand5, mu 0.3: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 228.6 | 1.0 | 0.0 | 0.0 | 2.4 | 51.1 | 82.3 | 2.188 | 0.0 | 0.0 | 0.0 | 0 | 1 |


### rand5, mu 0.5: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | 228.6 | 1.0 | 0.0 | 0.0 | 3.999 | 56.5 | 82.3 | 2.188 | 0.0 | 0.0 | 0.0 | 0 | 1 |


### rand5, mu 0.7: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 228.6 | 1.0 | 0.0 | 0.0 | 5.599 | 50.1 | 82.3 | 2.188 | 0.0 | 0.0 | 0.0 | 0 | 1 |


### rand6, mu 0.3: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 264.18 | 1.0 | 0.0 | 0.0 | 1.976 | 103.3 | 95.1 | 2.052 | 0.0 | 0.0 | 0.0 | 0 | 55 |


### rand6, mu 0.5: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 264.18 | 1.0 | 0.0 | 0.0 | 3.293 | 81.9 | 95.1 | 2.052 | 0.0 | 0.0 | 0.0 | 0 | 55 |


### rand6, mu 0.7: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 264.18 | 1.0 | 0.0 | 0.0 | 4.611 | 90.8 | 95.1 | 2.052 | 0.0 | 0.0 | 0.0 | 0 | 55 |


### rand7, mu 0.3: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 178.11 | 1.0 | 0.0 | 0.0 | 1.879 | 43.6 | 64.12 | 3.15 | 0.0 | 0.0 | 0.0 | 0 | 1 |


### rand7, mu 0.5: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 178.11 | 1.0 | 0.0 | 0.0 | 3.131 | 44.6 | 64.12 | 3.15 | 0.0 | 0.0 | 0.0 | 0 | 1 |


### rand7, mu 0.7: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | 178.11 | 1.0 | 0.0 | 0.0 | 4.384 | 47.9 | 64.12 | 3.15 | 0.0 | 0.0 | 0.0 | 0 | 1 |


### rand8, mu 0.3: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 151.99 | 1.0 | 0.0 | 0.0 | 1.617 | 44.0 | 54.72 | 2.497 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### rand8, mu 0.5: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 151.99 | 1.0 | 0.0 | 0.0 | 2.694 | 48.7 | 54.72 | 2.497 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### rand8, mu 0.7: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 151.99 | 1.0 | 0.0 | 0.0 | 3.772 | 47.7 | 54.72 | 2.497 | 0.0 | 0.0 | 0.0 | 0 | 0 |


### rand9, mu 0.3: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 226.31 | 1.0 | 0.0 | 0.0 | 1.863 | 59.8 | 81.47 | 2.59 | 0.0 | 0.0 | 0.0 | 0 | 2 |


### rand9, mu 0.5: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 226.32 | 1.0 | 0.0 | 0.0 | 1.91 | 59.0 | 81.48 | 2.59 | 0.0 | 0.0 | 0.0 | 0 | 2 |


### rand9, mu 0.7: 1 candidates; 3 of 3 runs reach the goal

| tilt.risk_lambda | length [m] | rel. length | risk exp. [m] | tilt exp. [m] | min tilt m | plan p95 [ms] | time to goal [s] | min ρ | ρ<1 [m] | slide/roll [m] | reverse [m] | gear ch. | dead-end rej. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 226.32 | 1.0 | 0.0 | 0.0 | 2.674 | 59.1 | 81.48 | 2.59 | 0.0 | 0.0 | 0.0 | 0 | 2 |


9 distinct candidates in frontier.json.
