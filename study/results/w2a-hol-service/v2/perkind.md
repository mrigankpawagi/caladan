# duration (w2a-hol-service, session v2): latency per kind and throughput

Medians of repeats. sent = requests per second the client sent; answered = responses / requests sent; p99 and mean latency in us.

## rho = 0.80 (offered 224800 req/s)

| config | sent | answered | short p99 | short mean | long p99 | long mean |
|---|---|---|---|---|---|---|
| fifo | 223231 | 100.0% | 146 | 26.1 | 193 | 71.2 |
| prio | 222988 | 100.0% | 141 | 25.7 | 188 | 70.8 |
| prio_edf | 223695 | 100.0% | 146 | 25.9 | 193 | 71.0 |
| hinted | 223287 | 100.0% | 71 | 20.3 | 221 | 73.6 |
| hinted+rx | 222975 | 100.0% | 58 | 18.5 | 230 | 75.0 |
| edf | 222926 | 100.0% | 148 | 26.4 | 192 | 71.4 |

## rho = 0.90 (offered 253000 req/s)

| config | sent | answered | short p99 | short mean | long p99 | long mean |
|---|---|---|---|---|---|---|
| fifo | 250762 | 100.0% | 348 | 61.0 | 392 | 106.0 |
| prio | 250717 | 100.0% | 359 | 61.3 | 406 | 106.6 |
| prio_edf | 250879 | 100.0% | 358 | 62.0 | 402 | 107.0 |
| hinted | 251273 | 100.0% | 85 | 32.0 | 498 | 118.2 |
| hinted+rx | 251528 | 100.0% | 60 | 26.0 | 540 | 126.0 |
| edf | 251128 | 100.0% | 347 | 62.6 | 396 | 107.6 |

Over all 108 runs and loads: the client sent 98.6-99.5% of the offered rate; 100.0-100.0% of the requests sent were answered; 0 levels failed.
