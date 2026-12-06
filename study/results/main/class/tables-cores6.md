# class, session main, variant cores6

Class alone, three classes: short HIGH, long NORMAL, batch LOW (batch = long but for its class)

Kinds: short 5 us, weight 0.7, hint HIGH:-:-, SLO 100 us; long 50 us, weight 0.2, hint NORMAL:-:-, SLO 550 us; batch 50 us, weight 0.1, hint LOW:-:-, SLO 550 us.
Server cores: 6; connections: 192.

## T1: SLO-load

Per repeat (search, DESIGN.md 8.1); median; binding kind (the kind beyond its SLO at the lowest failing level). Verdicts by the paired rule (ratios this / other per repeat).

| config | median | per repeat | binding | vs fifo | vs rung below | vs plain |
|---|---|---|---|---|---|---|
| fifo | 0.75 | 0.75, 0.75, 0.76 | short |  |  |  |
| fifo+rx | 0.75 | 0.76, 0.75, 0.75 | short | tie fifo (1.013, 1.000, 0.987) |  | tie fifo (1.013, 1.000, 0.987) |
| prio | 0.88 | 0.88, 0.88, 0.88 | batch | higher fifo (1.173, 1.173, 1.158) |  |  |
| prio+rx | 0.88 | 0.88, 0.88, 0.88 | batch | higher fifo (1.173, 1.173, 1.158) |  | tie prio (1.000, 1.000, 1.000) |
| prio_edf | 0.88 | 0.88, 0.88, 0.88 | batch | higher fifo (1.173, 1.173, 1.158) | tie prio (1.000, 1.000, 1.000) |  |
| prio_edf+rx | 0.88 | 0.88, 0.87, 0.88 | batch | higher fifo (1.173, 1.160, 1.158) |  | tie prio_edf (1.000, 0.989, 1.000) |
| hinted | 0.88 | 0.88, 0.89, 0.87 | batch | higher fifo (1.173, 1.187, 1.145) | tie prio_edf (1.000, 1.011, 0.989) |  |
| hinted+rx | 0.87 | 0.87, 0.88, 0.87 | batch | higher fifo (1.160, 1.173, 1.145) |  | tie hinted (0.989, 0.989, 1.000) |
| edf | 0.75 | 0.76, 0.75, 0.75 | short | tie fifo (1.013, 1.000, 0.987) |  |  |
| edf+rx | 0.76 | 0.76, 0.76, 0.75 | short | tie fifo (1.013, 1.013, 0.987) |  | tie edf (1.000, 1.013, 1.000) |

## T4: A/A pairs (identical by construction)

| metric | pair | verdict | ratios |
|---|---|---|---|
| SLO-load | fifo = edf | tie | 1.013, 1.000, 0.987 |
| p99 short @0.50 | fifo = edf | tie | 0.974, 0.975, 0.974 |
| p99 short @0.55 | fifo = edf | tie | 1.022, 1.022, 0.979 |
| p99 short @0.60 | fifo = edf | tie | 0.981, 1.019, 0.982 |
| p99 short @0.65 | fifo = edf | tie | 1.000, 1.016, 1.000 |
| p99 short @0.70 | fifo = edf | tie | 0.974, 1.027, 1.013 |
| p99 short @0.75 | fifo = edf | tie | 1.010, 1.043, 0.990 |
| p99 short @0.80 | fifo = edf | inconclusive | 1.040, 0.992, 1.063 |
| p99 short @0.85 | fifo = edf | inconclusive | 1.056, 1.017, 1.000 |
| p99 short @0.90 | fifo = edf | inconclusive | 1.072, 1.007, 1.101 |
| p99 short @0.95 | fifo = edf | inconclusive | 1.485, 0.939, 1.063 |
| p99 long @0.50 | fifo = edf | tie | 0.988, 1.012, 1.000 |
| p99 long @0.55 | fifo = edf | tie | 1.000, 1.011, 1.000 |
| p99 long @0.60 | fifo = edf | tie | 0.990, 1.010, 0.990 |
| p99 long @0.65 | fifo = edf | tie | 1.009, 1.019, 1.009 |
| p99 long @0.70 | fifo = edf | tie | 0.968, 1.017, 1.017 |
| p99 long @0.75 | fifo = edf | tie | 1.036, 1.029, 0.972 |
| p99 long @0.80 | fifo = edf | tie | 1.023, 0.988, 1.046 |
| p99 long @0.85 | fifo = edf | inconclusive | 1.059, 1.000, 1.013 |
| p99 long @0.90 | fifo = edf | inconclusive | 1.062, 1.003, 1.093 |
| p99 long @0.95 | fifo = edf | inconclusive | 1.436, 0.933, 1.058 |
| p99 batch @0.50 | fifo = edf | tie | 0.988, 0.988, 1.012 |
| p99 batch @0.55 | fifo = edf | tie | 0.989, 1.022, 1.000 |
| p99 batch @0.60 | fifo = edf | tie | 0.990, 1.010, 0.990 |
| p99 batch @0.65 | fifo = edf | tie | 0.982, 1.009, 1.000 |
| p99 batch @0.70 | fifo = edf | tie | 0.984, 1.017, 1.017 |
| p99 batch @0.75 | fifo = edf | tie | 1.021, 1.035, 0.993 |
| p99 batch @0.80 | fifo = edf | inconclusive | 1.035, 0.965, 1.058 |
| p99 batch @0.85 | fifo = edf | tie | 1.040, 0.996, 0.991 |
| p99 batch @0.90 | fifo = edf | inconclusive | 1.065, 1.018, 1.068 |
| p99 batch @0.95 | fifo = edf | inconclusive | 1.433, 0.960, 1.044 |
| SLO-load | prio = prio_edf | tie | 1.000, 1.000, 1.000 |
| p99 short @0.50 | prio = prio_edf | tie | 1.000, 1.000, 1.000 |
| p99 short @0.55 | prio = prio_edf | tie | 1.024, 0.976, 0.976 |
| p99 short @0.60 | prio = prio_edf | tie | 1.000, 1.000, 1.000 |
| p99 short @0.65 | prio = prio_edf | tie | 1.000, 1.000, 1.000 |
| p99 short @0.70 | prio = prio_edf | tie | 1.000, 1.018, 1.000 |
| p99 short @0.75 | prio = prio_edf | tie | 1.000, 1.000, 1.000 |
| p99 short @0.80 | prio = prio_edf | tie | 1.000, 1.000, 1.000 |
| p99 short @0.85 | prio = prio_edf | tie | 1.014, 1.000, 1.000 |
| p99 short @0.90 | prio = prio_edf | tie | 1.000, 1.000, 1.000 |
| p99 short @0.95 | prio = prio_edf | tie | 1.000, 0.989, 1.000 |
| p99 long @0.50 | prio = prio_edf | tie | 0.988, 1.000, 1.012 |
| p99 long @0.55 | prio = prio_edf | tie | 1.011, 1.000, 0.989 |
| p99 long @0.60 | prio = prio_edf | tie | 1.010, 1.010, 1.000 |
| p99 long @0.65 | prio = prio_edf | tie | 0.973, 1.000, 1.009 |
| p99 long @0.70 | prio = prio_edf | tie | 1.000, 1.008, 1.017 |
| p99 long @0.75 | prio = prio_edf | tie | 0.993, 1.000, 1.022 |
| p99 long @0.80 | prio = prio_edf | tie | 0.976, 0.970, 1.006 |
| p99 long @0.85 | prio = prio_edf | tie | 1.046, 0.985, 1.015 |
| p99 long @0.90 | prio = prio_edf | inconclusive | 0.992, 1.023, 0.935 |
| p99 long @0.95 | prio = prio_edf | inconclusive | 0.962, 0.876, 1.039 |
| p99 batch @0.50 | prio = prio_edf | tie | 1.012, 0.989, 0.989 |
| p99 batch @0.55 | prio = prio_edf | tie | 1.011, 0.979, 0.989 |
| p99 batch @0.60 | prio = prio_edf | tie | 0.981, 0.990, 1.020 |
| p99 batch @0.65 | prio = prio_edf | tie | 0.967, 1.008, 1.009 |
| p99 batch @0.70 | prio = prio_edf | tie | 1.007, 0.979, 1.029 |
| p99 batch @0.75 | prio = prio_edf | inconclusive | 1.023, 1.048, 1.052 |
| p99 batch @0.80 | prio = prio_edf | inconclusive | 0.967, 0.929, 0.983 |
| p99 batch @0.85 | prio = prio_edf | inconclusive | 1.078, 0.979, 1.027 |
| p99 batch @0.90 | prio = prio_edf | inconclusive | 1.011, 1.073, 0.860 |
| p99 batch @0.95 | prio = prio_edf | inconclusive | 0.987, 0.897, 0.906 |
| SLO-load | prio = hinted | tie | 1.000, 1.011, 0.989 |
| p99 short @0.50 | prio = hinted | tie | 1.000, 1.028, 1.028 |
| p99 short @0.55 | prio = hinted | tie | 1.024, 1.000, 1.000 |
| p99 short @0.60 | prio = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.65 | prio = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.70 | prio = hinted | tie | 1.000, 1.018, 1.000 |
| p99 short @0.75 | prio = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.80 | prio = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.85 | prio = hinted | tie | 1.014, 1.000, 1.000 |
| p99 short @0.90 | prio = hinted | tie | 1.012, 1.000, 1.000 |
| p99 short @0.95 | prio = hinted | tie | 1.000, 0.989, 1.000 |
| p99 long @0.50 | prio = hinted | tie | 1.000, 1.012, 1.024 |
| p99 long @0.55 | prio = hinted | tie | 1.000, 1.000, 1.000 |
| p99 long @0.60 | prio = hinted | tie | 1.010, 1.000, 0.990 |
| p99 long @0.65 | prio = hinted | tie | 0.973, 0.982, 1.000 |
| p99 long @0.70 | prio = hinted | tie | 1.000, 1.025, 1.008 |
| p99 long @0.75 | prio = hinted | tie | 1.000, 1.000, 1.007 |
| p99 long @0.80 | prio = hinted | tie | 1.006, 1.000, 1.019 |
| p99 long @0.85 | prio = hinted | tie | 1.041, 1.010, 1.005 |
| p99 long @0.90 | prio = hinted | tie | 1.023, 1.023, 0.989 |
| p99 long @0.95 | prio = hinted | inconclusive | 1.002, 0.931, 1.002 |
| p99 batch @0.50 | prio = hinted | tie | 1.012, 1.011, 0.989 |
| p99 batch @0.55 | prio = hinted | tie | 1.000, 1.000, 0.989 |
| p99 batch @0.60 | prio = hinted | tie | 0.990, 0.981, 1.010 |
| p99 batch @0.65 | prio = hinted | tie | 0.967, 0.975, 1.000 |
| p99 batch @0.70 | prio = hinted | tie | 0.993, 1.028, 1.000 |
| p99 batch @0.75 | prio = hinted | inconclusive | 1.029, 1.042, 1.069 |
| p99 batch @0.80 | prio = hinted | tie | 1.037, 1.004, 1.029 |
| p99 batch @0.85 | prio = hinted | inconclusive | 1.123, 0.965, 0.997 |
| p99 batch @0.90 | prio = hinted | inconclusive | 1.066, 1.137, 0.932 |
| p99 batch @0.95 | prio = hinted | lower | 0.905, 0.825, 0.918 |
| SLO-load | prio_edf = hinted | tie | 1.000, 1.011, 0.989 |
| p99 short @0.50 | prio_edf = hinted | tie | 1.000, 1.028, 1.028 |
| p99 short @0.55 | prio_edf = hinted | tie | 1.000, 1.024, 1.024 |
| p99 short @0.60 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.65 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.70 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.75 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.80 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.85 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.90 | prio_edf = hinted | tie | 1.012, 1.000, 1.000 |
| p99 short @0.95 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 long @0.50 | prio_edf = hinted | tie | 1.012, 1.012, 1.012 |
| p99 long @0.55 | prio_edf = hinted | tie | 0.989, 1.000, 1.011 |
| p99 long @0.60 | prio_edf = hinted | tie | 1.000, 0.990, 0.990 |
| p99 long @0.65 | prio_edf = hinted | tie | 1.000, 0.982, 0.991 |
| p99 long @0.70 | prio_edf = hinted | tie | 1.000, 1.017, 0.992 |
| p99 long @0.75 | prio_edf = hinted | tie | 1.007, 1.000, 0.986 |
| p99 long @0.80 | prio_edf = hinted | tie | 1.031, 1.031, 1.012 |
| p99 long @0.85 | prio_edf = hinted | tie | 0.995, 1.025, 0.990 |
| p99 long @0.90 | prio_edf = hinted | inconclusive | 1.031, 1.000, 1.058 |
| p99 long @0.95 | prio_edf = hinted | inconclusive | 1.042, 1.062, 0.965 |
| p99 batch @0.50 | prio_edf = hinted | tie | 1.000, 1.023, 1.000 |
| p99 batch @0.55 | prio_edf = hinted | tie | 0.989, 1.022, 1.000 |
| p99 batch @0.60 | prio_edf = hinted | tie | 1.010, 0.990, 0.990 |
| p99 batch @0.65 | prio_edf = hinted | tie | 1.000, 0.966, 0.991 |
| p99 batch @0.70 | prio_edf = hinted | inconclusive | 0.986, 1.051, 0.972 |
| p99 batch @0.75 | prio_edf = hinted | tie | 1.006, 0.994, 1.016 |
| p99 batch @0.80 | prio_edf = hinted | inconclusive | 1.072, 1.081, 1.047 |
| p99 batch @0.85 | prio_edf = hinted | tie | 1.041, 0.986, 0.971 |
| p99 batch @0.90 | prio_edf = hinted | higher | 1.055, 1.060, 1.084 |
| p99 batch @0.95 | prio_edf = hinted | inconclusive | 0.917, 0.919, 1.014 |
| SLO-load | fifo+rx = edf+rx | tie | 1.000, 1.013, 1.000 |
| p99 short @0.50 | fifo+rx = edf+rx | tie | 0.974, 1.000, 1.000 |
| p99 short @0.55 | fifo+rx = edf+rx | tie | 1.000, 1.000, 0.978 |
| p99 short @0.60 | fifo+rx = edf+rx | tie | 0.982, 1.000, 1.000 |
| p99 short @0.65 | fifo+rx = edf+rx | tie | 0.984, 1.000, 1.000 |
| p99 short @0.70 | fifo+rx = edf+rx | tie | 0.962, 1.000, 0.987 |
| p99 short @0.75 | fifo+rx = edf+rx | tie | 1.042, 1.000, 0.990 |
| p99 short @0.80 | fifo+rx = edf+rx | inconclusive | 1.000, 1.063, 0.963 |
| p99 short @0.85 | fifo+rx = edf+rx | tie | 1.006, 1.033, 1.017 |
| p99 short @0.90 | fifo+rx = edf+rx | inconclusive | 1.065, 0.920, 1.056 |
| p99 short @0.95 | fifo+rx = edf+rx | higher | 1.299, 1.167, 1.111 |
| p99 long @0.50 | fifo+rx = edf+rx | tie | 0.988, 1.000, 1.012 |
| p99 long @0.55 | fifo+rx = edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 long @0.60 | fifo+rx = edf+rx | tie | 1.000, 1.000, 1.010 |
| p99 long @0.65 | fifo+rx = edf+rx | tie | 0.982, 1.000, 1.000 |
| p99 long @0.70 | fifo+rx = edf+rx | tie | 0.992, 1.000, 1.000 |
| p99 long @0.75 | fifo+rx = edf+rx | tie | 1.028, 1.007, 1.000 |
| p99 long @0.80 | fifo+rx = edf+rx | inconclusive | 1.011, 1.076, 0.973 |
| p99 long @0.85 | fifo+rx = edf+rx | tie | 1.013, 1.013, 1.018 |
| p99 long @0.90 | fifo+rx = edf+rx | inconclusive | 1.050, 0.930, 1.048 |
| p99 long @0.95 | fifo+rx = edf+rx | higher | 1.266, 1.164, 1.120 |
| p99 batch @0.50 | fifo+rx = edf+rx | tie | 0.988, 1.000, 1.012 |
| p99 batch @0.55 | fifo+rx = edf+rx | tie | 1.000, 1.011, 0.968 |
| p99 batch @0.60 | fifo+rx = edf+rx | tie | 0.971, 1.000, 1.010 |
| p99 batch @0.65 | fifo+rx = edf+rx | tie | 0.991, 1.009, 1.019 |
| p99 batch @0.70 | fifo+rx = edf+rx | tie | 0.968, 0.984, 1.008 |
| p99 batch @0.75 | fifo+rx = edf+rx | tie | 1.021, 1.007, 0.972 |
| p99 batch @0.80 | fifo+rx = edf+rx | inconclusive | 0.994, 1.065, 0.973 |
| p99 batch @0.85 | fifo+rx = edf+rx | tie | 1.004, 1.026, 1.027 |
| p99 batch @0.90 | fifo+rx = edf+rx | inconclusive | 1.059, 0.919, 1.029 |
| p99 batch @0.95 | fifo+rx = edf+rx | higher | 1.281, 1.154, 1.093 |
| SLO-load | prio+rx = prio_edf+rx | tie | 1.000, 0.989, 1.000 |
| p99 short @0.50 | prio+rx = prio_edf+rx | tie | 1.029, 1.000, 1.029 |
| p99 short @0.55 | prio+rx = prio_edf+rx | tie | 0.976, 1.000, 1.000 |
| p99 short @0.60 | prio+rx = prio_edf+rx | tie | 1.022, 1.022, 1.000 |
| p99 short @0.65 | prio+rx = prio_edf+rx | tie | 1.000, 0.981, 1.000 |
| p99 short @0.70 | prio+rx = prio_edf+rx | tie | 1.000, 1.000, 0.982 |
| p99 short @0.75 | prio+rx = prio_edf+rx | tie | 1.017, 1.000, 1.000 |
| p99 short @0.80 | prio+rx = prio_edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.85 | prio+rx = prio_edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.90 | prio+rx = prio_edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.95 | prio+rx = prio_edf+rx | tie | 1.015, 1.000, 1.000 |
| p99 long @0.50 | prio+rx = prio_edf+rx | tie | 1.012, 0.988, 1.000 |
| p99 long @0.55 | prio+rx = prio_edf+rx | tie | 1.000, 1.011, 0.978 |
| p99 long @0.60 | prio+rx = prio_edf+rx | tie | 1.020, 1.010, 1.010 |
| p99 long @0.65 | prio+rx = prio_edf+rx | tie | 1.000, 0.991, 0.991 |
| p99 long @0.70 | prio+rx = prio_edf+rx | tie | 1.033, 1.025, 0.983 |
| p99 long @0.75 | prio+rx = prio_edf+rx | tie | 1.007, 1.015, 1.023 |
| p99 long @0.80 | prio+rx = prio_edf+rx | tie | 1.025, 1.000, 1.000 |
| p99 long @0.85 | prio+rx = prio_edf+rx | tie | 1.000, 0.990, 1.020 |
| p99 long @0.90 | prio+rx = prio_edf+rx | tie | 0.956, 1.008, 1.034 |
| p99 long @0.95 | prio+rx = prio_edf+rx | inconclusive | 1.119, 1.016, 0.888 |
| p99 batch @0.50 | prio+rx = prio_edf+rx | tie | 1.011, 0.989, 1.000 |
| p99 batch @0.55 | prio+rx = prio_edf+rx | tie | 1.021, 1.021, 1.000 |
| p99 batch @0.60 | prio+rx = prio_edf+rx | tie | 1.029, 1.010, 1.000 |
| p99 batch @0.65 | prio+rx = prio_edf+rx | tie | 1.026, 0.975, 0.992 |
| p99 batch @0.70 | prio+rx = prio_edf+rx | inconclusive | 1.013, 1.041, 0.934 |
| p99 batch @0.75 | prio+rx = prio_edf+rx | inconclusive | 1.000, 1.011, 1.058 |
| p99 batch @0.80 | prio+rx = prio_edf+rx | inconclusive | 1.078, 1.024, 0.954 |
| p99 batch @0.85 | prio+rx = prio_edf+rx | inconclusive | 0.950, 0.960, 1.087 |
| p99 batch @0.90 | prio+rx = prio_edf+rx | inconclusive | 0.882, 1.026, 1.111 |
| p99 batch @0.95 | prio+rx = prio_edf+rx | inconclusive | 1.279, 0.861, 0.739 |
| SLO-load | prio+rx = hinted+rx | tie | 0.989, 1.000, 0.989 |
| p99 short @0.50 | prio+rx = hinted+rx | tie | 1.029, 1.000, 1.000 |
| p99 short @0.55 | prio+rx = hinted+rx | tie | 1.024, 1.000, 1.000 |
| p99 short @0.60 | prio+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.65 | prio+rx = hinted+rx | tie | 1.000, 0.981, 1.020 |
| p99 short @0.70 | prio+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.75 | prio+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.80 | prio+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.85 | prio+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.90 | prio+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.95 | prio+rx = hinted+rx | tie | 1.015, 1.000, 1.000 |
| p99 long @0.50 | prio+rx = hinted+rx | tie | 1.000, 1.000, 0.988 |
| p99 long @0.55 | prio+rx = hinted+rx | tie | 1.011, 1.011, 0.978 |
| p99 long @0.60 | prio+rx = hinted+rx | tie | 1.020, 1.010, 1.010 |
| p99 long @0.65 | prio+rx = hinted+rx | tie | 1.009, 1.000, 1.009 |
| p99 long @0.70 | prio+rx = hinted+rx | tie | 0.992, 1.008, 1.000 |
| p99 long @0.75 | prio+rx = hinted+rx | tie | 1.022, 1.022, 1.038 |
| p99 long @0.80 | prio+rx = hinted+rx | tie | 1.038, 0.988, 0.976 |
| p99 long @0.85 | prio+rx = hinted+rx | tie | 1.015, 1.005, 1.041 |
| p99 long @0.90 | prio+rx = hinted+rx | inconclusive | 0.996, 1.068, 1.045 |
| p99 long @0.95 | prio+rx = hinted+rx | inconclusive | 1.117, 1.014, 0.963 |
| p99 batch @0.50 | prio+rx = hinted+rx | tie | 1.000, 1.023, 0.977 |
| p99 batch @0.55 | prio+rx = hinted+rx | tie | 1.032, 1.011, 0.969 |
| p99 batch @0.60 | prio+rx = hinted+rx | tie | 1.029, 1.010, 1.000 |
| p99 batch @0.65 | prio+rx = hinted+rx | tie | 1.034, 1.025, 1.008 |
| p99 batch @0.70 | prio+rx = hinted+rx | tie | 0.993, 1.014, 0.974 |
| p99 batch @0.75 | prio+rx = hinted+rx | inconclusive | 1.011, 1.021, 1.129 |
| p99 batch @0.80 | prio+rx = hinted+rx | inconclusive | 1.078, 0.976, 0.935 |
| p99 batch @0.85 | prio+rx = hinted+rx | inconclusive | 1.013, 1.003, 1.136 |
| p99 batch @0.90 | prio+rx = hinted+rx | inconclusive | 1.071, 1.239, 1.029 |
| p99 batch @0.95 | prio+rx = hinted+rx | inconclusive | 1.163, 1.026, 0.813 |
| SLO-load | prio_edf+rx = hinted+rx | tie | 0.989, 1.011, 0.989 |
| p99 short @0.50 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 0.972 |
| p99 short @0.55 | prio_edf+rx = hinted+rx | tie | 1.050, 1.000, 1.000 |
| p99 short @0.60 | prio_edf+rx = hinted+rx | tie | 0.979, 0.979, 1.000 |
| p99 short @0.65 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.020 |
| p99 short @0.70 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.018 |
| p99 short @0.75 | prio_edf+rx = hinted+rx | tie | 0.983, 1.000, 1.000 |
| p99 short @0.80 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.85 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.90 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.95 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 long @0.50 | prio_edf+rx = hinted+rx | tie | 0.988, 1.012, 0.988 |
| p99 long @0.55 | prio_edf+rx = hinted+rx | tie | 1.011, 1.000, 1.000 |
| p99 long @0.60 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 long @0.65 | prio_edf+rx = hinted+rx | tie | 1.009, 1.009, 1.019 |
| p99 long @0.70 | prio_edf+rx = hinted+rx | tie | 0.960, 0.984, 1.017 |
| p99 long @0.75 | prio_edf+rx = hinted+rx | tie | 1.014, 1.007, 1.015 |
| p99 long @0.80 | prio_edf+rx = hinted+rx | tie | 1.012, 0.988, 0.976 |
| p99 long @0.85 | prio_edf+rx = hinted+rx | tie | 1.015, 1.015, 1.020 |
| p99 long @0.90 | prio_edf+rx = hinted+rx | inconclusive | 1.042, 1.060, 1.011 |
| p99 long @0.95 | prio_edf+rx = hinted+rx | inconclusive | 0.998, 0.998, 1.084 |
| p99 batch @0.50 | prio_edf+rx = hinted+rx | tie | 0.989, 1.034, 0.977 |
| p99 batch @0.55 | prio_edf+rx = hinted+rx | tie | 1.010, 0.990, 0.969 |
| p99 batch @0.60 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 batch @0.65 | prio_edf+rx = hinted+rx | inconclusive | 1.008, 1.051, 1.017 |
| p99 batch @0.70 | prio_edf+rx = hinted+rx | tie | 0.980, 0.974, 1.043 |
| p99 batch @0.75 | prio_edf+rx = hinted+rx | inconclusive | 1.011, 1.011, 1.066 |
| p99 batch @0.80 | prio_edf+rx = hinted+rx | tie | 1.000, 0.954, 0.980 |
| p99 batch @0.85 | prio_edf+rx = hinted+rx | inconclusive | 1.066, 1.045, 1.046 |
| p99 batch @0.90 | prio_edf+rx = hinted+rx | inconclusive | 1.214, 1.208, 0.926 |
| p99 batch @0.95 | prio_edf+rx = hinted+rx | inconclusive | 0.909, 1.192, 1.100 |

A/A noise range on SLO-load: none (no pair called different). On p99: x1.084 at 0.90, x1.299 at 0.95.

## T2: rho = 0.80

Medians of repeats: p99 and mean latency (us), served = answered / sent.

| config | short p99 | short mean | short served | long p99 | long mean | long served | batch p99 | batch mean | batch served |
|---|---|---|---|---|---|---|---|---|---|
| fifo | 125 | 26.4 | 100.00% | 171 | 71.3 | 100.00% | 172 | 71.4 | 100.00% |
| prio | 68 | 22.6 | 100.00% | 165 | 71.1 | 100.00% | 245 | 75.4 | 100.00% |
| prio_edf | 68 | 22.5 | 100.00% | 161 | 70.8 | 100.00% | 236 | 74.8 | 100.00% |
| hinted | 68 | 22.7 | 100.00% | 165 | 71.3 | 100.00% | 254 | 75.8 | 100.00% |
| edf | 130 | 26.7 | 100.00% | 175 | 71.7 | 100.00% | 177 | 71.6 | 100.00% |
| fifo+rx | 128 | 26.7 | 100.00% | 174 | 71.7 | 100.00% | 176 | 71.8 | 100.00% |
| prio+rx | 62 | 21.9 | 100.00% | 163 | 71.1 | 100.00% | 255 | 76.1 | 100.00% |
| prio_edf+rx | 62 | 21.9 | 100.00% | 164 | 71.2 | 100.00% | 261 | 76.2 | 100.00% |
| hinted+rx | 62 | 21.9 | 100.00% | 161 | 71.1 | 100.00% | 249 | 76.0 | 100.00% |
| edf+rx | 130 | 26.6 | 100.00% | 177 | 71.6 | 100.00% | 177 | 71.7 | 100.00% |

## T2: rho = 0.90

Medians of repeats: p99 and mean latency (us), served = answered / sent.

| config | short p99 | short mean | short served | long p99 | long mean | long served | batch p99 | batch mean | batch served |
|---|---|---|---|---|---|---|---|---|---|
| fifo | 278 | 50.9 | 100.00% | 324 | 95.8 | 100.00% | 325 | 95.7 | 100.00% |
| prio | 80 | 31.8 | 100.00% | 262 | 90.0 | 100.00% | 672 | 120.3 | 100.00% |
| prio_edf | 80 | 31.8 | 100.00% | 259 | 90.0 | 100.00% | 669 | 119.6 | 100.00% |
| hinted | 80 | 32.0 | 100.00% | 268 | 90.9 | 100.00% | 725 | 123.6 | 100.00% |
| edf | 298 | 52.5 | 100.00% | 344 | 97.6 | 100.00% | 344 | 97.6 | 100.00% |
| fifo+rx | 277 | 51.5 | 100.00% | 322 | 96.4 | 100.00% | 323 | 96.3 | 100.00% |
| prio+rx | 64 | 29.0 | 100.00% | 265 | 90.0 | 100.00% | 746 | 126.0 | 100.00% |
| prio_edf+rx | 64 | 28.9 | 100.00% | 265 | 90.0 | 100.00% | 718 | 125.9 | 100.00% |
| hinted+rx | 64 | 29.1 | 100.00% | 277 | 91.1 | 100.00% | 857 | 133.3 | 100.00% |
| edf+rx | 287 | 52.6 | 100.00% | 331 | 97.7 | 100.00% | 331 | 97.8 | 100.00% |

## Secondary: each kind's p99 per sweep level, paired rule

H = higher p99 (worse), L = lower, T = tie, I = inconclusive; * = noise-limited.

| comparison | kind | 0.50 | 0.55 | 0.60 | 0.65 | 0.70 | 0.75 | 0.80 | 0.85 | 0.90 | 0.95 | 1.00 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fifo+rx vs fifo fifo | short | T | T | T | T | T | T | I | T | I | I | - |
| fifo+rx vs fifo fifo | long | T | T | T | T | T | T | T | T | I | I | - |
| fifo+rx vs fifo fifo | batch | T | T | T | T | T | T | I | T | I | I | - |
| fifo+rx vs plain fifo | short | T | T | T | T | T | T | I | T | I | I | - |
| fifo+rx vs plain fifo | long | T | T | T | T | T | T | T | T | I | I | - |
| fifo+rx vs plain fifo | batch | T | T | T | T | T | T | I | T | I | I | - |
| prio vs fifo fifo | short | L | L | L | L | L | L | L | L | L | L | - |
| prio vs fifo fifo | long | T | T | T | T | T | I | I | L | L | L | - |
| prio vs fifo fifo | batch | I | I | I | H | H | H | H | H | H | H | - |
| prio+rx vs fifo fifo | short | L | L | L | L | L | L | L | L | L | L | - |
| prio+rx vs fifo fifo | long | T | T | T | T | T | I | I | L | L | L | - |
| prio+rx vs fifo fifo | batch | I | I | I | H | H | H | H | H | H | H | - |
| prio+rx vs plain prio | short | T | T | T | T | T | L | L | L | L | L | - |
| prio+rx vs plain prio | long | T | T | T | T | T | T | T | T | I | I | - |
| prio+rx vs plain prio | batch | T | T | T | T | I | I | I | I | I | I | - |
| prio_edf vs fifo fifo | short | L | L | L | L | L | L | L | L | L | L | - |
| prio_edf vs fifo fifo | long | T | T | T | T | T | T | L | L | L | L | - |
| prio_edf vs fifo fifo | batch | T | T | I | H | H | H | H | H | H | H | - |
| prio_edf vs rung below prio | short | T | T | T | T | T | T | T | T | T | T | - |
| prio_edf vs rung below prio | long | T | T | T | T | T | T | T | T | I | I | - |
| prio_edf vs rung below prio | batch | T | T | T | T | T | I | I | I | I | I | - |
| prio_edf+rx vs fifo fifo | short | L | L | L | L | L | L | L | L | L | L | - |
| prio_edf+rx vs fifo fifo | long | T | T | T | T | T | I | I | L | L | L | - |
| prio_edf+rx vs fifo fifo | batch | I | I | H | H | H | H | H | H | H | H | - |
| prio_edf+rx vs plain prio_edf | short | T | T | T | T | I | I | L | L | L | L | - |
| prio_edf+rx vs plain prio_edf | long | T | T | T | T | T | T | T | T | I | I | - |
| prio_edf+rx vs plain prio_edf | batch | T | T | T | T | I | I | H | I | I | I | - |
| hinted vs fifo fifo | short | L | L | L | L | L | L | L | L | L | L | - |
| hinted vs fifo fifo | long | T | T | T | T | T | T | I | L | L | L | - |
| hinted vs fifo fifo | batch | T | I | T | H | H | H | H | H | H | H | - |
| hinted vs rung below prio_edf | short | T | T | T | T | T | T | T | T | T | T | - |
| hinted vs rung below prio_edf | long | T | T | T | T | T | T | T | T | I | I | - |
| hinted vs rung below prio_edf | batch | T | T | T | T | I | T | I | T | H* | I | - |
| hinted+rx vs fifo fifo | short | L | L | L | L | L | L | L | L | L | L | - |
| hinted+rx vs fifo fifo | long | T | T | T | T | T | T | I | L | L | L | - |
| hinted+rx vs fifo fifo | batch | I | I | H | H | H | H | H | H | H | H | - |
| hinted+rx vs plain hinted | short | I | T | T | T | T | L | L | L | L | L | - |
| hinted+rx vs plain hinted | long | T | T | T | T | T | T | T | T | T | I | - |
| hinted+rx vs plain hinted | batch | T | T | T | I | I | I | T | I | H | H | - |
| edf vs fifo fifo | short | T | T | T | T | T | T | I | I | I | I | - |
| edf vs fifo fifo | long | T | T | T | T | T | T | T | I | I | I | - |
| edf vs fifo fifo | batch | T | T | T | T | T | T | I | T | I | I | - |
| edf+rx vs fifo fifo | short | T | T | T | T | T | T | I | I | I | H* | - |
| edf+rx vs fifo fifo | long | T | T | T | T | T | T | I | T | T | H* | - |
| edf+rx vs fifo fifo | batch | T | T | T | T | T | T | I | T | I | H* | - |
| edf+rx vs plain edf | short | T | T | T | T | T | T | I | T | I | I | - |
| edf+rx vs plain edf | long | T | T | T | T | T | T | I | T | I | I | - |
| edf+rx vs plain edf | batch | T | T | T | T | T | T | I | T | I | I | - |

## Collapsed or failed levels (counted as failures)

| config | repeat | phase | rho | what |
|---|---|---|---|---|
| edf | 0 | search | 1.00 | collapse |
| edf | 0 | sweep | 1.00 | collapse |
| edf | 1 | search | 1.00 | collapse |
| edf | 1 | sweep | 1.00 | collapse |
| edf | 2 | search | 1.00 | collapse |
| edf | 2 | sweep | 1.00 | collapse |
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
| prio_edf+rx | 0 | search | 1.00 | collapse |
| prio_edf+rx | 0 | sweep | 1.00 | collapse |
| prio_edf+rx | 1 | search | 1.00 | collapse |
| prio_edf+rx | 1 | sweep | 1.00 | collapse |
| prio_edf+rx | 2 | search | 1.00 | collapse |
| prio_edf+rx | 2 | sweep | 1.00 | collapse |

## Errored cell attempts (rerun; kept for the record)

| cell | attempt | error |
|---|---|---|
| search:cores6:edf:r0 | 1 | server: command failed (255): nohup bash -c 'cd ~/caladan && exec ./apps/loadgen/target/release/loadgen 192.168.1.1:5000 |

## F3: served fraction per class and the overflow list (class-cores6, rho >= 0.9)

Median of repeats. rq_overflow / hinted_overflow: threads readied into the overflow list during the level (the 32-slot ring was full).

| config | rho | HIGH served | NORMAL served | LOW served | rq_overflow | hinted_overflow |
|---|---|---|---|---|---|---|
| fifo | 0.90 | 1.000 | 1.000 | 1.000 | 2108 | 1692 |
| fifo | 0.95 | 1.000 | 1.000 | 1.000 | 36078 | 28926 |
| fifo | 1.00 | 0.981 | 0.981 | 0.980 | 749723 | 599541 |
| prio | 0.90 | 1.000 | 1.000 | 1.000 | 578 | 452 |
| prio | 0.95 | 1.000 | 1.000 | 1.000 | 3048 | 2445 |
| prio | 1.00 | 0.977 | 0.976 | 0.977 | 671176 | 536927 |
| prio_edf | 0.90 | 1.000 | 1.000 | 1.000 | 211 | 160 |
| prio_edf | 0.95 | 1.000 | 1.000 | 1.000 | 1560 | 1299 |
| prio_edf | 1.00 | 0.976 | 0.976 | 0.976 | 674335 | 539258 |
| hinted | 0.90 | 1.000 | 1.000 | 1.000 | 193 | 143 |
| hinted | 0.95 | 1.000 | 1.000 | 1.000 | 2436 | 1911 |
| hinted | 1.00 | 0.975 | 0.975 | 0.974 | 687112 | 548807 |
| edf | 0.90 | 1.000 | 1.000 | 1.000 | 2285 | 1842 |
| edf | 0.95 | 1.000 | 1.000 | 1.000 | 30957 | 24747 |
| edf | 1.00 | 0.977 | 0.977 | 0.977 | 842323 | 673909 |
| fifo+rx | 0.90 | 1.000 | 1.000 | 1.000 | 3160 | 2565 |
| fifo+rx | 0.95 | 1.000 | 1.000 | 1.000 | 43078 | 34535 |
| fifo+rx | 1.00 | 0.978 | 0.978 | 0.978 | 810718 | 646721 |
| prio+rx | 0.90 | 1.000 | 1.000 | 1.000 | 269 | 214 |
| prio+rx | 0.95 | 1.000 | 1.000 | 1.000 | 4375 | 3528 |
| prio+rx | 1.00 | 0.975 | 0.975 | 0.974 | 705142 | 563219 |
| prio_edf+rx | 0.90 | 1.000 | 1.000 | 1.000 | 379 | 298 |
| prio_edf+rx | 0.95 | 1.000 | 1.000 | 1.000 | 4592 | 3637 |
| prio_edf+rx | 1.00 | 0.974 | 0.974 | 0.974 | 691867 | 552411 |
| hinted+rx | 0.90 | 1.000 | 1.000 | 1.000 | 399 | 325 |
| hinted+rx | 0.95 | 1.000 | 1.000 | 1.000 | 3434 | 2734 |
| hinted+rx | 1.00 | 0.975 | 0.975 | 0.974 | 770519 | 615925 |
| edf+rx | 0.90 | 1.000 | 1.000 | 1.000 | 1390 | 1125 |
| edf+rx | 0.95 | 1.000 | 1.000 | 1.000 | 49310 | 39393 |
| edf+rx | 1.00 | 0.976 | 0.976 | 0.976 | 876262 | 700313 |

## Node pairs

Pairs per repeat: r0: B; r1: B; r2: B.
