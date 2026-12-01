# w3-deadlines, session recheck: latency per kind and throughput

Medians of repeats. sent = requests per second the client sent; answered = responses / requests sent; p99 and mean latency in us.

## rho = 0.80 (offered 312700 req/s)

| config | sent | answered | tight p99 | tight mean | loose p99 | loose mean |
|---|---|---|---|---|---|---|
| prio_edf | 310913 | 100.0% | 45 | 18.1 | 62 | 20.6 |
| hinted | 311063 | 100.0% | 45 | 18.1 | 62 | 20.5 |
| old:prio_edf | 310615 | 100.0% | 45 | 18.2 | 62 | 20.6 |
| old:hinted | 310568 | 100.0% | 45 | 18.2 | 62 | 20.6 |

## rho = 0.90 (offered 351700 req/s)

| config | sent | answered | tight p99 | tight mean | loose p99 | loose mean |
|---|---|---|---|---|---|---|
| prio_edf | 349595 | 100.0% | 64 | 25.0 | 156 | 36.0 |
| hinted | 349515 | 100.0% | 64 | 25.1 | 155 | 36.2 |
| old:prio_edf | 349142 | 100.0% | 64 | 24.9 | 148 | 35.5 |
| old:hinted | 349801 | 100.0% | 64 | 25.2 | 154 | 36.2 |

Over all 72 runs and loads: the client sent 98.7-99.6% of the offered rate; 100.0-100.0% of the requests sent were answered; 0 levels failed.
