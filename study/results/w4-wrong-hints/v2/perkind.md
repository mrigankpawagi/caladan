# duration-mislabeled (w4-wrong-hints, session v2): latency per kind and throughput

Medians of repeats. sent = requests per second the client sent; answered = responses / requests sent; p99 and mean latency in us.

## rho = 0.80 (offered 224800 req/s)

| config | sent | answered | short p99 | short mean | long p99 | long mean | liar p99 | liar mean |
|---|---|---|---|---|---|---|---|---|
| fifo | 223352 | 100.0% | 144 | 26.1 | 188 | 71.0 | 190 | 71.4 |
| prio | 223099 | 100.0% | 142 | 25.7 | 188 | 70.7 | 193 | 70.7 |
| prio_edf | 222598 | 100.0% | 147 | 26.2 | 193 | 71.2 | 191 | 71.1 |
| hinted | 222863 | 100.0% | 75 | 20.7 | 235 | 74.7 | 121 | 65.8 |
| hinted+rx | 223190 | 100.0% | 62 | 19.2 | 249 | 76.3 | 107 | 64.3 |
| edf | 223149 | 100.0% | 149 | 26.3 | 194 | 71.5 | 195 | 71.3 |

## rho = 0.90 (offered 253000 req/s)

| config | sent | answered | short p99 | short mean | long p99 | long mean | liar p99 | liar mean |
|---|---|---|---|---|---|---|---|---|
| fifo | 251055 | 100.0% | 347 | 60.8 | 393 | 105.8 | 391 | 106.3 |
| prio | 251602 | 100.0% | 367 | 64.2 | 414 | 109.6 | 416 | 109.3 |
| prio_edf | 251355 | 100.0% | 366 | 64.0 | 411 | 109.2 | 418 | 109.0 |
| hinted | 250949 | 100.0% | 95 | 33.2 | 526 | 119.3 | 141 | 78.3 |
| hinted+rx | 250946 | 100.0% | 80 | 27.3 | 567 | 128.9 | 125 | 72.5 |
| edf | 251117 | 100.0% | 364 | 62.8 | 416 | 108.5 | 417 | 108.6 |

Over all 108 runs and loads: the client sent 98.6-99.6% of the offered rate; 100.0-100.0% of the requests sent were answered; 0 levels failed.
