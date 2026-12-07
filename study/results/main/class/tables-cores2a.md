# class, session main, variant cores2a

Class alone, three classes: short HIGH, long NORMAL, batch LOW (batch = long but for its class)

Kinds: short 5 us, weight 0.7, hint HIGH:-:-, SLO 100 us; long 50 us, weight 0.2, hint NORMAL:-:-, SLO 550 us; batch 50 us, weight 0.1, hint LOW:-:-, SLO 550 us.
Server cores: 2; connections: 64.

## T1: SLO-load

Per repeat (search, DESIGN.md 8.1); median; binding kind (the kind beyond its SLO at the lowest failing level). Verdicts by the paired rule (ratios this / other per repeat).

| config | median | per repeat | binding | vs fifo | vs rung below | vs plain |
|---|---|---|---|---|---|---|
| fifo | 0.52 | 0.51, 0.52, 0.52 | short |  |  |  |
| hinted | 0.76 | 0.76, 0.75, 0.76 | batch | higher fifo (1.490, 1.442, 1.462) | higher fifo (1.490, 1.442, 1.462) |  |

## T2: rho = 0.80

Medians of repeats: p99 and mean latency (us), served = answered / sent.

| config | short p99 | short mean | short served | long p99 | long mean | long served | batch p99 | batch mean | batch served |
|---|---|---|---|---|---|---|---|---|---|
| fifo | 293 | 57.1 | 100.00% | 338 | 101.9 | 100.00% | 341 | 102.4 | 100.00% |
| hinted | 79 | 32.7 | 100.00% | 254 | 92.3 | 100.00% | 782 | 136.9 | 100.00% |

## T2: rho = 0.90

Medians of repeats: p99 and mean latency (us), served = answered / sent.

| config | short p99 | short mean | short served | long p99 | long mean | long served | batch p99 | batch mean | batch served |
|---|---|---|---|---|---|---|---|---|---|
| fifo | 631 | 123.4 | 100.00% | 677 | 168.7 | 100.00% | 662 | 168.2 | 100.00% |
| hinted | 85 | 41.3 | 100.00% | 339 | 118.8 | 100.00% | 2067 | 328.0 | 100.00% |

## Secondary: each kind's p99 per sweep level, paired rule

H = higher p99 (worse), L = lower, T = tie, I = inconclusive; * = noise-limited.

| comparison | kind | 0.50 | 0.55 | 0.60 | 0.65 | 0.70 | 0.75 | 0.80 | 0.85 | 0.90 | 0.95 | 1.00 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| hinted vs fifo fifo | short | L | L | L | L | L | L | L | L | L | I | - |
| hinted vs fifo fifo | long | I | I | L | L | L | L | L | L | L | I | - |
| hinted vs fifo fifo | batch | H | H | H | H | H | H | H | H | H | H | - |
| hinted vs rung below fifo | short | L | L | L | L | L | L | L | L | L | I | - |
| hinted vs rung below fifo | long | I | I | L | L | L | L | L | L | L | I | - |
| hinted vs rung below fifo | batch | H | H | H | H | H | H | H | H | H | H | - |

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

## F3: served fraction per class and the overflow list (class-cores2a, rho >= 0.9)

Median of repeats. rq_overflow / hinted_overflow: threads readied into the overflow list during the level (the 32-slot ring was full).

| config | rho | HIGH served | NORMAL served | LOW served | rq_overflow | hinted_overflow |
|---|---|---|---|---|---|---|
| fifo | 0.90 | 1.000 | 1.000 | 1.000 | 4530 | 3621 |
| fifo | 0.95 | 1.000 | 1.000 | 1.000 | 74240 | 59310 |
| fifo | 1.00 | 0.980 | 0.980 | 0.980 | 397271 | 316272 |
| hinted | 0.90 | 1.000 | 1.000 | 1.000 | 92 | 70 |
| hinted | 0.95 | 1.000 | 1.000 | 1.000 | 9908 | 7945 |
| hinted | 1.00 | 0.979 | 0.979 | 0.978 | 427922 | 341379 |

## Node pairs

Pairs per repeat: r0: B; r1: B; r2: B.
