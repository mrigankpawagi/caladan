# class, session main, variant cores2

Class alone, three classes: short HIGH, long NORMAL, batch LOW (batch = long but for its class)

Kinds: short 5 us, weight 0.7, hint HIGH:-:-, SLO 100 us; long 50 us, weight 0.2, hint NORMAL:-:-, SLO 550 us; batch 50 us, weight 0.1, hint LOW:-:-, SLO 550 us.
Server cores: 2; connections: 64.

## T1: SLO-load

Per repeat (search, DESIGN.md 8.1); median; binding kind (the kind beyond its SLO at the lowest failing level). Verdicts by the paired rule (ratios this / other per repeat).

| config | median | per repeat | binding | vs fifo | vs rung below | vs plain |
|---|---|---|---|---|---|---|
| fifo | 0.52 | 0.50, 0.52, 0.52 | short |  |  |  |
| fifo+rx | 0.52 | 0.51, 0.52, 0.52 | short | tie fifo (1.020, 1.000, 1.000) |  | tie fifo (1.020, 1.000, 1.000) |
| prio | 0.75 | 0.75, 0.74, 0.75 | batch | higher fifo (1.500, 1.423, 1.442) |  |  |
| prio+rx | 0.75 | 0.75, 0.75, 0.75 | batch | higher fifo (1.500, 1.442, 1.442) |  | tie prio (1.000, 1.014, 1.000) |
| prio_edf | 0.74 | 0.74, 0.74, 0.75 | batch | higher fifo (1.480, 1.423, 1.442) | tie prio (0.987, 1.000, 1.000) |  |
| prio_edf+rx | 0.74 | 0.75, 0.74, 0.74 | batch | higher fifo (1.500, 1.423, 1.423) |  | tie prio_edf (1.014, 1.000, 0.987) |
| hinted | 0.75 | 0.75, 0.76, 0.75 | batch | higher fifo (1.500, 1.462, 1.442) | tie prio_edf (1.014, 1.027, 1.000) |  |
| hinted+rx | 0.75 | 0.75, 0.75, 0.76 | batch | higher fifo (1.500, 1.442, 1.462) |  | tie hinted (1.000, 0.987, 1.013) |
| edf | 0.51 | 0.51, 0.50, 0.51 | short | tie fifo (1.020, 0.962, 0.981) |  |  |
| edf+rx | 0.51 | 0.52, 0.51, 0.51 | short | tie fifo (1.040, 0.981, 0.981) |  | tie edf (1.020, 1.020, 1.000) |

## T4: A/A pairs (identical by construction)

| metric | pair | verdict | ratios |
|---|---|---|---|
| SLO-load | fifo = edf | tie | 1.020, 0.962, 0.981 |
| p99 short @0.50 | fifo = edf | tie | 1.021, 1.021, 1.000 |
| p99 short @0.55 | fifo = edf | tie | 0.956, 1.000, 1.037 |
| p99 short @0.60 | fifo = edf | tie | 0.969, 0.992, 1.040 |
| p99 short @0.65 | fifo = edf | tie | 0.955, 1.033, 1.041 |
| p99 short @0.70 | fifo = edf | tie | 0.989, 0.979, 0.989 |
| p99 short @0.75 | fifo = edf | tie | 0.995, 0.969, 0.987 |
| p99 short @0.80 | fifo = edf | inconclusive | 1.003, 0.923, 0.993 |
| p99 short @0.85 | fifo = edf | inconclusive | 0.928, 0.962, 1.082 |
| p99 short @0.90 | fifo = edf | inconclusive | 1.005, 1.024, 0.889 |
| p99 short @0.95 | fifo = edf | higher | 1.286, 1.362, 1.514 |
| p99 long @0.50 | fifo = edf | tie | 1.022, 1.021, 1.014 |
| p99 long @0.55 | fifo = edf | tie | 0.981, 1.013, 1.019 |
| p99 long @0.60 | fifo = edf | tie | 1.011, 0.978, 1.012 |
| p99 long @0.65 | fifo = edf | inconclusive | 0.943, 1.046, 1.026 |
| p99 long @0.70 | fifo = edf | tie | 0.974, 1.013, 0.996 |
| p99 long @0.75 | fifo = edf | tie | 0.989, 0.974, 1.004 |
| p99 long @0.80 | fifo = edf | inconclusive | 1.009, 0.927, 0.976 |
| p99 long @0.85 | fifo = edf | inconclusive | 0.941, 0.975, 1.092 |
| p99 long @0.90 | fifo = edf | inconclusive | 1.016, 1.009, 0.905 |
| p99 long @0.95 | fifo = edf | higher | 1.297, 1.356, 1.574 |
| p99 batch @0.50 | fifo = edf | tie | 1.029, 1.021, 1.000 |
| p99 batch @0.55 | fifo = edf | tie | 0.988, 1.000, 1.026 |
| p99 batch @0.60 | fifo = edf | tie | 0.972, 0.989, 1.011 |
| p99 batch @0.65 | fifo = edf | inconclusive | 0.937, 1.005, 1.047 |
| p99 batch @0.70 | fifo = edf | tie | 1.000, 0.975, 0.991 |
| p99 batch @0.75 | fifo = edf | tie | 1.000, 0.959, 1.023 |
| p99 batch @0.80 | fifo = edf | inconclusive | 0.986, 0.929, 0.991 |
| p99 batch @0.85 | fifo = edf | inconclusive | 0.927, 0.944, 1.121 |
| p99 batch @0.90 | fifo = edf | inconclusive | 0.999, 1.024, 0.914 |
| p99 batch @0.95 | fifo = edf | higher | 1.298, 1.374, 1.558 |
| SLO-load | prio = prio_edf | tie | 0.987, 1.000, 1.000 |
| p99 short @0.50 | prio = prio_edf | tie | 1.000, 1.000, 1.000 |
| p99 short @0.55 | prio = prio_edf | tie | 1.016, 1.000, 1.000 |
| p99 short @0.60 | prio = prio_edf | tie | 1.000, 1.000, 1.015 |
| p99 short @0.65 | prio = prio_edf | tie | 1.000, 1.000, 1.000 |
| p99 short @0.70 | prio = prio_edf | tie | 1.000, 1.000, 1.000 |
| p99 short @0.75 | prio = prio_edf | tie | 1.013, 1.000, 1.000 |
| p99 short @0.80 | prio = prio_edf | tie | 1.000, 1.000, 1.000 |
| p99 short @0.85 | prio = prio_edf | tie | 0.988, 1.000, 0.988 |
| p99 short @0.90 | prio = prio_edf | tie | 0.988, 1.000, 1.000 |
| p99 short @0.95 | prio = prio_edf | inconclusive | 1.456, 0.452, 2.130 |
| p99 long @0.50 | prio = prio_edf | tie | 1.022, 1.007, 1.000 |
| p99 long @0.55 | prio = prio_edf | tie | 0.993, 0.961, 0.993 |
| p99 long @0.60 | prio = prio_edf | tie | 0.988, 1.025, 0.982 |
| p99 long @0.65 | prio = prio_edf | tie | 1.011, 1.011, 0.989 |
| p99 long @0.70 | prio = prio_edf | tie | 1.020, 1.005, 1.000 |
| p99 long @0.75 | prio = prio_edf | tie | 1.000, 0.973, 0.969 |
| p99 long @0.80 | prio = prio_edf | tie | 1.024, 1.049, 1.020 |
| p99 long @0.85 | prio = prio_edf | inconclusive | 1.007, 0.980, 1.071 |
| p99 long @0.90 | prio = prio_edf | inconclusive | 0.950, 0.994, 0.939 |
| p99 long @0.95 | prio = prio_edf | inconclusive | 0.998, 0.893, 1.330 |
| p99 batch @0.50 | prio = prio_edf | tie | 1.000, 1.017, 1.034 |
| p99 batch @0.55 | prio = prio_edf | tie | 1.005, 0.953, 1.024 |
| p99 batch @0.60 | prio = prio_edf | inconclusive | 0.977, 0.912, 1.036 |
| p99 batch @0.65 | prio = prio_edf | inconclusive | 1.000, 0.997, 1.056 |
| p99 batch @0.70 | prio = prio_edf | inconclusive | 1.078, 1.022, 1.065 |
| p99 batch @0.75 | prio = prio_edf | inconclusive | 1.008, 1.025, 1.055 |
| p99 batch @0.80 | prio = prio_edf | inconclusive | 1.068, 1.022, 1.061 |
| p99 batch @0.85 | prio = prio_edf | inconclusive | 0.884, 0.950, 1.173 |
| p99 batch @0.90 | prio = prio_edf | inconclusive | 1.034, 1.042, 0.858 |
| p99 batch @0.95 | prio = prio_edf | inconclusive | 1.230, 0.743, 1.120 |
| SLO-load | prio = hinted | tie | 1.000, 1.027, 1.000 |
| p99 short @0.50 | prio = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.55 | prio = hinted | tie | 1.000, 1.016, 1.000 |
| p99 short @0.60 | prio = hinted | tie | 0.985, 1.015, 1.015 |
| p99 short @0.65 | prio = hinted | tie | 1.000, 0.986, 1.000 |
| p99 short @0.70 | prio = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.75 | prio = hinted | tie | 1.013, 1.000, 1.000 |
| p99 short @0.80 | prio = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.85 | prio = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.90 | prio = hinted | tie | 0.988, 1.000, 1.000 |
| p99 short @0.95 | prio = hinted | higher | 6.367, 1.688, 2.697 |
| p99 long @0.50 | prio = hinted | tie | 1.015, 1.015, 1.037 |
| p99 long @0.55 | prio = hinted | tie | 1.000, 0.974, 0.987 |
| p99 long @0.60 | prio = hinted | tie | 0.988, 1.012, 1.018 |
| p99 long @0.65 | prio = hinted | tie | 0.994, 0.978, 1.006 |
| p99 long @0.70 | prio = hinted | tie | 1.046, 0.960, 1.000 |
| p99 long @0.75 | prio = hinted | tie | 1.018, 0.978, 0.952 |
| p99 long @0.80 | prio = hinted | tie | 1.024, 1.045, 1.012 |
| p99 long @0.85 | prio = hinted | tie | 1.007, 1.007, 1.032 |
| p99 long @0.90 | prio = hinted | inconclusive | 0.947, 1.003, 0.928 |
| p99 long @0.95 | prio = hinted | higher | 1.567, 1.168, 1.297 |
| p99 batch @0.50 | prio = hinted | inconclusive | 1.005, 1.070, 1.011 |
| p99 batch @0.55 | prio = hinted | tie | 0.995, 0.991, 1.014 |
| p99 batch @0.60 | prio = hinted | tie | 1.027, 0.973, 1.024 |
| p99 batch @0.65 | prio = hinted | inconclusive | 1.010, 0.922, 0.997 |
| p99 batch @0.70 | prio = hinted | inconclusive | 1.056, 0.963, 1.010 |
| p99 batch @0.75 | prio = hinted | inconclusive | 1.052, 0.890, 1.002 |
| p99 batch @0.80 | prio = hinted | inconclusive | 1.148, 1.020, 1.087 |
| p99 batch @0.85 | prio = hinted | inconclusive | 1.009, 0.979, 1.109 |
| p99 batch @0.90 | prio = hinted | lower | 0.911, 0.896, 0.882 |
| p99 batch @0.95 | prio = hinted | higher | 1.428, 1.077, 1.153 |
| SLO-load | prio_edf = hinted | tie | 1.014, 1.027, 1.000 |
| p99 short @0.50 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.55 | prio_edf = hinted | tie | 0.985, 1.016, 1.000 |
| p99 short @0.60 | prio_edf = hinted | tie | 0.985, 1.015, 1.000 |
| p99 short @0.65 | prio_edf = hinted | tie | 1.000, 0.986, 1.000 |
| p99 short @0.70 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.75 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.80 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.85 | prio_edf = hinted | tie | 1.012, 1.000, 1.012 |
| p99 short @0.90 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.95 | prio_edf = hinted | higher | 4.374, 3.733, 1.266 |
| p99 long @0.50 | prio_edf = hinted | tie | 0.993, 1.007, 1.037 |
| p99 long @0.55 | prio_edf = hinted | tie | 1.007, 1.014, 0.993 |
| p99 long @0.60 | prio_edf = hinted | tie | 1.000, 0.988, 1.037 |
| p99 long @0.65 | prio_edf = hinted | tie | 0.983, 0.967, 1.017 |
| p99 long @0.70 | prio_edf = hinted | tie | 1.025, 0.955, 1.000 |
| p99 long @0.75 | prio_edf = hinted | tie | 1.018, 1.005, 0.982 |
| p99 long @0.80 | prio_edf = hinted | tie | 1.000, 0.996, 0.992 |
| p99 long @0.85 | prio_edf = hinted | tie | 1.000, 1.028, 0.964 |
| p99 long @0.90 | prio_edf = hinted | tie | 0.997, 1.009, 0.988 |
| p99 long @0.95 | prio_edf = hinted | inconclusive | 1.571, 1.308, 0.975 |
| p99 batch @0.50 | prio_edf = hinted | inconclusive | 1.005, 1.051, 0.978 |
| p99 batch @0.55 | prio_edf = hinted | tie | 0.990, 1.040, 0.991 |
| p99 batch @0.60 | prio_edf = hinted | inconclusive | 1.052, 1.068, 0.988 |
| p99 batch @0.65 | prio_edf = hinted | inconclusive | 1.010, 0.925, 0.943 |
| p99 batch @0.70 | prio_edf = hinted | inconclusive | 0.980, 0.942, 0.949 |
| p99 batch @0.75 | prio_edf = hinted | inconclusive | 1.044, 0.869, 0.950 |
| p99 batch @0.80 | prio_edf = hinted | inconclusive | 1.075, 0.997, 1.024 |
| p99 batch @0.85 | prio_edf = hinted | inconclusive | 1.141, 1.030, 0.946 |
| p99 batch @0.90 | prio_edf = hinted | inconclusive | 0.881, 0.860, 1.028 |
| p99 batch @0.95 | prio_edf = hinted | inconclusive | 1.161, 1.451, 1.029 |
| SLO-load | fifo+rx = edf+rx | tie | 1.020, 0.981, 0.981 |
| p99 short @0.50 | fifo+rx = edf+rx | tie | 1.000, 0.990, 0.968 |
| p99 short @0.55 | fifo+rx = edf+rx | tie | 1.018, 0.982, 0.955 |
| p99 short @0.60 | fifo+rx = edf+rx | tie | 1.000, 0.955, 0.992 |
| p99 short @0.65 | fifo+rx = edf+rx | inconclusive | 1.000, 0.974, 0.936 |
| p99 short @0.70 | fifo+rx = edf+rx | inconclusive | 1.062, 1.016, 0.937 |
| p99 short @0.75 | fifo+rx = edf+rx | tie | 0.991, 0.982, 1.009 |
| p99 short @0.80 | fifo+rx = edf+rx | inconclusive | 0.932, 0.958, 1.007 |
| p99 short @0.85 | fifo+rx = edf+rx | inconclusive | 1.022, 1.079, 0.976 |
| p99 short @0.90 | fifo+rx = edf+rx | inconclusive | 0.947, 1.036, 1.132 |
| p99 short @0.95 | fifo+rx = edf+rx | inconclusive | 1.540, 0.925, 2.130 |
| p99 long @0.50 | fifo+rx = edf+rx | tie | 1.043, 1.014, 0.972 |
| p99 long @0.55 | fifo+rx = edf+rx | tie | 0.994, 0.963, 0.987 |
| p99 long @0.60 | fifo+rx = edf+rx | tie | 0.994, 0.957, 0.967 |
| p99 long @0.65 | fifo+rx = edf+rx | tie | 0.980, 0.985, 0.956 |
| p99 long @0.70 | fifo+rx = edf+rx | tie | 1.040, 0.983, 0.958 |
| p99 long @0.75 | fifo+rx = edf+rx | tie | 0.975, 0.996, 0.996 |
| p99 long @0.80 | fifo+rx = edf+rx | inconclusive | 0.940, 0.983, 0.994 |
| p99 long @0.85 | fifo+rx = edf+rx | inconclusive | 1.020, 1.086, 0.978 |
| p99 long @0.90 | fifo+rx = edf+rx | inconclusive | 0.953, 1.031, 1.130 |
| p99 long @0.95 | fifo+rx = edf+rx | inconclusive | 1.506, 0.910, 2.095 |
| p99 batch @0.50 | fifo+rx = edf+rx | tie | 1.021, 0.966, 0.973 |
| p99 batch @0.55 | fifo+rx = edf+rx | tie | 1.019, 0.981, 0.981 |
| p99 batch @0.60 | fifo+rx = edf+rx | inconclusive | 0.951, 0.941, 1.000 |
| p99 batch @0.65 | fifo+rx = edf+rx | tie | 1.015, 0.966, 0.956 |
| p99 batch @0.70 | fifo+rx = edf+rx | inconclusive | 1.081, 0.996, 0.953 |
| p99 batch @0.75 | fifo+rx = edf+rx | tie | 0.996, 0.985, 1.000 |
| p99 batch @0.80 | fifo+rx = edf+rx | inconclusive | 0.938, 0.967, 1.037 |
| p99 batch @0.85 | fifo+rx = edf+rx | inconclusive | 1.048, 1.086, 0.955 |
| p99 batch @0.90 | fifo+rx = edf+rx | inconclusive | 0.948, 1.032, 1.112 |
| p99 batch @0.95 | fifo+rx = edf+rx | inconclusive | 1.522, 0.908, 2.109 |
| SLO-load | prio+rx = prio_edf+rx | tie | 1.000, 0.987, 0.987 |
| p99 short @0.50 | prio+rx = prio_edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.55 | prio+rx = prio_edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.60 | prio+rx = prio_edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.65 | prio+rx = prio_edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.70 | prio+rx = prio_edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.75 | prio+rx = prio_edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.80 | prio+rx = prio_edf+rx | tie | 1.000, 0.985, 1.016 |
| p99 short @0.85 | prio+rx = prio_edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.90 | prio+rx = prio_edf+rx | tie | 0.985, 1.000, 1.000 |
| p99 short @0.95 | prio+rx = prio_edf+rx | inconclusive | 0.073, 0.114, 3.676 |
| p99 long @0.50 | prio+rx = prio_edf+rx | inconclusive | 1.007, 1.052, 1.000 |
| p99 long @0.55 | prio+rx = prio_edf+rx | tie | 0.993, 0.987, 1.000 |
| p99 long @0.60 | prio+rx = prio_edf+rx | tie | 1.018, 0.988, 1.006 |
| p99 long @0.65 | prio+rx = prio_edf+rx | tie | 1.016, 0.983, 0.957 |
| p99 long @0.70 | prio+rx = prio_edf+rx | tie | 0.980, 1.015, 0.990 |
| p99 long @0.75 | prio+rx = prio_edf+rx | tie | 1.014, 0.986, 0.991 |
| p99 long @0.80 | prio+rx = prio_edf+rx | tie | 0.988, 1.020, 0.976 |
| p99 long @0.85 | prio+rx = prio_edf+rx | inconclusive | 0.943, 0.993, 1.010 |
| p99 long @0.90 | prio+rx = prio_edf+rx | tie | 1.015, 0.974, 1.021 |
| p99 long @0.95 | prio+rx = prio_edf+rx | inconclusive | 0.439, 0.582, 1.171 |
| p99 batch @0.50 | prio+rx = prio_edf+rx | inconclusive | 1.000, 0.978, 0.943 |
| p99 batch @0.55 | prio+rx = prio_edf+rx | tie | 1.019, 0.995, 1.019 |
| p99 batch @0.60 | prio+rx = prio_edf+rx | inconclusive | 1.004, 0.946, 1.046 |
| p99 batch @0.65 | prio+rx = prio_edf+rx | inconclusive | 1.126, 1.000, 0.945 |
| p99 batch @0.70 | prio+rx = prio_edf+rx | tie | 0.990, 1.029, 1.018 |
| p99 batch @0.75 | prio+rx = prio_edf+rx | tie | 1.024, 0.952, 1.030 |
| p99 batch @0.80 | prio+rx = prio_edf+rx | inconclusive | 0.906, 0.950, 1.077 |
| p99 batch @0.85 | prio+rx = prio_edf+rx | inconclusive | 0.912, 1.031, 1.006 |
| p99 batch @0.90 | prio+rx = prio_edf+rx | inconclusive | 0.783, 0.945, 1.141 |
| p99 batch @0.95 | prio+rx = prio_edf+rx | inconclusive | 0.773, 0.804, 1.170 |
| SLO-load | prio+rx = hinted+rx | tie | 1.000, 1.000, 1.013 |
| p99 short @0.50 | prio+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.55 | prio+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.60 | prio+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.65 | prio+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.70 | prio+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.75 | prio+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.80 | prio+rx = hinted+rx | tie | 1.000, 0.985, 1.000 |
| p99 short @0.85 | prio+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.90 | prio+rx = hinted+rx | tie | 0.985, 1.000, 1.000 |
| p99 short @0.95 | prio+rx = hinted+rx | inconclusive | 0.138, 9.020, 2.544 |
| p99 long @0.50 | prio+rx = hinted+rx | tie | 0.978, 0.993, 1.000 |
| p99 long @0.55 | prio+rx = hinted+rx | tie | 0.993, 0.980, 1.000 |
| p99 long @0.60 | prio+rx = hinted+rx | tie | 0.994, 0.975, 1.012 |
| p99 long @0.65 | prio+rx = hinted+rx | tie | 0.984, 1.017, 0.973 |
| p99 long @0.70 | prio+rx = hinted+rx | tie | 1.000, 1.005, 1.031 |
| p99 long @0.75 | prio+rx = hinted+rx | tie | 0.991, 0.986, 0.987 |
| p99 long @0.80 | prio+rx = hinted+rx | tie | 1.016, 0.992, 1.008 |
| p99 long @0.85 | prio+rx = hinted+rx | tie | 0.956, 0.993, 1.021 |
| p99 long @0.90 | prio+rx = hinted+rx | inconclusive | 0.985, 0.997, 1.082 |
| p99 long @0.95 | prio+rx = hinted+rx | inconclusive | 0.441, 7.656, 1.090 |
| p99 batch @0.50 | prio+rx = hinted+rx | inconclusive | 0.973, 1.055, 0.932 |
| p99 batch @0.55 | prio+rx = hinted+rx | inconclusive | 1.023, 0.941, 1.056 |
| p99 batch @0.60 | prio+rx = hinted+rx | inconclusive | 1.078, 1.000, 0.977 |
| p99 batch @0.65 | prio+rx = hinted+rx | inconclusive | 0.972, 1.078, 1.003 |
| p99 batch @0.70 | prio+rx = hinted+rx | inconclusive | 0.978, 1.031, 1.052 |
| p99 batch @0.75 | prio+rx = hinted+rx | inconclusive | 1.036, 0.957, 0.927 |
| p99 batch @0.80 | prio+rx = hinted+rx | inconclusive | 0.944, 1.021, 0.996 |
| p99 batch @0.85 | prio+rx = hinted+rx | inconclusive | 0.899, 1.038, 1.105 |
| p99 batch @0.90 | prio+rx = hinted+rx | inconclusive | 0.833, 1.144, 1.135 |
| p99 batch @0.95 | prio+rx = hinted+rx | inconclusive | 0.808, 1.643, 1.168 |
| SLO-load | prio_edf+rx = hinted+rx | tie | 1.000, 1.014, 1.027 |
| p99 short @0.50 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.55 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.60 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.65 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.70 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.75 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.80 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 0.985 |
| p99 short @0.85 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.90 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.95 | prio_edf+rx = hinted+rx | inconclusive | 1.882, 79.243, 0.692 |
| p99 long @0.50 | prio_edf+rx = hinted+rx | inconclusive | 0.971, 0.943, 1.000 |
| p99 long @0.55 | prio_edf+rx = hinted+rx | tie | 1.000, 0.993, 1.000 |
| p99 long @0.60 | prio_edf+rx = hinted+rx | tie | 0.976, 0.988, 1.006 |
| p99 long @0.65 | prio_edf+rx = hinted+rx | tie | 0.968, 1.034, 1.017 |
| p99 long @0.70 | prio_edf+rx = hinted+rx | tie | 1.021, 0.990, 1.041 |
| p99 long @0.75 | prio_edf+rx = hinted+rx | tie | 0.978, 1.000, 0.996 |
| p99 long @0.80 | prio_edf+rx = hinted+rx | tie | 1.028, 0.973, 1.033 |
| p99 long @0.85 | prio_edf+rx = hinted+rx | tie | 1.014, 1.000, 1.010 |
| p99 long @0.90 | prio_edf+rx = hinted+rx | inconclusive | 0.971, 1.024, 1.059 |
| p99 long @0.95 | prio_edf+rx = hinted+rx | inconclusive | 1.005, 13.166, 0.931 |
| p99 batch @0.50 | prio_edf+rx = hinted+rx | inconclusive | 0.973, 1.078, 0.989 |
| p99 batch @0.55 | prio_edf+rx = hinted+rx | inconclusive | 1.005, 0.945, 1.037 |
| p99 batch @0.60 | prio_edf+rx = hinted+rx | inconclusive | 1.074, 1.057, 0.935 |
| p99 batch @0.65 | prio_edf+rx = hinted+rx | inconclusive | 0.863, 1.078, 1.061 |
| p99 batch @0.70 | prio_edf+rx = hinted+rx | tie | 0.988, 1.002, 1.034 |
| p99 batch @0.75 | prio_edf+rx = hinted+rx | inconclusive | 1.012, 1.006, 0.899 |
| p99 batch @0.80 | prio_edf+rx = hinted+rx | inconclusive | 1.042, 1.075, 0.925 |
| p99 batch @0.85 | prio_edf+rx = hinted+rx | inconclusive | 0.986, 1.007, 1.098 |
| p99 batch @0.90 | prio_edf+rx = hinted+rx | inconclusive | 1.065, 1.211, 0.994 |
| p99 batch @0.95 | prio_edf+rx = hinted+rx | inconclusive | 1.046, 2.045, 0.999 |

A/A noise range on SLO-load: none (no pair called different). On p99: x1.134 at 0.90, x6.367 at 0.95.

## T2: rho = 0.80

Medians of repeats: p99 and mean latency (us), served = answered / sent.

| config | short p99 | short mean | short served | long p99 | long mean | long served | batch p99 | batch mean | batch served |
|---|---|---|---|---|---|---|---|---|---|
| fifo | 293 | 57.0 | 100.00% | 344 | 101.8 | 100.00% | 347 | 102.6 | 100.00% |
| prio | 79 | 32.9 | 100.00% | 245 | 92.3 | 100.00% | 704 | 132.7 | 100.00% |
| prio_edf | 79 | 32.9 | 100.00% | 255 | 92.4 | 100.00% | 734 | 135.2 | 100.00% |
| hinted | 79 | 33.1 | 100.00% | 254 | 92.8 | 100.00% | 765 | 138.1 | 100.00% |
| edf | 287 | 56.0 | 100.00% | 325 | 100.7 | 100.00% | 333 | 101.0 | 100.00% |
| fifo+rx | 308 | 57.3 | 100.00% | 349 | 102.5 | 100.00% | 355 | 102.7 | 100.00% |
| prio+rx | 64 | 29.8 | 100.00% | 254 | 91.9 | 100.00% | 813 | 145.0 | 100.00% |
| prio_edf+rx | 64 | 29.9 | 100.00% | 251 | 91.9 | 100.00% | 782 | 143.8 | 100.00% |
| hinted+rx | 64 | 29.8 | 100.00% | 254 | 91.7 | 100.00% | 815 | 142.5 | 100.00% |
| edf+rx | 287 | 56.4 | 100.00% | 330 | 101.2 | 100.00% | 337 | 101.7 | 100.00% |

## T2: rho = 0.90

Medians of repeats: p99 and mean latency (us), served = answered / sent.

| config | short p99 | short mean | short served | long p99 | long mean | long served | batch p99 | batch mean | batch served |
|---|---|---|---|---|---|---|---|---|---|
| fifo | 629 | 122.7 | 100.00% | 675 | 167.7 | 100.00% | 662 | 167.7 | 100.00% |
| prio | 85 | 41.8 | 100.00% | 360 | 120.2 | 100.00% | 2272 | 350.6 | 100.00% |
| prio_edf | 85 | 41.3 | 100.00% | 342 | 118.7 | 100.00% | 2349 | 336.6 | 100.00% |
| hinted | 85 | 41.5 | 100.00% | 341 | 119.0 | 100.00% | 2069 | 322.1 | 100.00% |
| edf | 634 | 123.3 | 100.00% | 668 | 167.1 | 100.00% | 678 | 168.1 | 100.00% |
| fifo+rx | 643 | 124.8 | 100.00% | 683 | 170.8 | 100.00% | 689 | 171.1 | 100.00% |
| prio+rx | 66 | 35.1 | 100.00% | 339 | 115.9 | 100.00% | 2295 | 348.4 | 100.00% |
| prio_edf+rx | 65 | 35.0 | 100.00% | 338 | 115.4 | 100.00% | 2169 | 349.0 | 100.00% |
| hinted+rx | 65 | 35.0 | 100.00% | 344 | 117.0 | 100.00% | 2311 | 361.3 | 100.00% |
| edf+rx | 666 | 127.5 | 100.00% | 704 | 173.0 | 100.00% | 711 | 173.1 | 100.00% |

## Secondary: each kind's p99 per sweep level, paired rule

H = higher p99 (worse), L = lower, T = tie, I = inconclusive; * = noise-limited.

| comparison | kind | 0.50 | 0.55 | 0.60 | 0.65 | 0.70 | 0.75 | 0.80 | 0.85 | 0.90 | 0.95 | 1.00 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fifo+rx vs fifo fifo | short | T | T | T | I | I | T | I | I | I | I | - |
| fifo+rx vs fifo fifo | long | T | T | I | T | I | T | T | I | T | I | - |
| fifo+rx vs fifo fifo | batch | T | T | I | I | T | T | T | I | T | I | - |
| fifo+rx vs plain fifo | short | T | T | T | I | I | T | I | I | I | I | - |
| fifo+rx vs plain fifo | long | T | T | I | T | I | T | T | I | T | I | - |
| fifo+rx vs plain fifo | batch | T | T | I | I | T | T | T | I | T | I | - |
| prio vs fifo fifo | short | L | L | L | L | L | L | L | L | L | L | - |
| prio vs fifo fifo | long | T | I | I | L | L | L | L | L | L | L* | - |
| prio vs fifo fifo | batch | H | H | H | H | H | H | H | H | H | H* | - |
| prio+rx vs fifo fifo | short | L | L | L | L | L | L | L | L | L | L | - |
| prio+rx vs fifo fifo | long | T | I | L | I | L | L | L | L | L | L* | - |
| prio+rx vs fifo fifo | batch | H | H | H | H | H | H | H | H | H | H* | - |
| prio+rx vs plain prio | short | T | T | L | L | L | L | L | L | L | I | - |
| prio+rx vs plain prio | long | T | T | T | T | T | T | T | T | I | I | - |
| prio+rx vs plain prio | batch | I | T | I | I | I | I | H | I | I | I | - |
| prio_edf vs fifo fifo | short | L | L | L | L | L | L | L | L | L | L | - |
| prio_edf vs fifo fifo | long | T | I | L | L | L | L | L | L | L | L* | - |
| prio_edf vs fifo fifo | batch | H | H | H | H | H | H | H | H | H | H* | - |
| prio_edf vs rung below prio | short | T | T | T | T | T | T | T | T | T | I | - |
| prio_edf vs rung below prio | long | T | T | T | T | T | T | T | I | I | I | - |
| prio_edf vs rung below prio | batch | T | T | I | I | I | I | I | I | I | I | - |
| prio_edf+rx vs fifo fifo | short | L | L | L | L | L | L | L | L | L | L | - |
| prio_edf+rx vs fifo fifo | long | T | I | L | L | L | L | L | L | L | L* | - |
| prio_edf+rx vs fifo fifo | batch | H | H | H | H | H | H | H | H | H | H* | - |
| prio_edf+rx vs plain prio_edf | short | T | T | L | L | L | L | L | L | L | L* | - |
| prio_edf+rx vs plain prio_edf | long | T | T | T | T | T | T | T | T | T | I | - |
| prio_edf+rx vs plain prio_edf | batch | T | I | I | I | T | I | H | I | I | I | - |
| hinted vs fifo fifo | short | L | L | L | L | L | L | L | L | L | L* | - |
| hinted vs fifo fifo | long | T | I | I | L | L | L | L | L | L | L* | - |
| hinted vs fifo fifo | batch | H | H | H | H | H | H | H | H | H | H* | - |
| hinted vs rung below prio_edf | short | T | T | T | T | T | T | T | T | T | H* | - |
| hinted vs rung below prio_edf | long | T | T | T | T | T | T | T | T | T | I | - |
| hinted vs rung below prio_edf | batch | I | T | I | I | I | I | I | I | I | I | - |
| hinted+rx vs fifo fifo | short | L | L | L | L | L | L | L | L | L | I | - |
| hinted+rx vs fifo fifo | long | T | I | L | L | L | L | L | L | L | I | - |
| hinted+rx vs fifo fifo | batch | H | H | H | H | H | H | H | H | H | H | - |
| hinted+rx vs plain hinted | short | T | T | L | L | L | L | L | L | L | I | - |
| hinted+rx vs plain hinted | long | T | T | T | T | T | T | T | T | I | I | - |
| hinted+rx vs plain hinted | batch | T | I | T | I | I | I | I | I | I | I | - |
| edf vs fifo fifo | short | T | T | T | T | T | T | I | I | I | H* | - |
| edf vs fifo fifo | long | T | T | T | I | T | T | I | I | I | H* | - |
| edf vs fifo fifo | batch | T | T | T | I | T | T | I | I | I | H* | - |
| edf+rx vs fifo fifo | short | T | T | T | T | T | T | T | I | I | I | - |
| edf+rx vs fifo fifo | long | I | T | T | I | T | T | T | I | I | I | - |
| edf+rx vs fifo fifo | batch | T | T | T | T | I | T | T | I | I | I | - |
| edf+rx vs plain edf | short | T | T | T | T | T | T | I | I | I | I | - |
| edf+rx vs plain edf | long | T | T | T | T | T | T | I | I | I | I | - |
| edf+rx vs plain edf | batch | T | T | T | T | I | T | I | I | I | I | - |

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

## F3: served fraction per class and the overflow list (class-cores2, rho >= 0.9)

Median of repeats. rq_overflow / hinted_overflow: threads readied into the overflow list during the level (the 32-slot ring was full).

| config | rho | HIGH served | NORMAL served | LOW served | rq_overflow | hinted_overflow |
|---|---|---|---|---|---|---|
| fifo | 0.90 | 1.000 | 1.000 | 1.000 | 4161 | 3307 |
| fifo | 0.95 | 1.000 | 1.000 | 1.000 | 62852 | 50221 |
| fifo | 1.00 | 0.984 | 0.984 | 0.983 | 405359 | 323664 |
| prio | 0.90 | 1.000 | 1.000 | 1.000 | 38 | 27 |
| prio | 0.95 | 1.000 | 1.000 | 1.000 | 8268 | 6687 |
| prio | 1.00 | 0.979 | 0.979 | 0.979 | 421862 | 336543 |
| prio_edf | 0.90 | 1.000 | 1.000 | 1.000 | 29 | 22 |
| prio_edf | 0.95 | 1.000 | 1.000 | 1.000 | 5691 | 4582 |
| prio_edf | 1.00 | 0.979 | 0.978 | 0.978 | 426537 | 340167 |
| hinted | 0.90 | 1.000 | 1.000 | 1.000 | 7 | 6 |
| hinted | 0.95 | 1.000 | 1.000 | 1.000 | 12041 | 9612 |
| hinted | 1.00 | 0.979 | 0.979 | 0.979 | 425517 | 339397 |
| edf | 0.90 | 1.000 | 1.000 | 1.000 | 4631 | 3719 |
| edf | 0.95 | 1.000 | 1.000 | 1.000 | 80851 | 64699 |
| edf | 1.00 | 0.978 | 0.979 | 0.977 | 425000 | 338865 |
| fifo+rx | 0.90 | 1.000 | 1.000 | 1.000 | 4884 | 3949 |
| fifo+rx | 0.95 | 1.000 | 1.000 | 1.000 | 62785 | 50207 |
| fifo+rx | 1.00 | 0.982 | 0.983 | 0.982 | 390307 | 310564 |
| prio+rx | 0.90 | 1.000 | 1.000 | 1.000 | 203 | 167 |
| prio+rx | 0.95 | 1.000 | 1.000 | 1.000 | 19633 | 15496 |
| prio+rx | 1.00 | 0.977 | 0.976 | 0.977 | 428043 | 341242 |
| prio_edf+rx | 0.90 | 1.000 | 1.000 | 1.000 | 3 | 3 |
| prio_edf+rx | 0.95 | 1.000 | 1.000 | 1.000 | 6057 | 4821 |
| prio_edf+rx | 1.00 | 0.979 | 0.979 | 0.981 | 430245 | 343865 |
| hinted+rx | 0.90 | 1.000 | 1.000 | 1.000 | 2 | 2 |
| hinted+rx | 0.95 | 1.000 | 1.000 | 1.000 | 8635 | 6892 |
| hinted+rx | 1.00 | 0.978 | 0.980 | 0.978 | 428914 | 342402 |
| edf+rx | 0.90 | 1.000 | 1.000 | 1.000 | 5264 | 4179 |
| edf+rx | 0.95 | 1.000 | 1.000 | 1.000 | 110100 | 87795 |
| edf+rx | 1.00 | 0.982 | 0.982 | 0.982 | 443017 | 353766 |

## Node pairs

Pairs per repeat: r0: C; r1: C; r2: C.
