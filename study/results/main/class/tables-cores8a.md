# class, session main, variant cores8a

Class alone, three classes: short HIGH, long NORMAL, batch LOW (batch = long but for its class)

Kinds: short 5 us, weight 0.7, hint HIGH:-:-, SLO 100 us; long 50 us, weight 0.2, hint NORMAL:-:-, SLO 550 us; batch 50 us, weight 0.1, hint LOW:-:-, SLO 550 us.
Server cores: 8; connections: 256.

## T1: SLO-load

Per repeat (search, DESIGN.md 8.1); median; binding kind (the kind beyond its SLO at the lowest failing level). Verdicts by the paired rule (ratios this / other per repeat).

| config | median | per repeat | binding | vs fifo | vs rung below | vs plain |
|---|---|---|---|---|---|---|
| fifo | 0.80 | 0.80, 0.80, 0.79 | short |  |  |  |
| hinted | 0.89 | 0.89, 0.89, 0.90 | batch | higher fifo (1.113, 1.113, 1.139) | higher fifo (1.113, 1.113, 1.139) |  |

## T2: rho = 0.80

Medians of repeats: p99 and mean latency (us), served = answered / sent.

| config | short p99 | short mean | short served | long p99 | long mean | long served | batch p99 | batch mean | batch served |
|---|---|---|---|---|---|---|---|---|---|
| fifo | 104 | 23.3 | 100.00% | 151 | 68.3 | 100.00% | 152 | 68.3 | 100.00% |
| hinted | 64 | 20.8 | 100.00% | 142 | 68.0 | 100.00% | 191 | 70.5 | 100.00% |

## T2: rho = 0.90

Medians of repeats: p99 and mean latency (us), served = answered / sent.

| config | short p99 | short mean | short served | long p99 | long mean | long served | batch p99 | batch mean | batch served |
|---|---|---|---|---|---|---|---|---|---|
| fifo | 239 | 43.0 | 100.00% | 287 | 88.1 | 100.00% | 283 | 88.0 | 100.00% |
| hinted | 77 | 29.2 | 100.00% | 227 | 83.6 | 100.00% | 540 | 103.0 | 100.00% |

## Secondary: each kind's p99 per sweep level, paired rule

H = higher p99 (worse), L = lower, T = tie, I = inconclusive; * = noise-limited.

| comparison | kind | 0.50 | 0.55 | 0.60 | 0.65 | 0.70 | 0.75 | 0.80 | 0.85 | 0.90 | 0.95 | 1.00 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| hinted vs fifo fifo | short | I | L | I | L | L | L | L | L | L | L | - |
| hinted vs fifo fifo | long | T | T | T | T | T | T | L | L | L | L | - |
| hinted vs fifo fifo | batch | T | T | I | I | H | H | H | H | H | H | - |
| hinted vs rung below fifo | short | I | L | I | L | L | L | L | L | L | L | - |
| hinted vs rung below fifo | long | T | T | T | T | T | T | L | L | L | L | - |
| hinted vs rung below fifo | batch | T | T | I | I | H | H | H | H | H | H | - |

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

## F3: served fraction per class and the overflow list (class-cores8a, rho >= 0.9)

Median of repeats. rq_overflow / hinted_overflow: threads readied into the overflow list during the level (the 32-slot ring was full).

| config | rho | HIGH served | NORMAL served | LOW served | rq_overflow | hinted_overflow |
|---|---|---|---|---|---|---|
| fifo | 0.90 | 1.000 | 1.000 | 1.000 | 2023 | 1672 |
| fifo | 0.95 | 1.000 | 1.000 | 1.000 | 20336 | 16252 |
| fifo | 1.00 | 0.975 | 0.975 | 0.975 | 1608843 | 1282640 |
| hinted | 0.90 | 1.000 | 1.000 | 1.000 | 20 | 16 |
| hinted | 0.95 | 1.000 | 1.000 | 1.000 | 1392 | 1112 |
| hinted | 1.00 | 0.971 | 0.970 | 0.971 | 1741252 | 1388836 |

## Node pairs

Pairs per repeat: r0: B; r1: B; r2: B.
