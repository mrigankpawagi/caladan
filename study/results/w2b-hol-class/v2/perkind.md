# class (w2b-hol-class, session v2): latency per kind and throughput

Medians of repeats. sent = requests per second the client sent; answered = responses / requests sent; p99 and mean latency in us.

## rho = 0.80 (offered 224800 req/s)

| config | sent | answered | short p99 | short mean | long p99 | long mean |
|---|---|---|---|---|---|---|
| fifo | 223306 | 100.0% | 147 | 26.2 | 194 | 71.2 |
| fifo+rx | 223035 | 100.0% | 150 | 26.9 | 197 | 72.0 |
| prio | 223060 | 100.0% | 70 | 20.1 | 216 | 73.1 |
| prio+rx | 223005 | 100.0% | 58 | 18.6 | 224 | 75.0 |
| prio_edf | 222935 | 100.0% | 71 | 20.2 | 224 | 73.6 |
| prio_edf+rx | 223139 | 100.0% | 58 | 18.7 | 230 | 75.0 |
| hinted | 223524 | 100.0% | 71 | 20.2 | 229 | 74.2 |
| hinted+rx | 223325 | 100.0% | 58 | 18.7 | 230 | 75.2 |
| edf | 222723 | 100.0% | 146 | 26.1 | 193 | 71.1 |
| edf+rx | 223059 | 100.0% | 149 | 26.7 | 195 | 71.9 |

## rho = 0.90 (offered 253000 req/s)

| config | sent | answered | short p99 | short mean | long p99 | long mean |
|---|---|---|---|---|---|---|
| fifo | 251139 | 100.0% | 349 | 61.6 | 396 | 107.0 |
| fifo+rx | 250941 | 100.0% | 366 | 65.3 | 413 | 110.5 |
| prio | 250817 | 100.0% | 84 | 31.8 | 502 | 117.6 |
| prio+rx | 251416 | 100.0% | 60 | 26.1 | 559 | 129.3 |
| prio_edf | 251088 | 100.0% | 85 | 32.4 | 551 | 122.2 |
| prio_edf+rx | 251045 | 100.0% | 60 | 26.0 | 525 | 122.9 |
| hinted | 251041 | 100.0% | 84 | 31.8 | 501 | 117.8 |
| hinted+rx | 250855 | 100.0% | 60 | 25.8 | 521 | 121.7 |
| edf | 251025 | 100.0% | 337 | 60.3 | 385 | 105.3 |
| edf+rx | 251046 | 100.0% | 385 | 68.0 | 427 | 113.1 |

Over all 180 runs and loads: the client sent 98.6-99.6% of the offered rate; 100.0-100.0% of the requests sent were answered; 0 levels failed.
