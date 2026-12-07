# class, session main, variant skew

Class alone, three classes: short HIGH, long NORMAL, batch LOW (batch = long but for its class)

Kinds: short 5 us, weight 0.7, hint HIGH:-:-, SLO 100 us; long 50 us, weight 0.2, hint NORMAL:-:-, SLO 550 us; batch 50 us, weight 0.1, hint LOW:-:-, SLO 550 us.
Server cores: 4; connections: 128.

## T1: SLO-load

Per repeat (search, DESIGN.md 8.1); median; binding kind (the kind beyond its SLO at the lowest failing level). Verdicts by the paired rule (ratios this / other per repeat).

| config | median | per repeat | binding | vs fifo | vs rung below | vs plain |
|---|---|---|---|---|---|---|
| fifo | 0.68 | 0.69, 0.68, 0.68 | short |  |  |  |
| fifo+rx | 0.68 | 0.68, 0.68, 0.69 | short | tie fifo (0.986, 1.000, 1.015) |  | tie fifo (0.986, 1.000, 1.015) |
| prio | 0.85 | 0.85, 0.85, 0.86 | batch | higher fifo (1.232, 1.250, 1.265) |  |  |
| prio+rx | 0.84 | 0.84, 0.85, 0.84 | batch | higher fifo (1.217, 1.250, 1.235) |  | tie prio (0.988, 1.000, 0.977) |
| prio+cap | 0.85 | 0.86, 0.85, 0.85 | batch | higher fifo (1.246, 1.250, 1.250) |  | tie prio (1.012, 1.000, 0.988) |
| prio+promote | 0.87 | 0.86, 0.87, 0.87 | short | higher fifo (1.246, 1.279, 1.279) |  | tie prio (1.012, 1.024, 1.012) |
| prio_edf | 0.85 | 0.86, 0.85, 0.84 | batch | higher fifo (1.246, 1.250, 1.235) | tie prio (1.012, 1.000, 0.977) |  |
| prio_edf+rx | 0.85 | 0.85, 0.85, 0.84 | batch | higher fifo (1.232, 1.250, 1.235) |  | tie prio_edf (0.988, 1.000, 1.000) |
| prio_edf+cap | 0.85 | 0.85, 0.85, 0.85 | batch | higher fifo (1.232, 1.250, 1.250) |  | tie prio_edf (0.988, 1.000, 1.012) |
| prio_edf+promote | 0.87 | 0.87, 0.87, 0.87 | short | higher fifo (1.261, 1.279, 1.279) |  | tie prio_edf (1.012, 1.024, 1.036) |
| hinted | 0.85 | 0.84, 0.86, 0.85 | batch | higher fifo (1.217, 1.265, 1.250) | tie prio_edf (0.977, 1.012, 1.012) |  |
| hinted+rx | 0.85 | 0.85, 0.85, 0.85 | batch | higher fifo (1.232, 1.250, 1.250) |  | tie hinted (1.012, 0.988, 1.000) |
| hinted+cap | 0.85 | 0.85, 0.85, 0.85 | batch | higher fifo (1.232, 1.250, 1.250) |  | tie hinted (1.012, 0.988, 1.000) |
| hinted+promote | 0.87 | 0.87, 0.87, 0.87 | short | higher fifo (1.261, 1.279, 1.279) |  | tie hinted (1.036, 1.012, 1.024) |
| edf | 0.69 | 0.69, 0.69, 0.69 | short | tie fifo (1.000, 1.015, 1.015) |  |  |
| edf+rx | 0.69 | 0.69, 0.68, 0.69 | short | tie fifo (1.000, 1.000, 1.015) |  | tie edf (1.000, 0.986, 1.000) |
| edf+cap | 0.68 | 0.68, 0.68, 0.68 | short | tie fifo (0.986, 1.000, 1.000) |  | tie edf (0.986, 0.986, 0.986) |

## T4: A/A pairs (identical by construction)

| metric | pair | verdict | ratios |
|---|---|---|---|
| SLO-load | fifo = edf | tie | 1.000, 1.015, 1.015 |
| p99 short @0.50 | fifo = edf | tie | 0.982, 1.000, 1.000 |
| p99 short @0.55 | fifo = edf | tie | 1.000, 0.984, 1.000 |
| p99 short @0.60 | fifo = edf | tie | 0.986, 0.986, 1.000 |
| p99 short @0.65 | fifo = edf | tie | 0.966, 1.000, 1.012 |
| p99 short @0.70 | fifo = edf | tie | 1.029, 1.000, 1.009 |
| p99 short @0.75 | fifo = edf | tie | 0.969, 0.992, 0.993 |
| p99 short @0.80 | fifo = edf | tie | 0.988, 0.954, 1.000 |
| p99 short @0.85 | fifo = edf | inconclusive | 0.941, 0.949, 1.000 |
| p99 short @0.90 | fifo = edf | inconclusive | 0.946, 1.046, 1.047 |
| p99 short @0.95 | fifo = edf | inconclusive | 0.724, 0.948, 0.996 |
| p99 long @0.50 | fifo = edf | tie | 0.990, 1.000, 0.990 |
| p99 long @0.55 | fifo = edf | tie | 1.000, 1.009, 0.981 |
| p99 long @0.60 | fifo = edf | tie | 0.991, 1.009, 1.000 |
| p99 long @0.65 | fifo = edf | tie | 0.992, 1.008, 1.015 |
| p99 long @0.70 | fifo = edf | tie | 1.027, 1.000, 1.020 |
| p99 long @0.75 | fifo = edf | tie | 0.983, 0.994, 1.011 |
| p99 long @0.80 | fifo = edf | tie | 0.986, 0.959, 1.009 |
| p99 long @0.85 | fifo = edf | inconclusive | 0.947, 0.935, 1.000 |
| p99 long @0.90 | fifo = edf | inconclusive | 0.955, 1.066, 1.059 |
| p99 long @0.95 | fifo = edf | inconclusive | 0.724, 0.944, 0.989 |
| p99 batch @0.50 | fifo = edf | tie | 1.000, 1.000, 0.990 |
| p99 batch @0.55 | fifo = edf | tie | 1.019, 0.991, 0.991 |
| p99 batch @0.60 | fifo = edf | tie | 0.983, 1.026, 1.009 |
| p99 batch @0.65 | fifo = edf | tie | 0.978, 1.000, 1.031 |
| p99 batch @0.70 | fifo = edf | tie | 1.013, 0.993, 1.020 |
| p99 batch @0.75 | fifo = edf | tie | 0.994, 0.994, 0.989 |
| p99 batch @0.80 | fifo = edf | tie | 0.982, 0.950, 1.018 |
| p99 batch @0.85 | fifo = edf | inconclusive | 0.950, 0.934, 0.983 |
| p99 batch @0.90 | fifo = edf | inconclusive | 0.988, 1.071, 1.041 |
| p99 batch @0.95 | fifo = edf | inconclusive | 0.746, 0.940, 0.980 |
| SLO-load | fifo = edf+cap | tie | 0.986, 1.000, 1.000 |
| p99 short @0.50 | fifo = edf+cap | tie | 1.000, 1.019, 1.000 |
| p99 short @0.55 | fifo = edf+cap | tie | 1.016, 1.033, 1.000 |
| p99 short @0.60 | fifo = edf+cap | tie | 1.000, 1.042, 1.028 |
| p99 short @0.65 | fifo = edf+cap | tie | 1.023, 0.989, 1.000 |
| p99 short @0.70 | fifo = edf+cap | tie | 1.049, 1.010, 0.991 |
| p99 short @0.75 | fifo = edf+cap | tie | 0.985, 0.977, 0.993 |
| p99 short @0.80 | fifo = edf+cap | lower | 0.924, 0.914, 0.910 |
| p99 short @0.85 | fifo = edf+cap | lower | 0.707, 0.715, 0.720 |
| p99 short @0.90 | fifo = edf+cap | lower | 0.470, 0.541, 0.547 |
| p99 short @0.95 | fifo = edf+cap | inconclusive | 0.958, 1.390, 2.825 |
| p99 long @0.50 | fifo = edf+cap | tie | 0.990, 1.010, 0.990 |
| p99 long @0.55 | fifo = edf+cap | tie | 1.000, 1.028, 1.000 |
| p99 long @0.60 | fifo = edf+cap | tie | 1.009, 1.043, 1.017 |
| p99 long @0.65 | fifo = edf+cap | tie | 1.015, 0.985, 1.031 |
| p99 long @0.70 | fifo = edf+cap | tie | 1.034, 1.000, 1.007 |
| p99 long @0.75 | fifo = edf+cap | tie | 0.989, 0.977, 1.028 |
| p99 long @0.80 | fifo = edf+cap | inconclusive | 1.055, 1.064, 1.041 |
| p99 long @0.85 | fifo = edf+cap | inconclusive | 1.047, 1.065, 1.020 |
| p99 long @0.90 | fifo = edf+cap | higher | 1.108, 1.311, 1.319 |
| p99 long @0.95 | fifo = edf+cap | inconclusive | 0.942, 1.352, 2.748 |
| p99 batch @0.50 | fifo = edf+cap | tie | 1.000, 0.990, 1.010 |
| p99 batch @0.55 | fifo = edf+cap | tie | 1.019, 1.019, 1.009 |
| p99 batch @0.60 | fifo = edf+cap | inconclusive | 0.992, 1.052, 1.000 |
| p99 batch @0.65 | fifo = edf+cap | tie | 1.022, 0.985, 1.023 |
| p99 batch @0.70 | fifo = edf+cap | tie | 1.027, 0.993, 1.007 |
| p99 batch @0.75 | fifo = edf+cap | tie | 0.994, 0.994, 0.994 |
| p99 batch @0.80 | fifo = edf+cap | inconclusive | 1.046, 1.063, 1.063 |
| p99 batch @0.85 | fifo = edf+cap | inconclusive | 1.064, 1.079, 1.027 |
| p99 batch @0.90 | fifo = edf+cap | higher | 1.147, 1.306, 1.292 |
| p99 batch @0.95 | fifo = edf+cap | inconclusive | 0.986, 1.354, 2.746 |
| SLO-load | edf = edf+cap | tie | 0.986, 0.986, 0.986 |
| p99 short @0.50 | edf = edf+cap | tie | 1.019, 1.019, 1.000 |
| p99 short @0.55 | edf = edf+cap | tie | 1.016, 1.050, 1.000 |
| p99 short @0.60 | edf = edf+cap | inconclusive | 1.014, 1.057, 1.028 |
| p99 short @0.65 | edf = edf+cap | inconclusive | 1.060, 0.989, 0.989 |
| p99 short @0.70 | edf = edf+cap | tie | 1.019, 1.010, 0.981 |
| p99 short @0.75 | edf = edf+cap | tie | 1.016, 0.984, 1.000 |
| p99 short @0.80 | edf = edf+cap | inconclusive | 0.935, 0.958, 0.910 |
| p99 short @0.85 | edf = edf+cap | lower | 0.751, 0.753, 0.720 |
| p99 short @0.90 | edf = edf+cap | lower | 0.496, 0.517, 0.522 |
| p99 short @0.95 | edf = edf+cap | higher | 1.323, 1.466, 2.835 |
| p99 long @0.50 | edf = edf+cap | tie | 1.000, 1.010, 1.000 |
| p99 long @0.55 | edf = edf+cap | tie | 1.000, 1.019, 1.019 |
| p99 long @0.60 | edf = edf+cap | tie | 1.017, 1.034, 1.017 |
| p99 long @0.65 | edf = edf+cap | tie | 1.023, 0.978, 1.015 |
| p99 long @0.70 | edf = edf+cap | tie | 1.007, 1.000, 0.987 |
| p99 long @0.75 | edf = edf+cap | tie | 1.006, 0.983, 1.017 |
| p99 long @0.80 | edf = edf+cap | inconclusive | 1.070, 1.109, 1.031 |
| p99 long @0.85 | edf = edf+cap | inconclusive | 1.105, 1.139, 1.020 |
| p99 long @0.90 | edf = edf+cap | higher | 1.160, 1.230, 1.246 |
| p99 long @0.95 | edf = edf+cap | higher | 1.301, 1.432, 2.779 |
| p99 batch @0.50 | edf = edf+cap | tie | 1.000, 0.990, 1.020 |
| p99 batch @0.55 | edf = edf+cap | tie | 1.000, 1.029, 1.019 |
| p99 batch @0.60 | edf = edf+cap | tie | 1.009, 1.025, 0.992 |
| p99 batch @0.65 | edf = edf+cap | tie | 1.046, 0.985, 0.993 |
| p99 batch @0.70 | edf = edf+cap | tie | 1.013, 1.000, 0.987 |
| p99 batch @0.75 | edf = edf+cap | tie | 1.000, 1.000, 1.006 |
| p99 batch @0.80 | edf = edf+cap | inconclusive | 1.065, 1.119, 1.044 |
| p99 batch @0.85 | edf = edf+cap | inconclusive | 1.120, 1.155, 1.044 |
| p99 batch @0.90 | edf = edf+cap | higher | 1.161, 1.220, 1.241 |
| p99 batch @0.95 | edf = edf+cap | higher | 1.322, 1.441, 2.801 |
| SLO-load | prio = prio_edf | tie | 1.012, 1.000, 0.977 |
| p99 short @0.50 | prio = prio_edf | tie | 1.000, 1.000, 0.980 |
| p99 short @0.55 | prio = prio_edf | tie | 0.981, 1.000, 1.019 |
| p99 short @0.60 | prio = prio_edf | tie | 1.000, 1.000, 1.000 |
| p99 short @0.65 | prio = prio_edf | tie | 1.000, 1.000, 1.000 |
| p99 short @0.70 | prio = prio_edf | tie | 0.985, 1.000, 0.985 |
| p99 short @0.75 | prio = prio_edf | tie | 1.000, 1.000, 1.000 |
| p99 short @0.80 | prio = prio_edf | tie | 0.987, 1.013, 1.000 |
| p99 short @0.85 | prio = prio_edf | tie | 1.000, 1.000, 1.000 |
| p99 short @0.90 | prio = prio_edf | tie | 1.000, 1.000, 0.989 |
| p99 short @0.95 | prio = prio_edf | inconclusive | 0.454, 1.097, 1.594 |
| p99 long @0.50 | prio = prio_edf | tie | 1.000, 0.990, 0.980 |
| p99 long @0.55 | prio = prio_edf | tie | 0.982, 1.000, 1.009 |
| p99 long @0.60 | prio = prio_edf | tie | 1.009, 0.991, 1.009 |
| p99 long @0.65 | prio = prio_edf | tie | 1.008, 1.000, 0.992 |
| p99 long @0.70 | prio = prio_edf | tie | 1.021, 1.021, 0.986 |
| p99 long @0.75 | prio = prio_edf | tie | 0.976, 1.000, 0.977 |
| p99 long @0.80 | prio = prio_edf | inconclusive | 1.025, 1.054, 1.010 |
| p99 long @0.85 | prio = prio_edf | tie | 0.992, 1.020, 0.992 |
| p99 long @0.90 | prio = prio_edf | inconclusive | 1.089, 0.963, 0.973 |
| p99 long @0.95 | prio = prio_edf | inconclusive | 0.853, 1.135, 1.118 |
| p99 batch @0.50 | prio = prio_edf | tie | 0.990, 1.000, 1.000 |
| p99 batch @0.55 | prio = prio_edf | tie | 0.983, 0.974, 1.000 |
| p99 batch @0.60 | prio = prio_edf | tie | 0.985, 0.993, 0.963 |
| p99 batch @0.65 | prio = prio_edf | tie | 0.981, 0.994, 0.994 |
| p99 batch @0.70 | prio = prio_edf | tie | 0.965, 1.027, 0.979 |
| p99 batch @0.75 | prio = prio_edf | tie | 0.976, 1.008, 1.008 |
| p99 batch @0.80 | prio = prio_edf | inconclusive | 1.024, 1.120, 1.080 |
| p99 batch @0.85 | prio = prio_edf | tie | 0.954, 1.033, 0.976 |
| p99 batch @0.90 | prio = prio_edf | inconclusive | 1.199, 0.996, 0.989 |
| p99 batch @0.95 | prio = prio_edf | inconclusive | 0.820, 1.064, 1.144 |
| SLO-load | prio = hinted | tie | 0.988, 1.012, 0.988 |
| p99 short @0.50 | prio = hinted | tie | 1.000, 1.000, 0.980 |
| p99 short @0.55 | prio = hinted | tie | 0.981, 0.981, 1.000 |
| p99 short @0.60 | prio = hinted | tie | 1.000, 0.983, 1.000 |
| p99 short @0.65 | prio = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.70 | prio = hinted | tie | 0.985, 1.016, 1.000 |
| p99 short @0.75 | prio = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.80 | prio = hinted | tie | 1.000, 1.000, 0.987 |
| p99 short @0.85 | prio = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.90 | prio = hinted | tie | 1.000, 1.000, 0.989 |
| p99 short @0.95 | prio = hinted | inconclusive | 0.467, 0.971, 0.962 |
| p99 long @0.50 | prio = hinted | tie | 0.990, 1.000, 0.990 |
| p99 long @0.55 | prio = hinted | tie | 0.982, 0.991, 0.991 |
| p99 long @0.60 | prio = hinted | tie | 1.009, 0.974, 1.009 |
| p99 long @0.65 | prio = hinted | tie | 1.000, 1.008, 0.992 |
| p99 long @0.70 | prio = hinted | tie | 0.979, 1.035, 1.028 |
| p99 long @0.75 | prio = hinted | tie | 0.988, 1.041, 0.977 |
| p99 long @0.80 | prio = hinted | tie | 1.010, 1.005, 0.995 |
| p99 long @0.85 | prio = hinted | inconclusive | 0.984, 1.069, 1.012 |
| p99 long @0.90 | prio = hinted | inconclusive | 1.039, 1.024, 0.948 |
| p99 long @0.95 | prio = hinted | inconclusive | 0.871, 1.005, 0.976 |
| p99 batch @0.50 | prio = hinted | tie | 1.010, 1.019, 0.990 |
| p99 batch @0.55 | prio = hinted | tie | 0.974, 0.983, 0.982 |
| p99 batch @0.60 | prio = hinted | tie | 1.038, 0.985, 0.978 |
| p99 batch @0.65 | prio = hinted | tie | 0.975, 1.013, 0.987 |
| p99 batch @0.70 | prio = hinted | inconclusive | 0.985, 1.097, 1.046 |
| p99 batch @0.75 | prio = hinted | inconclusive | 0.912, 1.055, 0.996 |
| p99 batch @0.80 | prio = hinted | inconclusive | 1.052, 1.063, 1.024 |
| p99 batch @0.85 | prio = hinted | inconclusive | 1.011, 1.131, 1.024 |
| p99 batch @0.90 | prio = hinted | inconclusive | 1.129, 1.108, 0.975 |
| p99 batch @0.95 | prio = hinted | inconclusive | 0.833, 0.928, 0.986 |
| SLO-load | prio_edf = hinted | tie | 0.977, 1.012, 1.012 |
| p99 short @0.50 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.55 | prio_edf = hinted | tie | 1.000, 0.981, 0.981 |
| p99 short @0.60 | prio_edf = hinted | tie | 1.000, 0.983, 1.000 |
| p99 short @0.65 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.70 | prio_edf = hinted | tie | 1.000, 1.016, 1.016 |
| p99 short @0.75 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.80 | prio_edf = hinted | tie | 1.014, 0.987, 0.987 |
| p99 short @0.85 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.90 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.95 | prio_edf = hinted | inconclusive | 1.028, 0.885, 0.604 |
| p99 long @0.50 | prio_edf = hinted | tie | 0.990, 1.010, 1.010 |
| p99 long @0.55 | prio_edf = hinted | tie | 1.000, 0.991, 0.981 |
| p99 long @0.60 | prio_edf = hinted | tie | 1.000, 0.983, 1.000 |
| p99 long @0.65 | prio_edf = hinted | tie | 0.992, 1.008, 1.000 |
| p99 long @0.70 | prio_edf = hinted | tie | 0.959, 1.014, 1.042 |
| p99 long @0.75 | prio_edf = hinted | tie | 1.012, 1.041, 1.000 |
| p99 long @0.80 | prio_edf = hinted | tie | 0.985, 0.953, 0.986 |
| p99 long @0.85 | prio_edf = hinted | tie | 0.992, 1.047, 1.020 |
| p99 long @0.90 | prio_edf = hinted | inconclusive | 0.954, 1.062, 0.974 |
| p99 long @0.95 | prio_edf = hinted | inconclusive | 1.021, 0.885, 0.873 |
| p99 batch @0.50 | prio_edf = hinted | tie | 1.019, 1.019, 0.990 |
| p99 batch @0.55 | prio_edf = hinted | tie | 0.991, 1.009, 0.982 |
| p99 batch @0.60 | prio_edf = hinted | inconclusive | 1.054, 0.992, 1.015 |
| p99 batch @0.65 | prio_edf = hinted | tie | 0.994, 1.019, 0.994 |
| p99 batch @0.70 | prio_edf = hinted | inconclusive | 1.021, 1.068, 1.068 |
| p99 batch @0.75 | prio_edf = hinted | inconclusive | 0.935, 1.047, 0.988 |
| p99 batch @0.80 | prio_edf = hinted | inconclusive | 1.027, 0.949, 0.948 |
| p99 batch @0.85 | prio_edf = hinted | inconclusive | 1.060, 1.094, 1.049 |
| p99 batch @0.90 | prio_edf = hinted | inconclusive | 0.942, 1.113, 0.986 |
| p99 batch @0.95 | prio_edf = hinted | inconclusive | 1.015, 0.871, 0.862 |
| SLO-load | fifo+rx = edf+rx | tie | 1.015, 1.000, 1.000 |
| p99 short @0.50 | fifo+rx = edf+rx | tie | 0.982, 1.000, 0.982 |
| p99 short @0.55 | fifo+rx = edf+rx | tie | 1.016, 1.000, 1.000 |
| p99 short @0.60 | fifo+rx = edf+rx | tie | 0.972, 1.014, 1.014 |
| p99 short @0.65 | fifo+rx = edf+rx | tie | 1.035, 1.000, 1.000 |
| p99 short @0.70 | fifo+rx = edf+rx | tie | 0.991, 1.028, 0.991 |
| p99 short @0.75 | fifo+rx = edf+rx | tie | 0.956, 0.964, 1.047 |
| p99 short @0.80 | fifo+rx = edf+rx | tie | 1.011, 0.967, 0.989 |
| p99 short @0.85 | fifo+rx = edf+rx | inconclusive | 0.945, 1.057, 1.004 |
| p99 short @0.90 | fifo+rx = edf+rx | inconclusive | 0.912, 1.079, 1.060 |
| p99 short @0.95 | fifo+rx = edf+rx | inconclusive | 0.920, 1.331, 0.885 |
| p99 long @0.50 | fifo+rx = edf+rx | tie | 0.990, 1.010, 0.980 |
| p99 long @0.55 | fifo+rx = edf+rx | tie | 1.009, 1.019, 0.991 |
| p99 long @0.60 | fifo+rx = edf+rx | tie | 0.991, 1.009, 1.026 |
| p99 long @0.65 | fifo+rx = edf+rx | tie | 1.038, 1.000, 1.023 |
| p99 long @0.70 | fifo+rx = edf+rx | tie | 0.968, 1.047, 0.993 |
| p99 long @0.75 | fifo+rx = edf+rx | tie | 0.951, 0.967, 1.040 |
| p99 long @0.80 | fifo+rx = edf+rx | tie | 1.005, 0.982, 0.969 |
| p99 long @0.85 | fifo+rx = edf+rx | tie | 0.956, 1.030, 1.013 |
| p99 long @0.90 | fifo+rx = edf+rx | inconclusive | 0.926, 1.080, 1.063 |
| p99 long @0.95 | fifo+rx = edf+rx | inconclusive | 0.945, 1.345, 0.884 |
| p99 batch @0.50 | fifo+rx = edf+rx | tie | 0.990, 0.990, 0.990 |
| p99 batch @0.55 | fifo+rx = edf+rx | tie | 1.000, 1.019, 0.991 |
| p99 batch @0.60 | fifo+rx = edf+rx | tie | 1.009, 1.008, 0.992 |
| p99 batch @0.65 | fifo+rx = edf+rx | tie | 1.046, 1.023, 1.015 |
| p99 batch @0.70 | fifo+rx = edf+rx | tie | 1.000, 1.033, 0.987 |
| p99 batch @0.75 | fifo+rx = edf+rx | tie | 0.967, 0.962, 1.029 |
| p99 batch @0.80 | fifo+rx = edf+rx | tie | 1.000, 0.978, 0.982 |
| p99 batch @0.85 | fifo+rx = edf+rx | tie | 0.976, 1.037, 1.030 |
| p99 batch @0.90 | fifo+rx = edf+rx | inconclusive | 0.918, 1.103, 1.047 |
| p99 batch @0.95 | fifo+rx = edf+rx | inconclusive | 0.952, 1.326, 0.904 |
| SLO-load | prio+rx = prio_edf+rx | tie | 1.012, 1.000, 1.000 |
| p99 short @0.50 | prio+rx = prio_edf+rx | tie | 0.979, 1.000, 1.043 |
| p99 short @0.55 | prio+rx = prio_edf+rx | tie | 1.000, 0.981, 1.000 |
| p99 short @0.60 | prio+rx = prio_edf+rx | tie | 0.982, 1.000, 0.982 |
| p99 short @0.65 | prio+rx = prio_edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.70 | prio+rx = prio_edf+rx | tie | 1.017, 1.000, 1.000 |
| p99 short @0.75 | prio+rx = prio_edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.80 | prio+rx = prio_edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.85 | prio+rx = prio_edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.90 | prio+rx = prio_edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.95 | prio+rx = prio_edf+rx | inconclusive | 1.177, 1.213, 0.676 |
| p99 long @0.50 | prio+rx = prio_edf+rx | tie | 1.010, 0.990, 1.020 |
| p99 long @0.55 | prio+rx = prio_edf+rx | tie | 1.000, 0.991, 0.991 |
| p99 long @0.60 | prio+rx = prio_edf+rx | tie | 1.000, 1.026, 1.009 |
| p99 long @0.65 | prio+rx = prio_edf+rx | tie | 1.039, 1.023, 1.000 |
| p99 long @0.70 | prio+rx = prio_edf+rx | tie | 1.007, 1.000, 0.986 |
| p99 long @0.75 | prio+rx = prio_edf+rx | tie | 0.976, 1.030, 0.988 |
| p99 long @0.80 | prio+rx = prio_edf+rx | tie | 1.005, 1.000, 1.010 |
| p99 long @0.85 | prio+rx = prio_edf+rx | tie | 1.019, 1.023, 1.004 |
| p99 long @0.90 | prio+rx = prio_edf+rx | inconclusive | 0.936, 1.034, 1.084 |
| p99 long @0.95 | prio+rx = prio_edf+rx | inconclusive | 0.997, 1.026, 0.948 |
| p99 batch @0.50 | prio+rx = prio_edf+rx | tie | 1.000, 1.000, 1.009 |
| p99 batch @0.55 | prio+rx = prio_edf+rx | tie | 0.983, 0.958, 0.983 |
| p99 batch @0.60 | prio+rx = prio_edf+rx | tie | 1.029, 1.007, 1.015 |
| p99 batch @0.65 | prio+rx = prio_edf+rx | tie | 1.031, 1.038, 0.988 |
| p99 batch @0.70 | prio+rx = prio_edf+rx | tie | 1.035, 1.000, 1.000 |
| p99 batch @0.75 | prio+rx = prio_edf+rx | inconclusive | 0.935, 1.048, 1.008 |
| p99 batch @0.80 | prio+rx = prio_edf+rx | tie | 1.021, 0.992, 1.031 |
| p99 batch @0.85 | prio+rx = prio_edf+rx | inconclusive | 1.022, 0.968, 0.946 |
| p99 batch @0.90 | prio+rx = prio_edf+rx | inconclusive | 0.887, 1.084, 1.162 |
| p99 batch @0.95 | prio+rx = prio_edf+rx | inconclusive | 1.077, 1.034, 0.939 |
| SLO-load | prio+rx = hinted+rx | tie | 1.012, 1.000, 1.012 |
| p99 short @0.50 | prio+rx = hinted+rx | tie | 1.000, 1.021, 1.000 |
| p99 short @0.55 | prio+rx = hinted+rx | tie | 0.981, 0.981, 1.000 |
| p99 short @0.60 | prio+rx = hinted+rx | tie | 1.000, 1.000, 0.982 |
| p99 short @0.65 | prio+rx = hinted+rx | tie | 1.000, 1.000, 1.017 |
| p99 short @0.70 | prio+rx = hinted+rx | tie | 1.017, 1.000, 1.000 |
| p99 short @0.75 | prio+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.80 | prio+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.85 | prio+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.90 | prio+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.95 | prio+rx = hinted+rx | inconclusive | 1.135, 0.514, 0.288 |
| p99 long @0.50 | prio+rx = hinted+rx | tie | 1.020, 1.000, 1.000 |
| p99 long @0.55 | prio+rx = hinted+rx | tie | 1.000, 1.000, 0.981 |
| p99 long @0.60 | prio+rx = hinted+rx | tie | 0.991, 1.018, 0.991 |
| p99 long @0.65 | prio+rx = hinted+rx | tie | 1.016, 1.023, 1.031 |
| p99 long @0.70 | prio+rx = hinted+rx | tie | 0.986, 1.007, 1.014 |
| p99 long @0.75 | prio+rx = hinted+rx | tie | 1.006, 1.037, 1.000 |
| p99 long @0.80 | prio+rx = hinted+rx | tie | 1.005, 1.010, 1.020 |
| p99 long @0.85 | prio+rx = hinted+rx | tie | 0.984, 0.988, 1.004 |
| p99 long @0.90 | prio+rx = hinted+rx | inconclusive | 0.970, 0.979, 1.068 |
| p99 long @0.95 | prio+rx = hinted+rx | inconclusive | 0.989, 0.898, 0.779 |
| p99 batch @0.50 | prio+rx = hinted+rx | tie | 1.019, 1.019, 0.981 |
| p99 batch @0.55 | prio+rx = hinted+rx | tie | 0.975, 0.975, 0.966 |
| p99 batch @0.60 | prio+rx = hinted+rx | tie | 1.029, 1.015, 1.022 |
| p99 batch @0.65 | prio+rx = hinted+rx | inconclusive | 1.012, 1.051, 1.074 |
| p99 batch @0.70 | prio+rx = hinted+rx | tie | 0.990, 0.985, 0.995 |
| p99 batch @0.75 | prio+rx = hinted+rx | inconclusive | 0.942, 1.012, 1.027 |
| p99 batch @0.80 | prio+rx = hinted+rx | inconclusive | 0.984, 0.987, 1.071 |
| p99 batch @0.85 | prio+rx = hinted+rx | tie | 0.955, 0.996, 0.959 |
| p99 batch @0.90 | prio+rx = hinted+rx | inconclusive | 0.929, 0.927, 1.073 |
| p99 batch @0.95 | prio+rx = hinted+rx | inconclusive | 1.177, 0.902, 0.801 |
| SLO-load | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.012 |
| p99 short @0.50 | prio_edf+rx = hinted+rx | tie | 1.021, 1.021, 0.959 |
| p99 short @0.55 | prio_edf+rx = hinted+rx | tie | 0.981, 1.000, 1.000 |
| p99 short @0.60 | prio_edf+rx = hinted+rx | tie | 1.018, 1.000, 1.000 |
| p99 short @0.65 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.017 |
| p99 short @0.70 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.75 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.80 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.85 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.90 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.95 | prio_edf+rx = hinted+rx | inconclusive | 0.964, 0.424, 0.426 |
| p99 long @0.50 | prio_edf+rx = hinted+rx | tie | 1.010, 1.010, 0.980 |
| p99 long @0.55 | prio_edf+rx = hinted+rx | tie | 1.000, 1.009, 0.991 |
| p99 long @0.60 | prio_edf+rx = hinted+rx | tie | 0.991, 0.991, 0.983 |
| p99 long @0.65 | prio_edf+rx = hinted+rx | tie | 0.977, 1.000, 1.031 |
| p99 long @0.70 | prio_edf+rx = hinted+rx | tie | 0.980, 1.007, 1.028 |
| p99 long @0.75 | prio_edf+rx = hinted+rx | tie | 1.030, 1.006, 1.012 |
| p99 long @0.80 | prio_edf+rx = hinted+rx | tie | 1.000, 1.010, 1.010 |
| p99 long @0.85 | prio_edf+rx = hinted+rx | tie | 0.966, 0.966, 1.000 |
| p99 long @0.90 | prio_edf+rx = hinted+rx | inconclusive | 1.037, 0.947, 0.985 |
| p99 long @0.95 | prio_edf+rx = hinted+rx | inconclusive | 0.992, 0.876, 0.822 |
| p99 batch @0.50 | prio_edf+rx = hinted+rx | tie | 1.019, 1.019, 0.972 |
| p99 batch @0.55 | prio_edf+rx = hinted+rx | tie | 0.991, 1.018, 0.983 |
| p99 batch @0.60 | prio_edf+rx = hinted+rx | tie | 1.000, 1.007, 1.007 |
| p99 batch @0.65 | prio_edf+rx = hinted+rx | inconclusive | 0.982, 1.012, 1.087 |
| p99 batch @0.70 | prio_edf+rx = hinted+rx | tie | 0.957, 0.985, 0.995 |
| p99 batch @0.75 | prio_edf+rx = hinted+rx | tie | 1.008, 0.966, 1.019 |
| p99 batch @0.80 | prio_edf+rx = hinted+rx | tie | 0.963, 0.995, 1.039 |
| p99 batch @0.85 | prio_edf+rx = hinted+rx | inconclusive | 0.935, 1.029, 1.013 |
| p99 batch @0.90 | prio_edf+rx = hinted+rx | inconclusive | 1.048, 0.854, 0.923 |
| p99 batch @0.95 | prio_edf+rx = hinted+rx | inconclusive | 1.093, 0.872, 0.853 |
| SLO-load | prio+cap = prio_edf+cap | tie | 0.988, 1.000, 1.000 |
| p99 short @0.50 | prio+cap = prio_edf+cap | tie | 1.000, 1.021, 1.000 |
| p99 short @0.55 | prio+cap = prio_edf+cap | tie | 1.000, 1.000, 1.000 |
| p99 short @0.60 | prio+cap = prio_edf+cap | tie | 1.018, 1.000, 0.983 |
| p99 short @0.65 | prio+cap = prio_edf+cap | tie | 1.000, 1.000, 1.000 |
| p99 short @0.70 | prio+cap = prio_edf+cap | tie | 0.985, 0.985, 1.000 |
| p99 short @0.75 | prio+cap = prio_edf+cap | tie | 0.986, 1.000, 1.014 |
| p99 short @0.80 | prio+cap = prio_edf+cap | tie | 1.000, 1.013, 1.013 |
| p99 short @0.85 | prio+cap = prio_edf+cap | tie | 1.000, 1.024, 1.000 |
| p99 short @0.90 | prio+cap = prio_edf+cap | inconclusive | 0.968, 0.877, 1.103 |
| p99 short @0.95 | prio+cap = prio_edf+cap | inconclusive | 0.924, 0.690, 1.044 |
| p99 long @0.50 | prio+cap = prio_edf+cap | tie | 1.000, 1.020, 0.990 |
| p99 long @0.55 | prio+cap = prio_edf+cap | tie | 1.009, 1.000, 1.000 |
| p99 long @0.60 | prio+cap = prio_edf+cap | tie | 1.009, 0.991, 0.991 |
| p99 long @0.65 | prio+cap = prio_edf+cap | tie | 1.008, 0.992, 1.008 |
| p99 long @0.70 | prio+cap = prio_edf+cap | tie | 1.000, 0.973, 0.993 |
| p99 long @0.75 | prio+cap = prio_edf+cap | tie | 0.983, 1.012, 1.030 |
| p99 long @0.80 | prio+cap = prio_edf+cap | tie | 1.005, 0.990, 1.035 |
| p99 long @0.85 | prio+cap = prio_edf+cap | inconclusive | 0.993, 1.071, 1.023 |
| p99 long @0.90 | prio+cap = prio_edf+cap | inconclusive | 1.014, 0.890, 1.125 |
| p99 long @0.95 | prio+cap = prio_edf+cap | inconclusive | 0.915, 0.708, 1.035 |
| p99 batch @0.50 | prio+cap = prio_edf+cap | tie | 1.000, 1.010, 1.000 |
| p99 batch @0.55 | prio+cap = prio_edf+cap | tie | 1.035, 0.974, 1.017 |
| p99 batch @0.60 | prio+cap = prio_edf+cap | tie | 1.008, 0.964, 0.978 |
| p99 batch @0.65 | prio+cap = prio_edf+cap | tie | 0.994, 1.013, 1.026 |
| p99 batch @0.70 | prio+cap = prio_edf+cap | inconclusive | 0.995, 0.921, 0.980 |
| p99 batch @0.75 | prio+cap = prio_edf+cap | inconclusive | 0.992, 1.057, 1.037 |
| p99 batch @0.80 | prio+cap = prio_edf+cap | inconclusive | 0.966, 1.008, 1.066 |
| p99 batch @0.85 | prio+cap = prio_edf+cap | inconclusive | 0.979, 1.091, 1.082 |
| p99 batch @0.90 | prio+cap = prio_edf+cap | tie | 0.992, 0.988, 1.005 |
| p99 batch @0.95 | prio+cap = prio_edf+cap | inconclusive | 0.923, 0.695, 1.031 |
| SLO-load | prio+cap = hinted+cap | tie | 0.988, 1.000, 1.000 |
| p99 short @0.50 | prio+cap = hinted+cap | tie | 1.000, 1.000, 1.000 |
| p99 short @0.55 | prio+cap = hinted+cap | tie | 1.000, 1.000, 1.000 |
| p99 short @0.60 | prio+cap = hinted+cap | tie | 1.018, 1.000, 0.983 |
| p99 short @0.65 | prio+cap = hinted+cap | tie | 1.016, 1.016, 1.016 |
| p99 short @0.70 | prio+cap = hinted+cap | tie | 1.000, 1.000, 1.000 |
| p99 short @0.75 | prio+cap = hinted+cap | tie | 1.000, 0.986, 1.000 |
| p99 short @0.80 | prio+cap = hinted+cap | tie | 0.987, 1.000, 1.013 |
| p99 short @0.85 | prio+cap = hinted+cap | tie | 1.012, 1.000, 1.024 |
| p99 short @0.90 | prio+cap = hinted+cap | inconclusive | 0.936, 1.066, 1.234 |
| p99 short @0.95 | prio+cap = hinted+cap | inconclusive | 0.933, 0.704, 0.987 |
| p99 long @0.50 | prio+cap = hinted+cap | tie | 1.000, 1.010, 0.990 |
| p99 long @0.55 | prio+cap = hinted+cap | tie | 1.009, 1.000, 0.981 |
| p99 long @0.60 | prio+cap = hinted+cap | tie | 1.000, 0.991, 1.000 |
| p99 long @0.65 | prio+cap = hinted+cap | tie | 0.992, 1.015, 1.031 |
| p99 long @0.70 | prio+cap = hinted+cap | tie | 1.020, 0.993, 1.021 |
| p99 long @0.75 | prio+cap = hinted+cap | tie | 0.994, 0.959, 1.006 |
| p99 long @0.80 | prio+cap = hinted+cap | tie | 0.953, 0.981, 1.050 |
| p99 long @0.85 | prio+cap = hinted+cap | tie | 1.037, 1.022, 1.038 |
| p99 long @0.90 | prio+cap = hinted+cap | inconclusive | 0.981, 1.034, 1.204 |
| p99 long @0.95 | prio+cap = hinted+cap | inconclusive | 0.939, 0.717, 0.984 |
| p99 batch @0.50 | prio+cap = hinted+cap | tie | 0.990, 1.000, 1.029 |
| p99 batch @0.55 | prio+cap = hinted+cap | tie | 1.009, 0.991, 1.009 |
| p99 batch @0.60 | prio+cap = hinted+cap | tie | 1.045, 0.956, 0.993 |
| p99 batch @0.65 | prio+cap = hinted+cap | tie | 1.000, 1.013, 1.032 |
| p99 batch @0.70 | prio+cap = hinted+cap | tie | 1.005, 0.980, 0.990 |
| p99 batch @0.75 | prio+cap = hinted+cap | inconclusive | 0.977, 0.908, 1.016 |
| p99 batch @0.80 | prio+cap = hinted+cap | inconclusive | 0.910, 0.997, 1.111 |
| p99 batch @0.85 | prio+cap = hinted+cap | inconclusive | 1.023, 1.044, 1.086 |
| p99 batch @0.90 | prio+cap = hinted+cap | tie | 0.989, 1.005, 1.016 |
| p99 batch @0.95 | prio+cap = hinted+cap | inconclusive | 0.976, 0.706, 0.964 |
| SLO-load | prio_edf+cap = hinted+cap | tie | 1.000, 1.000, 1.000 |
| p99 short @0.50 | prio_edf+cap = hinted+cap | tie | 1.000, 0.980, 1.000 |
| p99 short @0.55 | prio_edf+cap = hinted+cap | tie | 1.000, 1.000, 1.000 |
| p99 short @0.60 | prio_edf+cap = hinted+cap | tie | 1.000, 1.000, 1.000 |
| p99 short @0.65 | prio_edf+cap = hinted+cap | tie | 1.016, 1.016, 1.016 |
| p99 short @0.70 | prio_edf+cap = hinted+cap | tie | 1.016, 1.016, 1.000 |
| p99 short @0.75 | prio_edf+cap = hinted+cap | tie | 1.014, 0.986, 0.986 |
| p99 short @0.80 | prio_edf+cap = hinted+cap | tie | 0.987, 0.987, 1.000 |
| p99 short @0.85 | prio_edf+cap = hinted+cap | tie | 1.012, 0.976, 1.024 |
| p99 short @0.90 | prio_edf+cap = hinted+cap | inconclusive | 0.967, 1.215, 1.119 |
| p99 short @0.95 | prio_edf+cap = hinted+cap | inconclusive | 1.010, 1.020, 0.945 |
| p99 long @0.50 | prio_edf+cap = hinted+cap | tie | 1.000, 0.990, 1.000 |
| p99 long @0.55 | prio_edf+cap = hinted+cap | tie | 1.000, 1.000, 0.981 |
| p99 long @0.60 | prio_edf+cap = hinted+cap | tie | 0.991, 1.000, 1.009 |
| p99 long @0.65 | prio_edf+cap = hinted+cap | tie | 0.985, 1.023, 1.023 |
| p99 long @0.70 | prio_edf+cap = hinted+cap | tie | 1.020, 1.021, 1.028 |
| p99 long @0.75 | prio_edf+cap = hinted+cap | inconclusive | 1.012, 0.948, 0.976 |
| p99 long @0.80 | prio_edf+cap = hinted+cap | inconclusive | 0.948, 0.990, 1.014 |
| p99 long @0.85 | prio_edf+cap = hinted+cap | tie | 1.045, 0.955, 1.015 |
| p99 long @0.90 | prio_edf+cap = hinted+cap | inconclusive | 0.968, 1.161, 1.071 |
| p99 long @0.95 | prio_edf+cap = hinted+cap | tie | 1.026, 1.012, 0.951 |
| p99 batch @0.50 | prio_edf+cap = hinted+cap | tie | 0.990, 0.990, 1.029 |
| p99 batch @0.55 | prio_edf+cap = hinted+cap | tie | 0.975, 1.018, 0.991 |
| p99 batch @0.60 | prio_edf+cap = hinted+cap | tie | 1.037, 0.992, 1.015 |
| p99 batch @0.65 | prio_edf+cap = hinted+cap | tie | 1.006, 1.000, 1.006 |
| p99 batch @0.70 | prio_edf+cap = hinted+cap | inconclusive | 1.010, 1.065, 1.010 |
| p99 batch @0.75 | prio_edf+cap = hinted+cap | inconclusive | 0.985, 0.859, 0.980 |
| p99 batch @0.80 | prio_edf+cap = hinted+cap | inconclusive | 0.942, 0.989, 1.042 |
| p99 batch @0.85 | prio_edf+cap = hinted+cap | tie | 1.044, 0.957, 1.004 |
| p99 batch @0.90 | prio_edf+cap = hinted+cap | tie | 0.997, 1.017, 1.011 |
| p99 batch @0.95 | prio_edf+cap = hinted+cap | inconclusive | 1.057, 1.015, 0.935 |
| SLO-load | prio+promote = prio_edf+promote | tie | 1.012, 1.000, 1.000 |
| p99 short @0.50 | prio+promote = prio_edf+promote | tie | 1.021, 1.021, 1.000 |
| p99 short @0.55 | prio+promote = prio_edf+promote | tie | 0.981, 1.019, 1.000 |
| p99 short @0.60 | prio+promote = prio_edf+promote | tie | 1.000, 0.983, 1.000 |
| p99 short @0.65 | prio+promote = prio_edf+promote | tie | 1.016, 1.000, 1.000 |
| p99 short @0.70 | prio+promote = prio_edf+promote | tie | 1.016, 1.016, 1.016 |
| p99 short @0.75 | prio+promote = prio_edf+promote | tie | 1.014, 1.000, 1.000 |
| p99 short @0.80 | prio+promote = prio_edf+promote | tie | 1.000, 1.013, 1.000 |
| p99 short @0.85 | prio+promote = prio_edf+promote | tie | 1.012, 1.012, 0.977 |
| p99 short @0.90 | prio+promote = prio_edf+promote | inconclusive | 0.979, 1.160, 1.050 |
| p99 short @0.95 | prio+promote = prio_edf+promote | inconclusive | 0.882, 1.616, 1.014 |
| p99 long @0.50 | prio+promote = prio_edf+promote | tie | 1.000, 1.010, 0.990 |
| p99 long @0.55 | prio+promote = prio_edf+promote | tie | 1.000, 1.000, 0.981 |
| p99 long @0.60 | prio+promote = prio_edf+promote | tie | 1.017, 0.974, 0.983 |
| p99 long @0.65 | prio+promote = prio_edf+promote | tie | 1.023, 0.969, 1.016 |
| p99 long @0.70 | prio+promote = prio_edf+promote | tie | 1.000, 1.028, 0.987 |
| p99 long @0.75 | prio+promote = prio_edf+promote | tie | 1.006, 1.006, 1.000 |
| p99 long @0.80 | prio+promote = prio_edf+promote | tie | 0.977, 0.995, 0.951 |
| p99 long @0.85 | prio+promote = prio_edf+promote | inconclusive | 1.013, 1.020, 0.905 |
| p99 long @0.90 | prio+promote = prio_edf+promote | tie | 1.014, 1.024, 1.010 |
| p99 long @0.95 | prio+promote = prio_edf+promote | inconclusive | 0.882, 1.599, 1.017 |
| p99 batch @0.50 | prio+promote = prio_edf+promote | tie | 1.000, 1.019, 0.991 |
| p99 batch @0.55 | prio+promote = prio_edf+promote | tie | 1.026, 1.018, 0.991 |
| p99 batch @0.60 | prio+promote = prio_edf+promote | tie | 1.008, 0.963, 1.007 |
| p99 batch @0.65 | prio+promote = prio_edf+promote | tie | 1.046, 0.994, 1.000 |
| p99 batch @0.70 | prio+promote = prio_edf+promote | inconclusive | 1.000, 1.079, 0.969 |
| p99 batch @0.75 | prio+promote = prio_edf+promote | tie | 1.032, 1.000, 0.980 |
| p99 batch @0.80 | prio+promote = prio_edf+promote | tie | 1.003, 0.971, 0.975 |
| p99 batch @0.85 | prio+promote = prio_edf+promote | tie | 1.012, 1.023, 0.966 |
| p99 batch @0.90 | prio+promote = prio_edf+promote | tie | 1.005, 1.030, 1.008 |
| p99 batch @0.95 | prio+promote = prio_edf+promote | inconclusive | 0.907, 1.615, 1.002 |
| SLO-load | prio+promote = hinted+promote | tie | 1.012, 1.000, 1.000 |
| p99 short @0.50 | prio+promote = hinted+promote | tie | 1.021, 1.000, 1.000 |
| p99 short @0.55 | prio+promote = hinted+promote | tie | 0.981, 1.000, 1.000 |
| p99 short @0.60 | prio+promote = hinted+promote | tie | 1.000, 1.000, 1.000 |
| p99 short @0.65 | prio+promote = hinted+promote | tie | 1.000, 1.000, 1.016 |
| p99 short @0.70 | prio+promote = hinted+promote | tie | 1.016, 1.016, 1.000 |
| p99 short @0.75 | prio+promote = hinted+promote | tie | 1.000, 1.000, 1.000 |
| p99 short @0.80 | prio+promote = hinted+promote | tie | 0.987, 1.013, 0.987 |
| p99 short @0.85 | prio+promote = hinted+promote | tie | 0.988, 1.012, 0.989 |
| p99 short @0.90 | prio+promote = hinted+promote | inconclusive | 0.826, 1.059, 1.650 |
| p99 short @0.95 | prio+promote = hinted+promote | inconclusive | 1.015, 0.881, 1.249 |
| p99 long @0.50 | prio+promote = hinted+promote | tie | 1.000, 1.010, 0.990 |
| p99 long @0.55 | prio+promote = hinted+promote | tie | 1.009, 1.009, 1.000 |
| p99 long @0.60 | prio+promote = hinted+promote | tie | 1.009, 0.991, 0.991 |
| p99 long @0.65 | prio+promote = hinted+promote | tie | 1.039, 0.985, 1.008 |
| p99 long @0.70 | prio+promote = hinted+promote | tie | 1.042, 1.034, 0.960 |
| p99 long @0.75 | prio+promote = hinted+promote | tie | 0.994, 1.000, 0.994 |
| p99 long @0.80 | prio+promote = hinted+promote | tie | 0.959, 1.010, 0.955 |
| p99 long @0.85 | prio+promote = hinted+promote | inconclusive | 0.955, 1.056, 0.962 |
| p99 long @0.90 | prio+promote = hinted+promote | inconclusive | 0.974, 1.012, 1.163 |
| p99 long @0.95 | prio+promote = hinted+promote | inconclusive | 0.993, 0.883, 1.234 |
| p99 batch @0.50 | prio+promote = hinted+promote | tie | 1.010, 1.010, 0.981 |
| p99 batch @0.55 | prio+promote = hinted+promote | tie | 1.009, 1.018, 1.017 |
| p99 batch @0.60 | prio+promote = hinted+promote | tie | 1.015, 1.007, 0.993 |
| p99 batch @0.65 | prio+promote = hinted+promote | inconclusive | 1.066, 1.013, 0.994 |
| p99 batch @0.70 | prio+promote = hinted+promote | inconclusive | 1.032, 1.053, 0.949 |
| p99 batch @0.75 | prio+promote = hinted+promote | tie | 0.964, 1.035, 0.992 |
| p99 batch @0.80 | prio+promote = hinted+promote | tie | 0.994, 0.977, 0.958 |
| p99 batch @0.85 | prio+promote = hinted+promote | tie | 0.980, 1.028, 0.993 |
| p99 batch @0.90 | prio+promote = hinted+promote | tie | 0.985, 1.020, 1.050 |
| p99 batch @0.95 | prio+promote = hinted+promote | inconclusive | 1.042, 0.882, 1.234 |
| SLO-load | prio_edf+promote = hinted+promote | tie | 1.000, 1.000, 1.000 |
| p99 short @0.50 | prio_edf+promote = hinted+promote | tie | 1.000, 0.980, 1.000 |
| p99 short @0.55 | prio_edf+promote = hinted+promote | tie | 1.000, 0.981, 1.000 |
| p99 short @0.60 | prio_edf+promote = hinted+promote | tie | 1.000, 1.018, 1.000 |
| p99 short @0.65 | prio_edf+promote = hinted+promote | tie | 0.984, 1.000, 1.016 |
| p99 short @0.70 | prio_edf+promote = hinted+promote | tie | 1.000, 1.000, 0.985 |
| p99 short @0.75 | prio_edf+promote = hinted+promote | tie | 0.986, 1.000, 1.000 |
| p99 short @0.80 | prio_edf+promote = hinted+promote | tie | 0.987, 1.000, 0.987 |
| p99 short @0.85 | prio_edf+promote = hinted+promote | tie | 0.977, 1.000, 1.012 |
| p99 short @0.90 | prio_edf+promote = hinted+promote | inconclusive | 0.844, 0.912, 1.571 |
| p99 short @0.95 | prio_edf+promote = hinted+promote | inconclusive | 1.151, 0.545, 1.232 |
| p99 long @0.50 | prio_edf+promote = hinted+promote | tie | 1.000, 1.000, 1.000 |
| p99 long @0.55 | prio_edf+promote = hinted+promote | tie | 1.009, 1.009, 1.019 |
| p99 long @0.60 | prio_edf+promote = hinted+promote | tie | 0.991, 1.018, 1.009 |
| p99 long @0.65 | prio_edf+promote = hinted+promote | tie | 1.015, 1.016, 0.992 |
| p99 long @0.70 | prio_edf+promote = hinted+promote | tie | 1.042, 1.007, 0.973 |
| p99 long @0.75 | prio_edf+promote = hinted+promote | tie | 0.988, 0.994, 0.994 |
| p99 long @0.80 | prio_edf+promote = hinted+promote | tie | 0.981, 1.014, 1.005 |
| p99 long @0.85 | prio_edf+promote = hinted+promote | inconclusive | 0.942, 1.036, 1.063 |
| p99 long @0.90 | prio_edf+promote = hinted+promote | inconclusive | 0.961, 0.988, 1.151 |
| p99 long @0.95 | prio_edf+promote = hinted+promote | inconclusive | 1.125, 0.552, 1.213 |
| p99 batch @0.50 | prio_edf+promote = hinted+promote | tie | 1.010, 0.991, 0.991 |
| p99 batch @0.55 | prio_edf+promote = hinted+promote | tie | 0.983, 1.000, 1.026 |
| p99 batch @0.60 | prio_edf+promote = hinted+promote | tie | 1.008, 1.047, 0.985 |
| p99 batch @0.65 | prio_edf+promote = hinted+promote | tie | 1.019, 1.019, 0.994 |
| p99 batch @0.70 | prio_edf+promote = hinted+promote | tie | 1.032, 0.976, 0.979 |
| p99 batch @0.75 | prio_edf+promote = hinted+promote | inconclusive | 0.934, 1.035, 1.012 |
| p99 batch @0.80 | prio_edf+promote = hinted+promote | tie | 0.991, 1.006, 0.983 |
| p99 batch @0.85 | prio_edf+promote = hinted+promote | tie | 0.969, 1.005, 1.028 |
| p99 batch @0.90 | prio_edf+promote = hinted+promote | tie | 0.981, 0.990, 1.041 |
| p99 batch @0.95 | prio_edf+promote = hinted+promote | inconclusive | 1.149, 0.546, 1.232 |

A/A noise range on SLO-load: none (no pair called different). On p99: x1.099 at 0.80, x1.414 at 0.85, x2.129 at 0.90, x2.835 at 0.95.

## T2: rho = 0.80

Medians of repeats: p99 and mean latency (us), served = answered / sent.

| config | short p99 | short mean | short served | long p99 | long mean | long served | batch p99 | batch mean | batch served |
|---|---|---|---|---|---|---|---|---|---|
| fifo | 175 | 33.7 | 100.00% | 220 | 78.8 | 100.00% | 221 | 78.7 | 100.00% |
| prio | 75 | 26.0 | 100.00% | 203 | 77.4 | 100.00% | 334 | 86.0 | 100.00% |
| prio_edf | 75 | 26.1 | 100.00% | 207 | 77.9 | 100.00% | 364 | 87.2 | 100.00% |
| hinted | 75 | 26.0 | 100.00% | 204 | 77.3 | 100.00% | 346 | 86.5 | 100.00% |
| edf | 170 | 33.4 | 100.00% | 215 | 78.2 | 100.00% | 215 | 78.4 | 100.00% |
| fifo+rx | 174 | 34.1 | 100.00% | 223 | 79.1 | 100.00% | 224 | 79.0 | 100.00% |
| prio+rx | 63 | 24.7 | 100.00% | 203 | 77.8 | 100.00% | 371 | 89.2 | 100.00% |
| prio_edf+rx | 63 | 24.4 | 100.00% | 204 | 77.2 | 100.00% | 368 | 88.5 | 100.00% |
| hinted+rx | 63 | 24.5 | 100.00% | 206 | 77.7 | 100.00% | 368 | 88.5 | 100.00% |
| edf+rx | 174 | 33.6 | 100.00% | 222 | 78.6 | 100.00% | 220 | 78.7 | 100.00% |
| prio+cap | 75 | 26.1 | 100.00% | 210 | 77.8 | 100.00% | 357 | 86.5 | 100.00% |
| prio_edf+cap | 76 | 26.1 | 100.00% | 208 | 77.8 | 100.00% | 360 | 87.2 | 100.00% |
| hinted+cap | 75 | 26.1 | 100.00% | 206 | 77.8 | 100.00% | 356 | 87.0 | 100.00% |
| edf+cap | 160 | 33.4 | 100.00% | 231 | 79.3 | 100.00% | 235 | 79.2 | 100.00% |
| prio+promote | 76 | 26.3 | 100.00% | 220 | 78.4 | 100.00% | 345 | 86.2 | 100.00% |
| prio_edf+promote | 76 | 26.1 | 100.00% | 212 | 77.9 | 100.00% | 340 | 85.7 | 100.00% |
| hinted+promote | 75 | 26.1 | 100.00% | 212 | 77.8 | 100.00% | 337 | 85.4 | 100.00% |

## T2: rho = 0.90

Medians of repeats: p99 and mean latency (us), served = answered / sent.

| config | short p99 | short mean | short served | long p99 | long mean | long served | batch p99 | batch mean | batch served |
|---|---|---|---|---|---|---|---|---|---|
| fifo | 388 | 68.7 | 100.00% | 427 | 113.6 | 100.00% | 438 | 114.0 | 100.00% |
| prio | 88 | 36.0 | 100.00% | 382 | 105.2 | 100.00% | 923 | 154.6 | 100.00% |
| prio_edf | 88 | 36.0 | 100.00% | 391 | 106.3 | 100.00% | 955 | 159.0 | 100.00% |
| hinted | 88 | 36.0 | 100.00% | 391 | 105.6 | 100.00% | 1005 | 159.8 | 100.00% |
| edf | 406 | 71.1 | 100.00% | 453 | 116.5 | 100.00% | 456 | 116.1 | 100.00% |
| fifo+rx | 419 | 71.3 | 100.00% | 461 | 115.7 | 100.00% | 456 | 116.8 | 100.00% |
| prio+rx | 65 | 31.4 | 100.00% | 380 | 104.7 | 100.00% | 995 | 165.1 | 100.00% |
| prio_edf+rx | 65 | 31.3 | 100.00% | 393 | 105.3 | 100.00% | 1040 | 169.9 | 100.00% |
| hinted+rx | 65 | 31.3 | 100.00% | 392 | 104.4 | 100.00% | 960 | 163.9 | 100.00% |
| edf+rx | 427 | 72.2 | 100.00% | 471 | 117.0 | 100.00% | 471 | 117.1 | 100.00% |
| prio+cap | 122 | 38.4 | 100.00% | 486 | 110.0 | 100.00% | 650 | 151.0 | 100.00% |
| prio_edf+cap | 118 | 38.3 | 100.00% | 493 | 108.9 | 100.00% | 647 | 148.7 | 100.00% |
| hinted+cap | 130 | 39.5 | 100.00% | 519 | 111.6 | 100.00% | 653 | 151.7 | 100.00% |
| edf+cap | 210 | 64.3 | 100.00% | 557 | 121.4 | 100.00% | 555 | 121.9 | 100.00% |
| prio+promote | 187 | 40.2 | 100.00% | 413 | 110.7 | 100.00% | 600 | 140.5 | 100.00% |
| prio_edf+promote | 217 | 41.0 | 100.00% | 423 | 112.4 | 100.00% | 611 | 143.6 | 100.00% |
| hinted+promote | 200 | 40.4 | 100.00% | 418 | 111.3 | 100.00% | 605 | 141.3 | 100.00% |

## Secondary: each kind's p99 per sweep level, paired rule

H = higher p99 (worse), L = lower, T = tie, I = inconclusive; * = noise-limited.

| comparison | kind | 0.50 | 0.55 | 0.60 | 0.65 | 0.70 | 0.75 | 0.80 | 0.85 | 0.90 | 0.95 | 1.00 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fifo+rx vs fifo fifo | short | T | T | T | T | I | I | T | T | I | I | - |
| fifo+rx vs fifo fifo | long | T | T | T | T | I | I | T | T | I | I | - |
| fifo+rx vs fifo fifo | batch | T | T | T | T | T | T | T | T | I | I | - |
| fifo+rx vs plain fifo | short | T | T | T | T | I | I | T | T | I | I | - |
| fifo+rx vs plain fifo | long | T | T | T | T | I | I | T | T | I | I | - |
| fifo+rx vs plain fifo | batch | T | T | T | T | T | T | T | T | I | I | - |
| prio vs fifo fifo | short | L | L | L | L | L | L | L | L | L | L | - |
| prio vs fifo fifo | long | T | T | T | T | I | I | L* | L* | L* | L* | - |
| prio vs fifo fifo | batch | I | H | H | H | H | H | H | H | H | H* | - |
| prio+rx vs fifo fifo | short | L | L | L | L | L | L | L | L | L | L | - |
| prio+rx vs fifo fifo | long | T | T | T | T | T | L | L* | L* | L* | I | - |
| prio+rx vs fifo fifo | batch | I | H | H | H | H | H | H | H | H | H | - |
| prio+rx vs plain prio | short | T | T | T | T | I | L | L | L* | L* | I | - |
| prio+rx vs plain prio | long | T | T | T | T | T | T | T | T | I | I | - |
| prio+rx vs plain prio | batch | T | T | T | T | I | I | I | I | I | I | - |
| prio+cap vs fifo fifo | short | L | L | L | L | L | L | L | L | L | H* | - |
| prio+cap vs fifo fifo | long | T | T | T | T | T | I | I | L* | I | H* | - |
| prio+cap vs fifo fifo | batch | I | H | H | H | H | H | H | H | H* | H* | - |
| prio+cap vs plain prio | short | T | T | T | T | T | T | T | T | H* | H | - |
| prio+cap vs plain prio | long | T | T | T | T | T | T | I | I | H* | H* | - |
| prio+cap vs plain prio | batch | T | T | T | T | I | I | I | I | L* | L* | - |
| prio+promote vs fifo fifo | short | L | L | L | L | L | L | L | L | L | I | - |
| prio+promote vs fifo fifo | long | T | T | T | T | T | I | T | I | I | I | - |
| prio+promote vs fifo fifo | batch | I | H | H | H | H | H | H | H* | H* | I | - |
| prio+promote vs plain prio | short | T | T | T | T | T | T | T | I | H | H | - |
| prio+promote vs plain prio | long | T | T | T | T | T | T | I | H* | I | H* | - |
| prio+promote vs plain prio | batch | T | T | T | T | T | T | T | L* | L* | L* | - |
| prio_edf vs fifo fifo | short | L | L | L | L | L | L | L | L | L | L | - |
| prio_edf vs fifo fifo | long | T | T | T | T | I | I | I | L* | L* | L* | - |
| prio_edf vs fifo fifo | batch | I | H | H | H | H | H | H | H | H | H | - |
| prio_edf vs rung below prio | short | T | T | T | T | T | T | T | T | T | I | - |
| prio_edf vs rung below prio | long | T | T | T | T | T | T | I | T | I | I | - |
| prio_edf vs rung below prio | batch | T | T | T | T | T | T | I | T | I | I | - |
| prio_edf+rx vs fifo fifo | short | L | L | L | L | L | L | L | L | L | L | - |
| prio_edf+rx vs fifo fifo | long | T | T | T | T | T | I | L* | L* | L* | L* | - |
| prio_edf+rx vs fifo fifo | batch | I | H | H | H | H | H | H | H | H | H | - |
| prio_edf+rx vs plain prio_edf | short | T | T | T | T | T | L | L | L* | L* | H* | - |
| prio_edf+rx vs plain prio_edf | long | T | T | T | T | T | T | T | T | I | H* | - |
| prio_edf+rx vs plain prio_edf | batch | T | T | I | I | H | I | I | H* | I | H* | - |
| prio_edf+cap vs fifo fifo | short | L | L | L | L | L | L | L | L | L | H* | - |
| prio_edf+cap vs fifo fifo | long | T | T | T | T | I | I | I | L* | I | H* | - |
| prio_edf+cap vs fifo fifo | batch | I | H | H | H | H | H | H | H | H* | H* | - |
| prio_edf+cap vs plain prio_edf | short | T | T | T | T | T | T | T | T | H* | H | - |
| prio_edf+cap vs plain prio_edf | long | T | T | T | T | T | T | T | H* | H* | H* | - |
| prio_edf+cap vs plain prio_edf | batch | T | T | T | T | T | I | I | I | L* | L* | - |
| prio_edf+promote vs fifo fifo | short | L | L | L | L | L | L | L | L | L* | I | - |
| prio_edf+promote vs fifo fifo | long | T | T | T | I | T | I | T | T | I | I | - |
| prio_edf+promote vs fifo fifo | batch | H | H | H | H | H | H | H | H* | H* | I | - |
| prio_edf+promote vs plain prio_edf | short | T | T | T | T | T | T | T | I | H | H | - |
| prio_edf+promote vs plain prio_edf | long | T | T | T | T | T | I | T | H* | I | H* | - |
| prio_edf+promote vs plain prio_edf | batch | T | T | T | T | I | I | I | L* | L* | L* | - |
| hinted vs fifo fifo | short | L | L | L | L | L | L | L | L | L | L | - |
| hinted vs fifo fifo | long | T | T | T | T | T | I | L* | L* | L* | L* | - |
| hinted vs fifo fifo | batch | I | I | H | H | H | H | H | H | H | H* | - |
| hinted vs rung below prio_edf | short | T | T | T | T | T | T | T | T | T | I | - |
| hinted vs rung below prio_edf | long | T | T | T | T | T | T | T | T | I | I | - |
| hinted vs rung below prio_edf | batch | T | T | I | T | I | I | I | I | I | I | - |
| hinted+rx vs fifo fifo | short | L | L | L | L | L | L | L | L | L | L | - |
| hinted+rx vs fifo fifo | long | T | T | T | T | T | I | L* | L* | L* | L* | - |
| hinted+rx vs fifo fifo | batch | H | H | H | H | H | H | H | H | H | H* | - |
| hinted+rx vs plain hinted | short | T | T | T | T | I | L | L | L* | L* | I | - |
| hinted+rx vs plain hinted | long | T | T | T | T | T | T | T | T | T | I | - |
| hinted+rx vs plain hinted | batch | T | T | T | I | T | I | I | T | I | H* | - |
| hinted+cap vs fifo fifo | short | L | L | L | L | L | L | L | L | L | H* | - |
| hinted+cap vs fifo fifo | long | T | T | T | T | T | I | I | L* | I | H* | - |
| hinted+cap vs fifo fifo | batch | I | H | H | H | H | H | H | H | H* | H* | - |
| hinted+cap vs plain hinted | short | T | T | T | T | T | T | T | T | H* | H | - |
| hinted+cap vs plain hinted | long | T | T | T | T | I | I | T | I | H* | H* | - |
| hinted+cap vs plain hinted | batch | T | T | T | T | T | I | I | I | L* | L* | - |
| hinted+promote vs fifo fifo | short | L | L | L | L | L | L | L | L | L | I | - |
| hinted+promote vs fifo fifo | long | T | T | T | T | I | I | T | T | I | I | - |
| hinted+promote vs fifo fifo | batch | I | H | H | H | H | H | H | H* | H* | I | - |
| hinted+promote vs plain hinted | short | T | T | T | T | T | T | T | I | H | H | - |
| hinted+promote vs plain hinted | long | T | T | T | T | I | T | T | H* | H* | H* | - |
| hinted+promote vs plain hinted | batch | T | T | T | I | I | I | I | L* | L* | L* | - |
| edf vs fifo fifo | short | T | T | T | T | T | T | T | I | I | I | - |
| edf vs fifo fifo | long | T | T | T | T | T | T | T | I | I | I | - |
| edf vs fifo fifo | batch | T | T | T | T | T | T | T | I | I | I | - |
| edf+rx vs fifo fifo | short | T | T | T | T | T | T | T | I | I | I | - |
| edf+rx vs fifo fifo | long | T | T | T | T | T | T | T | I | I | I | - |
| edf+rx vs fifo fifo | batch | T | T | T | T | T | T | T | T | I | I | - |
| edf+rx vs plain edf | short | T | T | T | I | T | T | T | I | I | H* | - |
| edf+rx vs plain edf | long | T | T | T | T | T | T | I | I | I | H* | - |
| edf+rx vs plain edf | batch | T | T | T | T | T | T | T | I | I | H* | - |
| edf+cap vs fifo fifo | short | T | T | T | T | T | T | L* | L* | L* | I | - |
| edf+cap vs fifo fifo | long | T | T | T | T | T | T | I | I | H* | I | - |
| edf+cap vs fifo fifo | batch | T | T | I | T | T | T | I | I | H* | I | - |
| edf+cap vs plain edf | short | T | T | I | I | T | T | I | L* | L* | H* | - |
| edf+cap vs plain edf | long | T | T | T | T | T | T | I | I | H* | H* | - |
| edf+cap vs plain edf | batch | T | T | T | T | T | T | I | I | H* | H* | - |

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

## F3: served fraction per class and the overflow list (class-skew, rho >= 0.9)

Median of repeats. rq_overflow / hinted_overflow: threads readied into the overflow list during the level (the 32-slot ring was full).

| config | rho | HIGH served | NORMAL served | LOW served | rq_overflow | hinted_overflow |
|---|---|---|---|---|---|---|
| fifo | 0.90 | 1.000 | 1.000 | 1.000 | 4947 | 3960 |
| fifo | 0.95 | 1.000 | 1.000 | 1.000 | 78552 | 62804 |
| fifo | 1.00 | 0.981 | 0.981 | 0.981 | 365751 | 292283 |
| prio | 0.90 | 1.000 | 1.000 | 1.000 | 288 | 230 |
| prio | 0.95 | 1.000 | 1.000 | 1.000 | 9274 | 7411 |
| prio | 1.00 | 0.977 | 0.977 | 0.976 | 344247 | 274963 |
| prio_edf | 0.90 | 1.000 | 1.000 | 1.000 | 279 | 223 |
| prio_edf | 0.95 | 1.000 | 1.000 | 1.000 | 10900 | 8752 |
| prio_edf | 1.00 | 0.977 | 0.978 | 0.977 | 345859 | 276169 |
| hinted | 0.90 | 1.000 | 1.000 | 1.000 | 390 | 317 |
| hinted | 0.95 | 1.000 | 1.000 | 1.000 | 9488 | 7596 |
| hinted | 1.00 | 0.977 | 0.977 | 0.978 | 347789 | 277836 |
| edf | 0.90 | 1.000 | 1.000 | 1.000 | 4467 | 3568 |
| edf | 0.95 | 1.000 | 1.000 | 1.000 | 72270 | 57879 |
| edf | 1.00 | 0.977 | 0.977 | 0.977 | 369993 | 295260 |
| fifo+rx | 0.90 | 1.000 | 1.000 | 1.000 | 5428 | 4370 |
| fifo+rx | 0.95 | 1.000 | 1.000 | 1.000 | 94464 | 75516 |
| fifo+rx | 1.00 | 0.978 | 0.978 | 0.979 | 372068 | 296913 |
| prio+rx | 0.90 | 1.000 | 1.000 | 1.000 | 834 | 686 |
| prio+rx | 0.95 | 1.000 | 1.000 | 1.000 | 15313 | 12166 |
| prio+rx | 1.00 | 0.978 | 0.978 | 0.978 | 345853 | 276291 |
| prio_edf+rx | 0.90 | 1.000 | 1.000 | 1.000 | 248 | 212 |
| prio_edf+rx | 0.95 | 1.000 | 1.000 | 1.000 | 16034 | 12759 |
| prio_edf+rx | 1.00 | 0.978 | 0.978 | 0.978 | 346272 | 276432 |
| hinted+rx | 0.90 | 1.000 | 1.000 | 1.000 | 262 | 210 |
| hinted+rx | 0.95 | 1.000 | 1.000 | 1.000 | 10773 | 8631 |
| hinted+rx | 1.00 | 0.976 | 0.976 | 0.977 | 347208 | 277230 |
| edf+rx | 0.90 | 1.000 | 1.000 | 1.000 | 6203 | 4969 |
| edf+rx | 0.95 | 1.000 | 1.000 | 1.000 | 88765 | 71226 |
| edf+rx | 1.00 | 0.979 | 0.979 | 0.978 | 371407 | 296765 |
| prio+cap | 0.90 | 1.000 | 1.000 | 1.000 | 1347 | 1065 |
| prio+cap | 0.95 | 1.000 | 1.000 | 1.000 | 73656 | 58649 |
| prio+cap | 1.00 | 0.973 | 0.972 | 0.972 | 371126 | 296766 |
| prio_edf+cap | 0.90 | 1.000 | 1.000 | 1.000 | 1823 | 1477 |
| prio_edf+cap | 0.95 | 1.000 | 1.000 | 1.000 | 64229 | 51253 |
| prio_edf+cap | 1.00 | 0.972 | 0.973 | 0.972 | 374402 | 299186 |
| hinted+cap | 0.90 | 1.000 | 1.000 | 1.000 | 2948 | 2344 |
| hinted+cap | 0.95 | 1.000 | 1.000 | 1.000 | 58916 | 47218 |
| hinted+cap | 1.00 | 0.973 | 0.973 | 0.973 | 374077 | 298747 |
| edf+cap | 0.90 | 1.000 | 1.000 | 1.000 | 1892 | 1506 |
| edf+cap | 0.95 | 1.000 | 1.000 | 1.000 | 84122 | 67157 |
| edf+cap | 1.00 | 0.971 | 0.971 | 0.970 | 372286 | 296795 |
| prio+promote | 0.90 | 1.000 | 1.000 | 1.000 | 2161 | 1725 |
| prio+promote | 0.95 | 1.000 | 1.000 | 1.000 | 70571 | 56465 |
| prio+promote | 1.00 | 0.976 | 0.976 | 0.975 | 371829 | 296839 |
| prio_edf+promote | 0.90 | 1.000 | 1.000 | 1.000 | 4303 | 3385 |
| prio_edf+promote | 0.95 | 1.000 | 1.000 | 1.000 | 70675 | 56432 |
| prio_edf+promote | 1.00 | 0.976 | 0.976 | 0.976 | 369313 | 294870 |
| hinted+promote | 0.90 | 1.000 | 1.000 | 1.000 | 4428 | 3489 |
| hinted+promote | 0.95 | 1.000 | 1.000 | 1.000 | 81312 | 64821 |
| hinted+promote | 1.00 | 0.975 | 0.976 | 0.975 | 370788 | 296390 |

## Node pairs

Pairs per repeat: r0: B; r1: B; r2: B.

## Skew check: share of requests per server RX kthread

Target: 40%, 20%, 20%, 20%.

| config | k0 | k1 | k2 | k3 |
|---|---|---|---|---|
| fifo | 39.8% | 20.1% | 20.1% | 20.1% |
| prio | 39.8% | 20.1% | 20.1% | 20.1% |
| prio_edf | 39.8% | 20.1% | 20.1% | 20.1% |
| hinted | 39.8% | 20.1% | 20.1% | 20.1% |
| edf | 39.8% | 20.1% | 20.1% | 20.1% |
| fifo+rx | 39.8% | 20.1% | 20.1% | 20.1% |
| prio+rx | 39.8% | 20.1% | 20.1% | 20.1% |
| prio_edf+rx | 39.8% | 20.1% | 20.1% | 20.1% |
| hinted+rx | 39.8% | 20.1% | 20.1% | 20.1% |
| edf+rx | 39.8% | 20.1% | 20.1% | 20.1% |
| prio+cap | 39.8% | 20.1% | 20.1% | 20.1% |
| prio_edf+cap | 39.8% | 20.1% | 20.1% | 20.1% |
| hinted+cap | 39.8% | 20.1% | 20.1% | 20.1% |
| edf+cap | 39.8% | 20.1% | 20.1% | 20.1% |
| prio+promote | 39.8% | 20.1% | 20.1% | 20.1% |
| prio_edf+promote | 39.8% | 20.1% | 20.1% | 20.1% |
| hinted+promote | 39.8% | 20.1% | 20.1% | 20.1% |
