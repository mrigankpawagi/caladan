# Numbers cited in REPORT.md (v2.py --numbers, session v2)

## A/A tests

Every pair of configurations identical by construction (CONSTRUCTION_TIES), on every kind's p99, at rho 0.8, 0.85 and 0.9, under the paired rule.

- comparisons: 147; tie 86, inconclusive 61
- paired ratios at rho 0.9 (later configuration over earlier, in CONSTRUCTION_TIES order): 0.80 to 1.11

## Mean-wait check, by kind of cell (policies without +rx)

measured / pooled = measured dwait over the pooled prediction. fifo-like = fifo and configurations tied with it by construction; favoured / deferred = kinds the policy is predicted to make wait less / more than fifo does.

| workload | cells | role | passing | measured / pooled | above per-core bound |
|---|---|---|---|---|---|
| class | 12 | fifo-like | 0 | 1.28 to 1.48 | 0 |
| class | 9 | favoured | 0 | 3.74 to 5.55 | 9 |
| class | 9 | deferred | 9 | 1.08 to 1.40 | 0 |
| deadlines | 12 | fifo-like | 0 | 1.68 to 1.99 | 0 |
| deadlines | 9 | favoured | 0 | 5.81 to 11.02 | 9 |
| deadlines | 9 | deferred | 9 | 1.50 to 1.83 | 0 |
| duration | 24 | fifo-like | 0 | 1.26 to 1.50 | 0 |
| duration | 3 | favoured | 0 | 3.77 to 5.43 | 3 |
| duration | 3 | deferred | 3 | 1.11 to 1.31 | 0 |
| duration-mislabeled | 36 | fifo-like | 3 | 1.25 to 1.55 | 0 |
| | | passing: prio short 0.80; prio long 0.80; prio liar 0.80 | | | |
| duration-mislabeled | 6 | favoured | 0 | 3.59 to 5.17 | 6 |
| duration-mislabeled | 3 | deferred | 3 | 1.08 to 1.22 | 0 |
| mixed | 9 | fifo-like | 0 | 1.29 to 1.50 | 0 |
| mixed | 24 | favoured | 4 | 2.34 to 6.07 | 20 |
| | | passing: edf tight 0.80; edf bulk 0.80; edf tight 0.85; edf bulk 0.85 | | | |
| mixed | 12 | deferred | 9 | 0.68 to 1.35 | 0 |

Total: 40 of 180 cells pass.

## +rx against the same policy without it, per kind, at rho 0.9

Per-repeat paired ratios p99(X+rx) / p99(X), and the paired rule's verdict.

| workload | policy X | kind | scored | ratios | verdict |
|---|---|---|---|---|---|
| class | fifo | short | yes | 0.979, 1.048, 1.089 | inconclusive |
| class | fifo | long | no | 0.972, 1.037, 1.066 | inconclusive |
| class | prio | short | yes | 0.706, 0.714, 0.714 | lower |
| class | prio | long | no | 0.966, 1.239, 1.124 | inconclusive |
| class | prio_edf | short | yes | 0.706, 0.706, 0.706 | lower |
| class | prio_edf | long | no | 0.903, 0.987, 1.036 | inconclusive |
| class | hinted | short | yes | 0.706, 0.714, 0.714 | lower |
| class | hinted | long | no | 1.010, 1.040, 1.095 | inconclusive |
| class | edf | short | yes | 1.134, 1.230, 1.142 | higher |
| class | edf | long | no | 1.106, 1.218, 1.112 | higher |
| deadlines | fifo | tight | yes | 1.197, 1.069, 1.083 | higher |
| deadlines | fifo | loose | yes | 1.197, 1.062, 1.075 | higher |
| deadlines | prio | tight | yes | 1.096, 1.180, 1.060 | higher |
| deadlines | prio | loose | yes | 1.113, 1.180, 1.068 | higher |
| deadlines | prio_edf | tight | yes | 0.516, 0.516, 0.516 | lower |
| deadlines | prio_edf | loose | yes | 1.153, 1.161, 1.248 | higher |
| deadlines | hinted | tight | yes | 0.516, 0.516, 0.516 | lower |
| deadlines | hinted | loose | yes | 1.238, 1.226, 1.462 | higher |
| deadlines | edf | tight | yes | 0.516, 0.516, 0.516 | lower |
| deadlines | edf | loose | yes | 1.342, 1.236, 1.149 | higher |
| duration | hinted | short | yes | 0.706, 0.706, 0.706 | lower |
| duration | hinted | long | yes | 1.125, 1.084, 0.977 | inconclusive |
| duration-mislabeled | hinted | short | yes | 0.823, 0.842, 0.842 | lower |
| duration-mislabeled | hinted | long | yes | 1.040, 1.034, 1.121 | inconclusive |
| duration-mislabeled | hinted | liar | yes | 0.886, 0.880, 0.887 | lower |
| mixed | fifo | tight | yes | 1.075, 1.133, 1.142 | higher |
| mixed | fifo | loose | yes | 1.073, 1.129, 1.135 | higher |
| mixed | fifo | bulk | no | 1.054, 1.120, 1.118 | higher |
| mixed | prio | tight | yes | 0.706, 0.706, 0.706 | lower |
| mixed | prio | loose | yes | 0.706, 0.706, 0.706 | lower |
| mixed | prio | bulk | no | 1.079, 1.100, 1.111 | higher |
| mixed | prio_edf | tight | yes | 0.707, 0.707, 0.707 | lower |
| mixed | prio_edf | loose | yes | 0.747, 0.747, 0.747 | lower |
| mixed | prio_edf | bulk | no | 1.036, 1.232, 1.089 | inconclusive |
| mixed | hinted | tight | yes | 0.707, 0.707, 0.707 | lower |
| mixed | hinted | loose | yes | 0.747, 0.747, 0.747 | lower |
| mixed | hinted | bulk | no | 1.072, 1.089, 1.037 | inconclusive |
| mixed | edf | tight | yes | 1.033, 1.062, 1.027 | inconclusive |
| mixed | edf | loose | yes | 1.011, 1.046, 1.026 | tie |
| mixed | edf | bulk | no | 1.016, 1.049, 1.045 | tie |

- lower: 15 cells, per-repeat ratios 0.516 to 0.887
- higher: 13 cells, per-repeat ratios 1.054 to 1.462
- tie or inconclusive: 12 cells, per-repeat ratios 0.903 to 1.239

## deadlines: mean wait across orders (Kleinrock's conservation law)

Request-weighted mean wait (mean minus min latency, median of repeats per kind) of each configuration against fifo's (fifo+rx's for +rx configurations), at every load.

- without +rx: -0.4% to +2.0% (at rho 0.9: -0.4% to +1.5%)
- with +rx: -0.6% to +6.9% (at rho 0.9: +0.0% to +6.9%)

## Timing outliers

Segments rows (one per configuration, load, kind and repeat) of duration, class, deadlines, duration-mislabeled, mixed and cores (cores2/4/6), session v2, in which at least one request's server timestamps disagree with the client's own latency by more than 5 us (tscerr_max): 306 of 2232, up to 246 us.

## In-run pick cost (class, session v2cost, runtime_sched_stats on)

cycles per call = pick_cycles / pick_calls (each call is timed by two clock reads, included); threads per pick = pick_scanned / picks; CPU share = pick_cycles / (tsc x 4 kthreads).

| config | rho | cycles per call | threads per pick | CPU share |
|---|---|---|---|---|
| edf | 0.50 | 38.1 | 1.02 | 0.002% |
| edf | 0.60 | 41.4 | 1.05 | 0.006% |
| edf | 0.70 | 46.5 | 1.12 | 0.017% |
| edf | 0.80 | 51.6 | 1.35 | 0.039% |
| edf | 0.85 | 55.9 | 1.73 | 0.063% |
| edf | 0.90 | 63.6 | 2.90 | 0.108% |
| fifo | 0.50 | 28.5 | 1.02 | 0.002% |
| fifo | 0.60 | 28.7 | 1.05 | 0.004% |
| fifo | 0.70 | 29.1 | 1.12 | 0.010% |
| fifo | 0.80 | 29.1 | 1.36 | 0.022% |
| fifo | 0.85 | 29.7 | 1.73 | 0.034% |
| fifo | 0.90 | 30.3 | 2.80 | 0.052% |
| hinted | 0.50 | 42.7 | 1.02 | 0.003% |
| hinted | 0.60 | 45.7 | 1.05 | 0.007% |
| hinted | 0.70 | 50.1 | 1.10 | 0.016% |
| hinted | 0.80 | 56.8 | 1.28 | 0.041% |
| hinted | 0.85 | 60.4 | 1.45 | 0.061% |
| hinted | 0.90 | 66.7 | 2.01 | 0.104% |
| prio | 0.50 | 43.4 | 1.02 | 0.003% |
| prio | 0.60 | 46.7 | 1.05 | 0.007% |
| prio | 0.70 | 51.0 | 1.10 | 0.017% |
| prio | 0.80 | 57.6 | 1.28 | 0.041% |
| prio | 0.85 | 61.2 | 1.48 | 0.063% |
| prio | 0.90 | 65.8 | 1.94 | 0.100% |
| prio_edf | 0.50 | 43.3 | 1.02 | 0.003% |
| prio_edf | 0.60 | 46.1 | 1.04 | 0.007% |
| prio_edf | 0.70 | 51.5 | 1.11 | 0.017% |
| prio_edf | 0.80 | 57.6 | 1.26 | 0.040% |
| prio_edf | 0.85 | 61.8 | 1.47 | 0.063% |
| prio_edf | 0.90 | 67.9 | 1.98 | 0.104% |

- key policies: 52 to 68 cycles per call at rho 0.8-0.9, 38 to 68 over all loads; at most 0.11% of server CPU
- threads per pick at rho 0.8-0.9: 1.3 to 2.9

## cores, burst variant (2 guaranteed + 2 burstable cores, a batch job)

collapsed = the level failed, a request was never answered (p99 inf), or p99 > 100 ms; healthy = not collapsed. cores = the server's cores in use, (program_cycles + sched_cycles) / tsc. batch = the batch job's work rate (units/s). Paired batch ratios: the policy's run against fifo's at the same load and repeat, where both are healthy.

### Session v2

| config | collapsed at rho 0.6-0.8 | cores at rho 0.6, 0.7, 0.8 (healthy runs, range) | batch rate vs fifo, paired (healthy pairs) |
|---|---|---|---|
| fifo | 3/9 | 2.79-2.80, 3.11-3.11, 3.44-3.45 | - |
| prio | 7/9 | 2.78-2.78, 3.10-3.10, - | - |
| hinted | 3/9 | 2.78-2.79, 3.10-3.10, 3.43-3.43 | - |
| hinted+rx | 6/9 | 2.78-2.79, -, 3.44-3.44 | - |

Collapsed runs at rho >= 0.6: 19 of 36. Healthy runs' cores, all policies: 2.78-2.80 at rho 0.6; 3.10-3.11 at rho 0.7; 3.43-3.45 at rho 0.8.

Collapsed runs:

| config | repeat | rho | p99 (us) | cores | parks | batch |
|---|---|---|---|---|---|---|
| fifo | 1 | 0.7 | inf | 2.23 | 10566 | - |
| fifo | 1 | 0.8 | inf | 3.01 | 6902 | - |
| fifo | 2 | 0.7 | inf | 3.03 | 47781 | - |
| hinted | 0 | 0.8 | inf | 2.00 | 0 | - |
| hinted | 1 | 0.7 | inf | 2.92 | 43212 | - |
| hinted | 2 | 0.8 | inf | 3.13 | 32880 | - |
| hinted+rx | 0 | 0.6 | inf | 2.35 | 25030 | - |
| hinted+rx | 0 | 0.7 | inf | 2.04 | 1922 | - |
| hinted+rx | 0 | 0.8 | inf | 2.01 | 106 | - |
| hinted+rx | 1 | 0.7 | inf | 2.00 | 0 | - |
| hinted+rx | 2 | 0.7 | inf | 2.11 | 5380 | - |
| hinted+rx | 2 | 0.8 | inf | 2.08 | 1986 | - |
| prio | 0 | 0.8 | inf | 2.24 | 6378 | - |
| prio | 1 | 0.6 | inf | 2.11 | 7810 | - |
| prio | 1 | 0.7 | inf | 2.13 | 6017 | - |
| prio | 1 | 0.8 | inf | 3.12 | 30551 | - |
| prio | 2 | 0.6 | inf | 2.12 | 8881 | - |
| prio | 2 | 0.7 | inf | 2.77 | 37977 | - |
| prio | 2 | 0.8 | inf | 3.19 | 32069 | - |

### Session v2b

| config | collapsed at rho 0.6-0.8 | cores at rho 0.6, 0.7, 0.8 (healthy runs, range) | batch rate vs fifo, paired (healthy pairs) |
|---|---|---|---|
| fifo | 3/9 | 2.79-2.79, 3.11-3.12, 3.44-3.45 | - |
| prio | 3/9 | 2.73-2.79, 3.10-3.10, 3.44-3.44 | 0.955 to 1.004 (4) |
| hinted | 2/9 | 2.79-2.79, 3.10-3.11, 3.43-3.44 | 1.000 to 1.028 (5) |
| hinted+rx | 4/9 | 2.74-2.79, 3.10-3.11, - | 0.996 to 1.004 (3) |

Collapsed runs at rho >= 0.6: 12 of 36. Healthy runs' cores, all policies: 2.73-2.79 at rho 0.6; 3.10-3.12 at rho 0.7; 3.43-3.45 at rho 0.8.

Collapsed runs:

| config | repeat | rho | p99 (us) | cores | parks | batch |
|---|---|---|---|---|---|---|
| fifo | 0 | 0.6 | inf | 2.09 | 7130 | 1825485 |
| fifo | 1 | 0.6 | inf | 2.38 | 26012 | 1810253 |
| fifo | 2 | 0.8 | inf | 2.59 | 15247 | 1826517 |
| hinted | 0 | 0.6 | inf | 2.54 | 41539 | 1693739 |
| hinted | 2 | 0.7 | inf | 2.91 | 41930 | 1676517 |
| hinted+rx | 0 | 0.8 | inf | 2.24 | 6925 | 1825893 |
| hinted+rx | 1 | 0.7 | inf | 2.14 | 6768 | 1823632 |
| hinted+rx | 1 | 0.8 | inf | 2.01 | 406 | 1824353 |
| hinted+rx | 2 | 0.8 | inf | 2.60 | 15824 | 1824836 |
| prio | 0 | 0.8 | inf | 3.18 | 31756 | 1627623 |
| prio | 2 | 0.7 | inf | 2.02 | 1256 | 1824416 |
| prio | 2 | 0.8 | inf | 2.37 | 9987 | 1825068 |

Batch rate at the lowest load (rho 0.3): 1775190 to 1792214.

### Session diag (fifo, one level, a fresh server per run)

- runs: 6, collapsed: 0
- cores: 3.10 to 3.12; batch rate: 1702231 to 1742864; IOKernel PREEMPT events per run: 54483 to 55460

