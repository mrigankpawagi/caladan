# cores (w5-cores, variant burst, session v2b): latency per kind and throughput

Medians of repeats. sent = requests per second the client sent; answered = responses / requests sent; p99 and mean latency in us.

## rho = 0.80 (offered 224800 req/s)

| config | sent | answered | short p99 | short mean | long p99 | long mean |
|---|---|---|---|---|---|---|
| fifo | 222958 | 100.0% | 161 | 35.5 | 206 | 80.4 |
| prio | 222821 | 93.2% | inf | 4817.5 | inf | 5069.2 |
| hinted | 222813 | 100.0% | 74 | 26.6 | 240 | 84.1 |
| hinted+rx | 223176 | 64.4% | inf | 34148.0 | inf | 35693.2 |

Over all 72 runs and loads: the client sent 98.3-99.5% of the offered rate; 60.0-100.0% of the requests sent were answered; 0 levels failed.
