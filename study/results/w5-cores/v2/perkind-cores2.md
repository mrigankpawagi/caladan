# cores (w5-cores, variant cores2, session v2): latency per kind and throughput

Medians of repeats. sent = requests per second the client sent; answered = responses / requests sent; p99 and mean latency in us.

## rho = 0.80 (offered 112400 req/s)

| config | sent | answered | short p99 | short mean | long p99 | long mean |
|---|---|---|---|---|---|---|
| fifo | 111436 | 100.0% | 256 | 46.5 | 294 | 91.1 |
| prio | 111541 | 100.0% | 79 | 27.4 | 370 | 98.9 |
| hinted | 111318 | 100.0% | 79 | 27.4 | 372 | 99.4 |
| hinted+rx | 111413 | 100.0% | 58 | 22.9 | 382 | 101.8 |

## rho = 0.90 (offered 126500 req/s)

| config | sent | answered | short p99 | short mean | long p99 | long mean |
|---|---|---|---|---|---|---|
| fifo | 125261 | 100.0% | 577 | 111.5 | 623 | 156.5 |
| prio | 125336 | 100.0% | 89 | 39.4 | 909 | 196.9 |
| hinted | 125425 | 100.0% | 89 | 39.1 | 922 | 191.1 |
| hinted+rx | 125302 | 100.0% | 60 | 28.8 | 907 | 201.4 |

Over all 72 runs and loads: the client sent 98.2-99.5% of the offered rate; 100.0-100.0% of the requests sent were answered; 0 levels failed.
