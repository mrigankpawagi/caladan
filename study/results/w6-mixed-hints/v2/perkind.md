# mixed (w6-mixed-hints, session v2): latency per kind and throughput

Medians of repeats. sent = requests per second the client sent; answered = responses / requests sent; p99 and mean latency in us.

## rho = 0.80 (offered 224800 req/s)

| config | sent | answered | tight p99 | tight mean | loose p99 | loose mean | bulk p99 | bulk mean |
|---|---|---|---|---|---|---|---|---|
| fifo | 223332 | 100.0% | 145 | 26.2 | 143 | 26.1 | 190 | 71.2 |
| fifo+rx | 223306 | 100.0% | 151 | 26.7 | 150 | 26.6 | 196 | 71.7 |
| prio | 223271 | 100.0% | 71 | 20.2 | 71 | 20.3 | 224 | 73.7 |
| prio+rx | 223065 | 100.0% | 58 | 18.7 | 58 | 18.7 | 231 | 75.3 |
| prio_edf | 223076 | 100.0% | 69 | 18.8 | 75 | 21.0 | 227 | 74.2 |
| prio_edf+rx | 223294 | 100.0% | 57 | 16.9 | 62 | 19.4 | 235 | 75.7 |
| hinted | 223200 | 100.0% | 68 | 18.8 | 75 | 20.9 | 221 | 73.6 |
| hinted+rx | 223150 | 100.0% | 57 | 16.8 | 62 | 19.3 | 232 | 75.1 |
| edf | 223045 | 100.0% | 134 | 24.4 | 263 | 33.8 | 180 | 69.5 |
| edf+rx | 222905 | 100.0% | 139 | 24.3 | 284 | 37.5 | 184 | 69.5 |

## rho = 0.90 (offered 253000 req/s)

| config | sent | answered | tight p99 | tight mean | loose p99 | loose mean | bulk p99 | bulk mean |
|---|---|---|---|---|---|---|---|---|
| fifo | 250787 | 100.0% | 345 | 62.6 | 347 | 62.4 | 391 | 107.5 |
| fifo+rx | 251152 | 100.0% | 391 | 68.3 | 394 | 68.5 | 437 | 113.6 |
| prio | 250740 | 100.0% | 85 | 32.4 | 85 | 32.4 | 505 | 119.8 |
| prio+rx | 251218 | 100.0% | 60 | 26.1 | 60 | 26.2 | 561 | 129.5 |
| prio_edf | 250871 | 100.0% | 82 | 28.7 | 91 | 33.6 | 508 | 120.3 |
| prio_edf+rx | 251143 | 100.0% | 58 | 22.3 | 68 | 27.5 | 553 | 128.3 |
| hinted | 251184 | 100.0% | 82 | 28.6 | 91 | 33.4 | 491 | 117.8 |
| hinted+rx | 251119 | 100.0% | 58 | 22.3 | 68 | 27.3 | 519 | 124.5 |
| edf | 250764 | 100.0% | 333 | 56.4 | 539 | 97.6 | 383 | 101.3 |
| edf+rx | 251022 | 100.0% | 344 | 56.1 | 551 | 109.4 | 392 | 101.2 |

Over all 180 runs and loads: the client sent 98.5-99.7% of the offered rate; 100.0-100.0% of the requests sent were answered; 0 levels failed.
