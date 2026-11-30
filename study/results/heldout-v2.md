# Held-out test of the send->enqueue stage (heldout.py, session v2)

Mean send->enqueue (us) over every policy without +rx and every repeat.

## Form: in = a + b x residual R

Fit on W2b: in = -18.62 + 2.121 x

| held-out | rho | x | predicted in | measured in | error |
|---|---|---|---|---|---|
| w3-deadlines | 0.50 | 2.6 | -13.2 | 2.2 | -710% |
| w3-deadlines | 0.60 | 3.1 | -12.1 | 2.7 | -551% |
| w3-deadlines | 0.70 | 3.6 | -11.0 | 3.6 | -405% |
| w3-deadlines | 0.80 | 4.1 | -9.9 | 5.5 | -279% |
| w3-deadlines | 0.85 | 4.3 | -9.4 | 7.5 | -226% |
| w3-deadlines | 0.90 | 4.6 | -8.9 | 11.1 | -180% |
| w6-mixed-hints | 0.50 | 9.3 | 1.0 | 3.0 | -66% |
| w6-mixed-hints | 0.60 | 11.1 | 4.9 | 4.4 | +12% |
| w6-mixed-hints | 0.70 | 13.0 | 8.9 | 6.8 | +31% |
| w6-mixed-hints | 0.80 | 14.8 | 12.8 | 11.0 | +16% |
| w6-mixed-hints | 0.85 | 15.7 | 14.8 | 14.4 | +2% |
| w6-mixed-hints | 0.90 | 16.7 | 16.7 | 19.7 | -15% |
| w2a-hol-service | 0.50 | 9.3 | 1.0 | 3.0 | -66% |
| w2a-hol-service | 0.60 | 11.1 | 4.9 | 4.4 | +13% |
| w2a-hol-service | 0.70 | 13.0 | 8.9 | 6.8 | +31% |
| w2a-hol-service | 0.80 | 14.8 | 12.8 | 10.9 | +17% |
| w2a-hol-service | 0.85 | 15.7 | 14.8 | 14.3 | +4% |
| w2a-hol-service | 0.90 | 16.7 | 16.7 | 19.3 | -13% |
| w4-wrong-hints | 0.50 | 9.3 | 1.0 | 3.0 | -66% |
| w4-wrong-hints | 0.60 | 11.1 | 4.9 | 4.4 | +13% |
| w4-wrong-hints | 0.70 | 13.0 | 8.9 | 6.8 | +31% |
| w4-wrong-hints | 0.80 | 14.8 | 12.8 | 10.9 | +17% |
| w4-wrong-hints | 0.85 | 15.7 | 14.8 | 14.3 | +3% |
| w4-wrong-hints | 0.90 | 16.7 | 16.7 | 19.3 | -13% |
| w5-cores cores2 | 0.50 | 9.3 | 1.0 | 5.9 | -83% |
| w5-cores cores2 | 0.60 | 11.1 | 4.9 | 8.3 | -40% |
| w5-cores cores2 | 0.70 | 13.0 | 8.9 | 11.8 | -25% |
| w5-cores cores2 | 0.80 | 14.8 | 12.8 | 16.8 | -24% |
| w5-cores cores2 | 0.85 | 15.7 | 14.8 | 20.3 | -27% |
| w5-cores cores2 | 0.90 | 16.7 | 16.7 | 25.3 | -34% |
| w5-cores cores6 | 0.50 | 9.3 | 1.0 | 2.2 | -54% |
| w5-cores cores6 | 0.60 | 11.1 | 4.9 | 3.1 | +62% |
| w5-cores cores6 | 0.70 | 13.0 | 8.9 | 4.8 | +87% |
| w5-cores cores6 | 0.80 | 14.8 | 12.8 | 8.2 | +55% |
| w5-cores cores6 | 0.85 | 15.7 | 14.8 | 11.4 | +30% |
| w5-cores cores6 | 0.90 | 16.7 | 16.7 | 16.6 | +1% |

| held-out | median abs error | range |
|---|---|---|
| w3-deadlines | 342% | -710% to -180% |
| w6-mixed-hints | 16% | -66% to +31% |
| w2a-hol-service | 15% | -66% to +31% |
| w4-wrong-hints | 15% | -66% to +31% |
| w5-cores cores2 | 31% | -83% to -24% |
| w5-cores cores6 | 55% | -54% to +87% |

All 36 held-out points: median abs error 31%, max 710%.

## Form: in = a + b x P-K wait R/(1-rho)

Fit on W2b: in = 1.66 + 0.113 x

| held-out | rho | x | predicted in | measured in | error |
|---|---|---|---|---|---|
| w3-deadlines | 0.50 | 5.1 | 2.2 | 2.2 | +4% |
| w3-deadlines | 0.60 | 7.7 | 2.5 | 2.7 | -6% |
| w3-deadlines | 0.70 | 11.9 | 3.0 | 3.6 | -17% |
| w3-deadlines | 0.80 | 20.5 | 4.0 | 5.5 | -28% |
| w3-deadlines | 0.85 | 29.0 | 4.9 | 7.5 | -34% |
| w3-deadlines | 0.90 | 46.1 | 6.9 | 11.1 | -38% |
| w6-mixed-hints | 0.50 | 18.5 | 3.8 | 3.0 | +25% |
| w6-mixed-hints | 0.60 | 27.8 | 4.8 | 4.4 | +9% |
| w6-mixed-hints | 0.70 | 43.2 | 6.5 | 6.8 | -4% |
| w6-mixed-hints | 0.80 | 74.1 | 10.0 | 11.0 | -9% |
| w6-mixed-hints | 0.85 | 104.9 | 13.5 | 14.4 | -6% |
| w6-mixed-hints | 0.90 | 166.6 | 20.5 | 19.7 | +4% |
| w2a-hol-service | 0.50 | 18.5 | 3.8 | 3.0 | +25% |
| w2a-hol-service | 0.60 | 27.8 | 4.8 | 4.4 | +9% |
| w2a-hol-service | 0.70 | 43.2 | 6.5 | 6.8 | -3% |
| w2a-hol-service | 0.80 | 74.1 | 10.0 | 10.9 | -8% |
| w2a-hol-service | 0.85 | 104.9 | 13.5 | 14.3 | -5% |
| w2a-hol-service | 0.90 | 166.6 | 20.5 | 19.3 | +6% |
| w4-wrong-hints | 0.50 | 18.5 | 3.8 | 3.0 | +25% |
| w4-wrong-hints | 0.60 | 27.8 | 4.8 | 4.4 | +9% |
| w4-wrong-hints | 0.70 | 43.2 | 6.5 | 6.8 | -3% |
| w4-wrong-hints | 0.80 | 74.1 | 10.0 | 10.9 | -8% |
| w4-wrong-hints | 0.85 | 104.9 | 13.5 | 14.3 | -5% |
| w4-wrong-hints | 0.90 | 166.6 | 20.5 | 19.3 | +6% |
| w5-cores cores2 | 0.50 | 18.5 | 3.8 | 5.9 | -36% |
| w5-cores cores2 | 0.60 | 27.8 | 4.8 | 8.3 | -42% |
| w5-cores cores2 | 0.70 | 43.2 | 6.5 | 11.8 | -44% |
| w5-cores cores2 | 0.80 | 74.1 | 10.0 | 16.8 | -40% |
| w5-cores cores2 | 0.85 | 104.9 | 13.5 | 20.3 | -33% |
| w5-cores cores2 | 0.90 | 166.6 | 20.5 | 25.3 | -19% |
| w5-cores cores6 | 0.50 | 18.5 | 3.8 | 2.2 | +69% |
| w5-cores cores6 | 0.60 | 27.8 | 4.8 | 3.1 | +57% |
| w5-cores cores6 | 0.70 | 43.2 | 6.5 | 4.8 | +38% |
| w5-cores cores6 | 0.80 | 74.1 | 10.0 | 8.2 | +22% |
| w5-cores cores6 | 0.85 | 104.9 | 13.5 | 11.4 | +19% |
| w5-cores cores6 | 0.90 | 166.6 | 20.5 | 16.6 | +24% |

| held-out | median abs error | range |
|---|---|---|
| w3-deadlines | 23% | -38% to +4% |
| w6-mixed-hints | 7% | -9% to +25% |
| w2a-hol-service | 7% | -8% to +25% |
| w4-wrong-hints | 7% | -8% to +25% |
| w5-cores cores2 | 38% | -44% to -19% |
| w5-cores cores6 | 31% | +19% to +69% |

All 36 held-out points: median abs error 18%, max 69%.

## Direct test: measured against W2b's measurement at the same rho

difference = (measured - W2b's) / W2b's.

| group | rho | measured | W2b | difference |
|---|---|---|---|---|
| w2a-hol-service | 0.50 | 3.0 | 3.0 | +0.2% |
| w2a-hol-service | 0.60 | 4.4 | 4.4 | +0.2% |
| w2a-hol-service | 0.70 | 6.8 | 6.8 | +0.1% |
| w2a-hol-service | 0.80 | 10.9 | 11.0 | -0.7% |
| w2a-hol-service | 0.85 | 14.3 | 14.4 | -1.1% |
| w2a-hol-service | 0.90 | 19.3 | 19.6 | -1.7% |
| w4-wrong-hints | 0.50 | 3.0 | 3.0 | +0.4% |
| w4-wrong-hints | 0.60 | 4.4 | 4.4 | +0.1% |
| w4-wrong-hints | 0.70 | 6.8 | 6.8 | +0.1% |
| w4-wrong-hints | 0.80 | 10.9 | 11.0 | -0.7% |
| w4-wrong-hints | 0.85 | 14.3 | 14.4 | -0.9% |
| w4-wrong-hints | 0.90 | 19.3 | 19.6 | -1.5% |
| w6-mixed-hints | 0.50 | 3.0 | 3.0 | +0.6% |
| w6-mixed-hints | 0.60 | 4.4 | 4.4 | +0.6% |
| w6-mixed-hints | 0.70 | 6.8 | 6.8 | +0.6% |
| w6-mixed-hints | 0.80 | 11.0 | 11.0 | +0.2% |
| w6-mixed-hints | 0.85 | 14.4 | 14.4 | -0.0% |
| w6-mixed-hints | 0.90 | 19.7 | 19.6 | +0.6% |
| w5-cores cores2 | 0.50 | 5.9 | 3.0 | +97.0% |
| w5-cores cores2 | 0.60 | 8.3 | 4.4 | +88.6% |
| w5-cores cores2 | 0.70 | 11.8 | 6.8 | +74.6% |
| w5-cores cores2 | 0.80 | 16.8 | 11.0 | +53.3% |
| w5-cores cores2 | 0.85 | 20.3 | 14.4 | +41.0% |
| w5-cores cores2 | 0.90 | 25.3 | 19.6 | +29.2% |
| w5-cores cores6 | 0.50 | 2.2 | 3.0 | -26.0% |
| w5-cores cores6 | 0.60 | 3.1 | 4.4 | -30.3% |
| w5-cores cores6 | 0.70 | 4.8 | 6.8 | -29.6% |
| w5-cores cores6 | 0.80 | 8.2 | 11.0 | -25.0% |
| w5-cores cores6 | 0.85 | 11.4 | 14.4 | -21.1% |
| w5-cores cores6 | 0.90 | 16.6 | 19.6 | -15.6% |

| group | points | median abs difference | range |
|---|---|---|---|
| W2a, W4, W6 (other policies, same cores and mix) | 18 | 0.6% | -1.7% to +0.6% |
| W5 cores2 (2 cores) | 6 | 63.9% | +29.2% to +97.0% |
| W5 cores6 (6 cores) | 6 | 25.5% | -30.3% to -15.6% |
