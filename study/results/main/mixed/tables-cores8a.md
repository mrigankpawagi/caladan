# mixed, session main, variant cores8a

Every hint given; class and deadline disagree (bulk is due before loose)

Kinds: tight 5 us, weight 0.2, hint HIGH:100:5, SLO 100 us; loose 5 us, weight 0.5, hint HIGH:500:5, SLO 500 us; bulk 50 us, weight 0.2, hint NORMAL:300:50, SLO 300 us; batch 50 us, weight 0.1, hint LOW:550:50, SLO 550 us.
Server cores: 8; connections: 256.

## T1: SLO-load

Per repeat (search, DESIGN.md 8.1); median; binding kind (the kind beyond its SLO at the lowest failing level). Verdicts by the paired rule (ratios this / other per repeat).

| config | median | per repeat | binding | vs fifo | vs rung below | vs plain |
|---|---|---|---|---|---|---|
| fifo | 0.79 | 0.78, 0.80, 0.79 | tight |  |  |  |
| hinted | 0.90 | 0.90, 0.89, 0.90 | batch | higher fifo (1.154, 1.113, 1.139) | higher fifo (1.154, 1.113, 1.139) |  |

## T2: rho = 0.80

Medians of repeats: p99 and mean latency (us), served = answered / sent.

| config | tight p99 | tight mean | tight served | loose p99 | loose mean | loose served | bulk p99 | bulk mean | bulk served | batch p99 | batch mean | batch served |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fifo | 104 | 23.6 | 100.00% | 104 | 23.5 | 100.00% | 153 | 68.6 | 100.00% | 152 | 68.5 | 100.00% |
| hinted | 63 | 20.4 | 100.00% | 67 | 21.3 | 100.00% | 144 | 68.3 | 100.00% | 201 | 70.9 | 100.00% |

## T2: rho = 0.90

Medians of repeats: p99 and mean latency (us), served = answered / sent.

| config | tight p99 | tight mean | tight served | loose p99 | loose mean | loose served | bulk p99 | bulk mean | bulk served | batch p99 | batch mean | batch served |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fifo | 238 | 43.7 | 100.00% | 239 | 43.6 | 100.00% | 285 | 88.7 | 100.00% | 287 | 88.8 | 100.00% |
| hinted | 76 | 28.3 | 100.00% | 81 | 30.5 | 100.00% | 230 | 84.8 | 100.00% | 559 | 106.4 | 100.00% |

## Secondary: each kind's p99 per sweep level, paired rule

H = higher p99 (worse), L = lower, T = tie, I = inconclusive; * = noise-limited.

| comparison | kind | 0.50 | 0.55 | 0.60 | 0.65 | 0.70 | 0.75 | 0.80 | 0.85 | 0.90 | 0.95 | 1.00 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| hinted vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | L | - |
| hinted vs fifo fifo | loose | T | L | L | L | L | L | L | L | L | L | - |
| hinted vs fifo fifo | bulk | T | T | T | T | T | I | I | L | L | L | - |
| hinted vs fifo fifo | batch | T | T | I | H | H | H | H | H | H | H | - |
| hinted vs rung below fifo | tight | L | L | L | L | L | L | L | L | L | L | - |
| hinted vs rung below fifo | loose | T | L | L | L | L | L | L | L | L | L | - |
| hinted vs rung below fifo | bulk | T | T | T | T | T | I | I | L | L | L | - |
| hinted vs rung below fifo | batch | T | T | I | H | H | H | H | H | H | H | - |

## Collapsed or failed levels (counted as failures)

| config | repeat | phase | rho | what |
|---|---|---|---|---|
| fifo | 0 | search | 1.00 | collapse |
| fifo | 0 | sweep | 1.00 | collapse |
| fifo | 1 | search | 1.00 | collapse |
| fifo | 1 | sweep | 1.00 | collapse |
| fifo | 2 | search | 1.00 | collapse |
| fifo | 2 | sweep | 1.00 | collapse |
| hinted | 0 | search | 1.00 | collapse |
| hinted | 0 | sweep | 1.00 | collapse |
| hinted | 1 | search | 1.00 | collapse |
| hinted | 1 | sweep | 1.00 | collapse |
| hinted | 2 | search | 1.00 | collapse |
| hinted | 2 | sweep | 1.00 | collapse |

## F3: served fraction per class and the overflow list (mixed-cores8a, rho >= 0.9)

Median of repeats. rq_overflow / hinted_overflow: threads readied into the overflow list during the level (the 32-slot ring was full).

| config | rho | HIGH served | NORMAL served | LOW served | rq_overflow | hinted_overflow |
|---|---|---|---|---|---|---|
| fifo | 0.90 | 1.000 | 1.000 | 1.000 | 1758 | 1754 |
| fifo | 0.95 | 1.000 | 1.000 | 1.000 | 23459 | 23451 |
| fifo | 1.00 | 0.976 | 0.976 | 0.977 | 1594553 | 1589282 |
| hinted | 0.90 | 1.000 | 1.000 | 1.000 | 176 | 175 |
| hinted | 0.95 | 1.000 | 1.000 | 1.000 | 941 | 941 |
| hinted | 1.00 | 0.970 | 0.970 | 0.969 | 1736104 | 1730928 |

## Node pairs

Pairs per repeat: r0: C; r1: C; r2: C.
