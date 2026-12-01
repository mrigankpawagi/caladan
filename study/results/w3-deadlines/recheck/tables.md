# w3-deadlines, session recheck

Deadline within a class: equal work, 50 us vs 500 us deadlines, all HIGH

Scored kinds: tight, loose (SLO tight 50 us, loose 500 us). Price: none. 3 repeats; configurations in ladder order.

## SLO-load

Highest rho at which every scored kind's p99 <= its SLO, per repeat (>= means it never crossed within the grid). Compared by the paired rule; when the SLO-load cannot decide because of the grid top, by the worst scored p99/SLO at rho 0.90.

| config | SLO-load (median) | per repeat | worst p99/SLO at top | vs fifo | vs the rung below |
|---|---|---|---|---|---|
| prio_edf | 0.82 | 0.82, 0.82, 0.82 | 1.28 |  |  |
| hinted | 0.82 | 0.82, 0.82, 0.82 | 1.28 |  | tie on SLO-load (1.00, 0.99, 1.00) |
| old:prio_edf | 0.82 | 0.82, 0.82, 0.82 | 1.28 |  |  |
| old:hinted | 0.82 | 0.82, 0.82, 0.82 | 1.28 |  |  |

## rho = 0.80

p99 per kind (median of repeats), its ratio to the SLO, mean wait (mean minus min latency) and the predicted mean wait (pooled / per core).

| config | tight p99 | tight wait (pred) | loose p99 | loose wait (pred) |
|---|---|---|---|---|
| prio_edf | 45 (0.90) | 6.1 (0.9/5) | 62 (0.12) | 8.6 (4.5/24) |
| hinted | 45 (0.90) | 6.1 (0.9/5) | 62 (0.12) | 8.5 (4.5/24) |
| old:prio_edf | 45 (0.90) | 6.2 (-) | 62 (0.12) | 8.6 (-) |
| old:hinted | 45 (0.90) | 6.2 (-) | 62 (0.12) | 8.6 (-) |

## rho = 0.85

p99 per kind (median of repeats), its ratio to the SLO, mean wait (mean minus min latency) and the predicted mean wait (pooled / per core).

| config | tight p99 | tight wait (pred) | loose p99 | loose wait (pred) |
|---|---|---|---|---|
| prio_edf | 55 (1.10) | 8.3 (1.1/5) | 86 (0.17) | 12.7 (7.1/35) |
| hinted | 55 (1.10) | 8.6 (1.1/5) | 86 (0.17) | 12.8 (7.1/35) |
| old:prio_edf | 56 (1.12) | 8.5 (-) | 88 (0.18) | 13.1 (-) |
| old:hinted | 55 (1.10) | 8.5 (-) | 87 (0.17) | 12.9 (-) |

## rho = 0.90

p99 per kind (median of repeats), its ratio to the SLO, mean wait (mean minus min latency) and the predicted mean wait (pooled / per core).

| config | tight p99 | tight wait (pred) | loose p99 | loose wait (pred) |
|---|---|---|---|---|
| prio_edf | 64 (1.28) | 13.0 (1.2/6) | 156 (0.31) | 24.2 (12.3/56) |
| hinted | 64 (1.28) | 13.1 (1.2/6) | 155 (0.31) | 24.2 (12.3/56) |
| old:prio_edf | 64 (1.28) | 12.9 (-) | 148 (0.30) | 23.5 (-) |
| old:hinted | 64 (1.28) | 13.2 (-) | 154 (0.31) | 24.2 (-) |

## Where the time goes at rho = 0.90 (us; mean over repeats)

lag = client send minus schedule; in = send to server enqueue (delivery and RX-queue wait, plus classification); rq = runqueue; svc = handler; out = reply path; thread stolen = the handler ran on another kthread than the one that queued it; packet stolen = the packet was processed by another kthread than the owner of its RX queue.

| config | kind | part | lag | in | rq | svc | out | thread stolen % | packet stolen % |
|---|---|---|---|---|---|---|---|---|---|
| prio_edf | tight | mean | -4.2 | 11.2 | 2.0 | 10.1 | 2.2 | 5 | 23 |
| prio_edf | tight | tail99 | -4.1 | 46.6 | 9.2 | 11.5 | 2.6 | 2 | 1 |
| prio_edf | loose | mean | -4.2 | 11.2 | 12.9 | 10.1 | 2.2 | 16 | 23 |
| prio_edf | loose | tail99 | -4.2 | 28.0 | 151.9 | 11.6 | 2.6 | 19 | 0 |
| hinted | tight | mean | -4.2 | 11.3 | 2.1 | 10.1 | 2.2 | 4 | 23 |
| hinted | tight | tail99 | -4.1 | 46.7 | 10.1 | 11.8 | 2.5 | 3 | 1 |
| hinted | loose | mean | -4.2 | 11.3 | 13.3 | 10.1 | 2.2 | 16 | 23 |
| hinted | loose | tail99 | -4.2 | 28.3 | 162.0 | 11.5 | 2.5 | 19 | 0 |
| old:prio_edf | tight | mean | -4.2 | 11.1 | 2.0 | 10.1 | 2.2 | 5 | 23 |
| old:prio_edf | tight | tail99 | -4.1 | 47.3 | 9.3 | 11.4 | 2.5 | 3 | 1 |
| old:prio_edf | loose | mean | -4.2 | 11.1 | 12.5 | 10.1 | 2.2 | 16 | 23 |
| old:prio_edf | loose | tail99 | -4.1 | 28.5 | 144.1 | 11.6 | 2.6 | 19 | 0 |
| old:hinted | tight | mean | -4.2 | 11.3 | 2.1 | 10.1 | 2.2 | 4 | 22 |
| old:hinted | tight | tail99 | -4.1 | 47.0 | 9.9 | 11.5 | 2.5 | 3 | 1 |
| old:hinted | loose | mean | -4.2 | 11.3 | 13.0 | 10.1 | 2.2 | 16 | 22 |
| old:hinted | loose | tail99 | -4.2 | 28.2 | 154.8 | 11.6 | 2.7 | 19 | 0 |

## Mean-wait check (pre-registered)

dwait = growth of the kind's mean latency over rho 0.50, net of the change in its handler time, paired by repeat; predicted = pred(rho) - pred(0.50) pooled / per core.

| config | rho | tight dwait meas (pooled / per core) ok | loose dwait meas (pooled / per core) ok |
|---|---|---|---|
| prio_edf | 0.80 | 3.9 (0.7 / 2) NO | 6.2 (4.0 / 19) yes |
| prio_edf | 0.85 | 6.1 (0.8 / 2) NO | 10.4 (6.6 / 29) yes |
| prio_edf | 0.90 | 10.8 (1.0 / 3) NO | 21.7 (11.8 / 50) yes |
| hinted | 0.80 | 3.9 (0.7 / 2) NO | 6.1 (4.0 / 19) yes |
| hinted | 0.85 | 6.3 (0.8 / 2) NO | 10.5 (6.6 / 29) yes |
| hinted | 0.90 | 10.9 (1.0 / 3) NO | 21.8 (11.8 / 50) yes |
| old:prio_edf | 0.80 | - | - |
| old:prio_edf | 0.85 | - | - |
| old:prio_edf | 0.90 | - | - |
| old:hinted | 0.80 | - | - |
| old:hinted | 0.85 | - | - |
| old:hinted | 0.90 | - | - |

Pre-registered check passes in 6 of 12 cells (policies without +rx).

