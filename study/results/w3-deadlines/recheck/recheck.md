# w3-deadlines, session recheck: new code against old (RECHECK.md)

old = 699fc2828c; new = b2d70cdd50. Ratios are new/old per repeat.

## Primary: every kind's p99 and mean at every level

Per-repeat ratios new/old; tie if all within +-5%, different if all beyond on the same side, otherwise inconclusive. Values are medians of repeats (us).

### prio_edf

| rho | kind | p99 new | p99 old | p99 ratios | p99 | mean new | mean old | mean ratios | mean |
|---|---|---|---|---|---|---|---|---|---|
| 0.50 | tight | 22.0 | 22.0 | 1.000, 1.000, 1.045 | tie | 14.2 | 14.3 | 0.994, 0.995, 0.998 | tie |
| 0.50 | loose | 24.0 | 24.0 | 1.000, 1.000, 1.000 | tie | 14.4 | 14.5 | 0.993, 0.994, 0.997 | tie |
| 0.60 | tight | 25.0 | 25.0 | 1.000, 1.040, 1.000 | tie | 14.8 | 14.8 | 0.995, 0.999, 0.997 | tie |
| 0.60 | loose | 30.0 | 30.0 | 1.000, 1.000, 1.000 | tie | 15.2 | 15.2 | 0.995, 0.997, 0.996 | tie |
| 0.70 | tight | 33.0 | 33.0 | 1.000, 1.000, 1.000 | tie | 15.8 | 15.9 | 0.997, 0.999, 0.997 | tie |
| 0.70 | loose | 40.0 | 40.0 | 1.025, 1.000, 0.976 | tie | 16.8 | 16.8 | 0.996, 0.999, 0.996 | tie |
| 0.80 | tight | 45.0 | 45.0 | 1.022, 1.000, 1.000 | tie | 18.1 | 18.2 | 0.998, 0.999, 0.999 | tie |
| 0.80 | loose | 62.0 | 62.0 | 1.016, 1.000, 1.000 | tie | 20.6 | 20.6 | 1.000, 0.997, 0.999 | tie |
| 0.85 | tight | 55.0 | 56.0 | 0.982, 1.000, 0.982 | tie | 20.3 | 20.5 | 0.994, 0.995, 0.990 | tie |
| 0.85 | loose | 86.0 | 88.0 | 0.956, 1.012, 0.977 | tie | 24.7 | 25.1 | 0.987, 0.994, 0.980 | tie |
| 0.90 | tight | 64.0 | 64.0 | 1.000, 1.000, 1.000 | tie | 25.0 | 24.9 | 1.004, 0.997, 1.006 | tie |
| 0.90 | loose | 156.0 | 148.0 | 1.026, 1.028, 1.068 | inconclusive | 36.0 | 35.5 | 1.008, 1.003, 1.024 | tie |

### hinted

| rho | kind | p99 new | p99 old | p99 ratios | p99 | mean new | mean old | mean ratios | mean |
|---|---|---|---|---|---|---|---|---|---|
| 0.50 | tight | 22.0 | 22.0 | 1.000, 0.957, 1.000 | tie | 14.3 | 14.3 | 0.998, 0.998, 0.997 | tie |
| 0.50 | loose | 24.0 | 24.0 | 1.000, 1.000, 1.000 | tie | 14.4 | 14.5 | 0.997, 0.997, 0.997 | tie |
| 0.60 | tight | 25.0 | 25.0 | 1.000, 1.000, 1.000 | tie | 14.8 | 14.8 | 0.995, 0.997, 0.994 | tie |
| 0.60 | loose | 30.0 | 30.0 | 1.000, 1.000, 1.000 | tie | 15.2 | 15.2 | 0.999, 0.997, 0.995 | tie |
| 0.70 | tight | 33.0 | 32.0 | 1.031, 1.031, 1.000 | tie | 15.8 | 15.9 | 0.995, 1.000, 0.996 | tie |
| 0.70 | loose | 40.0 | 40.0 | 1.000, 1.000, 1.000 | tie | 16.8 | 16.8 | 0.995, 0.998, 0.995 | tie |
| 0.80 | tight | 45.0 | 45.0 | 1.000, 1.000, 1.000 | tie | 18.1 | 18.2 | 0.997, 1.003, 0.993 | tie |
| 0.80 | loose | 62.0 | 62.0 | 1.000, 1.000, 0.984 | tie | 20.5 | 20.6 | 0.998, 1.000, 0.989 | tie |
| 0.85 | tight | 55.0 | 55.0 | 1.000, 1.018, 1.000 | tie | 20.4 | 20.5 | 1.001, 1.004, 0.997 | tie |
| 0.85 | loose | 86.0 | 87.0 | 1.000, 1.011, 0.977 | tie | 24.8 | 24.9 | 1.002, 1.004, 0.994 | tie |
| 0.90 | tight | 64.0 | 64.0 | 1.000, 1.000, 1.000 | tie | 25.1 | 25.2 | 1.000, 0.995, 1.000 | tie |
| 0.90 | loose | 155.0 | 154.0 | 1.040, 1.000, 1.045 | tie | 36.2 | 36.2 | 1.012, 0.998, 1.012 | tie |

Primary tally (cells): prio_edf: inconclusive 1, tie 23; hinted: tie 24; all: inconclusive 1, tie 47

## Throughput per level

sent/offered and answered/sent, medians of repeats, new / old.

| config | 0.50 | 0.60 | 0.70 | 0.80 | 0.85 | 0.90 |
|---|---|---|---|---|---|---|
| prio_edf | 99.1% / 99.1%; 100.0% / 100.0% | 99.4% / 99.3%; 100.0% / 100.0% | 99.3% / 99.4%; 100.0% / 100.0% | 99.4% / 99.3%; 100.0% / 100.0% | 99.2% / 99.3%; 100.0% / 100.0% | 99.4% / 99.3%; 100.0% / 100.0% |
| hinted | 98.9% / 99.1%; 100.0% / 100.0% | 99.4% / 99.2%; 100.0% / 100.0% | 99.2% / 99.3%; 100.0% / 100.0% | 99.5% / 99.3%; 100.0% / 100.0% | 99.2% / 99.2%; 100.0% / 100.0% | 99.4% / 99.5%; 100.0% / 100.0% |

## Secondary: SLO-load (the study's rule, with its tie-break) and the worst scored p99/SLO at rho 0.90, paired, for every pair

| config | SLO-load new | SLO-load old | SLO-load rule | p99/SLO at top new | p99/SLO at top old | secondary |
|---|---|---|---|---|---|---|
| prio_edf | 0.82, 0.82, 0.82 | 0.82, 0.82, 0.82 | tie on SLO-load (0.999, 1.000, 1.003) | 1.28, 1.28, 1.28 | 1.28, 1.28, 1.28 | tie (1.000, 1.000, 1.000) |
| hinted | 0.82, 0.82, 0.82 | 0.82, 0.82, 0.82 | tie on SLO-load (1.000, 0.997, 1.000) | 1.28, 1.28, 1.28 | 1.28, 1.28, 1.28 | tie (1.000, 1.000, 1.000) |

## Descriptive: medians against session v2 (another node, hp070; not part of the test)

| config | SLO-load v2 | new | old | p99/SLO at top v2 | new | old |
|---|---|---|---|---|---|---|
| prio_edf | 0.82 | 0.82 | 0.82 | 1.28 | 1.28 | 1.28 |
| hinted | 0.82 | 0.82 | 0.82 | 1.28 | 1.28 | 1.28 |
