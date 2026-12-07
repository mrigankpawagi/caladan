# class, session main, variant cores8

Class alone, three classes: short HIGH, long NORMAL, batch LOW (batch = long but for its class)

Kinds: short 5 us, weight 0.7, hint HIGH:-:-, SLO 100 us; long 50 us, weight 0.2, hint NORMAL:-:-, SLO 550 us; batch 50 us, weight 0.1, hint LOW:-:-, SLO 550 us.
Server cores: 8; connections: 256.

## T1: SLO-load

Per repeat (search, DESIGN.md 8.1); median; binding kind (the kind beyond its SLO at the lowest failing level). Verdicts by the paired rule (ratios this / other per repeat).

| config | median | per repeat | binding | vs fifo | vs rung below | vs plain |
|---|---|---|---|---|---|---|
| fifo | 0.79 | 0.79, 0.79, 0.79 | short |  |  |  |
| fifo+rx | 0.79 | 0.79, 0.79, 0.79 | short | tie fifo (1.000, 1.000, 1.000) |  | tie fifo (1.000, 1.000, 1.000) |
| prio | 0.90 | 0.90, 0.90, 0.90 | batch | higher fifo (1.139, 1.139, 1.139) |  |  |
| prio+rx | 0.90 | 0.90, 0.90, 0.89 | batch | higher fifo (1.139, 1.139, 1.127) |  | tie prio (1.000, 1.000, 0.989) |
| prio_edf | 0.90 | 0.90, 0.89, 0.90 | batch | higher fifo (1.139, 1.127, 1.139) | tie prio (1.000, 0.989, 1.000) |  |
| prio_edf+rx | 0.90 | 0.90, 0.89, 0.90 | batch | higher fifo (1.139, 1.127, 1.139) |  | tie prio_edf (1.000, 1.000, 1.000) |
| hinted | 0.90 | 0.90, 0.90, 0.90 | batch | higher fifo (1.139, 1.139, 1.139) | tie prio_edf (1.000, 1.011, 1.000) |  |
| hinted+rx | 0.89 | 0.89, 0.89, 0.90 | batch | higher fifo (1.127, 1.127, 1.139) |  | tie hinted (0.989, 0.989, 1.000) |
| edf | 0.79 | 0.79, 0.79, 0.79 | short | tie fifo (1.000, 1.000, 1.000) |  |  |
| edf+rx | 0.79 | 0.79, 0.79, 0.79 | short | tie fifo (1.000, 1.000, 1.000) |  | tie edf (1.000, 1.000, 1.000) |

## T4: A/A pairs (identical by construction)

| metric | pair | verdict | ratios |
|---|---|---|---|
| SLO-load | fifo = edf | tie | 1.000, 1.000, 1.000 |
| p99 short @0.50 | fifo = edf | tie | 0.967, 1.000, 0.967 |
| p99 short @0.55 | fifo = edf | tie | 1.028, 0.973, 1.028 |
| p99 short @0.60 | fifo = edf | tie | 1.000, 1.000, 1.000 |
| p99 short @0.65 | fifo = edf | tie | 1.000, 1.019, 0.981 |
| p99 short @0.70 | fifo = edf | tie | 1.000, 1.000, 1.016 |
| p99 short @0.75 | fifo = edf | tie | 1.000, 1.039, 1.026 |
| p99 short @0.80 | fifo = edf | tie | 1.000, 1.000, 1.048 |
| p99 short @0.85 | fifo = edf | tie | 0.973, 1.028, 0.973 |
| p99 short @0.90 | fifo = edf | tie | 1.013, 1.026, 0.991 |
| p99 short @0.95 | fifo = edf | inconclusive | 0.950, 1.123, 1.142 |
| p99 long @0.50 | fifo = edf | tie | 1.000, 0.987, 1.000 |
| p99 long @0.55 | fifo = edf | tie | 1.000, 0.988, 1.000 |
| p99 long @0.60 | fifo = edf | tie | 0.989, 0.989, 1.000 |
| p99 long @0.65 | fifo = edf | tie | 1.000, 1.000, 1.000 |
| p99 long @0.70 | fifo = edf | tie | 0.982, 1.000, 1.000 |
| p99 long @0.75 | fifo = edf | tie | 1.008, 1.033, 1.000 |
| p99 long @0.80 | fifo = edf | tie | 1.013, 1.013, 1.032 |
| p99 long @0.85 | fifo = edf | tie | 0.970, 1.031, 0.975 |
| p99 long @0.90 | fifo = edf | tie | 1.000, 1.029, 0.989 |
| p99 long @0.95 | fifo = edf | inconclusive | 0.952, 1.124, 1.139 |
| p99 batch @0.50 | fifo = edf | tie | 0.987, 1.000, 0.987 |
| p99 batch @0.55 | fifo = edf | tie | 1.000, 0.988, 1.000 |
| p99 batch @0.60 | fifo = edf | tie | 1.000, 1.000, 1.000 |
| p99 batch @0.65 | fifo = edf | tie | 1.010, 1.010, 1.000 |
| p99 batch @0.70 | fifo = edf | tie | 0.991, 0.991, 1.000 |
| p99 batch @0.75 | fifo = edf | tie | 1.000, 1.024, 1.008 |
| p99 batch @0.80 | fifo = edf | tie | 1.007, 0.994, 1.032 |
| p99 batch @0.85 | fifo = edf | tie | 0.990, 1.016, 0.965 |
| p99 batch @0.90 | fifo = edf | tie | 1.025, 1.018, 1.004 |
| p99 batch @0.95 | fifo = edf | inconclusive | 0.957, 1.117, 1.156 |
| SLO-load | prio = prio_edf | tie | 1.000, 0.989, 1.000 |
| p99 short @0.50 | prio = prio_edf | tie | 1.000, 1.000, 0.966 |
| p99 short @0.55 | prio = prio_edf | tie | 1.000, 1.000, 1.000 |
| p99 short @0.60 | prio = prio_edf | tie | 1.000, 0.975, 1.000 |
| p99 short @0.65 | prio = prio_edf | tie | 0.978, 1.000, 1.000 |
| p99 short @0.70 | prio = prio_edf | tie | 1.000, 1.000, 1.000 |
| p99 short @0.75 | prio = prio_edf | tie | 1.000, 0.983, 0.983 |
| p99 short @0.80 | prio = prio_edf | tie | 1.000, 1.000, 1.000 |
| p99 short @0.85 | prio = prio_edf | tie | 1.000, 1.000, 1.014 |
| p99 short @0.90 | prio = prio_edf | tie | 1.000, 1.000, 1.000 |
| p99 short @0.95 | prio = prio_edf | tie | 1.000, 1.000, 1.000 |
| p99 long @0.50 | prio = prio_edf | tie | 1.000, 1.000, 0.987 |
| p99 long @0.55 | prio = prio_edf | tie | 1.012, 1.012, 1.000 |
| p99 long @0.60 | prio = prio_edf | tie | 1.011, 0.978, 1.000 |
| p99 long @0.65 | prio = prio_edf | tie | 1.000, 0.990, 1.000 |
| p99 long @0.70 | prio = prio_edf | tie | 1.009, 0.991, 1.000 |
| p99 long @0.75 | prio = prio_edf | tie | 1.000, 0.992, 0.992 |
| p99 long @0.80 | prio = prio_edf | tie | 0.973, 1.021, 0.993 |
| p99 long @0.85 | prio = prio_edf | tie | 1.023, 1.000, 0.989 |
| p99 long @0.90 | prio = prio_edf | tie | 1.036, 1.009, 1.022 |
| p99 long @0.95 | prio = prio_edf | tie | 1.018, 1.006, 0.976 |
| p99 batch @0.50 | prio = prio_edf | tie | 0.987, 1.000, 1.000 |
| p99 batch @0.55 | prio = prio_edf | tie | 1.000, 1.000, 1.000 |
| p99 batch @0.60 | prio = prio_edf | tie | 1.011, 0.978, 1.011 |
| p99 batch @0.65 | prio = prio_edf | tie | 1.000, 1.000, 1.000 |
| p99 batch @0.70 | prio = prio_edf | tie | 1.008, 1.000, 1.009 |
| p99 batch @0.75 | prio = prio_edf | tie | 0.986, 0.979, 0.993 |
| p99 batch @0.80 | prio = prio_edf | inconclusive | 0.952, 1.094, 0.960 |
| p99 batch @0.85 | prio = prio_edf | tie | 1.043, 1.035, 1.000 |
| p99 batch @0.90 | prio = prio_edf | inconclusive | 1.092, 0.969, 1.072 |
| p99 batch @0.95 | prio = prio_edf | inconclusive | 0.928, 1.058, 0.867 |
| SLO-load | prio = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.50 | prio = hinted | tie | 1.000, 1.000, 0.966 |
| p99 short @0.55 | prio = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.60 | prio = hinted | tie | 1.000, 0.975, 0.975 |
| p99 short @0.65 | prio = hinted | tie | 0.978, 1.000, 1.000 |
| p99 short @0.70 | prio = hinted | tie | 0.981, 1.000, 1.019 |
| p99 short @0.75 | prio = hinted | tie | 1.000, 0.983, 1.000 |
| p99 short @0.80 | prio = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.85 | prio = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.90 | prio = hinted | tie | 1.000, 1.013, 1.000 |
| p99 short @0.95 | prio = hinted | tie | 1.000, 1.000, 1.000 |
| p99 long @0.50 | prio = hinted | tie | 0.987, 1.000, 0.987 |
| p99 long @0.55 | prio = hinted | tie | 1.012, 1.024, 0.988 |
| p99 long @0.60 | prio = hinted | tie | 1.022, 1.000, 0.989 |
| p99 long @0.65 | prio = hinted | tie | 1.000, 1.000, 0.990 |
| p99 long @0.70 | prio = hinted | tie | 0.982, 0.991, 1.009 |
| p99 long @0.75 | prio = hinted | tie | 1.000, 1.008, 1.008 |
| p99 long @0.80 | prio = hinted | tie | 0.986, 1.021, 0.979 |
| p99 long @0.85 | prio = hinted | tie | 1.023, 1.000, 0.972 |
| p99 long @0.90 | prio = hinted | tie | 1.041, 1.031, 0.991 |
| p99 long @0.95 | prio = hinted | tie | 1.021, 1.015, 1.009 |
| p99 batch @0.50 | prio = hinted | tie | 1.000, 0.987, 1.013 |
| p99 batch @0.55 | prio = hinted | tie | 1.012, 1.000, 1.000 |
| p99 batch @0.60 | prio = hinted | tie | 1.033, 1.000, 0.989 |
| p99 batch @0.65 | prio = hinted | tie | 1.010, 1.000, 0.990 |
| p99 batch @0.70 | prio = hinted | tie | 0.975, 1.009, 1.017 |
| p99 batch @0.75 | prio = hinted | tie | 1.020, 1.021, 0.986 |
| p99 batch @0.80 | prio = hinted | inconclusive | 0.942, 1.122, 0.960 |
| p99 batch @0.85 | prio = hinted | inconclusive | 1.035, 1.077, 0.927 |
| p99 batch @0.90 | prio = hinted | inconclusive | 1.133, 1.074, 0.939 |
| p99 batch @0.95 | prio = hinted | higher | 1.206, 1.111, 1.104 |
| SLO-load | prio_edf = hinted | tie | 1.000, 1.011, 1.000 |
| p99 short @0.50 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.55 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.60 | prio_edf = hinted | tie | 1.000, 1.000, 0.975 |
| p99 short @0.65 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.70 | prio_edf = hinted | tie | 0.981, 1.000, 1.019 |
| p99 short @0.75 | prio_edf = hinted | tie | 1.000, 1.000, 1.017 |
| p99 short @0.80 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 short @0.85 | prio_edf = hinted | tie | 1.000, 1.000, 0.986 |
| p99 short @0.90 | prio_edf = hinted | tie | 1.000, 1.013, 1.000 |
| p99 short @0.95 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 long @0.50 | prio_edf = hinted | tie | 0.987, 1.000, 1.000 |
| p99 long @0.55 | prio_edf = hinted | tie | 1.000, 1.012, 0.988 |
| p99 long @0.60 | prio_edf = hinted | tie | 1.011, 1.023, 0.989 |
| p99 long @0.65 | prio_edf = hinted | tie | 1.000, 1.010, 0.990 |
| p99 long @0.70 | prio_edf = hinted | tie | 0.973, 1.000, 1.009 |
| p99 long @0.75 | prio_edf = hinted | tie | 1.000, 1.017, 1.017 |
| p99 long @0.80 | prio_edf = hinted | tie | 1.014, 1.000, 0.986 |
| p99 long @0.85 | prio_edf = hinted | tie | 1.000, 1.000, 0.983 |
| p99 long @0.90 | prio_edf = hinted | tie | 1.004, 1.022, 0.970 |
| p99 long @0.95 | prio_edf = hinted | tie | 1.003, 1.009, 1.034 |
| p99 batch @0.50 | prio_edf = hinted | tie | 1.013, 0.987, 1.013 |
| p99 batch @0.55 | prio_edf = hinted | tie | 1.012, 1.000, 1.000 |
| p99 batch @0.60 | prio_edf = hinted | tie | 1.022, 1.022, 0.979 |
| p99 batch @0.65 | prio_edf = hinted | tie | 1.010, 1.000, 0.990 |
| p99 batch @0.70 | prio_edf = hinted | tie | 0.967, 1.009, 1.009 |
| p99 batch @0.75 | prio_edf = hinted | tie | 1.034, 1.042, 0.993 |
| p99 batch @0.80 | prio_edf = hinted | tie | 0.990, 1.025, 1.000 |
| p99 batch @0.85 | prio_edf = hinted | inconclusive | 0.993, 1.041, 0.927 |
| p99 batch @0.90 | prio_edf = hinted | inconclusive | 1.037, 1.108, 0.875 |
| p99 batch @0.95 | prio_edf = hinted | higher | 1.300, 1.051, 1.273 |
| SLO-load | fifo+rx = edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.50 | fifo+rx = edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.55 | fifo+rx = edf+rx | tie | 1.000, 1.028, 1.000 |
| p99 short @0.60 | fifo+rx = edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.65 | fifo+rx = edf+rx | tie | 1.000, 1.019, 0.962 |
| p99 short @0.70 | fifo+rx = edf+rx | tie | 0.969, 1.016, 0.984 |
| p99 short @0.75 | fifo+rx = edf+rx | tie | 1.039, 0.988, 1.000 |
| p99 short @0.80 | fifo+rx = edf+rx | tie | 0.963, 0.954, 0.981 |
| p99 short @0.85 | fifo+rx = edf+rx | inconclusive | 1.032, 1.007, 0.924 |
| p99 short @0.90 | fifo+rx = edf+rx | tie | 0.963, 0.963, 0.954 |
| p99 short @0.95 | fifo+rx = edf+rx | inconclusive | 1.035, 0.961, 0.935 |
| p99 long @0.50 | fifo+rx = edf+rx | tie | 1.000, 0.974, 1.000 |
| p99 long @0.55 | fifo+rx = edf+rx | tie | 1.000, 1.012, 1.000 |
| p99 long @0.60 | fifo+rx = edf+rx | tie | 1.011, 1.000, 0.989 |
| p99 long @0.65 | fifo+rx = edf+rx | tie | 1.000, 1.010, 0.970 |
| p99 long @0.70 | fifo+rx = edf+rx | tie | 0.991, 1.009, 1.000 |
| p99 long @0.75 | fifo+rx = edf+rx | tie | 1.032, 0.984, 1.000 |
| p99 long @0.80 | fifo+rx = edf+rx | tie | 0.968, 0.974, 0.987 |
| p99 long @0.85 | fifo+rx = edf+rx | inconclusive | 1.025, 0.995, 0.933 |
| p99 long @0.90 | fifo+rx = edf+rx | tie | 0.952, 0.969, 0.962 |
| p99 long @0.95 | fifo+rx = edf+rx | inconclusive | 1.031, 0.964, 0.940 |
| p99 batch @0.50 | fifo+rx = edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 batch @0.55 | fifo+rx = edf+rx | tie | 0.988, 1.012, 1.000 |
| p99 batch @0.60 | fifo+rx = edf+rx | tie | 1.011, 1.011, 0.989 |
| p99 batch @0.65 | fifo+rx = edf+rx | tie | 0.990, 1.020, 0.970 |
| p99 batch @0.70 | fifo+rx = edf+rx | tie | 0.982, 1.009, 0.991 |
| p99 batch @0.75 | fifo+rx = edf+rx | tie | 1.024, 0.984, 1.016 |
| p99 batch @0.80 | fifo+rx = edf+rx | tie | 0.968, 0.962, 1.013 |
| p99 batch @0.85 | fifo+rx = edf+rx | inconclusive | 1.025, 1.005, 0.929 |
| p99 batch @0.90 | fifo+rx = edf+rx | tie | 0.969, 0.965, 0.958 |
| p99 batch @0.95 | fifo+rx = edf+rx | inconclusive | 1.034, 0.962, 0.941 |
| SLO-load | prio+rx = prio_edf+rx | tie | 1.000, 0.989, 1.011 |
| p99 short @0.50 | prio+rx = prio_edf+rx | tie | 1.036, 1.000, 1.000 |
| p99 short @0.55 | prio+rx = prio_edf+rx | tie | 1.000, 1.000, 0.971 |
| p99 short @0.60 | prio+rx = prio_edf+rx | tie | 1.000, 1.026, 1.000 |
| p99 short @0.65 | prio+rx = prio_edf+rx | tie | 1.000, 1.000, 1.023 |
| p99 short @0.70 | prio+rx = prio_edf+rx | tie | 1.000, 1.000, 1.020 |
| p99 short @0.75 | prio+rx = prio_edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.80 | prio+rx = prio_edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.85 | prio+rx = prio_edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.90 | prio+rx = prio_edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.95 | prio+rx = prio_edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 long @0.50 | prio+rx = prio_edf+rx | tie | 1.000, 1.013, 0.987 |
| p99 long @0.55 | prio+rx = prio_edf+rx | tie | 1.000, 0.988, 0.988 |
| p99 long @0.60 | prio+rx = prio_edf+rx | tie | 1.011, 1.011, 1.000 |
| p99 long @0.65 | prio+rx = prio_edf+rx | tie | 1.000, 0.990, 0.990 |
| p99 long @0.70 | prio+rx = prio_edf+rx | tie | 0.991, 0.991, 1.009 |
| p99 long @0.75 | prio+rx = prio_edf+rx | tie | 0.976, 0.960, 0.992 |
| p99 long @0.80 | prio+rx = prio_edf+rx | tie | 1.014, 0.993, 0.980 |
| p99 long @0.85 | prio+rx = prio_edf+rx | tie | 0.956, 1.006, 1.017 |
| p99 long @0.90 | prio+rx = prio_edf+rx | tie | 0.954, 0.987, 1.018 |
| p99 long @0.95 | prio+rx = prio_edf+rx | tie | 0.997, 1.021, 1.036 |
| p99 batch @0.50 | prio+rx = prio_edf+rx | tie | 1.000, 1.013, 1.000 |
| p99 batch @0.55 | prio+rx = prio_edf+rx | tie | 1.000, 1.000, 0.977 |
| p99 batch @0.60 | prio+rx = prio_edf+rx | tie | 1.000, 1.032, 0.989 |
| p99 batch @0.65 | prio+rx = prio_edf+rx | tie | 1.000, 1.010, 0.991 |
| p99 batch @0.70 | prio+rx = prio_edf+rx | tie | 0.976, 0.992, 1.000 |
| p99 batch @0.75 | prio+rx = prio_edf+rx | inconclusive | 0.920, 0.955, 0.968 |
| p99 batch @0.80 | prio+rx = prio_edf+rx | tie | 1.010, 1.005, 0.981 |
| p99 batch @0.85 | prio+rx = prio_edf+rx | inconclusive | 0.864, 1.032, 1.123 |
| p99 batch @0.90 | prio+rx = prio_edf+rx | inconclusive | 0.823, 0.876, 1.034 |
| p99 batch @0.95 | prio+rx = prio_edf+rx | inconclusive | 0.819, 1.052, 1.084 |
| SLO-load | prio+rx = hinted+rx | tie | 0.989, 0.989, 1.011 |
| p99 short @0.50 | prio+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.55 | prio+rx = hinted+rx | tie | 1.000, 1.000, 0.971 |
| p99 short @0.60 | prio+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.65 | prio+rx = hinted+rx | tie | 1.000, 1.000, 1.023 |
| p99 short @0.70 | prio+rx = hinted+rx | tie | 1.020, 1.020, 1.000 |
| p99 short @0.75 | prio+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.80 | prio+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.85 | prio+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.90 | prio+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.95 | prio+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 long @0.50 | prio+rx = hinted+rx | tie | 0.987, 1.000, 1.000 |
| p99 long @0.55 | prio+rx = hinted+rx | tie | 0.988, 0.988, 1.000 |
| p99 long @0.60 | prio+rx = hinted+rx | tie | 1.011, 1.011, 1.000 |
| p99 long @0.65 | prio+rx = hinted+rx | tie | 1.020, 0.990, 0.990 |
| p99 long @0.70 | prio+rx = hinted+rx | tie | 0.991, 1.009, 0.991 |
| p99 long @0.75 | prio+rx = hinted+rx | tie | 0.992, 0.984, 1.000 |
| p99 long @0.80 | prio+rx = hinted+rx | tie | 1.000, 0.979, 0.973 |
| p99 long @0.85 | prio+rx = hinted+rx | tie | 0.978, 0.972, 0.994 |
| p99 long @0.90 | prio+rx = hinted+rx | tie | 0.962, 1.004, 1.018 |
| p99 long @0.95 | prio+rx = hinted+rx | tie | 1.030, 0.982, 1.000 |
| p99 batch @0.50 | prio+rx = hinted+rx | tie | 1.000, 1.013, 0.974 |
| p99 batch @0.55 | prio+rx = hinted+rx | tie | 0.988, 1.000, 1.000 |
| p99 batch @0.60 | prio+rx = hinted+rx | tie | 1.000, 1.011, 0.979 |
| p99 batch @0.65 | prio+rx = hinted+rx | tie | 1.019, 1.000, 0.981 |
| p99 batch @0.70 | prio+rx = hinted+rx | tie | 0.976, 1.034, 0.975 |
| p99 batch @0.75 | prio+rx = hinted+rx | tie | 0.951, 1.000, 0.994 |
| p99 batch @0.80 | prio+rx = hinted+rx | inconclusive | 1.000, 0.942, 0.991 |
| p99 batch @0.85 | prio+rx = hinted+rx | inconclusive | 0.893, 0.930, 1.067 |
| p99 batch @0.90 | prio+rx = hinted+rx | inconclusive | 0.896, 0.917, 1.033 |
| p99 batch @0.95 | prio+rx = hinted+rx | inconclusive | 1.021, 0.862, 1.018 |
| SLO-load | prio_edf+rx = hinted+rx | tie | 0.989, 1.000, 1.000 |
| p99 short @0.50 | prio_edf+rx = hinted+rx | tie | 0.966, 1.000, 1.000 |
| p99 short @0.55 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.60 | prio_edf+rx = hinted+rx | tie | 1.000, 0.975, 1.000 |
| p99 short @0.65 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.70 | prio_edf+rx = hinted+rx | tie | 1.020, 1.020, 0.980 |
| p99 short @0.75 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.80 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.85 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.90 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.95 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 long @0.50 | prio_edf+rx = hinted+rx | tie | 0.987, 0.987, 1.013 |
| p99 long @0.55 | prio_edf+rx = hinted+rx | tie | 0.988, 1.000, 1.012 |
| p99 long @0.60 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 long @0.65 | prio_edf+rx = hinted+rx | tie | 1.020, 1.000, 1.000 |
| p99 long @0.70 | prio_edf+rx = hinted+rx | tie | 1.000, 1.019, 0.982 |
| p99 long @0.75 | prio_edf+rx = hinted+rx | tie | 1.017, 1.025, 1.008 |
| p99 long @0.80 | prio_edf+rx = hinted+rx | tie | 0.986, 0.986, 0.993 |
| p99 long @0.85 | prio_edf+rx = hinted+rx | tie | 1.023, 0.967, 0.978 |
| p99 long @0.90 | prio_edf+rx = hinted+rx | tie | 1.009, 1.017, 1.000 |
| p99 long @0.95 | prio_edf+rx = hinted+rx | tie | 1.033, 0.962, 0.965 |
| p99 batch @0.50 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 0.974 |
| p99 batch @0.55 | prio_edf+rx = hinted+rx | tie | 0.988, 1.000, 1.024 |
| p99 batch @0.60 | prio_edf+rx = hinted+rx | tie | 1.000, 0.979, 0.989 |
| p99 batch @0.65 | prio_edf+rx = hinted+rx | tie | 1.019, 0.991, 0.990 |
| p99 batch @0.70 | prio_edf+rx = hinted+rx | tie | 1.000, 1.042, 0.975 |
| p99 batch @0.75 | prio_edf+rx = hinted+rx | tie | 1.034, 1.047, 1.027 |
| p99 batch @0.80 | prio_edf+rx = hinted+rx | inconclusive | 0.990, 0.937, 1.010 |
| p99 batch @0.85 | prio_edf+rx = hinted+rx | inconclusive | 1.034, 0.902, 0.950 |
| p99 batch @0.90 | prio_edf+rx = hinted+rx | inconclusive | 1.090, 1.046, 0.998 |
| p99 batch @0.95 | prio_edf+rx = hinted+rx | inconclusive | 1.247, 0.819, 0.939 |

A/A noise range on SLO-load: none (no pair called different). On p99: x1.300 at 0.95.

## T2: rho = 0.80

Medians of repeats: p99 and mean latency (us), served = answered / sent.

| config | short p99 | short mean | short served | long p99 | long mean | long served | batch p99 | batch mean | batch served |
|---|---|---|---|---|---|---|---|---|---|
| fifo | 105 | 23.6 | 100.00% | 151 | 68.5 | 100.00% | 154 | 68.6 | 100.00% |
| prio | 64 | 21.0 | 100.00% | 145 | 68.2 | 100.00% | 202 | 70.9 | 100.00% |
| prio_edf | 64 | 20.9 | 100.00% | 143 | 68.1 | 100.00% | 197 | 70.6 | 100.00% |
| hinted | 64 | 20.9 | 100.00% | 143 | 68.1 | 100.00% | 196 | 70.6 | 100.00% |
| edf | 105 | 23.5 | 100.00% | 153 | 68.5 | 100.00% | 154 | 68.7 | 100.00% |
| fifo+rx | 108 | 23.8 | 100.00% | 155 | 68.8 | 100.00% | 156 | 68.8 | 100.00% |
| prio+rx | 60 | 20.6 | 100.00% | 145 | 68.5 | 100.00% | 208 | 71.5 | 100.00% |
| prio_edf+rx | 60 | 20.6 | 100.00% | 145 | 68.4 | 100.00% | 208 | 71.5 | 100.00% |
| hinted+rx | 60 | 20.6 | 100.00% | 144 | 68.4 | 100.00% | 208 | 71.6 | 100.00% |
| edf+rx | 104 | 23.4 | 100.00% | 150 | 68.4 | 100.00% | 152 | 68.5 | 100.00% |

## T2: rho = 0.90

Medians of repeats: p99 and mean latency (us), served = answered / sent.

| config | short p99 | short mean | short served | long p99 | long mean | long served | batch p99 | batch mean | batch served |
|---|---|---|---|---|---|---|---|---|---|
| fifo | 232 | 43.0 | 100.00% | 278 | 87.8 | 100.00% | 278 | 87.9 | 100.00% |
| prio | 77 | 29.3 | 100.00% | 226 | 83.3 | 100.00% | 544 | 102.9 | 100.00% |
| prio_edf | 77 | 29.6 | 100.00% | 229 | 84.2 | 100.00% | 535 | 104.4 | 100.00% |
| hinted | 77 | 29.5 | 100.00% | 230 | 84.2 | 100.00% | 555 | 104.4 | 100.00% |
| edf | 234 | 43.2 | 100.00% | 280 | 88.2 | 100.00% | 280 | 88.1 | 100.00% |
| fifo+rx | 240 | 43.3 | 100.00% | 286 | 88.5 | 100.00% | 286 | 88.5 | 100.00% |
| prio+rx | 64 | 27.6 | 100.00% | 234 | 84.6 | 100.00% | 663 | 112.3 | 100.00% |
| prio_edf+rx | 64 | 27.4 | 100.00% | 231 | 83.9 | 100.00% | 581 | 108.7 | 100.00% |
| hinted+rx | 64 | 27.5 | 100.00% | 231 | 84.1 | 100.00% | 602 | 109.2 | 100.00% |
| edf+rx | 231 | 42.8 | 100.00% | 276 | 87.8 | 100.00% | 275 | 87.9 | 100.00% |

## Secondary: each kind's p99 per sweep level, paired rule

H = higher p99 (worse), L = lower, T = tie, I = inconclusive; * = noise-limited.

| comparison | kind | 0.50 | 0.55 | 0.60 | 0.65 | 0.70 | 0.75 | 0.80 | 0.85 | 0.90 | 0.95 | 1.00 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fifo+rx vs fifo fifo | short | T | T | T | T | T | I | T | I | I | I | - |
| fifo+rx vs fifo fifo | long | T | T | T | T | T | T | T | I | I | I | - |
| fifo+rx vs fifo fifo | batch | T | T | T | T | T | T | T | T | T | I | - |
| fifo+rx vs plain fifo | short | T | T | T | T | T | I | T | I | I | I | - |
| fifo+rx vs plain fifo | long | T | T | T | T | T | T | T | I | I | I | - |
| fifo+rx vs plain fifo | batch | T | T | T | T | T | T | T | T | T | I | - |
| prio vs fifo fifo | short | I | L | L | L | L | L | L | L | L | L | - |
| prio vs fifo fifo | long | T | T | T | T | T | T | I | L | L | L | - |
| prio vs fifo fifo | batch | T | T | T | I | H | H | H | H | H | H | - |
| prio+rx vs fifo fifo | short | L | L | L | L | L | L | L | L | L | L | - |
| prio+rx vs fifo fifo | long | T | T | T | T | T | T | T | L | L | L | - |
| prio+rx vs fifo fifo | batch | T | T | T | H | H | H | H | H | H | H | - |
| prio+rx vs plain prio | short | T | T | T | T | T | L | L | L | L | L* | - |
| prio+rx vs plain prio | long | T | T | T | T | T | T | T | T | I | T | - |
| prio+rx vs plain prio | batch | T | T | T | T | T | H | I | I | H | H | - |
| prio_edf vs fifo fifo | short | L | L | L | L | L | L | L | L | L | L | - |
| prio_edf vs fifo fifo | long | T | T | T | T | T | T | I | L | L | L | - |
| prio_edf vs fifo fifo | batch | T | T | T | I | H | H | H | H | H | H | - |
| prio_edf vs rung below prio | short | T | T | T | T | T | T | T | T | T | T | - |
| prio_edf vs rung below prio | long | T | T | T | T | T | T | T | T | T | T | - |
| prio_edf vs rung below prio | batch | T | T | T | T | T | T | I | T | I | I | - |
| prio_edf+rx vs fifo fifo | short | I | L | L | L | L | L | L | L | L | L | - |
| prio_edf+rx vs fifo fifo | long | T | T | T | T | T | T | I | L | L | L | - |
| prio_edf+rx vs fifo fifo | batch | T | T | I | H | H | H | H | H | H | H | - |
| prio_edf+rx vs plain prio_edf | short | T | T | T | T | T | I | L | L | L | L* | - |
| prio_edf+rx vs plain prio_edf | long | T | T | T | T | T | T | T | T | T | I | - |
| prio_edf+rx vs plain prio_edf | batch | T | T | I | T | T | T | H | I | I | H | - |
| hinted vs fifo fifo | short | L | L | L | L | L | L | L | L | L | L | - |
| hinted vs fifo fifo | long | T | T | T | T | T | T | I | L | L | L | - |
| hinted vs fifo fifo | batch | T | T | I | H | H | H | H | H | H | H | - |
| hinted vs rung below prio_edf | short | T | T | T | T | T | T | T | T | T | T | - |
| hinted vs rung below prio_edf | long | T | T | T | T | T | T | T | T | T | T | - |
| hinted vs rung below prio_edf | batch | T | T | T | T | T | T | T | I | I | H* | - |
| hinted+rx vs fifo fifo | short | L | L | L | L | L | L | L | L | L | L | - |
| hinted+rx vs fifo fifo | long | T | T | T | T | T | T | I | L | L | L | - |
| hinted+rx vs fifo fifo | batch | T | T | I | H | H | H | H | H | H | H | - |
| hinted+rx vs plain hinted | short | T | T | T | T | I | I | L | L | L | L* | - |
| hinted+rx vs plain hinted | long | T | T | T | T | T | T | T | T | T | T | - |
| hinted+rx vs plain hinted | batch | T | T | T | T | I | I | I | I | I | T | - |
| edf vs fifo fifo | short | T | T | T | T | T | T | T | T | T | I | - |
| edf vs fifo fifo | long | T | T | T | T | T | T | T | T | T | I | - |
| edf vs fifo fifo | batch | T | T | T | T | T | T | T | T | T | I | - |
| edf+rx vs fifo fifo | short | T | T | T | T | T | T | T | I | T | I | - |
| edf+rx vs fifo fifo | long | T | T | T | T | T | T | T | I | T | I | - |
| edf+rx vs fifo fifo | batch | T | T | T | T | T | T | T | I | T | I | - |
| edf+rx vs plain edf | short | T | T | T | T | T | T | I | I | T | I | - |
| edf+rx vs plain edf | long | T | T | T | T | T | T | I | I | T | I | - |
| edf+rx vs plain edf | batch | T | T | T | T | T | T | T | I | T | I | - |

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

## F3: served fraction per class and the overflow list (class-cores8, rho >= 0.9)

Median of repeats. rq_overflow / hinted_overflow: threads readied into the overflow list during the level (the 32-slot ring was full).

| config | rho | HIGH served | NORMAL served | LOW served | rq_overflow | hinted_overflow |
|---|---|---|---|---|---|---|
| fifo | 0.90 | 1.000 | 1.000 | 1.000 | 2168 | 1726 |
| fifo | 0.95 | 1.000 | 1.000 | 1.000 | 18320 | 14722 |
| fifo | 1.00 | 0.975 | 0.975 | 0.975 | 1630494 | 1300593 |
| prio | 0.90 | 1.000 | 1.000 | 1.000 | 12 | 10 |
| prio | 0.95 | 1.000 | 1.000 | 1.000 | 608 | 497 |
| prio | 1.00 | 0.973 | 0.973 | 0.974 | 1760463 | 1404533 |
| prio_edf | 0.90 | 1.000 | 1.000 | 1.000 | 17 | 16 |
| prio_edf | 0.95 | 1.000 | 1.000 | 1.000 | 246 | 202 |
| prio_edf | 1.00 | 0.970 | 0.971 | 0.970 | 1720033 | 1371295 |
| hinted | 0.90 | 1.000 | 1.000 | 1.000 | 0 | 0 |
| hinted | 0.95 | 1.000 | 1.000 | 1.000 | 887 | 725 |
| hinted | 1.00 | 0.970 | 0.971 | 0.970 | 1732413 | 1381138 |
| edf | 0.90 | 1.000 | 1.000 | 1.000 | 1969 | 1548 |
| edf | 0.95 | 1.000 | 1.000 | 1.000 | 29638 | 23639 |
| edf | 1.00 | 0.975 | 0.975 | 0.975 | 1775240 | 1415647 |
| fifo+rx | 0.90 | 1.000 | 1.000 | 1.000 | 2649 | 2112 |
| fifo+rx | 0.95 | 1.000 | 1.000 | 1.000 | 19808 | 15939 |
| fifo+rx | 1.00 | 0.978 | 0.978 | 0.978 | 1652607 | 1318453 |
| prio+rx | 0.90 | 1.000 | 1.000 | 1.000 | 14 | 13 |
| prio+rx | 0.95 | 1.000 | 1.000 | 1.000 | 880 | 705 |
| prio+rx | 1.00 | 0.972 | 0.972 | 0.973 | 1719230 | 1371199 |
| prio_edf+rx | 0.90 | 1.000 | 1.000 | 1.000 | 6 | 4 |
| prio_edf+rx | 0.95 | 1.000 | 1.000 | 1.000 | 530 | 410 |
| prio_edf+rx | 1.00 | 0.973 | 0.973 | 0.972 | 1754874 | 1401086 |
| hinted+rx | 0.90 | 1.000 | 1.000 | 1.000 | 0 | 0 |
| hinted+rx | 0.95 | 1.000 | 1.000 | 1.000 | 909 | 734 |
| hinted+rx | 1.00 | 0.971 | 0.971 | 0.971 | 1719907 | 1371582 |
| edf+rx | 0.90 | 1.000 | 1.000 | 1.000 | 1217 | 980 |
| edf+rx | 0.95 | 1.000 | 1.000 | 1.000 | 31313 | 24868 |
| edf+rx | 1.00 | 0.974 | 0.975 | 0.974 | 1770856 | 1412381 |

## Node pairs

Pairs per repeat: r0: A; r1: A; r2: A.
