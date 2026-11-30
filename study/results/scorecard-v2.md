# Ladder scorecard, session v2

SLO-load (median of repeats; >= means it never crossed within the grid, followed by the pre-registered tie-break in brackets: the worst scored p99/SLO at rho 0.9, lower is better). Workloads ordered by the information they need. Cells marked = must tie with the others marked = in the same column by construction.

| config | W2b class | W3 deadline | W2a size | W4 wrong size | W6 all hints |
|---|---|---|---|---|---|
| fifo | 0.72 = | 0.76 = | 0.72 = | 0.72 = | 0.72 |
| fifo+rx | 0.72 | 0.76 | - | - | 0.72 |
| prio | >=0.90 = (0.84) | 0.76 = | 0.72 = | 0.72 = | >=0.90 (0.85) |
| prio+rx | >=0.90 (0.60) | 0.76 | - | - | >=0.90 (0.60) |
| prio_edf | >=0.90 = (0.85) | 0.82 = | 0.72 = | 0.72 = | >=0.90 = (0.82) |
| prio_edf+rx | >=0.90 (0.60) | >=0.90 (0.66) | - | - | >=0.90 (0.58) |
| hinted | >=0.90 = (0.84) | 0.82 = | 0.90 | 0.90 | >=0.90 = (0.82) |
| hinted+rx | >=0.90 (0.60) | >=0.90 (0.66) | >=0.90 (0.98) | 0.90 | >=0.90 (0.58) |
| edf | 0.72 = | 0.82 = | 0.72 = | 0.72 = | 0.73 |
| edf+rx | 0.72 | >=0.90 (0.66) | - | - | 0.73 |
