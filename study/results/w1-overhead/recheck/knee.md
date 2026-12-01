# w1-overhead, session recheck: capacity (knee)

Capacity = highest offered load at which every repeat has zero drops and p99 <= 70 us; a fresh server for every level. Each cell: repeats passing / run.

| config | capacity | vs fifo | contiguous | 1.10M | 1.11M | 1.12M | 1.13M | 1.14M | 1.18M | 1.22M | 1.23M | 1.24M | 1.25M | 1.26M | 1.30M | 1.34M | 1.38M | 1.42M | 1.46M |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fifo | 1.24M | +0.0% | 1.24M | 2/2 | - | - | - | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 |
| hinted | 1.18M | -4.8% | 1.12M | 2/2 | 2/2 | 2/2 | 1/2 | 1/2 | 2/2 | 0/2 | - | - | - | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 |
| old:hinted | 1.18M | -4.8% | 1.13M | 2/2 | 2/2 | 2/2 | 2/2 | 1/2 | 2/2 | 1/2 | - | - | - | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 |
| old:fifo | 1.22M | -1.6% | 1.22M | 2/2 | - | - | - | 2/2 | 2/2 | 2/2 | 1/2 | 1/2 | 1/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 |
