# Scorecard, session main

SLO-load, median of repeats (binding kind); = marks a construction pair (A/A).

| config | class | class-cores2 | class-cores6 | class-cores8 | class-skew | class-cores2a | class-cores8a | mixed | mixed-cores2 | mixed-cores6 | mixed-cores8 | mixed-cores2a | mixed-cores8a | deadlines | duration | duration-mislabeled |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fifo | 0.69 = (short) | 0.52 = (short) | 0.75 = (short) | 0.79 = (short) | 0.68 = (short) | 0.52 (short) | 0.80 (short) | 0.68 (tight) | 0.51 (tight) | 0.75 (tight) | 0.79 (tight) | 0.52 (tight) | 0.79 (tight) | 0.71 = (tight) | 0.70 = (short) | 0.70 = (short) |
| fifo+rx | 0.68 = (short) | 0.52 = (short) | 0.75 = (short) | 0.79 = (short) | 0.68 = (short) |  |  | 0.68 (tight) | 0.51 (tight) | 0.75 (tight) | 0.79 (tight) |  |  | 0.72 = (tight) | 0.70 = (short) | 0.70 = (short) |
| prio | 0.85 = (batch) | 0.75 = (batch) | 0.88 = (batch) | 0.90 = (batch) | 0.85 = (batch) |  |  | 0.84 (batch) | 0.75 (batch) | 0.88 (batch) | 0.90 (batch) |  |  | 0.72 = (tight) | 0.70 = (short) | 0.70 = (short) |
| prio+rx | 0.84 = (batch) | 0.75 = (batch) | 0.88 = (batch) | 0.90 = (batch) | 0.84 = (batch) |  |  | 0.84 (batch) | 0.76 (batch) | 0.88 (batch) | 0.89 (batch) |  |  | 0.71 = (tight) | 0.69 = (short) | 0.69 = (short) |
| prio+cap | 0.84 = (batch) |  |  |  | 0.85 = (batch) |  |  | 0.84 (batch) |  |  |  |  |  | 0.71 = (tight) | 0.70 = (short) | 0.70 = (short) |
| prio+promote | 0.88 = (short) |  |  |  | 0.87 = (short) |  |  | 0.85 (bulk) |  |  |  |  |  |  | 0.70 = (short) | 0.70 = (short) |
| prio_edf | 0.84 = (batch) | 0.74 = (batch) | 0.88 = (batch) | 0.90 = (batch) | 0.85 = (batch) |  |  | 0.84 = (batch) | 0.75 = (batch) | 0.88 = (batch) | 0.90 = (batch) |  |  | 0.78 = (tight) | 0.70 = (short) | 0.70 = (short) |
| prio_edf+rx | 0.84 = (batch) | 0.74 = (batch) | 0.88 = (batch) | 0.90 = (batch) | 0.85 = (batch) |  |  | 0.84 = (batch) | 0.73 = (batch) | 0.87 = (batch) | 0.89 = (batch) |  |  | 0.93 = (tight) | 0.69 = (short) | 0.69 = (short) |
| prio_edf+cap | 0.84 = (batch) |  |  |  | 0.85 = (batch) |  |  | 0.84 = (batch) |  |  |  |  |  | 0.78 = (tight) | 0.70 = (short) | 0.70 = (short) |
| prio_edf+promote | 0.88 = (short) |  |  |  | 0.87 = (short) |  |  | 0.86 = (bulk) |  |  |  |  |  |  | 0.70 = (short) | 0.70 = (short) |
| hinted | 0.85 = (batch) | 0.75 = (batch) | 0.88 = (batch) | 0.90 = (batch) | 0.85 = (batch) | 0.76 (batch) | 0.89 (batch) | 0.84 = (batch) | 0.75 = (batch) | 0.88 = (batch) | 0.90 = (batch) | 0.75 (batch) | 0.90 (batch) | 0.78 = (tight) | 0.89 (long) | 0.88 (short) |
| hinted+rx | 0.84 = (batch) | 0.75 = (batch) | 0.87 = (batch) | 0.89 = (batch) | 0.85 = (batch) |  |  | 0.83 = (batch) | 0.74 = (batch) | 0.87 = (batch) | 0.89 = (batch) |  |  | 0.93 = (tight) | 0.90 (long) | 0.89 (long) |
| hinted+cap | 0.84 = (batch) |  |  |  | 0.85 = (batch) |  |  | 0.84 = (batch) |  |  |  |  |  | 0.78 = (tight) | 0.90 (long) | 0.87 (short) |
| hinted+promote | 0.88 = (short) |  |  |  | 0.87 = (short) |  |  | 0.86 = (bulk) |  |  |  |  |  |  | 0.90 (long) | 0.87 (short) |
| edf | 0.69 = (short) | 0.51 = (short) | 0.75 = (short) | 0.79 = (short) | 0.69 = (short) |  |  | 0.88 (bulk) | 0.83 (bulk) | 0.91 (tight) | 0.92 (bulk) |  |  | 0.78 = (tight) | 0.69 = (short) | 0.70 = (short) |
| edf+rx | 0.69 = (short) | 0.51 = (short) | 0.76 = (short) | 0.79 = (short) | 0.69 = (short) |  |  | 0.88 (bulk) | 0.81 (bulk) | 0.90 (bulk) | 0.92 (tight) |  |  | 0.93 = (tight) | 0.69 = (short) | 0.70 = (short) |
| edf+cap | 0.68 = (short) |  |  |  | 0.68 = (short) |  |  | 0.88 (bulk) |  |  |  |  |  | 0.78 = (tight) | 0.69 = (short) | 0.70 = (short) |
