# w2b-hol-class, session recheck

Class only: short requests HIGH, long NORMAL

Scored kinds: short (SLO short 100 us). Price: long. 3 repeats; configurations in ladder order.

## SLO-load

Highest rho at which every scored kind's p99 <= its SLO, per repeat (>= means it never crossed within the grid). Compared by the paired rule; when the SLO-load cannot decide because of the grid top, by the worst scored p99/SLO at rho 0.90.

| config | SLO-load (median) | per repeat | worst p99/SLO at top | vs fifo | vs the rung below |
|---|---|---|---|---|---|
| fifo | 0.72 | 0.72, 0.72, 0.73 | 3.41 |  |  |
| prio | >=0.90 | >=0.90, >=0.90, >=0.90 | 0.84 | better on SLO-load (1.24, 1.24, 1.24) | better on SLO-load (1.24, 1.24, 1.24) |
| hinted | >=0.90 | >=0.90, >=0.90, >=0.90 | 0.85 | better on SLO-load (1.24, 1.24, 1.24) |  |
| hinted+rx | >=0.90 | >=0.90, >=0.90, >=0.90 | 0.60 | better on SLO-load (1.24, 1.24, 1.24) | better on p99/SLO at top load (0.71, 0.71, 0.71) |
| old:hinted | >=0.90 | >=0.90, >=0.90, >=0.90 | 0.85 | better on SLO-load (1.24, 1.24, 1.24) |  |
| old:fifo | 0.72 | 0.72, 0.72, 0.72 | 3.49 | tie on SLO-load (0.99, 1.00, 0.99) |  |
| old:prio | >=0.90 | >=0.90, >=0.90, >=0.90 | 0.85 | better on SLO-load (1.24, 1.24, 1.24) |  |
| old:hinted+rx | >=0.90 | >=0.90, >=0.90, >=0.90 | 0.60 | better on SLO-load (1.24, 1.24, 1.24) | better on p99/SLO at top load (0.71, 0.71, 0.71) |

## rho = 0.80

p99 per kind (median of repeats), its ratio to the SLO, mean wait (mean minus min latency) and the predicted mean wait (pooled / per core).

| config | short p99 | short wait (pred) | long p99 | long wait (pred) |
|---|---|---|---|---|
| fifo | 144 (1.44) | 18.7 (13.8/74) | 191 (0.35) | 18.8 (13.8/74) |
| prio | 70 (0.70) | 13.2 (3.6/19) | 221 (0.40) | 21.6 (18.0/97) |
| hinted | 70 (0.70) | 13.2 (3.6/19) | 217 (0.39) | 21.1 (18.0/97) |
| hinted+rx | 58 (0.58) | 11.6 (3.6/19) | 233 (0.42) | 23.2 (18.0/97) |
| old:hinted | 71 (0.71) | 13.4 (-) | 226 (0.41) | 22.1 (-) |
| old:fifo | 146 (1.46) | 19.2 (-) | 193 (0.35) | 19.3 (-) |
| old:prio | 71 (0.71) | 13.3 (-) | 221 (0.40) | 21.5 (-) |
| old:hinted+rx | 58 (0.58) | 11.6 (-) | 228 (0.41) | 23.3 (-) |

Price at rho 0.80: unscored kinds' p99 against fifo (paired).

- prio, long: higher (1.15, 1.17, 1.18)
- hinted, long: higher (1.14, 1.13, 1.21)
- hinted+rx, long: higher (1.16, 1.22, 1.25)
- old:hinted, long: higher (1.18, 1.19, 1.19)
- old:fifo, long: inconclusive (1.01, 1.01, 1.06)
- old:prio, long: higher (1.16, 1.14, 1.19)
- old:hinted+rx, long: higher (1.19, 1.26, 1.19)

## rho = 0.85

p99 per kind (median of repeats), its ratio to the SLO, mean wait (mean minus min latency) and the predicted mean wait (pooled / per core).

| config | short p99 | short wait (pred) | long p99 | long wait (pred) |
|---|---|---|---|---|
| fifo | 207 (2.07) | 29.2 (21.3/105) | 253 (0.46) | 29.2 (21.3/105) |
| prio | 78 (0.78) | 17.9 (4.3/21) | 310 (0.56) | 34.8 (28.4/140) |
| hinted | 78 (0.78) | 17.8 (4.3/21) | 303 (0.55) | 34.7 (28.4/140) |
| hinted+rx | 59 (0.59) | 14.7 (4.3/21) | 322 (0.59) | 38.7 (28.4/140) |
| old:hinted | 78 (0.78) | 17.9 (-) | 300 (0.55) | 34.2 (-) |
| old:fifo | 212 (2.12) | 30.2 (-) | 259 (0.47) | 30.1 (-) |
| old:prio | 78 (0.78) | 17.9 (-) | 303 (0.55) | 34.4 (-) |
| old:hinted+rx | 59 (0.59) | 14.8 (-) | 317 (0.58) | 37.2 (-) |

Price at rho 0.85: unscored kinds' p99 against fifo (paired).

- prio, long: higher (1.19, 1.22, 1.25)
- hinted, long: higher (1.18, 1.21, 1.17)
- hinted+rx, long: higher (1.18, 1.29, 1.34)
- old:hinted, long: higher (1.22, 1.17, 1.19)
- old:fifo, long: tie (0.96, 1.04, 1.03)
- old:prio, long: higher (1.17, 1.16, 1.27)
- old:hinted+rx, long: higher (1.23, 1.27, 1.24)

## rho = 0.90

p99 per kind (median of repeats), its ratio to the SLO, mean wait (mean minus min latency) and the predicted mean wait (pooled / per core).

| config | short p99 | short wait (pred) | long p99 | long wait (pred) |
|---|---|---|---|---|
| fifo | 341 (3.41) | 53.8 (36.5/167) | 385 (0.70) | 53.9 (36.5/167) |
| prio | 84 (0.84) | 24.6 (5.0/23) | 468 (0.85) | 62.8 (49.6/227) |
| hinted | 85 (0.85) | 24.8 (5.0/23) | 502 (0.91) | 64.6 (49.6/227) |
| hinted+rx | 60 (0.60) | 19.1 (5.0/23) | 534 (0.97) | 72.9 (49.6/227) |
| old:hinted | 85 (0.85) | 24.9 (-) | 494 (0.90) | 65.0 (-) |
| old:fifo | 349 (3.49) | 54.6 (-) | 392 (0.71) | 54.3 (-) |
| old:prio | 85 (0.85) | 24.7 (-) | 483 (0.88) | 63.6 (-) |
| old:hinted+rx | 60 (0.60) | 19.1 (-) | 521 (0.95) | 72.3 (-) |

Price at rho 0.90: unscored kinds' p99 against fifo (paired).

- prio, long: higher (1.17, 1.25, 1.26)
- hinted, long: higher (1.30, 1.43, 1.19)
- hinted+rx, long: higher (1.38, 1.42, 1.33)
- old:hinted, long: higher (1.29, 1.32, 1.15)
- old:fifo, long: tie (1.02, 1.00, 0.99)
- old:prio, long: higher (1.25, 1.31, 1.16)
- old:hinted+rx, long: higher (1.58, 1.36, 1.28)

## Where the time goes at rho = 0.90 (us; mean over repeats)

lag = client send minus schedule; in = send to server enqueue (delivery and RX-queue wait, plus classification); rq = runqueue; svc = handler; out = reply path; thread stolen = the handler ran on another kthread than the one that queued it; packet stolen = the packet was processed by another kthread than the owner of its RX queue.

| config | kind | part | lag | in | rq | svc | out | thread stolen % | packet stolen % |
|---|---|---|---|---|---|---|---|---|---|
| fifo | short | mean | -4.2 | 19.1 | 35.4 | 5.1 | 2.1 | 15 | 24 |
| fifo | short | tail99 | -4.2 | 37.6 | 402.2 | 5.1 | 2.2 | 22 | 0 |
| fifo | long | mean | -4.2 | 19.1 | 35.4 | 50.2 | 2.2 | 15 | 24 |
| fifo | long | tail99 | -4.2 | 39.2 | 399.8 | 52.7 | 2.2 | 22 | 0 |
| prio | short | mean | -4.2 | 19.7 | 5.2 | 5.1 | 2.1 | 7 | 27 |
| prio | short | tail99 | -4.1 | 77.5 | 8.1 | 5.8 | 2.6 | 2 | 1 |
| prio | long | mean | -4.2 | 19.7 | 43.8 | 50.2 | 2.2 | 20 | 27 |
| prio | long | tail99 | -4.2 | 37.4 | 506.6 | 51.9 | 2.2 | 27 | 0 |
| hinted | short | mean | -4.2 | 19.7 | 5.2 | 5.1 | 2.2 | 7 | 27 |
| hinted | short | tail99 | -4.1 | 77.7 | 8.4 | 5.8 | 2.5 | 2 | 1 |
| hinted | long | mean | -4.2 | 19.7 | 45.6 | 50.2 | 2.2 | 20 | 27 |
| hinted | long | tail99 | -4.2 | 36.7 | 555.9 | 51.7 | 2.2 | 24 | 0 |
| hinted+rx | short | mean | -4.2 | 14.1 | 5.1 | 5.1 | 2.1 | 6 | 22 |
| hinted+rx | short | tail99 | -4.1 | 44.4 | 13.4 | 5.9 | 2.6 | 4 | 1 |
| hinted+rx | long | mean | -4.2 | 14.2 | 59.3 | 50.2 | 2.2 | 24 | 22 |
| hinted+rx | long | tail99 | -4.2 | 19.7 | 594.7 | 52.3 | 2.3 | 23 | 0 |
| old:hinted | short | mean | -4.1 | 19.8 | 5.2 | 5.1 | 2.2 | 6 | 27 |
| old:hinted | short | tail99 | -4.1 | 77.3 | 8.5 | 5.9 | 2.6 | 2 | 1 |
| old:hinted | long | mean | -4.1 | 19.8 | 44.7 | 50.2 | 2.2 | 20 | 27 |
| old:hinted | long | tail99 | -4.1 | 37.5 | 526.1 | 52.0 | 2.2 | 24 | 0 |
| old:fifo | short | mean | -4.1 | 19.1 | 35.8 | 5.1 | 2.2 | 15 | 24 |
| old:fifo | short | tail99 | -4.1 | 35.4 | 399.8 | 5.1 | 2.2 | 22 | 0 |
| old:fifo | long | mean | -4.1 | 19.1 | 35.8 | 50.2 | 2.2 | 15 | 24 |
| old:fifo | long | tail99 | -4.1 | 35.1 | 397.6 | 52.2 | 2.3 | 22 | 0 |
| old:prio | short | mean | -4.1 | 19.8 | 5.2 | 5.1 | 2.2 | 6 | 27 |
| old:prio | short | tail99 | -4.1 | 78.0 | 8.4 | 5.8 | 2.4 | 2 | 1 |
| old:prio | long | mean | -4.1 | 19.8 | 44.4 | 50.2 | 2.2 | 20 | 27 |
| old:prio | long | tail99 | -4.1 | 37.7 | 521.4 | 53.2 | 2.2 | 26 | 0 |
| old:hinted+rx | short | mean | -4.1 | 14.1 | 5.1 | 5.1 | 2.2 | 6 | 22 |
| old:hinted+rx | short | tail99 | -4.0 | 44.9 | 13.3 | 5.8 | 2.6 | 3 | 1 |
| old:hinted+rx | long | mean | -4.1 | 14.1 | 59.6 | 50.2 | 2.2 | 24 | 22 |
| old:hinted+rx | long | tail99 | -4.1 | 19.5 | 631.2 | 51.3 | 2.2 | 22 | 0 |

## Mean-wait check (pre-registered)

dwait = growth of the kind's mean latency over rho 0.50, net of the change in its handler time, paired by repeat; predicted = pred(rho) - pred(0.50) pooled / per core.

| config | rho | short dwait meas (pooled / per core) ok | long dwait meas (pooled / per core) ok |
|---|---|---|---|
| fifo | 0.80 | 15.3 (12.2 / 56) NO | 15.3 (12.2 / 56) NO |
| fifo | 0.85 | 25.8 (19.7 / 86) NO | 25.7 (19.7 / 86) NO |
| fifo | 0.90 | 50.5 (34.9 / 148) NO | 50.4 (34.9 / 148) NO |
| prio | 0.80 | 10.0 (2.7 / 9) NO | 17.9 (16.2 / 75) yes |
| prio | 0.85 | 14.7 (3.3 / 10) NO | 31.2 (26.5 / 118) yes |
| prio | 0.90 | 21.4 (4.0 / 12) NO | 59.1 (47.7 / 205) yes |
| hinted | 0.80 | 9.9 (2.7 / 9) NO | 17.5 (16.2 / 75) yes |
| hinted | 0.85 | 14.6 (3.3 / 10) NO | 31.1 (26.5 / 118) yes |
| hinted | 0.90 | 21.6 (4.0 / 12) NO | 60.9 (47.7 / 205) yes |
| hinted+rx | 0.80 | 8.4 (2.7 / 9) yes | 19.5 (16.2 / 75) yes |
| hinted+rx | 0.85 | 11.6 (3.3 / 10) NO | 34.0 (26.5 / 118) yes |
| hinted+rx | 0.90 | 15.8 (4.0 / 12) NO | 69.2 (47.7 / 205) yes |
| old:hinted | 0.80 | - | - |
| old:hinted | 0.85 | - | - |
| old:hinted | 0.90 | - | - |
| old:fifo | 0.80 | - | - |
| old:fifo | 0.85 | - | - |
| old:fifo | 0.90 | - | - |
| old:prio | 0.80 | - | - |
| old:prio | 0.85 | - | - |
| old:prio | 0.90 | - | - |
| old:hinted+rx | 0.80 | - | - |
| old:hinted+rx | 0.85 | - | - |
| old:hinted+rx | 0.90 | - | - |

Pre-registered check passes in 6 of 18 cells (policies without +rx).

