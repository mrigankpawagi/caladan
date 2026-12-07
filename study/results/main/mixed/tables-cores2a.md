# mixed, session main, variant cores2a

Every hint given; class and deadline disagree (bulk is due before loose)

Kinds: tight 5 us, weight 0.2, hint HIGH:100:5, SLO 100 us; loose 5 us, weight 0.5, hint HIGH:500:5, SLO 500 us; bulk 50 us, weight 0.2, hint NORMAL:300:50, SLO 300 us; batch 50 us, weight 0.1, hint LOW:550:50, SLO 550 us.
Server cores: 2; connections: 64.

## T1: SLO-load

Per repeat (search, DESIGN.md 8.1); median; binding kind (the kind beyond its SLO at the lowest failing level). Verdicts by the paired rule (ratios this / other per repeat).

| config | median | per repeat | binding | vs fifo | vs rung below | vs plain |
|---|---|---|---|---|---|---|
| fifo | 0.52 | 0.52, 0.51, 0.52 | tight |  |  |  |
| hinted | 0.75 | 0.75, 0.76, 0.75 | batch | higher fifo (1.442, 1.490, 1.442) | higher fifo (1.442, 1.490, 1.442) |  |

## T2: rho = 0.80

Medians of repeats: p99 and mean latency (us), served = answered / sent.

| config | tight p99 | tight mean | tight served | loose p99 | loose mean | loose served | bulk p99 | bulk mean | bulk served | batch p99 | batch mean | batch served |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fifo | 287 | 56.3 | 100.00% | 295 | 56.3 | 100.00% | 344 | 101.6 | 100.00% | 339 | 101.5 | 100.00% |
| hinted | 78 | 31.1 | 100.00% | 83 | 33.7 | 100.00% | 253 | 93.0 | 100.00% | 799 | 139.2 | 100.00% |

## T2: rho = 0.90

Medians of repeats: p99 and mean latency (us), served = answered / sent.

| config | tight p99 | tight mean | tight served | loose p99 | loose mean | loose served | bulk p99 | bulk mean | bulk served | batch p99 | batch mean | batch served |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fifo | 627 | 123.4 | 100.00% | 631 | 124.5 | 100.00% | 668 | 168.5 | 100.00% | 667 | 168.5 | 100.00% |
| hinted | 84 | 39.0 | 100.00% | 90 | 43.1 | 100.00% | 347 | 119.8 | 100.00% | 2286 | 349.9 | 100.00% |

## Secondary: each kind's p99 per sweep level, paired rule

H = higher p99 (worse), L = lower, T = tie, I = inconclusive; * = noise-limited.

| comparison | kind | 0.50 | 0.55 | 0.60 | 0.65 | 0.70 | 0.75 | 0.80 | 0.85 | 0.90 | 0.95 | 1.00 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| hinted vs fifo fifo | tight | L | L | L | L | L | L | L | L | L | I | - |
| hinted vs fifo fifo | loose | L | L | L | L | L | L | L | L | L | I | - |
| hinted vs fifo fifo | bulk | I | I | L | L | L | L | L | L | L | I | - |
| hinted vs fifo fifo | batch | H | H | H | H | H | H | H | H | H | I | - |
| hinted vs rung below fifo | tight | L | L | L | L | L | L | L | L | L | I | - |
| hinted vs rung below fifo | loose | L | L | L | L | L | L | L | L | L | I | - |
| hinted vs rung below fifo | bulk | I | I | L | L | L | L | L | L | L | I | - |
| hinted vs rung below fifo | batch | H | H | H | H | H | H | H | H | H | I | - |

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

## F3: served fraction per class and the overflow list (mixed-cores2a, rho >= 0.9)

Median of repeats. rq_overflow / hinted_overflow: threads readied into the overflow list during the level (the 32-slot ring was full).

| config | rho | HIGH served | NORMAL served | LOW served | rq_overflow | hinted_overflow |
|---|---|---|---|---|---|---|
| fifo | 0.90 | 1.000 | 1.000 | 1.000 | 5771 | 5760 |
| fifo | 0.95 | 1.000 | 1.000 | 1.000 | 92592 | 92505 |
| fifo | 1.00 | 0.978 | 0.979 | 0.979 | 397560 | 396239 |
| hinted | 0.90 | 1.000 | 1.000 | 1.000 | 4 | 4 |
| hinted | 0.95 | 1.000 | 1.000 | 1.000 | 11286 | 11266 |
| hinted | 1.00 | 0.975 | 0.975 | 0.975 | 420014 | 418647 |

## Node pairs

Pairs per repeat: r0: B; r1: B; r2: B.
