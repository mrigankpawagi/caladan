# mixed, session main, variant cores8

Every hint given; class and deadline disagree (bulk is due before loose)

Kinds: tight 5 us, weight 0.2, hint HIGH:100:5, SLO 100 us; loose 5 us, weight 0.5, hint HIGH:500:5, SLO 500 us; bulk 50 us, weight 0.2, hint NORMAL:300:50, SLO 300 us; batch 50 us, weight 0.1, hint LOW:550:50, SLO 550 us.
Server cores: 8; connections: 256.

## T1: SLO-load

Per repeat (search, DESIGN.md 8.1); median; binding kind (the kind beyond its SLO at the lowest failing level). Verdicts by the paired rule (ratios this / other per repeat).

| config | median | per repeat | binding | vs fifo | vs rung below | vs plain |
|---|---|---|---|---|---|---|
| fifo | 0.79 | 0.79, 0.78, 0.79 | tight |  |  |  |
| fifo+rx | 0.79 | 0.80, 0.79, 0.79 | tight | tie fifo (1.013, 1.013, 1.000) |  | tie fifo (1.013, 1.013, 1.000) |
| prio | 0.90 | 0.90, 0.90, 0.90 | batch | higher fifo (1.139, 1.154, 1.139) |  |  |
| prio+rx | 0.89 | 0.89, 0.89, 0.89 | batch | higher fifo (1.127, 1.141, 1.127) |  | tie prio (0.989, 0.989, 0.989) |
| prio_edf | 0.90 | 0.90, 0.90, 0.89 | batch | higher fifo (1.139, 1.154, 1.127) | tie prio (1.000, 1.000, 0.989) |  |
| prio_edf+rx | 0.89 | 0.90, 0.89, 0.89 | batch | higher fifo (1.139, 1.141, 1.127) |  | tie prio_edf (1.000, 0.989, 1.000) |
| hinted | 0.90 | 0.90, 0.89, 0.90 | batch | higher fifo (1.139, 1.141, 1.139) | tie prio_edf (1.000, 0.989, 1.011) |  |
| hinted+rx | 0.89 | 0.89, 0.89, 0.89 | batch | higher fifo (1.127, 1.141, 1.127) |  | tie hinted (0.989, 1.000, 0.989) |
| edf | 0.92 | 0.92, 0.92, 0.92 | bulk | higher fifo (1.165, 1.179, 1.165) |  |  |
| edf+rx | 0.92 | 0.93, 0.92, 0.92 | tight | higher fifo (1.177, 1.179, 1.165) |  | tie edf (1.011, 1.000, 1.000) |

## T4: A/A pairs (identical by construction)

| metric | pair | verdict | ratios |
|---|---|---|---|
| SLO-load | prio_edf = hinted | tie | 1.000, 0.989, 1.011 |
| p99 tight @0.50 | prio_edf = hinted | tie | 1.037, 1.000, 1.037 |
| p99 tight @0.55 | prio_edf = hinted | tie | 0.970, 1.000, 1.000 |
| p99 tight @0.60 | prio_edf = hinted | tie | 1.000, 1.000, 0.974 |
| p99 tight @0.65 | prio_edf = hinted | tie | 1.023, 1.000, 1.023 |
| p99 tight @0.70 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.75 | prio_edf = hinted | tie | 1.000, 0.983, 1.018 |
| p99 tight @0.80 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.85 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.90 | prio_edf = hinted | tie | 1.000, 0.987, 1.013 |
| p99 tight @0.95 | prio_edf = hinted | tie | 1.000, 0.988, 1.000 |
| p99 loose @0.50 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.55 | prio_edf = hinted | tie | 1.000, 1.000, 1.029 |
| p99 loose @0.60 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.65 | prio_edf = hinted | tie | 1.000, 1.000, 1.022 |
| p99 loose @0.70 | prio_edf = hinted | tie | 1.000, 0.981, 1.000 |
| p99 loose @0.75 | prio_edf = hinted | tie | 1.000, 0.984, 1.000 |
| p99 loose @0.80 | prio_edf = hinted | tie | 1.015, 0.985, 1.000 |
| p99 loose @0.85 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.90 | prio_edf = hinted | tie | 1.012, 1.000, 1.012 |
| p99 loose @0.95 | prio_edf = hinted | tie | 0.989, 0.989, 1.011 |
| p99 bulk @0.50 | prio_edf = hinted | tie | 0.987, 1.000, 1.000 |
| p99 bulk @0.55 | prio_edf = hinted | tie | 0.988, 1.000, 1.000 |
| p99 bulk @0.60 | prio_edf = hinted | tie | 1.000, 1.011, 1.000 |
| p99 bulk @0.65 | prio_edf = hinted | tie | 1.031, 0.990, 1.020 |
| p99 bulk @0.70 | prio_edf = hinted | tie | 1.019, 0.991, 1.019 |
| p99 bulk @0.75 | prio_edf = hinted | tie | 1.000, 0.968, 1.025 |
| p99 bulk @0.80 | prio_edf = hinted | tie | 1.014, 0.973, 1.000 |
| p99 bulk @0.85 | prio_edf = hinted | tie | 0.983, 1.006, 1.000 |
| p99 bulk @0.90 | prio_edf = hinted | inconclusive | 1.013, 1.004, 1.081 |
| p99 bulk @0.95 | prio_edf = hinted | tie | 0.974, 0.985, 0.977 |
| p99 batch @0.50 | prio_edf = hinted | tie | 0.987, 0.987, 1.000 |
| p99 batch @0.55 | prio_edf = hinted | tie | 1.012, 1.012, 1.012 |
| p99 batch @0.60 | prio_edf = hinted | tie | 0.979, 1.011, 1.011 |
| p99 batch @0.65 | prio_edf = hinted | tie | 1.000, 0.990, 1.010 |
| p99 batch @0.70 | prio_edf = hinted | tie | 1.034, 0.967, 1.009 |
| p99 batch @0.75 | prio_edf = hinted | inconclusive | 0.986, 0.941, 1.042 |
| p99 batch @0.80 | prio_edf = hinted | tie | 1.025, 0.965, 0.971 |
| p99 batch @0.85 | prio_edf = hinted | tie | 0.959, 1.020, 1.034 |
| p99 batch @0.90 | prio_edf = hinted | inconclusive | 1.059, 1.008, 1.165 |
| p99 batch @0.95 | prio_edf = hinted | inconclusive | 0.845, 0.936, 0.963 |
| SLO-load | prio_edf+rx = hinted+rx | tie | 0.989, 1.000, 1.000 |
| p99 tight @0.50 | prio_edf+rx = hinted+rx | tie | 1.000, 1.037, 1.000 |
| p99 tight @0.55 | prio_edf+rx = hinted+rx | tie | 1.000, 1.031, 0.970 |
| p99 tight @0.60 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.65 | prio_edf+rx = hinted+rx | tie | 1.000, 1.023, 1.000 |
| p99 tight @0.70 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.75 | prio_edf+rx = hinted+rx | tie | 0.982, 1.000, 0.982 |
| p99 tight @0.80 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.85 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.90 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 0.984 |
| p99 tight @0.95 | prio_edf+rx = hinted+rx | tie | 1.000, 1.016, 1.000 |
| p99 loose @0.50 | prio_edf+rx = hinted+rx | tie | 1.036, 1.036, 1.036 |
| p99 loose @0.55 | prio_edf+rx = hinted+rx | tie | 0.971, 1.000, 1.000 |
| p99 loose @0.60 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.65 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.70 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.75 | prio_edf+rx = hinted+rx | tie | 0.983, 0.983, 0.983 |
| p99 loose @0.80 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.85 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.90 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.95 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 bulk @0.50 | prio_edf+rx = hinted+rx | tie | 1.013, 1.027, 1.013 |
| p99 bulk @0.55 | prio_edf+rx = hinted+rx | tie | 0.988, 1.012, 0.988 |
| p99 bulk @0.60 | prio_edf+rx = hinted+rx | tie | 1.011, 1.000, 1.000 |
| p99 bulk @0.65 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 bulk @0.70 | prio_edf+rx = hinted+rx | tie | 1.000, 1.009, 1.000 |
| p99 bulk @0.75 | prio_edf+rx = hinted+rx | tie | 0.984, 0.976, 1.000 |
| p99 bulk @0.80 | prio_edf+rx = hinted+rx | tie | 0.980, 1.007, 1.007 |
| p99 bulk @0.85 | prio_edf+rx = hinted+rx | tie | 1.011, 1.011, 0.983 |
| p99 bulk @0.90 | prio_edf+rx = hinted+rx | tie | 1.022, 1.000, 1.000 |
| p99 bulk @0.95 | prio_edf+rx = hinted+rx | tie | 0.968, 1.012, 0.968 |
| p99 batch @0.50 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.013 |
| p99 batch @0.55 | prio_edf+rx = hinted+rx | tie | 0.988, 1.012, 1.012 |
| p99 batch @0.60 | prio_edf+rx = hinted+rx | tie | 1.011, 0.989, 1.011 |
| p99 batch @0.65 | prio_edf+rx = hinted+rx | tie | 0.991, 0.990, 1.000 |
| p99 batch @0.70 | prio_edf+rx = hinted+rx | tie | 1.033, 0.968, 1.025 |
| p99 batch @0.75 | prio_edf+rx = hinted+rx | inconclusive | 0.968, 0.923, 1.007 |
| p99 batch @0.80 | prio_edf+rx = hinted+rx | tie | 0.955, 1.019, 1.049 |
| p99 batch @0.85 | prio_edf+rx = hinted+rx | tie | 1.039, 0.981, 0.994 |
| p99 batch @0.90 | prio_edf+rx = hinted+rx | tie | 1.010, 1.032, 1.031 |
| p99 batch @0.95 | prio_edf+rx = hinted+rx | inconclusive | 0.996, 0.974, 0.759 |

A/A noise range on SLO-load: none (no pair called different). On p99: none.

## T2: rho = 0.80

Medians of repeats: p99 and mean latency (us), served = answered / sent.

| config | tight p99 | tight mean | tight served | loose p99 | loose mean | loose served | bulk p99 | bulk mean | bulk served | batch p99 | batch mean | batch served |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fifo | 105 | 23.6 | 100.00% | 105 | 23.6 | 100.00% | 154 | 68.7 | 100.00% | 153 | 68.7 | 100.00% |
| prio | 64 | 21.0 | 100.00% | 64 | 21.0 | 100.00% | 143 | 68.3 | 100.00% | 191 | 70.8 | 100.00% |
| prio_edf | 63 | 20.5 | 100.00% | 67 | 21.3 | 100.00% | 147 | 68.4 | 100.00% | 199 | 71.0 | 100.00% |
| hinted | 63 | 20.5 | 100.00% | 67 | 21.3 | 100.00% | 147 | 68.4 | 100.00% | 200 | 71.1 | 100.00% |
| edf | 62 | 20.6 | 100.00% | 138 | 25.1 | 100.00% | 139 | 67.5 | 100.00% | 195 | 71.1 | 100.00% |
| fifo+rx | 104 | 23.6 | 100.00% | 105 | 23.7 | 100.00% | 153 | 68.7 | 100.00% | 152 | 68.7 | 100.00% |
| prio+rx | 60 | 20.6 | 100.00% | 60 | 20.6 | 100.00% | 146 | 68.5 | 100.00% | 213 | 71.8 | 100.00% |
| prio_edf+rx | 59 | 20.0 | 100.00% | 62 | 20.9 | 100.00% | 146 | 68.6 | 100.00% | 210 | 71.8 | 100.00% |
| hinted+rx | 59 | 20.0 | 100.00% | 62 | 20.9 | 100.00% | 146 | 68.6 | 100.00% | 214 | 71.8 | 100.00% |
| edf+rx | 60 | 20.2 | 100.00% | 141 | 25.2 | 100.00% | 136 | 67.3 | 100.00% | 201 | 71.7 | 100.00% |

## T2: rho = 0.90

Medians of repeats: p99 and mean latency (us), served = answered / sent.

| config | tight p99 | tight mean | tight served | loose p99 | loose mean | loose served | bulk p99 | bulk mean | bulk served | batch p99 | batch mean | batch served |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fifo | 241 | 43.6 | 100.00% | 243 | 43.7 | 100.00% | 289 | 88.8 | 100.00% | 290 | 88.8 | 100.00% |
| prio | 77 | 29.7 | 100.00% | 77 | 29.7 | 100.00% | 231 | 84.5 | 100.00% | 547 | 104.7 | 100.00% |
| prio_edf | 76 | 28.1 | 100.00% | 81 | 30.3 | 100.00% | 227 | 84.1 | 100.00% | 511 | 103.2 | 100.00% |
| hinted | 76 | 28.3 | 100.00% | 82 | 30.5 | 100.00% | 233 | 84.7 | 100.00% | 577 | 106.7 | 100.00% |
| edf | 74 | 28.2 | 100.00% | 343 | 51.9 | 100.00% | 224 | 82.1 | 100.00% | 425 | 100.8 | 100.00% |
| fifo+rx | 242 | 44.4 | 100.00% | 244 | 44.5 | 100.00% | 288 | 89.4 | 100.00% | 286 | 89.3 | 100.00% |
| prio+rx | 64 | 27.3 | 100.00% | 64 | 27.4 | 100.00% | 232 | 83.8 | 100.00% | 576 | 107.5 | 100.00% |
| prio_edf+rx | 64 | 25.9 | 100.00% | 69 | 28.2 | 100.00% | 232 | 84.3 | 100.00% | 600 | 109.8 | 100.00% |
| hinted+rx | 64 | 25.9 | 100.00% | 69 | 28.1 | 100.00% | 232 | 84.2 | 100.00% | 619 | 110.3 | 100.00% |
| edf+rx | 64 | 26.8 | 100.00% | 354 | 54.4 | 100.00% | 227 | 81.2 | 100.00% | 442 | 104.6 | 100.00% |

## Secondary: each kind's p99 per sweep level, paired rule

H = higher p99 (worse), L = lower, T = tie, I = inconclusive; * = noise-limited.

| comparison | kind | 0.50 | 0.55 | 0.60 | 0.65 | 0.70 | 0.75 | 0.80 | 0.85 | 0.90 | 0.95 | 1.00 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fifo+rx vs fifo fifo | tight | T | T | T | T | T | T | T | I | I | I | - |
| fifo+rx vs fifo fifo | loose | T | T | T | T | T | T | T | I | T | I | - |
| fifo+rx vs fifo fifo | bulk | T | T | T | T | T | T | T | I | T | I | - |
| fifo+rx vs fifo fifo | batch | T | T | T | T | T | T | T | I | T | I | - |
| fifo+rx vs plain fifo | tight | T | T | T | T | T | T | T | I | I | I | - |
| fifo+rx vs plain fifo | loose | T | T | T | T | T | T | T | I | T | I | - |
| fifo+rx vs plain fifo | bulk | T | T | T | T | T | T | T | I | T | I | - |
| fifo+rx vs plain fifo | batch | T | T | T | T | T | T | T | I | T | I | - |
| prio vs fifo fifo | tight | I | L | L | L | L | L | L | L | L | L | - |
| prio vs fifo fifo | loose | I | L | L | L | L | L | L | L | L | L | - |
| prio vs fifo fifo | bulk | T | T | T | T | T | I | I | L | L | L | - |
| prio vs fifo fifo | batch | T | T | I | I | H | H | H | H | H | H | - |
| prio+rx vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | L | - |
| prio+rx vs fifo fifo | loose | L | L | L | L | L | L | L | L | L | L | - |
| prio+rx vs fifo fifo | bulk | T | T | T | T | T | I | I | L | L | L | - |
| prio+rx vs fifo fifo | batch | T | T | I | I | H | H | H | H | H | H | - |
| prio+rx vs plain prio | tight | T | T | T | T | T | I | L | L | L | L | - |
| prio+rx vs plain prio | loose | T | T | T | T | T | I | L | L | L | L | - |
| prio+rx vs plain prio | bulk | T | T | T | T | T | T | T | T | T | I | - |
| prio+rx vs plain prio | batch | T | T | T | T | I | I | H | I | I | I | - |
| prio_edf vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | L | - |
| prio_edf vs fifo fifo | loose | I | L | L | L | L | L | L | L | L | L | - |
| prio_edf vs fifo fifo | bulk | T | T | T | T | T | I | I | L | L | L | - |
| prio_edf vs fifo fifo | batch | T | T | I | I | H | H | H | H | H | H | - |
| prio_edf vs rung below prio | tight | T | T | T | T | T | T | T | T | T | T | - |
| prio_edf vs rung below prio | loose | T | T | T | T | T | T | T | H | H | H | - |
| prio_edf vs rung below prio | bulk | T | T | T | T | T | T | T | T | T | I | - |
| prio_edf vs rung below prio | batch | T | T | T | T | T | I | I | I | I | I | - |
| prio_edf+rx vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | L | - |
| prio_edf+rx vs fifo fifo | loose | L | I | L | L | L | L | L | L | L | L | - |
| prio_edf+rx vs fifo fifo | bulk | T | T | T | T | T | I | I | L | L | L | - |
| prio_edf+rx vs fifo fifo | batch | T | T | I | H | H | H | H | H | H | H | - |
| prio_edf+rx vs plain prio_edf | tight | T | T | T | T | T | I | L | L | L | L | - |
| prio_edf+rx vs plain prio_edf | loose | T | T | T | T | T | T | L | L | L | L | - |
| prio_edf+rx vs plain prio_edf | bulk | T | T | T | T | T | T | T | T | T | T | - |
| prio_edf+rx vs plain prio_edf | batch | T | T | T | T | T | T | I | I | H | I | - |
| hinted vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | L | - |
| hinted vs fifo fifo | loose | I | L | L | L | L | L | L | L | L | L | - |
| hinted vs fifo fifo | bulk | T | T | T | T | T | I | I | L | L | L | - |
| hinted vs fifo fifo | batch | T | T | T | I | H | H | H | H | H | H | - |
| hinted vs rung below prio_edf | tight | T | T | T | T | T | T | T | T | T | T | - |
| hinted vs rung below prio_edf | loose | T | T | T | T | T | T | T | T | T | T | - |
| hinted vs rung below prio_edf | bulk | T | T | T | T | T | T | T | T | I | T | - |
| hinted vs rung below prio_edf | batch | T | T | T | T | T | I | T | T | I | I | - |
| hinted+rx vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | L | - |
| hinted+rx vs fifo fifo | loose | T | L | L | L | L | L | L | L | L | L | - |
| hinted+rx vs fifo fifo | bulk | T | T | T | T | T | I | I | L | L | L | - |
| hinted+rx vs fifo fifo | batch | T | T | I | H | H | H | H | H | H | H | - |
| hinted+rx vs plain hinted | tight | T | T | T | T | T | I | L | L | L | L | - |
| hinted+rx vs plain hinted | loose | T | T | T | T | T | I | L | L | L | L | - |
| hinted+rx vs plain hinted | bulk | T | T | T | T | T | T | T | T | T | T | - |
| hinted+rx vs plain hinted | batch | T | T | T | T | T | T | I | I | I | I | - |
| edf vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | L | - |
| edf vs fifo fifo | loose | T | I | T | I | H | H | H | H | H | H | - |
| edf vs fifo fifo | bulk | T | T | T | T | T | L | L | L | L | I | - |
| edf vs fifo fifo | batch | T | T | I | I | H | H | H | H | H | H | - |
| edf+rx vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | L | - |
| edf+rx vs fifo fifo | loose | T | T | I | H | H | H | H | H | H | H | - |
| edf+rx vs fifo fifo | bulk | T | T | T | T | T | L | L | L | L | I | - |
| edf+rx vs fifo fifo | batch | I | T | H | H | H | H | H | H | H | H | - |
| edf+rx vs plain edf | tight | T | T | T | T | T | T | T | I | L | H | - |
| edf+rx vs plain edf | loose | T | T | T | T | I | I | I | I | I | H | - |
| edf+rx vs plain edf | bulk | T | T | T | T | T | T | T | T | I | H | - |
| edf+rx vs plain edf | batch | T | T | T | I | T | T | I | I | I | H | - |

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

## F3: served fraction per class and the overflow list (mixed-cores8, rho >= 0.9)

Median of repeats. rq_overflow / hinted_overflow: threads readied into the overflow list during the level (the 32-slot ring was full).

| config | rho | HIGH served | NORMAL served | LOW served | rq_overflow | hinted_overflow |
|---|---|---|---|---|---|---|
| fifo | 0.90 | 1.000 | 1.000 | 1.000 | 2041 | 2039 |
| fifo | 0.95 | 1.000 | 1.000 | 1.000 | 19253 | 19245 |
| fifo | 1.00 | 0.979 | 0.979 | 0.978 | 1645824 | 1640891 |
| prio | 0.90 | 1.000 | 1.000 | 1.000 | 47 | 47 |
| prio | 0.95 | 1.000 | 1.000 | 1.000 | 2228 | 2224 |
| prio | 1.00 | 0.971 | 0.971 | 0.972 | 1716511 | 1710970 |
| prio_edf | 0.90 | 1.000 | 1.000 | 1.000 | 3 | 3 |
| prio_edf | 0.95 | 1.000 | 1.000 | 1.000 | 1269 | 1268 |
| prio_edf | 1.00 | 0.968 | 0.967 | 0.968 | 1739061 | 1733908 |
| hinted | 0.90 | 1.000 | 1.000 | 1.000 | 10 | 10 |
| hinted | 0.95 | 1.000 | 1.000 | 1.000 | 536 | 536 |
| hinted | 1.00 | 0.970 | 0.970 | 0.970 | 1725938 | 1720709 |
| edf | 0.90 | 1.000 | 1.000 | 1.000 | 1850 | 1849 |
| edf | 0.95 | 1.000 | 1.000 | 1.000 | 24271 | 24267 |
| edf | 1.00 | 0.970 | 0.970 | 0.971 | 0 | 0 |
| fifo+rx | 0.90 | 1.000 | 1.000 | 1.000 | 2256 | 2256 |
| fifo+rx | 0.95 | 1.000 | 1.000 | 1.000 | 31016 | 31010 |
| fifo+rx | 1.00 | 0.977 | 0.977 | 0.978 | 1661777 | 1657024 |
| prio+rx | 0.90 | 1.000 | 1.000 | 1.000 | 35 | 35 |
| prio+rx | 0.95 | 1.000 | 1.000 | 1.000 | 956 | 955 |
| prio+rx | 1.00 | 0.973 | 0.973 | 0.972 | 1737963 | 1732870 |
| prio_edf+rx | 0.90 | 1.000 | 1.000 | 1.000 | 6 | 6 |
| prio_edf+rx | 0.95 | 1.000 | 1.000 | 1.000 | 1186 | 1186 |
| prio_edf+rx | 1.00 | 0.967 | 0.967 | 0.967 | 1750012 | 1744956 |
| hinted+rx | 0.90 | 1.000 | 1.000 | 1.000 | 112 | 112 |
| hinted+rx | 0.95 | 1.000 | 1.000 | 1.000 | 338 | 338 |
| hinted+rx | 1.00 | 0.973 | 0.972 | 0.972 | 1764051 | 1759027 |
| edf+rx | 0.90 | 1.000 | 1.000 | 1.000 | 319 | 319 |
| edf+rx | 0.95 | 1.000 | 1.000 | 1.000 | 36140 | 36133 |
| edf+rx | 1.00 | 0.971 | 0.971 | 0.971 | 1724813 | 1719777 |

## Node pairs

Pairs per repeat: r0: C; r1: C; r2: C.
