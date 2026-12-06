# Model predictions (lib/queueing.py) against DESIGN.md section 9

Handler times: 1 us: 1.220, 2 us: 2.210, 5 us: 5.210, 10 us: 10.200, 50 us: 50.170.
Waits are mean runqueue waits in us: pooled = cores as one M/G/k queue (Allen-Cunneen), per core = each core its own M/G/1 queue; priority orders split the same residual by Cobham.

## Numbers DESIGN.md states

| prediction | quantity | DESIGN.md | model | match |
|---|---|---|---|---|
| P11 | class fifo wait at rho 0.9, 2 cores (pooled) | 88 | 88.2 | yes |
| P11 | class fifo wait at rho 0.9, 4 cores (pooled) | 41 | 40.8 | yes |
| P11 | class fifo wait at rho 0.9, 6 cores (pooled) | 26 | 25.5 | yes |
| P11 | class fifo wait at rho 0.9, 8 cores (pooled) | 18 | 18.2 | yes |
| P4 | mixed batch mean wait under prio at rho 0.80 (pooled) | 37 | 37.2 | yes |
| P4 | mixed batch mean wait under prio at rho 0.85 (pooled) | 63 | 62.9 | yes |
| P4 | mixed batch mean wait under prio at rho 0.90 (pooled) | 120 | 119.4 | yes |
| P4 | mixed batch mean wait under prio_edf at rho 0.80 (pooled) | 37 | 37.2 | yes |
| P4 | mixed batch mean wait under prio_edf at rho 0.85 (pooled) | 63 | 62.9 | yes |
| P4 | mixed batch mean wait under prio_edf at rho 0.90 (pooled) | 120 | 119.4 | yes |
| P4 | mixed batch mean wait under hinted at rho 0.80 (pooled) | 37 | 37.2 | yes |
| P4 | mixed batch mean wait under hinted at rho 0.85 (pooled) | 63 | 62.9 | yes |
| P4 | mixed batch mean wait under hinted at rho 0.90 (pooled) | 120 | 119.4 | yes |
| P4 | mixed batch mean wait under edf (relative deadlines) at rho 0.90 (pooled): batch last, as under the class-first orders | 120 | 119.4 | yes |
| P1 | rho at which class batch's prio wait equals the earlier NORMAL kind's at 0.9 (pooled; earlier wait 49.5 us) | ~0.83 | 0.828 | yes |
| P1 | rho at which class batch's prio wait equals the earlier NORMAL kind's at 0.9 (per core; earlier wait 226.1 us) | ~0.82 | 0.815 | yes |

## Mean waits per policy and kind (pooled / per core, us)

### class (4 cores)

| policy | rho | short | long | batch |
|---|---|---|---|---|
| fifo | 0.80 | 15.4 / 82.8 | 15.4 / 82.8 | 15.4 / 82.8 |
| fifo | 0.85 | 23.8 / 117.3 | 23.8 / 117.3 | 23.8 / 117.3 |
| fifo | 0.90 | 40.8 / 186.3 | 40.8 / 186.3 | 40.8 / 186.3 |
| prio | 0.80 | 3.7 / 19.6 | 8.8 / 47.3 | 37.2 / 199.7 |
| prio | 0.85 | 4.3 / 21.1 | 11.3 / 55.8 | 62.9 / 310.3 |
| prio | 0.90 | 4.9 / 22.6 | 14.5 / 66.2 | 119.4 / 545.6 |
| prio_edf | 0.80 | 3.7 / 19.6 | 8.8 / 47.3 | 37.2 / 199.7 |
| prio_edf | 0.85 | 4.3 / 21.1 | 11.3 / 55.8 | 62.9 / 310.3 |
| prio_edf | 0.90 | 4.9 / 22.6 | 14.5 / 66.2 | 119.4 / 545.6 |
| hinted | 0.80 | 3.7 / 19.6 | 8.8 / 47.3 | 37.2 / 199.7 |
| hinted | 0.85 | 4.3 / 21.1 | 11.3 / 55.8 | 62.9 / 310.3 |
| hinted | 0.90 | 4.9 / 22.6 | 14.5 / 66.2 | 119.4 / 545.6 |
| edf | 0.80 | 15.4 / 82.8 | 15.4 / 82.8 | 15.4 / 82.8 |
| edf | 0.85 | 23.8 / 117.3 | 23.8 / 117.3 | 23.8 / 117.3 |
| edf | 0.90 | 40.8 / 186.3 | 40.8 / 186.3 | 40.8 / 186.3 |

### mixed (4 cores)

| policy | rho | tight | loose | bulk | batch |
|---|---|---|---|---|---|
| fifo | 0.80 | 15.4 / 82.8 | 15.4 / 82.8 | 15.4 / 82.8 | 15.4 / 82.8 |
| fifo | 0.85 | 23.8 / 117.3 | 23.8 / 117.3 | 23.8 / 117.3 | 23.8 / 117.3 |
| fifo | 0.90 | 40.8 / 186.3 | 40.8 / 186.3 | 40.8 / 186.3 | 40.8 / 186.3 |
| prio | 0.80 | 3.7 / 19.6 | 3.7 / 19.6 | 8.8 / 47.3 | 37.2 / 199.7 |
| prio | 0.85 | 4.3 / 21.1 | 4.3 / 21.1 | 11.3 / 55.8 | 62.9 / 310.3 |
| prio | 0.90 | 4.9 / 22.6 | 4.9 / 22.6 | 14.5 / 66.2 | 119.4 / 545.6 |
| prio_edf | 0.80 | 3.2 / 17.3 | 3.8 / 20.5 | 8.8 / 47.3 | 37.2 / 199.7 |
| prio_edf | 0.85 | 3.7 / 18.5 | 4.5 / 22.1 | 11.3 / 55.8 | 62.9 / 310.3 |
| prio_edf | 0.90 | 4.3 / 19.6 | 5.2 / 23.8 | 14.5 / 66.2 | 119.4 / 545.6 |
| hinted | 0.80 | 3.2 / 17.3 | 3.8 / 20.5 | 8.8 / 47.3 | 37.2 / 199.7 |
| hinted | 0.85 | 3.7 / 18.5 | 4.5 / 22.1 | 11.3 / 55.8 | 62.9 / 310.3 |
| hinted | 0.90 | 4.3 / 19.6 | 5.2 / 23.8 | 14.5 / 66.2 | 119.4 / 545.6 |
| edf | 0.80 | 3.2 / 17.3 | 14.1 / 75.9 | 6.1 / 32.9 | 37.2 / 199.7 |
| edf | 0.85 | 3.7 / 18.5 | 19.0 / 93.7 | 7.5 / 37.2 | 62.9 / 310.3 |
| edf | 0.90 | 4.3 / 19.6 | 25.6 / 116.9 | 9.2 / 42.0 | 119.4 / 545.6 |

### deadlines (4 cores)

| policy | rho | tight | loose |
|---|---|---|---|
| fifo | 0.80 | 3.8 / 20.4 | 3.8 / 20.4 |
| fifo | 0.85 | 5.9 / 28.9 | 5.9 / 28.9 |
| fifo | 0.90 | 10.0 / 45.9 | 10.0 / 45.9 |
| prio | 0.80 | 3.8 / 20.4 | 3.8 / 20.4 |
| prio | 0.85 | 5.9 / 28.9 | 5.9 / 28.9 |
| prio | 0.90 | 10.0 / 45.9 | 10.0 / 45.9 |
| prio_edf | 0.80 | 0.9 / 4.9 | 4.5 / 24.3 |
| prio_edf | 0.85 | 1.1 / 5.2 | 7.1 / 34.8 |
| prio_edf | 0.90 | 1.2 / 5.6 | 12.2 / 56.0 |
| hinted | 0.80 | 0.9 / 4.9 | 4.5 / 24.3 |
| hinted | 0.85 | 1.1 / 5.2 | 7.1 / 34.8 |
| hinted | 0.90 | 1.2 / 5.6 | 12.2 / 56.0 |
| edf | 0.80 | 0.9 / 4.9 | 4.5 / 24.3 |
| edf | 0.85 | 1.1 / 5.2 | 7.1 / 34.8 |
| edf | 0.90 | 1.2 / 5.6 | 12.2 / 56.0 |

### duration (4 cores)

| policy | rho | short | long |
|---|---|---|---|
| fifo | 0.80 | 13.8 / 74.0 | 13.8 / 74.0 |
| fifo | 0.85 | 21.2 / 104.8 | 21.2 / 104.8 |
| fifo | 0.90 | 36.4 / 166.4 | 36.4 / 166.4 |
| prio | 0.80 | 13.8 / 74.0 | 13.8 / 74.0 |
| prio | 0.85 | 21.2 / 104.8 | 21.2 / 104.8 |
| prio | 0.90 | 36.4 / 166.4 | 36.4 / 166.4 |
| prio_edf | 0.80 | 13.8 / 74.0 | 13.8 / 74.0 |
| prio_edf | 0.85 | 21.2 / 104.8 | 21.2 / 104.8 |
| prio_edf | 0.90 | 36.4 / 166.4 | 36.4 / 166.4 |
| hinted | 0.80 | 3.6 / 19.3 | 18.0 / 96.6 |
| hinted | 0.85 | 4.2 / 20.9 | 28.3 / 139.6 |
| hinted | 0.90 | 4.9 / 22.6 | 49.5 / 226.1 |
| edf | 0.80 | 13.8 / 74.0 | 13.8 / 74.0 |
| edf | 0.85 | 21.2 / 104.8 | 21.2 / 104.8 |
| edf | 0.90 | 36.4 / 166.4 | 36.4 / 166.4 |

### duration-mislabeled (4 cores)

| policy | rho | short | long | liar |
|---|---|---|---|---|
| fifo | 0.80 | 13.8 / 74.0 | 13.8 / 74.0 | 13.8 / 74.0 |
| fifo | 0.85 | 21.2 / 104.8 | 21.2 / 104.8 | 21.2 / 104.8 |
| fifo | 0.90 | 36.4 / 166.4 | 36.4 / 166.4 | 36.4 / 166.4 |
| prio | 0.80 | 13.8 / 74.0 | 13.8 / 74.0 | 13.8 / 74.0 |
| prio | 0.85 | 21.2 / 104.8 | 21.2 / 104.8 | 21.2 / 104.8 |
| prio | 0.90 | 36.4 / 166.4 | 36.4 / 166.4 | 36.4 / 166.4 |
| prio_edf | 0.80 | 13.8 / 74.0 | 13.8 / 74.0 | 13.8 / 74.0 |
| prio_edf | 0.85 | 21.2 / 104.8 | 21.2 / 104.8 | 21.2 / 104.8 |
| prio_edf | 0.90 | 36.4 / 166.4 | 36.4 / 166.4 | 36.4 / 166.4 |
| hinted | 0.80 | 3.9 / 20.9 | 19.4 / 104.3 | 3.9 / 20.9 |
| hinted | 0.85 | 4.6 / 22.8 | 30.8 / 151.7 | 4.6 / 22.8 |
| hinted | 0.90 | 5.4 / 24.7 | 54.2 / 247.5 | 5.4 / 24.7 |
| edf | 0.80 | 13.8 / 74.0 | 13.8 / 74.0 | 13.8 / 74.0 |
| edf | 0.85 | 21.2 / 104.8 | 21.2 / 104.8 | 21.2 / 104.8 |
| edf | 0.90 | 36.4 / 166.4 | 36.4 / 166.4 | 36.4 / 166.4 |
