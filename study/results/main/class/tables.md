# class, session main

Class alone, three classes: short HIGH, long NORMAL, batch LOW (batch = long but for its class)

Kinds: short 5 us, weight 0.7, hint HIGH:-:-, SLO 100 us; long 50 us, weight 0.2, hint NORMAL:-:-, SLO 550 us; batch 50 us, weight 0.1, hint LOW:-:-, SLO 550 us.
Server cores: 4; connections: 128.

## T1: SLO-load

Per repeat (search, DESIGN.md 8.1); median; binding kind (the kind beyond its SLO at the lowest failing level). Verdicts by the paired rule (ratios this / other per repeat).

| config | median | per repeat | binding | vs fifo | vs rung below | vs plain |
|---|---|---|---|---|---|---|
| fifo | 0.69 | 0.69, 0.68, 0.69 | short |  |  |  |
| fifo+rx | 0.68 | 0.68, 0.68, 0.69 | short | tie fifo (0.986, 1.000, 1.000) |  | tie fifo (0.986, 1.000, 1.000) |
| prio | 0.85 | 0.85, 0.84, 0.85 | batch | higher fifo (1.232, 1.235, 1.232) |  |  |
| prio+rx | 0.84 | 0.84, 0.84, 0.83 | batch | higher fifo (1.217, 1.235, 1.203) |  | tie prio (0.988, 1.000, 0.976) |
| prio+cap | 0.84 | 0.84, 0.84, 0.84 | batch | higher fifo (1.217, 1.235, 1.217) |  | tie prio (0.988, 1.000, 0.988) |
| prio+promote | 0.88 | 0.88, 0.88, 0.88 | short | higher fifo (1.275, 1.294, 1.275) |  | tie prio (1.035, 1.048, 1.035) |
| prio_edf | 0.84 | 0.85, 0.84, 0.84 | batch | higher fifo (1.232, 1.235, 1.217) | tie prio (1.000, 1.000, 0.988) |  |
| prio_edf+rx | 0.84 | 0.84, 0.84, 0.84 | batch | higher fifo (1.217, 1.235, 1.217) |  | tie prio_edf (0.988, 1.000, 1.000) |
| prio_edf+cap | 0.84 | 0.84, 0.84, 0.85 | batch | higher fifo (1.217, 1.235, 1.232) |  | tie prio_edf (0.988, 1.000, 1.012) |
| prio_edf+promote | 0.88 | 0.88, 0.87, 0.88 | short | higher fifo (1.275, 1.279, 1.275) |  | tie prio_edf (1.035, 1.036, 1.048) |
| hinted | 0.85 | 0.85, 0.85, 0.85 | batch | higher fifo (1.232, 1.250, 1.232) | tie prio_edf (1.000, 1.012, 1.012) |  |
| hinted+rx | 0.84 | 0.84, 0.84, 0.84 | batch | higher fifo (1.217, 1.235, 1.217) |  | tie hinted (0.988, 0.988, 0.988) |
| hinted+cap | 0.84 | 0.84, 0.84, 0.84 | batch | higher fifo (1.217, 1.235, 1.217) |  | tie hinted (0.988, 0.988, 0.988) |
| hinted+promote | 0.88 | 0.88, 0.88, 0.88 | short | higher fifo (1.275, 1.294, 1.275) |  | tie hinted (1.035, 1.035, 1.035) |
| edf | 0.69 | 0.69, 0.68, 0.69 | short | tie fifo (1.000, 1.000, 1.000) |  |  |
| edf+rx | 0.69 | 0.68, 0.69, 0.69 | short | tie fifo (0.986, 1.015, 1.000) |  | tie edf (0.986, 1.015, 1.000) |
| edf+cap | 0.68 | 0.69, 0.68, 0.68 | short | tie fifo (1.000, 1.000, 0.986) |  | tie edf (1.000, 1.000, 0.986) |

## T4: A/A pairs (identical by construction)

| metric | pair | verdict | ratios |
|---|---|---|---|
| SLO-load | fifo = edf | tie | 1.000, 1.000, 1.000 |
| p99 short @0.50 | fifo = edf | tie | 0.981, 1.000, 1.019 |
| p99 short @0.55 | fifo = edf | tie | 1.000, 1.017, 1.016 |
| p99 short @0.60 | fifo = edf | tie | 0.972, 1.000, 0.986 |
| p99 short @0.65 | fifo = edf | tie | 0.966, 0.966, 1.012 |
| p99 short @0.70 | fifo = edf | tie | 0.981, 1.000, 1.019 |
| p99 short @0.75 | fifo = edf | tie | 0.956, 0.977, 1.023 |
| p99 short @0.80 | fifo = edf | tie | 0.994, 1.029, 0.977 |
| p99 short @0.85 | fifo = edf | inconclusive | 0.948, 1.082, 1.039 |
| p99 short @0.90 | fifo = edf | inconclusive | 1.160, 0.949, 0.969 |
| p99 short @0.95 | fifo = edf | inconclusive | 0.950, 0.925, 0.953 |
| p99 long @0.50 | fifo = edf | tie | 0.990, 1.010, 1.010 |
| p99 long @0.55 | fifo = edf | tie | 1.009, 1.019, 1.000 |
| p99 long @0.60 | fifo = edf | tie | 0.991, 1.000, 1.000 |
| p99 long @0.65 | fifo = edf | tie | 0.970, 0.970, 1.023 |
| p99 long @0.70 | fifo = edf | tie | 0.980, 0.993, 1.000 |
| p99 long @0.75 | fifo = edf | tie | 0.951, 0.983, 1.000 |
| p99 long @0.80 | fifo = edf | tie | 0.995, 1.046, 0.969 |
| p99 long @0.85 | fifo = edf | inconclusive | 0.966, 1.068, 1.025 |
| p99 long @0.90 | fifo = edf | inconclusive | 1.161, 0.937, 0.972 |
| p99 long @0.95 | fifo = edf | lower | 0.939, 0.925, 0.947 |
| p99 batch @0.50 | fifo = edf | tie | 0.990, 0.980, 1.000 |
| p99 batch @0.55 | fifo = edf | tie | 1.019, 0.991, 1.000 |
| p99 batch @0.60 | fifo = edf | tie | 1.000, 0.983, 1.009 |
| p99 batch @0.65 | fifo = edf | tie | 0.963, 0.956, 1.023 |
| p99 batch @0.70 | fifo = edf | tie | 0.961, 1.007, 0.993 |
| p99 batch @0.75 | fifo = edf | inconclusive | 0.941, 0.966, 1.011 |
| p99 batch @0.80 | fifo = edf | tie | 0.981, 1.036, 0.969 |
| p99 batch @0.85 | fifo = edf | inconclusive | 0.972, 1.069, 1.011 |
| p99 batch @0.90 | fifo = edf | inconclusive | 1.150, 0.956, 0.972 |
| p99 batch @0.95 | fifo = edf | inconclusive | 0.956, 0.926, 0.962 |
| SLO-load | fifo = edf+cap | tie | 1.000, 1.000, 0.986 |
| p99 short @0.50 | fifo = edf+cap | tie | 1.000, 1.019, 1.019 |
| p99 short @0.55 | fifo = edf+cap | tie | 0.984, 1.033, 1.000 |
| p99 short @0.60 | fifo = edf+cap | tie | 0.972, 0.972, 0.986 |
| p99 short @0.65 | fifo = edf+cap | tie | 1.000, 0.989, 1.023 |
| p99 short @0.70 | fifo = edf+cap | tie | 1.010, 0.990, 1.019 |
| p99 short @0.75 | fifo = edf+cap | inconclusive | 0.941, 1.008, 1.023 |
| p99 short @0.80 | fifo = edf+cap | lower | 0.940, 0.907, 0.887 |
| p99 short @0.85 | fifo = edf+cap | lower | 0.718, 0.814, 0.763 |
| p99 short @0.90 | fifo = edf+cap | lower | 0.576, 0.488, 0.529 |
| p99 short @0.95 | fifo = edf+cap | inconclusive | 1.009, 1.380, 1.398 |
| p99 long @0.50 | fifo = edf+cap | tie | 1.020, 1.010, 1.000 |
| p99 long @0.55 | fifo = edf+cap | tie | 1.009, 1.029, 0.981 |
| p99 long @0.60 | fifo = edf+cap | tie | 1.000, 0.983, 0.992 |
| p99 long @0.65 | fifo = edf+cap | tie | 1.000, 0.978, 1.008 |
| p99 long @0.70 | fifo = edf+cap | tie | 0.993, 0.987, 1.020 |
| p99 long @0.75 | fifo = edf+cap | tie | 0.957, 1.006, 1.023 |
| p99 long @0.80 | fifo = edf+cap | inconclusive | 1.061, 1.041, 0.996 |
| p99 long @0.85 | fifo = edf+cap | inconclusive | 1.048, 1.175, 1.057 |
| p99 long @0.90 | fifo = edf+cap | inconclusive | 1.223, 1.031, 1.221 |
| p99 long @0.95 | fifo = edf+cap | inconclusive | 1.003, 1.353, 1.399 |
| p99 batch @0.50 | fifo = edf+cap | tie | 1.000, 1.010, 1.010 |
| p99 batch @0.55 | fifo = edf+cap | tie | 1.009, 1.009, 1.000 |
| p99 batch @0.60 | fifo = edf+cap | tie | 0.983, 0.966, 1.000 |
| p99 batch @0.65 | fifo = edf+cap | tie | 0.985, 0.985, 1.031 |
| p99 batch @0.70 | fifo = edf+cap | tie | 0.987, 0.993, 0.993 |
| p99 batch @0.75 | fifo = edf+cap | inconclusive | 0.946, 1.000, 1.023 |
| p99 batch @0.80 | fifo = edf+cap | inconclusive | 1.079, 1.032, 1.040 |
| p99 batch @0.85 | fifo = edf+cap | higher | 1.062, 1.164, 1.065 |
| p99 batch @0.90 | fifo = edf+cap | inconclusive | 1.220, 1.044, 1.182 |
| p99 batch @0.95 | fifo = edf+cap | inconclusive | 1.009, 1.372, 1.354 |
| SLO-load | edf = edf+cap | tie | 1.000, 1.000, 0.986 |
| p99 short @0.50 | edf = edf+cap | tie | 1.019, 1.019, 1.000 |
| p99 short @0.55 | edf = edf+cap | tie | 0.984, 1.016, 0.984 |
| p99 short @0.60 | edf = edf+cap | tie | 1.000, 0.972, 1.000 |
| p99 short @0.65 | edf = edf+cap | tie | 1.035, 1.024, 1.011 |
| p99 short @0.70 | edf = edf+cap | tie | 1.029, 0.990, 1.000 |
| p99 short @0.75 | edf = edf+cap | tie | 0.984, 1.032, 1.000 |
| p99 short @0.80 | edf = edf+cap | lower | 0.946, 0.881, 0.908 |
| p99 short @0.85 | edf = edf+cap | lower | 0.757, 0.752, 0.734 |
| p99 short @0.90 | edf = edf+cap | lower | 0.496, 0.514, 0.546 |
| p99 short @0.95 | edf = edf+cap | higher | 1.063, 1.493, 1.467 |
| p99 long @0.50 | edf = edf+cap | tie | 1.031, 1.000, 0.990 |
| p99 long @0.55 | edf = edf+cap | tie | 1.000, 1.009, 0.981 |
| p99 long @0.60 | edf = edf+cap | tie | 1.009, 0.983, 0.992 |
| p99 long @0.65 | edf = edf+cap | tie | 1.031, 1.008, 0.985 |
| p99 long @0.70 | edf = edf+cap | tie | 1.014, 0.993, 1.020 |
| p99 long @0.75 | edf = edf+cap | tie | 1.006, 1.023, 1.023 |
| p99 long @0.80 | edf = edf+cap | inconclusive | 1.066, 0.996, 1.027 |
| p99 long @0.85 | edf = edf+cap | inconclusive | 1.085, 1.100, 1.031 |
| p99 long @0.90 | edf = edf+cap | higher | 1.054, 1.100, 1.256 |
| p99 long @0.95 | edf = edf+cap | higher | 1.067, 1.462, 1.477 |
| p99 batch @0.50 | edf = edf+cap | tie | 1.010, 1.031, 1.010 |
| p99 batch @0.55 | edf = edf+cap | tie | 0.991, 1.019, 1.000 |
| p99 batch @0.60 | edf = edf+cap | tie | 0.983, 0.983, 0.992 |
| p99 batch @0.65 | edf = edf+cap | tie | 1.023, 1.031, 1.008 |
| p99 batch @0.70 | edf = edf+cap | tie | 1.027, 0.987, 1.000 |
| p99 batch @0.75 | edf = edf+cap | tie | 1.006, 1.035, 1.011 |
| p99 batch @0.80 | edf = edf+cap | inconclusive | 1.100, 0.996, 1.073 |
| p99 batch @0.85 | edf = edf+cap | higher | 1.092, 1.089, 1.053 |
| p99 batch @0.90 | edf = edf+cap | higher | 1.061, 1.093, 1.216 |
| p99 batch @0.95 | edf = edf+cap | higher | 1.056, 1.482, 1.407 |
| SLO-load | prio = prio_edf | tie | 1.000, 1.000, 0.988 |
| p99 short @0.50 | prio = prio_edf | tie | 1.000, 1.021, 1.000 |
| p99 short @0.55 | prio = prio_edf | tie | 1.000, 1.019, 1.019 |
| p99 short @0.60 | prio = prio_edf | tie | 1.000, 1.000, 0.983 |
| p99 short @0.65 | prio = prio_edf | tie | 1.000, 1.000, 1.000 |
| p99 short @0.70 | prio = prio_edf | tie | 1.000, 1.000, 1.000 |
| p99 short @0.75 | prio = prio_edf | tie | 1.000, 1.000, 1.000 |
| p99 short @0.80 | prio = prio_edf | tie | 1.000, 1.000, 1.014 |
| p99 short @0.85 | prio = prio_edf | tie | 1.013, 1.013, 1.000 |
| p99 short @0.90 | prio = prio_edf | tie | 1.000, 1.012, 1.000 |
| p99 short @0.95 | prio = prio_edf | inconclusive | 1.011, 0.561, 1.057 |
| p99 long @0.50 | prio = prio_edf | tie | 1.010, 1.010, 1.000 |
| p99 long @0.55 | prio = prio_edf | tie | 1.009, 1.009, 1.019 |
| p99 long @0.60 | prio = prio_edf | tie | 1.009, 1.009, 0.991 |
| p99 long @0.65 | prio = prio_edf | tie | 1.008, 1.000, 0.992 |
| p99 long @0.70 | prio = prio_edf | tie | 1.007, 1.000, 1.028 |
| p99 long @0.75 | prio = prio_edf | tie | 1.018, 1.012, 0.994 |
| p99 long @0.80 | prio = prio_edf | tie | 1.000, 1.005, 1.005 |
| p99 long @0.85 | prio = prio_edf | tie | 1.031, 0.970, 0.996 |
| p99 long @0.90 | prio = prio_edf | tie | 1.000, 1.028, 1.018 |
| p99 long @0.95 | prio = prio_edf | inconclusive | 1.048, 0.862, 1.118 |
| p99 batch @0.50 | prio = prio_edf | tie | 1.000, 1.019, 0.990 |
| p99 batch @0.55 | prio = prio_edf | tie | 1.018, 1.000, 1.000 |
| p99 batch @0.60 | prio = prio_edf | tie | 1.030, 1.038, 1.015 |
| p99 batch @0.65 | prio = prio_edf | tie | 0.988, 0.963, 0.981 |
| p99 batch @0.70 | prio = prio_edf | inconclusive | 1.068, 1.010, 1.085 |
| p99 batch @0.75 | prio = prio_edf | inconclusive | 1.053, 1.058, 0.950 |
| p99 batch @0.80 | prio = prio_edf | inconclusive | 1.017, 1.025, 1.096 |
| p99 batch @0.85 | prio = prio_edf | inconclusive | 1.051, 1.043, 0.923 |
| p99 batch @0.90 | prio = prio_edf | inconclusive | 0.934, 1.170, 1.098 |
| p99 batch @0.95 | prio = prio_edf | inconclusive | 1.077, 0.726, 1.528 |
| SLO-load | prio = hinted | tie | 1.000, 1.012, 1.000 |
| p99 short @0.50 | prio = hinted | tie | 1.000, 1.021, 0.980 |
| p99 short @0.55 | prio = hinted | tie | 1.000, 1.019, 1.000 |
| p99 short @0.60 | prio = hinted | tie | 1.018, 0.983, 1.000 |
| p99 short @0.65 | prio = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.70 | prio = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.75 | prio = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.80 | prio = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.85 | prio = hinted | tie | 1.013, 1.013, 1.000 |
| p99 short @0.90 | prio = hinted | tie | 1.012, 1.012, 0.988 |
| p99 short @0.95 | prio = hinted | inconclusive | 1.011, 0.561, 0.989 |
| p99 long @0.50 | prio = hinted | tie | 1.000, 1.010, 1.010 |
| p99 long @0.55 | prio = hinted | tie | 1.009, 1.009, 1.019 |
| p99 long @0.60 | prio = hinted | tie | 1.017, 0.983, 0.991 |
| p99 long @0.65 | prio = hinted | tie | 1.000, 1.016, 1.000 |
| p99 long @0.70 | prio = hinted | tie | 0.993, 0.993, 1.007 |
| p99 long @0.75 | prio = hinted | tie | 0.988, 1.012, 0.988 |
| p99 long @0.80 | prio = hinted | tie | 0.974, 1.005, 0.964 |
| p99 long @0.85 | prio = hinted | tie | 1.004, 1.009, 0.962 |
| p99 long @0.90 | prio = hinted | tie | 1.028, 1.036, 0.989 |
| p99 long @0.95 | prio = hinted | inconclusive | 1.054, 0.858, 1.008 |
| p99 batch @0.50 | prio = hinted | tie | 0.990, 1.010, 0.990 |
| p99 batch @0.55 | prio = hinted | tie | 1.018, 1.000, 1.035 |
| p99 batch @0.60 | prio = hinted | inconclusive | 1.023, 0.985, 1.077 |
| p99 batch @0.65 | prio = hinted | tie | 1.000, 1.006, 1.019 |
| p99 batch @0.70 | prio = hinted | tie | 1.016, 0.969, 1.032 |
| p99 batch @0.75 | prio = hinted | inconclusive | 1.008, 1.037, 0.935 |
| p99 batch @0.80 | prio = hinted | tie | 1.006, 1.034, 1.017 |
| p99 batch @0.85 | prio = hinted | inconclusive | 0.996, 1.081, 0.892 |
| p99 batch @0.90 | prio = hinted | inconclusive | 1.026, 1.151, 0.952 |
| p99 batch @0.95 | prio = hinted | inconclusive | 1.125, 0.622, 0.978 |
| SLO-load | prio_edf = hinted | tie | 1.000, 1.012, 1.012 |
| p99 short @0.50 | prio_edf = hinted | tie | 1.000, 1.000, 0.980 |
| p99 short @0.55 | prio_edf = hinted | tie | 1.000, 1.000, 0.981 |
| p99 short @0.60 | prio_edf = hinted | tie | 1.018, 0.983, 1.018 |
| p99 short @0.65 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.70 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.75 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.80 | prio_edf = hinted | tie | 1.000, 1.000, 0.986 |
| p99 short @0.85 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.90 | prio_edf = hinted | tie | 1.012, 1.000, 0.988 |
| p99 short @0.95 | prio_edf = hinted | inconclusive | 1.000, 1.000, 0.935 |
| p99 long @0.50 | prio_edf = hinted | tie | 0.990, 1.000, 1.010 |
| p99 long @0.55 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 long @0.60 | prio_edf = hinted | tie | 1.009, 0.974, 1.000 |
| p99 long @0.65 | prio_edf = hinted | tie | 0.992, 1.016, 1.008 |
| p99 long @0.70 | prio_edf = hinted | tie | 0.986, 0.993, 0.979 |
| p99 long @0.75 | prio_edf = hinted | tie | 0.970, 1.000, 0.994 |
| p99 long @0.80 | prio_edf = hinted | tie | 0.974, 1.000, 0.959 |
| p99 long @0.85 | prio_edf = hinted | tie | 0.974, 1.040, 0.966 |
| p99 long @0.90 | prio_edf = hinted | tie | 1.028, 1.007, 0.972 |
| p99 long @0.95 | prio_edf = hinted | inconclusive | 1.005, 0.995, 0.902 |
| p99 batch @0.50 | prio_edf = hinted | tie | 0.990, 0.991, 1.000 |
| p99 batch @0.55 | prio_edf = hinted | tie | 1.000, 1.000, 1.035 |
| p99 batch @0.60 | prio_edf = hinted | inconclusive | 0.993, 0.949, 1.061 |
| p99 batch @0.65 | prio_edf = hinted | tie | 1.013, 1.045, 1.039 |
| p99 batch @0.70 | prio_edf = hinted | tie | 0.951, 0.959, 0.951 |
| p99 batch @0.75 | prio_edf = hinted | tie | 0.957, 0.981, 0.984 |
| p99 batch @0.80 | prio_edf = hinted | inconclusive | 0.989, 1.008, 0.928 |
| p99 batch @0.85 | prio_edf = hinted | inconclusive | 0.948, 1.036, 0.967 |
| p99 batch @0.90 | prio_edf = hinted | inconclusive | 1.098, 0.984, 0.867 |
| p99 batch @0.95 | prio_edf = hinted | inconclusive | 1.045, 0.858, 0.640 |
| SLO-load | fifo+rx = edf+rx | tie | 1.000, 1.015, 1.000 |
| p99 short @0.50 | fifo+rx = edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.55 | fifo+rx = edf+rx | tie | 1.000, 0.984, 1.000 |
| p99 short @0.60 | fifo+rx = edf+rx | tie | 1.000, 0.972, 0.973 |
| p99 short @0.65 | fifo+rx = edf+rx | tie | 1.035, 1.000, 1.023 |
| p99 short @0.70 | fifo+rx = edf+rx | tie | 0.991, 1.000, 0.990 |
| p99 short @0.75 | fifo+rx = edf+rx | inconclusive | 0.985, 1.068, 1.023 |
| p99 short @0.80 | fifo+rx = edf+rx | tie | 1.029, 0.955, 0.955 |
| p99 short @0.85 | fifo+rx = edf+rx | inconclusive | 1.039, 1.069, 0.958 |
| p99 short @0.90 | fifo+rx = edf+rx | inconclusive | 0.876, 0.956, 1.033 |
| p99 short @0.95 | fifo+rx = edf+rx | inconclusive | 1.224, 0.786, 0.904 |
| p99 long @0.50 | fifo+rx = edf+rx | tie | 1.000, 1.020, 1.010 |
| p99 long @0.55 | fifo+rx = edf+rx | tie | 1.019, 0.991, 0.991 |
| p99 long @0.60 | fifo+rx = edf+rx | tie | 1.000, 0.983, 0.967 |
| p99 long @0.65 | fifo+rx = edf+rx | tie | 1.015, 0.985, 1.015 |
| p99 long @0.70 | fifo+rx = edf+rx | tie | 1.000, 0.987, 1.000 |
| p99 long @0.75 | fifo+rx = edf+rx | tie | 0.978, 1.033, 1.017 |
| p99 long @0.80 | fifo+rx = edf+rx | inconclusive | 1.051, 0.968, 0.956 |
| p99 long @0.85 | fifo+rx = edf+rx | inconclusive | 1.055, 1.050, 0.965 |
| p99 long @0.90 | fifo+rx = edf+rx | inconclusive | 0.892, 0.952, 1.022 |
| p99 long @0.95 | fifo+rx = edf+rx | inconclusive | 1.219, 0.798, 0.915 |
| p99 batch @0.50 | fifo+rx = edf+rx | tie | 0.990, 0.990, 1.000 |
| p99 batch @0.55 | fifo+rx = edf+rx | tie | 1.009, 0.972, 1.000 |
| p99 batch @0.60 | fifo+rx = edf+rx | tie | 0.958, 0.966, 0.983 |
| p99 batch @0.65 | fifo+rx = edf+rx | inconclusive | 1.070, 0.985, 0.985 |
| p99 batch @0.70 | fifo+rx = edf+rx | tie | 0.981, 1.007, 1.013 |
| p99 batch @0.75 | fifo+rx = edf+rx | inconclusive | 0.936, 1.050, 1.034 |
| p99 batch @0.80 | fifo+rx = edf+rx | tie | 0.995, 0.956, 0.977 |
| p99 batch @0.85 | fifo+rx = edf+rx | inconclusive | 1.073, 1.043, 0.965 |
| p99 batch @0.90 | fifo+rx = edf+rx | inconclusive | 0.887, 0.953, 1.034 |
| p99 batch @0.95 | fifo+rx = edf+rx | inconclusive | 1.201, 0.802, 0.929 |
| SLO-load | prio+rx = prio_edf+rx | tie | 1.000, 1.000, 1.012 |
| p99 short @0.50 | prio+rx = prio_edf+rx | tie | 0.980, 1.000, 1.000 |
| p99 short @0.55 | prio+rx = prio_edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.60 | prio+rx = prio_edf+rx | tie | 1.000, 1.018, 1.000 |
| p99 short @0.65 | prio+rx = prio_edf+rx | tie | 1.000, 1.017, 1.000 |
| p99 short @0.70 | prio+rx = prio_edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.75 | prio+rx = prio_edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.80 | prio+rx = prio_edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.85 | prio+rx = prio_edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.90 | prio+rx = prio_edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.95 | prio+rx = prio_edf+rx | inconclusive | 2.136, 1.015, 0.971 |
| p99 long @0.50 | prio+rx = prio_edf+rx | tie | 1.000, 0.990, 1.020 |
| p99 long @0.55 | prio+rx = prio_edf+rx | tie | 1.000, 1.000, 0.991 |
| p99 long @0.60 | prio+rx = prio_edf+rx | tie | 1.000, 1.009, 0.983 |
| p99 long @0.65 | prio+rx = prio_edf+rx | tie | 0.992, 1.008, 0.977 |
| p99 long @0.70 | prio+rx = prio_edf+rx | tie | 1.014, 1.000, 1.007 |
| p99 long @0.75 | prio+rx = prio_edf+rx | tie | 1.012, 1.031, 0.982 |
| p99 long @0.80 | prio+rx = prio_edf+rx | tie | 1.005, 0.990, 1.011 |
| p99 long @0.85 | prio+rx = prio_edf+rx | tie | 0.987, 1.009, 0.966 |
| p99 long @0.90 | prio+rx = prio_edf+rx | tie | 1.004, 0.965, 1.025 |
| p99 long @0.95 | prio+rx = prio_edf+rx | inconclusive | 1.203, 1.064, 0.945 |
| p99 batch @0.50 | prio+rx = prio_edf+rx | tie | 1.010, 0.990, 1.010 |
| p99 batch @0.55 | prio+rx = prio_edf+rx | tie | 1.000, 0.975, 1.026 |
| p99 batch @0.60 | prio+rx = prio_edf+rx | tie | 1.014, 1.038, 0.986 |
| p99 batch @0.65 | prio+rx = prio_edf+rx | inconclusive | 0.988, 0.994, 0.946 |
| p99 batch @0.70 | prio+rx = prio_edf+rx | tie | 1.044, 1.043, 1.015 |
| p99 batch @0.75 | prio+rx = prio_edf+rx | inconclusive | 0.985, 1.057, 0.981 |
| p99 batch @0.80 | prio+rx = prio_edf+rx | inconclusive | 0.970, 1.053, 1.039 |
| p99 batch @0.85 | prio+rx = prio_edf+rx | inconclusive | 0.974, 1.056, 0.929 |
| p99 batch @0.90 | prio+rx = prio_edf+rx | inconclusive | 1.155, 0.902, 1.181 |
| p99 batch @0.95 | prio+rx = prio_edf+rx | inconclusive | 1.520, 0.951, 0.760 |
| SLO-load | prio+rx = hinted+rx | tie | 1.000, 1.000, 1.012 |
| p99 short @0.50 | prio+rx = hinted+rx | tie | 0.959, 1.000, 1.000 |
| p99 short @0.55 | prio+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.60 | prio+rx = hinted+rx | tie | 0.982, 1.018, 1.000 |
| p99 short @0.65 | prio+rx = hinted+rx | tie | 1.000, 1.017, 1.017 |
| p99 short @0.70 | prio+rx = hinted+rx | tie | 1.000, 0.984, 1.000 |
| p99 short @0.75 | prio+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.80 | prio+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.85 | prio+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.90 | prio+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.95 | prio+rx = hinted+rx | tie | 1.000, 0.985, 0.971 |
| p99 long @0.50 | prio+rx = hinted+rx | tie | 1.000, 1.000, 1.020 |
| p99 long @0.55 | prio+rx = hinted+rx | tie | 1.000, 1.000, 0.991 |
| p99 long @0.60 | prio+rx = hinted+rx | tie | 0.991, 1.026, 0.974 |
| p99 long @0.65 | prio+rx = hinted+rx | tie | 0.984, 1.032, 1.000 |
| p99 long @0.70 | prio+rx = hinted+rx | tie | 0.993, 0.986, 1.000 |
| p99 long @0.75 | prio+rx = hinted+rx | tie | 1.043, 1.000, 0.994 |
| p99 long @0.80 | prio+rx = hinted+rx | tie | 1.000, 0.990, 1.043 |
| p99 long @0.85 | prio+rx = hinted+rx | tie | 0.987, 1.004, 0.983 |
| p99 long @0.90 | prio+rx = hinted+rx | tie | 1.000, 0.983, 1.018 |
| p99 long @0.95 | prio+rx = hinted+rx | inconclusive | 0.982, 0.990, 0.894 |
| p99 batch @0.50 | prio+rx = hinted+rx | tie | 1.019, 1.000, 1.029 |
| p99 batch @0.55 | prio+rx = hinted+rx | tie | 1.009, 0.975, 1.035 |
| p99 batch @0.60 | prio+rx = hinted+rx | inconclusive | 1.007, 1.023, 0.931 |
| p99 batch @0.65 | prio+rx = hinted+rx | tie | 0.988, 1.025, 0.994 |
| p99 batch @0.70 | prio+rx = hinted+rx | inconclusive | 1.020, 0.981, 1.054 |
| p99 batch @0.75 | prio+rx = hinted+rx | inconclusive | 1.077, 1.042, 0.993 |
| p99 batch @0.80 | prio+rx = hinted+rx | tie | 0.977, 1.042, 1.024 |
| p99 batch @0.85 | prio+rx = hinted+rx | inconclusive | 0.921, 1.003, 0.987 |
| p99 batch @0.90 | prio+rx = hinted+rx | inconclusive | 1.110, 0.859, 1.055 |
| p99 batch @0.95 | prio+rx = hinted+rx | lower | 0.839, 0.775, 0.744 |
| SLO-load | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.50 | prio_edf+rx = hinted+rx | tie | 0.979, 1.000, 1.000 |
| p99 short @0.55 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.60 | prio_edf+rx = hinted+rx | tie | 0.982, 1.000, 1.000 |
| p99 short @0.65 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.017 |
| p99 short @0.70 | prio_edf+rx = hinted+rx | tie | 1.000, 0.984, 1.000 |
| p99 short @0.75 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.80 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.85 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.90 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.95 | prio_edf+rx = hinted+rx | inconclusive | 0.468, 0.971, 1.000 |
| p99 long @0.50 | prio_edf+rx = hinted+rx | tie | 1.000, 1.010, 1.000 |
| p99 long @0.55 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 long @0.60 | prio_edf+rx = hinted+rx | tie | 0.991, 1.017, 0.991 |
| p99 long @0.65 | prio_edf+rx = hinted+rx | tie | 0.992, 1.024, 1.024 |
| p99 long @0.70 | prio_edf+rx = hinted+rx | tie | 0.980, 0.986, 0.993 |
| p99 long @0.75 | prio_edf+rx = hinted+rx | tie | 1.031, 0.970, 1.012 |
| p99 long @0.80 | prio_edf+rx = hinted+rx | tie | 0.995, 1.000, 1.032 |
| p99 long @0.85 | prio_edf+rx = hinted+rx | tie | 1.000, 0.996, 1.018 |
| p99 long @0.90 | prio_edf+rx = hinted+rx | tie | 0.997, 1.018, 0.993 |
| p99 long @0.95 | prio_edf+rx = hinted+rx | lower | 0.816, 0.930, 0.947 |
| p99 batch @0.50 | prio_edf+rx = hinted+rx | tie | 1.009, 1.010, 1.019 |
| p99 batch @0.55 | prio_edf+rx = hinted+rx | tie | 1.009, 1.000, 1.009 |
| p99 batch @0.60 | prio_edf+rx = hinted+rx | inconclusive | 0.993, 0.986, 0.944 |
| p99 batch @0.65 | prio_edf+rx = hinted+rx | inconclusive | 1.000, 1.031, 1.050 |
| p99 batch @0.70 | prio_edf+rx = hinted+rx | inconclusive | 0.977, 0.940, 1.039 |
| p99 batch @0.75 | prio_edf+rx = hinted+rx | inconclusive | 1.094, 0.986, 1.011 |
| p99 batch @0.80 | prio_edf+rx = hinted+rx | tie | 1.008, 0.990, 0.985 |
| p99 batch @0.85 | prio_edf+rx = hinted+rx | inconclusive | 0.946, 0.950, 1.062 |
| p99 batch @0.90 | prio_edf+rx = hinted+rx | inconclusive | 0.962, 0.953, 0.893 |
| p99 batch @0.95 | prio_edf+rx = hinted+rx | inconclusive | 0.552, 0.815, 0.979 |
| SLO-load | prio+cap = prio_edf+cap | tie | 1.000, 1.000, 1.012 |
| p99 short @0.50 | prio+cap = prio_edf+cap | tie | 0.980, 1.000, 1.000 |
| p99 short @0.55 | prio+cap = prio_edf+cap | tie | 1.000, 1.000, 1.019 |
| p99 short @0.60 | prio+cap = prio_edf+cap | tie | 1.018, 1.018, 1.018 |
| p99 short @0.65 | prio+cap = prio_edf+cap | tie | 1.000, 1.000, 1.000 |
| p99 short @0.70 | prio+cap = prio_edf+cap | tie | 1.000, 1.000, 1.000 |
| p99 short @0.75 | prio+cap = prio_edf+cap | tie | 1.000, 1.000, 1.000 |
| p99 short @0.80 | prio+cap = prio_edf+cap | tie | 1.000, 0.986, 1.000 |
| p99 short @0.85 | prio+cap = prio_edf+cap | tie | 1.000, 1.013, 1.000 |
| p99 short @0.90 | prio+cap = prio_edf+cap | inconclusive | 0.794, 1.000, 0.964 |
| p99 short @0.95 | prio+cap = prio_edf+cap | inconclusive | 1.185, 0.667, 0.752 |
| p99 long @0.50 | prio+cap = prio_edf+cap | tie | 0.990, 1.000, 0.980 |
| p99 long @0.55 | prio+cap = prio_edf+cap | tie | 1.000, 1.019, 1.028 |
| p99 long @0.60 | prio+cap = prio_edf+cap | tie | 1.026, 1.018, 0.991 |
| p99 long @0.65 | prio+cap = prio_edf+cap | tie | 0.992, 1.008, 1.031 |
| p99 long @0.70 | prio+cap = prio_edf+cap | tie | 0.993, 0.979, 1.000 |
| p99 long @0.75 | prio+cap = prio_edf+cap | tie | 0.994, 0.994, 1.000 |
| p99 long @0.80 | prio+cap = prio_edf+cap | inconclusive | 0.979, 0.923, 1.005 |
| p99 long @0.85 | prio+cap = prio_edf+cap | inconclusive | 1.016, 1.086, 1.029 |
| p99 long @0.90 | prio+cap = prio_edf+cap | inconclusive | 0.811, 0.986, 1.002 |
| p99 long @0.95 | prio+cap = prio_edf+cap | inconclusive | 1.195, 0.666, 0.758 |
| p99 batch @0.50 | prio+cap = prio_edf+cap | tie | 0.981, 1.010, 0.990 |
| p99 batch @0.55 | prio+cap = prio_edf+cap | inconclusive | 1.000, 0.991, 1.053 |
| p99 batch @0.60 | prio+cap = prio_edf+cap | tie | 1.046, 1.046, 0.956 |
| p99 batch @0.65 | prio+cap = prio_edf+cap | tie | 0.988, 0.975, 1.019 |
| p99 batch @0.70 | prio+cap = prio_edf+cap | tie | 1.010, 0.990, 0.974 |
| p99 batch @0.75 | prio+cap = prio_edf+cap | tie | 0.984, 0.989, 0.992 |
| p99 batch @0.80 | prio+cap = prio_edf+cap | inconclusive | 1.020, 0.899, 1.081 |
| p99 batch @0.85 | prio+cap = prio_edf+cap | inconclusive | 1.000, 1.069, 0.988 |
| p99 batch @0.90 | prio+cap = prio_edf+cap | tie | 0.978, 0.997, 0.992 |
| p99 batch @0.95 | prio+cap = prio_edf+cap | inconclusive | 1.186, 0.677, 0.771 |
| SLO-load | prio+cap = hinted+cap | tie | 1.000, 1.000, 1.000 |
| p99 short @0.50 | prio+cap = hinted+cap | tie | 1.000, 1.000, 1.000 |
| p99 short @0.55 | prio+cap = hinted+cap | tie | 1.019, 1.019, 1.000 |
| p99 short @0.60 | prio+cap = hinted+cap | tie | 1.018, 1.000, 1.018 |
| p99 short @0.65 | prio+cap = hinted+cap | tie | 1.000, 1.000, 1.000 |
| p99 short @0.70 | prio+cap = hinted+cap | tie | 1.000, 1.000, 1.000 |
| p99 short @0.75 | prio+cap = hinted+cap | tie | 1.000, 1.000, 1.015 |
| p99 short @0.80 | prio+cap = hinted+cap | tie | 1.000, 0.986, 1.000 |
| p99 short @0.85 | prio+cap = hinted+cap | tie | 0.987, 1.000, 1.013 |
| p99 short @0.90 | prio+cap = hinted+cap | inconclusive | 0.809, 1.045, 1.045 |
| p99 short @0.95 | prio+cap = hinted+cap | inconclusive | 1.396, 0.701, 0.830 |
| p99 long @0.50 | prio+cap = hinted+cap | tie | 0.990, 0.990, 0.990 |
| p99 long @0.55 | prio+cap = hinted+cap | tie | 1.000, 1.009, 1.000 |
| p99 long @0.60 | prio+cap = hinted+cap | tie | 1.018, 1.000, 0.991 |
| p99 long @0.65 | prio+cap = hinted+cap | tie | 0.992, 1.000, 1.016 |
| p99 long @0.70 | prio+cap = hinted+cap | tie | 1.000, 0.979, 1.021 |
| p99 long @0.75 | prio+cap = hinted+cap | tie | 0.982, 1.006, 0.994 |
| p99 long @0.80 | prio+cap = hinted+cap | inconclusive | 1.021, 0.909, 1.021 |
| p99 long @0.85 | prio+cap = hinted+cap | inconclusive | 0.971, 1.016, 1.096 |
| p99 long @0.90 | prio+cap = hinted+cap | inconclusive | 0.868, 1.040, 1.061 |
| p99 long @0.95 | prio+cap = hinted+cap | inconclusive | 1.396, 0.715, 0.832 |
| p99 batch @0.50 | prio+cap = hinted+cap | tie | 0.981, 1.000, 1.000 |
| p99 batch @0.55 | prio+cap = hinted+cap | tie | 1.018, 0.991, 1.009 |
| p99 batch @0.60 | prio+cap = hinted+cap | tie | 1.023, 1.000, 0.971 |
| p99 batch @0.65 | prio+cap = hinted+cap | tie | 0.982, 0.988, 1.013 |
| p99 batch @0.70 | prio+cap = hinted+cap | inconclusive | 1.105, 0.985, 1.015 |
| p99 batch @0.75 | prio+cap = hinted+cap | tie | 0.957, 0.989, 0.981 |
| p99 batch @0.80 | prio+cap = hinted+cap | inconclusive | 0.980, 0.881, 1.056 |
| p99 batch @0.85 | prio+cap = hinted+cap | inconclusive | 0.914, 1.038, 1.026 |
| p99 batch @0.90 | prio+cap = hinted+cap | tie | 0.983, 1.006, 1.003 |
| p99 batch @0.95 | prio+cap = hinted+cap | inconclusive | 1.389, 0.713, 0.850 |
| SLO-load | prio_edf+cap = hinted+cap | tie | 1.000, 1.000, 0.988 |
| p99 short @0.50 | prio_edf+cap = hinted+cap | tie | 1.021, 1.000, 1.000 |
| p99 short @0.55 | prio_edf+cap = hinted+cap | tie | 1.019, 1.019, 0.981 |
| p99 short @0.60 | prio_edf+cap = hinted+cap | tie | 1.000, 0.983, 1.000 |
| p99 short @0.65 | prio_edf+cap = hinted+cap | tie | 1.000, 1.000, 1.000 |
| p99 short @0.70 | prio_edf+cap = hinted+cap | tie | 1.000, 1.000, 1.000 |
| p99 short @0.75 | prio_edf+cap = hinted+cap | tie | 1.000, 1.000, 1.015 |
| p99 short @0.80 | prio_edf+cap = hinted+cap | tie | 1.000, 1.000, 1.000 |
| p99 short @0.85 | prio_edf+cap = hinted+cap | tie | 0.987, 0.988, 1.013 |
| p99 short @0.90 | prio_edf+cap = hinted+cap | inconclusive | 1.019, 1.045, 1.084 |
| p99 short @0.95 | prio_edf+cap = hinted+cap | higher | 1.178, 1.050, 1.104 |
| p99 long @0.50 | prio_edf+cap = hinted+cap | tie | 1.000, 0.990, 1.010 |
| p99 long @0.55 | prio_edf+cap = hinted+cap | tie | 1.000, 0.991, 0.972 |
| p99 long @0.60 | prio_edf+cap = hinted+cap | tie | 0.991, 0.983, 1.000 |
| p99 long @0.65 | prio_edf+cap = hinted+cap | tie | 1.000, 0.992, 0.985 |
| p99 long @0.70 | prio_edf+cap = hinted+cap | tie | 1.007, 1.000, 1.021 |
| p99 long @0.75 | prio_edf+cap = hinted+cap | tie | 0.988, 1.012, 0.994 |
| p99 long @0.80 | prio_edf+cap = hinted+cap | tie | 1.042, 0.984, 1.015 |
| p99 long @0.85 | prio_edf+cap = hinted+cap | inconclusive | 0.956, 0.936, 1.065 |
| p99 long @0.90 | prio_edf+cap = hinted+cap | higher | 1.071, 1.055, 1.059 |
| p99 long @0.95 | prio_edf+cap = hinted+cap | higher | 1.169, 1.072, 1.097 |
| p99 batch @0.50 | prio_edf+cap = hinted+cap | tie | 1.000, 0.990, 1.010 |
| p99 batch @0.55 | prio_edf+cap = hinted+cap | tie | 1.018, 1.000, 0.958 |
| p99 batch @0.60 | prio_edf+cap = hinted+cap | tie | 0.978, 0.956, 1.015 |
| p99 batch @0.65 | prio_edf+cap = hinted+cap | tie | 0.994, 1.013, 0.994 |
| p99 batch @0.70 | prio_edf+cap = hinted+cap | inconclusive | 1.093, 0.995, 1.042 |
| p99 batch @0.75 | prio_edf+cap = hinted+cap | tie | 0.972, 1.000, 0.989 |
| p99 batch @0.80 | prio_edf+cap = hinted+cap | tie | 0.962, 0.981, 0.977 |
| p99 batch @0.85 | prio_edf+cap = hinted+cap | inconclusive | 0.914, 0.971, 1.039 |
| p99 batch @0.90 | prio_edf+cap = hinted+cap | tie | 1.005, 1.009, 1.011 |
| p99 batch @0.95 | prio_edf+cap = hinted+cap | higher | 1.171, 1.053, 1.101 |
| SLO-load | prio+promote = prio_edf+promote | tie | 1.000, 0.989, 1.000 |
| p99 short @0.50 | prio+promote = prio_edf+promote | tie | 1.000, 1.021, 0.980 |
| p99 short @0.55 | prio+promote = prio_edf+promote | tie | 1.019, 1.000, 1.000 |
| p99 short @0.60 | prio+promote = prio_edf+promote | tie | 1.000, 1.000, 1.018 |
| p99 short @0.65 | prio+promote = prio_edf+promote | tie | 1.000, 1.000, 1.000 |
| p99 short @0.70 | prio+promote = prio_edf+promote | tie | 1.000, 1.000, 1.000 |
| p99 short @0.75 | prio+promote = prio_edf+promote | tie | 1.000, 1.000, 1.000 |
| p99 short @0.80 | prio+promote = prio_edf+promote | tie | 0.986, 1.000, 1.000 |
| p99 short @0.85 | prio+promote = prio_edf+promote | tie | 1.013, 1.000, 1.012 |
| p99 short @0.90 | prio+promote = prio_edf+promote | inconclusive | 1.280, 0.887, 0.861 |
| p99 short @0.95 | prio+promote = prio_edf+promote | higher | 1.367, 1.079, 1.165 |
| p99 long @0.50 | prio+promote = prio_edf+promote | tie | 1.000, 1.000, 0.980 |
| p99 long @0.55 | prio+promote = prio_edf+promote | tie | 0.991, 1.000, 0.991 |
| p99 long @0.60 | prio+promote = prio_edf+promote | tie | 0.983, 1.000, 1.000 |
| p99 long @0.65 | prio+promote = prio_edf+promote | tie | 0.984, 1.000, 1.000 |
| p99 long @0.70 | prio+promote = prio_edf+promote | tie | 1.000, 0.986, 1.014 |
| p99 long @0.75 | prio+promote = prio_edf+promote | tie | 1.006, 0.988, 1.006 |
| p99 long @0.80 | prio+promote = prio_edf+promote | inconclusive | 0.950, 0.943, 0.980 |
| p99 long @0.85 | prio+promote = prio_edf+promote | inconclusive | 1.071, 1.026, 1.048 |
| p99 long @0.90 | prio+promote = prio_edf+promote | inconclusive | 1.057, 0.981, 0.983 |
| p99 long @0.95 | prio+promote = prio_edf+promote | higher | 1.363, 1.084, 1.179 |
| p99 batch @0.50 | prio+promote = prio_edf+promote | tie | 1.019, 1.010, 0.990 |
| p99 batch @0.55 | prio+promote = prio_edf+promote | tie | 0.974, 0.991, 0.991 |
| p99 batch @0.60 | prio+promote = prio_edf+promote | inconclusive | 0.928, 0.993, 1.039 |
| p99 batch @0.65 | prio+promote = prio_edf+promote | tie | 0.994, 1.019, 1.013 |
| p99 batch @0.70 | prio+promote = prio_edf+promote | tie | 1.041, 0.951, 0.980 |
| p99 batch @0.75 | prio+promote = prio_edf+promote | inconclusive | 1.066, 1.020, 1.069 |
| p99 batch @0.80 | prio+promote = prio_edf+promote | tie | 0.980, 0.980, 0.991 |
| p99 batch @0.85 | prio+promote = prio_edf+promote | tie | 1.025, 1.000, 1.015 |
| p99 batch @0.90 | prio+promote = prio_edf+promote | tie | 1.040, 0.983, 0.988 |
| p99 batch @0.95 | prio+promote = prio_edf+promote | higher | 1.376, 1.076, 1.152 |
| SLO-load | prio+promote = hinted+promote | tie | 1.000, 1.000, 1.000 |
| p99 short @0.50 | prio+promote = hinted+promote | tie | 1.000, 1.021, 0.980 |
| p99 short @0.55 | prio+promote = hinted+promote | tie | 1.000, 1.000, 1.000 |
| p99 short @0.60 | prio+promote = hinted+promote | tie | 1.018, 1.000, 1.000 |
| p99 short @0.65 | prio+promote = hinted+promote | tie | 1.000, 1.000, 1.000 |
| p99 short @0.70 | prio+promote = hinted+promote | tie | 1.016, 1.000, 1.000 |
| p99 short @0.75 | prio+promote = hinted+promote | tie | 1.000, 1.000, 1.000 |
| p99 short @0.80 | prio+promote = hinted+promote | tie | 1.000, 1.000, 1.000 |
| p99 short @0.85 | prio+promote = hinted+promote | tie | 1.000, 1.025, 1.000 |
| p99 short @0.90 | prio+promote = hinted+promote | inconclusive | 1.441, 0.808, 0.946 |
| p99 short @0.95 | prio+promote = hinted+promote | inconclusive | 1.075, 0.726, 1.415 |
| p99 long @0.50 | prio+promote = hinted+promote | tie | 0.990, 1.000, 0.990 |
| p99 long @0.55 | prio+promote = hinted+promote | tie | 0.981, 1.000, 1.009 |
| p99 long @0.60 | prio+promote = hinted+promote | tie | 1.009, 1.017, 0.983 |
| p99 long @0.65 | prio+promote = hinted+promote | tie | 0.992, 1.008, 1.016 |
| p99 long @0.70 | prio+promote = hinted+promote | tie | 1.014, 0.986, 1.000 |
| p99 long @0.75 | prio+promote = hinted+promote | tie | 1.037, 0.988, 0.988 |
| p99 long @0.80 | prio+promote = hinted+promote | inconclusive | 1.064, 0.971, 1.034 |
| p99 long @0.85 | prio+promote = hinted+promote | inconclusive | 1.000, 1.156, 1.027 |
| p99 long @0.90 | prio+promote = hinted+promote | inconclusive | 1.070, 0.967, 1.007 |
| p99 long @0.95 | prio+promote = hinted+promote | inconclusive | 1.078, 0.731, 1.423 |
| p99 batch @0.50 | prio+promote = hinted+promote | tie | 1.019, 1.000, 0.990 |
| p99 batch @0.55 | prio+promote = hinted+promote | tie | 0.974, 1.000, 1.009 |
| p99 batch @0.60 | prio+promote = hinted+promote | tie | 0.957, 1.007, 1.000 |
| p99 batch @0.65 | prio+promote = hinted+promote | tie | 0.987, 1.025, 1.019 |
| p99 batch @0.70 | prio+promote = hinted+promote | inconclusive | 1.026, 0.917, 0.980 |
| p99 batch @0.75 | prio+promote = hinted+promote | inconclusive | 1.086, 1.000, 1.000 |
| p99 batch @0.80 | prio+promote = hinted+promote | tie | 1.038, 0.972, 1.029 |
| p99 batch @0.85 | prio+promote = hinted+promote | tie | 1.005, 1.040, 1.012 |
| p99 batch @0.90 | prio+promote = hinted+promote | inconclusive | 1.056, 0.978, 0.995 |
| p99 batch @0.95 | prio+promote = hinted+promote | inconclusive | 1.086, 0.748, 1.396 |
| SLO-load | prio_edf+promote = hinted+promote | tie | 1.000, 1.011, 1.000 |
| p99 short @0.50 | prio_edf+promote = hinted+promote | tie | 1.000, 1.000, 1.000 |
| p99 short @0.55 | prio_edf+promote = hinted+promote | tie | 0.981, 1.000, 1.000 |
| p99 short @0.60 | prio_edf+promote = hinted+promote | tie | 1.018, 1.000, 0.983 |
| p99 short @0.65 | prio_edf+promote = hinted+promote | tie | 1.000, 1.000, 1.000 |
| p99 short @0.70 | prio_edf+promote = hinted+promote | tie | 1.016, 1.000, 1.000 |
| p99 short @0.75 | prio_edf+promote = hinted+promote | tie | 1.000, 1.000, 1.000 |
| p99 short @0.80 | prio_edf+promote = hinted+promote | tie | 1.014, 1.000, 1.000 |
| p99 short @0.85 | prio_edf+promote = hinted+promote | tie | 0.988, 1.025, 0.988 |
| p99 short @0.90 | prio_edf+promote = hinted+promote | inconclusive | 1.126, 0.910, 1.098 |
| p99 short @0.95 | prio_edf+promote = hinted+promote | inconclusive | 0.786, 0.673, 1.214 |
| p99 long @0.50 | prio_edf+promote = hinted+promote | tie | 0.990, 1.000, 1.010 |
| p99 long @0.55 | prio_edf+promote = hinted+promote | tie | 0.991, 1.000, 1.019 |
| p99 long @0.60 | prio_edf+promote = hinted+promote | tie | 1.027, 1.017, 0.983 |
| p99 long @0.65 | prio_edf+promote = hinted+promote | tie | 1.008, 1.008, 1.016 |
| p99 long @0.70 | prio_edf+promote = hinted+promote | tie | 1.014, 1.000, 0.986 |
| p99 long @0.75 | prio_edf+promote = hinted+promote | tie | 1.030, 1.000, 0.982 |
| p99 long @0.80 | prio_edf+promote = hinted+promote | inconclusive | 1.120, 1.030, 1.055 |
| p99 long @0.85 | prio_edf+promote = hinted+promote | inconclusive | 0.934, 1.126, 0.981 |
| p99 long @0.90 | prio_edf+promote = hinted+promote | tie | 1.012, 0.985, 1.025 |
| p99 long @0.95 | prio_edf+promote = hinted+promote | inconclusive | 0.791, 0.674, 1.207 |
| p99 batch @0.50 | prio_edf+promote = hinted+promote | tie | 1.000, 0.990, 1.000 |
| p99 batch @0.55 | prio_edf+promote = hinted+promote | tie | 1.000, 1.009, 1.018 |
| p99 batch @0.60 | prio_edf+promote = hinted+promote | tie | 1.031, 1.015, 0.963 |
| p99 batch @0.65 | prio_edf+promote = hinted+promote | tie | 0.994, 1.006, 1.006 |
| p99 batch @0.70 | prio_edf+promote = hinted+promote | tie | 0.985, 0.964, 1.000 |
| p99 batch @0.75 | prio_edf+promote = hinted+promote | inconclusive | 1.019, 0.981, 0.936 |
| p99 batch @0.80 | prio_edf+promote = hinted+promote | inconclusive | 1.060, 0.991, 1.038 |
| p99 batch @0.85 | prio_edf+promote = hinted+promote | tie | 0.980, 1.040, 0.998 |
| p99 batch @0.90 | prio_edf+promote = hinted+promote | tie | 1.015, 0.995, 1.007 |
| p99 batch @0.95 | prio_edf+promote = hinted+promote | inconclusive | 0.789, 0.696, 1.212 |

A/A noise range on SLO-load: none (no pair called different). On p99: x1.135 at 0.80, x1.393 at 0.85, x2.050 at 0.90, x1.493 at 0.95.

## T2: rho = 0.80

Medians of repeats: p99 and mean latency (us), served = answered / sent.

| config | short p99 | short mean | short served | long p99 | long mean | long served | batch p99 | batch mean | batch served |
|---|---|---|---|---|---|---|---|---|---|
| fifo | 172 | 33.8 | 100.00% | 218 | 78.8 | 100.00% | 220 | 78.8 | 100.00% |
| prio | 72 | 25.8 | 100.00% | 191 | 76.6 | 100.00% | 348 | 86.5 | 100.00% |
| prio_edf | 72 | 25.8 | 100.00% | 191 | 76.8 | 100.00% | 362 | 86.8 | 100.00% |
| hinted | 72 | 25.6 | 100.00% | 186 | 76.5 | 100.00% | 350 | 86.5 | 100.00% |
| edf | 173 | 33.4 | 100.00% | 220 | 78.3 | 100.00% | 218 | 78.2 | 100.00% |
| fifo+rx | 176 | 33.6 | 100.00% | 222 | 78.7 | 100.00% | 222 | 78.8 | 100.00% |
| prio+rx | 63 | 24.5 | 100.00% | 190 | 76.8 | 100.00% | 381 | 88.7 | 100.00% |
| prio_edf+rx | 63 | 24.5 | 100.00% | 191 | 76.8 | 100.00% | 396 | 90.1 | 100.00% |
| hinted+rx | 63 | 24.5 | 100.00% | 193 | 76.8 | 100.00% | 390 | 89.3 | 100.00% |
| edf+rx | 168 | 33.6 | 100.00% | 215 | 78.7 | 100.00% | 217 | 78.8 | 100.00% |
| prio+cap | 73 | 26.1 | 100.00% | 195 | 77.4 | 100.00% | 359 | 87.2 | 100.00% |
| prio_edf+cap | 73 | 25.9 | 100.00% | 193 | 77.2 | 100.00% | 365 | 87.4 | 100.00% |
| hinted+cap | 73 | 25.9 | 100.00% | 197 | 77.0 | 100.00% | 357 | 86.9 | 100.00% |
| edf+cap | 157 | 33.3 | 100.00% | 227 | 79.2 | 100.00% | 232 | 79.2 | 100.00% |
| prio+promote | 73 | 26.1 | 100.00% | 205 | 77.6 | 100.00% | 347 | 86.3 | 100.00% |
| prio_edf+promote | 73 | 25.8 | 100.00% | 198 | 77.0 | 100.00% | 344 | 85.3 | 100.00% |
| hinted+promote | 73 | 26.1 | 100.00% | 212 | 77.8 | 100.00% | 355 | 86.5 | 100.00% |

## T2: rho = 0.90

Medians of repeats: p99 and mean latency (us), served = answered / sent.

| config | short p99 | short mean | short served | long p99 | long mean | long served | batch p99 | batch mean | batch served |
|---|---|---|---|---|---|---|---|---|---|
| fifo | 384 | 70.2 | 100.00% | 430 | 115.4 | 100.00% | 434 | 115.2 | 100.00% |
| prio | 81 | 35.1 | 100.00% | 284 | 98.7 | 100.00% | 1052 | 164.7 | 100.00% |
| prio_edf | 82 | 35.3 | 100.00% | 289 | 99.7 | 100.00% | 1124 | 171.4 | 100.00% |
| hinted | 82 | 35.4 | 100.00% | 291 | 99.9 | 100.00% | 1106 | 171.3 | 100.00% |
| edf | 387 | 69.3 | 100.00% | 429 | 114.0 | 100.00% | 430 | 114.4 | 100.00% |
| fifo+rx | 385 | 69.5 | 100.00% | 435 | 114.9 | 100.00% | 430 | 114.5 | 100.00% |
| prio+rx | 65 | 31.2 | 100.00% | 285 | 98.3 | 100.00% | 1075 | 170.5 | 100.00% |
| prio_edf+rx | 65 | 31.2 | 100.00% | 286 | 98.0 | 100.00% | 1173 | 175.4 | 100.00% |
| hinted+rx | 65 | 31.1 | 100.00% | 285 | 97.8 | 100.00% | 1128 | 173.2 | 100.00% |
| edf+rx | 368 | 68.5 | 100.00% | 414 | 113.3 | 100.00% | 410 | 113.3 | 100.00% |
| prio+cap | 111 | 37.6 | 100.00% | 424 | 106.3 | 100.00% | 643 | 156.4 | 100.00% |
| prio_edf+cap | 107 | 37.0 | 100.00% | 418 | 104.6 | 100.00% | 637 | 152.9 | 100.00% |
| hinted+cap | 116 | 37.7 | 100.00% | 441 | 106.6 | 100.00% | 644 | 156.7 | 100.00% |
| edf+cap | 199 | 62.4 | 100.00% | 472 | 117.7 | 100.00% | 471 | 117.0 | 100.00% |
| prio+promote | 202 | 39.8 | 100.00% | 407 | 109.4 | 100.00% | 599 | 142.7 | 100.00% |
| prio_edf+promote | 183 | 39.3 | 100.00% | 409 | 109.2 | 100.00% | 592 | 141.2 | 100.00% |
| hinted+promote | 191 | 40.2 | 100.00% | 410 | 112.1 | 100.00% | 596 | 146.7 | 100.00% |

## Secondary: each kind's p99 per sweep level, paired rule

H = higher p99 (worse), L = lower, T = tie, I = inconclusive; * = noise-limited.

| comparison | kind | 0.50 | 0.55 | 0.60 | 0.65 | 0.70 | 0.75 | 0.80 | 0.85 | 0.90 | 0.95 | 1.00 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fifo+rx vs fifo fifo | short | T | T | T | T | T | T | T | I | I | I | - |
| fifo+rx vs fifo fifo | long | T | T | T | T | T | T | T | I | I | I | - |
| fifo+rx vs fifo fifo | batch | T | T | T | T | T | T | T | I | I | I | - |
| fifo+rx vs plain fifo | short | T | T | T | T | T | T | T | I | I | I | - |
| fifo+rx vs plain fifo | long | T | T | T | T | T | T | T | I | I | I | - |
| fifo+rx vs plain fifo | batch | T | T | T | T | T | T | T | I | I | I | - |
| prio vs fifo fifo | short | L | L | L | L | L | L | L | L | L | L | - |
| prio vs fifo fifo | long | T | T | T | I | T | L | L | L* | L* | L | - |
| prio vs fifo fifo | batch | T | H | H | H | H | H | H | H | H | H | - |
| prio+rx vs fifo fifo | short | L | L | L | L | L | L | L | L | L | L | - |
| prio+rx vs fifo fifo | long | T | T | T | I | T | L | L | L* | L* | L | - |
| prio+rx vs fifo fifo | batch | T | H | H | H | H | H | H | H | H | H | - |
| prio+rx vs plain prio | short | T | T | I | T | T | L | L | L* | L* | L | - |
| prio+rx vs plain prio | long | T | T | T | T | T | T | T | T | T | I | - |
| prio+rx vs plain prio | batch | T | I | I | I | H | I | H* | H* | I | I | - |
| prio+cap vs fifo fifo | short | L | L | L | L | L | L | L | L | L | I | - |
| prio+cap vs fifo fifo | long | T | T | T | I | T | L | I | L* | I | I | - |
| prio+cap vs fifo fifo | batch | I | H | H | H | H | H | H | H | H* | I | - |
| prio+cap vs plain prio | short | T | T | T | T | T | T | T | T | H* | H | - |
| prio+cap vs plain prio | long | T | T | T | T | T | T | I | I | H* | H | - |
| prio+cap vs plain prio | batch | T | T | T | T | T | I | I | T | L* | L | - |
| prio+promote vs fifo fifo | short | L | L | L | L | L | L | L | L | L | I | - |
| prio+promote vs fifo fifo | long | T | T | T | I | T | L | I | I | I | I | - |
| prio+promote vs fifo fifo | batch | T | H | H | H | H | H | H | H | H* | I | - |
| prio+promote vs plain prio | short | T | T | T | T | T | T | T | T | H | H | - |
| prio+promote vs plain prio | long | T | T | T | T | T | T | H* | H* | H* | H | - |
| prio+promote vs plain prio | batch | T | T | T | T | I | I | T | L | L* | L | - |
| prio_edf vs fifo fifo | short | L | L | L | L | L | L | L | L | L | L | - |
| prio_edf vs fifo fifo | long | T | T | T | I | T | L | L | L* | L* | L | - |
| prio_edf vs fifo fifo | batch | I | H | H | H | H | H | H | H | H | H | - |
| prio_edf vs rung below prio | short | T | T | T | T | T | T | T | T | T | I | - |
| prio_edf vs rung below prio | long | T | T | T | T | T | T | T | T | T | I | - |
| prio_edf vs rung below prio | batch | T | T | T | T | I | I | I | I | I | I | - |
| prio_edf+rx vs fifo fifo | short | L | L | L | L | L | L | L | L | L | L | - |
| prio_edf+rx vs fifo fifo | long | T | T | T | I | T | L | L | L* | L* | L | - |
| prio_edf+rx vs fifo fifo | batch | I | H | H | H | H | H | H | H | H | H | - |
| prio_edf+rx vs plain prio_edf | short | T | T | T | T | T | L | L | L* | L* | I | - |
| prio_edf+rx vs plain prio_edf | long | T | T | T | T | T | T | T | T | T | I | - |
| prio_edf+rx vs plain prio_edf | batch | T | T | I | T | I | I | H* | I | I | I | - |
| prio_edf+cap vs fifo fifo | short | L | L | L | L | L | L | L | L | L | I | - |
| prio_edf+cap vs fifo fifo | long | T | T | T | I | T | L | L | I | I | I | - |
| prio_edf+cap vs fifo fifo | batch | T | H | H | H | H | H | H | H | H* | I | - |
| prio_edf+cap vs plain prio_edf | short | T | T | T | T | T | T | T | T | H* | H | - |
| prio_edf+cap vs plain prio_edf | long | T | T | T | T | T | T | T | H* | H* | H | - |
| prio_edf+cap vs plain prio_edf | batch | T | T | T | T | I | I | T | I | L* | L | - |
| prio_edf+promote vs fifo fifo | short | L | L | L | L | L | L | L | L | L | H* | - |
| prio_edf+promote vs fifo fifo | long | T | T | T | I | T | I | L* | I | I | H* | - |
| prio_edf+promote vs fifo fifo | batch | T | H | H | H | H | H | H | H | H* | I | - |
| prio_edf+promote vs plain prio_edf | short | T | T | T | T | T | T | T | I | H | H | - |
| prio_edf+promote vs plain prio_edf | long | T | T | T | T | T | T | T | H* | H* | H | - |
| prio_edf+promote vs plain prio_edf | batch | T | T | I | T | T | I | I | L | L* | L | - |
| hinted vs fifo fifo | short | L | L | L | L | L | L | L | L | L | L | - |
| hinted vs fifo fifo | long | T | T | T | I | T | L | L | L* | L* | L | - |
| hinted vs fifo fifo | batch | T | H | H | H | H | H | H | H | H | H | - |
| hinted vs rung below prio_edf | short | T | T | T | T | T | T | T | T | T | I | - |
| hinted vs rung below prio_edf | long | T | T | T | T | T | T | T | T | T | I | - |
| hinted vs rung below prio_edf | batch | T | T | I | T | T | T | I | I | I | I | - |
| hinted+rx vs fifo fifo | short | L | L | L | L | L | L | L | L | L | L | - |
| hinted+rx vs fifo fifo | long | T | T | T | I | T | L | L | L* | L* | L | - |
| hinted+rx vs fifo fifo | batch | I | H | H | H | H | H | H | H | H | H | - |
| hinted+rx vs plain hinted | short | T | T | I | T | I | L | L | L* | L* | L* | - |
| hinted+rx vs plain hinted | long | T | T | T | T | T | T | I | T | T | T | - |
| hinted+rx vs plain hinted | batch | T | T | T | T | H | H | H* | I | I | I | - |
| hinted+cap vs fifo fifo | short | L | L | L | L | L | L | L | L | L | I | - |
| hinted+cap vs fifo fifo | long | T | T | T | I | T | L | L | L* | I | I | - |
| hinted+cap vs fifo fifo | batch | T | H | H | H | H | H | H | H | H* | I | - |
| hinted+cap vs plain hinted | short | T | T | T | T | T | T | T | T | H* | H | - |
| hinted+cap vs plain hinted | long | T | T | T | T | T | T | I | I | H* | H | - |
| hinted+cap vs plain hinted | batch | T | T | I | T | I | I | I | I | L* | L | - |
| hinted+promote vs fifo fifo | short | L | L | L | L | L | L | L | L | L | I | - |
| hinted+promote vs fifo fifo | long | T | T | T | T | T | L | I | I | I | I | - |
| hinted+promote vs fifo fifo | batch | T | H | H | H | H | H | H | H | H* | I | - |
| hinted+promote vs plain hinted | short | T | T | T | T | T | T | T | I | H | H | - |
| hinted+promote vs plain hinted | long | T | T | T | T | T | I | H | H* | H* | H | - |
| hinted+promote vs plain hinted | batch | T | T | I | T | T | I | I | L | L* | L | - |
| edf vs fifo fifo | short | T | T | T | T | T | T | T | I | I | I | - |
| edf vs fifo fifo | long | T | T | T | T | T | T | T | I | I | L* | - |
| edf vs fifo fifo | batch | T | T | T | T | T | I | T | I | I | I | - |
| edf+rx vs fifo fifo | short | T | T | T | T | T | I | I | I | I | T | - |
| edf+rx vs fifo fifo | long | T | T | T | T | T | I | I | I | I | T | - |
| edf+rx vs fifo fifo | batch | T | T | I | T | T | I | T | I | I | T | - |
| edf+rx vs plain edf | short | T | T | T | T | T | I | I | T | I | I | - |
| edf+rx vs plain edf | long | T | T | T | T | T | I | I | T | I | I | - |
| edf+rx vs plain edf | batch | T | T | T | I | T | I | I | T | I | I | - |
| edf+cap vs fifo fifo | short | T | T | T | T | T | I | L* | L* | L* | I | - |
| edf+cap vs fifo fifo | long | T | T | T | T | T | T | I | I | I | I | - |
| edf+cap vs fifo fifo | batch | T | T | T | T | T | I | I | H* | I | I | - |
| edf+cap vs plain edf | short | T | T | T | T | T | T | L* | L* | L* | H* | - |
| edf+cap vs plain edf | long | T | T | T | T | T | T | I | I | H* | H* | - |
| edf+cap vs plain edf | batch | T | T | T | T | T | T | I | H* | H* | H* | - |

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

## F3: served fraction per class and the overflow list (class, rho >= 0.9)

Median of repeats. rq_overflow / hinted_overflow: threads readied into the overflow list during the level (the 32-slot ring was full).

| config | rho | HIGH served | NORMAL served | LOW served | rq_overflow | hinted_overflow |
|---|---|---|---|---|---|---|
| fifo | 0.90 | 1.000 | 1.000 | 1.000 | 1583 | 1287 |
| fifo | 0.95 | 1.000 | 1.000 | 1.000 | 52717 | 42094 |
| fifo | 1.00 | 0.979 | 0.979 | 0.979 | 847783 | 677231 |
| prio | 0.90 | 1.000 | 1.000 | 1.000 | 13 | 12 |
| prio | 0.95 | 1.000 | 1.000 | 1.000 | 2232 | 1817 |
| prio | 1.00 | 0.975 | 0.975 | 0.974 | 855221 | 681822 |
| prio_edf | 0.90 | 1.000 | 1.000 | 1.000 | 0 | 0 |
| prio_edf | 0.95 | 1.000 | 1.000 | 1.000 | 3521 | 2844 |
| prio_edf | 1.00 | 0.973 | 0.972 | 0.973 | 873104 | 696787 |
| hinted | 0.90 | 1.000 | 1.000 | 1.000 | 10 | 8 |
| hinted | 0.95 | 1.000 | 1.000 | 1.000 | 2312 | 1835 |
| hinted | 1.00 | 0.972 | 0.972 | 0.973 | 860867 | 686306 |
| edf | 0.90 | 1.000 | 1.000 | 1.000 | 2128 | 1705 |
| edf | 0.95 | 1.000 | 1.000 | 1.000 | 49661 | 39683 |
| edf | 1.00 | 0.975 | 0.974 | 0.974 | 891832 | 711848 |
| fifo+rx | 0.90 | 1.000 | 1.000 | 1.000 | 1669 | 1354 |
| fifo+rx | 0.95 | 1.000 | 1.000 | 1.000 | 47078 | 37741 |
| fifo+rx | 1.00 | 0.980 | 0.980 | 0.980 | 809494 | 645653 |
| prio+rx | 0.90 | 1.000 | 1.000 | 1.000 | 1 | 1 |
| prio+rx | 0.95 | 1.000 | 1.000 | 1.000 | 4045 | 3300 |
| prio+rx | 1.00 | 0.973 | 0.975 | 0.973 | 859195 | 684788 |
| prio_edf+rx | 0.90 | 1.000 | 1.000 | 1.000 | 0 | 0 |
| prio_edf+rx | 0.95 | 1.000 | 1.000 | 1.000 | 5430 | 4318 |
| prio_edf+rx | 1.00 | 0.972 | 0.973 | 0.972 | 862427 | 687690 |
| hinted+rx | 0.90 | 1.000 | 1.000 | 1.000 | 0 | 0 |
| hinted+rx | 0.95 | 1.000 | 1.000 | 1.000 | 3177 | 2581 |
| hinted+rx | 1.00 | 0.972 | 0.972 | 0.972 | 855016 | 681433 |
| edf+rx | 0.90 | 1.000 | 1.000 | 1.000 | 2036 | 1637 |
| edf+rx | 0.95 | 1.000 | 1.000 | 1.000 | 56327 | 44896 |
| edf+rx | 1.00 | 0.974 | 0.974 | 0.974 | 874404 | 697446 |
| prio+cap | 0.90 | 1.000 | 1.000 | 1.000 | 1192 | 956 |
| prio+cap | 0.95 | 1.000 | 1.000 | 1.000 | 49847 | 39759 |
| prio+cap | 1.00 | 0.969 | 0.969 | 0.969 | 862787 | 687859 |
| prio_edf+cap | 0.90 | 1.000 | 1.000 | 1.000 | 1877 | 1466 |
| prio_edf+cap | 0.95 | 1.000 | 1.000 | 1.000 | 32879 | 26360 |
| prio_edf+cap | 1.00 | 0.969 | 0.968 | 0.969 | 859869 | 685708 |
| hinted+cap | 0.90 | 1.000 | 1.000 | 1.000 | 1338 | 1051 |
| hinted+cap | 0.95 | 1.000 | 1.000 | 1.000 | 47244 | 37792 |
| hinted+cap | 1.00 | 0.969 | 0.969 | 0.968 | 860698 | 686123 |
| edf+cap | 0.90 | 1.000 | 1.000 | 1.000 | 2920 | 2367 |
| edf+cap | 0.95 | 1.000 | 1.000 | 1.000 | 60589 | 48289 |
| edf+cap | 1.00 | 0.968 | 0.969 | 0.969 | 851280 | 679234 |
| prio+promote | 0.90 | 1.000 | 1.000 | 1.000 | 1482 | 1187 |
| prio+promote | 0.95 | 1.000 | 1.000 | 1.000 | 46306 | 37156 |
| prio+promote | 1.00 | 0.971 | 0.971 | 0.970 | 859911 | 685843 |
| prio_edf+promote | 0.90 | 1.000 | 1.000 | 1.000 | 2215 | 1740 |
| prio_edf+promote | 0.95 | 1.000 | 1.000 | 1.000 | 48038 | 38429 |
| prio_edf+promote | 1.00 | 0.973 | 0.973 | 0.972 | 860511 | 686027 |
| hinted+promote | 0.90 | 1.000 | 1.000 | 1.000 | 2326 | 1901 |
| hinted+promote | 0.95 | 1.000 | 1.000 | 1.000 | 56416 | 45222 |
| hinted+promote | 1.00 | 0.969 | 0.968 | 0.969 | 874955 | 698094 |

## F3: served fraction per class and the overflow list (class-overload, rho >= 0.9)

Median of repeats. rq_overflow / hinted_overflow: threads readied into the overflow list during the level (the 32-slot ring was full).

| config | rho | HIGH served | NORMAL served | LOW served | rq_overflow | hinted_overflow |
|---|---|---|---|---|---|---|
| fifo | 1.00 | 0.981 | 0.981 | 0.981 | 822614 | 656011 |
| fifo | 1.10 | 0.884 | 0.884 | 0.884 | 758358 | 604224 |
| fifo | 1.20 | 0.809 | 0.807 | 0.808 | 755178 | 601180 |
| fifo | 1.30 | 0.747 | 0.746 | 0.746 | 751814 | 598984 |
| prio | 1.00 | 0.971 | 0.972 | 0.971 | 862512 | 687857 |
| prio | 1.10 | 0.878 | 0.878 | 0.877 | 836225 | 666764 |
| prio | 1.20 | 0.805 | 0.805 | 0.805 | 833084 | 663928 |
| prio | 1.30 | 0.741 | 0.743 | 0.743 | 827337 | 659027 |
| prio_edf | 1.00 | 0.973 | 0.973 | 0.972 | 850586 | 678498 |
| prio_edf | 1.10 | 0.877 | 0.877 | 0.878 | 836938 | 667215 |
| prio_edf | 1.20 | 0.804 | 0.804 | 0.804 | 831594 | 663164 |
| prio_edf | 1.30 | 0.742 | 0.741 | 0.742 | 827701 | 659833 |
| hinted | 1.00 | 0.973 | 0.973 | 0.973 | 866802 | 691313 |
| hinted | 1.10 | 0.879 | 0.878 | 0.879 | 836867 | 667447 |
| hinted | 1.20 | 0.805 | 0.804 | 0.805 | 831532 | 662494 |
| hinted | 1.30 | 0.742 | 0.742 | 0.742 | 828739 | 660712 |
| edf | 1.00 | 0.976 | 0.976 | 0.976 | 878538 | 701410 |
| edf | 1.10 | 0.879 | 0.880 | 0.880 | 837903 | 668122 |
| edf | 1.20 | 0.805 | 0.807 | 0.805 | 831853 | 662431 |
| edf | 1.30 | 0.743 | 0.744 | 0.744 | 830246 | 661874 |
| fifo+rx | 1.00 | 0.979 | 0.980 | 0.979 | 797453 | 635963 |
| fifo+rx | 1.10 | 0.883 | 0.882 | 0.882 | 763341 | 608590 |
| fifo+rx | 1.20 | 0.810 | 0.808 | 0.809 | 753621 | 600631 |
| fifo+rx | 1.30 | 0.745 | 0.746 | 0.746 | 751115 | 598261 |
| prio+rx | 1.00 | 0.973 | 0.973 | 0.974 | 860283 | 685549 |
| prio+rx | 1.10 | 0.878 | 0.877 | 0.879 | 836633 | 667214 |
| prio+rx | 1.20 | 0.804 | 0.804 | 0.804 | 831214 | 662747 |
| prio+rx | 1.30 | 0.743 | 0.743 | 0.741 | 828894 | 660625 |
| prio_edf+rx | 1.00 | 0.972 | 0.972 | 0.973 | 849369 | 677392 |
| prio_edf+rx | 1.10 | 0.878 | 0.877 | 0.878 | 835002 | 665532 |
| prio_edf+rx | 1.20 | 0.804 | 0.805 | 0.804 | 831397 | 662926 |
| prio_edf+rx | 1.30 | 0.741 | 0.743 | 0.743 | 827260 | 659284 |
| hinted+rx | 1.00 | 0.973 | 0.973 | 0.973 | 867520 | 691868 |
| hinted+rx | 1.10 | 0.878 | 0.878 | 0.879 | 836059 | 666065 |
| hinted+rx | 1.20 | 0.806 | 0.807 | 0.804 | 832736 | 663839 |
| hinted+rx | 1.30 | 0.744 | 0.743 | 0.743 | 829259 | 660781 |
| edf+rx | 1.00 | 0.975 | 0.976 | 0.975 | 877407 | 700003 |
| edf+rx | 1.10 | 0.882 | 0.882 | 0.881 | 838391 | 668222 |
| edf+rx | 1.20 | 0.806 | 0.806 | 0.806 | 834560 | 665563 |
| edf+rx | 1.30 | 0.744 | 0.743 | 0.744 | 830265 | 661990 |
| prio+cap | 1.00 | 0.967 | 0.967 | 0.966 | 858622 | 685089 |
| prio+cap | 1.10 | 0.874 | 0.874 | 0.874 | 832080 | 662853 |
| prio+cap | 1.20 | 0.801 | 0.802 | 0.801 | 828411 | 660684 |
| prio+cap | 1.30 | 0.741 | 0.740 | 0.740 | 825057 | 658198 |
| prio_edf+cap | 1.00 | 0.968 | 0.969 | 0.968 | 861619 | 686875 |
| prio_edf+cap | 1.10 | 0.875 | 0.875 | 0.875 | 832097 | 663547 |
| prio_edf+cap | 1.20 | 0.802 | 0.802 | 0.803 | 828142 | 660665 |
| prio_edf+cap | 1.30 | 0.741 | 0.740 | 0.741 | 825488 | 658072 |
| hinted+cap | 1.00 | 0.969 | 0.969 | 0.969 | 859826 | 685275 |
| hinted+cap | 1.10 | 0.875 | 0.876 | 0.874 | 833043 | 664105 |
| hinted+cap | 1.20 | 0.802 | 0.801 | 0.803 | 828832 | 661123 |
| hinted+cap | 1.30 | 0.741 | 0.740 | 0.741 | 826238 | 659078 |
| edf+cap | 1.00 | 0.966 | 0.966 | 0.965 | 852299 | 679377 |
| edf+cap | 1.10 | 0.875 | 0.875 | 0.876 | 831675 | 663130 |
| edf+cap | 1.20 | 0.802 | 0.801 | 0.801 | 828253 | 660092 |
| edf+cap | 1.30 | 0.740 | 0.738 | 0.740 | 824594 | 657247 |
| prio+promote | 1.00 | 0.971 | 0.971 | 0.971 | 853067 | 680251 |
| prio+promote | 1.10 | 0.878 | 0.878 | 0.878 | 838132 | 668181 |
| prio+promote | 1.20 | 0.805 | 0.806 | 0.804 | 832143 | 663379 |
| prio+promote | 1.30 | 0.742 | 0.743 | 0.743 | 827180 | 659452 |
| prio_edf+promote | 1.00 | 0.969 | 0.969 | 0.969 | 869931 | 693304 |
| prio_edf+promote | 1.10 | 0.875 | 0.875 | 0.877 | 834172 | 664986 |
| prio_edf+promote | 1.20 | 0.803 | 0.805 | 0.801 | 828429 | 660012 |
| prio_edf+promote | 1.30 | 0.740 | 0.742 | 0.740 | 827978 | 659995 |
| hinted+promote | 1.00 | 0.970 | 0.970 | 0.970 | 878803 | 701024 |
| hinted+promote | 1.10 | 0.877 | 0.876 | 0.877 | 834362 | 664966 |
| hinted+promote | 1.20 | 0.802 | 0.804 | 0.802 | 830254 | 661719 |
| hinted+promote | 1.30 | 0.741 | 0.741 | 0.743 | 825568 | 658114 |

## Node pairs

Pairs per repeat: r0: B; r1: B; r2: B.
