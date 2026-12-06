# mixed, session main

Every hint given; class and deadline disagree (bulk is due before loose)

Kinds: tight 5 us, weight 0.2, hint HIGH:100:5, SLO 100 us; loose 5 us, weight 0.5, hint HIGH:500:5, SLO 500 us; bulk 50 us, weight 0.2, hint NORMAL:300:50, SLO 300 us; batch 50 us, weight 0.1, hint LOW:550:50, SLO 550 us.
Server cores: 4; connections: 128.

## T1: SLO-load

Per repeat (search, DESIGN.md 8.1); median; binding kind (the kind beyond its SLO at the lowest failing level). Verdicts by the paired rule (ratios this / other per repeat).

| config | median | per repeat | binding | vs fifo | vs rung below | vs plain |
|---|---|---|---|---|---|---|
| fifo | 0.68 | 0.68, 0.69, 0.68 | tight |  |  |  |
| fifo+rx | 0.68 | 0.68, 0.68, 0.69 | tight | tie fifo (1.000, 0.986, 1.015) |  | tie fifo (1.000, 0.986, 1.015) |
| prio | 0.84 | 0.84, 0.84, 0.85 | batch | higher fifo (1.235, 1.217, 1.250) |  |  |
| prio+rx | 0.84 | 0.85, 0.84, 0.84 | batch | higher fifo (1.250, 1.217, 1.235) |  | tie prio (1.012, 1.000, 0.988) |
| prio+cap | 0.84 | 0.85, 0.84, 0.83 | batch | higher fifo (1.250, 1.217, 1.221) |  | tie prio (1.012, 1.000, 0.976) |
| prio+promote | 0.85 | 0.85, 0.85, 0.85 | bulk | higher fifo (1.250, 1.232, 1.250) |  | tie prio (1.012, 1.012, 1.000) |
| prio_edf | 0.84 | 0.84, 0.84, 0.85 | batch | higher fifo (1.235, 1.217, 1.250) | tie prio (1.000, 1.000, 1.000) |  |
| prio_edf+rx | 0.84 | 0.84, 0.83, 0.84 | batch | higher fifo (1.235, 1.203, 1.235) |  | tie prio_edf (1.000, 0.988, 0.988) |
| prio_edf+cap | 0.84 | 0.84, 0.85, 0.84 | batch | higher fifo (1.235, 1.232, 1.235) |  | tie prio_edf (1.000, 1.012, 0.988) |
| prio_edf+promote | 0.86 | 0.86, 0.87, 0.86 | bulk | higher fifo (1.265, 1.261, 1.265) |  | tie prio_edf (1.024, 1.036, 1.012) |
| hinted | 0.84 | 0.84, 0.84, 0.84 | batch | higher fifo (1.235, 1.217, 1.235) | tie prio_edf (1.000, 1.000, 0.988) |  |
| hinted+rx | 0.83 | 0.83, 0.84, 0.83 | batch | higher fifo (1.221, 1.217, 1.221) |  | tie hinted (0.988, 1.000, 0.988) |
| hinted+cap | 0.84 | 0.84, 0.84, 0.84 | batch | higher fifo (1.235, 1.217, 1.235) |  | tie hinted (1.000, 1.000, 1.000) |
| hinted+promote | 0.86 | 0.87, 0.86, 0.86 | bulk | higher fifo (1.279, 1.246, 1.265) |  | tie hinted (1.036, 1.024, 1.024) |
| edf | 0.88 | 0.88, 0.88, 0.88 | bulk | higher fifo (1.294, 1.275, 1.294) |  |  |
| edf+rx | 0.88 | 0.88, 0.88, 0.88 | bulk | higher fifo (1.294, 1.275, 1.294) |  | tie edf (1.000, 1.000, 1.000) |
| edf+cap | 0.88 | 0.88, 0.88, 0.87 | bulk | higher fifo (1.294, 1.275, 1.279) |  | tie edf (1.000, 1.000, 0.989) |

## T4: A/A pairs (identical by construction)

| metric | pair | verdict | ratios |
|---|---|---|---|
| SLO-load | prio_edf = hinted | tie | 1.000, 1.000, 0.988 |
| p99 tight @0.50 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.55 | prio_edf = hinted | tie | 1.019, 0.981, 1.019 |
| p99 tight @0.60 | prio_edf = hinted | tie | 0.982, 0.982, 0.982 |
| p99 tight @0.65 | prio_edf = hinted | tie | 1.000, 0.984, 0.984 |
| p99 tight @0.70 | prio_edf = hinted | tie | 0.984, 1.016, 1.000 |
| p99 tight @0.75 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.80 | prio_edf = hinted | tie | 0.986, 1.000, 1.000 |
| p99 tight @0.85 | prio_edf = hinted | tie | 1.013, 1.000, 1.000 |
| p99 tight @0.90 | prio_edf = hinted | tie | 1.000, 1.012, 1.000 |
| p99 tight @0.95 | prio_edf = hinted | tie | 0.977, 1.000, 1.011 |
| p99 loose @0.50 | prio_edf = hinted | tie | 1.000, 0.980, 1.000 |
| p99 loose @0.55 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.60 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.65 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.70 | prio_edf = hinted | tie | 0.985, 1.015, 1.000 |
| p99 loose @0.75 | prio_edf = hinted | tie | 0.986, 1.000, 1.000 |
| p99 loose @0.80 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.85 | prio_edf = hinted | tie | 1.000, 1.000, 1.012 |
| p99 loose @0.90 | prio_edf = hinted | tie | 1.000, 1.000, 0.989 |
| p99 loose @0.95 | prio_edf = hinted | tie | 0.979, 1.011, 1.021 |
| p99 bulk @0.50 | prio_edf = hinted | tie | 1.010, 1.010, 1.000 |
| p99 bulk @0.55 | prio_edf = hinted | tie | 1.019, 1.009, 0.981 |
| p99 bulk @0.60 | prio_edf = hinted | tie | 0.983, 1.009, 1.000 |
| p99 bulk @0.65 | prio_edf = hinted | tie | 1.008, 0.977, 0.992 |
| p99 bulk @0.70 | prio_edf = hinted | tie | 0.986, 1.035, 1.007 |
| p99 bulk @0.75 | prio_edf = hinted | tie | 0.994, 1.012, 0.976 |
| p99 bulk @0.80 | prio_edf = hinted | tie | 0.990, 1.021, 1.010 |
| p99 bulk @0.85 | prio_edf = hinted | tie | 1.035, 0.987, 1.030 |
| p99 bulk @0.90 | prio_edf = hinted | tie | 0.990, 0.976, 1.021 |
| p99 bulk @0.95 | prio_edf = hinted | tie | 0.953, 1.023, 1.036 |
| p99 batch @0.50 | prio_edf = hinted | tie | 1.009, 0.981, 0.981 |
| p99 batch @0.55 | prio_edf = hinted | tie | 1.000, 1.009, 1.009 |
| p99 batch @0.60 | prio_edf = hinted | tie | 0.993, 1.015, 0.956 |
| p99 batch @0.65 | prio_edf = hinted | tie | 1.006, 0.982, 0.988 |
| p99 batch @0.70 | prio_edf = hinted | inconclusive | 1.000, 1.074, 1.015 |
| p99 batch @0.75 | prio_edf = hinted | inconclusive | 0.965, 0.989, 0.933 |
| p99 batch @0.80 | prio_edf = hinted | inconclusive | 1.008, 1.006, 1.059 |
| p99 batch @0.85 | prio_edf = hinted | inconclusive | 1.074, 0.992, 0.968 |
| p99 batch @0.90 | prio_edf = hinted | inconclusive | 0.888, 0.986, 1.061 |
| p99 batch @0.95 | prio_edf = hinted | inconclusive | 0.853, 0.905, 1.040 |
| SLO-load | prio_edf+rx = hinted+rx | tie | 0.988, 1.012, 0.988 |
| p99 tight @0.50 | prio_edf+rx = hinted+rx | tie | 0.979, 0.979, 1.021 |
| p99 tight @0.55 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.60 | prio_edf+rx = hinted+rx | tie | 0.982, 1.000, 1.000 |
| p99 tight @0.65 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.70 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.75 | prio_edf+rx = hinted+rx | tie | 1.000, 0.984, 1.000 |
| p99 tight @0.80 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.85 | prio_edf+rx = hinted+rx | tie | 1.000, 0.984, 1.000 |
| p99 tight @0.90 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.95 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 0.985 |
| p99 loose @0.50 | prio_edf+rx = hinted+rx | tie | 0.960, 0.980, 1.000 |
| p99 loose @0.55 | prio_edf+rx = hinted+rx | tie | 1.000, 1.019, 0.981 |
| p99 loose @0.60 | prio_edf+rx = hinted+rx | tie | 0.983, 1.018, 1.000 |
| p99 loose @0.65 | prio_edf+rx = hinted+rx | tie | 1.017, 0.984, 1.000 |
| p99 loose @0.70 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.75 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.80 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.85 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.90 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.95 | prio_edf+rx = hinted+rx | inconclusive | 0.987, 1.054, 0.974 |
| p99 bulk @0.50 | prio_edf+rx = hinted+rx | tie | 0.990, 0.990, 1.010 |
| p99 bulk @0.55 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 0.991 |
| p99 bulk @0.60 | prio_edf+rx = hinted+rx | tie | 0.967, 1.017, 0.991 |
| p99 bulk @0.65 | prio_edf+rx = hinted+rx | tie | 1.000, 0.992, 1.000 |
| p99 bulk @0.70 | prio_edf+rx = hinted+rx | tie | 0.993, 0.980, 0.993 |
| p99 bulk @0.75 | prio_edf+rx = hinted+rx | tie | 0.994, 0.970, 1.006 |
| p99 bulk @0.80 | prio_edf+rx = hinted+rx | tie | 0.985, 1.015, 0.979 |
| p99 bulk @0.85 | prio_edf+rx = hinted+rx | tie | 1.048, 1.000, 0.979 |
| p99 bulk @0.90 | prio_edf+rx = hinted+rx | tie | 0.975, 0.970, 0.990 |
| p99 bulk @0.95 | prio_edf+rx = hinted+rx | inconclusive | 0.987, 1.010, 0.946 |
| p99 batch @0.50 | prio_edf+rx = hinted+rx | tie | 0.972, 0.991, 1.000 |
| p99 batch @0.55 | prio_edf+rx = hinted+rx | inconclusive | 1.017, 0.983, 0.943 |
| p99 batch @0.60 | prio_edf+rx = hinted+rx | inconclusive | 0.938, 1.007, 1.000 |
| p99 batch @0.65 | prio_edf+rx = hinted+rx | tie | 1.030, 0.965, 0.952 |
| p99 batch @0.70 | prio_edf+rx = hinted+rx | tie | 0.958, 0.967, 0.958 |
| p99 batch @0.75 | prio_edf+rx = hinted+rx | inconclusive | 1.004, 0.948, 0.993 |
| p99 batch @0.80 | prio_edf+rx = hinted+rx | inconclusive | 0.987, 1.079, 0.954 |
| p99 batch @0.85 | prio_edf+rx = hinted+rx | inconclusive | 1.105, 0.966, 0.938 |
| p99 batch @0.90 | prio_edf+rx = hinted+rx | inconclusive | 0.956, 0.871, 1.136 |
| p99 batch @0.95 | prio_edf+rx = hinted+rx | inconclusive | 0.945, 1.508, 0.690 |
| SLO-load | prio_edf+cap = hinted+cap | tie | 1.000, 0.988, 1.000 |
| p99 tight @0.50 | prio_edf+cap = hinted+cap | tie | 1.000, 1.021, 1.000 |
| p99 tight @0.55 | prio_edf+cap = hinted+cap | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.60 | prio_edf+cap = hinted+cap | tie | 1.000, 0.982, 1.000 |
| p99 tight @0.65 | prio_edf+cap = hinted+cap | tie | 0.984, 1.000, 0.984 |
| p99 tight @0.70 | prio_edf+cap = hinted+cap | tie | 1.016, 0.984, 0.984 |
| p99 tight @0.75 | prio_edf+cap = hinted+cap | tie | 0.985, 0.985, 1.000 |
| p99 tight @0.80 | prio_edf+cap = hinted+cap | tie | 1.000, 1.014, 1.000 |
| p99 tight @0.85 | prio_edf+cap = hinted+cap | tie | 1.039, 0.987, 1.013 |
| p99 tight @0.90 | prio_edf+cap = hinted+cap | inconclusive | 0.913, 1.161, 1.250 |
| p99 tight @0.95 | prio_edf+cap = hinted+cap | inconclusive | 0.811, 0.820, 1.428 |
| p99 loose @0.50 | prio_edf+cap = hinted+cap | tie | 1.000, 1.020, 1.000 |
| p99 loose @0.55 | prio_edf+cap = hinted+cap | tie | 0.982, 1.000, 1.000 |
| p99 loose @0.60 | prio_edf+cap = hinted+cap | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.65 | prio_edf+cap = hinted+cap | tie | 0.984, 1.000, 1.000 |
| p99 loose @0.70 | prio_edf+cap = hinted+cap | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.75 | prio_edf+cap = hinted+cap | tie | 1.014, 0.986, 1.000 |
| p99 loose @0.80 | prio_edf+cap = hinted+cap | tie | 1.000, 1.000, 1.013 |
| p99 loose @0.85 | prio_edf+cap = hinted+cap | tie | 1.024, 0.988, 1.012 |
| p99 loose @0.90 | prio_edf+cap = hinted+cap | inconclusive | 0.842, 1.138, 1.264 |
| p99 loose @0.95 | prio_edf+cap = hinted+cap | inconclusive | 0.829, 0.822, 1.429 |
| p99 bulk @0.50 | prio_edf+cap = hinted+cap | tie | 1.000, 1.020, 0.980 |
| p99 bulk @0.55 | prio_edf+cap = hinted+cap | tie | 0.991, 0.982, 0.991 |
| p99 bulk @0.60 | prio_edf+cap = hinted+cap | tie | 0.991, 1.000, 1.009 |
| p99 bulk @0.65 | prio_edf+cap = hinted+cap | tie | 0.992, 1.008, 0.992 |
| p99 bulk @0.70 | prio_edf+cap = hinted+cap | tie | 1.007, 0.993, 1.021 |
| p99 bulk @0.75 | prio_edf+cap = hinted+cap | tie | 1.000, 0.971, 1.000 |
| p99 bulk @0.80 | prio_edf+cap = hinted+cap | tie | 0.980, 1.005, 1.047 |
| p99 bulk @0.85 | prio_edf+cap = hinted+cap | inconclusive | 1.079, 0.968, 1.044 |
| p99 bulk @0.90 | prio_edf+cap = hinted+cap | tie | 0.978, 1.025, 1.023 |
| p99 bulk @0.95 | prio_edf+cap = hinted+cap | inconclusive | 0.838, 0.821, 1.419 |
| p99 batch @0.50 | prio_edf+cap = hinted+cap | tie | 0.981, 1.019, 1.000 |
| p99 batch @0.55 | prio_edf+cap = hinted+cap | tie | 0.950, 0.983, 0.983 |
| p99 batch @0.60 | prio_edf+cap = hinted+cap | inconclusive | 0.986, 0.943, 0.965 |
| p99 batch @0.65 | prio_edf+cap = hinted+cap | tie | 0.988, 1.013, 0.988 |
| p99 batch @0.70 | prio_edf+cap = hinted+cap | inconclusive | 1.041, 1.032, 1.050 |
| p99 batch @0.75 | prio_edf+cap = hinted+cap | inconclusive | 0.981, 1.007, 0.941 |
| p99 batch @0.80 | prio_edf+cap = hinted+cap | inconclusive | 1.011, 1.037, 1.088 |
| p99 batch @0.85 | prio_edf+cap = hinted+cap | inconclusive | 1.109, 0.971, 1.023 |
| p99 batch @0.90 | prio_edf+cap = hinted+cap | tie | 0.989, 1.000, 1.006 |
| p99 batch @0.95 | prio_edf+cap = hinted+cap | inconclusive | 0.826, 0.823, 1.407 |
| SLO-load | prio_edf+promote = hinted+promote | tie | 1.012, 0.989, 1.000 |
| p99 tight @0.50 | prio_edf+promote = hinted+promote | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.55 | prio_edf+promote = hinted+promote | tie | 1.019, 0.981, 1.019 |
| p99 tight @0.60 | prio_edf+promote = hinted+promote | tie | 1.000, 0.982, 1.000 |
| p99 tight @0.65 | prio_edf+promote = hinted+promote | tie | 1.000, 1.017, 0.984 |
| p99 tight @0.70 | prio_edf+promote = hinted+promote | tie | 1.000, 1.000, 0.984 |
| p99 tight @0.75 | prio_edf+promote = hinted+promote | tie | 1.000, 1.015, 1.000 |
| p99 tight @0.80 | prio_edf+promote = hinted+promote | tie | 1.000, 0.986, 1.000 |
| p99 tight @0.85 | prio_edf+promote = hinted+promote | tie | 1.000, 0.987, 0.987 |
| p99 tight @0.90 | prio_edf+promote = hinted+promote | inconclusive | 1.318, 1.139, 1.035 |
| p99 tight @0.95 | prio_edf+promote = hinted+promote | inconclusive | 0.845, 1.207, 0.935 |
| p99 loose @0.50 | prio_edf+promote = hinted+promote | tie | 1.000, 0.980, 1.000 |
| p99 loose @0.55 | prio_edf+promote = hinted+promote | tie | 1.000, 1.000, 1.019 |
| p99 loose @0.60 | prio_edf+promote = hinted+promote | tie | 0.983, 1.000, 1.000 |
| p99 loose @0.65 | prio_edf+promote = hinted+promote | tie | 1.000, 1.016, 1.000 |
| p99 loose @0.70 | prio_edf+promote = hinted+promote | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.75 | prio_edf+promote = hinted+promote | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.80 | prio_edf+promote = hinted+promote | tie | 1.013, 1.000, 1.000 |
| p99 loose @0.85 | prio_edf+promote = hinted+promote | tie | 1.000, 1.000, 0.988 |
| p99 loose @0.90 | prio_edf+promote = hinted+promote | higher | 1.578, 1.167, 1.105 |
| p99 loose @0.95 | prio_edf+promote = hinted+promote | inconclusive | 0.908, 1.139, 0.950 |
| p99 bulk @0.50 | prio_edf+promote = hinted+promote | tie | 0.990, 1.000, 0.990 |
| p99 bulk @0.55 | prio_edf+promote = hinted+promote | tie | 0.991, 0.991, 1.019 |
| p99 bulk @0.60 | prio_edf+promote = hinted+promote | tie | 1.000, 1.000, 0.991 |
| p99 bulk @0.65 | prio_edf+promote = hinted+promote | tie | 0.984, 1.023, 0.985 |
| p99 bulk @0.70 | prio_edf+promote = hinted+promote | tie | 0.993, 0.973, 0.979 |
| p99 bulk @0.75 | prio_edf+promote = hinted+promote | tie | 0.965, 1.012, 0.994 |
| p99 bulk @0.80 | prio_edf+promote = hinted+promote | tie | 1.025, 0.975, 0.967 |
| p99 bulk @0.85 | prio_edf+promote = hinted+promote | tie | 1.019, 0.977, 0.996 |
| p99 bulk @0.90 | prio_edf+promote = hinted+promote | inconclusive | 1.073, 1.037, 1.005 |
| p99 bulk @0.95 | prio_edf+promote = hinted+promote | inconclusive | 0.898, 1.165, 0.948 |
| p99 batch @0.50 | prio_edf+promote = hinted+promote | tie | 1.010, 1.010, 0.981 |
| p99 batch @0.55 | prio_edf+promote = hinted+promote | tie | 1.000, 1.000, 0.991 |
| p99 batch @0.60 | prio_edf+promote = hinted+promote | tie | 1.029, 1.015, 1.000 |
| p99 batch @0.65 | prio_edf+promote = hinted+promote | tie | 0.981, 1.031, 0.976 |
| p99 batch @0.70 | prio_edf+promote = hinted+promote | tie | 1.046, 0.961, 0.980 |
| p99 batch @0.75 | prio_edf+promote = hinted+promote | inconclusive | 0.906, 1.027, 1.000 |
| p99 batch @0.80 | prio_edf+promote = hinted+promote | inconclusive | 1.067, 0.961, 0.931 |
| p99 batch @0.85 | prio_edf+promote = hinted+promote | tie | 0.996, 0.969, 0.973 |
| p99 batch @0.90 | prio_edf+promote = hinted+promote | inconclusive | 1.053, 1.025, 1.005 |
| p99 batch @0.95 | prio_edf+promote = hinted+promote | inconclusive | 0.932, 1.133, 0.970 |

A/A noise range on SLO-load: none (no pair called different). On p99: x1.578 at 0.90.

## T2: rho = 0.80

Medians of repeats: p99 and mean latency (us), served = answered / sent.

| config | tight p99 | tight mean | tight served | loose p99 | loose mean | loose served | bulk p99 | bulk mean | bulk served | batch p99 | batch mean | batch served |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fifo | 168 | 33.2 | 100.00% | 171 | 33.5 | 100.00% | 216 | 78.4 | 100.00% | 218 | 78.4 | 100.00% |
| prio | 73 | 26.1 | 100.00% | 73 | 26.2 | 100.00% | 193 | 77.2 | 100.00% | 367 | 87.5 | 100.00% |
| prio_edf | 71 | 25.0 | 100.00% | 76 | 26.5 | 100.00% | 197 | 77.3 | 100.00% | 357 | 87.3 | 100.00% |
| hinted | 71 | 24.9 | 100.00% | 76 | 26.6 | 100.00% | 197 | 77.3 | 100.00% | 377 | 87.9 | 100.00% |
| edf | 68 | 24.8 | 100.00% | 265 | 38.9 | 100.00% | 181 | 75.2 | 100.00% | 333 | 86.5 | 100.00% |
| fifo+rx | 176 | 34.1 | 100.00% | 176 | 34.1 | 100.00% | 227 | 79.2 | 100.00% | 222 | 78.9 | 100.00% |
| prio+rx | 63 | 24.8 | 100.00% | 63 | 24.8 | 100.00% | 194 | 77.2 | 100.00% | 383 | 89.4 | 100.00% |
| prio_edf+rx | 63 | 23.6 | 100.00% | 67 | 25.3 | 100.00% | 196 | 77.3 | 100.00% | 389 | 89.9 | 100.00% |
| hinted+rx | 63 | 23.6 | 100.00% | 67 | 25.3 | 100.00% | 193 | 77.2 | 100.00% | 384 | 89.5 | 100.00% |
| edf+rx | 63 | 24.0 | 100.00% | 270 | 39.6 | 100.00% | 182 | 74.5 | 100.00% | 345 | 88.1 | 100.00% |
| prio+cap | 74 | 26.3 | 100.00% | 74 | 26.3 | 100.00% | 199 | 77.5 | 100.00% | 379 | 87.2 | 100.00% |
| prio_edf+cap | 72 | 24.9 | 100.00% | 77 | 26.6 | 100.00% | 195 | 77.2 | 100.00% | 356 | 86.5 | 100.00% |
| hinted+cap | 72 | 25.1 | 100.00% | 77 | 26.7 | 100.00% | 196 | 77.4 | 100.00% | 369 | 87.3 | 100.00% |
| edf+cap | 68 | 25.0 | 100.00% | 265 | 38.9 | 100.00% | 184 | 75.3 | 100.00% | 338 | 86.8 | 100.00% |
| prio+promote | 74 | 26.4 | 100.00% | 74 | 26.5 | 100.00% | 210 | 78.2 | 100.00% | 350 | 87.3 | 100.00% |
| prio_edf+promote | 72 | 25.2 | 100.00% | 76 | 26.8 | 100.00% | 203 | 77.6 | 100.00% | 355 | 86.4 | 100.00% |
| hinted+promote | 72 | 25.1 | 100.00% | 77 | 26.7 | 100.00% | 202 | 77.7 | 100.00% | 353 | 86.0 | 100.00% |

## T2: rho = 0.90

Medians of repeats: p99 and mean latency (us), served = answered / sent.

| config | tight p99 | tight mean | tight served | loose p99 | loose mean | loose served | bulk p99 | bulk mean | bulk served | batch p99 | batch mean | batch served |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fifo | 370 | 69.5 | 100.00% | 369 | 69.7 | 100.00% | 420 | 114.3 | 100.00% | 416 | 114.7 | 100.00% |
| prio | 82 | 35.9 | 100.00% | 82 | 35.8 | 100.00% | 291 | 100.8 | 100.00% | 1059 | 168.2 | 100.00% |
| prio_edf | 80 | 33.4 | 100.00% | 87 | 36.5 | 100.00% | 291 | 100.3 | 100.00% | 1134 | 172.3 | 100.00% |
| hinted | 81 | 33.6 | 100.00% | 86 | 36.7 | 100.00% | 289 | 100.3 | 100.00% | 1122 | 170.8 | 100.00% |
| edf | 142 | 35.1 | 100.00% | 525 | 92.2 | 100.00% | 364 | 100.4 | 100.00% | 611 | 146.4 | 100.00% |
| fifo+rx | 384 | 70.1 | 100.00% | 382 | 69.7 | 100.00% | 432 | 114.7 | 100.00% | 426 | 115.0 | 100.00% |
| prio+rx | 65 | 31.7 | 100.00% | 65 | 31.6 | 100.00% | 285 | 98.9 | 100.00% | 1181 | 180.2 | 100.00% |
| prio_edf+rx | 64 | 29.4 | 100.00% | 71 | 32.7 | 100.00% | 293 | 99.1 | 100.00% | 1151 | 179.6 | 100.00% |
| hinted+rx | 64 | 29.2 | 100.00% | 71 | 32.5 | 100.00% | 290 | 99.3 | 100.00% | 1117 | 179.4 | 100.00% |
| edf+rx | 123 | 31.5 | 100.00% | 510 | 94.5 | 100.00% | 349 | 97.3 | 100.00% | 597 | 150.7 | 100.00% |
| prio+cap | 201 | 40.4 | 100.00% | 195 | 40.3 | 100.00% | 381 | 106.3 | 100.00% | 642 | 158.7 | 100.00% |
| prio_edf+cap | 156 | 37.2 | 100.00% | 208 | 41.4 | 100.00% | 385 | 106.2 | 100.00% | 644 | 156.4 | 100.00% |
| hinted+cap | 195 | 38.6 | 100.00% | 263 | 43.1 | 100.00% | 394 | 107.8 | 100.00% | 645 | 158.6 | 100.00% |
| edf+cap | 159 | 36.7 | 100.00% | 528 | 92.6 | 100.00% | 364 | 100.6 | 100.00% | 600 | 145.7 | 100.00% |
| prio+promote | 180 | 39.4 | 100.00% | 186 | 39.5 | 100.00% | 403 | 109.9 | 100.00% | 585 | 143.3 | 100.00% |
| prio_edf+promote | 132 | 35.3 | 100.00% | 206 | 41.2 | 100.00% | 396 | 107.7 | 100.00% | 641 | 150.4 | 100.00% |
| hinted+promote | 147 | 36.1 | 100.00% | 232 | 42.4 | 100.00% | 398 | 110.3 | 100.00% | 644 | 155.6 | 100.00% |

## Secondary: each kind's p99 per sweep level, paired rule

H = higher p99 (worse), L = lower, T = tie, I = inconclusive; * = noise-limited.

| comparison | kind | 0.50 | 0.55 | 0.60 | 0.65 | 0.70 | 0.75 | 0.80 | 0.85 | 0.90 | 0.95 | 1.00 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fifo+rx vs fifo fifo | tight | T | T | T | T | T | T | T | I | I | I | - |
| fifo+rx vs fifo fifo | loose | T | T | T | T | T | T | T | I | I | I | - |
| fifo+rx vs fifo fifo | bulk | T | T | T | T | T | I | I | T | I | I | - |
| fifo+rx vs fifo fifo | batch | T | T | T | T | T | I | T | T | I | I | - |
| fifo+rx vs plain fifo | tight | T | T | T | T | T | T | T | I | I | I | - |
| fifo+rx vs plain fifo | loose | T | T | T | T | T | T | T | I | I | I | - |
| fifo+rx vs plain fifo | bulk | T | T | T | T | T | I | I | T | I | I | - |
| fifo+rx vs plain fifo | batch | T | T | T | T | T | I | T | T | I | I | - |
| prio vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | L | - |
| prio vs fifo fifo | loose | L | L | L | L | L | L | L | L | L | L | - |
| prio vs fifo fifo | bulk | T | T | T | I | I | L | L | L | L | L | - |
| prio vs fifo fifo | batch | I | H | H | H | H | H | H | H | H | H | - |
| prio+rx vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | L | - |
| prio+rx vs fifo fifo | loose | L | L | L | L | L | L | L | L | L | L | - |
| prio+rx vs fifo fifo | bulk | T | T | T | I | I | L | L | L | L | L | - |
| prio+rx vs fifo fifo | batch | I | H | H | H | H | H | H | H | H | H | - |
| prio+rx vs plain prio | tight | T | I | I | I | L | L | L | L | L* | L | - |
| prio+rx vs plain prio | loose | T | T | T | T | I | L | L | L | L* | L | - |
| prio+rx vs plain prio | bulk | T | T | T | T | T | T | T | T | I | T | - |
| prio+rx vs plain prio | batch | T | T | I | I | I | I | I | I | H* | I | - |
| prio+cap vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | I | - |
| prio+cap vs fifo fifo | loose | L | L | L | L | L | L | L | L | L | I | - |
| prio+cap vs fifo fifo | bulk | T | T | T | I | I | I | I | L | I | I | - |
| prio+cap vs fifo fifo | batch | I | H | H | H | H | H | H | H | H* | I | - |
| prio+cap vs plain prio | tight | T | T | T | T | T | T | T | I | H | H | - |
| prio+cap vs plain prio | loose | T | T | T | T | T | T | T | I | H | H | - |
| prio+cap vs plain prio | bulk | T | T | T | T | T | T | T | I | H* | H | - |
| prio+cap vs plain prio | batch | T | T | T | T | I | T | T | I | L | I | - |
| prio+promote vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | I | - |
| prio+promote vs fifo fifo | loose | L | L | L | L | L | L | L | L | L | I | - |
| prio+promote vs fifo fifo | bulk | T | T | T | I | I | T | I | T | I | I | - |
| prio+promote vs fifo fifo | batch | I | I | H | H | H | H | H | H | H* | I | - |
| prio+promote vs plain prio | tight | T | T | T | T | T | T | T | T | H | H | - |
| prio+promote vs plain prio | loose | T | T | T | T | T | T | T | T | H | H | - |
| prio+promote vs plain prio | bulk | T | T | T | T | T | I | H | H | H* | H | - |
| prio+promote vs plain prio | batch | T | T | T | T | I | I | I | L | L | L | - |
| prio_edf vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | L | - |
| prio_edf vs fifo fifo | loose | L | L | L | L | L | L | L | L | L | L | - |
| prio_edf vs fifo fifo | bulk | T | T | T | I | I | I | L | L | L | L | - |
| prio_edf vs fifo fifo | batch | I | H | H | H | H | H | H | H | H | H | - |
| prio_edf vs rung below prio | tight | T | T | T | T | T | T | T | T | T | T | - |
| prio_edf vs rung below prio | loose | T | T | T | T | T | I | T | I | I | H | - |
| prio_edf vs rung below prio | bulk | T | T | T | T | T | T | T | T | I | T | - |
| prio_edf vs rung below prio | batch | T | T | T | T | I | T | T | I | I | I | - |
| prio_edf+rx vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | L | - |
| prio_edf+rx vs fifo fifo | loose | L | L | L | L | L | L | L | L | L | L | - |
| prio_edf+rx vs fifo fifo | bulk | T | T | T | I | I | L | L | L | L | L | - |
| prio_edf+rx vs fifo fifo | batch | H | H | H | H | H | H | H | H | H | H | - |
| prio_edf+rx vs plain prio_edf | tight | T | T | T | T | I | L | L | L | L* | L | - |
| prio_edf+rx vs plain prio_edf | loose | T | T | T | T | I | L | L | L | L* | L | - |
| prio_edf+rx vs plain prio_edf | bulk | T | T | T | T | T | T | T | T | T | T | - |
| prio_edf+rx vs plain prio_edf | batch | T | I | I | T | H | T | I | I | I | I | - |
| prio_edf+cap vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | I | - |
| prio_edf+cap vs fifo fifo | loose | L | L | L | L | L | L | L | L | L | I | - |
| prio_edf+cap vs fifo fifo | bulk | T | T | T | I | I | I | L | L | L* | I | - |
| prio_edf+cap vs fifo fifo | batch | I | H | H | H | H | H | H | H | H* | I | - |
| prio_edf+cap vs plain prio_edf | tight | T | T | T | T | T | T | T | T | H | H | - |
| prio_edf+cap vs plain prio_edf | loose | T | T | T | T | T | T | T | T | H | H | - |
| prio_edf+cap vs plain prio_edf | bulk | T | T | T | T | T | T | T | I | H* | H | - |
| prio_edf+cap vs plain prio_edf | batch | T | T | T | I | T | I | T | I | L | L | - |
| prio_edf+promote vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | L | - |
| prio_edf+promote vs fifo fifo | loose | L | L | L | L | L | L | L | L | L | H | - |
| prio_edf+promote vs fifo fifo | bulk | T | T | T | I | I | I | I | L | L* | L | - |
| prio_edf+promote vs fifo fifo | batch | I | H | H | H | H | H | H | H | H* | H | - |
| prio_edf+promote vs plain prio_edf | tight | T | T | T | T | T | T | T | T | H | H | - |
| prio_edf+promote vs plain prio_edf | loose | T | T | T | T | T | T | T | T | H | H | - |
| prio_edf+promote vs plain prio_edf | bulk | T | T | T | T | I | T | I | H | H* | H | - |
| prio_edf+promote vs plain prio_edf | batch | T | T | T | T | I | I | I | L | L | L | - |
| hinted vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | L | - |
| hinted vs fifo fifo | loose | L | L | L | L | L | L | L | L | L | L | - |
| hinted vs fifo fifo | bulk | T | T | T | I | I | I | L | L | L | L | - |
| hinted vs fifo fifo | batch | I | H | H | H | H | H | H | H | H | H | - |
| hinted vs rung below prio_edf | tight | T | T | T | T | T | T | T | T | T | T | - |
| hinted vs rung below prio_edf | loose | T | T | T | T | T | T | T | T | T | T | - |
| hinted vs rung below prio_edf | bulk | T | T | T | T | T | T | T | T | T | T | - |
| hinted vs rung below prio_edf | batch | T | T | T | T | I | I | I | I | I | I | - |
| hinted+rx vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | L | - |
| hinted+rx vs fifo fifo | loose | L | L | L | L | L | L | L | L | L | L | - |
| hinted+rx vs fifo fifo | bulk | T | T | T | I | I | L | L | L | L | L | - |
| hinted+rx vs fifo fifo | batch | I | H | H | H | H | H | H | H | H | H | - |
| hinted+rx vs plain hinted | tight | T | T | T | T | I | L | L | L | L* | L | - |
| hinted+rx vs plain hinted | loose | T | T | T | T | L | L | L | L | L* | L | - |
| hinted+rx vs plain hinted | bulk | T | T | T | T | T | T | T | T | T | I | - |
| hinted+rx vs plain hinted | batch | T | T | I | I | T | I | I | I | I | I | - |
| hinted+cap vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | I | - |
| hinted+cap vs fifo fifo | loose | L | L | L | L | L | L | L | L | L | I | - |
| hinted+cap vs fifo fifo | bulk | T | T | T | I | I | I | L | L | L* | I | - |
| hinted+cap vs fifo fifo | batch | I | H | H | H | H | H | H | H | H* | I | - |
| hinted+cap vs plain hinted | tight | T | T | T | T | T | T | T | I | H | H | - |
| hinted+cap vs plain hinted | loose | T | T | T | T | T | T | T | I | H | H | - |
| hinted+cap vs plain hinted | bulk | T | T | T | T | T | T | T | H | H* | H | - |
| hinted+cap vs plain hinted | batch | T | T | I | I | T | I | T | T | L | L | - |
| hinted+promote vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | L | - |
| hinted+promote vs fifo fifo | loose | L | L | L | L | L | L | L | L | L | I | - |
| hinted+promote vs fifo fifo | bulk | T | T | T | I | I | I | L | L | I | I | - |
| hinted+promote vs fifo fifo | batch | I | H | H | H | H | H | H | H | H | I | - |
| hinted+promote vs plain hinted | tight | T | T | T | T | T | T | T | T | H | H | - |
| hinted+promote vs plain hinted | loose | T | T | T | T | T | T | T | T | H | H | - |
| hinted+promote vs plain hinted | bulk | T | T | T | T | T | T | T | H | H* | H | - |
| hinted+promote vs plain hinted | batch | T | T | T | T | I | T | I | L | L | L | - |
| edf vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | I | - |
| edf vs fifo fifo | loose | I | H | H | H | H | H | H | H | H* | I | - |
| edf vs fifo fifo | bulk | T | T | L | L | L | L | L | L | L* | I | - |
| edf vs fifo fifo | batch | I | H | H | H | H | H | H | H | H* | I | - |
| edf+rx vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | L | - |
| edf+rx vs fifo fifo | loose | I | H | H | H | H | H | H | H | H* | H | - |
| edf+rx vs fifo fifo | bulk | T | T | L | L | L | L | L | L | L* | I | - |
| edf+rx vs fifo fifo | batch | I | H | H | H | H | H | H | H | H* | H | - |
| edf+rx vs plain edf | tight | T | T | T | T | T | T | L | L | I | I | - |
| edf+rx vs plain edf | loose | T | T | I | T | I | I | I | I | I | I | - |
| edf+rx vs plain edf | bulk | T | T | T | T | T | T | T | I | I | I | - |
| edf+rx vs plain edf | batch | T | T | T | T | I | I | I | I | I | I | - |
| edf+cap vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | I | - |
| edf+cap vs fifo fifo | loose | I | H | H | H | H | H | H | H | H* | I | - |
| edf+cap vs fifo fifo | bulk | T | T | I | L | L | L | L | L | L* | I | - |
| edf+cap vs fifo fifo | batch | I | H | H | H | H | H | H | H | H* | I | - |
| edf+cap vs plain edf | tight | T | T | T | T | T | T | T | T | I | H | - |
| edf+cap vs plain edf | loose | T | T | T | T | T | T | T | I | I | I | - |
| edf+cap vs plain edf | bulk | T | T | T | T | T | T | T | I | I | H | - |
| edf+cap vs plain edf | batch | T | T | T | T | T | T | T | I | I | I | - |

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
| edf+rx | 0 | sweep | 1.00 | collapse |
| edf+rx | 1 | search | 1.00 | collapse |
| edf+rx | 1 | sweep | 1.00 | collapse |
| edf+rx | 2 | search | 1.00 | collapse |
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
| hinted+promote | 0 | search | 1.00 | collapse |
| hinted+promote | 0 | sweep | 1.00 | collapse |
| hinted+promote | 1 | search | 1.00 | collapse |
| hinted+promote | 1 | sweep | 1.00 | collapse |
| hinted+promote | 2 | search | 1.00 | collapse |
| hinted+promote | 2 | sweep | 1.00 | collapse |
| hinted+rx | 0 | search | 1.00 | collapse |
| hinted+rx | 0 | sweep | 1.00 | collapse |
| hinted+rx | 1 | search | 1.00 | collapse |
| hinted+rx | 1 | sweep | 1.00 | collapse |
| hinted+rx | 2 | search | 1.00 | collapse |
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
| prio+promote | 0 | search | 1.00 | collapse |
| prio+promote | 0 | sweep | 1.00 | collapse |
| prio+promote | 1 | search | 1.00 | collapse |
| prio+promote | 1 | sweep | 1.00 | collapse |
| prio+promote | 2 | search | 1.00 | collapse |
| prio+promote | 2 | sweep | 1.00 | collapse |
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
| prio_edf+promote | 0 | search | 1.00 | collapse |
| prio_edf+promote | 0 | sweep | 1.00 | collapse |
| prio_edf+promote | 1 | search | 1.00 | collapse |
| prio_edf+promote | 1 | sweep | 1.00 | collapse |
| prio_edf+promote | 2 | search | 1.00 | collapse |
| prio_edf+promote | 2 | sweep | 1.00 | collapse |
| prio_edf+rx | 0 | search | 1.00 | collapse |
| prio_edf+rx | 0 | sweep | 1.00 | collapse |
| prio_edf+rx | 1 | search | 1.00 | collapse |
| prio_edf+rx | 1 | sweep | 1.00 | collapse |
| prio_edf+rx | 2 | search | 1.00 | collapse |
| prio_edf+rx | 2 | sweep | 1.00 | collapse |

## F3: served fraction per class and the overflow list (mixed, rho >= 0.9)

Median of repeats. rq_overflow / hinted_overflow: threads readied into the overflow list during the level (the 32-slot ring was full).

| config | rho | HIGH served | NORMAL served | LOW served | rq_overflow | hinted_overflow |
|---|---|---|---|---|---|---|
| fifo | 0.90 | 1.000 | 1.000 | 1.000 | 2038 | 2036 |
| fifo | 0.95 | 1.000 | 1.000 | 1.000 | 39081 | 39061 |
| fifo | 1.00 | 0.979 | 0.979 | 0.980 | 832997 | 830729 |
| prio | 0.90 | 1.000 | 1.000 | 1.000 | 51 | 51 |
| prio | 0.95 | 1.000 | 1.000 | 1.000 | 3584 | 3583 |
| prio | 1.00 | 0.974 | 0.974 | 0.974 | 861650 | 859006 |
| prio_edf | 0.90 | 1.000 | 1.000 | 1.000 | 0 | 0 |
| prio_edf | 0.95 | 1.000 | 1.000 | 1.000 | 2633 | 2632 |
| prio_edf | 1.00 | 0.971 | 0.970 | 0.972 | 862374 | 859755 |
| hinted | 0.90 | 1.000 | 1.000 | 1.000 | 1 | 1 |
| hinted | 0.95 | 1.000 | 1.000 | 1.000 | 2262 | 2260 |
| hinted | 1.00 | 0.975 | 0.974 | 0.975 | 855474 | 852772 |
| edf | 0.90 | 1.000 | 1.000 | 1.000 | 1564 | 1564 |
| edf | 0.95 | 1.000 | 1.000 | 1.000 | 54224 | 54201 |
| edf | 1.00 | 0.977 | 0.977 | 0.977 | 0 | 0 |
| fifo+rx | 0.90 | 1.000 | 1.000 | 1.000 | 2343 | 2341 |
| fifo+rx | 0.95 | 1.000 | 1.000 | 1.000 | 44325 | 44303 |
| fifo+rx | 1.00 | 0.979 | 0.979 | 0.978 | 785189 | 782479 |
| prio+rx | 0.90 | 1.000 | 1.000 | 1.000 | 0 | 0 |
| prio+rx | 0.95 | 1.000 | 1.000 | 1.000 | 3780 | 3778 |
| prio+rx | 1.00 | 0.973 | 0.973 | 0.973 | 868348 | 865836 |
| prio_edf+rx | 0.90 | 1.000 | 1.000 | 1.000 | 0 | 0 |
| prio_edf+rx | 0.95 | 1.000 | 1.000 | 1.000 | 1123 | 1123 |
| prio_edf+rx | 1.00 | 0.972 | 0.973 | 0.972 | 845666 | 842999 |
| hinted+rx | 0.90 | 1.000 | 1.000 | 1.000 | 29 | 29 |
| hinted+rx | 0.95 | 1.000 | 1.000 | 1.000 | 3896 | 3890 |
| hinted+rx | 1.00 | 0.975 | 0.975 | 0.975 | 845343 | 842554 |
| edf+rx | 0.90 | 1.000 | 1.000 | 1.000 | 1700 | 1700 |
| edf+rx | 0.95 | 1.000 | 1.000 | 1.000 | 54567 | 54548 |
| edf+rx | 1.00 | 0.971 | 0.971 | 0.971 | 0 | 0 |
| prio+cap | 0.90 | 1.000 | 1.000 | 1.000 | 2625 | 2624 |
| prio+cap | 0.95 | 1.000 | 1.000 | 1.000 | 52098 | 52073 |
| prio+cap | 1.00 | 0.970 | 0.970 | 0.969 | 850221 | 847503 |
| prio_edf+cap | 0.90 | 1.000 | 1.000 | 1.000 | 2484 | 2483 |
| prio_edf+cap | 0.95 | 1.000 | 1.000 | 1.000 | 66069 | 66038 |
| prio_edf+cap | 1.00 | 0.968 | 0.969 | 0.968 | 861718 | 859046 |
| hinted+cap | 0.90 | 1.000 | 1.000 | 1.000 | 2676 | 2674 |
| hinted+cap | 0.95 | 1.000 | 1.000 | 1.000 | 80013 | 79968 |
| hinted+cap | 1.00 | 0.971 | 0.970 | 0.971 | 858268 | 855581 |
| edf+cap | 0.90 | 1.000 | 1.000 | 1.000 | 2841 | 2838 |
| edf+cap | 0.95 | 1.000 | 1.000 | 1.000 | 85576 | 85541 |
| edf+cap | 1.00 | 0.967 | 0.967 | 0.968 | 851246 | 848489 |
| prio+promote | 0.90 | 1.000 | 1.000 | 1.000 | 2044 | 2039 |
| prio+promote | 0.95 | 1.000 | 1.000 | 1.000 | 47849 | 47829 |
| prio+promote | 1.00 | 0.973 | 0.972 | 0.971 | 877065 | 874545 |
| prio_edf+promote | 0.90 | 1.000 | 1.000 | 1.000 | 2030 | 2025 |
| prio_edf+promote | 0.95 | 1.000 | 1.000 | 1.000 | 48695 | 48680 |
| prio_edf+promote | 1.00 | 0.971 | 0.970 | 0.971 | 833036 | 830806 |
| hinted+promote | 0.90 | 1.000 | 1.000 | 1.000 | 2221 | 2218 |
| hinted+promote | 0.95 | 1.000 | 1.000 | 1.000 | 56530 | 56511 |
| hinted+promote | 1.00 | 0.968 | 0.968 | 0.968 | 850511 | 848063 |

## Node pairs

Pairs per repeat: r0: A; r1: A; r2: A.
