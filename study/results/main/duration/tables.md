# duration, session main

Duration alone: 5 us and 50 us requests, both NORMAL, no deadline

Kinds: short 5 us, weight 0.8, hint NORMAL:-:5, SLO 100 us; long 50 us, weight 0.2, hint NORMAL:-:50, SLO 550 us.
Server cores: 4; connections: 128.

## T1: SLO-load

Per repeat (search, DESIGN.md 8.1); median; binding kind (the kind beyond its SLO at the lowest failing level). Verdicts by the paired rule (ratios this / other per repeat).

| config | median | per repeat | binding | vs fifo | vs rung below | vs plain |
|---|---|---|---|---|---|---|
| fifo | 0.70 | 0.70, 0.70, 0.70 | short |  |  |  |
| fifo+rx | 0.70 | 0.70, 0.70, 0.69 | short | tie fifo (1.000, 1.000, 0.986) |  | tie fifo (1.000, 1.000, 0.986) |
| prio | 0.70 | 0.70, 0.70, 0.70 | short | tie fifo (1.000, 1.000, 1.000) |  |  |
| prio+rx | 0.69 | 0.69, 0.70, 0.69 | short | tie fifo (0.986, 1.000, 0.986) |  | tie prio (0.986, 1.000, 0.986) |
| prio+cap | 0.70 | 0.70, 0.70, 0.69 | short | tie fifo (1.000, 1.000, 0.986) |  | tie prio (1.000, 1.000, 0.986) |
| prio+promote | 0.70 | 0.70, 0.69, 0.70 | short | tie fifo (1.000, 0.986, 1.000) |  | tie prio (1.000, 0.986, 1.000) |
| prio_edf | 0.70 | 0.70, 0.70, 0.70 | short | tie fifo (1.000, 1.000, 1.000) | tie prio (1.000, 1.000, 1.000) |  |
| prio_edf+rx | 0.69 | 0.69, 0.69, 0.69 | short | tie fifo (0.986, 0.986, 0.986) |  | tie prio_edf (0.986, 0.986, 0.986) |
| prio_edf+cap | 0.70 | 0.70, 0.70, 0.70 | short | tie fifo (1.000, 1.000, 1.000) |  | tie prio_edf (1.000, 1.000, 1.000) |
| prio_edf+promote | 0.70 | 0.70, 0.70, 0.69 | short | tie fifo (1.000, 1.000, 0.986) |  | tie prio_edf (1.000, 1.000, 0.986) |
| hinted | 0.89 | 0.90, 0.89, 0.89 | long | higher fifo (1.286, 1.271, 1.271) | higher prio_edf (1.286, 1.271, 1.271) |  |
| hinted+rx | 0.90 | 0.90, 0.90, 0.91 | long | higher fifo (1.286, 1.286, 1.300) |  | tie hinted (1.000, 1.011, 1.022) |
| hinted+cap | 0.90 | 0.90, 0.91, 0.90 | long | higher fifo (1.286, 1.300, 1.286) |  | tie hinted (1.000, 1.022, 1.011) |
| hinted+promote | 0.90 | 0.90, 0.90, 0.90 | long | higher fifo (1.286, 1.286, 1.286) |  | tie hinted (1.000, 1.011, 1.011) |
| edf | 0.69 | 0.70, 0.69, 0.69 | short | tie fifo (1.000, 0.986, 0.986) |  |  |
| edf+rx | 0.69 | 0.69, 0.70, 0.69 | short | tie fifo (0.986, 1.000, 0.986) |  | tie edf (0.986, 1.014, 1.000) |
| edf+cap | 0.69 | 0.70, 0.69, 0.69 | short | tie fifo (1.000, 0.986, 0.986) |  | tie edf (1.000, 1.000, 1.000) |

## T4: A/A pairs (identical by construction)

| metric | pair | verdict | ratios |
|---|---|---|---|
| SLO-load | fifo = prio | tie | 1.000, 1.000, 1.000 |
| p99 short @0.50 | fifo = prio | tie | 1.019, 0.981, 1.000 |
| p99 short @0.55 | fifo = prio | tie | 0.984, 1.000, 1.017 |
| p99 short @0.60 | fifo = prio | tie | 0.985, 0.971, 1.029 |
| p99 short @0.65 | fifo = prio | tie | 1.000, 0.964, 1.012 |
| p99 short @0.70 | fifo = prio | tie | 0.990, 0.990, 1.041 |
| p99 short @0.75 | fifo = prio | tie | 0.984, 0.984, 1.040 |
| p99 short @0.80 | fifo = prio | tie | 0.988, 1.006, 1.012 |
| p99 short @0.85 | fifo = prio | tie | 1.009, 1.004, 1.045 |
| p99 short @0.90 | fifo = prio | tie | 0.989, 1.033, 0.995 |
| p99 short @0.95 | fifo = prio | higher | 1.391, 2.332, 1.365 |
| p99 long @0.50 | fifo = prio | tie | 1.000, 0.990, 1.000 |
| p99 long @0.55 | fifo = prio | tie | 0.972, 0.991, 1.010 |
| p99 long @0.60 | fifo = prio | tie | 1.000, 0.974, 1.018 |
| p99 long @0.65 | fifo = prio | tie | 1.008, 0.992, 1.016 |
| p99 long @0.70 | fifo = prio | tie | 0.993, 0.987, 1.041 |
| p99 long @0.75 | fifo = prio | tie | 0.966, 1.000, 1.006 |
| p99 long @0.80 | fifo = prio | tie | 1.010, 1.000, 1.014 |
| p99 long @0.85 | fifo = prio | tie | 1.007, 1.000, 1.030 |
| p99 long @0.90 | fifo = prio | tie | 0.985, 1.039, 0.995 |
| p99 long @0.95 | fifo = prio | higher | 1.370, 2.274, 1.348 |
| SLO-load | fifo = prio_edf | tie | 1.000, 1.000, 1.000 |
| p99 short @0.50 | fifo = prio_edf | tie | 1.000, 0.981, 1.000 |
| p99 short @0.55 | fifo = prio_edf | tie | 0.984, 1.000, 1.000 |
| p99 short @0.60 | fifo = prio_edf | tie | 1.015, 0.986, 1.000 |
| p99 short @0.65 | fifo = prio_edf | inconclusive | 0.988, 0.929, 1.000 |
| p99 short @0.70 | fifo = prio_edf | inconclusive | 1.051, 0.980, 1.031 |
| p99 short @0.75 | fifo = prio_edf | tie | 0.984, 0.976, 1.040 |
| p99 short @0.80 | fifo = prio_edf | tie | 1.000, 1.012, 1.025 |
| p99 short @0.85 | fifo = prio_edf | tie | 1.009, 1.009, 1.027 |
| p99 short @0.90 | fifo = prio_edf | inconclusive | 1.037, 1.077, 0.966 |
| p99 short @0.95 | fifo = prio_edf | higher | 1.126, 1.109, 1.594 |
| p99 long @0.50 | fifo = prio_edf | tie | 1.000, 0.980, 1.000 |
| p99 long @0.55 | fifo = prio_edf | tie | 0.981, 0.991, 1.000 |
| p99 long @0.60 | fifo = prio_edf | tie | 1.009, 0.991, 1.009 |
| p99 long @0.65 | fifo = prio_edf | tie | 0.984, 0.969, 1.000 |
| p99 long @0.70 | fifo = prio_edf | tie | 1.034, 0.980, 1.014 |
| p99 long @0.75 | fifo = prio_edf | tie | 0.989, 0.972, 1.023 |
| p99 long @0.80 | fifo = prio_edf | tie | 1.010, 1.000, 1.038 |
| p99 long @0.85 | fifo = prio_edf | tie | 1.019, 1.007, 1.030 |
| p99 long @0.90 | fifo = prio_edf | inconclusive | 1.017, 1.081, 0.974 |
| p99 long @0.95 | fifo = prio_edf | higher | 1.131, 1.105, 1.575 |
| SLO-load | fifo = edf | tie | 1.000, 0.986, 0.986 |
| p99 short @0.50 | fifo = edf | tie | 0.981, 0.981, 1.019 |
| p99 short @0.55 | fifo = edf | tie | 0.984, 1.017, 1.017 |
| p99 short @0.60 | fifo = edf | tie | 1.015, 0.971, 0.985 |
| p99 short @0.65 | fifo = edf | tie | 1.012, 0.976, 1.012 |
| p99 short @0.70 | fifo = edf | tie | 0.970, 0.961, 1.010 |
| p99 short @0.75 | fifo = edf | tie | 1.000, 0.992, 1.024 |
| p99 short @0.80 | fifo = edf | tie | 1.012, 0.981, 0.988 |
| p99 short @0.85 | fifo = edf | tie | 1.050, 0.991, 1.004 |
| p99 short @0.90 | fifo = edf | inconclusive | 1.031, 1.082, 0.992 |
| p99 short @0.95 | fifo = edf | higher | 1.288, 1.515, 1.541 |
| p99 long @0.50 | fifo = edf | tie | 0.980, 0.980, 1.020 |
| p99 long @0.55 | fifo = edf | tie | 0.981, 1.000, 1.010 |
| p99 long @0.60 | fifo = edf | tie | 1.000, 0.974, 0.991 |
| p99 long @0.65 | fifo = edf | tie | 1.016, 0.985, 1.024 |
| p99 long @0.70 | fifo = edf | tie | 0.966, 0.980, 1.000 |
| p99 long @0.75 | fifo = edf | tie | 1.000, 0.994, 1.011 |
| p99 long @0.80 | fifo = edf | tie | 1.024, 0.981, 0.986 |
| p99 long @0.85 | fifo = edf | inconclusive | 1.056, 0.985, 1.004 |
| p99 long @0.90 | fifo = edf | inconclusive | 1.030, 1.071, 0.995 |
| p99 long @0.95 | fifo = edf | higher | 1.298, 1.510, 1.515 |
| SLO-load | fifo = prio+cap | tie | 1.000, 1.000, 0.986 |
| p99 short @0.50 | fifo = prio+cap | tie | 1.000, 1.000, 1.000 |
| p99 short @0.55 | fifo = prio+cap | tie | 0.984, 1.000, 1.000 |
| p99 short @0.60 | fifo = prio+cap | tie | 0.985, 0.986, 0.985 |
| p99 short @0.65 | fifo = prio+cap | tie | 1.025, 0.964, 1.000 |
| p99 short @0.70 | fifo = prio+cap | tie | 0.980, 0.961, 1.020 |
| p99 short @0.75 | fifo = prio+cap | tie | 1.016, 0.953, 1.008 |
| p99 short @0.80 | fifo = prio+cap | tie | 0.988, 1.000, 1.043 |
| p99 short @0.85 | fifo = prio+cap | tie | 1.014, 1.013, 0.973 |
| p99 short @0.90 | fifo = prio+cap | tie | 0.955, 1.008, 1.021 |
| p99 short @0.95 | fifo = prio+cap | higher | 1.217, 1.082, 2.330 |
| p99 long @0.50 | fifo = prio+cap | tie | 1.000, 1.000, 1.000 |
| p99 long @0.55 | fifo = prio+cap | tie | 0.981, 0.991, 1.000 |
| p99 long @0.60 | fifo = prio+cap | tie | 0.991, 0.974, 0.991 |
| p99 long @0.65 | fifo = prio+cap | tie | 1.039, 0.969, 1.008 |
| p99 long @0.70 | fifo = prio+cap | tie | 0.980, 0.993, 1.007 |
| p99 long @0.75 | fifo = prio+cap | tie | 1.023, 0.966, 1.006 |
| p99 long @0.80 | fifo = prio+cap | tie | 1.005, 0.995, 1.033 |
| p99 long @0.85 | fifo = prio+cap | tie | 1.011, 1.011, 0.974 |
| p99 long @0.90 | fifo = prio+cap | tie | 0.958, 1.012, 1.019 |
| p99 long @0.95 | fifo = prio+cap | higher | 1.212, 1.079, 2.289 |
| SLO-load | fifo = prio_edf+cap | tie | 1.000, 1.000, 1.000 |
| p99 short @0.50 | fifo = prio_edf+cap | tie | 1.019, 1.000, 1.000 |
| p99 short @0.55 | fifo = prio_edf+cap | tie | 0.951, 1.017, 1.000 |
| p99 short @0.60 | fifo = prio_edf+cap | tie | 1.015, 0.986, 1.015 |
| p99 short @0.65 | fifo = prio_edf+cap | tie | 1.012, 0.976, 1.038 |
| p99 short @0.70 | fifo = prio_edf+cap | tie | 1.040, 0.980, 1.020 |
| p99 short @0.75 | fifo = prio_edf+cap | tie | 0.984, 0.992, 1.024 |
| p99 short @0.80 | fifo = prio_edf+cap | inconclusive | 1.056, 1.037, 1.037 |
| p99 short @0.85 | fifo = prio_edf+cap | inconclusive | 1.009, 1.117, 1.031 |
| p99 short @0.90 | fifo = prio_edf+cap | inconclusive | 1.068, 1.118, 0.992 |
| p99 short @0.95 | fifo = prio_edf+cap | higher | 1.457, 1.133, 1.814 |
| p99 long @0.50 | fifo = prio_edf+cap | tie | 0.990, 1.000, 1.000 |
| p99 long @0.55 | fifo = prio_edf+cap | tie | 0.972, 0.991, 0.990 |
| p99 long @0.60 | fifo = prio_edf+cap | tie | 1.018, 1.000, 1.018 |
| p99 long @0.65 | fifo = prio_edf+cap | tie | 1.024, 0.985, 1.040 |
| p99 long @0.70 | fifo = prio_edf+cap | tie | 1.014, 1.007, 1.014 |
| p99 long @0.75 | fifo = prio_edf+cap | tie | 0.977, 1.006, 1.017 |
| p99 long @0.80 | fifo = prio_edf+cap | inconclusive | 1.053, 1.019, 1.033 |
| p99 long @0.85 | fifo = prio_edf+cap | inconclusive | 1.011, 1.108, 1.022 |
| p99 long @0.90 | fifo = prio_edf+cap | inconclusive | 1.052, 1.108, 0.995 |
| p99 long @0.95 | fifo = prio_edf+cap | higher | 1.440, 1.134, 1.789 |
| SLO-load | fifo = edf+cap | tie | 1.000, 0.986, 0.986 |
| p99 short @0.50 | fifo = edf+cap | tie | 1.000, 1.000, 1.000 |
| p99 short @0.55 | fifo = edf+cap | tie | 0.984, 1.017, 1.000 |
| p99 short @0.60 | fifo = edf+cap | tie | 1.029, 1.000, 1.015 |
| p99 short @0.65 | fifo = edf+cap | tie | 1.012, 0.988, 1.000 |
| p99 short @0.70 | fifo = edf+cap | tie | 1.010, 0.961, 1.031 |
| p99 short @0.75 | fifo = edf+cap | inconclusive | 1.016, 0.992, 1.056 |
| p99 short @0.80 | fifo = edf+cap | tie | 1.031, 1.049, 0.988 |
| p99 short @0.85 | fifo = edf+cap | inconclusive | 1.054, 1.022, 1.040 |
| p99 short @0.90 | fifo = edf+cap | higher | 1.082, 1.118, 1.062 |
| p99 short @0.95 | fifo = edf+cap | higher | 1.499, 1.386, 1.987 |
| p99 long @0.50 | fifo = edf+cap | tie | 0.990, 1.000, 1.010 |
| p99 long @0.55 | fifo = edf+cap | tie | 0.981, 1.000, 1.010 |
| p99 long @0.60 | fifo = edf+cap | tie | 1.026, 1.000, 1.009 |
| p99 long @0.65 | fifo = edf+cap | tie | 1.024, 1.000, 1.008 |
| p99 long @0.70 | fifo = edf+cap | tie | 1.000, 0.973, 1.007 |
| p99 long @0.75 | fifo = edf+cap | tie | 1.017, 0.994, 1.034 |
| p99 long @0.80 | fifo = edf+cap | tie | 1.049, 1.038, 0.995 |
| p99 long @0.85 | fifo = edf+cap | tie | 1.045, 1.011, 1.026 |
| p99 long @0.90 | fifo = edf+cap | higher | 1.060, 1.105, 1.065 |
| p99 long @0.95 | fifo = edf+cap | higher | 1.478, 1.359, 1.957 |
| SLO-load | fifo = prio+promote | tie | 1.000, 0.986, 1.000 |
| p99 short @0.50 | fifo = prio+promote | tie | 1.000, 1.019, 1.000 |
| p99 short @0.55 | fifo = prio+promote | tie | 0.951, 0.983, 1.017 |
| p99 short @0.60 | fifo = prio+promote | tie | 1.015, 0.986, 1.015 |
| p99 short @0.65 | fifo = prio+promote | tie | 1.037, 0.952, 1.012 |
| p99 short @0.70 | fifo = prio+promote | tie | 0.990, 0.971, 1.020 |
| p99 short @0.75 | fifo = prio+promote | tie | 0.968, 0.992, 1.016 |
| p99 short @0.80 | fifo = prio+promote | tie | 0.994, 1.019, 1.000 |
| p99 short @0.85 | fifo = prio+promote | inconclusive | 1.113, 1.063, 1.045 |
| p99 short @0.90 | fifo = prio+promote | inconclusive | 1.127, 1.025, 0.974 |
| p99 short @0.95 | fifo = prio+promote | higher | 1.516, 1.373, 1.662 |
| p99 long @0.50 | fifo = prio+promote | tie | 1.000, 1.010, 1.000 |
| p99 long @0.55 | fifo = prio+promote | tie | 0.963, 0.981, 1.010 |
| p99 long @0.60 | fifo = prio+promote | tie | 1.009, 0.991, 1.018 |
| p99 long @0.65 | fifo = prio+promote | tie | 1.031, 0.985, 1.008 |
| p99 long @0.70 | fifo = prio+promote | tie | 0.980, 0.980, 1.014 |
| p99 long @0.75 | fifo = prio+promote | tie | 0.966, 0.983, 1.000 |
| p99 long @0.80 | fifo = prio+promote | tie | 1.010, 1.019, 1.000 |
| p99 long @0.85 | fifo = prio+promote | inconclusive | 1.109, 1.063, 1.041 |
| p99 long @0.90 | fifo = prio+promote | inconclusive | 1.112, 1.032, 0.984 |
| p99 long @0.95 | fifo = prio+promote | higher | 1.496, 1.368, 1.637 |
| SLO-load | fifo = prio_edf+promote | tie | 1.000, 1.000, 0.986 |
| p99 short @0.50 | fifo = prio_edf+promote | tie | 1.019, 0.981, 0.981 |
| p99 short @0.55 | fifo = prio_edf+promote | tie | 0.967, 1.017, 1.000 |
| p99 short @0.60 | fifo = prio_edf+promote | tie | 1.000, 0.986, 1.029 |
| p99 short @0.65 | fifo = prio_edf+promote | tie | 0.988, 1.012, 1.012 |
| p99 short @0.70 | fifo = prio_edf+promote | tie | 1.040, 0.971, 1.010 |
| p99 short @0.75 | fifo = prio_edf+promote | tie | 0.968, 1.008, 1.008 |
| p99 short @0.80 | fifo = prio_edf+promote | tie | 0.994, 1.012, 1.019 |
| p99 short @0.85 | fifo = prio_edf+promote | inconclusive | 1.050, 1.031, 1.080 |
| p99 short @0.90 | fifo = prio_edf+promote | inconclusive | 1.110, 0.992, 0.862 |
| p99 short @0.95 | fifo = prio_edf+promote | higher | 1.627, 1.133, 1.894 |
| p99 long @0.50 | fifo = prio_edf+promote | tie | 0.990, 0.990, 0.990 |
| p99 long @0.55 | fifo = prio_edf+promote | tie | 0.972, 1.000, 0.990 |
| p99 long @0.60 | fifo = prio_edf+promote | tie | 1.000, 0.983, 1.026 |
| p99 long @0.65 | fifo = prio_edf+promote | tie | 0.984, 1.023, 1.016 |
| p99 long @0.70 | fifo = prio_edf+promote | tie | 1.027, 0.973, 1.000 |
| p99 long @0.75 | fifo = prio_edf+promote | tie | 0.977, 1.000, 0.983 |
| p99 long @0.80 | fifo = prio_edf+promote | tie | 1.015, 1.010, 1.005 |
| p99 long @0.85 | fifo = prio_edf+promote | inconclusive | 1.041, 1.019, 1.078 |
| p99 long @0.90 | fifo = prio_edf+promote | inconclusive | 1.102, 0.988, 0.872 |
| p99 long @0.95 | fifo = prio_edf+promote | higher | 1.586, 1.128, 1.853 |
| SLO-load | prio = prio_edf | tie | 1.000, 1.000, 1.000 |
| p99 short @0.50 | prio = prio_edf | tie | 0.981, 1.000, 1.000 |
| p99 short @0.55 | prio = prio_edf | tie | 1.000, 1.000, 0.983 |
| p99 short @0.60 | prio = prio_edf | tie | 1.030, 1.015, 0.971 |
| p99 short @0.65 | prio = prio_edf | tie | 0.988, 0.963, 0.988 |
| p99 short @0.70 | prio = prio_edf | inconclusive | 1.061, 0.990, 0.990 |
| p99 short @0.75 | prio = prio_edf | tie | 1.000, 0.992, 1.000 |
| p99 short @0.80 | prio = prio_edf | tie | 1.013, 1.006, 1.012 |
| p99 short @0.85 | prio = prio_edf | tie | 1.000, 1.004, 0.983 |
| p99 short @0.90 | prio = prio_edf | tie | 1.048, 1.043, 0.971 |
| p99 short @0.95 | prio = prio_edf | inconclusive | 0.809, 0.476, 1.168 |
| p99 long @0.50 | prio = prio_edf | tie | 1.000, 0.990, 1.000 |
| p99 long @0.55 | prio = prio_edf | tie | 1.010, 1.000, 0.991 |
| p99 long @0.60 | prio = prio_edf | tie | 1.009, 1.018, 0.991 |
| p99 long @0.65 | prio = prio_edf | tie | 0.977, 0.977, 0.984 |
| p99 long @0.70 | prio = prio_edf | tie | 1.041, 0.993, 0.974 |
| p99 long @0.75 | prio = prio_edf | tie | 1.024, 0.972, 1.017 |
| p99 long @0.80 | prio = prio_edf | tie | 1.000, 1.000, 1.023 |
| p99 long @0.85 | prio = prio_edf | tie | 1.011, 1.007, 1.000 |
| p99 long @0.90 | prio = prio_edf | tie | 1.033, 1.040, 0.979 |
| p99 long @0.95 | prio = prio_edf | inconclusive | 0.825, 0.486, 1.169 |
| SLO-load | prio = edf | tie | 1.000, 0.986, 0.986 |
| p99 short @0.50 | prio = edf | tie | 0.962, 1.000, 1.019 |
| p99 short @0.55 | prio = edf | tie | 1.000, 1.017, 1.000 |
| p99 short @0.60 | prio = edf | tie | 1.030, 1.000, 0.957 |
| p99 short @0.65 | prio = edf | tie | 1.012, 1.012, 1.000 |
| p99 short @0.70 | prio = edf | tie | 0.980, 0.970, 0.971 |
| p99 short @0.75 | prio = edf | tie | 1.016, 1.008, 0.984 |
| p99 short @0.80 | prio = edf | tie | 1.025, 0.975, 0.976 |
| p99 short @0.85 | prio = edf | tie | 1.040, 0.987, 0.962 |
| p99 short @0.90 | prio = edf | tie | 1.043, 1.048, 0.997 |
| p99 short @0.95 | prio = edf | inconclusive | 0.926, 0.650, 1.129 |
| p99 long @0.50 | prio = edf | tie | 0.980, 0.990, 1.020 |
| p99 long @0.55 | prio = edf | tie | 1.010, 1.010, 1.000 |
| p99 long @0.60 | prio = edf | tie | 1.000, 1.000, 0.974 |
| p99 long @0.65 | prio = edf | tie | 1.008, 0.992, 1.008 |
| p99 long @0.70 | prio = edf | tie | 0.973, 0.993, 0.961 |
| p99 long @0.75 | prio = edf | tie | 1.036, 0.994, 1.006 |
| p99 long @0.80 | prio = edf | tie | 1.014, 0.981, 0.972 |
| p99 long @0.85 | prio = edf | tie | 1.048, 0.985, 0.975 |
| p99 long @0.90 | prio = edf | tie | 1.045, 1.031, 1.000 |
| p99 long @0.95 | prio = edf | inconclusive | 0.947, 0.664, 1.124 |
| SLO-load | prio = prio+cap | tie | 1.000, 1.000, 0.986 |
| p99 short @0.50 | prio = prio+cap | tie | 0.981, 1.019, 1.000 |
| p99 short @0.55 | prio = prio+cap | tie | 1.000, 1.000, 0.983 |
| p99 short @0.60 | prio = prio+cap | tie | 1.000, 1.015, 0.957 |
| p99 short @0.65 | prio = prio+cap | tie | 1.025, 1.000, 0.988 |
| p99 short @0.70 | prio = prio+cap | tie | 0.990, 0.970, 0.980 |
| p99 short @0.75 | prio = prio+cap | tie | 1.032, 0.968, 0.969 |
| p99 short @0.80 | prio = prio+cap | tie | 1.000, 0.994, 1.030 |
| p99 short @0.85 | prio = prio+cap | inconclusive | 1.004, 1.009, 0.932 |
| p99 short @0.90 | prio = prio+cap | tie | 0.966, 0.976, 1.026 |
| p99 short @0.95 | prio = prio+cap | inconclusive | 0.875, 0.464, 1.708 |
| p99 long @0.50 | prio = prio+cap | tie | 1.000, 1.010, 1.000 |
| p99 long @0.55 | prio = prio+cap | tie | 1.010, 1.000, 0.991 |
| p99 long @0.60 | prio = prio+cap | tie | 0.991, 1.000, 0.974 |
| p99 long @0.65 | prio = prio+cap | tie | 1.031, 0.977, 0.992 |
| p99 long @0.70 | prio = prio+cap | tie | 0.986, 1.007, 0.967 |
| p99 long @0.75 | prio = prio+cap | inconclusive | 1.059, 0.966, 1.000 |
| p99 long @0.80 | prio = prio+cap | tie | 0.995, 0.995, 1.019 |
| p99 long @0.85 | prio = prio+cap | inconclusive | 1.004, 1.011, 0.946 |
| p99 long @0.90 | prio = prio+cap | tie | 0.972, 0.974, 1.023 |
| p99 long @0.95 | prio = prio+cap | inconclusive | 0.885, 0.474, 1.698 |
| SLO-load | prio = prio_edf+cap | tie | 1.000, 1.000, 1.000 |
| p99 short @0.50 | prio = prio_edf+cap | tie | 1.000, 1.019, 1.000 |
| p99 short @0.55 | prio = prio_edf+cap | tie | 0.967, 1.017, 0.983 |
| p99 short @0.60 | prio = prio_edf+cap | tie | 1.030, 1.015, 0.986 |
| p99 short @0.65 | prio = prio_edf+cap | tie | 1.012, 1.012, 1.025 |
| p99 short @0.70 | prio = prio_edf+cap | inconclusive | 1.051, 0.990, 0.980 |
| p99 short @0.75 | prio = prio_edf+cap | tie | 1.000, 1.008, 0.984 |
| p99 short @0.80 | prio = prio_edf+cap | inconclusive | 1.069, 1.031, 1.024 |
| p99 short @0.85 | prio = prio_edf+cap | inconclusive | 1.000, 1.112, 0.987 |
| p99 short @0.90 | prio = prio_edf+cap | inconclusive | 1.080, 1.082, 0.997 |
| p99 short @0.95 | prio = prio_edf+cap | inconclusive | 1.048, 0.486, 1.329 |
| p99 long @0.50 | prio = prio_edf+cap | tie | 0.990, 1.010, 1.000 |
| p99 long @0.55 | prio = prio_edf+cap | tie | 1.000, 1.000, 0.981 |
| p99 long @0.60 | prio = prio_edf+cap | tie | 1.018, 1.027, 1.000 |
| p99 long @0.65 | prio = prio_edf+cap | tie | 1.016, 0.992, 1.023 |
| p99 long @0.70 | prio = prio_edf+cap | tie | 1.021, 1.020, 0.974 |
| p99 long @0.75 | prio = prio_edf+cap | tie | 1.012, 1.006, 1.011 |
| p99 long @0.80 | prio = prio_edf+cap | tie | 1.043, 1.019, 1.019 |
| p99 long @0.85 | prio = prio_edf+cap | inconclusive | 1.004, 1.108, 0.993 |
| p99 long @0.90 | prio = prio_edf+cap | inconclusive | 1.068, 1.066, 1.000 |
| p99 long @0.95 | prio = prio_edf+cap | inconclusive | 1.051, 0.498, 1.328 |
| SLO-load | prio = edf+cap | tie | 1.000, 0.986, 0.986 |
| p99 short @0.50 | prio = edf+cap | tie | 0.981, 1.019, 1.000 |
| p99 short @0.55 | prio = edf+cap | tie | 1.000, 1.017, 0.983 |
| p99 short @0.60 | prio = edf+cap | tie | 1.045, 1.030, 0.986 |
| p99 short @0.65 | prio = edf+cap | tie | 1.012, 1.025, 0.988 |
| p99 short @0.70 | prio = edf+cap | tie | 1.020, 0.970, 0.990 |
| p99 short @0.75 | prio = edf+cap | tie | 1.032, 1.008, 1.016 |
| p99 short @0.80 | prio = edf+cap | tie | 1.044, 1.043, 0.976 |
| p99 short @0.85 | prio = edf+cap | tie | 1.045, 1.018, 0.996 |
| p99 short @0.90 | prio = edf+cap | higher | 1.094, 1.082, 1.068 |
| p99 short @0.95 | prio = edf+cap | inconclusive | 1.078, 0.594, 1.456 |
| p99 long @0.50 | prio = edf+cap | tie | 0.990, 1.010, 1.010 |
| p99 long @0.55 | prio = edf+cap | tie | 1.010, 1.010, 1.000 |
| p99 long @0.60 | prio = edf+cap | tie | 1.026, 1.027, 0.991 |
| p99 long @0.65 | prio = edf+cap | tie | 1.016, 1.008, 0.992 |
| p99 long @0.70 | prio = edf+cap | tie | 1.007, 0.986, 0.967 |
| p99 long @0.75 | prio = edf+cap | inconclusive | 1.053, 0.994, 1.028 |
| p99 long @0.80 | prio = edf+cap | tie | 1.038, 1.038, 0.981 |
| p99 long @0.85 | prio = edf+cap | tie | 1.037, 1.011, 0.996 |
| p99 long @0.90 | prio = edf+cap | higher | 1.076, 1.064, 1.070 |
| p99 long @0.95 | prio = edf+cap | inconclusive | 1.079, 0.597, 1.452 |
| SLO-load | prio = prio+promote | tie | 1.000, 0.986, 1.000 |
| p99 short @0.50 | prio = prio+promote | tie | 0.981, 1.038, 1.000 |
| p99 short @0.55 | prio = prio+promote | tie | 0.967, 0.983, 1.000 |
| p99 short @0.60 | prio = prio+promote | tie | 1.030, 1.015, 0.986 |
| p99 short @0.65 | prio = prio+promote | tie | 1.037, 0.988, 1.000 |
| p99 short @0.70 | prio = prio+promote | tie | 1.000, 0.980, 0.980 |
| p99 short @0.75 | prio = prio+promote | tie | 0.984, 1.008, 0.977 |
| p99 short @0.80 | prio = prio+promote | tie | 1.006, 1.012, 0.988 |
| p99 short @0.85 | prio = prio+promote | inconclusive | 1.103, 1.058, 1.000 |
| p99 short @0.90 | prio = prio+promote | inconclusive | 1.140, 0.992, 0.979 |
| p99 short @0.95 | prio = prio+promote | inconclusive | 1.090, 0.589, 1.218 |
| p99 long @0.50 | prio = prio+promote | tie | 1.000, 1.020, 1.000 |
| p99 long @0.55 | prio = prio+promote | tie | 0.990, 0.990, 1.000 |
| p99 long @0.60 | prio = prio+promote | tie | 1.009, 1.018, 1.000 |
| p99 long @0.65 | prio = prio+promote | tie | 1.023, 0.992, 0.992 |
| p99 long @0.70 | prio = prio+promote | tie | 0.986, 0.993, 0.974 |
| p99 long @0.75 | prio = prio+promote | tie | 1.000, 0.983, 0.994 |
| p99 long @0.80 | prio = prio+promote | tie | 1.000, 1.019, 0.986 |
| p99 long @0.85 | prio = prio+promote | inconclusive | 1.100, 1.063, 1.011 |
| p99 long @0.90 | prio = prio+promote | inconclusive | 1.129, 0.993, 0.988 |
| p99 long @0.95 | prio = prio+promote | inconclusive | 1.091, 0.602, 1.214 |
| SLO-load | prio = prio_edf+promote | tie | 1.000, 1.000, 0.986 |
| p99 short @0.50 | prio = prio_edf+promote | tie | 1.000, 1.000, 0.981 |
| p99 short @0.55 | prio = prio_edf+promote | tie | 0.983, 1.017, 0.983 |
| p99 short @0.60 | prio = prio_edf+promote | tie | 1.015, 1.015, 1.000 |
| p99 short @0.65 | prio = prio_edf+promote | tie | 0.988, 1.049, 1.000 |
| p99 short @0.70 | prio = prio_edf+promote | inconclusive | 1.051, 0.980, 0.971 |
| p99 short @0.75 | prio = prio_edf+promote | tie | 0.984, 1.024, 0.969 |
| p99 short @0.80 | prio = prio_edf+promote | tie | 1.006, 1.006, 1.006 |
| p99 short @0.85 | prio = prio_edf+promote | tie | 1.040, 1.027, 1.034 |
| p99 short @0.90 | prio = prio_edf+promote | inconclusive | 1.123, 0.960, 0.867 |
| p99 short @0.95 | prio = prio_edf+promote | inconclusive | 1.170, 0.486, 1.388 |
| p99 long @0.50 | prio = prio_edf+promote | tie | 0.990, 1.000, 0.990 |
| p99 long @0.55 | prio = prio_edf+promote | tie | 1.000, 1.010, 0.981 |
| p99 long @0.60 | prio = prio_edf+promote | tie | 1.000, 1.009, 1.009 |
| p99 long @0.65 | prio = prio_edf+promote | tie | 0.977, 1.031, 1.000 |
| p99 long @0.70 | prio = prio_edf+promote | tie | 1.034, 0.986, 0.961 |
| p99 long @0.75 | prio = prio_edf+promote | tie | 1.012, 1.000, 0.977 |
| p99 long @0.80 | prio = prio_edf+promote | tie | 1.005, 1.010, 0.991 |
| p99 long @0.85 | prio = prio_edf+promote | tie | 1.033, 1.019, 1.047 |
| p99 long @0.90 | prio = prio_edf+promote | inconclusive | 1.119, 0.950, 0.876 |
| p99 long @0.95 | prio = prio_edf+promote | inconclusive | 1.157, 0.496, 1.375 |
| SLO-load | prio_edf = edf | tie | 1.000, 0.986, 0.986 |
| p99 short @0.50 | prio_edf = edf | tie | 0.981, 1.000, 1.019 |
| p99 short @0.55 | prio_edf = edf | tie | 1.000, 1.017, 1.017 |
| p99 short @0.60 | prio_edf = edf | tie | 1.000, 0.985, 0.985 |
| p99 short @0.65 | prio_edf = edf | inconclusive | 1.025, 1.051, 1.012 |
| p99 short @0.70 | prio_edf = edf | inconclusive | 0.923, 0.980, 0.980 |
| p99 short @0.75 | prio_edf = edf | tie | 1.016, 1.016, 0.984 |
| p99 short @0.80 | prio_edf = edf | tie | 1.012, 0.970, 0.964 |
| p99 short @0.85 | prio_edf = edf | tie | 1.040, 0.982, 0.978 |
| p99 short @0.90 | prio_edf = edf | tie | 0.995, 1.005, 1.027 |
| p99 short @0.95 | prio_edf = edf | inconclusive | 1.144, 1.366, 0.967 |
| p99 long @0.50 | prio_edf = edf | tie | 0.980, 1.000, 1.020 |
| p99 long @0.55 | prio_edf = edf | tie | 1.000, 1.010, 1.010 |
| p99 long @0.60 | prio_edf = edf | tie | 0.991, 0.983, 0.983 |
| p99 long @0.65 | prio_edf = edf | tie | 1.032, 1.016, 1.024 |
| p99 long @0.70 | prio_edf = edf | inconclusive | 0.934, 1.000, 0.986 |
| p99 long @0.75 | prio_edf = edf | tie | 1.012, 1.023, 0.989 |
| p99 long @0.80 | prio_edf = edf | inconclusive | 1.014, 0.981, 0.950 |
| p99 long @0.85 | prio_edf = edf | tie | 1.037, 0.978, 0.975 |
| p99 long @0.90 | prio_edf = edf | tie | 1.012, 0.991, 1.021 |
| p99 long @0.95 | prio_edf = edf | inconclusive | 1.148, 1.367, 0.962 |
| SLO-load | prio_edf = prio+cap | tie | 1.000, 1.000, 0.986 |
| p99 short @0.50 | prio_edf = prio+cap | tie | 1.000, 1.019, 1.000 |
| p99 short @0.55 | prio_edf = prio+cap | tie | 1.000, 1.000, 1.000 |
| p99 short @0.60 | prio_edf = prio+cap | tie | 0.971, 1.000, 0.985 |
| p99 short @0.65 | prio_edf = prio+cap | tie | 1.038, 1.038, 1.000 |
| p99 short @0.70 | prio_edf = prio+cap | inconclusive | 0.933, 0.980, 0.990 |
| p99 short @0.75 | prio_edf = prio+cap | tie | 1.032, 0.976, 0.969 |
| p99 short @0.80 | prio_edf = prio+cap | tie | 0.988, 0.988, 1.018 |
| p99 short @0.85 | prio_edf = prio+cap | inconclusive | 1.004, 1.004, 0.948 |
| p99 short @0.90 | prio_edf = prio+cap | inconclusive | 0.921, 0.936, 1.056 |
| p99 short @0.95 | prio_edf = prio+cap | inconclusive | 1.081, 0.975, 1.462 |
| p99 long @0.50 | prio_edf = prio+cap | tie | 1.000, 1.021, 1.000 |
| p99 long @0.55 | prio_edf = prio+cap | tie | 1.000, 1.000, 1.000 |
| p99 long @0.60 | prio_edf = prio+cap | tie | 0.983, 0.983, 0.983 |
| p99 long @0.65 | prio_edf = prio+cap | inconclusive | 1.056, 1.000, 1.008 |
| p99 long @0.70 | prio_edf = prio+cap | inconclusive | 0.947, 1.014, 0.993 |
| p99 long @0.75 | prio_edf = prio+cap | tie | 1.035, 0.994, 0.983 |
| p99 long @0.80 | prio_edf = prio+cap | tie | 0.995, 0.995, 0.995 |
| p99 long @0.85 | prio_edf = prio+cap | inconclusive | 0.993, 1.004, 0.946 |
| p99 long @0.90 | prio_edf = prio+cap | inconclusive | 0.941, 0.937, 1.045 |
| p99 long @0.95 | prio_edf = prio+cap | inconclusive | 1.072, 0.976, 1.453 |
| SLO-load | prio_edf = prio_edf+cap | tie | 1.000, 1.000, 1.000 |
| p99 short @0.50 | prio_edf = prio_edf+cap | tie | 1.019, 1.019, 1.000 |
| p99 short @0.55 | prio_edf = prio_edf+cap | tie | 0.967, 1.017, 1.000 |
| p99 short @0.60 | prio_edf = prio_edf+cap | tie | 1.000, 1.000, 1.015 |
| p99 short @0.65 | prio_edf = prio_edf+cap | inconclusive | 1.025, 1.051, 1.038 |
| p99 short @0.70 | prio_edf = prio_edf+cap | tie | 0.990, 1.000, 0.990 |
| p99 short @0.75 | prio_edf = prio_edf+cap | tie | 1.000, 1.016, 0.984 |
| p99 short @0.80 | prio_edf = prio_edf+cap | inconclusive | 1.056, 1.024, 1.012 |
| p99 short @0.85 | prio_edf = prio_edf+cap | inconclusive | 1.000, 1.107, 1.004 |
| p99 short @0.90 | prio_edf = prio_edf+cap | tie | 1.030, 1.038, 1.027 |
| p99 short @0.95 | prio_edf = prio_edf+cap | inconclusive | 1.295, 1.021, 1.138 |
| p99 long @0.50 | prio_edf = prio_edf+cap | tie | 0.990, 1.021, 1.000 |
| p99 long @0.55 | prio_edf = prio_edf+cap | tie | 0.991, 1.000, 0.990 |
| p99 long @0.60 | prio_edf = prio_edf+cap | tie | 1.009, 1.009, 1.009 |
| p99 long @0.65 | prio_edf = prio_edf+cap | tie | 1.040, 1.016, 1.040 |
| p99 long @0.70 | prio_edf = prio_edf+cap | tie | 0.980, 1.027, 1.000 |
| p99 long @0.75 | prio_edf = prio_edf+cap | tie | 0.988, 1.035, 0.994 |
| p99 long @0.80 | prio_edf = prio_edf+cap | tie | 1.043, 1.019, 0.995 |
| p99 long @0.85 | prio_edf = prio_edf+cap | inconclusive | 0.993, 1.100, 0.993 |
| p99 long @0.90 | prio_edf = prio_edf+cap | tie | 1.034, 1.025, 1.021 |
| p99 long @0.95 | prio_edf = prio_edf+cap | inconclusive | 1.273, 1.026, 1.136 |
| SLO-load | prio_edf = edf+cap | tie | 1.000, 0.986, 0.986 |
| p99 short @0.50 | prio_edf = edf+cap | tie | 1.000, 1.019, 1.000 |
| p99 short @0.55 | prio_edf = edf+cap | tie | 1.000, 1.017, 1.000 |
| p99 short @0.60 | prio_edf = edf+cap | tie | 1.014, 1.015, 1.015 |
| p99 short @0.65 | prio_edf = edf+cap | inconclusive | 1.025, 1.064, 1.000 |
| p99 short @0.70 | prio_edf = edf+cap | tie | 0.962, 0.980, 1.000 |
| p99 short @0.75 | prio_edf = edf+cap | tie | 1.032, 1.016, 1.016 |
| p99 short @0.80 | prio_edf = edf+cap | tie | 1.031, 1.037, 0.964 |
| p99 short @0.85 | prio_edf = edf+cap | tie | 1.045, 1.013, 1.013 |
| p99 short @0.90 | prio_edf = edf+cap | inconclusive | 1.043, 1.038, 1.099 |
| p99 short @0.95 | prio_edf = edf+cap | higher | 1.332, 1.249, 1.247 |
| p99 long @0.50 | prio_edf = edf+cap | tie | 0.990, 1.021, 1.010 |
| p99 long @0.55 | prio_edf = edf+cap | tie | 1.000, 1.010, 1.010 |
| p99 long @0.60 | prio_edf = edf+cap | tie | 1.017, 1.009, 1.000 |
| p99 long @0.65 | prio_edf = edf+cap | tie | 1.040, 1.032, 1.008 |
| p99 long @0.70 | prio_edf = edf+cap | tie | 0.967, 0.993, 0.993 |
| p99 long @0.75 | prio_edf = edf+cap | tie | 1.029, 1.023, 1.011 |
| p99 long @0.80 | prio_edf = edf+cap | tie | 1.038, 1.038, 0.959 |
| p99 long @0.85 | prio_edf = edf+cap | tie | 1.026, 1.004, 0.996 |
| p99 long @0.90 | prio_edf = edf+cap | inconclusive | 1.042, 1.023, 1.093 |
| p99 long @0.95 | prio_edf = edf+cap | higher | 1.307, 1.230, 1.242 |
| SLO-load | prio_edf = prio+promote | tie | 1.000, 0.986, 1.000 |
| p99 short @0.50 | prio_edf = prio+promote | tie | 1.000, 1.038, 1.000 |
| p99 short @0.55 | prio_edf = prio+promote | tie | 0.967, 0.983, 1.017 |
| p99 short @0.60 | prio_edf = prio+promote | tie | 1.000, 1.000, 1.015 |
| p99 short @0.65 | prio_edf = prio+promote | tie | 1.050, 1.026, 1.012 |
| p99 short @0.70 | prio_edf = prio+promote | inconclusive | 0.942, 0.990, 0.990 |
| p99 short @0.75 | prio_edf = prio+promote | tie | 0.984, 1.016, 0.977 |
| p99 short @0.80 | prio_edf = prio+promote | tie | 0.994, 1.006, 0.976 |
| p99 short @0.85 | prio_edf = prio+promote | inconclusive | 1.103, 1.053, 1.017 |
| p99 short @0.90 | prio_edf = prio+promote | inconclusive | 1.087, 0.952, 1.008 |
| p99 short @0.95 | prio_edf = prio+promote | inconclusive | 1.347, 1.238, 1.043 |
| p99 long @0.50 | prio_edf = prio+promote | tie | 1.000, 1.031, 1.000 |
| p99 long @0.55 | prio_edf = prio+promote | tie | 0.981, 0.990, 1.010 |
| p99 long @0.60 | prio_edf = prio+promote | tie | 1.000, 1.000, 1.009 |
| p99 long @0.65 | prio_edf = prio+promote | tie | 1.048, 1.016, 1.008 |
| p99 long @0.70 | prio_edf = prio+promote | inconclusive | 0.947, 1.000, 1.000 |
| p99 long @0.75 | prio_edf = prio+promote | tie | 0.977, 1.012, 0.978 |
| p99 long @0.80 | prio_edf = prio+promote | tie | 1.000, 1.019, 0.963 |
| p99 long @0.85 | prio_edf = prio+promote | inconclusive | 1.088, 1.056, 1.011 |
| p99 long @0.90 | prio_edf = prio+promote | inconclusive | 1.093, 0.955, 1.010 |
| p99 long @0.95 | prio_edf = prio+promote | inconclusive | 1.323, 1.239, 1.039 |
| SLO-load | prio_edf = prio_edf+promote | tie | 1.000, 1.000, 0.986 |
| p99 short @0.50 | prio_edf = prio_edf+promote | tie | 1.019, 1.000, 0.981 |
| p99 short @0.55 | prio_edf = prio_edf+promote | tie | 0.983, 1.017, 1.000 |
| p99 short @0.60 | prio_edf = prio_edf+promote | tie | 0.986, 1.000, 1.029 |
| p99 short @0.65 | prio_edf = prio_edf+promote | inconclusive | 1.000, 1.090, 1.012 |
| p99 short @0.70 | prio_edf = prio_edf+promote | tie | 0.990, 0.990, 0.980 |
| p99 short @0.75 | prio_edf = prio_edf+promote | tie | 0.984, 1.032, 0.969 |
| p99 short @0.80 | prio_edf = prio_edf+promote | tie | 0.994, 1.000, 0.994 |
| p99 short @0.85 | prio_edf = prio_edf+promote | inconclusive | 1.040, 1.022, 1.052 |
| p99 short @0.90 | prio_edf = prio_edf+promote | inconclusive | 1.071, 0.921, 0.892 |
| p99 short @0.95 | prio_edf = prio_edf+promote | inconclusive | 1.445, 1.021, 1.188 |
| p99 long @0.50 | prio_edf = prio_edf+promote | tie | 0.990, 1.010, 0.990 |
| p99 long @0.55 | prio_edf = prio_edf+promote | tie | 0.991, 1.010, 0.990 |
| p99 long @0.60 | prio_edf = prio_edf+promote | tie | 0.991, 0.991, 1.017 |
| p99 long @0.65 | prio_edf = prio_edf+promote | inconclusive | 1.000, 1.056, 1.016 |
| p99 long @0.70 | prio_edf = prio_edf+promote | tie | 0.993, 0.993, 0.986 |
| p99 long @0.75 | prio_edf = prio_edf+promote | tie | 0.988, 1.029, 0.961 |
| p99 long @0.80 | prio_edf = prio_edf+promote | tie | 1.005, 1.010, 0.968 |
| p99 long @0.85 | prio_edf = prio_edf+promote | tie | 1.022, 1.011, 1.047 |
| p99 long @0.90 | prio_edf = prio_edf+promote | inconclusive | 1.083, 0.914, 0.895 |
| p99 long @0.95 | prio_edf = prio_edf+promote | inconclusive | 1.402, 1.021, 1.176 |
| SLO-load | edf = prio+cap | tie | 1.000, 1.014, 1.000 |
| p99 short @0.50 | edf = prio+cap | tie | 1.020, 1.019, 0.981 |
| p99 short @0.55 | edf = prio+cap | tie | 1.000, 0.983, 0.983 |
| p99 short @0.60 | edf = prio+cap | tie | 0.971, 1.015, 1.000 |
| p99 short @0.65 | edf = prio+cap | tie | 1.012, 0.988, 0.988 |
| p99 short @0.70 | edf = prio+cap | tie | 1.010, 1.000, 1.010 |
| p99 short @0.75 | edf = prio+cap | tie | 1.016, 0.960, 0.984 |
| p99 short @0.80 | edf = prio+cap | inconclusive | 0.975, 1.019, 1.056 |
| p99 short @0.85 | edf = prio+cap | tie | 0.966, 1.023, 0.969 |
| p99 short @0.90 | edf = prio+cap | inconclusive | 0.926, 0.931, 1.029 |
| p99 short @0.95 | edf = prio+cap | inconclusive | 0.945, 0.714, 1.513 |
| p99 long @0.50 | edf = prio+cap | tie | 1.021, 1.021, 0.980 |
| p99 long @0.55 | edf = prio+cap | tie | 1.000, 0.991, 0.991 |
| p99 long @0.60 | edf = prio+cap | tie | 0.991, 1.000, 1.000 |
| p99 long @0.65 | edf = prio+cap | tie | 1.023, 0.984, 0.984 |
| p99 long @0.70 | edf = prio+cap | tie | 1.014, 1.014, 1.007 |
| p99 long @0.75 | edf = prio+cap | tie | 1.023, 0.971, 0.994 |
| p99 long @0.80 | edf = prio+cap | tie | 0.981, 1.015, 1.048 |
| p99 long @0.85 | edf = prio+cap | tie | 0.957, 1.027, 0.970 |
| p99 long @0.90 | edf = prio+cap | inconclusive | 0.930, 0.945, 1.023 |
| p99 long @0.95 | edf = prio+cap | inconclusive | 0.934, 0.714, 1.511 |
| SLO-load | edf = prio_edf+cap | tie | 1.000, 1.014, 1.014 |
| p99 short @0.50 | edf = prio_edf+cap | tie | 1.039, 1.019, 0.981 |
| p99 short @0.55 | edf = prio_edf+cap | tie | 0.967, 1.000, 0.983 |
| p99 short @0.60 | edf = prio_edf+cap | tie | 1.000, 1.015, 1.030 |
| p99 short @0.65 | edf = prio_edf+cap | tie | 1.000, 1.000, 1.025 |
| p99 short @0.70 | edf = prio_edf+cap | inconclusive | 1.073, 1.020, 1.010 |
| p99 short @0.75 | edf = prio_edf+cap | tie | 0.984, 1.000, 1.000 |
| p99 short @0.80 | edf = prio_edf+cap | inconclusive | 1.043, 1.057, 1.050 |
| p99 short @0.85 | edf = prio_edf+cap | inconclusive | 0.961, 1.127, 1.027 |
| p99 short @0.90 | edf = prio_edf+cap | tie | 1.036, 1.033, 1.000 |
| p99 short @0.95 | edf = prio_edf+cap | inconclusive | 1.131, 0.748, 1.177 |
| p99 long @0.50 | edf = prio_edf+cap | tie | 1.010, 1.021, 0.980 |
| p99 long @0.55 | edf = prio_edf+cap | tie | 0.991, 0.991, 0.981 |
| p99 long @0.60 | edf = prio_edf+cap | tie | 1.018, 1.027, 1.027 |
| p99 long @0.65 | edf = prio_edf+cap | tie | 1.008, 1.000, 1.016 |
| p99 long @0.70 | edf = prio_edf+cap | tie | 1.049, 1.027, 1.014 |
| p99 long @0.75 | edf = prio_edf+cap | tie | 0.977, 1.011, 1.006 |
| p99 long @0.80 | edf = prio_edf+cap | tie | 1.028, 1.039, 1.048 |
| p99 long @0.85 | edf = prio_edf+cap | inconclusive | 0.957, 1.125, 1.018 |
| p99 long @0.90 | edf = prio_edf+cap | tie | 1.022, 1.034, 1.000 |
| p99 long @0.95 | edf = prio_edf+cap | inconclusive | 1.109, 0.751, 1.181 |
| SLO-load | edf = edf+cap | tie | 1.000, 1.000, 1.000 |
| p99 short @0.50 | edf = edf+cap | tie | 1.020, 1.019, 0.981 |
| p99 short @0.55 | edf = edf+cap | tie | 1.000, 1.000, 0.983 |
| p99 short @0.60 | edf = edf+cap | tie | 1.014, 1.030, 1.030 |
| p99 short @0.65 | edf = edf+cap | tie | 1.000, 1.012, 0.988 |
| p99 short @0.70 | edf = edf+cap | tie | 1.042, 1.000, 1.020 |
| p99 short @0.75 | edf = edf+cap | tie | 1.016, 1.000, 1.031 |
| p99 short @0.80 | edf = edf+cap | inconclusive | 1.018, 1.069, 1.000 |
| p99 short @0.85 | edf = edf+cap | tie | 1.004, 1.032, 1.036 |
| p99 short @0.90 | edf = edf+cap | inconclusive | 1.049, 1.033, 1.071 |
| p99 short @0.95 | edf = edf+cap | inconclusive | 1.164, 0.915, 1.290 |
| p99 long @0.50 | edf = edf+cap | tie | 1.010, 1.021, 0.990 |
| p99 long @0.55 | edf = edf+cap | tie | 1.000, 1.000, 1.000 |
| p99 long @0.60 | edf = edf+cap | tie | 1.026, 1.027, 1.018 |
| p99 long @0.65 | edf = edf+cap | tie | 1.008, 1.016, 0.984 |
| p99 long @0.70 | edf = edf+cap | tie | 1.035, 0.993, 1.007 |
| p99 long @0.75 | edf = edf+cap | tie | 1.017, 1.000, 1.023 |
| p99 long @0.80 | edf = edf+cap | inconclusive | 1.024, 1.058, 1.010 |
| p99 long @0.85 | edf = edf+cap | tie | 0.989, 1.027, 1.022 |
| p99 long @0.90 | edf = edf+cap | inconclusive | 1.029, 1.032, 1.070 |
| p99 long @0.95 | edf = edf+cap | inconclusive | 1.139, 0.900, 1.292 |
| SLO-load | edf = prio+promote | tie | 1.000, 1.000, 1.014 |
| p99 short @0.50 | edf = prio+promote | tie | 1.020, 1.038, 0.981 |
| p99 short @0.55 | edf = prio+promote | tie | 0.967, 0.967, 1.000 |
| p99 short @0.60 | edf = prio+promote | tie | 1.000, 1.015, 1.030 |
| p99 short @0.65 | edf = prio+promote | tie | 1.024, 0.976, 1.000 |
| p99 short @0.70 | edf = prio+promote | tie | 1.021, 1.010, 1.010 |
| p99 short @0.75 | edf = prio+promote | tie | 0.968, 1.000, 0.992 |
| p99 short @0.80 | edf = prio+promote | tie | 0.982, 1.038, 1.012 |
| p99 short @0.85 | edf = prio+promote | inconclusive | 1.060, 1.072, 1.040 |
| p99 short @0.90 | edf = prio+promote | inconclusive | 1.093, 0.947, 0.982 |
| p99 short @0.95 | edf = prio+promote | inconclusive | 1.177, 0.906, 1.079 |
| p99 long @0.50 | edf = prio+promote | tie | 1.021, 1.031, 0.980 |
| p99 long @0.55 | edf = prio+promote | tie | 0.981, 0.981, 1.000 |
| p99 long @0.60 | edf = prio+promote | tie | 1.009, 1.018, 1.027 |
| p99 long @0.65 | edf = prio+promote | tie | 1.016, 1.000, 0.984 |
| p99 long @0.70 | edf = prio+promote | tie | 1.014, 1.000, 1.014 |
| p99 long @0.75 | edf = prio+promote | tie | 0.966, 0.989, 0.989 |
| p99 long @0.80 | edf = prio+promote | tie | 0.986, 1.039, 1.014 |
| p99 long @0.85 | edf = prio+promote | inconclusive | 1.050, 1.080, 1.037 |
| p99 long @0.90 | edf = prio+promote | inconclusive | 1.080, 0.963, 0.988 |
| p99 long @0.95 | edf = prio+promote | inconclusive | 1.152, 0.906, 1.080 |
| SLO-load | edf = prio_edf+promote | tie | 1.000, 1.014, 1.000 |
| p99 short @0.50 | edf = prio_edf+promote | tie | 1.039, 1.000, 0.962 |
| p99 short @0.55 | edf = prio_edf+promote | tie | 0.983, 1.000, 0.983 |
| p99 short @0.60 | edf = prio_edf+promote | tie | 0.986, 1.015, 1.045 |
| p99 short @0.65 | edf = prio_edf+promote | tie | 0.976, 1.037, 1.000 |
| p99 short @0.70 | edf = prio_edf+promote | inconclusive | 1.073, 1.010, 1.000 |
| p99 short @0.75 | edf = prio_edf+promote | tie | 0.968, 1.016, 0.984 |
| p99 short @0.80 | edf = prio_edf+promote | tie | 0.982, 1.031, 1.031 |
| p99 short @0.85 | edf = prio_edf+promote | inconclusive | 1.000, 1.041, 1.076 |
| p99 short @0.90 | edf = prio_edf+promote | inconclusive | 1.077, 0.916, 0.869 |
| p99 short @0.95 | edf = prio_edf+promote | inconclusive | 1.263, 0.748, 1.229 |
| p99 long @0.50 | edf = prio_edf+promote | tie | 1.010, 1.010, 0.970 |
| p99 long @0.55 | edf = prio_edf+promote | tie | 0.991, 1.000, 0.981 |
| p99 long @0.60 | edf = prio_edf+promote | tie | 1.000, 1.009, 1.035 |
| p99 long @0.65 | edf = prio_edf+promote | tie | 0.969, 1.039, 0.992 |
| p99 long @0.70 | edf = prio_edf+promote | inconclusive | 1.063, 0.993, 1.000 |
| p99 long @0.75 | edf = prio_edf+promote | tie | 0.977, 1.006, 0.972 |
| p99 long @0.80 | edf = prio_edf+promote | tie | 0.991, 1.029, 1.019 |
| p99 long @0.85 | edf = prio_edf+promote | inconclusive | 0.986, 1.034, 1.074 |
| p99 long @0.90 | edf = prio_edf+promote | inconclusive | 1.070, 0.922, 0.876 |
| p99 long @0.95 | edf = prio_edf+promote | inconclusive | 1.222, 0.747, 1.223 |
| SLO-load | prio+cap = prio_edf+cap | tie | 1.000, 1.000, 1.014 |
| p99 short @0.50 | prio+cap = prio_edf+cap | tie | 1.019, 1.000, 1.000 |
| p99 short @0.55 | prio+cap = prio_edf+cap | tie | 0.967, 1.017, 1.000 |
| p99 short @0.60 | prio+cap = prio_edf+cap | tie | 1.030, 1.000, 1.030 |
| p99 short @0.65 | prio+cap = prio_edf+cap | tie | 0.988, 1.012, 1.038 |
| p99 short @0.70 | prio+cap = prio_edf+cap | inconclusive | 1.062, 1.020, 1.000 |
| p99 short @0.75 | prio+cap = prio_edf+cap | tie | 0.969, 1.041, 1.016 |
| p99 short @0.80 | prio+cap = prio_edf+cap | inconclusive | 1.069, 1.037, 0.994 |
| p99 short @0.85 | prio+cap = prio_edf+cap | inconclusive | 0.996, 1.102, 1.060 |
| p99 short @0.90 | prio+cap = prio_edf+cap | inconclusive | 1.118, 1.109, 0.972 |
| p99 short @0.95 | prio+cap = prio_edf+cap | inconclusive | 1.198, 1.047, 0.778 |
| p99 long @0.50 | prio+cap = prio_edf+cap | tie | 0.990, 1.000, 1.000 |
| p99 long @0.55 | prio+cap = prio_edf+cap | tie | 0.991, 1.000, 0.990 |
| p99 long @0.60 | prio+cap = prio_edf+cap | tie | 1.027, 1.027, 1.027 |
| p99 long @0.65 | prio+cap = prio_edf+cap | tie | 0.985, 1.016, 1.031 |
| p99 long @0.70 | prio+cap = prio_edf+cap | tie | 1.035, 1.014, 1.007 |
| p99 long @0.75 | prio+cap = prio_edf+cap | tie | 0.955, 1.041, 1.011 |
| p99 long @0.80 | prio+cap = prio_edf+cap | tie | 1.048, 1.024, 1.000 |
| p99 long @0.85 | prio+cap = prio_edf+cap | inconclusive | 1.000, 1.096, 1.049 |
| p99 long @0.90 | prio+cap = prio_edf+cap | inconclusive | 1.099, 1.094, 0.977 |
| p99 long @0.95 | prio+cap = prio_edf+cap | inconclusive | 1.188, 1.051, 0.782 |
| SLO-load | prio+cap = edf+cap | tie | 1.000, 0.986, 1.000 |
| p99 short @0.50 | prio+cap = edf+cap | tie | 1.000, 1.000, 1.000 |
| p99 short @0.55 | prio+cap = edf+cap | tie | 1.000, 1.017, 1.000 |
| p99 short @0.60 | prio+cap = edf+cap | tie | 1.045, 1.015, 1.030 |
| p99 short @0.65 | prio+cap = edf+cap | tie | 0.988, 1.025, 1.000 |
| p99 short @0.70 | prio+cap = edf+cap | tie | 1.031, 1.000, 1.010 |
| p99 short @0.75 | prio+cap = edf+cap | tie | 1.000, 1.041, 1.048 |
| p99 short @0.80 | prio+cap = edf+cap | inconclusive | 1.044, 1.049, 0.947 |
| p99 short @0.85 | prio+cap = edf+cap | inconclusive | 1.040, 1.009, 1.069 |
| p99 short @0.90 | prio+cap = edf+cap | inconclusive | 1.133, 1.109, 1.041 |
| p99 short @0.95 | prio+cap = edf+cap | inconclusive | 1.232, 1.281, 0.853 |
| p99 long @0.50 | prio+cap = edf+cap | tie | 0.990, 1.000, 1.010 |
| p99 long @0.55 | prio+cap = edf+cap | tie | 1.000, 1.010, 1.010 |
| p99 long @0.60 | prio+cap = edf+cap | tie | 1.035, 1.027, 1.018 |
| p99 long @0.65 | prio+cap = edf+cap | tie | 0.985, 1.032, 1.000 |
| p99 long @0.70 | prio+cap = edf+cap | tie | 1.021, 0.980, 1.000 |
| p99 long @0.75 | prio+cap = edf+cap | tie | 0.994, 1.029, 1.028 |
| p99 long @0.80 | prio+cap = edf+cap | tie | 1.043, 1.043, 0.963 |
| p99 long @0.85 | prio+cap = edf+cap | inconclusive | 1.033, 1.000, 1.053 |
| p99 long @0.90 | prio+cap = edf+cap | inconclusive | 1.106, 1.092, 1.046 |
| p99 long @0.95 | prio+cap = edf+cap | inconclusive | 1.219, 1.260, 0.855 |
| SLO-load | prio+cap = prio+promote | tie | 1.000, 0.986, 1.014 |
| p99 short @0.50 | prio+cap = prio+promote | tie | 1.000, 1.019, 1.000 |
| p99 short @0.55 | prio+cap = prio+promote | tie | 0.967, 0.983, 1.017 |
| p99 short @0.60 | prio+cap = prio+promote | tie | 1.030, 1.000, 1.030 |
| p99 short @0.65 | prio+cap = prio+promote | tie | 1.012, 0.988, 1.012 |
| p99 short @0.70 | prio+cap = prio+promote | tie | 1.010, 1.010, 1.000 |
| p99 short @0.75 | prio+cap = prio+promote | tie | 0.953, 1.041, 1.008 |
| p99 short @0.80 | prio+cap = prio+promote | tie | 1.006, 1.019, 0.959 |
| p99 short @0.85 | prio+cap = prio+promote | inconclusive | 1.098, 1.049, 1.073 |
| p99 short @0.90 | prio+cap = prio+promote | inconclusive | 1.180, 1.016, 0.954 |
| p99 short @0.95 | prio+cap = prio+promote | inconclusive | 1.246, 1.269, 0.713 |
| p99 long @0.50 | prio+cap = prio+promote | tie | 1.000, 1.010, 1.000 |
| p99 long @0.55 | prio+cap = prio+promote | tie | 0.981, 0.990, 1.010 |
| p99 long @0.60 | prio+cap = prio+promote | tie | 1.018, 1.018, 1.027 |
| p99 long @0.65 | prio+cap = prio+promote | tie | 0.992, 1.016, 1.000 |
| p99 long @0.70 | prio+cap = prio+promote | tie | 1.000, 0.986, 1.007 |
| p99 long @0.75 | prio+cap = prio+promote | inconclusive | 0.944, 1.018, 0.994 |
| p99 long @0.80 | prio+cap = prio+promote | tie | 1.005, 1.024, 0.968 |
| p99 long @0.85 | prio+cap = prio+promote | higher | 1.096, 1.052, 1.068 |
| p99 long @0.90 | prio+cap = prio+promote | inconclusive | 1.161, 1.019, 0.966 |
| p99 long @0.95 | prio+cap = prio+promote | inconclusive | 1.234, 1.269, 0.715 |
| SLO-load | prio+cap = prio_edf+promote | tie | 1.000, 1.000, 1.000 |
| p99 short @0.50 | prio+cap = prio_edf+promote | tie | 1.019, 0.981, 0.981 |
| p99 short @0.55 | prio+cap = prio_edf+promote | tie | 0.983, 1.017, 1.000 |
| p99 short @0.60 | prio+cap = prio_edf+promote | tie | 1.015, 1.000, 1.045 |
| p99 short @0.65 | prio+cap = prio_edf+promote | tie | 0.964, 1.049, 1.012 |
| p99 short @0.70 | prio+cap = prio_edf+promote | inconclusive | 1.062, 1.010, 0.990 |
| p99 short @0.75 | prio+cap = prio_edf+promote | inconclusive | 0.953, 1.058, 1.000 |
| p99 short @0.80 | prio+cap = prio_edf+promote | tie | 1.006, 1.012, 0.976 |
| p99 short @0.85 | prio+cap = prio_edf+promote | inconclusive | 1.036, 1.018, 1.110 |
| p99 short @0.90 | prio+cap = prio_edf+promote | inconclusive | 1.162, 0.984, 0.845 |
| p99 short @0.95 | prio+cap = prio_edf+promote | inconclusive | 1.337, 1.047, 0.813 |
| p99 long @0.50 | prio+cap = prio_edf+promote | tie | 0.990, 0.990, 0.990 |
| p99 long @0.55 | prio+cap = prio_edf+promote | tie | 0.991, 1.010, 0.990 |
| p99 long @0.60 | prio+cap = prio_edf+promote | tie | 1.009, 1.009, 1.035 |
| p99 long @0.65 | prio+cap = prio_edf+promote | inconclusive | 0.947, 1.056, 1.008 |
| p99 long @0.70 | prio+cap = prio_edf+promote | tie | 1.049, 0.980, 0.993 |
| p99 long @0.75 | prio+cap = prio_edf+promote | tie | 0.955, 1.035, 0.977 |
| p99 long @0.80 | prio+cap = prio_edf+promote | tie | 1.010, 1.014, 0.972 |
| p99 long @0.85 | prio+cap = prio_edf+promote | inconclusive | 1.030, 1.007, 1.106 |
| p99 long @0.90 | prio+cap = prio_edf+promote | inconclusive | 1.151, 0.976, 0.856 |
| p99 long @0.95 | prio+cap = prio_edf+promote | inconclusive | 1.308, 1.046, 0.810 |
| SLO-load | prio_edf+cap = edf+cap | tie | 1.000, 0.986, 0.986 |
| p99 short @0.50 | prio_edf+cap = edf+cap | tie | 0.981, 1.000, 1.000 |
| p99 short @0.55 | prio_edf+cap = edf+cap | tie | 1.034, 1.000, 1.000 |
| p99 short @0.60 | prio_edf+cap = edf+cap | tie | 1.014, 1.015, 1.000 |
| p99 short @0.65 | prio_edf+cap = edf+cap | tie | 1.000, 1.012, 0.964 |
| p99 short @0.70 | prio_edf+cap = edf+cap | tie | 0.971, 0.980, 1.010 |
| p99 short @0.75 | prio_edf+cap = edf+cap | tie | 1.032, 1.000, 1.031 |
| p99 short @0.80 | prio_edf+cap = edf+cap | tie | 0.976, 1.012, 0.952 |
| p99 short @0.85 | prio_edf+cap = edf+cap | inconclusive | 1.045, 0.916, 1.009 |
| p99 short @0.90 | prio_edf+cap = edf+cap | inconclusive | 1.013, 1.000, 1.071 |
| p99 short @0.95 | prio_edf+cap = edf+cap | inconclusive | 1.028, 1.223, 1.096 |
| p99 long @0.50 | prio_edf+cap = edf+cap | tie | 1.000, 1.000, 1.010 |
| p99 long @0.55 | prio_edf+cap = edf+cap | tie | 1.010, 1.010, 1.019 |
| p99 long @0.60 | prio_edf+cap = edf+cap | tie | 1.009, 1.000, 0.991 |
| p99 long @0.65 | prio_edf+cap = edf+cap | tie | 1.000, 1.016, 0.969 |
| p99 long @0.70 | prio_edf+cap = edf+cap | tie | 0.987, 0.967, 0.993 |
| p99 long @0.75 | prio_edf+cap = edf+cap | tie | 1.041, 0.989, 1.017 |
| p99 long @0.80 | prio_edf+cap = edf+cap | tie | 0.995, 1.019, 0.963 |
| p99 long @0.85 | prio_edf+cap = edf+cap | inconclusive | 1.033, 0.912, 1.004 |
| p99 long @0.90 | prio_edf+cap = edf+cap | inconclusive | 1.007, 0.998, 1.070 |
| p99 long @0.95 | prio_edf+cap = edf+cap | inconclusive | 1.027, 1.199, 1.093 |
| SLO-load | prio_edf+cap = prio+promote | tie | 1.000, 0.986, 1.000 |
| p99 short @0.50 | prio_edf+cap = prio+promote | tie | 0.981, 1.019, 1.000 |
| p99 short @0.55 | prio_edf+cap = prio+promote | tie | 1.000, 0.967, 1.017 |
| p99 short @0.60 | prio_edf+cap = prio+promote | tie | 1.000, 1.000, 1.000 |
| p99 short @0.65 | prio_edf+cap = prio+promote | tie | 1.024, 0.976, 0.976 |
| p99 short @0.70 | prio_edf+cap = prio+promote | tie | 0.951, 0.990, 1.000 |
| p99 short @0.75 | prio_edf+cap = prio+promote | tie | 0.984, 1.000, 0.992 |
| p99 short @0.80 | prio_edf+cap = prio+promote | inconclusive | 0.941, 0.982, 0.964 |
| p99 short @0.85 | prio_edf+cap = prio+promote | inconclusive | 1.103, 0.952, 1.013 |
| p99 short @0.90 | prio_edf+cap = prio+promote | inconclusive | 1.055, 0.916, 0.982 |
| p99 short @0.95 | prio_edf+cap = prio+promote | inconclusive | 1.040, 1.212, 0.916 |
| p99 long @0.50 | prio_edf+cap = prio+promote | tie | 1.010, 1.010, 1.000 |
| p99 long @0.55 | prio_edf+cap = prio+promote | tie | 0.990, 0.990, 1.019 |
| p99 long @0.60 | prio_edf+cap = prio+promote | tie | 0.991, 0.991, 1.000 |
| p99 long @0.65 | prio_edf+cap = prio+promote | tie | 1.008, 1.000, 0.969 |
| p99 long @0.70 | prio_edf+cap = prio+promote | tie | 0.966, 0.973, 1.000 |
| p99 long @0.75 | prio_edf+cap = prio+promote | tie | 0.988, 0.977, 0.983 |
| p99 long @0.80 | prio_edf+cap = prio+promote | tie | 0.959, 1.000, 0.968 |
| p99 long @0.85 | prio_edf+cap = prio+promote | inconclusive | 1.096, 0.960, 1.018 |
| p99 long @0.90 | prio_edf+cap = prio+promote | inconclusive | 1.057, 0.931, 0.988 |
| p99 long @0.95 | prio_edf+cap = prio+promote | inconclusive | 1.039, 1.207, 0.915 |
| SLO-load | prio_edf+cap = prio_edf+promote | tie | 1.000, 1.000, 0.986 |
| p99 short @0.50 | prio_edf+cap = prio_edf+promote | tie | 1.000, 0.981, 0.981 |
| p99 short @0.55 | prio_edf+cap = prio_edf+promote | tie | 1.017, 1.000, 1.000 |
| p99 short @0.60 | prio_edf+cap = prio_edf+promote | tie | 0.986, 1.000, 1.014 |
| p99 short @0.65 | prio_edf+cap = prio_edf+promote | tie | 0.976, 1.037, 0.976 |
| p99 short @0.70 | prio_edf+cap = prio_edf+promote | tie | 1.000, 0.990, 0.990 |
| p99 short @0.75 | prio_edf+cap = prio_edf+promote | tie | 0.984, 1.016, 0.984 |
| p99 short @0.80 | prio_edf+cap = prio_edf+promote | inconclusive | 0.941, 0.976, 0.982 |
| p99 short @0.85 | prio_edf+cap = prio_edf+promote | inconclusive | 1.040, 0.924, 1.048 |
| p99 short @0.90 | prio_edf+cap = prio_edf+promote | inconclusive | 1.040, 0.887, 0.869 |
| p99 short @0.95 | prio_edf+cap = prio_edf+promote | inconclusive | 1.116, 1.000, 1.044 |
| p99 long @0.50 | prio_edf+cap = prio_edf+promote | tie | 1.000, 0.990, 0.990 |
| p99 long @0.55 | prio_edf+cap = prio_edf+promote | tie | 1.000, 1.010, 1.000 |
| p99 long @0.60 | prio_edf+cap = prio_edf+promote | tie | 0.983, 0.983, 1.009 |
| p99 long @0.65 | prio_edf+cap = prio_edf+promote | tie | 0.962, 1.039, 0.977 |
| p99 long @0.70 | prio_edf+cap = prio_edf+promote | tie | 1.013, 0.967, 0.986 |
| p99 long @0.75 | prio_edf+cap = prio_edf+promote | tie | 1.000, 0.994, 0.966 |
| p99 long @0.80 | prio_edf+cap = prio_edf+promote | tie | 0.963, 0.991, 0.972 |
| p99 long @0.85 | prio_edf+cap = prio_edf+promote | inconclusive | 1.030, 0.919, 1.054 |
| p99 long @0.90 | prio_edf+cap = prio_edf+promote | inconclusive | 1.047, 0.892, 0.876 |
| p99 long @0.95 | prio_edf+cap = prio_edf+promote | inconclusive | 1.102, 0.995, 1.036 |
| SLO-load | edf+cap = prio+promote | tie | 1.000, 1.000, 1.014 |
| p99 short @0.50 | edf+cap = prio+promote | tie | 1.000, 1.019, 1.000 |
| p99 short @0.55 | edf+cap = prio+promote | tie | 0.967, 0.967, 1.017 |
| p99 short @0.60 | edf+cap = prio+promote | tie | 0.986, 0.986, 1.000 |
| p99 short @0.65 | edf+cap = prio+promote | tie | 1.024, 0.964, 1.012 |
| p99 short @0.70 | edf+cap = prio+promote | tie | 0.980, 1.010, 0.990 |
| p99 short @0.75 | edf+cap = prio+promote | tie | 0.953, 1.000, 0.962 |
| p99 short @0.80 | edf+cap = prio+promote | tie | 0.964, 0.971, 1.012 |
| p99 short @0.85 | edf+cap = prio+promote | inconclusive | 1.056, 1.039, 1.004 |
| p99 short @0.90 | edf+cap = prio+promote | inconclusive | 1.042, 0.916, 0.917 |
| p99 short @0.95 | edf+cap = prio+promote | inconclusive | 1.012, 0.991, 0.836 |
| p99 long @0.50 | edf+cap = prio+promote | tie | 1.010, 1.010, 0.990 |
| p99 long @0.55 | edf+cap = prio+promote | tie | 0.981, 0.981, 1.000 |
| p99 long @0.60 | edf+cap = prio+promote | tie | 0.983, 0.991, 1.009 |
| p99 long @0.65 | edf+cap = prio+promote | tie | 1.008, 0.985, 1.000 |
| p99 long @0.70 | edf+cap = prio+promote | tie | 0.980, 1.007, 1.007 |
| p99 long @0.75 | edf+cap = prio+promote | inconclusive | 0.949, 0.989, 0.967 |
| p99 long @0.80 | edf+cap = prio+promote | tie | 0.963, 0.982, 1.005 |
| p99 long @0.85 | edf+cap = prio+promote | inconclusive | 1.061, 1.052, 1.014 |
| p99 long @0.90 | edf+cap = prio+promote | inconclusive | 1.049, 0.933, 0.924 |
| p99 long @0.95 | edf+cap = prio+promote | inconclusive | 1.012, 1.007, 0.836 |
| SLO-load | edf+cap = prio_edf+promote | tie | 1.000, 1.014, 1.000 |
| p99 short @0.50 | edf+cap = prio_edf+promote | tie | 1.019, 0.981, 0.981 |
| p99 short @0.55 | edf+cap = prio_edf+promote | tie | 0.983, 1.000, 1.000 |
| p99 short @0.60 | edf+cap = prio_edf+promote | tie | 0.971, 0.986, 1.014 |
| p99 short @0.65 | edf+cap = prio_edf+promote | tie | 0.976, 1.024, 1.012 |
| p99 short @0.70 | edf+cap = prio_edf+promote | tie | 1.030, 1.010, 0.980 |
| p99 short @0.75 | edf+cap = prio_edf+promote | tie | 0.953, 1.016, 0.954 |
| p99 short @0.80 | edf+cap = prio_edf+promote | tie | 0.964, 0.965, 1.031 |
| p99 short @0.85 | edf+cap = prio_edf+promote | tie | 0.996, 1.009, 1.039 |
| p99 short @0.90 | edf+cap = prio_edf+promote | inconclusive | 1.026, 0.887, 0.812 |
| p99 short @0.95 | edf+cap = prio_edf+promote | inconclusive | 1.085, 0.817, 0.953 |
| p99 long @0.50 | edf+cap = prio_edf+promote | tie | 1.000, 0.990, 0.980 |
| p99 long @0.55 | edf+cap = prio_edf+promote | tie | 0.991, 1.000, 0.981 |
| p99 long @0.60 | edf+cap = prio_edf+promote | tie | 0.974, 0.983, 1.017 |
| p99 long @0.65 | edf+cap = prio_edf+promote | tie | 0.962, 1.023, 1.008 |
| p99 long @0.70 | edf+cap = prio_edf+promote | tie | 1.027, 1.000, 0.993 |
| p99 long @0.75 | edf+cap = prio_edf+promote | tie | 0.961, 1.006, 0.950 |
| p99 long @0.80 | edf+cap = prio_edf+promote | tie | 0.968, 0.972, 1.010 |
| p99 long @0.85 | edf+cap = prio_edf+promote | inconclusive | 0.996, 1.007, 1.051 |
| p99 long @0.90 | edf+cap = prio_edf+promote | inconclusive | 1.040, 0.894, 0.819 |
| p99 long @0.95 | edf+cap = prio_edf+promote | inconclusive | 1.073, 0.830, 0.947 |
| SLO-load | prio+promote = prio_edf+promote | tie | 1.000, 1.014, 0.986 |
| p99 short @0.50 | prio+promote = prio_edf+promote | tie | 1.019, 0.963, 0.981 |
| p99 short @0.55 | prio+promote = prio_edf+promote | tie | 1.017, 1.034, 0.983 |
| p99 short @0.60 | prio+promote = prio_edf+promote | tie | 0.986, 1.000, 1.014 |
| p99 short @0.65 | prio+promote = prio_edf+promote | inconclusive | 0.952, 1.062, 1.000 |
| p99 short @0.70 | prio+promote = prio_edf+promote | inconclusive | 1.051, 1.000, 0.990 |
| p99 short @0.75 | prio+promote = prio_edf+promote | tie | 1.000, 1.016, 0.992 |
| p99 short @0.80 | prio+promote = prio_edf+promote | tie | 1.000, 0.994, 1.019 |
| p99 short @0.85 | prio+promote = prio_edf+promote | inconclusive | 0.943, 0.970, 1.034 |
| p99 short @0.90 | prio+promote = prio_edf+promote | inconclusive | 0.985, 0.968, 0.885 |
| p99 short @0.95 | prio+promote = prio_edf+promote | inconclusive | 1.073, 0.825, 1.139 |
| p99 long @0.50 | prio+promote = prio_edf+promote | tie | 0.990, 0.980, 0.990 |
| p99 long @0.55 | prio+promote = prio_edf+promote | tie | 1.010, 1.019, 0.981 |
| p99 long @0.60 | prio+promote = prio_edf+promote | tie | 0.991, 0.991, 1.009 |
| p99 long @0.65 | prio+promote = prio_edf+promote | tie | 0.954, 1.039, 1.008 |
| p99 long @0.70 | prio+promote = prio_edf+promote | tie | 1.049, 0.993, 0.986 |
| p99 long @0.75 | prio+promote = prio_edf+promote | tie | 1.012, 1.017, 0.983 |
| p99 long @0.80 | prio+promote = prio_edf+promote | tie | 1.005, 0.991, 1.005 |
| p99 long @0.85 | prio+promote = prio_edf+promote | inconclusive | 0.939, 0.958, 1.036 |
| p99 long @0.90 | prio+promote = prio_edf+promote | inconclusive | 0.991, 0.957, 0.887 |
| p99 long @0.95 | prio+promote = prio_edf+promote | inconclusive | 1.060, 0.825, 1.132 |
| SLO-load | fifo+rx = prio+rx | tie | 0.986, 1.000, 1.000 |
| p99 short @0.50 | fifo+rx = prio+rx | tie | 1.000, 0.981, 0.962 |
| p99 short @0.55 | fifo+rx = prio+rx | tie | 0.983, 1.017, 1.017 |
| p99 short @0.60 | fifo+rx = prio+rx | tie | 1.015, 1.045, 1.000 |
| p99 short @0.65 | fifo+rx = prio+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.70 | fifo+rx = prio+rx | tie | 1.010, 1.020, 0.952 |
| p99 short @0.75 | fifo+rx = prio+rx | tie | 1.041, 0.976, 1.016 |
| p99 short @0.80 | fifo+rx = prio+rx | inconclusive | 1.012, 0.913, 1.025 |
| p99 short @0.85 | fifo+rx = prio+rx | inconclusive | 0.987, 0.944, 0.988 |
| p99 short @0.90 | fifo+rx = prio+rx | inconclusive | 1.089, 1.154, 0.865 |
| p99 short @0.95 | fifo+rx = prio+rx | inconclusive | 1.083, 0.913, 1.317 |
| p99 long @0.50 | fifo+rx = prio+rx | tie | 1.000, 1.000, 0.980 |
| p99 long @0.55 | fifo+rx = prio+rx | tie | 1.000, 1.019, 1.000 |
| p99 long @0.60 | fifo+rx = prio+rx | inconclusive | 1.027, 1.062, 1.000 |
| p99 long @0.65 | fifo+rx = prio+rx | tie | 1.024, 0.992, 1.016 |
| p99 long @0.70 | fifo+rx = prio+rx | tie | 1.007, 1.007, 0.961 |
| p99 long @0.75 | fifo+rx = prio+rx | tie | 1.047, 0.960, 1.006 |
| p99 long @0.80 | fifo+rx = prio+rx | inconclusive | 1.024, 0.919, 1.033 |
| p99 long @0.85 | fifo+rx = prio+rx | inconclusive | 0.975, 0.946, 0.986 |
| p99 long @0.90 | fifo+rx = prio+rx | inconclusive | 1.077, 1.125, 0.867 |
| p99 long @0.95 | fifo+rx = prio+rx | inconclusive | 1.063, 0.917, 1.292 |
| SLO-load | fifo+rx = prio_edf+rx | tie | 0.986, 0.986, 1.000 |
| p99 short @0.50 | fifo+rx = prio_edf+rx | tie | 0.962, 1.000, 0.962 |
| p99 short @0.55 | fifo+rx = prio_edf+rx | inconclusive | 0.983, 1.000, 1.051 |
| p99 short @0.60 | fifo+rx = prio_edf+rx | tie | 1.015, 1.030, 1.000 |
| p99 short @0.65 | fifo+rx = prio_edf+rx | tie | 1.025, 1.000, 0.975 |
| p99 short @0.70 | fifo+rx = prio_edf+rx | tie | 1.000, 0.990, 0.952 |
| p99 short @0.75 | fifo+rx = prio_edf+rx | tie | 1.024, 0.984, 1.024 |
| p99 short @0.80 | fifo+rx = prio_edf+rx | tie | 1.037, 0.983, 0.975 |
| p99 short @0.85 | fifo+rx = prio_edf+rx | tie | 0.987, 0.953, 0.967 |
| p99 short @0.90 | fifo+rx = prio_edf+rx | inconclusive | 0.955, 1.027, 0.888 |
| p99 short @0.95 | fifo+rx = prio_edf+rx | higher | 1.581, 1.414, 1.525 |
| p99 long @0.50 | fifo+rx = prio_edf+rx | tie | 0.980, 0.990, 0.970 |
| p99 long @0.55 | fifo+rx = prio_edf+rx | tie | 1.000, 1.010, 1.019 |
| p99 long @0.60 | fifo+rx = prio_edf+rx | tie | 1.035, 1.027, 1.000 |
| p99 long @0.65 | fifo+rx = prio_edf+rx | tie | 1.024, 1.000, 0.984 |
| p99 long @0.70 | fifo+rx = prio_edf+rx | tie | 0.993, 0.973, 0.955 |
| p99 long @0.75 | fifo+rx = prio_edf+rx | inconclusive | 1.036, 0.989, 1.052 |
| p99 long @0.80 | fifo+rx = prio_edf+rx | tie | 1.024, 0.964, 0.990 |
| p99 long @0.85 | fifo+rx = prio_edf+rx | inconclusive | 0.978, 0.943, 0.966 |
| p99 long @0.90 | fifo+rx = prio_edf+rx | inconclusive | 0.951, 1.007, 0.884 |
| p99 long @0.95 | fifo+rx = prio_edf+rx | higher | 1.583, 1.397, 1.484 |
| SLO-load | fifo+rx = edf+rx | tie | 0.986, 1.000, 1.000 |
| p99 short @0.50 | fifo+rx = edf+rx | tie | 0.981, 0.981, 0.981 |
| p99 short @0.55 | fifo+rx = edf+rx | tie | 0.967, 1.000, 1.017 |
| p99 short @0.60 | fifo+rx = edf+rx | tie | 0.985, 1.015, 1.015 |
| p99 short @0.65 | fifo+rx = edf+rx | tie | 1.012, 1.000, 1.012 |
| p99 short @0.70 | fifo+rx = edf+rx | tie | 1.020, 0.990, 1.000 |
| p99 short @0.75 | fifo+rx = edf+rx | tie | 1.000, 1.008, 1.000 |
| p99 short @0.80 | fifo+rx = edf+rx | tie | 1.024, 0.954, 0.975 |
| p99 short @0.85 | fifo+rx = edf+rx | inconclusive | 1.009, 1.047, 0.926 |
| p99 short @0.90 | fifo+rx = edf+rx | inconclusive | 1.060, 1.038, 0.856 |
| p99 short @0.95 | fifo+rx = edf+rx | inconclusive | 1.060, 0.824, 1.241 |
| p99 long @0.50 | fifo+rx = edf+rx | tie | 0.990, 1.000, 0.990 |
| p99 long @0.55 | fifo+rx = edf+rx | tie | 0.981, 1.010, 1.000 |
| p99 long @0.60 | fifo+rx = edf+rx | tie | 1.009, 1.009, 1.000 |
| p99 long @0.65 | fifo+rx = edf+rx | tie | 1.008, 1.000, 1.008 |
| p99 long @0.70 | fifo+rx = edf+rx | tie | 1.021, 0.980, 1.000 |
| p99 long @0.75 | fifo+rx = edf+rx | tie | 1.000, 1.023, 0.994 |
| p99 long @0.80 | fifo+rx = edf+rx | tie | 1.009, 0.955, 0.986 |
| p99 long @0.85 | fifo+rx = edf+rx | inconclusive | 1.004, 1.032, 0.924 |
| p99 long @0.90 | fifo+rx = edf+rx | inconclusive | 1.047, 1.038, 0.857 |
| p99 long @0.95 | fifo+rx = edf+rx | inconclusive | 1.060, 0.826, 1.238 |
| SLO-load | prio+rx = prio_edf+rx | tie | 1.000, 0.986, 1.000 |
| p99 short @0.50 | prio+rx = prio_edf+rx | tie | 0.962, 1.019, 1.000 |
| p99 short @0.55 | prio+rx = prio_edf+rx | tie | 1.000, 0.983, 1.033 |
| p99 short @0.60 | prio+rx = prio_edf+rx | tie | 1.000, 0.986, 1.000 |
| p99 short @0.65 | prio+rx = prio_edf+rx | tie | 1.025, 1.000, 0.975 |
| p99 short @0.70 | prio+rx = prio_edf+rx | tie | 0.990, 0.971, 1.000 |
| p99 short @0.75 | prio+rx = prio_edf+rx | tie | 0.984, 1.008, 1.008 |
| p99 short @0.80 | prio+rx = prio_edf+rx | inconclusive | 1.024, 1.076, 0.952 |
| p99 short @0.85 | prio+rx = prio_edf+rx | tie | 1.000, 1.009, 0.979 |
| p99 short @0.90 | prio+rx = prio_edf+rx | inconclusive | 0.877, 0.890, 1.027 |
| p99 short @0.95 | prio+rx = prio_edf+rx | higher | 1.461, 1.550, 1.159 |
| p99 long @0.50 | prio+rx = prio_edf+rx | tie | 0.980, 0.990, 0.990 |
| p99 long @0.55 | prio+rx = prio_edf+rx | tie | 1.000, 0.991, 1.019 |
| p99 long @0.60 | prio+rx = prio_edf+rx | tie | 1.009, 0.966, 1.000 |
| p99 long @0.65 | prio+rx = prio_edf+rx | tie | 1.000, 1.008, 0.969 |
| p99 long @0.70 | prio+rx = prio_edf+rx | tie | 0.986, 0.967, 0.993 |
| p99 long @0.75 | prio+rx = prio_edf+rx | tie | 0.989, 1.030, 1.046 |
| p99 long @0.80 | prio+rx = prio_edf+rx | tie | 1.000, 1.049, 0.958 |
| p99 long @0.85 | prio+rx = prio_edf+rx | tie | 1.004, 0.996, 0.979 |
| p99 long @0.90 | prio+rx = prio_edf+rx | inconclusive | 0.883, 0.895, 1.019 |
| p99 long @0.95 | prio+rx = prio_edf+rx | higher | 1.489, 1.524, 1.149 |
| SLO-load | prio+rx = edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.50 | prio+rx = edf+rx | tie | 0.981, 1.000, 1.020 |
| p99 short @0.55 | prio+rx = edf+rx | tie | 0.983, 0.983, 1.000 |
| p99 short @0.60 | prio+rx = edf+rx | tie | 0.971, 0.971, 1.015 |
| p99 short @0.65 | prio+rx = edf+rx | tie | 1.012, 1.000, 1.012 |
| p99 short @0.70 | prio+rx = edf+rx | tie | 1.010, 0.971, 1.050 |
| p99 short @0.75 | prio+rx = edf+rx | tie | 0.961, 1.033, 0.984 |
| p99 short @0.80 | prio+rx = edf+rx | tie | 1.012, 1.044, 0.952 |
| p99 short @0.85 | prio+rx = edf+rx | inconclusive | 1.022, 1.109, 0.938 |
| p99 short @0.90 | prio+rx = edf+rx | inconclusive | 0.974, 0.899, 0.989 |
| p99 short @0.95 | prio+rx = edf+rx | inconclusive | 0.979, 0.903, 0.942 |
| p99 long @0.50 | prio+rx = edf+rx | tie | 0.990, 1.000, 1.010 |
| p99 long @0.55 | prio+rx = edf+rx | tie | 0.981, 0.991, 1.000 |
| p99 long @0.60 | prio+rx = edf+rx | inconclusive | 0.983, 0.950, 1.000 |
| p99 long @0.65 | prio+rx = edf+rx | tie | 0.985, 1.008, 0.992 |
| p99 long @0.70 | prio+rx = edf+rx | tie | 1.014, 0.973, 1.041 |
| p99 long @0.75 | prio+rx = edf+rx | inconclusive | 0.955, 1.065, 0.988 |
| p99 long @0.80 | prio+rx = edf+rx | tie | 0.986, 1.039, 0.954 |
| p99 long @0.85 | prio+rx = edf+rx | inconclusive | 1.030, 1.091, 0.937 |
| p99 long @0.90 | prio+rx = edf+rx | inconclusive | 0.972, 0.923, 0.988 |
| p99 long @0.95 | prio+rx = edf+rx | inconclusive | 0.997, 0.900, 0.958 |
| SLO-load | prio_edf+rx = edf+rx | tie | 1.000, 1.014, 1.000 |
| p99 short @0.50 | prio_edf+rx = edf+rx | tie | 1.020, 0.981, 1.020 |
| p99 short @0.55 | prio_edf+rx = edf+rx | tie | 0.983, 1.000, 0.968 |
| p99 short @0.60 | prio_edf+rx = edf+rx | tie | 0.971, 0.985, 1.015 |
| p99 short @0.65 | prio_edf+rx = edf+rx | tie | 0.988, 1.000, 1.038 |
| p99 short @0.70 | prio_edf+rx = edf+rx | tie | 1.020, 1.000, 1.050 |
| p99 short @0.75 | prio_edf+rx = edf+rx | tie | 0.976, 1.024, 0.976 |
| p99 short @0.80 | prio_edf+rx = edf+rx | tie | 0.988, 0.971, 1.000 |
| p99 short @0.85 | prio_edf+rx = edf+rx | inconclusive | 1.022, 1.099, 0.957 |
| p99 short @0.90 | prio_edf+rx = edf+rx | inconclusive | 1.110, 1.011, 0.964 |
| p99 short @0.95 | prio_edf+rx = edf+rx | lower | 0.671, 0.583, 0.813 |
| p99 long @0.50 | prio_edf+rx = edf+rx | tie | 1.010, 1.010, 1.021 |
| p99 long @0.55 | prio_edf+rx = edf+rx | tie | 0.981, 1.000, 0.981 |
| p99 long @0.60 | prio_edf+rx = edf+rx | tie | 0.974, 0.983, 1.000 |
| p99 long @0.65 | prio_edf+rx = edf+rx | tie | 0.985, 1.000, 1.024 |
| p99 long @0.70 | prio_edf+rx = edf+rx | tie | 1.028, 1.007, 1.048 |
| p99 long @0.75 | prio_edf+rx = edf+rx | inconclusive | 0.966, 1.035, 0.945 |
| p99 long @0.80 | prio_edf+rx = edf+rx | tie | 0.986, 0.991, 0.995 |
| p99 long @0.85 | prio_edf+rx = edf+rx | inconclusive | 1.026, 1.095, 0.957 |
| p99 long @0.90 | prio_edf+rx = edf+rx | inconclusive | 1.100, 1.031, 0.970 |
| p99 long @0.95 | prio_edf+rx = edf+rx | lower | 0.670, 0.591, 0.834 |

A/A noise range on SLO-load: none (no pair called different). On p99: x1.096 at 0.85, x1.118 at 0.90, x2.332 at 0.95.

## T2: rho = 0.80

Medians of repeats: p99 and mean latency (us), served = answered / sent.

| config | short p99 | short mean | short served | long p99 | long mean | long served |
|---|---|---|---|---|---|---|
| fifo | 162 | 32.2 | 100.00% | 210 | 77.3 | 100.00% |
| prio | 163 | 32.2 | 100.00% | 210 | 77.2 | 100.00% |
| prio_edf | 164 | 32.3 | 100.00% | 210 | 77.4 | 100.00% |
| hinted | 77 | 26.1 | 100.00% | 244 | 79.7 | 100.00% |
| edf | 160 | 32.1 | 100.00% | 207 | 77.1 | 100.00% |
| fifo+rx | 164 | 32.4 | 100.00% | 211 | 77.4 | 100.00% |
| prio+rx | 166 | 32.3 | 100.00% | 216 | 77.5 | 100.00% |
| prio_edf+rx | 170 | 33.0 | 100.00% | 214 | 78.0 | 100.00% |
| hinted+rx | 64 | 24.4 | 100.00% | 253 | 81.1 | 100.00% |
| edf+rx | 165 | 32.5 | 100.00% | 212 | 77.4 | 100.00% |
| prio+cap | 162 | 32.2 | 100.00% | 209 | 77.3 | 100.00% |
| prio_edf+cap | 168 | 32.7 | 100.00% | 217 | 77.8 | 100.00% |
| hinted+cap | 78 | 26.1 | 100.00% | 245 | 79.8 | 100.00% |
| edf+cap | 166 | 32.2 | 100.00% | 216 | 77.4 | 100.00% |
| prio+promote | 162 | 32.0 | 100.00% | 210 | 77.0 | 100.00% |
| prio_edf+promote | 164 | 32.1 | 100.00% | 211 | 77.1 | 100.00% |
| hinted+promote | 78 | 26.1 | 100.00% | 242 | 79.8 | 100.00% |

## T2: rho = 0.90

Medians of repeats: p99 and mean latency (us), served = answered / sent.

| config | short p99 | short mean | short served | long p99 | long mean | long served |
|---|---|---|---|---|---|---|
| fifo | 364 | 68.0 | 100.00% | 408 | 113.0 | 100.00% |
| prio | 376 | 67.8 | 100.00% | 424 | 112.9 | 100.00% |
| prio_edf | 372 | 67.3 | 100.00% | 420 | 112.3 | 100.00% |
| hinted | 91 | 37.2 | 100.00% | 492 | 120.5 | 100.00% |
| edf | 382 | 68.4 | 100.00% | 429 | 113.5 | 100.00% |
| fifo+rx | 382 | 69.7 | 100.00% | 429 | 114.8 | 100.00% |
| prio+rx | 416 | 70.7 | 100.00% | 462 | 116.1 | 100.00% |
| prio_edf+rx | 379 | 70.1 | 100.00% | 419 | 115.1 | 100.00% |
| hinted+rx | 66 | 31.6 | 100.00% | 538 | 129.7 | 100.00% |
| edf+rx | 383 | 69.5 | 100.00% | 432 | 114.4 | 100.00% |
| prio+cap | 367 | 67.1 | 100.00% | 413 | 112.2 | 100.00% |
| prio_edf+cap | 382 | 69.5 | 100.00% | 429 | 114.7 | 100.00% |
| hinted+cap | 97 | 39.0 | 100.00% | 526 | 123.3 | 100.00% |
| edf+cap | 407 | 71.2 | 100.00% | 451 | 116.4 | 100.00% |
| prio+promote | 375 | 68.5 | 100.00% | 424 | 113.4 | 100.00% |
| prio_edf+promote | 361 | 68.0 | 100.00% | 403 | 112.9 | 100.00% |
| hinted+promote | 98 | 39.1 | 100.00% | 547 | 124.5 | 100.00% |

## Secondary: each kind's p99 per sweep level, paired rule

H = higher p99 (worse), L = lower, T = tie, I = inconclusive; * = noise-limited.

| comparison | kind | 0.50 | 0.55 | 0.60 | 0.65 | 0.70 | 0.75 | 0.80 | 0.85 | 0.90 | 0.95 | 1.00 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fifo+rx vs fifo fifo | short | T | T | T | T | I | T | I | I | I | H* | - |
| fifo+rx vs fifo fifo | long | T | T | T | T | I | T | I | I | I | H* | - |
| fifo+rx vs plain fifo | short | T | T | T | T | I | T | I | I | I | H* | - |
| fifo+rx vs plain fifo | long | T | T | T | T | I | T | I | I | I | H* | - |
| prio vs fifo fifo | short | T | T | T | T | T | T | T | T | T | H* | - |
| prio vs fifo fifo | long | T | T | T | T | T | T | T | T | T | H* | - |
| prio+rx vs fifo fifo | short | T | T | T | T | T | T | T | I | I | I | - |
| prio+rx vs fifo fifo | long | T | T | T | T | T | T | T | I | I | I | - |
| prio+rx vs plain prio | short | T | T | T | T | T | T | T | T | I | I | - |
| prio+rx vs plain prio | long | T | T | I | T | T | T | T | T | I | I | - |
| prio+cap vs fifo fifo | short | T | T | T | T | T | T | T | T | T | H* | - |
| prio+cap vs fifo fifo | long | T | T | T | T | T | T | T | T | T | H* | - |
| prio+cap vs plain prio | short | T | T | T | T | T | T | T | I | T | I | - |
| prio+cap vs plain prio | long | T | T | T | T | T | I | T | I | T | I | - |
| prio+promote vs fifo fifo | short | T | T | T | T | T | T | T | I | I | H* | - |
| prio+promote vs fifo fifo | long | T | T | T | T | T | T | T | I | I | H* | - |
| prio+promote vs plain prio | short | T | T | T | T | T | T | T | I | I | I | - |
| prio+promote vs plain prio | long | T | T | T | T | T | T | T | I | I | I | - |
| prio_edf vs fifo fifo | short | T | T | T | I | I | T | T | T | I | H* | - |
| prio_edf vs fifo fifo | long | T | T | T | T | T | T | T | T | I | H* | - |
| prio_edf vs rung below prio | short | T | T | T | T | I | T | T | T | T | I | - |
| prio_edf vs rung below prio | long | T | T | T | T | T | T | T | T | T | I | - |
| prio_edf+rx vs fifo fifo | short | T | I | T | T | T | T | I | T | T | H* | - |
| prio_edf+rx vs fifo fifo | long | T | T | T | T | T | T | T | T | T | H* | - |
| prio_edf+rx vs plain prio_edf | short | T | I | T | I | I | T | I | T | T | H* | - |
| prio_edf+rx vs plain prio_edf | long | T | T | T | T | I | T | I | T | T | H* | - |
| prio_edf+cap vs fifo fifo | short | T | T | T | T | T | T | I | I | I | H* | - |
| prio_edf+cap vs fifo fifo | long | T | T | T | T | T | T | I | I | I | H* | - |
| prio_edf+cap vs plain prio_edf | short | T | T | T | I | T | T | I | I | T | I | - |
| prio_edf+cap vs plain prio_edf | long | T | T | T | T | T | T | T | I | T | I | - |
| prio_edf+promote vs fifo fifo | short | T | T | T | T | T | T | T | I | I | H* | - |
| prio_edf+promote vs fifo fifo | long | T | T | T | T | T | T | T | I | I | H* | - |
| prio_edf+promote vs plain prio_edf | short | T | T | T | I | T | T | T | I | I | I | - |
| prio_edf+promote vs plain prio_edf | long | T | T | T | I | T | T | T | T | I | I | - |
| hinted vs fifo fifo | short | L | L | L | L | L | L | L | L | L | L | - |
| hinted vs fifo fifo | long | T | T | I | I | H | H | H | H | H | H* | - |
| hinted vs rung below prio_edf | short | L | L | L | L | L | L | L | L | L | L | - |
| hinted vs rung below prio_edf | long | T | T | I | H | I | H | H | H | H | H* | - |
| hinted+rx vs fifo fifo | short | L | L | L | L | L | L | L | L | L | L | - |
| hinted+rx vs fifo fifo | long | T | I | H | H | H | H | H | H | H | H* | - |
| hinted+rx vs plain hinted | short | T | T | T | I | L | L | L | L | L | L* | - |
| hinted+rx vs plain hinted | long | T | T | T | I | T | I | I | I | I | I | - |
| hinted+cap vs fifo fifo | short | L | L | L | L | L | L | L | L | L | H* | - |
| hinted+cap vs fifo fifo | long | T | T | I | H | H | H | H | H | H | H* | - |
| hinted+cap vs plain hinted | short | T | T | T | T | T | T | T | T | H* | H | - |
| hinted+cap vs plain hinted | long | T | T | T | T | I | T | T | I | I | I | - |
| hinted+promote vs fifo fifo | short | L | L | L | L | L | L | L | L | L | L* | - |
| hinted+promote vs fifo fifo | long | T | T | I | I | H | H | H | H | H | H* | - |
| hinted+promote vs plain hinted | short | T | T | T | T | T | T | T | T | H* | H | - |
| hinted+promote vs plain hinted | long | T | T | T | T | T | T | T | T | I | H* | - |
| edf vs fifo fifo | short | T | T | T | T | T | T | T | T | I | H* | - |
| edf vs fifo fifo | long | T | T | T | T | T | T | T | I | I | H* | - |
| edf+rx vs fifo fifo | short | T | T | T | T | I | T | T | I | I | I | - |
| edf+rx vs fifo fifo | long | T | T | T | T | I | T | T | I | I | I | - |
| edf+rx vs plain edf | short | T | T | T | T | I | T | T | I | I | I | - |
| edf+rx vs plain edf | long | T | T | T | T | I | T | T | I | I | I | - |
| edf+cap vs fifo fifo | short | T | T | T | T | T | I | T | I | H* | H* | - |
| edf+cap vs fifo fifo | long | T | T | T | T | T | T | T | T | H* | H* | - |
| edf+cap vs plain edf | short | T | T | T | T | T | T | I | T | I | I | - |
| edf+cap vs plain edf | long | T | T | T | T | T | T | I | T | I | I | - |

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

## F3: served fraction per class and the overflow list (duration, rho >= 0.9)

Median of repeats. rq_overflow / hinted_overflow: threads readied into the overflow list during the level (the 32-slot ring was full).

| config | rho | NORMAL served | rq_overflow | hinted_overflow |
|---|---|---|---|---|
| fifo | 0.90 | 1.000 | 4808 | 0 |
| fifo | 0.95 | 1.000 | 78594 | 0 |
| fifo | 1.00 | 0.967 | 1009680 | 0 |
| prio | 0.90 | 1.000 | 4212 | 0 |
| prio | 0.95 | 1.000 | 111346 | 0 |
| prio | 1.00 | 0.963 | 1120949 | 0 |
| prio_edf | 0.90 | 1.000 | 4823 | 0 |
| prio_edf | 0.95 | 1.000 | 122748 | 0 |
| prio_edf | 1.00 | 0.961 | 1107245 | 0 |
| hinted | 0.90 | 1.000 | 0 | 0 |
| hinted | 0.95 | 1.000 | 4455 | 0 |
| hinted | 1.00 | 0.961 | 1084955 | 0 |
| edf | 0.90 | 1.000 | 5323 | 0 |
| edf | 0.95 | 1.000 | 132868 | 0 |
| edf | 1.00 | 0.965 | 1106186 | 0 |
| fifo+rx | 0.90 | 1.000 | 5978 | 0 |
| fifo+rx | 0.95 | 1.000 | 129602 | 0 |
| fifo+rx | 1.00 | 0.967 | 1007626 | 0 |
| prio+rx | 0.90 | 1.000 | 6754 | 0 |
| prio+rx | 0.95 | 1.000 | 135981 | 0 |
| prio+rx | 1.00 | 0.964 | 1108153 | 0 |
| prio_edf+rx | 0.90 | 1.000 | 3807 | 0 |
| prio_edf+rx | 0.95 | 1.000 | 162042 | 0 |
| prio_edf+rx | 1.00 | 0.962 | 1109520 | 0 |
| hinted+rx | 0.90 | 1.000 | 7 | 0 |
| hinted+rx | 0.95 | 1.000 | 2226 | 0 |
| hinted+rx | 1.00 | 0.959 | 1106009 | 0 |
| edf+rx | 0.90 | 1.000 | 4889 | 0 |
| edf+rx | 0.95 | 1.000 | 138076 | 0 |
| edf+rx | 1.00 | 0.963 | 1103564 | 0 |
| prio+cap | 0.90 | 1.000 | 3964 | 0 |
| prio+cap | 0.95 | 1.000 | 111864 | 0 |
| prio+cap | 1.00 | 0.959 | 1097833 | 0 |
| prio_edf+cap | 0.90 | 1.000 | 5634 | 0 |
| prio_edf+cap | 0.95 | 1.000 | 145928 | 0 |
| prio_edf+cap | 1.00 | 0.961 | 1114442 | 0 |
| hinted+cap | 0.90 | 1.000 | 1855 | 0 |
| hinted+cap | 0.95 | 1.000 | 94204 | 0 |
| hinted+cap | 1.00 | 0.959 | 1097039 | 0 |
| edf+cap | 0.90 | 1.000 | 6200 | 0 |
| edf+cap | 0.95 | 1.000 | 160060 | 0 |
| edf+cap | 1.00 | 0.961 | 1101777 | 0 |
| prio+promote | 0.90 | 1.000 | 4581 | 0 |
| prio+promote | 0.95 | 1.000 | 152851 | 0 |
| prio+promote | 1.00 | 0.957 | 1101085 | 0 |
| prio_edf+promote | 0.90 | 1.000 | 3737 | 0 |
| prio_edf+promote | 0.95 | 1.000 | 142564 | 0 |
| prio_edf+promote | 1.00 | 0.957 | 1091709 | 0 |
| hinted+promote | 0.90 | 1.000 | 2565 | 0 |
| hinted+promote | 0.95 | 1.000 | 91622 | 0 |
| hinted+promote | 1.00 | 0.955 | 1097127 | 0 |

## Node pairs

Pairs per repeat: r0: A; r1: A; r2: A.
