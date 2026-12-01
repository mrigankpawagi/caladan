# deadlines (w3-deadlines, session v2): latency per kind and throughput

Medians of repeats. sent = requests per second the client sent; answered = responses / requests sent; p99 and mean latency in us.

## rho = 0.80 (offered 312700 req/s)

| config | sent | answered | tight p99 | tight mean | loose p99 | loose mean |
|---|---|---|---|---|---|---|
| fifo | 310750 | 100.0% | 58 | 20.0 | 57 | 20.0 |
| fifo+rx | 310095 | 100.0% | 59 | 20.3 | 59 | 20.3 |
| prio | 310926 | 100.0% | 57 | 20.0 | 57 | 20.0 |
| prio+rx | 310714 | 100.0% | 59 | 20.3 | 59 | 20.3 |
| prio_edf | 310578 | 100.0% | 46 | 18.2 | 62 | 20.6 |
| prio_edf+rx | 310444 | 100.0% | 30 | 16.7 | 70 | 21.2 |
| hinted | 310797 | 100.0% | 45 | 18.1 | 61 | 20.5 |
| hinted+rx | 311052 | 100.0% | 30 | 16.8 | 69 | 21.3 |
| edf | 310871 | 100.0% | 45 | 18.1 | 62 | 20.5 |
| edf+rx | 310664 | 100.0% | 30 | 16.8 | 69 | 21.2 |

## rho = 0.90 (offered 351700 req/s)

| config | sent | answered | tight p99 | tight mean | loose p99 | loose mean |
|---|---|---|---|---|---|---|
| fifo | 349697 | 100.0% | 130 | 33.5 | 130 | 33.5 |
| fifo+rx | 349317 | 100.0% | 144 | 35.6 | 143 | 35.5 |
| prio | 349498 | 100.0% | 133 | 33.5 | 132 | 33.5 |
| prio+rx | 349876 | 100.0% | 148 | 36.1 | 148 | 36.0 |
| prio_edf | 348916 | 100.0% | 64 | 25.0 | 155 | 36.0 |
| prio_edf+rx | 349286 | 100.0% | 33 | 18.5 | 181 | 40.4 |
| hinted | 349502 | 100.0% | 64 | 24.9 | 147 | 35.5 |
| hinted+rx | 349324 | 100.0% | 33 | 18.6 | 190 | 41.8 |
| edf | 349669 | 100.0% | 64 | 25.0 | 148 | 35.5 |
| edf+rx | 349111 | 100.0% | 33 | 18.5 | 183 | 40.7 |

Over all 180 runs and loads: the client sent 98.7-99.6% of the offered rate; 100.0-100.0% of the requests sent were answered; 0 levels failed.
