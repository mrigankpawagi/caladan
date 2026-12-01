# w1-overhead, session recheck: new code against old (RECHECK.md)

old = 699fc2828c; new = b2d70cdd50, e9fd62aa60. Ratios are new/old per repeat.

Knee: highest offered load at which every repeat has zero drops and p99 <= 70 us. Tie if new and old are within one 10 k step; different if two or more steps apart.

| config | new knee | old knee | new - old | verdict | v2 knee (descriptive) |
|---|---|---|---|---|---|
| fifo | 1.24M | 1.22M | +20 k (+1.6%) | different (new higher) | 1.25M |
| hinted | 1.18M | 1.18M | +0 k (+0.0%) | tie | 1.19M |
