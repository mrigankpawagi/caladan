# w1-overhead, session recheck-posthoc: capacity (knee)

Capacity = highest offered load at which every repeat has zero drops and p99 <= 70 us; a fresh server for every level. Each cell: repeats passing / run.

| config | capacity | vs fifo | contiguous | 1.19M | 1.20M | 1.21M | 1.22M | 1.23M | 1.24M | 1.25M |
|---|---|---|---|---|---|---|---|---|---|---|
| fifo | 1.24M | +0.0% | 1.24M | - | - | - | 2/2 | 2/2 | 2/2 | 1/2 |
| hinted | 1.20M | -3.2% | - | 1/2 | 2/2 | 1/2 | - | - | - | - |
| old:fifo | 1.24M | +0.0% | 1.22M | - | - | - | 2/2 | 1/2 | 2/2 | 1/2 |
| old:hinted | 1.20M | -3.2% | - | 1/2 | 2/2 | 1/2 | - | - | - | - |
