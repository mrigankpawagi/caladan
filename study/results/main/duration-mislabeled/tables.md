# duration-mislabeled, session main

duration with 10% of long requests claiming 5 us

Kinds: short 5 us, weight 0.8, hint NORMAL:-:5, SLO 100 us; long 50 us, weight 0.18, hint NORMAL:-:50, SLO 550 us; liar 50 us, weight 0.02, hint NORMAL:-:5, SLO 550 us.
Server cores: 4; connections: 128.

## T1: SLO-load

Per repeat (search, DESIGN.md 8.1); median; binding kind (the kind beyond its SLO at the lowest failing level). Verdicts by the paired rule (ratios this / other per repeat).

| config | median | per repeat | binding | vs fifo | vs rung below | vs plain |
|---|---|---|---|---|---|---|
| fifo | 0.70 | 0.70, 0.70, 0.70 | short |  |  |  |
| fifo+rx | 0.70 | 0.70, 0.70, 0.69 | short | tie fifo (1.000, 1.000, 0.986) |  | tie fifo (1.000, 1.000, 0.986) |
| prio | 0.70 | 0.70, 0.70, 0.70 | short | tie fifo (1.000, 1.000, 1.000) |  |  |
| prio+rx | 0.69 | 0.69, 0.69, 0.70 | short | tie fifo (0.986, 0.986, 1.000) |  | tie prio (0.986, 0.986, 1.000) |
| prio+cap | 0.70 | 0.70, 0.70, 0.70 | short | tie fifo (1.000, 1.000, 1.000) |  | tie prio (1.000, 1.000, 1.000) |
| prio+promote | 0.70 | 0.70, 0.70, 0.70 | short | tie fifo (1.000, 1.000, 1.000) |  | tie prio (1.000, 1.000, 1.000) |
| prio_edf | 0.70 | 0.69, 0.70, 0.70 | short | tie fifo (0.986, 1.000, 1.000) | tie prio (0.986, 1.000, 1.000) |  |
| prio_edf+rx | 0.69 | 0.69, 0.70, 0.69 | short | tie fifo (0.986, 1.000, 0.986) |  | tie prio_edf (1.000, 1.000, 0.986) |
| prio_edf+cap | 0.70 | 0.70, 0.70, 0.70 | short | tie fifo (1.000, 1.000, 1.000) |  | tie prio_edf (1.014, 1.000, 1.000) |
| prio_edf+promote | 0.70 | 0.70, 0.70, 0.69 | short | tie fifo (1.000, 1.000, 0.986) |  | tie prio_edf (1.014, 1.000, 0.986) |
| hinted | 0.88 | 0.89, 0.88, 0.88 | short | higher fifo (1.271, 1.257, 1.257) | higher prio_edf (1.290, 1.257, 1.257) |  |
| hinted+rx | 0.89 | 0.89, 0.89, 0.88 | long | higher fifo (1.271, 1.271, 1.257) |  | tie hinted (1.000, 1.011, 1.000) |
| hinted+cap | 0.87 | 0.87, 0.87, 0.87 | short | higher fifo (1.243, 1.243, 1.243) |  | tie hinted (0.978, 0.989, 0.989) |
| hinted+promote | 0.87 | 0.87, 0.86, 0.88 | short | higher fifo (1.243, 1.229, 1.257) |  | tie hinted (0.978, 0.977, 1.000) |
| edf | 0.70 | 0.70, 0.70, 0.70 | short | tie fifo (1.000, 1.000, 1.000) |  |  |
| edf+rx | 0.70 | 0.70, 0.70, 0.70 | short | tie fifo (1.000, 1.000, 1.000) |  | tie edf (1.000, 1.000, 1.000) |
| edf+cap | 0.70 | 0.69, 0.70, 0.70 | short | tie fifo (0.986, 1.000, 1.000) |  | tie edf (0.986, 1.000, 1.000) |

## T4: A/A pairs (identical by construction)

| metric | pair | verdict | ratios |
|---|---|---|---|
| SLO-load | fifo = prio | tie | 1.000, 1.000, 1.000 |
| p99 short @0.50 | fifo = prio | tie | 1.000, 0.981, 1.000 |
| p99 short @0.55 | fifo = prio | tie | 0.983, 0.983, 1.000 |
| p99 short @0.60 | fifo = prio | tie | 0.985, 1.000, 0.957 |
| p99 short @0.65 | fifo = prio | inconclusive | 0.988, 1.051, 1.012 |
| p99 short @0.70 | fifo = prio | tie | 1.020, 1.020, 1.020 |
| p99 short @0.75 | fifo = prio | tie | 1.032, 0.976, 1.032 |
| p99 short @0.80 | fifo = prio | inconclusive | 0.941, 0.982, 0.958 |
| p99 short @0.85 | fifo = prio | inconclusive | 1.070, 0.987, 0.978 |
| p99 short @0.90 | fifo = prio | inconclusive | 0.995, 0.902, 1.220 |
| p99 short @0.95 | fifo = prio | higher | 1.075, 1.066, 1.626 |
| p99 long @0.50 | fifo = prio | tie | 1.000, 0.990, 0.990 |
| p99 long @0.55 | fifo = prio | tie | 0.981, 0.963, 1.000 |
| p99 long @0.60 | fifo = prio | tie | 1.000, 1.009, 0.982 |
| p99 long @0.65 | fifo = prio | inconclusive | 0.977, 1.073, 1.008 |
| p99 long @0.70 | fifo = prio | tie | 1.007, 1.035, 1.027 |
| p99 long @0.75 | fifo = prio | tie | 1.035, 0.994, 1.035 |
| p99 long @0.80 | fifo = prio | inconclusive | 0.949, 0.977, 0.967 |
| p99 long @0.85 | fifo = prio | inconclusive | 1.066, 0.989, 0.985 |
| p99 long @0.90 | fifo = prio | inconclusive | 1.005, 0.915, 1.193 |
| p99 long @0.95 | fifo = prio | higher | 1.054, 1.067, 1.610 |
| p99 liar @0.50 | fifo = prio | tie | 1.000, 1.000, 0.970 |
| p99 liar @0.55 | fifo = prio | tie | 0.991, 0.981, 1.019 |
| p99 liar @0.60 | fifo = prio | tie | 1.027, 1.009, 0.982 |
| p99 liar @0.65 | fifo = prio | inconclusive | 0.941, 1.024, 0.962 |
| p99 liar @0.70 | fifo = prio | inconclusive | 0.947, 1.049, 0.993 |
| p99 liar @0.75 | fifo = prio | tie | 1.048, 1.029, 0.966 |
| p99 liar @0.80 | fifo = prio | inconclusive | 0.940, 1.029, 0.944 |
| p99 liar @0.85 | fifo = prio | inconclusive | 1.059, 1.041, 1.045 |
| p99 liar @0.90 | fifo = prio | inconclusive | 1.002, 0.932, 1.185 |
| p99 liar @0.95 | fifo = prio | inconclusive | 1.028, 1.073, 1.717 |
| SLO-load | fifo = prio_edf | tie | 0.986, 1.000, 1.000 |
| p99 short @0.50 | fifo = prio_edf | tie | 1.019, 1.000, 1.000 |
| p99 short @0.55 | fifo = prio_edf | tie | 1.000, 0.983, 0.983 |
| p99 short @0.60 | fifo = prio_edf | tie | 0.985, 0.985, 0.971 |
| p99 short @0.65 | fifo = prio_edf | tie | 0.976, 1.038, 1.000 |
| p99 short @0.70 | fifo = prio_edf | tie | 1.000, 1.030, 1.010 |
| p99 short @0.75 | fifo = prio_edf | tie | 0.984, 0.984, 0.992 |
| p99 short @0.80 | fifo = prio_edf | tie | 0.959, 1.000, 1.048 |
| p99 short @0.85 | fifo = prio_edf | tie | 1.047, 0.983, 0.982 |
| p99 short @0.90 | fifo = prio_edf | inconclusive | 0.985, 1.019, 1.141 |
| p99 short @0.95 | fifo = prio_edf | higher | 1.466, 1.108, 1.080 |
| p99 long @0.50 | fifo = prio_edf | tie | 1.010, 1.000, 0.990 |
| p99 long @0.55 | fifo = prio_edf | tie | 0.991, 0.981, 0.990 |
| p99 long @0.60 | fifo = prio_edf | tie | 1.009, 1.000, 1.000 |
| p99 long @0.65 | fifo = prio_edf | tie | 0.970, 1.033, 1.008 |
| p99 long @0.70 | fifo = prio_edf | tie | 1.007, 1.049, 1.014 |
| p99 long @0.75 | fifo = prio_edf | tie | 0.994, 0.989, 0.994 |
| p99 long @0.80 | fifo = prio_edf | inconclusive | 0.968, 1.000, 1.062 |
| p99 long @0.85 | fifo = prio_edf | inconclusive | 1.050, 0.978, 0.993 |
| p99 long @0.90 | fifo = prio_edf | inconclusive | 0.984, 1.029, 1.121 |
| p99 long @0.95 | fifo = prio_edf | higher | 1.428, 1.095, 1.073 |
| p99 liar @0.50 | fifo = prio_edf | tie | 1.000, 0.960, 0.980 |
| p99 liar @0.55 | fifo = prio_edf | tie | 0.981, 1.010, 0.990 |
| p99 liar @0.60 | fifo = prio_edf | tie | 1.018, 1.009, 1.018 |
| p99 liar @0.65 | fifo = prio_edf | inconclusive | 0.978, 1.056, 0.985 |
| p99 liar @0.70 | fifo = prio_edf | tie | 0.987, 1.042, 0.993 |
| p99 liar @0.75 | fifo = prio_edf | tie | 1.024, 1.029, 0.955 |
| p99 liar @0.80 | fifo = prio_edf | inconclusive | 0.931, 1.059, 1.023 |
| p99 liar @0.85 | fifo = prio_edf | inconclusive | 1.051, 0.993, 1.041 |
| p99 liar @0.90 | fifo = prio_edf | inconclusive | 1.000, 1.034, 1.185 |
| p99 liar @0.95 | fifo = prio_edf | higher | 1.361, 1.086, 1.097 |
| SLO-load | fifo = edf | tie | 1.000, 1.000, 1.000 |
| p99 short @0.50 | fifo = edf | tie | 1.000, 0.981, 1.019 |
| p99 short @0.55 | fifo = edf | tie | 1.000, 0.967, 0.983 |
| p99 short @0.60 | fifo = edf | tie | 1.000, 1.000, 0.986 |
| p99 short @0.65 | fifo = edf | inconclusive | 0.964, 1.063, 1.000 |
| p99 short @0.70 | fifo = edf | tie | 0.990, 1.000, 0.990 |
| p99 short @0.75 | fifo = edf | tie | 1.008, 0.984, 1.008 |
| p99 short @0.80 | fifo = edf | inconclusive | 0.947, 0.982, 0.988 |
| p99 short @0.85 | fifo = edf | inconclusive | 1.028, 0.926, 0.978 |
| p99 short @0.90 | fifo = edf | inconclusive | 0.954, 1.019, 1.185 |
| p99 short @0.95 | fifo = edf | higher | 1.143, 1.512, 1.474 |
| p99 long @0.50 | fifo = edf | tie | 0.980, 0.970, 1.000 |
| p99 long @0.55 | fifo = edf | tie | 1.009, 0.963, 1.000 |
| p99 long @0.60 | fifo = edf | tie | 1.027, 1.000, 1.000 |
| p99 long @0.65 | fifo = edf | inconclusive | 0.955, 1.065, 1.000 |
| p99 long @0.70 | fifo = edf | tie | 1.007, 1.028, 1.000 |
| p99 long @0.75 | fifo = edf | tie | 0.994, 0.989, 1.012 |
| p99 long @0.80 | fifo = edf | inconclusive | 0.949, 0.981, 0.995 |
| p99 long @0.85 | fifo = edf | inconclusive | 1.027, 0.928, 0.971 |
| p99 long @0.90 | fifo = edf | inconclusive | 0.956, 1.027, 1.168 |
| p99 long @0.95 | fifo = edf | higher | 1.129, 1.492, 1.451 |
| p99 liar @0.50 | fifo = edf | tie | 1.010, 0.970, 0.990 |
| p99 liar @0.55 | fifo = edf | tie | 1.019, 0.962, 0.990 |
| p99 liar @0.60 | fifo = edf | inconclusive | 1.062, 1.035, 1.062 |
| p99 liar @0.65 | fifo = edf | inconclusive | 0.919, 1.016, 0.947 |
| p99 liar @0.70 | fifo = edf | inconclusive | 0.967, 1.042, 0.939 |
| p99 liar @0.75 | fifo = edf | tie | 1.018, 1.000, 0.977 |
| p99 liar @0.80 | fifo = edf | inconclusive | 0.931, 1.044, 1.000 |
| p99 liar @0.85 | fifo = edf | tie | 1.027, 0.993, 1.007 |
| p99 liar @0.90 | fifo = edf | inconclusive | 0.943, 1.024, 1.206 |
| p99 liar @0.95 | fifo = edf | higher | 1.134, 1.463, 1.485 |
| SLO-load | fifo = prio+cap | tie | 1.000, 1.000, 1.000 |
| p99 short @0.50 | fifo = prio+cap | tie | 1.000, 0.981, 1.019 |
| p99 short @0.55 | fifo = prio+cap | tie | 1.000, 1.000, 1.000 |
| p99 short @0.60 | fifo = prio+cap | tie | 0.985, 1.000, 0.986 |
| p99 short @0.65 | fifo = prio+cap | tie | 0.964, 1.025, 1.025 |
| p99 short @0.70 | fifo = prio+cap | tie | 1.030, 1.000, 1.020 |
| p99 short @0.75 | fifo = prio+cap | tie | 1.040, 0.968, 1.008 |
| p99 short @0.80 | fifo = prio+cap | tie | 1.006, 0.982, 0.982 |
| p99 short @0.85 | fifo = prio+cap | inconclusive | 1.075, 1.013, 1.035 |
| p99 short @0.90 | fifo = prio+cap | inconclusive | 0.936, 1.092, 1.082 |
| p99 short @0.95 | fifo = prio+cap | inconclusive | 1.173, 1.026, 1.208 |
| p99 long @0.50 | fifo = prio+cap | tie | 1.000, 0.980, 1.010 |
| p99 long @0.55 | fifo = prio+cap | tie | 1.000, 0.991, 1.000 |
| p99 long @0.60 | fifo = prio+cap | tie | 1.000, 1.000, 0.991 |
| p99 long @0.65 | fifo = prio+cap | inconclusive | 0.947, 1.057, 1.016 |
| p99 long @0.70 | fifo = prio+cap | tie | 1.034, 1.028, 1.034 |
| p99 long @0.75 | fifo = prio+cap | tie | 1.035, 0.977, 1.006 |
| p99 long @0.80 | fifo = prio+cap | tie | 1.005, 0.972, 0.976 |
| p99 long @0.85 | fifo = prio+cap | inconclusive | 1.062, 1.004, 1.029 |
| p99 long @0.90 | fifo = prio+cap | inconclusive | 0.938, 1.092, 1.072 |
| p99 long @0.95 | fifo = prio+cap | inconclusive | 1.152, 1.026, 1.204 |
| p99 liar @0.50 | fifo = prio+cap | tie | 1.010, 0.950, 0.960 |
| p99 liar @0.55 | fifo = prio+cap | tie | 0.981, 1.019, 0.981 |
| p99 liar @0.60 | fifo = prio+cap | tie | 0.982, 1.000, 1.036 |
| p99 liar @0.65 | fifo = prio+cap | inconclusive | 0.904, 1.032, 0.977 |
| p99 liar @0.70 | fifo = prio+cap | tie | 1.033, 1.021, 1.041 |
| p99 liar @0.75 | fifo = prio+cap | inconclusive | 1.065, 0.965, 0.977 |
| p99 liar @0.80 | fifo = prio+cap | tie | 0.991, 1.020, 0.963 |
| p99 liar @0.85 | fifo = prio+cap | inconclusive | 1.098, 1.048, 1.037 |
| p99 liar @0.90 | fifo = prio+cap | inconclusive | 0.924, 1.088, 1.070 |
| p99 liar @0.95 | fifo = prio+cap | inconclusive | 1.114, 1.025, 1.200 |
| SLO-load | fifo = prio_edf+cap | tie | 1.000, 1.000, 1.000 |
| p99 short @0.50 | fifo = prio_edf+cap | tie | 1.000, 0.981, 1.019 |
| p99 short @0.55 | fifo = prio_edf+cap | tie | 0.983, 1.000, 0.983 |
| p99 short @0.60 | fifo = prio_edf+cap | tie | 0.985, 1.015, 0.986 |
| p99 short @0.65 | fifo = prio_edf+cap | inconclusive | 1.000, 1.063, 1.000 |
| p99 short @0.70 | fifo = prio_edf+cap | tie | 1.030, 1.030, 1.010 |
| p99 short @0.75 | fifo = prio_edf+cap | tie | 0.984, 1.000, 1.008 |
| p99 short @0.80 | fifo = prio_edf+cap | tie | 1.006, 1.000, 0.958 |
| p99 short @0.85 | fifo = prio_edf+cap | inconclusive | 1.051, 0.922, 1.039 |
| p99 short @0.90 | fifo = prio_edf+cap | inconclusive | 0.948, 0.919, 1.126 |
| p99 short @0.95 | fifo = prio_edf+cap | higher | 1.122, 1.094, 1.547 |
| p99 long @0.50 | fifo = prio_edf+cap | tie | 0.990, 0.980, 0.990 |
| p99 long @0.55 | fifo = prio_edf+cap | tie | 0.991, 0.991, 1.010 |
| p99 long @0.60 | fifo = prio_edf+cap | tie | 1.000, 1.009, 1.009 |
| p99 long @0.65 | fifo = prio_edf+cap | inconclusive | 0.970, 1.065, 0.984 |
| p99 long @0.70 | fifo = prio_edf+cap | tie | 1.048, 1.042, 1.021 |
| p99 long @0.75 | fifo = prio_edf+cap | tie | 0.977, 1.000, 1.006 |
| p99 long @0.80 | fifo = prio_edf+cap | tie | 1.000, 0.986, 0.957 |
| p99 long @0.85 | fifo = prio_edf+cap | inconclusive | 1.039, 0.924, 1.036 |
| p99 long @0.90 | fifo = prio_edf+cap | inconclusive | 0.954, 0.932, 1.106 |
| p99 long @0.95 | fifo = prio_edf+cap | higher | 1.120, 1.081, 1.520 |
| p99 liar @0.50 | fifo = prio_edf+cap | tie | 0.970, 0.950, 0.970 |
| p99 liar @0.55 | fifo = prio_edf+cap | tie | 0.981, 1.019, 1.019 |
| p99 liar @0.60 | fifo = prio_edf+cap | tie | 0.982, 1.009, 1.027 |
| p99 liar @0.65 | fifo = prio_edf+cap | inconclusive | 0.948, 1.056, 0.947 |
| p99 liar @0.70 | fifo = prio_edf+cap | tie | 0.973, 1.042, 0.986 |
| p99 liar @0.75 | fifo = prio_edf+cap | tie | 1.000, 1.023, 0.983 |
| p99 liar @0.80 | fifo = prio_edf+cap | tie | 1.005, 1.049, 0.972 |
| p99 liar @0.85 | fifo = prio_edf+cap | inconclusive | 1.047, 0.941, 1.045 |
| p99 liar @0.90 | fifo = prio_edf+cap | inconclusive | 0.929, 0.973, 1.149 |
| p99 liar @0.95 | fifo = prio_edf+cap | higher | 1.095, 1.080, 1.602 |
| SLO-load | fifo = edf+cap | tie | 0.986, 1.000, 1.000 |
| p99 short @0.50 | fifo = edf+cap | tie | 1.000, 1.000, 1.019 |
| p99 short @0.55 | fifo = edf+cap | tie | 1.000, 0.983, 1.000 |
| p99 short @0.60 | fifo = edf+cap | tie | 0.985, 1.000, 0.986 |
| p99 short @0.65 | fifo = edf+cap | inconclusive | 0.964, 1.051, 1.000 |
| p99 short @0.70 | fifo = edf+cap | tie | 1.020, 1.000, 1.010 |
| p99 short @0.75 | fifo = edf+cap | tie | 1.048, 0.984, 1.000 |
| p99 short @0.80 | fifo = edf+cap | tie | 1.006, 0.976, 1.006 |
| p99 short @0.85 | fifo = edf+cap | inconclusive | 1.121, 0.935, 1.004 |
| p99 short @0.90 | fifo = edf+cap | inconclusive | 0.897, 0.986, 1.085 |
| p99 short @0.95 | fifo = edf+cap | inconclusive | 1.014, 1.272, 1.208 |
| p99 long @0.50 | fifo = edf+cap | tie | 0.980, 0.980, 0.980 |
| p99 long @0.55 | fifo = edf+cap | tie | 1.000, 0.981, 1.010 |
| p99 long @0.60 | fifo = edf+cap | tie | 1.000, 0.991, 1.009 |
| p99 long @0.65 | fifo = edf+cap | inconclusive | 0.947, 1.073, 0.984 |
| p99 long @0.70 | fifo = edf+cap | tie | 1.034, 1.028, 1.014 |
| p99 long @0.75 | fifo = edf+cap | tie | 1.047, 0.977, 0.994 |
| p99 long @0.80 | fifo = edf+cap | tie | 1.014, 0.967, 1.009 |
| p99 long @0.85 | fifo = edf+cap | inconclusive | 1.109, 0.939, 1.000 |
| p99 long @0.90 | fifo = edf+cap | inconclusive | 0.898, 0.998, 1.064 |
| p99 long @0.95 | fifo = edf+cap | inconclusive | 0.998, 1.261, 1.195 |
| p99 liar @0.50 | fifo = edf+cap | tie | 1.000, 0.970, 0.970 |
| p99 liar @0.55 | fifo = edf+cap | inconclusive | 0.944, 0.981, 1.010 |
| p99 liar @0.60 | fifo = edf+cap | tie | 0.991, 1.018, 1.000 |
| p99 liar @0.65 | fifo = edf+cap | inconclusive | 0.933, 1.040, 0.992 |
| p99 liar @0.70 | fifo = edf+cap | tie | 1.007, 1.007, 0.973 |
| p99 liar @0.75 | fifo = edf+cap | inconclusive | 1.083, 0.983, 0.938 |
| p99 liar @0.80 | fifo = edf+cap | tie | 1.000, 1.034, 0.995 |
| p99 liar @0.85 | fifo = edf+cap | inconclusive | 1.106, 0.967, 1.049 |
| p99 liar @0.90 | fifo = edf+cap | inconclusive | 0.901, 0.958, 1.047 |
| p99 liar @0.95 | fifo = edf+cap | inconclusive | 0.964, 1.231, 1.262 |
| SLO-load | fifo = prio+promote | tie | 1.000, 1.000, 1.000 |
| p99 short @0.50 | fifo = prio+promote | tie | 1.000, 0.981, 1.000 |
| p99 short @0.55 | fifo = prio+promote | tie | 0.983, 0.983, 1.000 |
| p99 short @0.60 | fifo = prio+promote | tie | 1.015, 1.015, 0.986 |
| p99 short @0.65 | fifo = prio+promote | inconclusive | 1.000, 1.063, 1.000 |
| p99 short @0.70 | fifo = prio+promote | tie | 0.990, 1.010, 1.000 |
| p99 short @0.75 | fifo = prio+promote | tie | 0.984, 1.008, 1.016 |
| p99 short @0.80 | fifo = prio+promote | inconclusive | 1.018, 1.006, 1.073 |
| p99 short @0.85 | fifo = prio+promote | tie | 1.042, 1.022, 0.969 |
| p99 short @0.90 | fifo = prio+promote | inconclusive | 1.041, 1.098, 1.191 |
| p99 short @0.95 | fifo = prio+promote | inconclusive | 1.223, 1.274, 1.046 |
| p99 long @0.50 | fifo = prio+promote | tie | 0.990, 0.980, 1.000 |
| p99 long @0.55 | fifo = prio+promote | tie | 0.991, 0.981, 1.010 |
| p99 long @0.60 | fifo = prio+promote | tie | 1.018, 1.026, 0.991 |
| p99 long @0.65 | fifo = prio+promote | inconclusive | 1.000, 1.065, 0.992 |
| p99 long @0.70 | fifo = prio+promote | tie | 0.993, 1.021, 1.021 |
| p99 long @0.75 | fifo = prio+promote | tie | 1.000, 1.006, 1.012 |
| p99 long @0.80 | fifo = prio+promote | inconclusive | 1.009, 0.995, 1.076 |
| p99 long @0.85 | fifo = prio+promote | tie | 1.039, 1.025, 0.971 |
| p99 long @0.90 | fifo = prio+promote | inconclusive | 1.046, 1.092, 1.157 |
| p99 long @0.95 | fifo = prio+promote | inconclusive | 1.207, 1.274, 1.034 |
| p99 liar @0.50 | fifo = prio+promote | tie | 0.980, 0.950, 0.960 |
| p99 liar @0.55 | fifo = prio+promote | tie | 0.953, 1.000, 1.019 |
| p99 liar @0.60 | fifo = prio+promote | tie | 1.035, 1.044, 1.036 |
| p99 liar @0.65 | fifo = prio+promote | tie | 1.007, 1.040, 0.977 |
| p99 liar @0.70 | fifo = prio+promote | inconclusive | 0.973, 1.056, 0.993 |
| p99 liar @0.75 | fifo = prio+promote | tie | 0.976, 1.029, 0.989 |
| p99 liar @0.80 | fifo = prio+promote | inconclusive | 0.991, 1.025, 1.075 |
| p99 liar @0.85 | fifo = prio+promote | tie | 1.027, 1.048, 0.996 |
| p99 liar @0.90 | fifo = prio+promote | inconclusive | 1.009, 1.081, 1.180 |
| p99 liar @0.95 | fifo = prio+promote | higher | 1.167, 1.243, 1.078 |
| SLO-load | fifo = prio_edf+promote | tie | 1.000, 1.000, 0.986 |
| p99 short @0.50 | fifo = prio_edf+promote | tie | 1.000, 0.981, 1.000 |
| p99 short @0.55 | fifo = prio_edf+promote | tie | 0.983, 1.000, 1.017 |
| p99 short @0.60 | fifo = prio_edf+promote | tie | 1.000, 1.015, 1.000 |
| p99 short @0.65 | fifo = prio_edf+promote | tie | 0.976, 1.000, 1.000 |
| p99 short @0.70 | fifo = prio_edf+promote | tie | 1.000, 0.990, 1.020 |
| p99 short @0.75 | fifo = prio_edf+promote | tie | 1.048, 1.016, 1.024 |
| p99 short @0.80 | fifo = prio_edf+promote | tie | 1.000, 1.012, 1.000 |
| p99 short @0.85 | fifo = prio_edf+promote | inconclusive | 1.070, 1.022, 1.039 |
| p99 short @0.90 | fifo = prio_edf+promote | inconclusive | 0.928, 1.033, 1.214 |
| p99 short @0.95 | fifo = prio_edf+promote | higher | 1.314, 1.514, 1.203 |
| p99 long @0.50 | fifo = prio_edf+promote | tie | 0.990, 0.970, 0.990 |
| p99 long @0.55 | fifo = prio_edf+promote | tie | 0.991, 1.000, 1.010 |
| p99 long @0.60 | fifo = prio_edf+promote | tie | 1.009, 1.009, 1.018 |
| p99 long @0.65 | fifo = prio_edf+promote | tie | 0.985, 1.016, 1.008 |
| p99 long @0.70 | fifo = prio_edf+promote | tie | 0.986, 1.014, 1.034 |
| p99 long @0.75 | fifo = prio_edf+promote | tie | 1.035, 1.011, 1.012 |
| p99 long @0.80 | fifo = prio_edf+promote | tie | 0.995, 1.005, 1.000 |
| p99 long @0.85 | fifo = prio_edf+promote | inconclusive | 1.058, 1.022, 1.026 |
| p99 long @0.90 | fifo = prio_edf+promote | inconclusive | 0.945, 1.041, 1.193 |
| p99 long @0.95 | fifo = prio_edf+promote | higher | 1.276, 1.500, 1.199 |
| p99 liar @0.50 | fifo = prio_edf+promote | tie | 0.970, 0.990, 0.960 |
| p99 liar @0.55 | fifo = prio_edf+promote | tie | 0.991, 1.048, 1.000 |
| p99 liar @0.60 | fifo = prio_edf+promote | tie | 0.982, 1.000, 1.009 |
| p99 liar @0.65 | fifo = prio_edf+promote | inconclusive | 0.948, 0.984, 0.947 |
| p99 liar @0.70 | fifo = prio_edf+promote | tie | 0.973, 1.035, 1.048 |
| p99 liar @0.75 | fifo = prio_edf+promote | inconclusive | 1.125, 1.075, 0.977 |
| p99 liar @0.80 | fifo = prio_edf+promote | tie | 0.991, 1.039, 0.981 |
| p99 liar @0.85 | fifo = prio_edf+promote | inconclusive | 1.078, 1.037, 1.060 |
| p99 liar @0.90 | fifo = prio_edf+promote | inconclusive | 0.936, 1.029, 1.214 |
| p99 liar @0.95 | fifo = prio_edf+promote | higher | 1.278, 1.436, 1.284 |
| SLO-load | prio = prio_edf | tie | 0.986, 1.000, 1.000 |
| p99 short @0.50 | prio = prio_edf | tie | 1.019, 1.019, 1.000 |
| p99 short @0.55 | prio = prio_edf | tie | 1.017, 1.000, 0.983 |
| p99 short @0.60 | prio = prio_edf | tie | 1.000, 0.985, 1.015 |
| p99 short @0.65 | prio = prio_edf | tie | 0.988, 0.988, 0.988 |
| p99 short @0.70 | prio = prio_edf | tie | 0.980, 1.010, 0.990 |
| p99 short @0.75 | prio = prio_edf | tie | 0.953, 1.008, 0.961 |
| p99 short @0.80 | prio = prio_edf | inconclusive | 1.019, 1.019, 1.095 |
| p99 short @0.85 | prio = prio_edf | tie | 0.978, 0.996, 1.004 |
| p99 short @0.90 | prio = prio_edf | inconclusive | 0.990, 1.129, 0.935 |
| p99 short @0.95 | prio = prio_edf | inconclusive | 1.364, 1.039, 0.664 |
| p99 long @0.50 | prio = prio_edf | tie | 1.010, 1.010, 1.000 |
| p99 long @0.55 | prio = prio_edf | tie | 1.010, 1.019, 0.990 |
| p99 long @0.60 | prio = prio_edf | tie | 1.009, 0.991, 1.018 |
| p99 long @0.65 | prio = prio_edf | tie | 0.992, 0.962, 1.000 |
| p99 long @0.70 | prio = prio_edf | tie | 1.000, 1.013, 0.987 |
| p99 long @0.75 | prio = prio_edf | tie | 0.961, 0.994, 0.961 |
| p99 long @0.80 | prio = prio_edf | inconclusive | 1.019, 1.024, 1.098 |
| p99 long @0.85 | prio = prio_edf | tie | 0.985, 0.989, 1.007 |
| p99 long @0.90 | prio = prio_edf | inconclusive | 0.979, 1.125, 0.940 |
| p99 long @0.95 | prio = prio_edf | inconclusive | 1.354, 1.027, 0.666 |
| p99 liar @0.50 | prio = prio_edf | tie | 1.000, 0.960, 1.010 |
| p99 liar @0.55 | prio = prio_edf | tie | 0.991, 1.029, 0.972 |
| p99 liar @0.60 | prio = prio_edf | tie | 0.991, 1.000, 1.036 |
| p99 liar @0.65 | prio = prio_edf | tie | 1.039, 1.031, 1.023 |
| p99 liar @0.70 | prio = prio_edf | tie | 1.042, 0.993, 1.000 |
| p99 liar @0.75 | prio = prio_edf | tie | 0.977, 1.000, 0.988 |
| p99 liar @0.80 | prio = prio_edf | inconclusive | 0.990, 1.029, 1.084 |
| p99 liar @0.85 | prio = prio_edf | tie | 0.993, 0.954, 0.996 |
| p99 liar @0.90 | prio = prio_edf | inconclusive | 0.998, 1.110, 1.000 |
| p99 liar @0.95 | prio = prio_edf | inconclusive | 1.324, 1.012, 0.639 |
| SLO-load | prio = edf | tie | 1.000, 1.000, 1.000 |
| p99 short @0.50 | prio = edf | tie | 1.000, 1.000, 1.019 |
| p99 short @0.55 | prio = edf | tie | 1.017, 0.983, 0.983 |
| p99 short @0.60 | prio = edf | tie | 1.015, 1.000, 1.030 |
| p99 short @0.65 | prio = edf | tie | 0.976, 1.012, 0.988 |
| p99 short @0.70 | prio = edf | tie | 0.970, 0.980, 0.971 |
| p99 short @0.75 | prio = edf | tie | 0.977, 1.008, 0.977 |
| p99 short @0.80 | prio = edf | tie | 1.006, 1.000, 1.032 |
| p99 short @0.85 | prio = edf | inconclusive | 0.961, 0.939, 1.000 |
| p99 short @0.90 | prio = edf | inconclusive | 0.959, 1.129, 0.971 |
| p99 short @0.95 | prio = edf | inconclusive | 1.063, 1.418, 0.907 |
| p99 long @0.50 | prio = edf | tie | 0.980, 0.980, 1.010 |
| p99 long @0.55 | prio = edf | tie | 1.029, 1.000, 1.000 |
| p99 long @0.60 | prio = edf | tie | 1.027, 0.991, 1.018 |
| p99 long @0.65 | prio = edf | tie | 0.977, 0.992, 0.992 |
| p99 long @0.70 | prio = edf | tie | 1.000, 0.993, 0.973 |
| p99 long @0.75 | prio = edf | tie | 0.961, 0.994, 0.978 |
| p99 long @0.80 | prio = edf | tie | 1.000, 1.005, 1.029 |
| p99 long @0.85 | prio = edf | inconclusive | 0.964, 0.938, 0.985 |
| p99 long @0.90 | prio = edf | inconclusive | 0.952, 1.122, 0.978 |
| p99 long @0.95 | prio = edf | inconclusive | 1.070, 1.399, 0.901 |
| p99 liar @0.50 | prio = edf | tie | 1.010, 0.970, 1.020 |
| p99 liar @0.55 | prio = edf | tie | 1.028, 0.981, 0.972 |
| p99 liar @0.60 | prio = edf | inconclusive | 1.034, 1.026, 1.082 |
| p99 liar @0.65 | prio = edf | tie | 0.976, 0.992, 0.984 |
| p99 liar @0.70 | prio = edf | inconclusive | 1.021, 0.993, 0.945 |
| p99 liar @0.75 | prio = edf | tie | 0.972, 0.972, 1.012 |
| p99 liar @0.80 | prio = edf | inconclusive | 0.990, 1.014, 1.059 |
| p99 liar @0.85 | prio = edf | tie | 0.970, 0.954, 0.964 |
| p99 liar @0.90 | prio = edf | inconclusive | 0.941, 1.100, 1.018 |
| p99 liar @0.95 | prio = edf | inconclusive | 1.103, 1.364, 0.865 |
| SLO-load | prio = prio+cap | tie | 1.000, 1.000, 1.000 |
| p99 short @0.50 | prio = prio+cap | tie | 1.000, 1.000, 1.019 |
| p99 short @0.55 | prio = prio+cap | tie | 1.017, 1.017, 1.000 |
| p99 short @0.60 | prio = prio+cap | tie | 1.000, 1.000, 1.030 |
| p99 short @0.65 | prio = prio+cap | tie | 0.976, 0.976, 1.012 |
| p99 short @0.70 | prio = prio+cap | tie | 1.010, 0.980, 1.000 |
| p99 short @0.75 | prio = prio+cap | tie | 1.008, 0.992, 0.977 |
| p99 short @0.80 | prio = prio+cap | inconclusive | 1.069, 1.000, 1.025 |
| p99 short @0.85 | prio = prio+cap | inconclusive | 1.004, 1.026, 1.058 |
| p99 short @0.90 | prio = prio+cap | inconclusive | 0.940, 1.210, 0.887 |
| p99 short @0.95 | prio = prio+cap | inconclusive | 1.091, 0.962, 0.743 |
| p99 long @0.50 | prio = prio+cap | tie | 1.000, 0.990, 1.020 |
| p99 long @0.55 | prio = prio+cap | tie | 1.019, 1.029, 1.000 |
| p99 long @0.60 | prio = prio+cap | tie | 1.000, 0.991, 1.009 |
| p99 long @0.65 | prio = prio+cap | tie | 0.969, 0.985, 1.008 |
| p99 long @0.70 | prio = prio+cap | tie | 1.027, 0.993, 1.007 |
| p99 long @0.75 | prio = prio+cap | tie | 1.000, 0.983, 0.972 |
| p99 long @0.80 | prio = prio+cap | inconclusive | 1.058, 0.995, 1.010 |
| p99 long @0.85 | prio = prio+cap | tie | 0.996, 1.015, 1.044 |
| p99 long @0.90 | prio = prio+cap | inconclusive | 0.933, 1.194, 0.898 |
| p99 long @0.95 | prio = prio+cap | inconclusive | 1.093, 0.962, 0.748 |
| p99 liar @0.50 | prio = prio+cap | tie | 1.010, 0.950, 0.990 |
| p99 liar @0.55 | prio = prio+cap | tie | 0.991, 1.039, 0.963 |
| p99 liar @0.60 | prio = prio+cap | inconclusive | 0.957, 0.991, 1.055 |
| p99 liar @0.65 | prio = prio+cap | tie | 0.961, 1.008, 1.016 |
| p99 liar @0.70 | prio = prio+cap | inconclusive | 1.092, 0.973, 1.048 |
| p99 liar @0.75 | prio = prio+cap | inconclusive | 1.017, 0.938, 1.012 |
| p99 liar @0.80 | prio = prio+cap | inconclusive | 1.054, 0.990, 1.020 |
| p99 liar @0.85 | prio = prio+cap | tie | 1.037, 1.007, 0.993 |
| p99 liar @0.90 | prio = prio+cap | inconclusive | 0.922, 1.168, 0.903 |
| p99 liar @0.95 | prio = prio+cap | inconclusive | 1.084, 0.955, 0.699 |
| SLO-load | prio = prio_edf+cap | tie | 1.000, 1.000, 1.000 |
| p99 short @0.50 | prio = prio_edf+cap | tie | 1.000, 1.000, 1.019 |
| p99 short @0.55 | prio = prio_edf+cap | tie | 1.000, 1.017, 0.983 |
| p99 short @0.60 | prio = prio_edf+cap | tie | 1.000, 1.015, 1.030 |
| p99 short @0.65 | prio = prio_edf+cap | tie | 1.012, 1.012, 0.988 |
| p99 short @0.70 | prio = prio_edf+cap | tie | 1.010, 1.010, 0.990 |
| p99 short @0.75 | prio = prio_edf+cap | tie | 0.953, 1.024, 0.977 |
| p99 short @0.80 | prio = prio_edf+cap | inconclusive | 1.069, 1.019, 1.000 |
| p99 short @0.85 | prio = prio_edf+cap | inconclusive | 0.983, 0.934, 1.063 |
| p99 short @0.90 | prio = prio_edf+cap | inconclusive | 0.953, 1.018, 0.923 |
| p99 short @0.95 | prio = prio_edf+cap | tie | 1.044, 1.026, 0.951 |
| p99 long @0.50 | prio = prio_edf+cap | tie | 0.990, 0.990, 1.000 |
| p99 long @0.55 | prio = prio_edf+cap | tie | 1.010, 1.029, 1.010 |
| p99 long @0.60 | prio = prio_edf+cap | tie | 1.000, 1.000, 1.027 |
| p99 long @0.65 | prio = prio_edf+cap | tie | 0.992, 0.992, 0.977 |
| p99 long @0.70 | prio = prio_edf+cap | tie | 1.041, 1.007, 0.993 |
| p99 long @0.75 | prio = prio_edf+cap | inconclusive | 0.944, 1.006, 0.972 |
| p99 long @0.80 | prio = prio_edf+cap | inconclusive | 1.053, 1.010, 0.990 |
| p99 long @0.85 | prio = prio_edf+cap | inconclusive | 0.975, 0.935, 1.052 |
| p99 long @0.90 | prio = prio_edf+cap | inconclusive | 0.949, 1.019, 0.927 |
| p99 long @0.95 | prio = prio_edf+cap | inconclusive | 1.062, 1.013, 0.944 |
| p99 liar @0.50 | prio = prio_edf+cap | tie | 0.970, 0.950, 1.000 |
| p99 liar @0.55 | prio = prio_edf+cap | tie | 0.991, 1.039, 1.000 |
| p99 liar @0.60 | prio = prio_edf+cap | tie | 0.957, 1.000, 1.045 |
| p99 liar @0.65 | prio = prio_edf+cap | tie | 1.008, 1.031, 0.984 |
| p99 liar @0.70 | prio = prio_edf+cap | tie | 1.028, 0.993, 0.993 |
| p99 liar @0.75 | prio = prio_edf+cap | tie | 0.955, 0.994, 1.018 |
| p99 liar @0.80 | prio = prio_edf+cap | inconclusive | 1.068, 1.019, 1.030 |
| p99 liar @0.85 | prio = prio_edf+cap | inconclusive | 0.989, 0.904, 1.000 |
| p99 liar @0.90 | prio = prio_edf+cap | inconclusive | 0.927, 1.045, 0.969 |
| p99 liar @0.95 | prio = prio_edf+cap | inconclusive | 1.065, 1.007, 0.933 |
| SLO-load | prio = edf+cap | tie | 0.986, 1.000, 1.000 |
| p99 short @0.50 | prio = edf+cap | tie | 1.000, 1.019, 1.019 |
| p99 short @0.55 | prio = edf+cap | tie | 1.017, 1.000, 1.000 |
| p99 short @0.60 | prio = edf+cap | tie | 1.000, 1.000, 1.030 |
| p99 short @0.65 | prio = edf+cap | tie | 0.976, 1.000, 0.988 |
| p99 short @0.70 | prio = edf+cap | tie | 1.000, 0.980, 0.990 |
| p99 short @0.75 | prio = edf+cap | tie | 1.016, 1.008, 0.969 |
| p99 short @0.80 | prio = edf+cap | inconclusive | 1.069, 0.994, 1.051 |
| p99 short @0.85 | prio = edf+cap | inconclusive | 1.048, 0.947, 1.027 |
| p99 short @0.90 | prio = edf+cap | inconclusive | 0.902, 1.093, 0.889 |
| p99 short @0.95 | prio = edf+cap | inconclusive | 0.943, 1.193, 0.743 |
| p99 long @0.50 | prio = edf+cap | tie | 0.980, 0.990, 0.990 |
| p99 long @0.55 | prio = edf+cap | tie | 1.019, 1.019, 1.010 |
| p99 long @0.60 | prio = edf+cap | tie | 1.000, 0.983, 1.027 |
| p99 long @0.65 | prio = edf+cap | tie | 0.969, 1.000, 0.977 |
| p99 long @0.70 | prio = edf+cap | tie | 1.027, 0.993, 0.987 |
| p99 long @0.75 | prio = edf+cap | tie | 1.011, 0.983, 0.961 |
| p99 long @0.80 | prio = edf+cap | inconclusive | 1.068, 0.990, 1.044 |
| p99 long @0.85 | prio = edf+cap | inconclusive | 1.040, 0.949, 1.015 |
| p99 long @0.90 | prio = edf+cap | inconclusive | 0.894, 1.090, 0.892 |
| p99 long @0.95 | prio = edf+cap | inconclusive | 0.947, 1.182, 0.742 |
| p99 liar @0.50 | prio = edf+cap | tie | 1.000, 0.970, 1.000 |
| p99 liar @0.55 | prio = edf+cap | tie | 0.953, 1.000, 0.991 |
| p99 liar @0.60 | prio = edf+cap | tie | 0.966, 1.009, 1.018 |
| p99 liar @0.65 | prio = edf+cap | tie | 0.992, 1.016, 1.031 |
| p99 liar @0.70 | prio = edf+cap | inconclusive | 1.063, 0.960, 0.979 |
| p99 liar @0.75 | prio = edf+cap | tie | 1.034, 0.955, 0.971 |
| p99 liar @0.80 | prio = edf+cap | inconclusive | 1.063, 1.005, 1.054 |
| p99 liar @0.85 | prio = edf+cap | inconclusive | 1.044, 0.929, 1.004 |
| p99 liar @0.90 | prio = edf+cap | inconclusive | 0.899, 1.029, 0.883 |
| p99 liar @0.95 | prio = edf+cap | inconclusive | 0.938, 1.148, 0.735 |
| SLO-load | prio = prio+promote | tie | 1.000, 1.000, 1.000 |
| p99 short @0.50 | prio = prio+promote | tie | 1.000, 1.000, 1.000 |
| p99 short @0.55 | prio = prio+promote | tie | 1.000, 1.000, 1.000 |
| p99 short @0.60 | prio = prio+promote | tie | 1.030, 1.015, 1.030 |
| p99 short @0.65 | prio = prio+promote | tie | 1.012, 1.012, 0.988 |
| p99 short @0.70 | prio = prio+promote | tie | 0.970, 0.990, 0.980 |
| p99 short @0.75 | prio = prio+promote | tie | 0.953, 1.033, 0.984 |
| p99 short @0.80 | prio = prio+promote | inconclusive | 1.082, 1.025, 1.120 |
| p99 short @0.85 | prio = prio+promote | tie | 0.974, 1.035, 0.991 |
| p99 short @0.90 | prio = prio+promote | inconclusive | 1.047, 1.216, 0.976 |
| p99 short @0.95 | prio = prio+promote | inconclusive | 1.138, 1.194, 0.643 |
| p99 long @0.50 | prio = prio+promote | tie | 0.990, 0.990, 1.010 |
| p99 long @0.55 | prio = prio+promote | tie | 1.010, 1.019, 1.010 |
| p99 long @0.60 | prio = prio+promote | tie | 1.018, 1.017, 1.009 |
| p99 long @0.65 | prio = prio+promote | tie | 1.023, 0.992, 0.984 |
| p99 long @0.70 | prio = prio+promote | tie | 0.986, 0.987, 0.993 |
| p99 long @0.75 | prio = prio+promote | tie | 0.966, 1.012, 0.978 |
| p99 long @0.80 | prio = prio+promote | inconclusive | 1.063, 1.019, 1.113 |
| p99 long @0.85 | prio = prio+promote | tie | 0.975, 1.036, 0.985 |
| p99 long @0.90 | prio = prio+promote | inconclusive | 1.041, 1.194, 0.970 |
| p99 long @0.95 | prio = prio+promote | inconclusive | 1.145, 1.194, 0.642 |
| p99 liar @0.50 | prio = prio+promote | tie | 0.980, 0.950, 0.990 |
| p99 liar @0.55 | prio = prio+promote | tie | 0.962, 1.019, 1.000 |
| p99 liar @0.60 | prio = prio+promote | inconclusive | 1.009, 1.035, 1.055 |
| p99 liar @0.65 | prio = prio+promote | inconclusive | 1.071, 1.016, 1.016 |
| p99 liar @0.70 | prio = prio+promote | tie | 1.028, 1.007, 1.000 |
| p99 liar @0.75 | prio = prio+promote | inconclusive | 0.932, 1.000, 1.024 |
| p99 liar @0.80 | prio = prio+promote | inconclusive | 1.054, 0.995, 1.139 |
| p99 liar @0.85 | prio = prio+promote | tie | 0.970, 1.007, 0.954 |
| p99 liar @0.90 | prio = prio+promote | inconclusive | 1.007, 1.160, 0.996 |
| p99 liar @0.95 | prio = prio+promote | inconclusive | 1.136, 1.159, 0.628 |
| SLO-load | prio = prio_edf+promote | tie | 1.000, 1.000, 0.986 |
| p99 short @0.50 | prio = prio_edf+promote | tie | 1.000, 1.000, 1.000 |
| p99 short @0.55 | prio = prio_edf+promote | tie | 1.000, 1.017, 1.017 |
| p99 short @0.60 | prio = prio_edf+promote | tie | 1.015, 1.015, 1.045 |
| p99 short @0.65 | prio = prio_edf+promote | tie | 0.988, 0.952, 0.988 |
| p99 short @0.70 | prio = prio_edf+promote | tie | 0.980, 0.971, 1.000 |
| p99 short @0.75 | prio = prio_edf+promote | tie | 1.016, 1.041, 0.992 |
| p99 short @0.80 | prio = prio_edf+promote | inconclusive | 1.063, 1.031, 1.044 |
| p99 short @0.85 | prio = prio_edf+promote | inconclusive | 1.000, 1.035, 1.063 |
| p99 short @0.90 | prio = prio_edf+promote | inconclusive | 0.933, 1.144, 0.995 |
| p99 short @0.95 | prio = prio_edf+promote | inconclusive | 1.222, 1.420, 0.740 |
| p99 long @0.50 | prio = prio_edf+promote | tie | 0.990, 0.980, 1.000 |
| p99 long @0.55 | prio = prio_edf+promote | tie | 1.010, 1.039, 1.010 |
| p99 long @0.60 | prio = prio_edf+promote | tie | 1.009, 1.000, 1.036 |
| p99 long @0.65 | prio = prio_edf+promote | inconclusive | 1.008, 0.947, 1.000 |
| p99 long @0.70 | prio = prio_edf+promote | tie | 0.979, 0.980, 1.007 |
| p99 long @0.75 | prio = prio_edf+promote | tie | 1.000, 1.017, 0.978 |
| p99 long @0.80 | prio = prio_edf+promote | tie | 1.049, 1.029, 1.034 |
| p99 long @0.85 | prio = prio_edf+promote | tie | 0.993, 1.033, 1.041 |
| p99 long @0.90 | prio = prio_edf+promote | inconclusive | 0.940, 1.138, 1.000 |
| p99 long @0.95 | prio = prio_edf+promote | inconclusive | 1.210, 1.407, 0.745 |
| p99 liar @0.50 | prio = prio_edf+promote | tie | 0.970, 0.990, 0.990 |
| p99 liar @0.55 | prio = prio_edf+promote | inconclusive | 1.000, 1.068, 0.981 |
| p99 liar @0.60 | prio = prio_edf+promote | tie | 0.957, 0.991, 1.027 |
| p99 liar @0.65 | prio = prio_edf+promote | tie | 1.008, 0.961, 0.984 |
| p99 liar @0.70 | prio = prio_edf+promote | inconclusive | 1.028, 0.987, 1.055 |
| p99 liar @0.75 | prio = prio_edf+promote | inconclusive | 1.074, 1.045, 1.012 |
| p99 liar @0.80 | prio = prio_edf+promote | inconclusive | 1.054, 1.010, 1.040 |
| p99 liar @0.85 | prio = prio_edf+promote | tie | 1.019, 0.996, 1.014 |
| p99 liar @0.90 | prio = prio_edf+promote | inconclusive | 0.934, 1.105, 1.024 |
| p99 liar @0.95 | prio = prio_edf+promote | inconclusive | 1.243, 1.339, 0.748 |
| SLO-load | prio_edf = edf | tie | 1.014, 1.000, 1.000 |
| p99 short @0.50 | prio_edf = edf | tie | 0.981, 0.981, 1.019 |
| p99 short @0.55 | prio_edf = edf | tie | 1.000, 0.983, 1.000 |
| p99 short @0.60 | prio_edf = edf | tie | 1.015, 1.015, 1.015 |
| p99 short @0.65 | prio_edf = edf | tie | 0.988, 1.024, 1.000 |
| p99 short @0.70 | prio_edf = edf | tie | 0.990, 0.971, 0.980 |
| p99 short @0.75 | prio_edf = edf | tie | 1.025, 1.000, 1.016 |
| p99 short @0.80 | prio_edf = edf | inconclusive | 0.988, 0.982, 0.942 |
| p99 short @0.85 | prio_edf = edf | inconclusive | 0.982, 0.943, 0.996 |
| p99 short @0.90 | prio_edf = edf | tie | 0.969, 1.000, 1.039 |
| p99 short @0.95 | prio_edf = edf | inconclusive | 0.780, 1.364, 1.365 |
| p99 long @0.50 | prio_edf = edf | tie | 0.970, 0.970, 1.010 |
| p99 long @0.55 | prio_edf = edf | tie | 1.019, 0.981, 1.010 |
| p99 long @0.60 | prio_edf = edf | tie | 1.018, 1.000, 1.000 |
| p99 long @0.65 | prio_edf = edf | tie | 0.984, 1.031, 0.992 |
| p99 long @0.70 | prio_edf = edf | tie | 1.000, 0.980, 0.986 |
| p99 long @0.75 | prio_edf = edf | tie | 1.000, 1.000, 1.018 |
| p99 long @0.80 | prio_edf = edf | inconclusive | 0.981, 0.981, 0.938 |
| p99 long @0.85 | prio_edf = edf | inconclusive | 0.978, 0.949, 0.978 |
| p99 long @0.90 | prio_edf = edf | tie | 0.972, 0.998, 1.041 |
| p99 long @0.95 | prio_edf = edf | inconclusive | 0.791, 1.362, 1.352 |
| p99 liar @0.50 | prio_edf = edf | tie | 1.010, 1.010, 1.010 |
| p99 liar @0.55 | prio_edf = edf | tie | 1.038, 0.953, 1.000 |
| p99 liar @0.60 | prio_edf = edf | tie | 1.043, 1.026, 1.044 |
| p99 liar @0.65 | prio_edf = edf | inconclusive | 0.939, 0.962, 0.962 |
| p99 liar @0.70 | prio_edf = edf | inconclusive | 0.980, 1.000, 0.945 |
| p99 liar @0.75 | prio_edf = edf | tie | 0.994, 0.972, 1.024 |
| p99 liar @0.80 | prio_edf = edf | tie | 1.000, 0.986, 0.977 |
| p99 liar @0.85 | prio_edf = edf | tie | 0.978, 1.000, 0.968 |
| p99 liar @0.90 | prio_edf = edf | inconclusive | 0.943, 0.991, 1.018 |
| p99 liar @0.95 | prio_edf = edf | inconclusive | 0.833, 1.347, 1.354 |
| SLO-load | prio_edf = prio+cap | tie | 1.014, 1.000, 1.000 |
| p99 short @0.50 | prio_edf = prio+cap | tie | 0.981, 0.981, 1.019 |
| p99 short @0.55 | prio_edf = prio+cap | tie | 1.000, 1.017, 1.017 |
| p99 short @0.60 | prio_edf = prio+cap | tie | 1.000, 1.015, 1.015 |
| p99 short @0.65 | prio_edf = prio+cap | tie | 0.988, 0.988, 1.025 |
| p99 short @0.70 | prio_edf = prio+cap | tie | 1.030, 0.971, 1.010 |
| p99 short @0.75 | prio_edf = prio+cap | inconclusive | 1.057, 0.984, 1.016 |
| p99 short @0.80 | prio_edf = prio+cap | inconclusive | 1.049, 0.982, 0.936 |
| p99 short @0.85 | prio_edf = prio+cap | inconclusive | 1.027, 1.031, 1.054 |
| p99 short @0.90 | prio_edf = prio+cap | inconclusive | 0.950, 1.072, 0.949 |
| p99 short @0.95 | prio_edf = prio+cap | inconclusive | 0.800, 0.926, 1.118 |
| p99 long @0.50 | prio_edf = prio+cap | tie | 0.990, 0.980, 1.020 |
| p99 long @0.55 | prio_edf = prio+cap | tie | 1.010, 1.010, 1.010 |
| p99 long @0.60 | prio_edf = prio+cap | tie | 0.991, 1.000, 0.991 |
| p99 long @0.65 | prio_edf = prio+cap | tie | 0.977, 1.024, 1.008 |
| p99 long @0.70 | prio_edf = prio+cap | tie | 1.027, 0.980, 1.020 |
| p99 long @0.75 | prio_edf = prio+cap | tie | 1.041, 0.988, 1.012 |
| p99 long @0.80 | prio_edf = prio+cap | inconclusive | 1.038, 0.972, 0.920 |
| p99 long @0.85 | prio_edf = prio+cap | tie | 1.011, 1.026, 1.037 |
| p99 long @0.90 | prio_edf = prio+cap | inconclusive | 0.953, 1.061, 0.956 |
| p99 long @0.95 | prio_edf = prio+cap | inconclusive | 0.807, 0.937, 1.122 |
| p99 liar @0.50 | prio_edf = prio+cap | tie | 1.010, 0.990, 0.980 |
| p99 liar @0.55 | prio_edf = prio+cap | tie | 1.000, 1.009, 0.990 |
| p99 liar @0.60 | prio_edf = prio+cap | tie | 0.965, 0.991, 1.018 |
| p99 liar @0.65 | prio_edf = prio+cap | inconclusive | 0.924, 0.977, 0.992 |
| p99 liar @0.70 | prio_edf = prio+cap | tie | 1.047, 0.980, 1.048 |
| p99 liar @0.75 | prio_edf = prio+cap | inconclusive | 1.041, 0.938, 1.024 |
| p99 liar @0.80 | prio_edf = prio+cap | inconclusive | 1.064, 0.963, 0.941 |
| p99 liar @0.85 | prio_edf = prio+cap | inconclusive | 1.045, 1.056, 0.996 |
| p99 liar @0.90 | prio_edf = prio+cap | inconclusive | 0.924, 1.052, 0.903 |
| p99 liar @0.95 | prio_edf = prio+cap | inconclusive | 0.819, 0.944, 1.094 |
| SLO-load | prio_edf = prio_edf+cap | tie | 1.014, 1.000, 1.000 |
| p99 short @0.50 | prio_edf = prio_edf+cap | tie | 0.981, 0.981, 1.019 |
| p99 short @0.55 | prio_edf = prio_edf+cap | tie | 0.983, 1.017, 1.000 |
| p99 short @0.60 | prio_edf = prio_edf+cap | tie | 1.000, 1.030, 1.015 |
| p99 short @0.65 | prio_edf = prio_edf+cap | tie | 1.025, 1.024, 1.000 |
| p99 short @0.70 | prio_edf = prio_edf+cap | tie | 1.030, 1.000, 1.000 |
| p99 short @0.75 | prio_edf = prio_edf+cap | tie | 1.000, 1.016, 1.016 |
| p99 short @0.80 | prio_edf = prio_edf+cap | inconclusive | 1.049, 1.000, 0.913 |
| p99 short @0.85 | prio_edf = prio_edf+cap | inconclusive | 1.004, 0.938, 1.058 |
| p99 short @0.90 | prio_edf = prio_edf+cap | inconclusive | 0.963, 0.902, 0.987 |
| p99 short @0.95 | prio_edf = prio_edf+cap | inconclusive | 0.765, 0.987, 1.432 |
| p99 long @0.50 | prio_edf = prio_edf+cap | tie | 0.980, 0.980, 1.000 |
| p99 long @0.55 | prio_edf = prio_edf+cap | tie | 1.000, 1.010, 1.019 |
| p99 long @0.60 | prio_edf = prio_edf+cap | tie | 0.991, 1.009, 1.009 |
| p99 long @0.65 | prio_edf = prio_edf+cap | tie | 1.000, 1.031, 0.977 |
| p99 long @0.70 | prio_edf = prio_edf+cap | tie | 1.041, 0.993, 1.007 |
| p99 long @0.75 | prio_edf = prio_edf+cap | tie | 0.982, 1.012, 1.012 |
| p99 long @0.80 | prio_edf = prio_edf+cap | inconclusive | 1.033, 0.986, 0.902 |
| p99 long @0.85 | prio_edf = prio_edf+cap | inconclusive | 0.989, 0.945, 1.044 |
| p99 long @0.90 | prio_edf = prio_edf+cap | inconclusive | 0.969, 0.905, 0.986 |
| p99 long @0.95 | prio_edf = prio_edf+cap | inconclusive | 0.785, 0.987, 1.417 |
| p99 liar @0.50 | prio_edf = prio_edf+cap | tie | 0.970, 0.990, 0.990 |
| p99 liar @0.55 | prio_edf = prio_edf+cap | tie | 1.000, 1.009, 1.029 |
| p99 liar @0.60 | prio_edf = prio_edf+cap | tie | 0.965, 1.000, 1.009 |
| p99 liar @0.65 | prio_edf = prio_edf+cap | tie | 0.970, 1.000, 0.962 |
| p99 liar @0.70 | prio_edf = prio_edf+cap | tie | 0.986, 1.000, 0.993 |
| p99 liar @0.75 | prio_edf = prio_edf+cap | tie | 0.977, 0.994, 1.030 |
| p99 liar @0.80 | prio_edf = prio_edf+cap | inconclusive | 1.079, 0.991, 0.950 |
| p99 liar @0.85 | prio_edf = prio_edf+cap | inconclusive | 0.996, 0.948, 1.004 |
| p99 liar @0.90 | prio_edf = prio_edf+cap | inconclusive | 0.929, 0.941, 0.969 |
| p99 liar @0.95 | prio_edf = prio_edf+cap | inconclusive | 0.804, 0.995, 1.460 |
| SLO-load | prio_edf = edf+cap | tie | 1.000, 1.000, 1.000 |
| p99 short @0.50 | prio_edf = edf+cap | tie | 0.981, 1.000, 1.019 |
| p99 short @0.55 | prio_edf = edf+cap | tie | 1.000, 1.000, 1.017 |
| p99 short @0.60 | prio_edf = edf+cap | tie | 1.000, 1.015, 1.015 |
| p99 short @0.65 | prio_edf = edf+cap | tie | 0.988, 1.012, 1.000 |
| p99 short @0.70 | prio_edf = edf+cap | tie | 1.020, 0.971, 1.000 |
| p99 short @0.75 | prio_edf = edf+cap | inconclusive | 1.066, 1.000, 1.008 |
| p99 short @0.80 | prio_edf = edf+cap | tie | 1.049, 0.976, 0.960 |
| p99 short @0.85 | prio_edf = edf+cap | inconclusive | 1.071, 0.952, 1.022 |
| p99 short @0.90 | prio_edf = edf+cap | inconclusive | 0.911, 0.968, 0.951 |
| p99 short @0.95 | prio_edf = edf+cap | inconclusive | 0.692, 1.148, 1.118 |
| p99 long @0.50 | prio_edf = edf+cap | tie | 0.970, 0.980, 0.990 |
| p99 long @0.55 | prio_edf = edf+cap | tie | 1.010, 1.000, 1.019 |
| p99 long @0.60 | prio_edf = edf+cap | tie | 0.991, 0.991, 1.009 |
| p99 long @0.65 | prio_edf = edf+cap | tie | 0.977, 1.039, 0.977 |
| p99 long @0.70 | prio_edf = edf+cap | tie | 1.027, 0.980, 1.000 |
| p99 long @0.75 | prio_edf = edf+cap | inconclusive | 1.053, 0.988, 1.000 |
| p99 long @0.80 | prio_edf = edf+cap | tie | 1.048, 0.967, 0.951 |
| p99 long @0.85 | prio_edf = edf+cap | inconclusive | 1.055, 0.960, 1.007 |
| p99 long @0.90 | prio_edf = edf+cap | inconclusive | 0.913, 0.969, 0.949 |
| p99 long @0.95 | prio_edf = edf+cap | inconclusive | 0.699, 1.151, 1.114 |
| p99 liar @0.50 | prio_edf = edf+cap | tie | 1.000, 1.010, 0.990 |
| p99 liar @0.55 | prio_edf = edf+cap | tie | 0.962, 0.972, 1.019 |
| p99 liar @0.60 | prio_edf = edf+cap | tie | 0.974, 1.009, 0.982 |
| p99 liar @0.65 | prio_edf = edf+cap | tie | 0.955, 0.985, 1.008 |
| p99 liar @0.70 | prio_edf = edf+cap | tie | 1.020, 0.966, 0.979 |
| p99 liar @0.75 | prio_edf = edf+cap | inconclusive | 1.058, 0.955, 0.982 |
| p99 liar @0.80 | prio_edf = edf+cap | inconclusive | 1.074, 0.977, 0.973 |
| p99 liar @0.85 | prio_edf = edf+cap | inconclusive | 1.052, 0.974, 1.007 |
| p99 liar @0.90 | prio_edf = edf+cap | lower | 0.901, 0.927, 0.883 |
| p99 liar @0.95 | prio_edf = edf+cap | inconclusive | 0.708, 1.134, 1.150 |
| SLO-load | prio_edf = prio+promote | tie | 1.014, 1.000, 1.000 |
| p99 short @0.50 | prio_edf = prio+promote | tie | 0.981, 0.981, 1.000 |
| p99 short @0.55 | prio_edf = prio+promote | tie | 0.983, 1.000, 1.017 |
| p99 short @0.60 | prio_edf = prio+promote | tie | 1.030, 1.030, 1.015 |
| p99 short @0.65 | prio_edf = prio+promote | tie | 1.025, 1.024, 1.000 |
| p99 short @0.70 | prio_edf = prio+promote | tie | 0.990, 0.981, 0.990 |
| p99 short @0.75 | prio_edf = prio+promote | tie | 1.000, 1.024, 1.024 |
| p99 short @0.80 | prio_edf = prio+promote | inconclusive | 1.062, 1.006, 1.023 |
| p99 short @0.85 | prio_edf = prio+promote | tie | 0.996, 1.040, 0.987 |
| p99 short @0.90 | prio_edf = prio+promote | inconclusive | 1.058, 1.077, 1.044 |
| p99 short @0.95 | prio_edf = prio+promote | inconclusive | 0.834, 1.150, 0.969 |
| p99 long @0.50 | prio_edf = prio+promote | tie | 0.980, 0.980, 1.010 |
| p99 long @0.55 | prio_edf = prio+promote | tie | 1.000, 1.000, 1.019 |
| p99 long @0.60 | prio_edf = prio+promote | tie | 1.009, 1.026, 0.991 |
| p99 long @0.65 | prio_edf = prio+promote | tie | 1.031, 1.031, 0.984 |
| p99 long @0.70 | prio_edf = prio+promote | tie | 0.986, 0.974, 1.007 |
| p99 long @0.75 | prio_edf = prio+promote | tie | 1.006, 1.017, 1.018 |
| p99 long @0.80 | prio_edf = prio+promote | tie | 1.043, 0.995, 1.013 |
| p99 long @0.85 | prio_edf = prio+promote | tie | 0.989, 1.048, 0.978 |
| p99 long @0.90 | prio_edf = prio+promote | inconclusive | 1.063, 1.061, 1.032 |
| p99 long @0.95 | prio_edf = prio+promote | inconclusive | 0.845, 1.163, 0.964 |
| p99 liar @0.50 | prio_edf = prio+promote | tie | 0.980, 0.990, 0.980 |
| p99 liar @0.55 | prio_edf = prio+promote | tie | 0.971, 0.991, 1.029 |
| p99 liar @0.60 | prio_edf = prio+promote | tie | 1.017, 1.035, 1.018 |
| p99 liar @0.65 | prio_edf = prio+promote | tie | 1.030, 0.985, 0.992 |
| p99 liar @0.70 | prio_edf = prio+promote | tie | 0.986, 1.014, 1.000 |
| p99 liar @0.75 | prio_edf = prio+promote | tie | 0.953, 1.000, 1.036 |
| p99 liar @0.80 | prio_edf = prio+promote | inconclusive | 1.064, 0.968, 1.050 |
| p99 liar @0.85 | prio_edf = prio+promote | inconclusive | 0.978, 1.056, 0.957 |
| p99 liar @0.90 | prio_edf = prio+promote | tie | 1.009, 1.045, 0.996 |
| p99 liar @0.95 | prio_edf = prio+promote | inconclusive | 0.857, 1.145, 0.982 |
| SLO-load | prio_edf = prio_edf+promote | tie | 1.014, 1.000, 0.986 |
| p99 short @0.50 | prio_edf = prio_edf+promote | tie | 0.981, 0.981, 1.000 |
| p99 short @0.55 | prio_edf = prio_edf+promote | tie | 0.983, 1.017, 1.034 |
| p99 short @0.60 | prio_edf = prio_edf+promote | tie | 1.015, 1.030, 1.030 |
| p99 short @0.65 | prio_edf = prio_edf+promote | tie | 1.000, 0.963, 1.000 |
| p99 short @0.70 | prio_edf = prio_edf+promote | tie | 1.000, 0.961, 1.010 |
| p99 short @0.75 | prio_edf = prio_edf+promote | inconclusive | 1.066, 1.032, 1.033 |
| p99 short @0.80 | prio_edf = prio_edf+promote | tie | 1.043, 1.012, 0.954 |
| p99 short @0.85 | prio_edf = prio_edf+promote | inconclusive | 1.022, 1.040, 1.058 |
| p99 short @0.90 | prio_edf = prio_edf+promote | inconclusive | 0.942, 1.013, 1.064 |
| p99 short @0.95 | prio_edf = prio_edf+promote | inconclusive | 0.896, 1.366, 1.114 |
| p99 long @0.50 | prio_edf = prio_edf+promote | tie | 0.980, 0.970, 1.000 |
| p99 long @0.55 | prio_edf = prio_edf+promote | tie | 1.000, 1.019, 1.019 |
| p99 long @0.60 | prio_edf = prio_edf+promote | tie | 1.000, 1.009, 1.018 |
| p99 long @0.65 | prio_edf = prio_edf+promote | tie | 1.016, 0.984, 1.000 |
| p99 long @0.70 | prio_edf = prio_edf+promote | tie | 0.979, 0.967, 1.020 |
| p99 long @0.75 | prio_edf = prio_edf+promote | tie | 1.041, 1.023, 1.018 |
| p99 long @0.80 | prio_edf = prio_edf+promote | inconclusive | 1.029, 1.005, 0.942 |
| p99 long @0.85 | prio_edf = prio_edf+promote | tie | 1.007, 1.044, 1.033 |
| p99 long @0.90 | prio_edf = prio_edf+promote | inconclusive | 0.960, 1.012, 1.064 |
| p99 long @0.95 | prio_edf = prio_edf+promote | inconclusive | 0.894, 1.370, 1.117 |
| p99 liar @0.50 | prio_edf = prio_edf+promote | tie | 0.970, 1.031, 0.980 |
| p99 liar @0.55 | prio_edf = prio_edf+promote | tie | 1.010, 1.038, 1.010 |
| p99 liar @0.60 | prio_edf = prio_edf+promote | tie | 0.965, 0.991, 0.991 |
| p99 liar @0.65 | prio_edf = prio_edf+promote | inconclusive | 0.970, 0.932, 0.962 |
| p99 liar @0.70 | prio_edf = prio_edf+promote | inconclusive | 0.986, 0.993, 1.055 |
| p99 liar @0.75 | prio_edf = prio_edf+promote | inconclusive | 1.099, 1.045, 1.024 |
| p99 liar @0.80 | prio_edf = prio_edf+promote | inconclusive | 1.064, 0.981, 0.959 |
| p99 liar @0.85 | prio_edf = prio_edf+promote | tie | 1.026, 1.045, 1.018 |
| p99 liar @0.90 | prio_edf = prio_edf+promote | inconclusive | 0.936, 0.995, 1.024 |
| p99 liar @0.95 | prio_edf = prio_edf+promote | inconclusive | 0.939, 1.323, 1.170 |
| SLO-load | edf = prio+cap | tie | 1.000, 1.000, 1.000 |
| p99 short @0.50 | edf = prio+cap | tie | 1.000, 1.000, 1.000 |
| p99 short @0.55 | edf = prio+cap | tie | 1.000, 1.034, 1.017 |
| p99 short @0.60 | edf = prio+cap | tie | 0.985, 1.000, 1.000 |
| p99 short @0.65 | edf = prio+cap | tie | 1.000, 0.964, 1.025 |
| p99 short @0.70 | edf = prio+cap | tie | 1.041, 1.000, 1.030 |
| p99 short @0.75 | edf = prio+cap | tie | 1.032, 0.984, 1.000 |
| p99 short @0.80 | edf = prio+cap | inconclusive | 1.062, 1.000, 0.994 |
| p99 short @0.85 | edf = prio+cap | inconclusive | 1.045, 1.093, 1.058 |
| p99 short @0.90 | edf = prio+cap | inconclusive | 0.981, 1.072, 0.913 |
| p99 short @0.95 | edf = prio+cap | inconclusive | 1.026, 0.678, 0.819 |
| p99 long @0.50 | edf = prio+cap | tie | 1.021, 1.010, 1.010 |
| p99 long @0.55 | edf = prio+cap | tie | 0.991, 1.029, 1.000 |
| p99 long @0.60 | edf = prio+cap | tie | 0.974, 1.000, 0.991 |
| p99 long @0.65 | edf = prio+cap | tie | 0.992, 0.992, 1.016 |
| p99 long @0.70 | edf = prio+cap | tie | 1.027, 1.000, 1.034 |
| p99 long @0.75 | edf = prio+cap | tie | 1.041, 0.988, 0.994 |
| p99 long @0.80 | edf = prio+cap | inconclusive | 1.058, 0.990, 0.981 |
| p99 long @0.85 | edf = prio+cap | inconclusive | 1.034, 1.081, 1.060 |
| p99 long @0.90 | edf = prio+cap | inconclusive | 0.981, 1.064, 0.918 |
| p99 long @0.95 | edf = prio+cap | inconclusive | 1.021, 0.688, 0.830 |
| p99 liar @0.50 | edf = prio+cap | tie | 1.000, 0.980, 0.970 |
| p99 liar @0.55 | edf = prio+cap | inconclusive | 0.963, 1.059, 0.990 |
| p99 liar @0.60 | edf = prio+cap | inconclusive | 0.925, 0.966, 0.975 |
| p99 liar @0.65 | edf = prio+cap | tie | 0.984, 1.016, 1.032 |
| p99 liar @0.70 | edf = prio+cap | inconclusive | 1.069, 0.980, 1.109 |
| p99 liar @0.75 | edf = prio+cap | tie | 1.047, 0.965, 1.000 |
| p99 liar @0.80 | edf = prio+cap | inconclusive | 1.064, 0.977, 0.963 |
| p99 liar @0.85 | edf = prio+cap | inconclusive | 1.069, 1.056, 1.030 |
| p99 liar @0.90 | edf = prio+cap | inconclusive | 0.981, 1.062, 0.887 |
| p99 liar @0.95 | edf = prio+cap | inconclusive | 0.983, 0.700, 0.808 |
| SLO-load | edf = prio_edf+cap | tie | 1.000, 1.000, 1.000 |
| p99 short @0.50 | edf = prio_edf+cap | tie | 1.000, 1.000, 1.000 |
| p99 short @0.55 | edf = prio_edf+cap | tie | 0.983, 1.034, 1.000 |
| p99 short @0.60 | edf = prio_edf+cap | tie | 0.985, 1.015, 1.000 |
| p99 short @0.65 | edf = prio_edf+cap | tie | 1.038, 1.000, 1.000 |
| p99 short @0.70 | edf = prio_edf+cap | tie | 1.041, 1.030, 1.020 |
| p99 short @0.75 | edf = prio_edf+cap | tie | 0.976, 1.016, 1.000 |
| p99 short @0.80 | edf = prio_edf+cap | inconclusive | 1.062, 1.019, 0.969 |
| p99 short @0.85 | edf = prio_edf+cap | inconclusive | 1.023, 0.995, 1.063 |
| p99 short @0.90 | edf = prio_edf+cap | inconclusive | 0.995, 0.902, 0.950 |
| p99 short @0.95 | edf = prio_edf+cap | inconclusive | 0.982, 0.724, 1.049 |
| p99 long @0.50 | edf = prio_edf+cap | tie | 1.010, 1.010, 0.990 |
| p99 long @0.55 | edf = prio_edf+cap | tie | 0.981, 1.029, 1.010 |
| p99 long @0.60 | edf = prio_edf+cap | tie | 0.974, 1.009, 1.009 |
| p99 long @0.65 | edf = prio_edf+cap | tie | 1.016, 1.000, 0.984 |
| p99 long @0.70 | edf = prio_edf+cap | tie | 1.041, 1.014, 1.021 |
| p99 long @0.75 | edf = prio_edf+cap | tie | 0.982, 1.012, 0.994 |
| p99 long @0.80 | edf = prio_edf+cap | inconclusive | 1.053, 1.005, 0.962 |
| p99 long @0.85 | edf = prio_edf+cap | inconclusive | 1.011, 0.996, 1.068 |
| p99 long @0.90 | edf = prio_edf+cap | inconclusive | 0.998, 0.908, 0.947 |
| p99 long @0.95 | edf = prio_edf+cap | inconclusive | 0.992, 0.724, 1.048 |
| p99 liar @0.50 | edf = prio_edf+cap | tie | 0.960, 0.980, 0.980 |
| p99 liar @0.55 | edf = prio_edf+cap | inconclusive | 0.963, 1.059, 1.029 |
| p99 liar @0.60 | edf = prio_edf+cap | inconclusive | 0.925, 0.974, 0.966 |
| p99 liar @0.65 | edf = prio_edf+cap | tie | 1.032, 1.039, 1.000 |
| p99 liar @0.70 | edf = prio_edf+cap | inconclusive | 1.007, 1.000, 1.051 |
| p99 liar @0.75 | edf = prio_edf+cap | tie | 0.982, 1.023, 1.006 |
| p99 liar @0.80 | edf = prio_edf+cap | inconclusive | 1.079, 1.005, 0.972 |
| p99 liar @0.85 | edf = prio_edf+cap | inconclusive | 1.019, 0.948, 1.037 |
| p99 liar @0.90 | edf = prio_edf+cap | inconclusive | 0.985, 0.950, 0.952 |
| p99 liar @0.95 | edf = prio_edf+cap | inconclusive | 0.966, 0.738, 1.078 |
| SLO-load | edf = edf+cap | tie | 0.986, 1.000, 1.000 |
| p99 short @0.50 | edf = edf+cap | tie | 1.000, 1.019, 1.000 |
| p99 short @0.55 | edf = edf+cap | tie | 1.000, 1.017, 1.017 |
| p99 short @0.60 | edf = edf+cap | tie | 0.985, 1.000, 1.000 |
| p99 short @0.65 | edf = edf+cap | tie | 1.000, 0.988, 1.000 |
| p99 short @0.70 | edf = edf+cap | tie | 1.031, 1.000, 1.020 |
| p99 short @0.75 | edf = edf+cap | tie | 1.040, 1.000, 0.992 |
| p99 short @0.80 | edf = edf+cap | inconclusive | 1.062, 0.994, 1.018 |
| p99 short @0.85 | edf = edf+cap | inconclusive | 1.091, 1.009, 1.027 |
| p99 short @0.90 | edf = edf+cap | inconclusive | 0.941, 0.968, 0.916 |
| p99 short @0.95 | edf = edf+cap | lower | 0.887, 0.841, 0.819 |
| p99 long @0.50 | edf = edf+cap | tie | 1.000, 1.010, 0.980 |
| p99 long @0.55 | edf = edf+cap | tie | 0.991, 1.019, 1.010 |
| p99 long @0.60 | edf = edf+cap | tie | 0.974, 0.991, 1.009 |
| p99 long @0.65 | edf = edf+cap | tie | 0.992, 1.008, 0.984 |
| p99 long @0.70 | edf = edf+cap | tie | 1.027, 1.000, 1.014 |
| p99 long @0.75 | edf = edf+cap | inconclusive | 1.053, 0.988, 0.983 |
| p99 long @0.80 | edf = edf+cap | inconclusive | 1.068, 0.986, 1.014 |
| p99 long @0.85 | edf = edf+cap | inconclusive | 1.079, 1.012, 1.030 |
| p99 long @0.90 | edf = edf+cap | inconclusive | 0.940, 0.972, 0.912 |
| p99 long @0.95 | edf = edf+cap | lower | 0.884, 0.845, 0.824 |
| p99 liar @0.50 | edf = edf+cap | tie | 0.990, 1.000, 0.980 |
| p99 liar @0.55 | edf = edf+cap | inconclusive | 0.927, 1.020, 1.019 |
| p99 liar @0.60 | edf = edf+cap | inconclusive | 0.933, 0.983, 0.941 |
| p99 liar @0.65 | edf = edf+cap | tie | 1.016, 1.023, 1.048 |
| p99 liar @0.70 | edf = edf+cap | tie | 1.041, 0.966, 1.036 |
| p99 liar @0.75 | edf = edf+cap | inconclusive | 1.064, 0.983, 0.959 |
| p99 liar @0.80 | edf = edf+cap | inconclusive | 1.074, 0.991, 0.995 |
| p99 liar @0.85 | edf = edf+cap | inconclusive | 1.076, 0.974, 1.041 |
| p99 liar @0.90 | edf = edf+cap | inconclusive | 0.956, 0.936, 0.868 |
| p99 liar @0.95 | edf = edf+cap | lower | 0.850, 0.841, 0.850 |
| SLO-load | edf = prio+promote | tie | 1.000, 1.000, 1.000 |
| p99 short @0.50 | edf = prio+promote | tie | 1.000, 1.000, 0.981 |
| p99 short @0.55 | edf = prio+promote | tie | 0.983, 1.017, 1.017 |
| p99 short @0.60 | edf = prio+promote | tie | 1.015, 1.015, 1.000 |
| p99 short @0.65 | edf = prio+promote | tie | 1.038, 1.000, 1.000 |
| p99 short @0.70 | edf = prio+promote | tie | 1.000, 1.010, 1.010 |
| p99 short @0.75 | edf = prio+promote | tie | 0.976, 1.024, 1.008 |
| p99 short @0.80 | edf = prio+promote | inconclusive | 1.075, 1.025, 1.086 |
| p99 short @0.85 | edf = prio+promote | inconclusive | 1.014, 1.103, 0.991 |
| p99 short @0.90 | edf = prio+promote | inconclusive | 1.092, 1.077, 1.005 |
| p99 short @0.95 | edf = prio+promote | inconclusive | 1.070, 0.843, 0.710 |
| p99 long @0.50 | edf = prio+promote | tie | 1.010, 1.010, 1.000 |
| p99 long @0.55 | edf = prio+promote | tie | 0.981, 1.019, 1.010 |
| p99 long @0.60 | edf = prio+promote | tie | 0.991, 1.026, 0.991 |
| p99 long @0.65 | edf = prio+promote | tie | 1.048, 1.000, 0.992 |
| p99 long @0.70 | edf = prio+promote | tie | 0.986, 0.993, 1.021 |
| p99 long @0.75 | edf = prio+promote | tie | 1.006, 1.017, 1.000 |
| p99 long @0.80 | edf = prio+promote | inconclusive | 1.063, 1.014, 1.081 |
| p99 long @0.85 | edf = prio+promote | inconclusive | 1.011, 1.105, 1.000 |
| p99 long @0.90 | edf = prio+promote | inconclusive | 1.094, 1.064, 0.991 |
| p99 long @0.95 | edf = prio+promote | inconclusive | 1.069, 0.854, 0.713 |
| p99 liar @0.50 | edf = prio+promote | tie | 0.970, 0.980, 0.970 |
| p99 liar @0.55 | edf = prio+promote | inconclusive | 0.936, 1.040, 1.029 |
| p99 liar @0.60 | edf = prio+promote | tie | 0.975, 1.009, 0.975 |
| p99 liar @0.65 | edf = prio+promote | inconclusive | 1.097, 1.023, 1.032 |
| p99 liar @0.70 | edf = prio+promote | inconclusive | 1.007, 1.014, 1.058 |
| p99 liar @0.75 | edf = prio+promote | tie | 0.959, 1.029, 1.012 |
| p99 liar @0.80 | edf = prio+promote | inconclusive | 1.064, 0.981, 1.075 |
| p99 liar @0.85 | edf = prio+promote | inconclusive | 1.000, 1.056, 0.989 |
| p99 liar @0.90 | edf = prio+promote | inconclusive | 1.071, 1.055, 0.978 |
| p99 liar @0.95 | edf = prio+promote | inconclusive | 1.029, 0.850, 0.726 |
| SLO-load | edf = prio_edf+promote | tie | 1.000, 1.000, 0.986 |
| p99 short @0.50 | edf = prio_edf+promote | tie | 1.000, 1.000, 0.981 |
| p99 short @0.55 | edf = prio_edf+promote | tie | 0.983, 1.034, 1.034 |
| p99 short @0.60 | edf = prio_edf+promote | tie | 1.000, 1.015, 1.015 |
| p99 short @0.65 | edf = prio_edf+promote | inconclusive | 1.012, 0.940, 1.000 |
| p99 short @0.70 | edf = prio_edf+promote | tie | 1.010, 0.990, 1.030 |
| p99 short @0.75 | edf = prio_edf+promote | tie | 1.040, 1.032, 1.016 |
| p99 short @0.80 | edf = prio_edf+promote | inconclusive | 1.056, 1.031, 1.012 |
| p99 short @0.85 | edf = prio_edf+promote | inconclusive | 1.041, 1.103, 1.063 |
| p99 short @0.90 | edf = prio_edf+promote | tie | 0.973, 1.013, 1.025 |
| p99 short @0.95 | edf = prio_edf+promote | inconclusive | 1.150, 1.001, 0.816 |
| p99 long @0.50 | edf = prio_edf+promote | tie | 1.010, 1.000, 0.990 |
| p99 long @0.55 | edf = prio_edf+promote | tie | 0.981, 1.039, 1.010 |
| p99 long @0.60 | edf = prio_edf+promote | tie | 0.983, 1.009, 1.018 |
| p99 long @0.65 | edf = prio_edf+promote | tie | 1.032, 0.954, 1.008 |
| p99 long @0.70 | edf = prio_edf+promote | tie | 0.979, 0.986, 1.034 |
| p99 long @0.75 | edf = prio_edf+promote | tie | 1.041, 1.023, 1.000 |
| p99 long @0.80 | edf = prio_edf+promote | tie | 1.049, 1.024, 1.005 |
| p99 long @0.85 | edf = prio_edf+promote | inconclusive | 1.030, 1.101, 1.056 |
| p99 long @0.90 | edf = prio_edf+promote | tie | 0.988, 1.014, 1.022 |
| p99 long @0.95 | edf = prio_edf+promote | inconclusive | 1.131, 1.006, 0.826 |
| p99 liar @0.50 | edf = prio_edf+promote | tie | 0.960, 1.020, 0.970 |
| p99 liar @0.55 | edf = prio_edf+promote | inconclusive | 0.972, 1.089, 1.010 |
| p99 liar @0.60 | edf = prio_edf+promote | inconclusive | 0.925, 0.966, 0.950 |
| p99 liar @0.65 | edf = prio_edf+promote | tie | 1.032, 0.969, 1.000 |
| p99 liar @0.70 | edf = prio_edf+promote | inconclusive | 1.007, 0.993, 1.116 |
| p99 liar @0.75 | edf = prio_edf+promote | inconclusive | 1.105, 1.075, 1.000 |
| p99 liar @0.80 | edf = prio_edf+promote | inconclusive | 1.064, 0.995, 0.981 |
| p99 liar @0.85 | edf = prio_edf+promote | inconclusive | 1.050, 1.045, 1.052 |
| p99 liar @0.90 | edf = prio_edf+promote | tie | 0.993, 1.005, 1.006 |
| p99 liar @0.95 | edf = prio_edf+promote | inconclusive | 1.127, 0.982, 0.865 |
| SLO-load | prio+cap = prio_edf+cap | tie | 1.000, 1.000, 1.000 |
| p99 short @0.50 | prio+cap = prio_edf+cap | tie | 1.000, 1.000, 1.000 |
| p99 short @0.55 | prio+cap = prio_edf+cap | tie | 0.983, 1.000, 0.983 |
| p99 short @0.60 | prio+cap = prio_edf+cap | tie | 1.000, 1.015, 1.000 |
| p99 short @0.65 | prio+cap = prio_edf+cap | tie | 1.038, 1.037, 0.976 |
| p99 short @0.70 | prio+cap = prio_edf+cap | tie | 1.000, 1.030, 0.990 |
| p99 short @0.75 | prio+cap = prio_edf+cap | inconclusive | 0.946, 1.033, 1.000 |
| p99 short @0.80 | prio+cap = prio_edf+cap | tie | 1.000, 1.019, 0.975 |
| p99 short @0.85 | prio+cap = prio_edf+cap | inconclusive | 0.978, 0.910, 1.004 |
| p99 short @0.90 | prio+cap = prio_edf+cap | inconclusive | 1.014, 0.841, 1.041 |
| p99 short @0.95 | prio+cap = prio_edf+cap | inconclusive | 0.957, 1.067, 1.280 |
| p99 long @0.50 | prio+cap = prio_edf+cap | tie | 0.990, 1.000, 0.980 |
| p99 long @0.55 | prio+cap = prio_edf+cap | tie | 0.991, 1.000, 1.010 |
| p99 long @0.60 | prio+cap = prio_edf+cap | tie | 1.000, 1.009, 1.018 |
| p99 long @0.65 | prio+cap = prio_edf+cap | tie | 1.024, 1.008, 0.969 |
| p99 long @0.70 | prio+cap = prio_edf+cap | tie | 1.013, 1.014, 0.987 |
| p99 long @0.75 | prio+cap = prio_edf+cap | inconclusive | 0.944, 1.024, 1.000 |
| p99 long @0.80 | prio+cap = prio_edf+cap | tie | 0.995, 1.014, 0.981 |
| p99 long @0.85 | prio+cap = prio_edf+cap | inconclusive | 0.978, 0.921, 1.007 |
| p99 long @0.90 | prio+cap = prio_edf+cap | inconclusive | 1.017, 0.853, 1.031 |
| p99 long @0.95 | prio+cap = prio_edf+cap | inconclusive | 0.972, 1.054, 1.262 |
| p99 liar @0.50 | prio+cap = prio_edf+cap | tie | 0.960, 1.000, 1.010 |
| p99 liar @0.55 | prio+cap = prio_edf+cap | tie | 1.000, 1.000, 1.039 |
| p99 liar @0.60 | prio+cap = prio_edf+cap | tie | 1.000, 1.009, 0.991 |
| p99 liar @0.65 | prio+cap = prio_edf+cap | tie | 1.049, 1.023, 0.969 |
| p99 liar @0.70 | prio+cap = prio_edf+cap | inconclusive | 0.942, 1.021, 0.948 |
| p99 liar @0.75 | prio+cap = prio_edf+cap | inconclusive | 0.939, 1.060, 1.006 |
| p99 liar @0.80 | prio+cap = prio_edf+cap | tie | 1.014, 1.029, 1.010 |
| p99 liar @0.85 | prio+cap = prio_edf+cap | inconclusive | 0.954, 0.898, 1.007 |
| p99 liar @0.90 | prio+cap = prio_edf+cap | inconclusive | 1.005, 0.894, 1.073 |
| p99 liar @0.95 | prio+cap = prio_edf+cap | inconclusive | 0.983, 1.054, 1.334 |
| SLO-load | prio+cap = edf+cap | tie | 0.986, 1.000, 1.000 |
| p99 short @0.50 | prio+cap = edf+cap | tie | 1.000, 1.019, 1.000 |
| p99 short @0.55 | prio+cap = edf+cap | tie | 1.000, 0.983, 1.000 |
| p99 short @0.60 | prio+cap = edf+cap | tie | 1.000, 1.000, 1.000 |
| p99 short @0.65 | prio+cap = edf+cap | tie | 1.000, 1.025, 0.976 |
| p99 short @0.70 | prio+cap = edf+cap | tie | 0.990, 1.000, 0.990 |
| p99 short @0.75 | prio+cap = edf+cap | tie | 1.008, 1.016, 0.992 |
| p99 short @0.80 | prio+cap = edf+cap | tie | 1.000, 0.994, 1.025 |
| p99 short @0.85 | prio+cap = edf+cap | inconclusive | 1.043, 0.923, 0.970 |
| p99 short @0.90 | prio+cap = edf+cap | inconclusive | 0.959, 0.903, 1.003 |
| p99 short @0.95 | prio+cap = edf+cap | inconclusive | 0.864, 1.240, 1.000 |
| p99 long @0.50 | prio+cap = edf+cap | tie | 0.980, 1.000, 0.970 |
| p99 long @0.55 | prio+cap = edf+cap | tie | 1.000, 0.991, 1.010 |
| p99 long @0.60 | prio+cap = edf+cap | tie | 1.000, 0.991, 1.018 |
| p99 long @0.65 | prio+cap = edf+cap | tie | 1.000, 1.015, 0.969 |
| p99 long @0.70 | prio+cap = edf+cap | tie | 1.000, 1.000, 0.980 |
| p99 long @0.75 | prio+cap = edf+cap | tie | 1.011, 1.000, 0.988 |
| p99 long @0.80 | prio+cap = edf+cap | tie | 1.009, 0.995, 1.034 |
| p99 long @0.85 | prio+cap = edf+cap | inconclusive | 1.044, 0.935, 0.972 |
| p99 long @0.90 | prio+cap = edf+cap | inconclusive | 0.958, 0.913, 0.993 |
| p99 long @0.95 | prio+cap = edf+cap | inconclusive | 0.866, 1.229, 0.992 |
| p99 liar @0.50 | prio+cap = edf+cap | tie | 0.990, 1.021, 1.010 |
| p99 liar @0.55 | prio+cap = edf+cap | tie | 0.962, 0.963, 1.029 |
| p99 liar @0.60 | prio+cap = edf+cap | tie | 1.009, 1.018, 0.966 |
| p99 liar @0.65 | prio+cap = edf+cap | tie | 1.033, 1.008, 1.015 |
| p99 liar @0.70 | prio+cap = edf+cap | inconclusive | 0.974, 0.986, 0.935 |
| p99 liar @0.75 | prio+cap = edf+cap | tie | 1.017, 1.018, 0.959 |
| p99 liar @0.80 | prio+cap = edf+cap | tie | 1.009, 1.014, 1.034 |
| p99 liar @0.85 | prio+cap = edf+cap | inconclusive | 1.007, 0.922, 1.011 |
| p99 liar @0.90 | prio+cap = edf+cap | inconclusive | 0.975, 0.881, 0.978 |
| p99 liar @0.95 | prio+cap = edf+cap | inconclusive | 0.865, 1.201, 1.051 |
| SLO-load | prio+cap = prio+promote | tie | 1.000, 1.000, 1.000 |
| p99 short @0.50 | prio+cap = prio+promote | tie | 1.000, 1.000, 0.981 |
| p99 short @0.55 | prio+cap = prio+promote | tie | 0.983, 0.983, 1.000 |
| p99 short @0.60 | prio+cap = prio+promote | tie | 1.030, 1.015, 1.000 |
| p99 short @0.65 | prio+cap = prio+promote | tie | 1.038, 1.037, 0.976 |
| p99 short @0.70 | prio+cap = prio+promote | tie | 0.961, 1.010, 0.980 |
| p99 short @0.75 | prio+cap = prio+promote | inconclusive | 0.946, 1.041, 1.008 |
| p99 short @0.80 | prio+cap = prio+promote | inconclusive | 1.012, 1.025, 1.093 |
| p99 short @0.85 | prio+cap = prio+promote | inconclusive | 0.970, 1.009, 0.936 |
| p99 short @0.90 | prio+cap = prio+promote | inconclusive | 1.113, 1.005, 1.100 |
| p99 short @0.95 | prio+cap = prio+promote | inconclusive | 1.043, 1.242, 0.866 |
| p99 long @0.50 | prio+cap = prio+promote | tie | 0.990, 1.000, 0.990 |
| p99 long @0.55 | prio+cap = prio+promote | tie | 0.991, 0.991, 1.010 |
| p99 long @0.60 | prio+cap = prio+promote | tie | 1.018, 1.026, 1.000 |
| p99 long @0.65 | prio+cap = prio+promote | inconclusive | 1.056, 1.008, 0.977 |
| p99 long @0.70 | prio+cap = prio+promote | tie | 0.960, 0.993, 0.987 |
| p99 long @0.75 | prio+cap = prio+promote | tie | 0.966, 1.029, 1.006 |
| p99 long @0.80 | prio+cap = prio+promote | inconclusive | 1.005, 1.024, 1.102 |
| p99 long @0.85 | prio+cap = prio+promote | inconclusive | 0.978, 1.022, 0.943 |
| p99 long @0.90 | prio+cap = prio+promote | inconclusive | 1.116, 1.000, 1.079 |
| p99 long @0.95 | prio+cap = prio+promote | inconclusive | 1.047, 1.242, 0.859 |
| p99 liar @0.50 | prio+cap = prio+promote | tie | 0.970, 1.000, 1.000 |
| p99 liar @0.55 | prio+cap = prio+promote | tie | 0.971, 0.981, 1.039 |
| p99 liar @0.60 | prio+cap = prio+promote | inconclusive | 1.054, 1.044, 1.000 |
| p99 liar @0.65 | prio+cap = prio+promote | inconclusive | 1.115, 1.008, 1.000 |
| p99 liar @0.70 | prio+cap = prio+promote | inconclusive | 0.942, 1.034, 0.954 |
| p99 liar @0.75 | prio+cap = prio+promote | inconclusive | 0.916, 1.066, 1.012 |
| p99 liar @0.80 | prio+cap = prio+promote | inconclusive | 1.000, 1.005, 1.117 |
| p99 liar @0.85 | prio+cap = prio+promote | inconclusive | 0.936, 1.000, 0.960 |
| p99 liar @0.90 | prio+cap = prio+promote | inconclusive | 1.092, 0.993, 1.102 |
| p99 liar @0.95 | prio+cap = prio+promote | inconclusive | 1.048, 1.213, 0.898 |
| SLO-load | prio+cap = prio_edf+promote | tie | 1.000, 1.000, 0.986 |
| p99 short @0.50 | prio+cap = prio_edf+promote | tie | 1.000, 1.000, 0.981 |
| p99 short @0.55 | prio+cap = prio_edf+promote | tie | 0.983, 1.000, 1.017 |
| p99 short @0.60 | prio+cap = prio_edf+promote | tie | 1.015, 1.015, 1.015 |
| p99 short @0.65 | prio+cap = prio_edf+promote | tie | 1.012, 0.975, 0.976 |
| p99 short @0.70 | prio+cap = prio_edf+promote | tie | 0.971, 0.990, 1.000 |
| p99 short @0.75 | prio+cap = prio_edf+promote | tie | 1.008, 1.049, 1.016 |
| p99 short @0.80 | prio+cap = prio_edf+promote | tie | 0.994, 1.031, 1.019 |
| p99 short @0.85 | prio+cap = prio_edf+promote | tie | 0.996, 1.009, 1.004 |
| p99 short @0.90 | prio+cap = prio_edf+promote | inconclusive | 0.992, 0.945, 1.122 |
| p99 short @0.95 | prio+cap = prio_edf+promote | inconclusive | 1.120, 1.476, 0.996 |
| p99 long @0.50 | prio+cap = prio_edf+promote | tie | 0.990, 0.990, 0.980 |
| p99 long @0.55 | prio+cap = prio_edf+promote | tie | 0.991, 1.009, 1.010 |
| p99 long @0.60 | prio+cap = prio_edf+promote | tie | 1.009, 1.009, 1.027 |
| p99 long @0.65 | prio+cap = prio_edf+promote | tie | 1.040, 0.962, 0.992 |
| p99 long @0.70 | prio+cap = prio_edf+promote | tie | 0.953, 0.986, 1.000 |
| p99 long @0.75 | prio+cap = prio_edf+promote | tie | 1.000, 1.035, 1.006 |
| p99 long @0.80 | prio+cap = prio_edf+promote | tie | 0.991, 1.034, 1.024 |
| p99 long @0.85 | prio+cap = prio_edf+promote | tie | 0.996, 1.018, 0.996 |
| p99 long @0.90 | prio+cap = prio_edf+promote | inconclusive | 1.007, 0.953, 1.113 |
| p99 long @0.95 | prio+cap = prio_edf+promote | inconclusive | 1.107, 1.463, 0.995 |
| p99 liar @0.50 | prio+cap = prio_edf+promote | tie | 0.960, 1.042, 1.000 |
| p99 liar @0.55 | prio+cap = prio_edf+promote | tie | 1.010, 1.028, 1.019 |
| p99 liar @0.60 | prio+cap = prio_edf+promote | tie | 1.000, 1.000, 0.974 |
| p99 liar @0.65 | prio+cap = prio_edf+promote | tie | 1.049, 0.954, 0.969 |
| p99 liar @0.70 | prio+cap = prio_edf+promote | inconclusive | 0.942, 1.014, 1.007 |
| p99 liar @0.75 | prio+cap = prio_edf+promote | inconclusive | 1.056, 1.114, 1.000 |
| p99 liar @0.80 | prio+cap = prio_edf+promote | tie | 1.000, 1.019, 1.019 |
| p99 liar @0.85 | prio+cap = prio_edf+promote | tie | 0.982, 0.989, 1.022 |
| p99 liar @0.90 | prio+cap = prio_edf+promote | inconclusive | 1.012, 0.946, 1.134 |
| p99 liar @0.95 | prio+cap = prio_edf+promote | higher | 1.147, 1.402, 1.070 |
| SLO-load | prio_edf+cap = edf+cap | tie | 0.986, 1.000, 1.000 |
| p99 short @0.50 | prio_edf+cap = edf+cap | tie | 1.000, 1.019, 1.000 |
| p99 short @0.55 | prio_edf+cap = edf+cap | tie | 1.017, 0.983, 1.017 |
| p99 short @0.60 | prio_edf+cap = edf+cap | tie | 1.000, 0.986, 1.000 |
| p99 short @0.65 | prio_edf+cap = edf+cap | tie | 0.964, 0.988, 1.000 |
| p99 short @0.70 | prio_edf+cap = edf+cap | tie | 0.990, 0.971, 1.000 |
| p99 short @0.75 | prio_edf+cap = edf+cap | inconclusive | 1.066, 0.984, 0.992 |
| p99 short @0.80 | prio_edf+cap = edf+cap | inconclusive | 1.000, 0.976, 1.051 |
| p99 short @0.85 | prio_edf+cap = edf+cap | inconclusive | 1.067, 1.014, 0.966 |
| p99 short @0.90 | prio_edf+cap = edf+cap | inconclusive | 0.946, 1.074, 0.964 |
| p99 short @0.95 | prio_edf+cap = edf+cap | inconclusive | 0.904, 1.162, 0.781 |
| p99 long @0.50 | prio_edf+cap = edf+cap | tie | 0.990, 1.000, 0.990 |
| p99 long @0.55 | prio_edf+cap = edf+cap | tie | 1.010, 0.991, 1.000 |
| p99 long @0.60 | prio_edf+cap = edf+cap | tie | 1.000, 0.983, 1.000 |
| p99 long @0.65 | prio_edf+cap = edf+cap | tie | 0.977, 1.008, 1.000 |
| p99 long @0.70 | prio_edf+cap = edf+cap | tie | 0.987, 0.987, 0.993 |
| p99 long @0.75 | prio_edf+cap = edf+cap | inconclusive | 1.071, 0.977, 0.988 |
| p99 long @0.80 | prio_edf+cap = edf+cap | inconclusive | 1.014, 0.981, 1.054 |
| p99 long @0.85 | prio_edf+cap = edf+cap | inconclusive | 1.067, 1.016, 0.965 |
| p99 long @0.90 | prio_edf+cap = edf+cap | inconclusive | 0.942, 1.070, 0.963 |
| p99 long @0.95 | prio_edf+cap = edf+cap | inconclusive | 0.891, 1.166, 0.786 |
| p99 liar @0.50 | prio_edf+cap = edf+cap | tie | 1.031, 1.021, 1.000 |
| p99 liar @0.55 | prio_edf+cap = edf+cap | tie | 0.962, 0.963, 0.991 |
| p99 liar @0.60 | prio_edf+cap = edf+cap | tie | 1.009, 1.009, 0.974 |
| p99 liar @0.65 | prio_edf+cap = edf+cap | tie | 0.984, 0.985, 1.048 |
| p99 liar @0.70 | prio_edf+cap = edf+cap | tie | 1.034, 0.966, 0.986 |
| p99 liar @0.75 | prio_edf+cap = edf+cap | inconclusive | 1.083, 0.960, 0.954 |
| p99 liar @0.80 | prio_edf+cap = edf+cap | tie | 0.995, 0.986, 1.024 |
| p99 liar @0.85 | prio_edf+cap = edf+cap | inconclusive | 1.056, 1.028, 1.004 |
| p99 liar @0.90 | prio_edf+cap = edf+cap | inconclusive | 0.970, 0.985, 0.911 |
| p99 liar @0.95 | prio_edf+cap = edf+cap | inconclusive | 0.880, 1.140, 0.788 |
| SLO-load | prio_edf+cap = prio+promote | tie | 1.000, 1.000, 1.000 |
| p99 short @0.50 | prio_edf+cap = prio+promote | tie | 1.000, 1.000, 0.981 |
| p99 short @0.55 | prio_edf+cap = prio+promote | tie | 1.000, 0.983, 1.017 |
| p99 short @0.60 | prio_edf+cap = prio+promote | tie | 1.030, 1.000, 1.000 |
| p99 short @0.65 | prio_edf+cap = prio+promote | tie | 1.000, 1.000, 1.000 |
| p99 short @0.70 | prio_edf+cap = prio+promote | tie | 0.961, 0.981, 0.990 |
| p99 short @0.75 | prio_edf+cap = prio+promote | tie | 1.000, 1.008, 1.008 |
| p99 short @0.80 | prio_edf+cap = prio+promote | inconclusive | 1.012, 1.006, 1.120 |
| p99 short @0.85 | prio_edf+cap = prio+promote | inconclusive | 0.991, 1.108, 0.932 |
| p99 short @0.90 | prio_edf+cap = prio+promote | higher | 1.098, 1.195, 1.057 |
| p99 short @0.95 | prio_edf+cap = prio+promote | inconclusive | 1.090, 1.164, 0.676 |
| p99 long @0.50 | prio_edf+cap = prio+promote | tie | 1.000, 1.000, 1.010 |
| p99 long @0.55 | prio_edf+cap = prio+promote | tie | 1.000, 0.991, 1.000 |
| p99 long @0.60 | prio_edf+cap = prio+promote | tie | 1.018, 1.017, 0.983 |
| p99 long @0.65 | prio_edf+cap = prio+promote | tie | 1.031, 1.000, 1.008 |
| p99 long @0.70 | prio_edf+cap = prio+promote | inconclusive | 0.947, 0.980, 1.000 |
| p99 long @0.75 | prio_edf+cap = prio+promote | tie | 1.024, 1.006, 1.006 |
| p99 long @0.80 | prio_edf+cap = prio+promote | inconclusive | 1.009, 1.010, 1.124 |
| p99 long @0.85 | prio_edf+cap = prio+promote | inconclusive | 1.000, 1.109, 0.937 |
| p99 long @0.90 | prio_edf+cap = prio+promote | inconclusive | 1.097, 1.172, 1.047 |
| p99 long @0.95 | prio_edf+cap = prio+promote | inconclusive | 1.077, 1.179, 0.680 |
| p99 liar @0.50 | prio_edf+cap = prio+promote | tie | 1.010, 1.000, 0.990 |
| p99 liar @0.55 | prio_edf+cap = prio+promote | tie | 0.971, 0.981, 1.000 |
| p99 liar @0.60 | prio_edf+cap = prio+promote | inconclusive | 1.054, 1.035, 1.009 |
| p99 liar @0.65 | prio_edf+cap = prio+promote | inconclusive | 1.062, 0.985, 1.032 |
| p99 liar @0.70 | prio_edf+cap = prio+promote | tie | 1.000, 1.014, 1.007 |
| p99 liar @0.75 | prio_edf+cap = prio+promote | tie | 0.976, 1.006, 1.006 |
| p99 liar @0.80 | prio_edf+cap = prio+promote | inconclusive | 0.986, 0.977, 1.106 |
| p99 liar @0.85 | prio_edf+cap = prio+promote | inconclusive | 0.981, 1.114, 0.954 |
| p99 liar @0.90 | prio_edf+cap = prio+promote | inconclusive | 1.086, 1.111, 1.027 |
| p99 liar @0.95 | prio_edf+cap = prio+promote | inconclusive | 1.066, 1.151, 0.673 |
| SLO-load | prio_edf+cap = prio_edf+promote | tie | 1.000, 1.000, 0.986 |
| p99 short @0.50 | prio_edf+cap = prio_edf+promote | tie | 1.000, 1.000, 0.981 |
| p99 short @0.55 | prio_edf+cap = prio_edf+promote | tie | 1.000, 1.000, 1.034 |
| p99 short @0.60 | prio_edf+cap = prio_edf+promote | tie | 1.015, 1.000, 1.015 |
| p99 short @0.65 | prio_edf+cap = prio_edf+promote | inconclusive | 0.976, 0.940, 1.000 |
| p99 short @0.70 | prio_edf+cap = prio_edf+promote | tie | 0.971, 0.961, 1.010 |
| p99 short @0.75 | prio_edf+cap = prio_edf+promote | inconclusive | 1.066, 1.016, 1.016 |
| p99 short @0.80 | prio_edf+cap = prio_edf+promote | tie | 0.994, 1.012, 1.044 |
| p99 short @0.85 | prio_edf+cap = prio_edf+promote | inconclusive | 1.018, 1.108, 1.000 |
| p99 short @0.90 | prio_edf+cap = prio_edf+promote | inconclusive | 0.978, 1.124, 1.078 |
| p99 short @0.95 | prio_edf+cap = prio_edf+promote | inconclusive | 1.171, 1.383, 0.778 |
| p99 long @0.50 | prio_edf+cap = prio_edf+promote | tie | 1.000, 0.990, 1.000 |
| p99 long @0.55 | prio_edf+cap = prio_edf+promote | tie | 1.000, 1.009, 1.000 |
| p99 long @0.60 | prio_edf+cap = prio_edf+promote | tie | 1.009, 1.000, 1.009 |
| p99 long @0.65 | prio_edf+cap = prio_edf+promote | tie | 1.016, 0.954, 1.024 |
| p99 long @0.70 | prio_edf+cap = prio_edf+promote | inconclusive | 0.941, 0.973, 1.013 |
| p99 long @0.75 | prio_edf+cap = prio_edf+promote | inconclusive | 1.060, 1.011, 1.006 |
| p99 long @0.80 | prio_edf+cap = prio_edf+promote | tie | 0.995, 1.019, 1.045 |
| p99 long @0.85 | prio_edf+cap = prio_edf+promote | inconclusive | 1.019, 1.105, 0.989 |
| p99 long @0.90 | prio_edf+cap = prio_edf+promote | inconclusive | 0.990, 1.117, 1.079 |
| p99 long @0.95 | prio_edf+cap = prio_edf+promote | inconclusive | 1.139, 1.388, 0.788 |
| p99 liar @0.50 | prio_edf+cap = prio_edf+promote | tie | 1.000, 1.042, 0.990 |
| p99 liar @0.55 | prio_edf+cap = prio_edf+promote | tie | 1.010, 1.028, 0.981 |
| p99 liar @0.60 | prio_edf+cap = prio_edf+promote | tie | 1.000, 0.991, 0.983 |
| p99 liar @0.65 | prio_edf+cap = prio_edf+promote | inconclusive | 1.000, 0.932, 1.000 |
| p99 liar @0.70 | prio_edf+cap = prio_edf+promote | inconclusive | 1.000, 0.993, 1.062 |
| p99 liar @0.75 | prio_edf+cap = prio_edf+promote | inconclusive | 1.125, 1.051, 0.994 |
| p99 liar @0.80 | prio_edf+cap = prio_edf+promote | tie | 0.986, 0.991, 1.010 |
| p99 liar @0.85 | prio_edf+cap = prio_edf+promote | inconclusive | 1.030, 1.102, 1.014 |
| p99 liar @0.90 | prio_edf+cap = prio_edf+promote | inconclusive | 1.007, 1.058, 1.057 |
| p99 liar @0.95 | prio_edf+cap = prio_edf+promote | inconclusive | 1.167, 1.330, 0.802 |
| SLO-load | edf+cap = prio+promote | tie | 1.014, 1.000, 1.000 |
| p99 short @0.50 | edf+cap = prio+promote | tie | 1.000, 0.981, 0.981 |
| p99 short @0.55 | edf+cap = prio+promote | tie | 0.983, 1.000, 1.000 |
| p99 short @0.60 | edf+cap = prio+promote | tie | 1.030, 1.015, 1.000 |
| p99 short @0.65 | edf+cap = prio+promote | tie | 1.038, 1.012, 1.000 |
| p99 short @0.70 | edf+cap = prio+promote | tie | 0.970, 1.010, 0.990 |
| p99 short @0.75 | edf+cap = prio+promote | inconclusive | 0.938, 1.024, 1.016 |
| p99 short @0.80 | edf+cap = prio+promote | inconclusive | 1.012, 1.031, 1.066 |
| p99 short @0.85 | edf+cap = prio+promote | inconclusive | 0.929, 1.093, 0.965 |
| p99 short @0.90 | edf+cap = prio+promote | higher | 1.161, 1.113, 1.097 |
| p99 short @0.95 | edf+cap = prio+promote | inconclusive | 1.206, 1.002, 0.866 |
| p99 long @0.50 | edf+cap = prio+promote | tie | 1.010, 1.000, 1.021 |
| p99 long @0.55 | edf+cap = prio+promote | tie | 0.991, 1.000, 1.000 |
| p99 long @0.60 | edf+cap = prio+promote | tie | 1.018, 1.035, 0.983 |
| p99 long @0.65 | edf+cap = prio+promote | inconclusive | 1.056, 0.992, 1.008 |
| p99 long @0.70 | edf+cap = prio+promote | tie | 0.960, 0.993, 1.007 |
| p99 long @0.75 | edf+cap = prio+promote | tie | 0.956, 1.029, 1.018 |
| p99 long @0.80 | edf+cap = prio+promote | inconclusive | 0.995, 1.029, 1.066 |
| p99 long @0.85 | edf+cap = prio+promote | inconclusive | 0.937, 1.092, 0.971 |
| p99 long @0.90 | edf+cap = prio+promote | higher | 1.165, 1.095, 1.087 |
| p99 long @0.95 | edf+cap = prio+promote | inconclusive | 1.209, 1.011, 0.865 |
| p99 liar @0.50 | edf+cap = prio+promote | tie | 0.980, 0.980, 0.990 |
| p99 liar @0.55 | edf+cap = prio+promote | tie | 1.010, 1.019, 1.009 |
| p99 liar @0.60 | edf+cap = prio+promote | tie | 1.045, 1.026, 1.036 |
| p99 liar @0.65 | edf+cap = prio+promote | inconclusive | 1.079, 1.000, 0.985 |
| p99 liar @0.70 | edf+cap = prio+promote | tie | 0.967, 1.049, 1.021 |
| p99 liar @0.75 | edf+cap = prio+promote | inconclusive | 0.901, 1.047, 1.055 |
| p99 liar @0.80 | edf+cap = prio+promote | inconclusive | 0.991, 0.991, 1.080 |
| p99 liar @0.85 | edf+cap = prio+promote | inconclusive | 0.929, 1.084, 0.950 |
| p99 liar @0.90 | edf+cap = prio+promote | higher | 1.120, 1.128, 1.127 |
| p99 liar @0.95 | edf+cap = prio+promote | inconclusive | 1.211, 1.010, 0.854 |
| SLO-load | edf+cap = prio_edf+promote | tie | 1.014, 1.000, 0.986 |
| p99 short @0.50 | edf+cap = prio_edf+promote | tie | 1.000, 0.981, 0.981 |
| p99 short @0.55 | edf+cap = prio_edf+promote | tie | 0.983, 1.017, 1.017 |
| p99 short @0.60 | edf+cap = prio_edf+promote | tie | 1.015, 1.015, 1.015 |
| p99 short @0.65 | edf+cap = prio_edf+promote | tie | 1.012, 0.952, 1.000 |
| p99 short @0.70 | edf+cap = prio_edf+promote | tie | 0.980, 0.990, 1.010 |
| p99 short @0.75 | edf+cap = prio_edf+promote | tie | 1.000, 1.032, 1.024 |
| p99 short @0.80 | edf+cap = prio_edf+promote | tie | 0.994, 1.038, 0.994 |
| p99 short @0.85 | edf+cap = prio_edf+promote | inconclusive | 0.954, 1.093, 1.035 |
| p99 short @0.90 | edf+cap = prio_edf+promote | inconclusive | 1.034, 1.047, 1.119 |
| p99 short @0.95 | edf+cap = prio_edf+promote | inconclusive | 1.296, 1.190, 0.996 |
| p99 long @0.50 | edf+cap = prio_edf+promote | tie | 1.010, 0.990, 1.010 |
| p99 long @0.55 | edf+cap = prio_edf+promote | tie | 0.991, 1.019, 1.000 |
| p99 long @0.60 | edf+cap = prio_edf+promote | tie | 1.009, 1.018, 1.009 |
| p99 long @0.65 | edf+cap = prio_edf+promote | inconclusive | 1.040, 0.947, 1.024 |
| p99 long @0.70 | edf+cap = prio_edf+promote | tie | 0.953, 0.986, 1.020 |
| p99 long @0.75 | edf+cap = prio_edf+promote | tie | 0.989, 1.035, 1.018 |
| p99 long @0.80 | edf+cap = prio_edf+promote | tie | 0.982, 1.039, 0.991 |
| p99 long @0.85 | edf+cap = prio_edf+promote | inconclusive | 0.955, 1.088, 1.026 |
| p99 long @0.90 | edf+cap = prio_edf+promote | inconclusive | 1.051, 1.044, 1.121 |
| p99 long @0.95 | edf+cap = prio_edf+promote | inconclusive | 1.279, 1.190, 1.003 |
| p99 liar @0.50 | edf+cap = prio_edf+promote | tie | 0.970, 1.020, 0.990 |
| p99 liar @0.55 | edf+cap = prio_edf+promote | inconclusive | 1.050, 1.068, 0.991 |
| p99 liar @0.60 | edf+cap = prio_edf+promote | tie | 0.991, 0.983, 1.009 |
| p99 liar @0.65 | edf+cap = prio_edf+promote | inconclusive | 1.016, 0.947, 0.955 |
| p99 liar @0.70 | edf+cap = prio_edf+promote | inconclusive | 0.967, 1.028, 1.077 |
| p99 liar @0.75 | edf+cap = prio_edf+promote | inconclusive | 1.038, 1.094, 1.042 |
| p99 liar @0.80 | edf+cap = prio_edf+promote | tie | 0.991, 1.005, 0.986 |
| p99 liar @0.85 | edf+cap = prio_edf+promote | inconclusive | 0.975, 1.073, 1.011 |
| p99 liar @0.90 | edf+cap = prio_edf+promote | inconclusive | 1.038, 1.074, 1.160 |
| p99 liar @0.95 | edf+cap = prio_edf+promote | inconclusive | 1.326, 1.167, 1.018 |
| SLO-load | prio+promote = prio_edf+promote | tie | 1.000, 1.000, 0.986 |
| p99 short @0.50 | prio+promote = prio_edf+promote | tie | 1.000, 1.000, 1.000 |
| p99 short @0.55 | prio+promote = prio_edf+promote | tie | 1.000, 1.017, 1.017 |
| p99 short @0.60 | prio+promote = prio_edf+promote | tie | 0.986, 1.000, 1.015 |
| p99 short @0.65 | prio+promote = prio_edf+promote | inconclusive | 0.976, 0.940, 1.000 |
| p99 short @0.70 | prio+promote = prio_edf+promote | tie | 1.010, 0.980, 1.020 |
| p99 short @0.75 | prio+promote = prio_edf+promote | inconclusive | 1.066, 1.008, 1.008 |
| p99 short @0.80 | prio+promote = prio_edf+promote | inconclusive | 0.983, 1.006, 0.932 |
| p99 short @0.85 | prio+promote = prio_edf+promote | inconclusive | 1.027, 1.000, 1.072 |
| p99 short @0.90 | prio+promote = prio_edf+promote | inconclusive | 0.891, 0.941, 1.020 |
| p99 short @0.95 | prio+promote = prio_edf+promote | higher | 1.074, 1.188, 1.150 |
| p99 long @0.50 | prio+promote = prio_edf+promote | tie | 1.000, 0.990, 0.990 |
| p99 long @0.55 | prio+promote = prio_edf+promote | tie | 1.000, 1.019, 1.000 |
| p99 long @0.60 | prio+promote = prio_edf+promote | tie | 0.991, 0.983, 1.027 |
| p99 long @0.65 | prio+promote = prio_edf+promote | tie | 0.985, 0.954, 1.016 |
| p99 long @0.70 | prio+promote = prio_edf+promote | tie | 0.993, 0.993, 1.013 |
| p99 long @0.75 | prio+promote = prio_edf+promote | tie | 1.035, 1.006, 1.000 |
| p99 long @0.80 | prio+promote = prio_edf+promote | inconclusive | 0.986, 1.009, 0.930 |
| p99 long @0.85 | prio+promote = prio_edf+promote | inconclusive | 1.019, 0.996, 1.056 |
| p99 long @0.90 | prio+promote = prio_edf+promote | inconclusive | 0.903, 0.953, 1.031 |
| p99 long @0.95 | prio+promote = prio_edf+promote | higher | 1.058, 1.178, 1.159 |
| p99 liar @0.50 | prio+promote = prio_edf+promote | tie | 0.990, 1.042, 1.000 |
| p99 liar @0.55 | prio+promote = prio_edf+promote | tie | 1.039, 1.048, 0.981 |
| p99 liar @0.60 | prio+promote = prio_edf+promote | inconclusive | 0.949, 0.958, 0.974 |
| p99 liar @0.65 | prio+promote = prio_edf+promote | inconclusive | 0.941, 0.947, 0.969 |
| p99 liar @0.70 | prio+promote = prio_edf+promote | inconclusive | 1.000, 0.980, 1.055 |
| p99 liar @0.75 | prio+promote = prio_edf+promote | inconclusive | 1.152, 1.045, 0.989 |
| p99 liar @0.80 | prio+promote = prio_edf+promote | inconclusive | 1.000, 1.014, 0.913 |
| p99 liar @0.85 | prio+promote = prio_edf+promote | inconclusive | 1.050, 0.989, 1.064 |
| p99 liar @0.90 | prio+promote = prio_edf+promote | inconclusive | 0.927, 0.952, 1.029 |
| p99 liar @0.95 | prio+promote = prio_edf+promote | higher | 1.095, 1.155, 1.191 |
| SLO-load | fifo+rx = prio+rx | tie | 0.986, 0.986, 1.014 |
| p99 short @0.50 | fifo+rx = prio+rx | tie | 1.000, 1.019, 1.020 |
| p99 short @0.55 | fifo+rx = prio+rx | tie | 1.034, 1.000, 1.017 |
| p99 short @0.60 | fifo+rx = prio+rx | tie | 0.985, 1.000, 1.000 |
| p99 short @0.65 | fifo+rx = prio+rx | tie | 0.988, 1.000, 1.012 |
| p99 short @0.70 | fifo+rx = prio+rx | tie | 1.010, 0.990, 1.020 |
| p99 short @0.75 | fifo+rx = prio+rx | tie | 0.984, 1.049, 0.992 |
| p99 short @0.80 | fifo+rx = prio+rx | tie | 0.977, 1.043, 0.953 |
| p99 short @0.85 | fifo+rx = prio+rx | inconclusive | 0.979, 1.026, 0.938 |
| p99 short @0.90 | fifo+rx = prio+rx | inconclusive | 0.993, 0.954, 1.063 |
| p99 short @0.95 | fifo+rx = prio+rx | inconclusive | 1.271, 1.244, 0.856 |
| p99 long @0.50 | fifo+rx = prio+rx | tie | 1.010, 1.020, 1.010 |
| p99 long @0.55 | fifo+rx = prio+rx | tie | 1.029, 1.010, 1.019 |
| p99 long @0.60 | fifo+rx = prio+rx | tie | 0.991, 0.983, 1.018 |
| p99 long @0.65 | fifo+rx = prio+rx | tie | 0.985, 1.000, 1.016 |
| p99 long @0.70 | fifo+rx = prio+rx | tie | 1.007, 1.007, 1.007 |
| p99 long @0.75 | fifo+rx = prio+rx | tie | 0.972, 1.023, 0.989 |
| p99 long @0.80 | fifo+rx = prio+rx | tie | 0.982, 1.038, 0.959 |
| p99 long @0.85 | fifo+rx = prio+rx | inconclusive | 0.964, 1.025, 0.944 |
| p99 long @0.90 | fifo+rx = prio+rx | inconclusive | 0.987, 0.952, 1.056 |
| p99 long @0.95 | fifo+rx = prio+rx | inconclusive | 1.250, 1.239, 0.867 |
| p99 liar @0.50 | fifo+rx = prio+rx | tie | 0.980, 0.980, 0.970 |
| p99 liar @0.55 | fifo+rx = prio+rx | tie | 1.009, 0.990, 1.000 |
| p99 liar @0.60 | fifo+rx = prio+rx | tie | 0.957, 1.000, 1.036 |
| p99 liar @0.65 | fifo+rx = prio+rx | tie | 0.961, 1.023, 0.992 |
| p99 liar @0.70 | fifo+rx = prio+rx | tie | 0.973, 0.960, 1.013 |
| p99 liar @0.75 | fifo+rx = prio+rx | tie | 0.967, 0.983, 0.994 |
| p99 liar @0.80 | fifo+rx = prio+rx | inconclusive | 0.986, 1.058, 0.936 |
| p99 liar @0.85 | fifo+rx = prio+rx | inconclusive | 1.041, 1.036, 0.928 |
| p99 liar @0.90 | fifo+rx = prio+rx | inconclusive | 1.029, 0.983, 1.092 |
| p99 liar @0.95 | fifo+rx = prio+rx | inconclusive | 1.227, 1.262, 0.859 |
| SLO-load | fifo+rx = prio_edf+rx | tie | 0.986, 1.000, 1.000 |
| p99 short @0.50 | fifo+rx = prio_edf+rx | tie | 1.000, 1.000, 1.039 |
| p99 short @0.55 | fifo+rx = prio_edf+rx | tie | 1.017, 0.983, 1.017 |
| p99 short @0.60 | fifo+rx = prio_edf+rx | tie | 0.985, 1.015, 1.030 |
| p99 short @0.65 | fifo+rx = prio_edf+rx | tie | 1.012, 1.025, 1.012 |
| p99 short @0.70 | fifo+rx = prio_edf+rx | tie | 1.020, 0.970, 1.000 |
| p99 short @0.75 | fifo+rx = prio_edf+rx | inconclusive | 1.008, 1.057, 0.984 |
| p99 short @0.80 | fifo+rx = prio_edf+rx | tie | 0.965, 1.037, 0.976 |
| p99 short @0.85 | fifo+rx = prio_edf+rx | tie | 1.038, 0.987, 1.000 |
| p99 short @0.90 | fifo+rx = prio_edf+rx | inconclusive | 0.941, 0.956, 1.057 |
| p99 short @0.95 | fifo+rx = prio_edf+rx | higher | 1.209, 1.220, 1.244 |
| p99 long @0.50 | fifo+rx = prio_edf+rx | tie | 1.010, 1.000, 1.021 |
| p99 long @0.55 | fifo+rx = prio_edf+rx | tie | 1.010, 0.990, 1.010 |
| p99 long @0.60 | fifo+rx = prio_edf+rx | tie | 1.000, 0.983, 1.018 |
| p99 long @0.65 | fifo+rx = prio_edf+rx | tie | 1.000, 1.016, 1.040 |
| p99 long @0.70 | fifo+rx = prio_edf+rx | tie | 1.007, 0.966, 1.007 |
| p99 long @0.75 | fifo+rx = prio_edf+rx | tie | 1.006, 1.035, 0.977 |
| p99 long @0.80 | fifo+rx = prio_edf+rx | tie | 0.972, 1.033, 0.977 |
| p99 long @0.85 | fifo+rx = prio_edf+rx | tie | 1.032, 1.000, 0.990 |
| p99 long @0.90 | fifo+rx = prio_edf+rx | inconclusive | 0.949, 0.952, 1.039 |
| p99 long @0.95 | fifo+rx = prio_edf+rx | higher | 1.200, 1.215, 1.246 |
| p99 liar @0.50 | fifo+rx = prio_edf+rx | tie | 0.990, 0.970, 1.000 |
| p99 liar @0.55 | fifo+rx = prio_edf+rx | tie | 0.981, 1.000, 1.038 |
| p99 liar @0.60 | fifo+rx = prio_edf+rx | tie | 0.966, 1.000, 1.009 |
| p99 liar @0.65 | fifo+rx = prio_edf+rx | tie | 1.023, 1.016, 1.008 |
| p99 liar @0.70 | fifo+rx = prio_edf+rx | inconclusive | 0.973, 0.933, 0.966 |
| p99 liar @0.75 | fifo+rx = prio_edf+rx | tie | 0.978, 1.029, 0.961 |
| p99 liar @0.80 | fifo+rx = prio_edf+rx | tie | 1.000, 1.049, 0.964 |
| p99 liar @0.85 | fifo+rx = prio_edf+rx | tie | 1.048, 0.968, 0.973 |
| p99 liar @0.90 | fifo+rx = prio_edf+rx | inconclusive | 0.984, 0.924, 1.079 |
| p99 liar @0.95 | fifo+rx = prio_edf+rx | higher | 1.198, 1.189, 1.242 |
| SLO-load | fifo+rx = edf+rx | tie | 1.000, 1.000, 1.014 |
| p99 short @0.50 | fifo+rx = edf+rx | tie | 1.000, 1.019, 1.020 |
| p99 short @0.55 | fifo+rx = edf+rx | tie | 1.000, 1.000, 1.017 |
| p99 short @0.60 | fifo+rx = edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.65 | fifo+rx = edf+rx | tie | 1.024, 1.012, 1.000 |
| p99 short @0.70 | fifo+rx = edf+rx | tie | 1.020, 1.010, 1.031 |
| p99 short @0.75 | fifo+rx = edf+rx | tie | 0.984, 1.049, 0.976 |
| p99 short @0.80 | fifo+rx = edf+rx | tie | 0.959, 1.025, 1.006 |
| p99 short @0.85 | fifo+rx = edf+rx | tie | 0.991, 1.013, 0.950 |
| p99 short @0.90 | fifo+rx = edf+rx | inconclusive | 0.907, 0.942, 0.984 |
| p99 short @0.95 | fifo+rx = edf+rx | higher | 1.191, 1.375, 1.204 |
| p99 long @0.50 | fifo+rx = edf+rx | tie | 1.000, 1.000, 1.010 |
| p99 long @0.55 | fifo+rx = edf+rx | tie | 1.010, 1.019, 1.010 |
| p99 long @0.60 | fifo+rx = edf+rx | tie | 1.000, 0.983, 1.009 |
| p99 long @0.65 | fifo+rx = edf+rx | tie | 0.992, 1.000, 1.016 |
| p99 long @0.70 | fifo+rx = edf+rx | tie | 1.014, 1.000, 1.028 |
| p99 long @0.75 | fifo+rx = edf+rx | tie | 0.977, 1.029, 0.983 |
| p99 long @0.80 | fifo+rx = edf+rx | tie | 0.968, 1.019, 1.009 |
| p99 long @0.85 | fifo+rx = edf+rx | tie | 0.996, 1.000, 0.955 |
| p99 long @0.90 | fifo+rx = edf+rx | inconclusive | 0.910, 0.933, 0.988 |
| p99 long @0.95 | fifo+rx = edf+rx | higher | 1.191, 1.406, 1.206 |
| p99 liar @0.50 | fifo+rx = edf+rx | tie | 0.970, 0.980, 1.000 |
| p99 liar @0.55 | fifo+rx = edf+rx | tie | 1.000, 1.019, 1.019 |
| p99 liar @0.60 | fifo+rx = edf+rx | tie | 0.974, 0.982, 1.036 |
| p99 liar @0.65 | fifo+rx = edf+rx | tie | 1.023, 1.000, 0.969 |
| p99 liar @0.70 | fifo+rx = edf+rx | tie | 0.987, 0.993, 0.980 |
| p99 liar @0.75 | fifo+rx = edf+rx | inconclusive | 0.934, 1.075, 0.928 |
| p99 liar @0.80 | fifo+rx = edf+rx | tie | 1.005, 1.024, 0.995 |
| p99 liar @0.85 | fifo+rx = edf+rx | inconclusive | 1.033, 1.014, 0.949 |
| p99 liar @0.90 | fifo+rx = edf+rx | inconclusive | 0.914, 0.987, 1.007 |
| p99 liar @0.95 | fifo+rx = edf+rx | higher | 1.159, 1.364, 1.177 |
| SLO-load | prio+rx = prio_edf+rx | tie | 1.000, 1.014, 0.986 |
| p99 short @0.50 | prio+rx = prio_edf+rx | tie | 1.000, 0.981, 1.019 |
| p99 short @0.55 | prio+rx = prio_edf+rx | tie | 0.984, 0.983, 1.000 |
| p99 short @0.60 | prio+rx = prio_edf+rx | tie | 1.000, 1.015, 1.030 |
| p99 short @0.65 | prio+rx = prio_edf+rx | tie | 1.025, 1.025, 1.000 |
| p99 short @0.70 | prio+rx = prio_edf+rx | tie | 1.010, 0.980, 0.980 |
| p99 short @0.75 | prio+rx = prio_edf+rx | tie | 1.024, 1.008, 0.992 |
| p99 short @0.80 | prio+rx = prio_edf+rx | tie | 0.988, 0.994, 1.025 |
| p99 short @0.85 | prio+rx = prio_edf+rx | inconclusive | 1.061, 0.962, 1.067 |
| p99 short @0.90 | prio+rx = prio_edf+rx | inconclusive | 0.948, 1.003, 0.995 |
| p99 short @0.95 | prio+rx = prio_edf+rx | inconclusive | 0.952, 0.980, 1.454 |
| p99 long @0.50 | prio+rx = prio_edf+rx | tie | 1.000, 0.980, 1.010 |
| p99 long @0.55 | prio+rx = prio_edf+rx | tie | 0.981, 0.981, 0.991 |
| p99 long @0.60 | prio+rx = prio_edf+rx | tie | 1.009, 1.000, 1.000 |
| p99 long @0.65 | prio+rx = prio_edf+rx | tie | 1.016, 1.016, 1.023 |
| p99 long @0.70 | prio+rx = prio_edf+rx | tie | 1.000, 0.960, 1.000 |
| p99 long @0.75 | prio+rx = prio_edf+rx | tie | 1.035, 1.011, 0.988 |
| p99 long @0.80 | prio+rx = prio_edf+rx | tie | 0.991, 0.995, 1.019 |
| p99 long @0.85 | prio+rx = prio_edf+rx | inconclusive | 1.070, 0.975, 1.048 |
| p99 long @0.90 | prio+rx = prio_edf+rx | tie | 0.962, 1.000, 0.984 |
| p99 long @0.95 | prio+rx = prio_edf+rx | inconclusive | 0.960, 0.981, 1.438 |
| p99 liar @0.50 | prio+rx = prio_edf+rx | tie | 1.010, 0.990, 1.031 |
| p99 liar @0.55 | prio+rx = prio_edf+rx | tie | 0.972, 1.010, 1.038 |
| p99 liar @0.60 | prio+rx = prio_edf+rx | tie | 1.009, 1.000, 0.974 |
| p99 liar @0.65 | prio+rx = prio_edf+rx | inconclusive | 1.065, 0.992, 1.016 |
| p99 liar @0.70 | prio+rx = prio_edf+rx | tie | 1.000, 0.972, 0.954 |
| p99 liar @0.75 | prio+rx = prio_edf+rx | tie | 1.011, 1.047, 0.966 |
| p99 liar @0.80 | prio+rx = prio_edf+rx | tie | 1.014, 0.991, 1.029 |
| p99 liar @0.85 | prio+rx = prio_edf+rx | inconclusive | 1.007, 0.934, 1.048 |
| p99 liar @0.90 | prio+rx = prio_edf+rx | inconclusive | 0.956, 0.940, 0.989 |
| p99 liar @0.95 | prio+rx = prio_edf+rx | inconclusive | 0.976, 0.943, 1.446 |
| SLO-load | prio+rx = edf+rx | tie | 1.014, 1.014, 1.000 |
| p99 short @0.50 | prio+rx = edf+rx | tie | 1.000, 1.000, 1.000 |
| p99 short @0.55 | prio+rx = edf+rx | tie | 0.967, 1.000, 1.000 |
| p99 short @0.60 | prio+rx = edf+rx | tie | 1.015, 1.000, 1.000 |
| p99 short @0.65 | prio+rx = edf+rx | tie | 1.037, 1.012, 0.988 |
| p99 short @0.70 | prio+rx = edf+rx | tie | 1.010, 1.020, 1.010 |
| p99 short @0.75 | prio+rx = edf+rx | tie | 1.000, 1.000, 0.984 |
| p99 short @0.80 | prio+rx = edf+rx | inconclusive | 0.982, 0.982, 1.056 |
| p99 short @0.85 | prio+rx = edf+rx | tie | 1.013, 0.987, 1.013 |
| p99 short @0.90 | prio+rx = edf+rx | inconclusive | 0.914, 0.987, 0.925 |
| p99 short @0.95 | prio+rx = edf+rx | inconclusive | 0.937, 1.105, 1.408 |
| p99 long @0.50 | prio+rx = edf+rx | tie | 0.990, 0.980, 1.000 |
| p99 long @0.55 | prio+rx = edf+rx | tie | 0.981, 1.009, 0.991 |
| p99 long @0.60 | prio+rx = edf+rx | tie | 1.009, 1.000, 0.991 |
| p99 long @0.65 | prio+rx = edf+rx | tie | 1.008, 1.000, 1.000 |
| p99 long @0.70 | prio+rx = edf+rx | tie | 1.007, 0.993, 1.021 |
| p99 long @0.75 | prio+rx = edf+rx | tie | 1.006, 1.006, 0.994 |
| p99 long @0.80 | prio+rx = edf+rx | inconclusive | 0.986, 0.982, 1.053 |
| p99 long @0.85 | prio+rx = edf+rx | tie | 1.033, 0.975, 1.011 |
| p99 long @0.90 | prio+rx = edf+rx | inconclusive | 0.922, 0.979, 0.936 |
| p99 long @0.95 | prio+rx = edf+rx | inconclusive | 0.952, 1.135, 1.392 |
| p99 liar @0.50 | prio+rx = edf+rx | tie | 0.990, 1.000, 1.031 |
| p99 liar @0.55 | prio+rx = edf+rx | tie | 0.991, 1.029, 1.019 |
| p99 liar @0.60 | prio+rx = edf+rx | tie | 1.018, 0.982, 1.000 |
| p99 liar @0.65 | prio+rx = edf+rx | inconclusive | 1.065, 0.977, 0.977 |
| p99 liar @0.70 | prio+rx = edf+rx | tie | 1.014, 1.035, 0.967 |
| p99 liar @0.75 | prio+rx = edf+rx | inconclusive | 0.966, 1.094, 0.933 |
| p99 liar @0.80 | prio+rx = edf+rx | inconclusive | 1.019, 0.968, 1.063 |
| p99 liar @0.85 | prio+rx = edf+rx | tie | 0.993, 0.979, 1.022 |
| p99 liar @0.90 | prio+rx = edf+rx | inconclusive | 0.888, 1.004, 0.923 |
| p99 liar @0.95 | prio+rx = edf+rx | inconclusive | 0.944, 1.081, 1.370 |
| SLO-load | prio_edf+rx = edf+rx | tie | 1.014, 1.000, 1.014 |
| p99 short @0.50 | prio_edf+rx = edf+rx | tie | 1.000, 1.019, 0.981 |
| p99 short @0.55 | prio_edf+rx = edf+rx | tie | 0.983, 1.017, 1.000 |
| p99 short @0.60 | prio_edf+rx = edf+rx | tie | 1.015, 0.986, 0.971 |
| p99 short @0.65 | prio_edf+rx = edf+rx | tie | 1.012, 0.988, 0.988 |
| p99 short @0.70 | prio_edf+rx = edf+rx | tie | 1.000, 1.041, 1.031 |
| p99 short @0.75 | prio_edf+rx = edf+rx | tie | 0.977, 0.992, 0.992 |
| p99 short @0.80 | prio_edf+rx = edf+rx | tie | 0.994, 0.988, 1.030 |
| p99 short @0.85 | prio_edf+rx = edf+rx | tie | 0.955, 1.026, 0.950 |
| p99 short @0.90 | prio_edf+rx = edf+rx | inconclusive | 0.964, 0.985, 0.930 |
| p99 short @0.95 | prio_edf+rx = edf+rx | inconclusive | 0.985, 1.128, 0.968 |
| p99 long @0.50 | prio_edf+rx = edf+rx | tie | 0.990, 1.000, 0.990 |
| p99 long @0.55 | prio_edf+rx = edf+rx | tie | 1.000, 1.029, 1.000 |
| p99 long @0.60 | prio_edf+rx = edf+rx | tie | 1.000, 1.000, 0.991 |
| p99 long @0.65 | prio_edf+rx = edf+rx | tie | 0.992, 0.985, 0.977 |
| p99 long @0.70 | prio_edf+rx = edf+rx | tie | 1.007, 1.035, 1.021 |
| p99 long @0.75 | prio_edf+rx = edf+rx | tie | 0.972, 0.994, 1.006 |
| p99 long @0.80 | prio_edf+rx = edf+rx | tie | 0.995, 0.986, 1.033 |
| p99 long @0.85 | prio_edf+rx = edf+rx | tie | 0.966, 1.000, 0.965 |
| p99 long @0.90 | prio_edf+rx = edf+rx | tie | 0.958, 0.979, 0.951 |
| p99 long @0.95 | prio_edf+rx = edf+rx | inconclusive | 0.992, 1.157, 0.968 |
| p99 liar @0.50 | prio_edf+rx = edf+rx | tie | 0.980, 1.010, 1.000 |
| p99 liar @0.55 | prio_edf+rx = edf+rx | tie | 1.019, 1.019, 0.981 |
| p99 liar @0.60 | prio_edf+rx = edf+rx | tie | 1.009, 0.982, 1.027 |
| p99 liar @0.65 | prio_edf+rx = edf+rx | tie | 1.000, 0.985, 0.962 |
| p99 liar @0.70 | prio_edf+rx = edf+rx | inconclusive | 1.014, 1.064, 1.014 |
| p99 liar @0.75 | prio_edf+rx = edf+rx | tie | 0.955, 1.045, 0.965 |
| p99 liar @0.80 | prio_edf+rx = edf+rx | tie | 1.005, 0.977, 1.033 |
| p99 liar @0.85 | prio_edf+rx = edf+rx | tie | 0.986, 1.048, 0.975 |
| p99 liar @0.90 | prio_edf+rx = edf+rx | inconclusive | 0.929, 1.068, 0.933 |
| p99 liar @0.95 | prio_edf+rx = edf+rx | inconclusive | 0.967, 1.147, 0.947 |

A/A noise range on SLO-load: none (no pair called different). On p99: x1.195 at 0.90, x1.626 at 0.95.

## T2: rho = 0.80

Medians of repeats: p99 and mean latency (us), served = answered / sent.

| config | short p99 | short mean | short served | long p99 | long mean | long served | liar p99 | liar mean | liar served |
|---|---|---|---|---|---|---|---|---|---|
| fifo | 165 | 32.2 | 100.00% | 213 | 77.3 | 100.00% | 214 | 77.2 | 100.00% |
| prio | 159 | 31.9 | 100.00% | 206 | 76.9 | 100.00% | 205 | 76.9 | 100.00% |
| prio_edf | 164 | 32.2 | 100.00% | 213 | 77.2 | 100.00% | 216 | 77.3 | 100.00% |
| hinted | 83 | 26.6 | 100.00% | 251 | 80.7 | 100.00% | 129 | 71.8 | 100.00% |
| edf | 161 | 32.1 | 100.00% | 209 | 77.1 | 100.00% | 213 | 77.2 | 100.00% |
| fifo+rx | 169 | 32.5 | 100.00% | 217 | 77.5 | 100.00% | 218 | 77.5 | 100.00% |
| prio+rx | 167 | 32.5 | 100.00% | 214 | 77.6 | 100.00% | 215 | 77.4 | 100.00% |
| prio_edf+rx | 165 | 32.9 | 100.00% | 212 | 77.8 | 100.00% | 216 | 78.0 | 100.00% |
| hinted+rx | 69 | 24.9 | 100.00% | 262 | 81.7 | 100.00% | 115 | 69.8 | 100.00% |
| edf+rx | 167 | 32.4 | 100.00% | 215 | 77.5 | 100.00% | 219 | 77.9 | 100.00% |
| prio+cap | 162 | 32.0 | 100.00% | 207 | 76.8 | 100.00% | 208 | 76.8 | 100.00% |
| prio_edf+cap | 164 | 32.2 | 100.00% | 210 | 77.1 | 100.00% | 214 | 77.3 | 100.00% |
| hinted+cap | 83 | 26.5 | 100.00% | 250 | 80.0 | 100.00% | 130 | 71.5 | 100.00% |
| edf+cap | 166 | 32.4 | 100.00% | 213 | 77.3 | 100.00% | 213 | 77.2 | 100.00% |
| prio+promote | 172 | 32.8 | 100.00% | 219 | 77.7 | 100.00% | 216 | 77.9 | 100.00% |
| prio_edf+promote | 166 | 32.3 | 100.00% | 214 | 77.2 | 100.00% | 212 | 77.5 | 100.00% |
| hinted+promote | 84 | 26.7 | 100.00% | 258 | 80.8 | 100.00% | 130 | 71.8 | 100.00% |

## T2: rho = 0.90

Medians of repeats: p99 and mean latency (us), served = answered / sent.

| config | short p99 | short mean | short served | long p99 | long mean | long served | liar p99 | liar mean | liar served |
|---|---|---|---|---|---|---|---|---|---|
| fifo | 369 | 68.5 | 100.00% | 411 | 113.4 | 100.00% | 409 | 113.4 | 100.00% |
| prio | 386 | 67.6 | 100.00% | 435 | 112.7 | 100.00% | 437 | 113.5 | 100.00% |
| prio_edf | 382 | 69.3 | 100.00% | 426 | 114.4 | 100.00% | 436 | 115.0 | 100.00% |
| hinted | 103 | 38.2 | 100.00% | 542 | 123.1 | 100.00% | 149 | 83.7 | 100.00% |
| edf | 376 | 69.4 | 100.00% | 422 | 114.4 | 100.00% | 419 | 115.5 | 100.00% |
| fifo+rx | 408 | 70.7 | 100.00% | 455 | 116.1 | 100.00% | 443 | 116.5 | 100.00% |
| prio+rx | 393 | 70.6 | 100.00% | 439 | 115.9 | 100.00% | 453 | 116.1 | 100.00% |
| prio_edf+rx | 387 | 70.0 | 100.00% | 432 | 114.5 | 100.00% | 435 | 115.4 | 100.00% |
| hinted+rx | 88 | 32.9 | 100.00% | 625 | 135.7 | 100.00% | 132 | 77.8 | 100.00% |
| edf+rx | 370 | 68.7 | 100.00% | 414 | 113.7 | 100.00% | 406 | 114.2 | 100.00% |
| prio+cap | 369 | 67.4 | 100.00% | 416 | 112.3 | 100.00% | 410 | 112.4 | 100.00% |
| prio_edf+cap | 368 | 68.0 | 100.00% | 413 | 112.9 | 100.00% | 405 | 112.7 | 100.00% |
| hinted+cap | 118 | 40.5 | 100.00% | 559 | 125.4 | 100.00% | 167 | 85.3 | 100.00% |
| edf+cap | 364 | 65.8 | 100.00% | 410 | 110.9 | 100.00% | 393 | 109.6 | 100.00% |
| prio+promote | 405 | 71.0 | 100.00% | 449 | 116.3 | 100.00% | 442 | 116.5 | 100.00% |
| prio_edf+promote | 381 | 68.3 | 100.00% | 428 | 114.1 | 100.00% | 421 | 113.7 | 100.00% |
| hinted+promote | 120 | 40.3 | 100.00% | 572 | 126.9 | 100.00% | 169 | 85.1 | 100.00% |

## Secondary: each kind's p99 per sweep level, paired rule

H = higher p99 (worse), L = lower, T = tie, I = inconclusive; * = noise-limited.

| comparison | kind | 0.50 | 0.55 | 0.60 | 0.65 | 0.70 | 0.75 | 0.80 | 0.85 | 0.90 | 0.95 | 1.00 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fifo+rx vs fifo fifo | short | T | T | T | T | T | T | T | I | H* | I | - |
| fifo+rx vs fifo fifo | long | T | T | T | T | T | T | T | I | H* | I | - |
| fifo+rx vs fifo fifo | liar | T | T | T | T | I | I | T | I | I | I | - |
| fifo+rx vs plain fifo | short | T | T | T | T | T | T | T | I | H* | I | - |
| fifo+rx vs plain fifo | long | T | T | T | T | T | T | T | I | H* | I | - |
| fifo+rx vs plain fifo | liar | T | T | T | T | I | I | T | I | I | I | - |
| prio vs fifo fifo | short | T | T | T | I | T | T | I | I | I | H* | - |
| prio vs fifo fifo | long | T | T | T | I | T | T | I | I | I | H* | - |
| prio vs fifo fifo | liar | T | T | T | I | I | T | I | I | I | I | - |
| prio+rx vs fifo fifo | short | T | T | T | T | T | T | T | I | I | I | - |
| prio+rx vs fifo fifo | long | T | T | T | T | T | T | T | I | I | I | - |
| prio+rx vs fifo fifo | liar | T | T | T | I | T | T | I | I | I | I | - |
| prio+rx vs plain prio | short | T | T | T | T | T | T | I | T | I | I | - |
| prio+rx vs plain prio | long | T | T | T | T | T | T | I | T | I | I | - |
| prio+rx vs plain prio | liar | T | T | T | T | T | I | T | T | I | I | - |
| prio+cap vs fifo fifo | short | T | T | T | T | T | T | T | I | I | I | - |
| prio+cap vs fifo fifo | long | T | T | T | I | T | T | T | I | I | I | - |
| prio+cap vs fifo fifo | liar | T | T | T | I | T | I | T | I | I | I | - |
| prio+cap vs plain prio | short | T | T | T | T | T | T | I | I | I | I | - |
| prio+cap vs plain prio | long | T | T | T | T | T | T | I | T | I | I | - |
| prio+cap vs plain prio | liar | T | T | I | T | I | I | I | T | I | I | - |
| prio+promote vs fifo fifo | short | T | T | T | I | T | T | I | T | I | I | - |
| prio+promote vs fifo fifo | long | T | T | T | I | T | T | I | T | I | I | - |
| prio+promote vs fifo fifo | liar | T | T | T | T | I | T | I | T | I | H* | - |
| prio+promote vs plain prio | short | T | T | T | T | T | T | I | T | I | I | - |
| prio+promote vs plain prio | long | T | T | T | T | T | T | I | T | I | I | - |
| prio+promote vs plain prio | liar | T | T | I | I | T | I | I | T | I | I | - |
| prio_edf vs fifo fifo | short | T | T | T | T | T | T | T | T | I | H* | - |
| prio_edf vs fifo fifo | long | T | T | T | T | T | T | I | I | I | H* | - |
| prio_edf vs fifo fifo | liar | T | T | T | I | T | T | I | I | I | H* | - |
| prio_edf vs rung below prio | short | T | T | T | T | T | T | I | T | I | I | - |
| prio_edf vs rung below prio | long | T | T | T | T | T | T | I | T | I | I | - |
| prio_edf vs rung below prio | liar | T | T | T | T | T | T | I | T | I | I | - |
| prio_edf+rx vs fifo fifo | short | T | T | T | I | T | T | T | I | I | H* | - |
| prio_edf+rx vs fifo fifo | long | T | T | T | I | T | T | T | I | I | H* | - |
| prio_edf+rx vs fifo fifo | liar | T | T | T | T | T | I | I | I | I | H* | - |
| prio_edf+rx vs plain prio_edf | short | T | T | T | T | I | T | T | I | T | I | - |
| prio_edf+rx vs plain prio_edf | long | T | T | T | T | I | T | I | I | T | I | - |
| prio_edf+rx vs plain prio_edf | liar | T | T | T | T | I | T | I | I | T | I | - |
| prio_edf+cap vs fifo fifo | short | T | T | T | I | T | T | T | I | I | H* | - |
| prio_edf+cap vs fifo fifo | long | T | T | T | I | T | T | T | I | I | H* | - |
| prio_edf+cap vs fifo fifo | liar | T | T | T | I | T | T | T | I | I | H* | - |
| prio_edf+cap vs plain prio_edf | short | T | T | T | T | T | T | I | I | I | I | - |
| prio_edf+cap vs plain prio_edf | long | T | T | T | T | T | T | I | I | I | I | - |
| prio_edf+cap vs plain prio_edf | liar | T | T | T | T | T | T | I | I | I | I | - |
| prio_edf+promote vs fifo fifo | short | T | T | T | T | T | T | T | I | I | H* | - |
| prio_edf+promote vs fifo fifo | long | T | T | T | T | T | T | T | I | I | H* | - |
| prio_edf+promote vs fifo fifo | liar | T | T | T | I | T | I | T | I | I | H* | - |
| prio_edf+promote vs plain prio_edf | short | T | T | T | T | T | I | T | I | I | I | - |
| prio_edf+promote vs plain prio_edf | long | T | T | T | T | T | T | I | T | I | I | - |
| prio_edf+promote vs plain prio_edf | liar | T | T | T | I | I | I | I | T | I | I | - |
| hinted vs fifo fifo | short | L | L | L | L | L | L | L | L | L | L | - |
| hinted vs fifo fifo | long | T | I | I | H | H | H | H | H | H | H* | - |
| hinted vs fifo fifo | liar | I | L | L | L | L | L | L | L | L | L | - |
| hinted vs rung below prio_edf | short | L | L | L | L | L | L | L | L | L | L | - |
| hinted vs rung below prio_edf | long | T | I | I | H | H | H | H | H | H | I | - |
| hinted vs rung below prio_edf | liar | I | I | L | L | L | L | L | L | L | L | - |
| hinted+rx vs fifo fifo | short | L | L | L | L | L | L | L | L | L | L | - |
| hinted+rx vs fifo fifo | long | I | T | H | H | H | H | H | H | H | H | - |
| hinted+rx vs fifo fifo | liar | L | L | L | L | L | L | L | L | L | L | - |
| hinted+rx vs plain hinted | short | T | T | T | T | L | L | L | L | L* | I | - |
| hinted+rx vs plain hinted | long | T | T | T | I | I | I | I | I | I | H | - |
| hinted+rx vs plain hinted | liar | T | T | T | T | I | L | L | L | L* | I | - |
| hinted+cap vs fifo fifo | short | L | L | L | L | L | L | L | L | L | I | - |
| hinted+cap vs fifo fifo | long | T | I | H | H | H | H | H | H | H | I | - |
| hinted+cap vs fifo fifo | liar | L | I | L | L | L | L | L | L | L | I | - |
| hinted+cap vs plain hinted | short | T | T | T | T | T | T | T | T | H | H | - |
| hinted+cap vs plain hinted | long | T | T | T | T | I | I | T | T | I | L* | - |
| hinted+cap vs plain hinted | liar | I | T | T | T | T | T | T | T | H | H | - |
| hinted+promote vs fifo fifo | short | L | L | L | L | L | L | L | L | L | L | - |
| hinted+promote vs fifo fifo | long | T | T | H | I | H | H | H | H | H | I | - |
| hinted+promote vs fifo fifo | liar | I | L | L | L | L | L | L | L | L | L | - |
| hinted+promote vs plain hinted | short | T | T | T | T | T | T | T | T | H* | H | - |
| hinted+promote vs plain hinted | long | T | T | T | T | T | I | T | I | I | I | - |
| hinted+promote vs plain hinted | liar | T | T | T | T | T | T | T | T | H* | H | - |
| edf vs fifo fifo | short | T | T | T | I | T | T | I | I | I | H* | - |
| edf vs fifo fifo | long | T | T | T | I | T | T | I | I | I | H* | - |
| edf vs fifo fifo | liar | T | T | I | I | I | T | I | T | I | H* | - |
| edf+rx vs fifo fifo | short | T | T | T | T | T | T | T | I | I | H* | - |
| edf+rx vs fifo fifo | long | T | T | T | T | T | T | T | I | I | H* | - |
| edf+rx vs fifo fifo | liar | T | T | T | I | T | I | T | I | I | I | - |
| edf+rx vs plain edf | short | T | T | T | T | T | T | T | I | I | I | - |
| edf+rx vs plain edf | long | T | T | T | T | T | T | T | I | I | I | - |
| edf+rx vs plain edf | liar | T | T | I | I | I | I | I | I | I | L* | - |
| edf+cap vs fifo fifo | short | T | T | T | I | T | T | T | I | I | I | - |
| edf+cap vs fifo fifo | long | T | T | T | I | T | T | T | I | I | I | - |
| edf+cap vs fifo fifo | liar | T | I | T | I | T | I | T | I | I | I | - |
| edf+cap vs plain edf | short | T | T | T | T | T | T | I | I | I | L* | - |
| edf+cap vs plain edf | long | T | T | T | T | T | I | I | I | I | L* | - |
| edf+cap vs plain edf | liar | T | I | I | T | T | I | I | I | I | L* | - |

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

## F3: served fraction per class and the overflow list (duration-mislabeled, rho >= 0.9)

Median of repeats. rq_overflow / hinted_overflow: threads readied into the overflow list during the level (the 32-slot ring was full).

| config | rho | NORMAL served | rq_overflow | hinted_overflow |
|---|---|---|---|---|
| fifo | 0.90 | 1.000 | 3922 | 0 |
| fifo | 0.95 | 1.000 | 86129 | 0 |
| fifo | 1.00 | 0.965 | 1010764 | 0 |
| prio | 0.90 | 1.000 | 6217 | 0 |
| prio | 0.95 | 1.000 | 137203 | 0 |
| prio | 1.00 | 0.963 | 1107812 | 0 |
| prio_edf | 0.90 | 1.000 | 4276 | 0 |
| prio_edf | 0.95 | 1.000 | 132179 | 0 |
| prio_edf | 1.00 | 0.962 | 1098596 | 0 |
| hinted | 0.90 | 1.000 | 1 | 0 |
| hinted | 0.95 | 1.000 | 1878 | 0 |
| hinted | 1.00 | 0.961 | 1089533 | 0 |
| edf | 0.90 | 1.000 | 5695 | 0 |
| edf | 0.95 | 1.000 | 152169 | 0 |
| edf | 1.00 | 0.962 | 1101709 | 0 |
| fifo+rx | 0.90 | 1.000 | 5687 | 0 |
| fifo+rx | 0.95 | 1.000 | 129366 | 0 |
| fifo+rx | 1.00 | 0.968 | 1018993 | 0 |
| prio+rx | 0.90 | 1.000 | 5374 | 0 |
| prio+rx | 0.95 | 1.000 | 132385 | 0 |
| prio+rx | 1.00 | 0.962 | 1101296 | 0 |
| prio_edf+rx | 0.90 | 1.000 | 5629 | 0 |
| prio_edf+rx | 0.95 | 1.000 | 132301 | 0 |
| prio_edf+rx | 1.00 | 0.962 | 1102923 | 0 |
| hinted+rx | 0.90 | 1.000 | 2 | 0 |
| hinted+rx | 0.95 | 1.000 | 8762 | 0 |
| hinted+rx | 1.00 | 0.962 | 1100772 | 0 |
| edf+rx | 0.90 | 1.000 | 4135 | 0 |
| edf+rx | 0.95 | 1.000 | 137241 | 0 |
| edf+rx | 1.00 | 0.962 | 1098951 | 0 |
| prio+cap | 0.90 | 1.000 | 5035 | 0 |
| prio+cap | 0.95 | 1.000 | 122734 | 0 |
| prio+cap | 1.00 | 0.960 | 1104244 | 0 |
| prio_edf+cap | 0.90 | 1.000 | 3453 | 0 |
| prio_edf+cap | 0.95 | 1.000 | 127318 | 0 |
| prio_edf+cap | 1.00 | 0.960 | 1108333 | 0 |
| hinted+cap | 0.90 | 1.000 | 2381 | 0 |
| hinted+cap | 0.95 | 1.000 | 69820 | 0 |
| hinted+cap | 1.00 | 0.961 | 1100311 | 0 |
| edf+cap | 0.90 | 1.000 | 4568 | 0 |
| edf+cap | 0.95 | 1.000 | 137567 | 0 |
| edf+cap | 1.00 | 0.958 | 1094659 | 0 |
| prio+promote | 0.90 | 1.000 | 6211 | 0 |
| prio+promote | 0.95 | 1.000 | 143346 | 0 |
| prio+promote | 1.00 | 0.956 | 1093100 | 0 |
| prio_edf+promote | 0.90 | 1.000 | 4653 | 0 |
| prio_edf+promote | 0.95 | 1.000 | 138262 | 0 |
| prio_edf+promote | 1.00 | 0.957 | 1105581 | 0 |
| hinted+promote | 0.90 | 1.000 | 1206 | 0 |
| hinted+promote | 0.95 | 1.000 | 66797 | 0 |
| hinted+promote | 1.00 | 0.957 | 1101548 | 0 |

## Node pairs

Pairs per repeat: r0: A, C; r1: C; r2: C.
**Repeats r0 ran on more than one pair**: their paired verdicts mix pairs (DESIGN.md 10).
