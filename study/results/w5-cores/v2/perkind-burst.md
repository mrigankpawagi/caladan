# cores (w5-cores, variant burst, session v2): latency per kind and throughput

Medians of repeats. sent = requests per second the client sent; answered = responses / requests sent; p99 and mean latency in us.

## rho = 0.80 (offered 224800 req/s)

| config | sent | answered | short p99 | short mean | long p99 | long mean |
|---|---|---|---|---|---|---|
| fifo | 223093 | 100.0% | 167 | 35.7 | 216 | 80.9 |
| prio | 222675 | 91.1% | inf | 6538.7 | inf | 6934.5 |
| hinted | 222911 | 94.3% | inf | 5386.4 | inf | 5601.5 |
| hinted+rx | 222878 | 60.4% | inf | 48145.9 | inf | 50475.8 |

Over all 72 runs and loads: the client sent 98.6-99.5% of the offered rate; 59.9-100.0% of the requests sent were answered; 0 levels failed.
