# deadlines, session main

Deadline within one class, equal work: tight (due 50 us) and loose (due 500 us)

Kinds: tight 10 us, weight 0.2, hint HIGH:50:10, SLO 50 us; loose 10 us, weight 0.8, hint HIGH:500:10, SLO 500 us.
Server cores: 4; connections: 128.

## T1: SLO-load

Per repeat (search, DESIGN.md 8.1); median; binding kind (the kind beyond its SLO at the lowest failing level). Verdicts by the paired rule (ratios this / other per repeat).

| config | median | per repeat | binding | vs fifo | vs rung below | vs plain |
|---|---|---|---|---|---|---|
| fifo | 0.71 | 0.71, 0.71, 0.72 | tight |  |  |  |
| fifo+rx | 0.72 | 0.72, 0.71, 0.72 | tight | tie fifo (1.014, 1.000, 1.000) |  | tie fifo (1.014, 1.000, 1.000) |
| prio | 0.72 | 0.72, 0.72, 0.71 | tight | tie fifo (1.014, 1.014, 0.986) |  |  |
| prio+rx | 0.71 | 0.70, 0.71, 0.72 | tight | tie fifo (0.986, 1.000, 1.000) |  | tie prio (0.972, 0.986, 1.014) |
| prio+cap | 0.71 | 0.71, 0.72, 0.71 | tight | tie fifo (1.000, 1.014, 0.986) |  | tie prio (0.986, 1.000, 1.000) |
| prio_edf | 0.78 | 0.78, 0.78, 0.78 | tight | higher fifo (1.099, 1.099, 1.083) | higher prio (1.083, 1.083, 1.099) |  |
| prio_edf+rx | 0.93 | 0.93, 0.93, 0.93 | tight | higher fifo (1.310, 1.310, 1.292) |  | higher prio_edf (1.192, 1.192, 1.192) |
| prio_edf+cap | 0.78 | 0.78, 0.78, 0.77 | tight | higher fifo (1.099, 1.099, 1.069) |  | tie prio_edf (1.000, 1.000, 0.987) |
| hinted | 0.78 | 0.78, 0.78, 0.78 | tight | higher fifo (1.099, 1.099, 1.083) | tie prio_edf (1.000, 1.000, 1.000) |  |
| hinted+rx | 0.93 | 0.93, 0.93, 0.93 | tight | higher fifo (1.310, 1.310, 1.292) |  | higher hinted (1.192, 1.192, 1.192) |
| hinted+cap | 0.78 | 0.78, 0.78, 0.78 | tight | higher fifo (1.099, 1.099, 1.083) |  | tie hinted (1.000, 1.000, 1.000) |
| edf | 0.78 | 0.78, 0.78, 0.78 | tight | higher fifo (1.099, 1.099, 1.083) |  |  |
| edf+rx | 0.93 | 0.94, 0.93, 0.93 | tight | higher fifo (1.324, 1.310, 1.292) |  | higher edf (1.205, 1.192, 1.192) |
| edf+cap | 0.78 | 0.78, 0.78, 0.78 | tight | higher fifo (1.099, 1.099, 1.083) |  | tie edf (1.000, 1.000, 1.000) |

## T4: A/A pairs (identical by construction)

| metric | pair | verdict | ratios |
|---|---|---|---|
| SLO-load | fifo = prio | tie | 1.014, 1.014, 0.986 |
| p99 tight @0.50 | fifo = prio | tie | 1.000, 1.000, 1.033 |
| p99 tight @0.55 | fifo = prio | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.60 | fifo = prio | tie | 1.000, 1.000, 1.028 |
| p99 tight @0.65 | fifo = prio | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.70 | fifo = prio | tie | 1.000, 1.000, 0.979 |
| p99 tight @0.75 | fifo = prio | tie | 1.000, 0.982, 0.982 |
| p99 tight @0.80 | fifo = prio | tie | 0.987, 1.028, 1.042 |
| p99 tight @0.85 | fifo = prio | tie | 1.039, 0.981, 0.990 |
| p99 tight @0.90 | fifo = prio | inconclusive | 0.994, 0.902, 1.071 |
| p99 tight @0.95 | fifo = prio | inconclusive | 0.862, 1.190, 1.096 |
| p99 loose @0.50 | fifo = prio | tie | 1.033, 1.000, 1.033 |
| p99 loose @0.55 | fifo = prio | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.60 | fifo = prio | tie | 1.028, 1.000, 0.973 |
| p99 loose @0.65 | fifo = prio | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.70 | fifo = prio | tie | 1.000, 1.000, 0.979 |
| p99 loose @0.75 | fifo = prio | tie | 1.000, 0.983, 1.018 |
| p99 loose @0.80 | fifo = prio | tie | 1.000, 1.042, 1.014 |
| p99 loose @0.85 | fifo = prio | tie | 1.019, 0.990, 1.000 |
| p99 loose @0.90 | fifo = prio | inconclusive | 1.011, 0.898, 1.078 |
| p99 loose @0.95 | fifo = prio | inconclusive | 0.869, 1.180, 1.090 |
| SLO-load | fifo = prio+cap | tie | 1.000, 1.014, 0.986 |
| p99 tight @0.50 | fifo = prio+cap | tie | 1.000, 1.000, 1.033 |
| p99 tight @0.55 | fifo = prio+cap | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.60 | fifo = prio+cap | tie | 1.028, 1.000, 1.028 |
| p99 tight @0.65 | fifo = prio+cap | tie | 1.000, 1.000, 1.024 |
| p99 tight @0.70 | fifo = prio+cap | tie | 0.979, 0.979, 0.979 |
| p99 tight @0.75 | fifo = prio+cap | tie | 1.036, 1.000, 1.000 |
| p99 tight @0.80 | fifo = prio+cap | inconclusive | 0.987, 1.014, 1.056 |
| p99 tight @0.85 | fifo = prio+cap | inconclusive | 1.049, 0.935, 1.029 |
| p99 tight @0.90 | fifo = prio+cap | inconclusive | 1.050, 0.967, 1.143 |
| p99 tight @0.95 | fifo = prio+cap | higher | 3.164, 1.630, 1.754 |
| p99 loose @0.50 | fifo = prio+cap | tie | 1.000, 1.000, 1.033 |
| p99 loose @0.55 | fifo = prio+cap | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.60 | fifo = prio+cap | tie | 1.028, 1.000, 1.000 |
| p99 loose @0.65 | fifo = prio+cap | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.70 | fifo = prio+cap | tie | 0.979, 0.979, 1.000 |
| p99 loose @0.75 | fifo = prio+cap | tie | 1.018, 0.983, 1.036 |
| p99 loose @0.80 | fifo = prio+cap | tie | 1.000, 1.028, 1.014 |
| p99 loose @0.85 | fifo = prio+cap | inconclusive | 1.029, 0.971, 1.058 |
| p99 loose @0.90 | fifo = prio+cap | inconclusive | 1.067, 0.968, 1.163 |
| p99 loose @0.95 | fifo = prio+cap | higher | 3.179, 1.651, 1.753 |
| SLO-load | prio = prio+cap | tie | 0.986, 1.000, 1.000 |
| p99 tight @0.50 | prio = prio+cap | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.55 | prio = prio+cap | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.60 | prio = prio+cap | tie | 1.028, 1.000, 1.000 |
| p99 tight @0.65 | prio = prio+cap | tie | 1.000, 1.000, 1.024 |
| p99 tight @0.70 | prio = prio+cap | tie | 0.979, 0.979, 1.000 |
| p99 tight @0.75 | prio = prio+cap | tie | 1.036, 1.018, 1.018 |
| p99 tight @0.80 | prio = prio+cap | tie | 1.000, 0.986, 1.014 |
| p99 tight @0.85 | prio = prio+cap | tie | 1.009, 0.952, 1.039 |
| p99 tight @0.90 | prio = prio+cap | higher | 1.056, 1.072, 1.067 |
| p99 tight @0.95 | prio = prio+cap | higher | 3.672, 1.370, 1.600 |
| p99 loose @0.50 | prio = prio+cap | tie | 0.968, 1.000, 1.000 |
| p99 loose @0.55 | prio = prio+cap | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.60 | prio = prio+cap | tie | 1.000, 1.000, 1.028 |
| p99 loose @0.65 | prio = prio+cap | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.70 | prio = prio+cap | tie | 0.979, 0.979, 1.021 |
| p99 loose @0.75 | prio = prio+cap | tie | 1.018, 1.000, 1.018 |
| p99 loose @0.80 | prio = prio+cap | tie | 1.000, 0.987, 1.000 |
| p99 loose @0.85 | prio = prio+cap | inconclusive | 1.009, 0.981, 1.058 |
| p99 loose @0.90 | prio = prio+cap | higher | 1.056, 1.078, 1.078 |
| p99 loose @0.95 | prio = prio+cap | higher | 3.660, 1.399, 1.609 |
| SLO-load | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.50 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.55 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.60 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.65 | prio_edf = hinted | tie | 1.000, 1.028, 1.000 |
| p99 tight @0.70 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.75 | prio_edf = hinted | tie | 1.022, 1.000, 1.022 |
| p99 tight @0.80 | prio_edf = hinted | tie | 1.000, 1.019, 1.000 |
| p99 tight @0.85 | prio_edf = hinted | tie | 0.984, 1.000, 0.984 |
| p99 tight @0.90 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.95 | prio_edf = hinted | inconclusive | 0.981, 0.251, 1.127 |
| p99 loose @0.50 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.55 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.60 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.65 | prio_edf = hinted | tie | 1.000, 1.024, 1.000 |
| p99 loose @0.70 | prio_edf = hinted | tie | 1.000, 0.980, 1.000 |
| p99 loose @0.75 | prio_edf = hinted | tie | 1.017, 0.983, 1.017 |
| p99 loose @0.80 | prio_edf = hinted | tie | 0.975, 1.039, 1.026 |
| p99 loose @0.85 | prio_edf = hinted | tie | 0.957, 0.983, 0.968 |
| p99 loose @0.90 | prio_edf = hinted | inconclusive | 0.941, 1.000, 1.019 |
| p99 loose @0.95 | prio_edf = hinted | inconclusive | 0.997, 0.431, 1.066 |
| SLO-load | prio_edf = edf | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.50 | prio_edf = edf | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.55 | prio_edf = edf | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.60 | prio_edf = edf | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.65 | prio_edf = edf | tie | 1.028, 1.000, 1.000 |
| p99 tight @0.70 | prio_edf = edf | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.75 | prio_edf = edf | tie | 1.000, 1.000, 1.022 |
| p99 tight @0.80 | prio_edf = edf | tie | 0.964, 1.037, 0.982 |
| p99 tight @0.85 | prio_edf = edf | tie | 0.984, 1.000, 1.000 |
| p99 tight @0.90 | prio_edf = edf | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.95 | prio_edf = edf | inconclusive | 1.274, 0.259, 0.553 |
| p99 loose @0.50 | prio_edf = edf | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.55 | prio_edf = edf | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.60 | prio_edf = edf | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.65 | prio_edf = edf | tie | 1.000, 1.024, 1.000 |
| p99 loose @0.70 | prio_edf = edf | tie | 1.000, 0.980, 1.000 |
| p99 loose @0.75 | prio_edf = edf | tie | 0.983, 1.017, 1.000 |
| p99 loose @0.80 | prio_edf = edf | inconclusive | 0.962, 1.052, 1.026 |
| p99 loose @0.85 | prio_edf = edf | inconclusive | 0.906, 0.983, 1.065 |
| p99 loose @0.90 | prio_edf = edf | inconclusive | 1.083, 1.027, 1.092 |
| p99 loose @0.95 | prio_edf = edf | inconclusive | 1.107, 0.443, 0.785 |
| SLO-load | hinted = edf | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.50 | hinted = edf | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.55 | hinted = edf | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.60 | hinted = edf | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.65 | hinted = edf | tie | 1.028, 0.973, 1.000 |
| p99 tight @0.70 | hinted = edf | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.75 | hinted = edf | tie | 0.979, 1.000, 1.000 |
| p99 tight @0.80 | hinted = edf | tie | 0.964, 1.018, 0.982 |
| p99 tight @0.85 | hinted = edf | tie | 1.000, 1.000, 1.016 |
| p99 tight @0.90 | hinted = edf | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.95 | hinted = edf | inconclusive | 1.298, 1.033, 0.491 |
| p99 loose @0.50 | hinted = edf | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.55 | hinted = edf | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.60 | hinted = edf | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.65 | hinted = edf | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.70 | hinted = edf | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.75 | hinted = edf | tie | 0.967, 1.034, 0.984 |
| p99 loose @0.80 | hinted = edf | tie | 0.987, 1.012, 1.000 |
| p99 loose @0.85 | hinted = edf | inconclusive | 0.946, 1.000, 1.100 |
| p99 loose @0.90 | hinted = edf | inconclusive | 1.150, 1.027, 1.071 |
| p99 loose @0.95 | hinted = edf | inconclusive | 1.110, 1.029, 0.736 |
| SLO-load | fifo+rx = prio+rx | tie | 0.972, 1.000, 1.000 |
| p99 tight @0.50 | fifo+rx = prio+rx | tie | 1.000, 1.000, 0.968 |
| p99 tight @0.55 | fifo+rx = prio+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.60 | fifo+rx = prio+rx | tie | 1.000, 1.000, 0.973 |
| p99 tight @0.65 | fifo+rx = prio+rx | tie | 1.000, 0.976, 1.000 |
| p99 tight @0.70 | fifo+rx = prio+rx | tie | 0.979, 1.043, 1.000 |
| p99 tight @0.75 | fifo+rx = prio+rx | tie | 1.035, 1.036, 0.983 |
| p99 tight @0.80 | fifo+rx = prio+rx | tie | 0.961, 0.974, 1.042 |
| p99 tight @0.85 | fifo+rx = prio+rx | tie | 1.009, 1.027, 0.972 |
| p99 tight @0.90 | fifo+rx = prio+rx | tie | 0.995, 1.046, 1.000 |
| p99 tight @0.95 | fifo+rx = prio+rx | inconclusive | 1.505, 1.249, 1.036 |
| p99 loose @0.50 | fifo+rx = prio+rx | tie | 1.000, 1.000, 0.968 |
| p99 loose @0.55 | fifo+rx = prio+rx | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.60 | fifo+rx = prio+rx | tie | 1.000, 1.000, 0.973 |
| p99 loose @0.65 | fifo+rx = prio+rx | tie | 1.000, 0.976, 1.000 |
| p99 loose @0.70 | fifo+rx = prio+rx | tie | 0.979, 1.000, 1.021 |
| p99 loose @0.75 | fifo+rx = prio+rx | tie | 1.035, 1.018, 1.000 |
| p99 loose @0.80 | fifo+rx = prio+rx | tie | 0.961, 0.974, 1.028 |
| p99 loose @0.85 | fifo+rx = prio+rx | tie | 1.018, 1.000, 0.991 |
| p99 loose @0.90 | fifo+rx = prio+rx | tie | 0.974, 1.046, 1.000 |
| p99 loose @0.95 | fifo+rx = prio+rx | inconclusive | 1.506, 1.252, 1.037 |
| SLO-load | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.50 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.55 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.60 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.65 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.70 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.75 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.80 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.85 | prio_edf+rx = hinted+rx | tie | 1.027, 1.000, 0.974 |
| p99 tight @0.90 | prio_edf+rx = hinted+rx | tie | 1.026, 1.000, 1.026 |
| p99 tight @0.95 | prio_edf+rx = hinted+rx | inconclusive | 1.131, 0.849, 0.973 |
| p99 loose @0.50 | prio_edf+rx = hinted+rx | tie | 1.000, 1.032, 1.032 |
| p99 loose @0.55 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.60 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.65 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.70 | prio_edf+rx = hinted+rx | tie | 1.000, 0.981, 1.019 |
| p99 loose @0.75 | prio_edf+rx = hinted+rx | tie | 1.000, 1.015, 1.000 |
| p99 loose @0.80 | prio_edf+rx = hinted+rx | tie | 1.000, 0.978, 0.967 |
| p99 loose @0.85 | prio_edf+rx = hinted+rx | inconclusive | 1.063, 0.918, 1.038 |
| p99 loose @0.90 | prio_edf+rx = hinted+rx | inconclusive | 1.009, 1.033, 1.090 |
| p99 loose @0.95 | prio_edf+rx = hinted+rx | inconclusive | 1.072, 0.914, 0.988 |
| SLO-load | prio_edf+rx = edf+rx | tie | 1.011, 1.000, 1.000 |
| p99 tight @0.50 | prio_edf+rx = edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.55 | prio_edf+rx = edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.60 | prio_edf+rx = edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.65 | prio_edf+rx = edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.70 | prio_edf+rx = edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.75 | prio_edf+rx = edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.80 | prio_edf+rx = edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.85 | prio_edf+rx = edf+rx | tie | 1.027, 1.000, 1.000 |
| p99 tight @0.90 | prio_edf+rx = edf+rx | tie | 1.000, 1.000, 1.026 |
| p99 tight @0.95 | prio_edf+rx = edf+rx | inconclusive | 1.600, 1.215, 1.016 |
| p99 loose @0.50 | prio_edf+rx = edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.55 | prio_edf+rx = edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.60 | prio_edf+rx = edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.65 | prio_edf+rx = edf+rx | tie | 1.000, 1.023, 1.000 |
| p99 loose @0.70 | prio_edf+rx = edf+rx | tie | 0.981, 0.981, 1.019 |
| p99 loose @0.75 | prio_edf+rx = edf+rx | tie | 1.000, 1.031, 1.031 |
| p99 loose @0.80 | prio_edf+rx = edf+rx | inconclusive | 0.966, 0.946, 0.967 |
| p99 loose @0.85 | prio_edf+rx = edf+rx | inconclusive | 1.047, 0.904, 1.015 |
| p99 loose @0.90 | prio_edf+rx = edf+rx | tie | 1.017, 1.000, 1.009 |
| p99 loose @0.95 | prio_edf+rx = edf+rx | inconclusive | 1.339, 1.121, 1.021 |
| SLO-load | hinted+rx = edf+rx | tie | 1.011, 1.000, 1.000 |
| p99 tight @0.50 | hinted+rx = edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.55 | hinted+rx = edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.60 | hinted+rx = edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.65 | hinted+rx = edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.70 | hinted+rx = edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.75 | hinted+rx = edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.80 | hinted+rx = edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.85 | hinted+rx = edf+rx | tie | 1.000, 1.000, 1.027 |
| p99 tight @0.90 | hinted+rx = edf+rx | tie | 0.975, 1.000, 1.000 |
| p99 tight @0.95 | hinted+rx = edf+rx | inconclusive | 1.415, 1.432, 1.044 |
| p99 loose @0.50 | hinted+rx = edf+rx | tie | 1.000, 0.969, 0.969 |
| p99 loose @0.55 | hinted+rx = edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.60 | hinted+rx = edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.65 | hinted+rx = edf+rx | tie | 1.000, 1.023, 1.000 |
| p99 loose @0.70 | hinted+rx = edf+rx | tie | 0.981, 1.000, 1.000 |
| p99 loose @0.75 | hinted+rx = edf+rx | tie | 1.000, 1.015, 1.031 |
| p99 loose @0.80 | hinted+rx = edf+rx | tie | 0.966, 0.967, 1.000 |
| p99 loose @0.85 | hinted+rx = edf+rx | tie | 0.985, 0.985, 0.978 |
| p99 loose @0.90 | hinted+rx = edf+rx | inconclusive | 1.008, 0.969, 0.925 |
| p99 loose @0.95 | hinted+rx = edf+rx | inconclusive | 1.249, 1.227, 1.033 |
| SLO-load | prio_edf+cap = hinted+cap | tie | 1.000, 1.000, 1.013 |
| p99 tight @0.50 | prio_edf+cap = hinted+cap | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.55 | prio_edf+cap = hinted+cap | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.60 | prio_edf+cap = hinted+cap | tie | 1.000, 0.970, 1.000 |
| p99 tight @0.65 | prio_edf+cap = hinted+cap | tie | 1.000, 1.000, 1.028 |
| p99 tight @0.70 | prio_edf+cap = hinted+cap | tie | 1.000, 1.025, 1.000 |
| p99 tight @0.75 | prio_edf+cap = hinted+cap | tie | 1.022, 1.022, 1.000 |
| p99 tight @0.80 | prio_edf+cap = hinted+cap | tie | 1.000, 1.000, 0.964 |
| p99 tight @0.85 | prio_edf+cap = hinted+cap | tie | 1.032, 0.984, 1.000 |
| p99 tight @0.90 | prio_edf+cap = hinted+cap | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.95 | prio_edf+cap = hinted+cap | inconclusive | 0.175, 1.847, 0.908 |
| p99 loose @0.50 | prio_edf+cap = hinted+cap | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.55 | prio_edf+cap = hinted+cap | tie | 1.029, 1.000, 1.000 |
| p99 loose @0.60 | prio_edf+cap = hinted+cap | tie | 1.000, 0.974, 1.000 |
| p99 loose @0.65 | prio_edf+cap = hinted+cap | tie | 1.000, 1.000, 1.024 |
| p99 loose @0.70 | prio_edf+cap = hinted+cap | tie | 1.020, 1.020, 0.980 |
| p99 loose @0.75 | prio_edf+cap = hinted+cap | tie | 1.000, 1.000, 0.984 |
| p99 loose @0.80 | prio_edf+cap = hinted+cap | tie | 1.000, 1.013, 0.962 |
| p99 loose @0.85 | prio_edf+cap = hinted+cap | inconclusive | 1.096, 0.891, 1.018 |
| p99 loose @0.90 | prio_edf+cap = hinted+cap | inconclusive | 0.854, 0.990, 0.959 |
| p99 loose @0.95 | prio_edf+cap = hinted+cap | inconclusive | 0.398, 1.872, 0.905 |
| SLO-load | prio_edf+cap = edf+cap | tie | 1.000, 1.000, 1.013 |
| p99 tight @0.50 | prio_edf+cap = edf+cap | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.55 | prio_edf+cap = edf+cap | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.60 | prio_edf+cap = edf+cap | tie | 1.000, 1.000, 1.031 |
| p99 tight @0.65 | prio_edf+cap = edf+cap | tie | 1.000, 1.000, 1.028 |
| p99 tight @0.70 | prio_edf+cap = edf+cap | tie | 1.000, 1.025, 1.025 |
| p99 tight @0.75 | prio_edf+cap = edf+cap | tie | 1.022, 0.978, 1.000 |
| p99 tight @0.80 | prio_edf+cap = edf+cap | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.85 | prio_edf+cap = edf+cap | tie | 1.016, 1.000, 1.016 |
| p99 tight @0.90 | prio_edf+cap = edf+cap | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.95 | prio_edf+cap = edf+cap | inconclusive | 0.587, 1.018, 0.683 |
| p99 loose @0.50 | prio_edf+cap = edf+cap | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.55 | prio_edf+cap = edf+cap | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.60 | prio_edf+cap = edf+cap | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.65 | prio_edf+cap = edf+cap | tie | 0.977, 0.977, 1.024 |
| p99 loose @0.70 | prio_edf+cap = edf+cap | tie | 1.041, 1.020, 1.020 |
| p99 loose @0.75 | prio_edf+cap = edf+cap | tie | 1.017, 0.967, 1.000 |
| p99 loose @0.80 | prio_edf+cap = edf+cap | tie | 1.026, 0.987, 0.987 |
| p99 loose @0.85 | prio_edf+cap = edf+cap | inconclusive | 1.061, 0.914, 1.044 |
| p99 loose @0.90 | prio_edf+cap = edf+cap | inconclusive | 0.991, 1.015, 0.940 |
| p99 loose @0.95 | prio_edf+cap = edf+cap | inconclusive | 0.585, 1.019, 0.689 |
| SLO-load | hinted+cap = edf+cap | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.50 | hinted+cap = edf+cap | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.55 | hinted+cap = edf+cap | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.60 | hinted+cap = edf+cap | tie | 1.000, 1.031, 1.031 |
| p99 tight @0.65 | hinted+cap = edf+cap | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.70 | hinted+cap = edf+cap | tie | 1.000, 1.000, 1.025 |
| p99 tight @0.75 | hinted+cap = edf+cap | tie | 1.000, 0.957, 1.000 |
| p99 tight @0.80 | hinted+cap = edf+cap | tie | 1.000, 1.000, 1.038 |
| p99 tight @0.85 | hinted+cap = edf+cap | tie | 0.985, 1.016, 1.016 |
| p99 tight @0.90 | hinted+cap = edf+cap | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.95 | hinted+cap = edf+cap | inconclusive | 3.347, 0.551, 0.752 |
| p99 loose @0.50 | hinted+cap = edf+cap | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.55 | hinted+cap = edf+cap | tie | 0.971, 1.000, 1.000 |
| p99 loose @0.60 | hinted+cap = edf+cap | tie | 1.000, 1.027, 1.000 |
| p99 loose @0.65 | hinted+cap = edf+cap | tie | 0.977, 0.977, 1.000 |
| p99 loose @0.70 | hinted+cap = edf+cap | tie | 1.020, 1.000, 1.041 |
| p99 loose @0.75 | hinted+cap = edf+cap | tie | 1.017, 0.967, 1.016 |
| p99 loose @0.80 | hinted+cap = edf+cap | tie | 1.026, 0.975, 1.027 |
| p99 loose @0.85 | hinted+cap = edf+cap | tie | 0.968, 1.026, 1.026 |
| p99 loose @0.90 | hinted+cap = edf+cap | inconclusive | 1.161, 1.025, 0.981 |
| p99 loose @0.95 | hinted+cap = edf+cap | inconclusive | 1.470, 0.545, 0.761 |

A/A noise range on SLO-load: none (no pair called different). On p99: x1.078 at 0.90, x3.672 at 0.95.

## T2: rho = 0.80

Medians of repeats: p99 and mean latency (us), served = answered / sent.

| config | tight p99 | tight mean | tight served | loose p99 | loose mean | loose served |
|---|---|---|---|---|---|---|
| fifo | 72 | 26.3 | 100.00% | 73 | 26.3 | 100.00% |
| prio | 74 | 26.4 | 100.00% | 74 | 26.4 | 100.00% |
| prio_edf | 55 | 24.0 | 100.00% | 78 | 27.0 | 100.00% |
| hinted | 55 | 24.0 | 100.00% | 80 | 27.0 | 100.00% |
| edf | 54 | 24.0 | 100.00% | 80 | 27.0 | 100.00% |
| fifo+rx | 76 | 26.6 | 100.00% | 76 | 26.6 | 100.00% |
| prio+rx | 75 | 26.5 | 100.00% | 74 | 26.5 | 100.00% |
| prio_edf+rx | 36 | 22.6 | 100.00% | 90 | 27.6 | 100.00% |
| hinted+rx | 36 | 22.6 | 100.00% | 89 | 27.6 | 100.00% |
| edf+rx | 36 | 22.6 | 100.00% | 87 | 27.5 | 100.00% |
| prio+cap | 74 | 26.4 | 100.00% | 74 | 26.5 | 100.00% |
| prio_edf+cap | 55 | 24.1 | 100.00% | 78 | 27.0 | 100.00% |
| hinted+cap | 54 | 24.0 | 100.00% | 78 | 27.0 | 100.00% |
| edf+cap | 55 | 24.0 | 100.00% | 78 | 27.0 | 100.00% |

## T2: rho = 0.90

Medians of repeats: p99 and mean latency (us), served = answered / sent.

| config | tight p99 | tight mean | tight served | loose p99 | loose mean | loose served |
|---|---|---|---|---|---|---|
| fifo | 180 | 39.9 | 100.00% | 178 | 39.8 | 100.00% |
| prio | 179 | 39.9 | 100.00% | 179 | 39.9 | 100.00% |
| prio_edf | 70 | 30.6 | 100.00% | 207 | 42.5 | 100.00% |
| hinted | 70 | 30.6 | 100.00% | 211 | 42.8 | 100.00% |
| edf | 70 | 30.9 | 100.00% | 226 | 43.7 | 100.00% |
| fifo+rx | 194 | 42.3 | 100.00% | 196 | 42.3 | 100.00% |
| prio+rx | 198 | 42.2 | 100.00% | 199 | 42.2 | 100.00% |
| prio_edf+rx | 39 | 24.4 | 100.00% | 234 | 47.6 | 100.00% |
| hinted+rx | 40 | 24.5 | 100.00% | 254 | 48.0 | 100.00% |
| edf+rx | 40 | 24.4 | 100.00% | 238 | 47.6 | 100.00% |
| prio+cap | 189 | 41.1 | 100.00% | 190 | 41.1 | 100.00% |
| prio_edf+cap | 70 | 30.9 | 100.00% | 218 | 43.5 | 100.00% |
| hinted+cap | 70 | 30.7 | 100.00% | 204 | 42.9 | 100.00% |
| edf+cap | 70 | 30.7 | 100.00% | 209 | 42.9 | 100.00% |

## Secondary: each kind's p99 per sweep level, paired rule

H = higher p99 (worse), L = lower, T = tie, I = inconclusive; * = noise-limited.

| comparison | kind | 0.50 | 0.55 | 0.60 | 0.65 | 0.70 | 0.75 | 0.80 | 0.85 | 0.90 | 0.95 | 1.00 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fifo+rx vs fifo fifo | tight | T | T | T | T | T | T | I | I | H | H* | - |
| fifo+rx vs fifo fifo | loose | T | T | T | T | T | T | I | I | I | H* | - |
| fifo+rx vs plain fifo | tight | T | T | T | T | T | T | I | I | H | H* | - |
| fifo+rx vs plain fifo | loose | T | T | T | T | T | T | I | I | I | H* | - |
| prio vs fifo fifo | tight | T | T | T | T | T | T | T | T | I | I | - |
| prio vs fifo fifo | loose | T | T | T | T | T | T | T | T | I | I | - |
| prio+rx vs fifo fifo | tight | T | T | T | T | T | I | I | I | H | H* | - |
| prio+rx vs fifo fifo | loose | T | T | T | T | T | I | T | I | H | H* | - |
| prio+rx vs plain prio | tight | T | T | T | T | T | I | T | I | H | H* | - |
| prio+rx vs plain prio | loose | T | T | T | T | T | I | T | I | H | H* | - |
| prio+cap vs fifo fifo | tight | T | T | T | T | T | T | I | I | I | H* | - |
| prio+cap vs fifo fifo | loose | T | T | T | T | T | T | T | I | I | H* | - |
| prio+cap vs plain prio | tight | T | T | T | T | T | T | T | T | H* | H* | - |
| prio+cap vs plain prio | loose | T | T | T | T | T | T | T | I | H* | H* | - |
| prio_edf vs fifo fifo | tight | T | L | L | L | L | L | L | L | L | I | - |
| prio_edf vs fifo fifo | loose | T | T | I | T | I | I | H | H | H | H* | - |
| prio_edf vs rung below prio | tight | I | L | L | L | L | L | L | L | L | I | - |
| prio_edf vs rung below prio | loose | T | T | I | T | I | I | I | H | H | H* | - |
| prio_edf+rx vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | I | - |
| prio_edf+rx vs fifo fifo | loose | T | H | H | H | H | H | H | H | H | H* | - |
| prio_edf+rx vs plain prio_edf | tight | T | T | L | L | L | L | L | L | L | I | - |
| prio_edf+rx vs plain prio_edf | loose | T | T | T | I | I | H | H | H | H | I | - |
| prio_edf+cap vs fifo fifo | tight | T | L | L | L | L | L | L | L | L | H* | - |
| prio_edf+cap vs fifo fifo | loose | T | T | I | T | T | H | H | H | H | H* | - |
| prio_edf+cap vs plain prio_edf | tight | T | T | T | T | T | T | T | T | T | I | - |
| prio_edf+cap vs plain prio_edf | loose | T | T | T | T | T | T | T | I | I | I | - |
| hinted vs fifo fifo | tight | T | L | L | L | L | L | L | L | L | L* | - |
| hinted vs fifo fifo | loose | T | T | I | T | T | I | I | H | H | H* | - |
| hinted vs rung below prio_edf | tight | T | T | T | T | T | T | T | T | T | I | - |
| hinted vs rung below prio_edf | loose | T | T | T | T | T | T | T | T | I | I | - |
| hinted+rx vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | I | - |
| hinted+rx vs fifo fifo | loose | I | H | H | H | H | H | H | H | H | H* | - |
| hinted+rx vs plain hinted | tight | T | T | L | L | L | L | L | L | L | H* | - |
| hinted+rx vs plain hinted | loose | T | T | T | I | H | H | H | H | H | H* | - |
| hinted+cap vs fifo fifo | tight | T | L | L | L | L | L | L | L | L | I | - |
| hinted+cap vs fifo fifo | loose | T | I | I | T | I | H | I | H | H | I | - |
| hinted+cap vs plain hinted | tight | T | T | T | T | T | T | T | T | T | I | - |
| hinted+cap vs plain hinted | loose | T | T | T | T | T | I | I | I | I | I | - |
| edf vs fifo fifo | tight | T | L | L | L | L | L | L | L | L | L* | - |
| edf vs fifo fifo | loose | T | T | I | T | T | I | I | I | H | H* | - |
| edf+rx vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | H* | - |
| edf+rx vs fifo fifo | loose | T | H | H | H | H | H | H | H | H | H* | - |
| edf+rx vs plain edf | tight | T | T | L | L | L | L | L | L | L | H | - |
| edf+rx vs plain edf | loose | T | T | T | I | I | H | H | I | I | H* | - |
| edf+cap vs fifo fifo | tight | T | L | L | L | L | L | L | L | L | H* | - |
| edf+cap vs fifo fifo | loose | T | T | I | T | H | I | H | H | H | H* | - |
| edf+cap vs plain edf | tight | T | T | T | T | T | T | T | T | T | H* | - |
| edf+cap vs plain edf | loose | T | T | T | T | T | T | I | I | I | H* | - |

## Collapsed or failed levels (counted as failures)

| config | repeat | phase | rho | what |
|---|---|---|---|---|
| edf | 0 | search | 1.00 | collapse |
| edf | 0 | sweep | 1.00 | collapse |
| edf | 1 | search | 1.00 | collapse |
| edf | 1 | sweep | 1.00 | collapse |
| edf | 2 | search | 1.00 | collapse |
| edf | 2 | sweep | 1.00 | collapse |
| edf+cap | 0 | search | 1.00 | collapse |
| edf+cap | 0 | sweep | 1.00 | collapse |
| edf+cap | 1 | search | 1.00 | collapse |
| edf+cap | 1 | sweep | 1.00 | collapse |
| edf+cap | 2 | search | 1.00 | collapse |
| edf+cap | 2 | sweep | 1.00 | collapse |
| edf+rx | 0 | search | 1.00 | collapse |
| edf+rx | 0 | search | 0.97 | collapse |
| edf+rx | 0 | sweep | 1.00 | collapse |
| edf+rx | 1 | search | 1.00 | collapse |
| edf+rx | 1 | sweep | 1.00 | collapse |
| edf+rx | 2 | search | 1.00 | collapse |
| edf+rx | 2 | search | 0.97 | collapse |
| edf+rx | 2 | sweep | 1.00 | collapse |
| fifo | 0 | search | 1.00 | collapse |
| fifo | 0 | sweep | 1.00 | collapse |
| fifo | 1 | search | 1.00 | collapse |
| fifo | 1 | sweep | 1.00 | collapse |
| fifo | 2 | search | 1.00 | collapse |
| fifo | 2 | sweep | 1.00 | collapse |
| fifo+rx | 0 | search | 1.00 | collapse |
| fifo+rx | 0 | sweep | 1.00 | collapse |
| fifo+rx | 1 | search | 1.00 | collapse |
| fifo+rx | 1 | sweep | 1.00 | collapse |
| fifo+rx | 2 | search | 1.00 | collapse |
| fifo+rx | 2 | sweep | 1.00 | collapse |
| hinted | 0 | search | 1.00 | collapse |
| hinted | 0 | sweep | 1.00 | collapse |
| hinted | 1 | search | 1.00 | collapse |
| hinted | 1 | sweep | 1.00 | collapse |
| hinted | 2 | search | 1.00 | collapse |
| hinted | 2 | sweep | 1.00 | collapse |
| hinted+cap | 0 | search | 1.00 | collapse |
| hinted+cap | 0 | sweep | 1.00 | collapse |
| hinted+cap | 1 | search | 1.00 | collapse |
| hinted+cap | 1 | sweep | 1.00 | collapse |
| hinted+cap | 2 | search | 1.00 | collapse |
| hinted+cap | 2 | sweep | 1.00 | collapse |
| hinted+rx | 0 | search | 1.00 | collapse |
| hinted+rx | 0 | sweep | 1.00 | collapse |
| hinted+rx | 1 | search | 1.00 | collapse |
| hinted+rx | 1 | search | 0.97 | collapse |
| hinted+rx | 1 | sweep | 1.00 | collapse |
| hinted+rx | 2 | search | 1.00 | collapse |
| hinted+rx | 2 | search | 0.97 | collapse |
| hinted+rx | 2 | sweep | 1.00 | collapse |
| prio | 0 | search | 1.00 | collapse |
| prio | 0 | sweep | 1.00 | collapse |
| prio | 1 | search | 1.00 | collapse |
| prio | 1 | sweep | 1.00 | collapse |
| prio | 2 | search | 1.00 | collapse |
| prio | 2 | sweep | 1.00 | collapse |
| prio+cap | 0 | search | 1.00 | collapse |
| prio+cap | 0 | sweep | 1.00 | collapse |
| prio+cap | 1 | search | 1.00 | collapse |
| prio+cap | 1 | sweep | 1.00 | collapse |
| prio+cap | 2 | search | 1.00 | collapse |
| prio+cap | 2 | sweep | 1.00 | collapse |
| prio+rx | 0 | search | 1.00 | collapse |
| prio+rx | 0 | sweep | 1.00 | collapse |
| prio+rx | 1 | search | 1.00 | collapse |
| prio+rx | 1 | sweep | 1.00 | collapse |
| prio+rx | 2 | search | 1.00 | collapse |
| prio+rx | 2 | sweep | 1.00 | collapse |
| prio_edf | 0 | search | 1.00 | collapse |
| prio_edf | 0 | sweep | 1.00 | collapse |
| prio_edf | 1 | search | 1.00 | collapse |
| prio_edf | 1 | sweep | 1.00 | collapse |
| prio_edf | 2 | search | 1.00 | collapse |
| prio_edf | 2 | sweep | 1.00 | collapse |
| prio_edf+cap | 0 | search | 1.00 | collapse |
| prio_edf+cap | 0 | sweep | 1.00 | collapse |
| prio_edf+cap | 1 | search | 1.00 | collapse |
| prio_edf+cap | 1 | sweep | 1.00 | collapse |
| prio_edf+cap | 2 | search | 1.00 | collapse |
| prio_edf+cap | 2 | sweep | 1.00 | collapse |
| prio_edf+rx | 0 | search | 1.00 | collapse |
| prio_edf+rx | 0 | search | 0.97 | collapse |
| prio_edf+rx | 0 | sweep | 1.00 | collapse |
| prio_edf+rx | 1 | search | 1.00 | collapse |
| prio_edf+rx | 1 | search | 0.97 | collapse |
| prio_edf+rx | 1 | sweep | 1.00 | collapse |
| prio_edf+rx | 2 | search | 1.00 | collapse |
| prio_edf+rx | 2 | search | 0.97 | collapse |
| prio_edf+rx | 2 | sweep | 1.00 | collapse |

## F3: served fraction per class and the overflow list (deadlines, rho >= 0.9)

Median of repeats. rq_overflow / hinted_overflow: threads readied into the overflow list during the level (the 32-slot ring was full).

| config | rho | HIGH served | rq_overflow | hinted_overflow |
|---|---|---|---|---|
| fifo | 0.90 | 1.000 | 1779 | 1779 |
| fifo | 0.95 | 1.000 | 47711 | 47695 |
| fifo | 1.00 | 0.947 | 1355262 | 1350388 |
| prio | 0.90 | 1.000 | 1584 | 1584 |
| prio | 0.95 | 1.000 | 75691 | 75675 |
| prio | 1.00 | 0.943 | 1495193 | 1490265 |
| prio_edf | 0.90 | 1.000 | 823 | 823 |
| prio_edf | 0.95 | 1.000 | 66513 | 66502 |
| prio_edf | 1.00 | 0.939 | 0 | 0 |
| hinted | 0.90 | 1.000 | 1525 | 1525 |
| hinted | 0.95 | 1.000 | 86623 | 86598 |
| hinted | 1.00 | 0.941 | 0 | 0 |
| edf | 0.90 | 1.000 | 1800 | 1799 |
| edf | 0.95 | 1.000 | 78676 | 78664 |
| edf | 1.00 | 0.942 | 1 | 1 |
| fifo+rx | 0.90 | 1.000 | 2378 | 2376 |
| fifo+rx | 0.95 | 1.000 | 147800 | 147746 |
| fifo+rx | 1.00 | 0.948 | 1356204 | 1351361 |
| prio+rx | 0.90 | 1.000 | 3348 | 3348 |
| prio+rx | 0.95 | 1.000 | 223555 | 223484 |
| prio+rx | 1.00 | 0.942 | 1497605 | 1492735 |
| prio_edf+rx | 0.90 | 1.000 | 1271 | 1269 |
| prio_edf+rx | 0.95 | 1.000 | 256196 | 256166 |
| prio_edf+rx | 1.00 | 0.941 | 0 | 0 |
| hinted+rx | 0.90 | 1.000 | 1869 | 1869 |
| hinted+rx | 0.95 | 1.000 | 279625 | 279595 |
| hinted+rx | 1.00 | 0.940 | 0 | 0 |
| edf+rx | 0.90 | 1.000 | 2085 | 2085 |
| edf+rx | 0.95 | 1.000 | 320275 | 320247 |
| edf+rx | 1.00 | 0.940 | 0 | 0 |
| prio+cap | 0.90 | 1.000 | 1756 | 1755 |
| prio+cap | 0.95 | 1.000 | 112427 | 112399 |
| prio+cap | 1.00 | 0.938 | 1486433 | 1481505 |
| prio_edf+cap | 0.90 | 1.000 | 2903 | 2901 |
| prio_edf+cap | 0.95 | 1.000 | 200053 | 199994 |
| prio_edf+cap | 1.00 | 0.938 | 1490996 | 1486115 |
| hinted+cap | 0.90 | 1.000 | 1698 | 1698 |
| hinted+cap | 0.95 | 1.000 | 159708 | 159657 |
| hinted+cap | 1.00 | 0.939 | 1485056 | 1480092 |
| edf+cap | 0.90 | 1.000 | 2814 | 2813 |
| edf+cap | 0.95 | 1.000 | 200416 | 200352 |
| edf+cap | 1.00 | 0.937 | 1493059 | 1488269 |

## Node pairs

Pairs per repeat: r0: C; r1: C; r2: C.
