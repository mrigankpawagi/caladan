# cores (w5-cores, variant cores4, session v2): latency per kind and throughput

Medians of repeats. sent = requests per second the client sent; answered = responses / requests sent; p99 and mean latency in us.

## rho = 0.80 (offered 224800 req/s)

| config | sent | answered | short p99 | short mean | long p99 | long mean |
|---|---|---|---|---|---|---|
| fifo | 222697 | 100.0% | 142 | 25.6 | 188 | 70.6 |
| prio | 223055 | 100.0% | 70 | 19.8 | 222 | 73.1 |
| hinted | 223291 | 100.0% | 70 | 19.9 | 221 | 73.6 |
| hinted+rx | 223533 | 100.0% | 57 | 18.2 | 226 | 74.8 |

## rho = 0.90 (offered 253000 req/s)

| config | sent | answered | short p99 | short mean | long p99 | long mean |
|---|---|---|---|---|---|---|
| fifo | 251369 | 100.0% | 360 | 61.7 | 408 | 107.1 |
| prio | 251067 | 100.0% | 84 | 31.3 | 466 | 115.4 |
| hinted | 251100 | 100.0% | 84 | 31.6 | 501 | 117.8 |
| hinted+rx | 251040 | 100.0% | 59 | 25.4 | 537 | 124.9 |

Over all 72 runs and loads: the client sent 98.8-99.6% of the offered rate; 100.0-100.0% of the requests sent were answered; 0 levels failed.
