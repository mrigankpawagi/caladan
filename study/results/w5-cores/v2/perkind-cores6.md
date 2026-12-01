# cores (w5-cores, variant cores6, session v2): latency per kind and throughput

Medians of repeats. sent = requests per second the client sent; answered = responses / requests sent; p99 and mean latency in us.

## rho = 0.80 (offered 337300 req/s)

| config | sent | answered | short p99 | short mean | long p99 | long mean |
|---|---|---|---|---|---|---|
| fifo | 335414 | 100.0% | 105 | 19.4 | 151 | 64.5 |
| prio | 334589 | 100.0% | 64 | 16.6 | 171 | 66.0 |
| hinted | 335166 | 100.0% | 64 | 16.5 | 169 | 65.8 |
| hinted+rx | 334627 | 100.0% | 56 | 15.7 | 174 | 66.8 |

## rho = 0.90 (offered 379400 req/s)

| config | sent | answered | short p99 | short mean | long p99 | long mean |
|---|---|---|---|---|---|---|
| fifo | 376884 | 100.0% | 258 | 44.5 | 301 | 89.6 |
| prio | 377481 | 100.0% | 84 | 27.8 | 375 | 95.5 |
| hinted | 377165 | 100.0% | 84 | 27.8 | 384 | 96.7 |
| hinted+rx | 377229 | 100.0% | 60 | 23.7 | 426 | 103.4 |

Over all 72 runs and loads: the client sent 98.8-99.6% of the offered rate; 100.0-100.0% of the requests sent were answered; 0 levels failed.
