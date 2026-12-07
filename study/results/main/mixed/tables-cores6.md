# mixed, session main, variant cores6

Every hint given; class and deadline disagree (bulk is due before loose)

Kinds: tight 5 us, weight 0.2, hint HIGH:100:5, SLO 100 us; loose 5 us, weight 0.5, hint HIGH:500:5, SLO 500 us; bulk 50 us, weight 0.2, hint NORMAL:300:50, SLO 300 us; batch 50 us, weight 0.1, hint LOW:550:50, SLO 550 us.
Server cores: 6; connections: 192.

## T1: SLO-load

Per repeat (search, DESIGN.md 8.1); median; binding kind (the kind beyond its SLO at the lowest failing level). Verdicts by the paired rule (ratios this / other per repeat).

| config | median | per repeat | binding | vs fifo | vs rung below | vs plain |
|---|---|---|---|---|---|---|
| fifo | 0.75 | 0.75, 0.75, 0.75 | tight |  |  |  |
| fifo+rx | 0.75 | 0.75, 0.75, 0.76 | tight | tie fifo (1.000, 1.000, 1.013) |  | tie fifo (1.000, 1.000, 1.013) |
| prio | 0.88 | 0.88, 0.88, 0.88 | batch | higher fifo (1.173, 1.173, 1.173) |  |  |
| prio+rx | 0.88 | 0.87, 0.88, 0.88 | batch | higher fifo (1.160, 1.173, 1.173) |  | tie prio (0.989, 1.000, 1.000) |
| prio_edf | 0.88 | 0.88, 0.88, 0.88 | batch | higher fifo (1.173, 1.173, 1.173) | tie prio (1.000, 1.000, 1.000) |  |
| prio_edf+rx | 0.87 | 0.87, 0.88, 0.87 | batch | higher fifo (1.160, 1.173, 1.160) |  | tie prio_edf (0.989, 1.000, 0.989) |
| hinted | 0.88 | 0.88, 0.88, 0.88 | batch | higher fifo (1.173, 1.173, 1.173) | tie prio_edf (1.000, 1.000, 1.000) |  |
| hinted+rx | 0.87 | 0.87, 0.87, 0.87 | batch | higher fifo (1.160, 1.160, 1.160) |  | tie hinted (0.989, 0.989, 0.989) |
| edf | 0.91 | 0.90, 0.91, 0.91 | tight | higher fifo (1.200, 1.213, 1.213) |  |  |
| edf+rx | 0.90 | 0.90, 0.90, 0.90 | bulk | higher fifo (1.200, 1.200, 1.200) |  | tie edf (1.000, 0.989, 0.989) |

## T4: A/A pairs (identical by construction)

| metric | pair | verdict | ratios |
|---|---|---|---|
| SLO-load | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.50 | prio_edf = hinted | tie | 1.028, 1.000, 0.972 |
| p99 tight @0.55 | prio_edf = hinted | tie | 0.976, 1.000, 1.024 |
| p99 tight @0.60 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.65 | prio_edf = hinted | tie | 1.000, 1.020, 1.000 |
| p99 tight @0.70 | prio_edf = hinted | tie | 1.000, 1.018, 1.000 |
| p99 tight @0.75 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.80 | prio_edf = hinted | tie | 1.015, 1.000, 0.985 |
| p99 tight @0.85 | prio_edf = hinted | tie | 0.986, 0.986, 1.014 |
| p99 tight @0.90 | prio_edf = hinted | tie | 1.000, 1.000, 0.987 |
| p99 tight @0.95 | prio_edf = hinted | tie | 1.011, 0.989, 1.035 |
| p99 loose @0.50 | prio_edf = hinted | tie | 1.027, 1.000, 1.000 |
| p99 loose @0.55 | prio_edf = hinted | tie | 1.000, 0.977, 1.000 |
| p99 loose @0.60 | prio_edf = hinted | tie | 0.980, 1.000, 0.980 |
| p99 loose @0.65 | prio_edf = hinted | tie | 1.000, 1.019, 1.019 |
| p99 loose @0.70 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.75 | prio_edf = hinted | tie | 1.015, 0.985, 1.000 |
| p99 loose @0.80 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.85 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.90 | prio_edf = hinted | tie | 1.000, 1.000, 0.988 |
| p99 loose @0.95 | prio_edf = hinted | tie | 1.021, 0.989, 1.032 |
| p99 bulk @0.50 | prio_edf = hinted | tie | 1.012, 1.012, 0.977 |
| p99 bulk @0.55 | prio_edf = hinted | tie | 0.989, 1.000, 1.011 |
| p99 bulk @0.60 | prio_edf = hinted | tie | 1.000, 1.000, 1.010 |
| p99 bulk @0.65 | prio_edf = hinted | tie | 1.000, 1.019, 1.009 |
| p99 bulk @0.70 | prio_edf = hinted | tie | 0.984, 1.000, 1.008 |
| p99 bulk @0.75 | prio_edf = hinted | tie | 1.029, 0.972, 1.022 |
| p99 bulk @0.80 | prio_edf = hinted | tie | 1.043, 1.012, 1.012 |
| p99 bulk @0.85 | prio_edf = hinted | tie | 0.956, 0.995, 1.030 |
| p99 bulk @0.90 | prio_edf = hinted | inconclusive | 0.975, 0.996, 0.949 |
| p99 bulk @0.95 | prio_edf = hinted | inconclusive | 1.063, 0.877, 1.098 |
| p99 batch @0.50 | prio_edf = hinted | tie | 1.011, 0.989, 0.989 |
| p99 batch @0.55 | prio_edf = hinted | tie | 1.010, 1.000, 1.021 |
| p99 batch @0.60 | prio_edf = hinted | tie | 1.010, 1.010, 1.010 |
| p99 batch @0.65 | prio_edf = hinted | tie | 1.008, 1.008, 1.025 |
| p99 batch @0.70 | prio_edf = hinted | tie | 1.043, 1.014, 1.028 |
| p99 batch @0.75 | prio_edf = hinted | tie | 1.011, 1.016, 0.989 |
| p99 batch @0.80 | prio_edf = hinted | tie | 1.046, 0.965, 0.972 |
| p99 batch @0.85 | prio_edf = hinted | inconclusive | 0.915, 0.953, 1.110 |
| p99 batch @0.90 | prio_edf = hinted | inconclusive | 0.863, 0.996, 0.891 |
| p99 batch @0.95 | prio_edf = hinted | inconclusive | 1.152, 0.804, 1.618 |
| SLO-load | prio_edf+rx = hinted+rx | tie | 1.000, 0.989, 1.000 |
| p99 tight @0.50 | prio_edf+rx = hinted+rx | tie | 0.972, 1.029, 1.000 |
| p99 tight @0.55 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.025 |
| p99 tight @0.60 | prio_edf+rx = hinted+rx | tie | 0.978, 1.022, 1.000 |
| p99 tight @0.65 | prio_edf+rx = hinted+rx | tie | 0.980, 1.000, 1.000 |
| p99 tight @0.70 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.75 | prio_edf+rx = hinted+rx | tie | 1.000, 1.017, 1.000 |
| p99 tight @0.80 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.85 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.90 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.95 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.50 | prio_edf+rx = hinted+rx | tie | 1.000, 1.028, 1.000 |
| p99 loose @0.55 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.60 | prio_edf+rx = hinted+rx | tie | 1.000, 1.021, 1.021 |
| p99 loose @0.65 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.70 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.75 | prio_edf+rx = hinted+rx | tie | 1.000, 1.016, 1.000 |
| p99 loose @0.80 | prio_edf+rx = hinted+rx | tie | 1.016, 0.985, 1.000 |
| p99 loose @0.85 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.90 | prio_edf+rx = hinted+rx | tie | 1.000, 1.014, 1.000 |
| p99 loose @0.95 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.013 |
| p99 bulk @0.50 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.023 |
| p99 bulk @0.55 | prio_edf+rx = hinted+rx | tie | 0.989, 1.011, 1.022 |
| p99 bulk @0.60 | prio_edf+rx = hinted+rx | tie | 1.000, 1.010, 0.990 |
| p99 bulk @0.65 | prio_edf+rx = hinted+rx | tie | 1.009, 0.982, 1.000 |
| p99 bulk @0.70 | prio_edf+rx = hinted+rx | tie | 1.008, 0.992, 0.992 |
| p99 bulk @0.75 | prio_edf+rx = hinted+rx | tie | 1.022, 1.029, 0.993 |
| p99 bulk @0.80 | prio_edf+rx = hinted+rx | tie | 0.994, 1.012, 1.006 |
| p99 bulk @0.85 | prio_edf+rx = hinted+rx | tie | 1.020, 0.995, 1.015 |
| p99 bulk @0.90 | prio_edf+rx = hinted+rx | tie | 0.981, 1.030, 0.982 |
| p99 bulk @0.95 | prio_edf+rx = hinted+rx | inconclusive | 1.010, 0.991, 1.053 |
| p99 batch @0.50 | prio_edf+rx = hinted+rx | tie | 0.989, 1.023, 1.011 |
| p99 batch @0.55 | prio_edf+rx = hinted+rx | tie | 0.990, 1.000, 1.000 |
| p99 batch @0.60 | prio_edf+rx = hinted+rx | tie | 1.019, 1.000, 0.991 |
| p99 batch @0.65 | prio_edf+rx = hinted+rx | tie | 0.992, 0.967, 1.017 |
| p99 batch @0.70 | prio_edf+rx = hinted+rx | tie | 1.027, 0.993, 0.967 |
| p99 batch @0.75 | prio_edf+rx = hinted+rx | tie | 1.005, 1.000, 0.955 |
| p99 batch @0.80 | prio_edf+rx = hinted+rx | tie | 0.970, 1.023, 0.981 |
| p99 batch @0.85 | prio_edf+rx = hinted+rx | tie | 0.995, 0.995, 1.025 |
| p99 batch @0.90 | prio_edf+rx = hinted+rx | tie | 0.956, 1.034, 0.987 |
| p99 batch @0.95 | prio_edf+rx = hinted+rx | inconclusive | 1.022, 0.960, 1.198 |

A/A noise range on SLO-load: none (no pair called different). On p99: none.

## T2: rho = 0.80

Medians of repeats: p99 and mean latency (us), served = answered / sent.

| config | tight p99 | tight mean | tight served | loose p99 | loose mean | loose served | bulk p99 | bulk mean | bulk served | batch p99 | batch mean | batch served |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fifo | 129 | 26.8 | 100.00% | 130 | 26.9 | 100.00% | 178 | 71.9 | 100.00% | 179 | 72.1 | 100.00% |
| prio | 68 | 22.9 | 100.00% | 68 | 22.8 | 100.00% | 164 | 71.4 | 100.00% | 249 | 75.8 | 100.00% |
| prio_edf | 67 | 22.1 | 100.00% | 71 | 23.2 | 100.00% | 163 | 71.1 | 100.00% | 248 | 75.6 | 100.00% |
| hinted | 67 | 22.1 | 100.00% | 71 | 23.1 | 100.00% | 167 | 71.4 | 100.00% | 247 | 75.6 | 100.00% |
| edf | 65 | 22.1 | 100.00% | 183 | 29.4 | 100.00% | 156 | 70.3 | 100.00% | 238 | 75.7 | 100.00% |
| fifo+rx | 134 | 27.2 | 100.00% | 132 | 27.2 | 100.00% | 181 | 72.3 | 100.00% | 181 | 72.2 | 100.00% |
| prio+rx | 62 | 22.1 | 100.00% | 62 | 22.1 | 100.00% | 164 | 71.3 | 100.00% | 253 | 76.2 | 100.00% |
| prio_edf+rx | 61 | 21.3 | 100.00% | 64 | 22.6 | 100.00% | 165 | 71.6 | 100.00% | 262 | 77.2 | 100.00% |
| hinted+rx | 61 | 21.3 | 100.00% | 64 | 22.6 | 100.00% | 167 | 71.5 | 100.00% | 260 | 76.5 | 100.00% |
| edf+rx | 62 | 21.5 | 100.00% | 179 | 29.1 | 100.00% | 151 | 69.6 | 100.00% | 239 | 76.1 | 100.00% |

## T2: rho = 0.90

Medians of repeats: p99 and mean latency (us), served = answered / sent.

| config | tight p99 | tight mean | tight served | loose p99 | loose mean | loose served | bulk p99 | bulk mean | bulk served | batch p99 | batch mean | batch served |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fifo | 288 | 52.9 | 100.00% | 289 | 53.2 | 100.00% | 334 | 98.1 | 100.00% | 335 | 97.9 | 100.00% |
| prio | 81 | 32.1 | 100.00% | 81 | 32.1 | 100.00% | 264 | 90.5 | 100.00% | 691 | 121.0 | 100.00% |
| prio_edf | 79 | 30.4 | 100.00% | 85 | 33.1 | 100.00% | 275 | 91.4 | 100.00% | 744 | 125.7 | 100.00% |
| hinted | 79 | 30.1 | 100.00% | 85 | 32.7 | 100.00% | 264 | 90.4 | 100.00% | 685 | 120.8 | 100.00% |
| edf | 86 | 30.9 | 100.00% | 431 | 67.1 | 100.00% | 288 | 89.8 | 100.00% | 513 | 118.5 | 100.00% |
| fifo+rx | 299 | 54.2 | 100.00% | 300 | 54.2 | 100.00% | 344 | 99.5 | 100.00% | 346 | 99.1 | 100.00% |
| prio+rx | 65 | 29.2 | 100.00% | 65 | 29.2 | 100.00% | 271 | 90.8 | 100.00% | 783 | 130.2 | 100.00% |
| prio_edf+rx | 64 | 27.3 | 100.00% | 70 | 30.2 | 100.00% | 270 | 91.4 | 100.00% | 772 | 131.1 | 100.00% |
| hinted+rx | 64 | 27.2 | 100.00% | 70 | 30.0 | 100.00% | 273 | 90.6 | 100.00% | 773 | 128.3 | 100.00% |
| edf+rx | 66 | 28.6 | 100.00% | 419 | 67.5 | 100.00% | 275 | 87.0 | 100.00% | 504 | 119.7 | 100.00% |

## Secondary: each kind's p99 per sweep level, paired rule

H = higher p99 (worse), L = lower, T = tie, I = inconclusive; * = noise-limited.

| comparison | kind | 0.50 | 0.55 | 0.60 | 0.65 | 0.70 | 0.75 | 0.80 | 0.85 | 0.90 | 0.95 | 1.00 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fifo+rx vs fifo fifo | tight | T | T | T | T | T | T | T | I | I | I | - |
| fifo+rx vs fifo fifo | loose | T | T | T | T | T | T | T | I | T | I | - |
| fifo+rx vs fifo fifo | bulk | T | T | T | T | T | I | T | I | I | I | - |
| fifo+rx vs fifo fifo | batch | T | T | T | T | T | T | T | I | T | I | - |
| fifo+rx vs plain fifo | tight | T | T | T | T | T | T | T | I | I | I | - |
| fifo+rx vs plain fifo | loose | T | T | T | T | T | T | T | I | T | I | - |
| fifo+rx vs plain fifo | bulk | T | T | T | T | T | I | T | I | I | I | - |
| fifo+rx vs plain fifo | batch | T | T | T | T | T | T | T | I | T | I | - |
| prio vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | L | - |
| prio vs fifo fifo | loose | L | L | L | L | L | L | L | L | L | L | - |
| prio vs fifo fifo | bulk | T | T | T | T | T | I | L | L | L | L | - |
| prio vs fifo fifo | batch | T | I | I | H | H | H | H | H | H | H | - |
| prio+rx vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | L | - |
| prio+rx vs fifo fifo | loose | L | L | L | L | L | L | L | L | L | L | - |
| prio+rx vs fifo fifo | bulk | T | T | T | T | T | I | L | L | L | L | - |
| prio+rx vs fifo fifo | batch | T | I | I | H | H | H | H | H | H | H | - |
| prio+rx vs plain prio | tight | T | T | T | I | I | T | L | L | L | L | - |
| prio+rx vs plain prio | loose | T | T | T | T | I | T | L | L | L | L | - |
| prio+rx vs plain prio | bulk | T | T | T | T | T | T | T | T | I | I | - |
| prio+rx vs plain prio | batch | T | T | T | T | T | H | I | H | I | I | - |
| prio_edf vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | L | - |
| prio_edf vs fifo fifo | loose | L | L | L | L | L | L | L | L | L | L | - |
| prio_edf vs fifo fifo | bulk | T | T | T | T | T | I | L | L | L | L | - |
| prio_edf vs fifo fifo | batch | T | T | I | H | H | H | H | H | H | H | - |
| prio_edf vs rung below prio | tight | T | T | T | I | T | T | T | T | T | T | - |
| prio_edf vs rung below prio | loose | T | T | T | T | T | T | T | I | I | H | - |
| prio_edf vs rung below prio | bulk | T | T | T | T | T | I | T | T | T | I | - |
| prio_edf vs rung below prio | batch | T | T | T | T | I | I | I | I | I | I | - |
| prio_edf+rx vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | L | - |
| prio_edf+rx vs fifo fifo | loose | L | L | L | L | L | L | L | L | L | L | - |
| prio_edf+rx vs fifo fifo | bulk | T | T | T | T | T | I | L | L | L | L | - |
| prio_edf+rx vs fifo fifo | batch | T | I | H | H | H | H | H | H | H | H | - |
| prio_edf+rx vs plain prio_edf | tight | I | T | T | T | T | I | L | L | L | L | - |
| prio_edf+rx vs plain prio_edf | loose | T | T | T | T | T | I | L | L | L | L | - |
| prio_edf+rx vs plain prio_edf | bulk | T | T | T | T | T | T | T | T | T | I | - |
| prio_edf+rx vs plain prio_edf | batch | T | T | T | T | I | I | I | I | I | H | - |
| hinted vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | L | - |
| hinted vs fifo fifo | loose | I | L | L | L | L | L | L | L | L | L | - |
| hinted vs fifo fifo | bulk | T | T | T | T | T | I | L | L | L | L | - |
| hinted vs fifo fifo | batch | I | I | I | H | H | H | H | H | H | H | - |
| hinted vs rung below prio_edf | tight | T | T | T | T | T | T | T | T | T | T | - |
| hinted vs rung below prio_edf | loose | T | T | T | T | T | T | T | T | T | T | - |
| hinted vs rung below prio_edf | bulk | T | T | T | T | T | T | T | T | I | I | - |
| hinted vs rung below prio_edf | batch | T | T | T | T | T | T | T | I | I | I | - |
| hinted+rx vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | L | - |
| hinted+rx vs fifo fifo | loose | L | L | L | L | L | L | L | L | L | L | - |
| hinted+rx vs fifo fifo | bulk | T | T | T | T | T | I | L | L | L | L | - |
| hinted+rx vs fifo fifo | batch | I | I | H | H | H | H | H | H | H | H | - |
| hinted+rx vs plain hinted | tight | I | T | T | T | I | I | L | L | L | L | - |
| hinted+rx vs plain hinted | loose | T | T | T | T | T | I | L | L | L | L | - |
| hinted+rx vs plain hinted | bulk | T | T | T | T | T | T | T | I | T | I | - |
| hinted+rx vs plain hinted | batch | T | T | T | T | T | T | I | I | H | I | - |
| edf vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | L | - |
| edf vs fifo fifo | loose | I | T | H | H | H | H | H | H | H | I | - |
| edf vs fifo fifo | bulk | T | T | T | T | I | L | L | L | L | L | - |
| edf vs fifo fifo | batch | I | I | H | H | H | H | H | H | H | H | - |
| edf+rx vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | L | - |
| edf+rx vs fifo fifo | loose | I | I | H | H | H | H | H | H | H | H | - |
| edf+rx vs fifo fifo | bulk | T | T | T | T | L | L | L | L | L | I | - |
| edf+rx vs fifo fifo | batch | I | H | H | H | H | H | H | H | H | H | - |
| edf+rx vs plain edf | tight | T | T | T | T | T | T | T | L | L | I | - |
| edf+rx vs plain edf | loose | T | T | T | T | T | H | T | T | T | I | - |
| edf+rx vs plain edf | bulk | T | T | T | T | T | T | T | T | I | I | - |
| edf+rx vs plain edf | batch | T | T | T | T | I | H | T | I | T | I | - |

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

## F3: served fraction per class and the overflow list (mixed-cores6, rho >= 0.9)

Median of repeats. rq_overflow / hinted_overflow: threads readied into the overflow list during the level (the 32-slot ring was full).

| config | rho | HIGH served | NORMAL served | LOW served | rq_overflow | hinted_overflow |
|---|---|---|---|---|---|---|
| fifo | 0.90 | 1.000 | 1.000 | 1.000 | 2260 | 2260 |
| fifo | 0.95 | 1.000 | 1.000 | 1.000 | 41887 | 41874 |
| fifo | 1.00 | 0.980 | 0.980 | 0.980 | 763671 | 762963 |
| prio | 0.90 | 1.000 | 1.000 | 1.000 | 264 | 264 |
| prio | 0.95 | 1.000 | 1.000 | 1.000 | 2798 | 2794 |
| prio | 1.00 | 0.976 | 0.977 | 0.977 | 690812 | 690043 |
| prio_edf | 0.90 | 1.000 | 1.000 | 1.000 | 55 | 55 |
| prio_edf | 0.95 | 1.000 | 1.000 | 1.000 | 2624 | 2622 |
| prio_edf | 1.00 | 0.976 | 0.977 | 0.976 | 664895 | 664081 |
| hinted | 0.90 | 1.000 | 1.000 | 1.000 | 307 | 306 |
| hinted | 0.95 | 1.000 | 1.000 | 1.000 | 4995 | 4994 |
| hinted | 1.00 | 0.977 | 0.977 | 0.977 | 717991 | 717361 |
| edf | 0.90 | 1.000 | 1.000 | 1.000 | 1497 | 1497 |
| edf | 0.95 | 1.000 | 1.000 | 1.000 | 44374 | 44365 |
| edf | 1.00 | 0.974 | 0.975 | 0.974 | 1052337 | 1051640 |
| fifo+rx | 0.90 | 1.000 | 1.000 | 1.000 | 2148 | 2147 |
| fifo+rx | 0.95 | 1.000 | 1.000 | 1.000 | 41177 | 41164 |
| fifo+rx | 1.00 | 0.979 | 0.979 | 0.979 | 781821 | 781098 |
| prio+rx | 0.90 | 1.000 | 1.000 | 1.000 | 372 | 372 |
| prio+rx | 0.95 | 1.000 | 1.000 | 1.000 | 2715 | 2714 |
| prio+rx | 1.00 | 0.974 | 0.974 | 0.973 | 708777 | 707957 |
| prio_edf+rx | 0.90 | 1.000 | 1.000 | 1.000 | 399 | 399 |
| prio_edf+rx | 0.95 | 1.000 | 1.000 | 1.000 | 5318 | 5316 |
| prio_edf+rx | 1.00 | 0.974 | 0.974 | 0.973 | 731307 | 730682 |
| hinted+rx | 0.90 | 1.000 | 1.000 | 1.000 | 194 | 194 |
| hinted+rx | 0.95 | 1.000 | 1.000 | 1.000 | 4312 | 4311 |
| hinted+rx | 1.00 | 0.977 | 0.977 | 0.976 | 697332 | 696552 |
| edf+rx | 0.90 | 1.000 | 1.000 | 1.000 | 2494 | 2492 |
| edf+rx | 0.95 | 1.000 | 1.000 | 1.000 | 48836 | 48829 |
| edf+rx | 1.00 | 0.974 | 0.974 | 0.974 | 1044850 | 1044119 |

## Node pairs

Pairs per repeat: r0: C; r1: C; r2: C.
