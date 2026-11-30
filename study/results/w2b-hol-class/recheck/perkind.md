# w2b-hol-class, session recheck: latency per kind and throughput

Medians of repeats. sent = requests per second the client sent; answered = responses / requests sent; p99 and mean latency in us.

## rho = 0.80 (offered 224800 req/s)

| config | sent | answered | short p99 | short mean | long p99 | long mean |
|---|---|---|---|---|---|---|
| fifo | 222853 | 100.0% | 144 | 25.7 | 191 | 70.8 |
| prio | 223076 | 100.0% | 70 | 20.2 | 221 | 73.6 |
| hinted | 222847 | 100.0% | 70 | 20.1 | 217 | 73.1 |
| hinted+rx | 223054 | 100.0% | 58 | 18.6 | 233 | 75.2 |
| old:hinted | 223068 | 100.0% | 71 | 20.4 | 226 | 74.1 |
| old:fifo | 223158 | 100.0% | 146 | 26.2 | 193 | 71.3 |
| old:prio | 223117 | 100.0% | 71 | 20.3 | 221 | 73.5 |
| old:hinted+rx | 223127 | 100.0% | 58 | 18.6 | 228 | 75.3 |

## rho = 0.90 (offered 253000 req/s)

| config | sent | answered | short p99 | short mean | long p99 | long mean |
|---|---|---|---|---|---|---|
| fifo | 250980 | 100.0% | 341 | 60.8 | 385 | 105.9 |
| prio | 250888 | 100.0% | 84 | 31.6 | 468 | 114.8 |
| hinted | 251170 | 100.0% | 85 | 31.8 | 502 | 116.6 |
| hinted+rx | 251341 | 100.0% | 60 | 25.9 | 534 | 124.9 |
| old:hinted | 250718 | 100.0% | 85 | 31.9 | 494 | 117.0 |
| old:fifo | 251062 | 100.0% | 349 | 61.6 | 392 | 106.3 |
| old:prio | 251218 | 100.0% | 85 | 31.7 | 483 | 115.6 |
| old:hinted+rx | 250877 | 100.0% | 60 | 26.1 | 521 | 124.3 |

Over all 144 runs and loads: the client sent 98.7-99.6% of the offered rate; 100.0-100.0% of the requests sent were answered; 0 levels failed.
