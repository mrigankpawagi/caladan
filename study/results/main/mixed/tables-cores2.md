# mixed, session main, variant cores2

Every hint given; class and deadline disagree (bulk is due before loose)

Kinds: tight 5 us, weight 0.2, hint HIGH:100:5, SLO 100 us; loose 5 us, weight 0.5, hint HIGH:500:5, SLO 500 us; bulk 50 us, weight 0.2, hint NORMAL:300:50, SLO 300 us; batch 50 us, weight 0.1, hint LOW:550:50, SLO 550 us.
Server cores: 2; connections: 64.

## T1: SLO-load

Per repeat (search, DESIGN.md 8.1); median; binding kind (the kind beyond its SLO at the lowest failing level). Verdicts by the paired rule (ratios this / other per repeat).

| config | median | per repeat | binding | vs fifo | vs rung below | vs plain |
|---|---|---|---|---|---|---|
| fifo | 0.51 | 0.51, 0.51, 0.50 | tight |  |  |  |
| fifo+rx | 0.51 | 0.51, 0.52, 0.51 | tight | tie fifo (1.000, 1.020, 1.020) |  | tie fifo (1.000, 1.020, 1.020) |
| prio | 0.75 | 0.76, 0.75, 0.75 | batch | higher fifo (1.490, 1.471, 1.500) |  |  |
| prio+rx | 0.76 | 0.75, 0.76, 0.76 | batch | higher fifo (1.471, 1.490, 1.520) |  | tie prio (0.987, 1.013, 1.013) |
| prio_edf | 0.75 | 0.76, 0.75, 0.74 | batch | higher fifo (1.490, 1.471, 1.480) | tie prio (1.000, 1.000, 0.987) |  |
| prio_edf+rx | 0.73 | 0.73, 0.75, 0.73 | batch | higher fifo (1.431, 1.471, 1.460) |  | tie prio_edf (0.961, 1.000, 0.986) |
| hinted | 0.75 | 0.74, 0.76, 0.75 | batch | higher fifo (1.451, 1.490, 1.500) | tie prio_edf (0.974, 1.013, 1.014) |  |
| hinted+rx | 0.74 | 0.74, 0.73, 0.74 | batch | higher fifo (1.451, 1.431, 1.480) |  | tie hinted (1.000, 0.961, 0.987) |
| edf | 0.83 | 0.83, 0.81, 0.83 | bulk | higher fifo (1.627, 1.588, 1.660) |  |  |
| edf+rx | 0.81 | 0.82, 0.81, 0.81 | bulk | higher fifo (1.608, 1.588, 1.620) |  | tie edf (0.988, 1.000, 0.976) |

## T4: A/A pairs (identical by construction)

| metric | pair | verdict | ratios |
|---|---|---|---|
| SLO-load | prio_edf = hinted | tie | 0.974, 1.013, 1.014 |
| p99 tight @0.50 | prio_edf = hinted | tie | 1.016, 1.000, 0.984 |
| p99 tight @0.55 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.60 | prio_edf = hinted | tie | 1.000, 1.000, 1.015 |
| p99 tight @0.65 | prio_edf = hinted | tie | 1.000, 0.986, 1.000 |
| p99 tight @0.70 | prio_edf = hinted | tie | 1.000, 1.000, 1.014 |
| p99 tight @0.75 | prio_edf = hinted | tie | 1.014, 1.000, 0.987 |
| p99 tight @0.80 | prio_edf = hinted | tie | 1.013, 1.013, 0.987 |
| p99 tight @0.85 | prio_edf = hinted | tie | 1.000, 1.000, 1.012 |
| p99 tight @0.90 | prio_edf = hinted | tie | 0.988, 1.000, 1.000 |
| p99 tight @0.95 | prio_edf = hinted | inconclusive | 1.080, 2.975, 0.805 |
| p99 loose @0.50 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.55 | prio_edf = hinted | tie | 1.000, 1.000, 1.015 |
| p99 loose @0.60 | prio_edf = hinted | tie | 1.014, 1.014, 1.014 |
| p99 loose @0.65 | prio_edf = hinted | tie | 1.000, 1.000, 0.986 |
| p99 loose @0.70 | prio_edf = hinted | tie | 1.000, 1.013, 1.013 |
| p99 loose @0.75 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.80 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.85 | prio_edf = hinted | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.90 | prio_edf = hinted | tie | 1.000, 1.011, 1.000 |
| p99 loose @0.95 | prio_edf = hinted | inconclusive | 1.063, 3.029, 0.726 |
| p99 bulk @0.50 | prio_edf = hinted | tie | 1.000, 0.985, 1.015 |
| p99 bulk @0.55 | prio_edf = hinted | tie | 1.014, 1.007, 1.007 |
| p99 bulk @0.60 | prio_edf = hinted | tie | 1.025, 0.982, 0.994 |
| p99 bulk @0.65 | prio_edf = hinted | tie | 0.983, 1.022, 0.977 |
| p99 bulk @0.70 | prio_edf = hinted | tie | 0.980, 1.026, 1.021 |
| p99 bulk @0.75 | prio_edf = hinted | tie | 0.982, 1.009, 0.991 |
| p99 bulk @0.80 | prio_edf = hinted | tie | 1.000, 1.016, 1.000 |
| p99 bulk @0.85 | prio_edf = hinted | tie | 1.007, 0.980, 1.049 |
| p99 bulk @0.90 | prio_edf = hinted | inconclusive | 0.945, 0.992, 0.973 |
| p99 bulk @0.95 | prio_edf = hinted | inconclusive | 1.079, 2.471, 0.848 |
| p99 batch @0.50 | prio_edf = hinted | tie | 1.034, 0.966, 0.994 |
| p99 batch @0.55 | prio_edf = hinted | tie | 1.015, 1.030, 0.969 |
| p99 batch @0.60 | prio_edf = hinted | inconclusive | 1.055, 0.956, 1.008 |
| p99 batch @0.65 | prio_edf = hinted | inconclusive | 0.975, 1.019, 0.944 |
| p99 batch @0.70 | prio_edf = hinted | inconclusive | 0.960, 1.051, 1.003 |
| p99 batch @0.75 | prio_edf = hinted | inconclusive | 1.045, 0.966, 0.934 |
| p99 batch @0.80 | prio_edf = hinted | inconclusive | 0.971, 1.071, 1.000 |
| p99 batch @0.85 | prio_edf = hinted | inconclusive | 0.934, 1.060, 1.101 |
| p99 batch @0.90 | prio_edf = hinted | inconclusive | 0.953, 1.142, 0.946 |
| p99 batch @0.95 | prio_edf = hinted | inconclusive | 1.186, 1.136, 0.976 |
| SLO-load | prio_edf+rx = hinted+rx | tie | 1.014, 0.973, 1.014 |
| p99 tight @0.50 | prio_edf+rx = hinted+rx | tie | 1.017, 1.017, 0.984 |
| p99 tight @0.55 | prio_edf+rx = hinted+rx | tie | 1.016, 1.000, 1.000 |
| p99 tight @0.60 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.65 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.70 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.75 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.80 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.85 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.90 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 tight @0.95 | prio_edf+rx = hinted+rx | inconclusive | 0.156, 10.672, 0.274 |
| p99 loose @0.50 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.55 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.60 | prio_edf+rx = hinted+rx | tie | 1.016, 1.000, 1.016 |
| p99 loose @0.65 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.70 | prio_edf+rx = hinted+rx | tie | 0.985, 1.000, 1.000 |
| p99 loose @0.75 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.80 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.85 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 1.000 |
| p99 loose @0.90 | prio_edf+rx = hinted+rx | tie | 1.000, 1.000, 0.986 |
| p99 loose @0.95 | prio_edf+rx = hinted+rx | inconclusive | 0.173, 8.630, 0.270 |
| p99 bulk @0.50 | prio_edf+rx = hinted+rx | tie | 0.971, 1.007, 0.993 |
| p99 bulk @0.55 | prio_edf+rx = hinted+rx | tie | 1.014, 1.021, 0.987 |
| p99 bulk @0.60 | prio_edf+rx = hinted+rx | tie | 1.031, 1.000, 1.000 |
| p99 bulk @0.65 | prio_edf+rx = hinted+rx | tie | 1.017, 1.017, 0.994 |
| p99 bulk @0.70 | prio_edf+rx = hinted+rx | tie | 1.005, 1.005, 1.031 |
| p99 bulk @0.75 | prio_edf+rx = hinted+rx | tie | 0.996, 0.991, 1.037 |
| p99 bulk @0.80 | prio_edf+rx = hinted+rx | tie | 1.036, 1.008, 1.008 |
| p99 bulk @0.85 | prio_edf+rx = hinted+rx | tie | 0.976, 1.000, 1.032 |
| p99 bulk @0.90 | prio_edf+rx = hinted+rx | tie | 1.009, 0.988, 1.018 |
| p99 bulk @0.95 | prio_edf+rx = hinted+rx | inconclusive | 0.773, 1.663, 0.471 |
| p99 batch @0.50 | prio_edf+rx = hinted+rx | tie | 0.963, 1.045, 1.017 |
| p99 batch @0.55 | prio_edf+rx = hinted+rx | tie | 1.029, 0.986, 0.977 |
| p99 batch @0.60 | prio_edf+rx = hinted+rx | tie | 1.007, 1.008, 0.970 |
| p99 batch @0.65 | prio_edf+rx = hinted+rx | inconclusive | 1.037, 1.128, 0.997 |
| p99 batch @0.70 | prio_edf+rx = hinted+rx | inconclusive | 0.941, 1.015, 0.974 |
| p99 batch @0.75 | prio_edf+rx = hinted+rx | inconclusive | 0.984, 0.982, 1.107 |
| p99 batch @0.80 | prio_edf+rx = hinted+rx | tie | 1.043, 1.024, 0.952 |
| p99 batch @0.85 | prio_edf+rx = hinted+rx | inconclusive | 1.005, 0.958, 1.087 |
| p99 batch @0.90 | prio_edf+rx = hinted+rx | inconclusive | 0.953, 0.882, 0.939 |
| p99 batch @0.95 | prio_edf+rx = hinted+rx | inconclusive | 0.874, 1.264, 0.895 |

A/A noise range on SLO-load: none (no pair called different). On p99: none.

## T2: rho = 0.80

Medians of repeats: p99 and mean latency (us), served = answered / sent.

| config | tight p99 | tight mean | tight served | loose p99 | loose mean | loose served | bulk p99 | bulk mean | bulk served | batch p99 | batch mean | batch served |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fifo | 292 | 56.8 | 100.00% | 291 | 57.0 | 100.00% | 335 | 101.9 | 100.00% | 337 | 101.9 | 100.00% |
| prio | 79 | 32.5 | 100.00% | 78 | 32.6 | 100.00% | 250 | 91.9 | 100.00% | 724 | 132.2 | 100.00% |
| prio_edf | 77 | 31.0 | 100.00% | 83 | 33.5 | 100.00% | 257 | 92.8 | 100.00% | 799 | 138.2 | 100.00% |
| hinted | 78 | 31.2 | 100.00% | 83 | 33.8 | 100.00% | 257 | 93.2 | 100.00% | 776 | 138.4 | 100.00% |
| edf | 79 | 30.7 | 100.00% | 403 | 71.2 | 100.00% | 257 | 89.3 | 100.00% | 494 | 121.9 | 100.00% |
| fifo+rx | 287 | 57.5 | 100.00% | 287 | 57.6 | 100.00% | 334 | 102.7 | 100.00% | 334 | 102.5 | 100.00% |
| prio+rx | 64 | 29.8 | 100.00% | 64 | 29.7 | 100.00% | 254 | 91.5 | 100.00% | 796 | 141.1 | 100.00% |
| prio_edf+rx | 64 | 27.9 | 100.00% | 70 | 30.5 | 100.00% | 249 | 91.5 | 100.00% | 771 | 140.9 | 100.00% |
| hinted+rx | 64 | 27.9 | 100.00% | 70 | 30.4 | 100.00% | 252 | 92.0 | 100.00% | 779 | 142.4 | 100.00% |
| edf+rx | 65 | 29.0 | 100.00% | 430 | 76.6 | 100.00% | 277 | 88.7 | 100.00% | 513 | 130.6 | 100.00% |

## T2: rho = 0.90

Medians of repeats: p99 and mean latency (us), served = answered / sent.

| config | tight p99 | tight mean | tight served | loose p99 | loose mean | loose served | bulk p99 | bulk mean | bulk served | batch p99 | batch mean | batch served |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fifo | 750 | 130.2 | 100.00% | 737 | 129.6 | 100.00% | 789 | 174.7 | 100.00% | 785 | 175.5 | 100.00% |
| prio | 85 | 41.4 | 100.00% | 85 | 41.5 | 100.00% | 353 | 119.0 | 100.00% | 2000 | 334.5 | 100.00% |
| prio_edf | 84 | 38.8 | 100.00% | 90 | 43.1 | 100.00% | 365 | 121.9 | 100.00% | 2493 | 365.3 | 100.00% |
| hinted | 84 | 38.5 | 100.00% | 90 | 42.7 | 100.00% | 355 | 119.8 | 100.00% | 2385 | 356.1 | 100.00% |
| edf | 395 | 52.6 | 100.00% | 798 | 175.3 | 100.00% | 635 | 142.9 | 100.00% | 879 | 236.6 | 100.00% |
| fifo+rx | 603 | 126.0 | 100.00% | 600 | 125.8 | 100.00% | 637 | 169.1 | 100.00% | 649 | 170.1 | 100.00% |
| prio+rx | 65 | 34.9 | 100.00% | 65 | 34.8 | 100.00% | 332 | 115.1 | 100.00% | 2215 | 342.9 | 100.00% |
| prio_edf+rx | 64 | 32.1 | 100.00% | 73 | 36.2 | 100.00% | 336 | 116.2 | 100.00% | 2177 | 363.3 | 100.00% |
| hinted+rx | 64 | 31.9 | 100.00% | 73 | 36.0 | 100.00% | 339 | 114.9 | 100.00% | 2036 | 334.6 | 100.00% |
| edf+rx | 397 | 48.8 | 100.00% | 797 | 184.8 | 100.00% | 641 | 143.2 | 100.00% | 875 | 249.8 | 100.00% |

## Secondary: each kind's p99 per sweep level, paired rule

H = higher p99 (worse), L = lower, T = tie, I = inconclusive; * = noise-limited.

| comparison | kind | 0.50 | 0.55 | 0.60 | 0.65 | 0.70 | 0.75 | 0.80 | 0.85 | 0.90 | 0.95 | 1.00 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fifo+rx vs fifo fifo | tight | T | T | T | T | T | T | I | T | L | I | - |
| fifo+rx vs fifo fifo | loose | T | T | T | T | T | T | I | T | L | I | - |
| fifo+rx vs fifo fifo | bulk | T | T | T | T | T | T | T | T | L | I | - |
| fifo+rx vs fifo fifo | batch | T | T | T | T | T | T | T | T | I | I | - |
| fifo+rx vs plain fifo | tight | T | T | T | T | T | T | I | T | L | I | - |
| fifo+rx vs plain fifo | loose | T | T | T | T | T | T | I | T | L | I | - |
| fifo+rx vs plain fifo | bulk | T | T | T | T | T | T | T | T | L | I | - |
| fifo+rx vs plain fifo | batch | T | T | T | T | T | T | T | T | I | I | - |
| prio vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | L | - |
| prio vs fifo fifo | loose | L | L | L | L | L | L | L | L | L | L | - |
| prio vs fifo fifo | bulk | I | T | L | L | L | L | L | L | L | L | - |
| prio vs fifo fifo | batch | H | H | H | H | H | H | H | H | H | H | - |
| prio+rx vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | L | - |
| prio+rx vs fifo fifo | loose | L | L | L | L | L | L | L | L | L | L | - |
| prio+rx vs fifo fifo | bulk | I | T | I | L | L | L | L | L | L | L | - |
| prio+rx vs fifo fifo | batch | H | H | H | H | H | H | H | H | H | H | - |
| prio+rx vs plain prio | tight | T | T | L | L | L | L | L | L | L | I | - |
| prio+rx vs plain prio | loose | T | T | L | L | L | L | L | L | L | I | - |
| prio+rx vs plain prio | bulk | T | T | T | T | T | I | T | I | I | I | - |
| prio+rx vs plain prio | batch | I | T | I | I | I | I | I | I | I | I | - |
| prio_edf vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | L | - |
| prio_edf vs fifo fifo | loose | L | L | L | L | L | L | L | L | L | L | - |
| prio_edf vs fifo fifo | bulk | I | T | I | L | L | L | L | L | L | L | - |
| prio_edf vs fifo fifo | batch | H | H | H | H | H | H | H | H | H | H | - |
| prio_edf vs rung below prio | tight | T | T | T | T | T | T | T | T | T | I | - |
| prio_edf vs rung below prio | loose | T | T | T | I | T | I | H | I | H | H | - |
| prio_edf vs rung below prio | bulk | T | T | T | T | T | T | I | I | I | I | - |
| prio_edf vs rung below prio | batch | T | I | I | I | I | I | I | I | I | I | - |
| prio_edf+rx vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | L | - |
| prio_edf+rx vs fifo fifo | loose | L | L | L | L | L | L | L | L | L | L | - |
| prio_edf+rx vs fifo fifo | bulk | T | I | L | L | L | L | L | L | L | L | - |
| prio_edf+rx vs fifo fifo | batch | H | H | H | H | H | H | H | H | H | H | - |
| prio_edf+rx vs plain prio_edf | tight | T | T | L | L | L | L | L | L | L | I | - |
| prio_edf+rx vs plain prio_edf | loose | T | I | L | L | L | L | L | L | L | I | - |
| prio_edf+rx vs plain prio_edf | bulk | T | T | T | T | T | T | T | T | L | I | - |
| prio_edf+rx vs plain prio_edf | batch | I | I | I | T | I | I | I | I | I | I | - |
| hinted vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | L | - |
| hinted vs fifo fifo | loose | L | L | L | L | L | L | L | L | L | L | - |
| hinted vs fifo fifo | bulk | I | T | L | L | L | L | L | L | L | L | - |
| hinted vs fifo fifo | batch | H | H | H | H | H | H | H | H | H | H | - |
| hinted vs rung below prio_edf | tight | T | T | T | T | T | T | T | T | T | I | - |
| hinted vs rung below prio_edf | loose | T | T | T | T | T | T | T | T | T | I | - |
| hinted vs rung below prio_edf | bulk | T | T | T | T | T | T | T | T | I | I | - |
| hinted vs rung below prio_edf | batch | T | T | I | I | I | I | I | I | I | I | - |
| hinted+rx vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | L | - |
| hinted+rx vs fifo fifo | loose | L | L | L | L | L | L | L | L | L | L | - |
| hinted+rx vs fifo fifo | bulk | I | T | L | L | L | L | L | L | L | L | - |
| hinted+rx vs fifo fifo | batch | H | H | H | H | H | H | H | H | H | H | - |
| hinted+rx vs plain hinted | tight | T | T | L | L | L | L | L | L | L | L | - |
| hinted+rx vs plain hinted | loose | T | L | L | L | L | L | L | L | L | L | - |
| hinted+rx vs plain hinted | bulk | T | T | T | T | T | T | T | I | I | I | - |
| hinted+rx vs plain hinted | batch | I | I | I | I | I | I | T | T | L | I | - |
| edf vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | I | - |
| edf vs fifo fifo | loose | H | H | H | H | H | H | H | H | I | I | - |
| edf vs fifo fifo | bulk | L | L | L | L | L | L | L | L | I | I | - |
| edf vs fifo fifo | batch | H | H | H | H | H | H | H | H | I | H | - |
| edf+rx vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | L | - |
| edf+rx vs fifo fifo | loose | H | H | H | H | H | H | H | H | H | I | - |
| edf+rx vs fifo fifo | bulk | L | L | L | L | L | L | L | L | L | I | - |
| edf+rx vs fifo fifo | batch | H | H | H | H | H | H | H | H | H | I | - |
| edf+rx vs plain edf | tight | T | T | T | T | L | L | L | T | I | I | - |
| edf+rx vs plain edf | loose | I | I | T | I | T | T | I | T | I | I | - |
| edf+rx vs plain edf | bulk | T | T | T | I | T | T | I | I | I | I | - |
| edf+rx vs plain edf | batch | I | I | I | I | T | I | T | T | I | I | - |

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

## F3: served fraction per class and the overflow list (mixed-cores2, rho >= 0.9)

Median of repeats. rq_overflow / hinted_overflow: threads readied into the overflow list during the level (the 32-slot ring was full).

| config | rho | HIGH served | NORMAL served | LOW served | rq_overflow | hinted_overflow |
|---|---|---|---|---|---|---|
| fifo | 0.90 | 1.000 | 1.000 | 1.000 | 7380 | 7372 |
| fifo | 0.95 | 1.000 | 1.000 | 1.000 | 82569 | 82492 |
| fifo | 1.00 | 0.981 | 0.982 | 0.981 | 402751 | 401449 |
| prio | 0.90 | 1.000 | 1.000 | 1.000 | 3 | 3 |
| prio | 0.95 | 1.000 | 1.000 | 1.000 | 6538 | 6534 |
| prio | 1.00 | 0.978 | 0.978 | 0.977 | 421760 | 420371 |
| prio_edf | 0.90 | 1.000 | 1.000 | 1.000 | 27 | 27 |
| prio_edf | 0.95 | 1.000 | 1.000 | 1.000 | 17711 | 17692 |
| prio_edf | 1.00 | 0.975 | 0.973 | 0.975 | 424765 | 423429 |
| hinted | 0.90 | 1.000 | 1.000 | 1.000 | 107 | 107 |
| hinted | 0.95 | 1.000 | 1.000 | 1.000 | 13530 | 13515 |
| hinted | 1.00 | 0.973 | 0.973 | 0.973 | 422464 | 421129 |
| edf | 0.90 | 1.000 | 1.000 | 1.000 | 7423 | 7419 |
| edf | 0.95 | 1.000 | 1.000 | 1.000 | 94000 | 93959 |
| edf | 1.00 | 0.975 | 0.972 | 0.976 | 6 | 6 |
| fifo+rx | 0.90 | 1.000 | 1.000 | 1.000 | 3732 | 3729 |
| fifo+rx | 0.95 | 1.000 | 1.000 | 1.000 | 110420 | 110313 |
| fifo+rx | 1.00 | 0.983 | 0.982 | 0.983 | 410131 | 408907 |
| prio+rx | 0.90 | 1.000 | 1.000 | 1.000 | 89 | 89 |
| prio+rx | 0.95 | 1.000 | 1.000 | 1.000 | 25627 | 25601 |
| prio+rx | 1.00 | 0.975 | 0.975 | 0.975 | 423987 | 422679 |
| prio_edf+rx | 0.90 | 1.000 | 1.000 | 1.000 | 39 | 39 |
| prio_edf+rx | 0.95 | 1.000 | 1.000 | 1.000 | 9584 | 9572 |
| prio_edf+rx | 1.00 | 0.972 | 0.972 | 0.971 | 420413 | 419098 |
| hinted+rx | 0.90 | 1.000 | 1.000 | 1.000 | 83 | 83 |
| hinted+rx | 0.95 | 1.000 | 1.000 | 1.000 | 12645 | 12624 |
| hinted+rx | 1.00 | 0.974 | 0.973 | 0.974 | 420148 | 418769 |
| edf+rx | 0.90 | 1.000 | 1.000 | 1.000 | 7421 | 7418 |
| edf+rx | 0.95 | 1.000 | 1.000 | 1.000 | 104732 | 104696 |
| edf+rx | 1.00 | 0.975 | 0.976 | 0.974 | 0 | 0 |

## Node pairs

Pairs per repeat: r0: B; r1: B; r2: B.
