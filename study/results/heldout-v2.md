# Held-out test of the send->enqueue stage (heldout.py, session v2)

Mean send->enqueue (us) over every policy without +rx and every repeat.

## Form: in = a + b x residual R

Fit on class: in = -18.62 + 2.121 x

| held-out | rho | x | predicted in | measured in | error |
|---|---|---|---|---|---|
| deadlines | 0.50 | 2.6 | -13.2 | 2.2 | -710% |
| deadlines | 0.60 | 3.1 | -12.1 | 2.7 | -551% |
| deadlines | 0.70 | 3.6 | -11.0 | 3.6 | -405% |
| deadlines | 0.80 | 4.1 | -9.9 | 5.5 | -279% |
| deadlines | 0.85 | 4.3 | -9.4 | 7.5 | -226% |
| deadlines | 0.90 | 4.6 | -8.9 | 11.1 | -180% |
| mixed | 0.50 | 9.3 | 1.0 | 3.0 | -66% |
| mixed | 0.60 | 11.1 | 4.9 | 4.4 | +12% |
| mixed | 0.70 | 13.0 | 8.9 | 6.8 | +31% |
| mixed | 0.80 | 14.8 | 12.8 | 11.0 | +16% |
| mixed | 0.85 | 15.7 | 14.8 | 14.4 | +2% |
| mixed | 0.90 | 16.7 | 16.7 | 19.7 | -15% |
| duration | 0.50 | 9.3 | 1.0 | 3.0 | -66% |
| duration | 0.60 | 11.1 | 4.9 | 4.4 | +13% |
| duration | 0.70 | 13.0 | 8.9 | 6.8 | +31% |
| duration | 0.80 | 14.8 | 12.8 | 10.9 | +17% |
| duration | 0.85 | 15.7 | 14.8 | 14.3 | +4% |
| duration | 0.90 | 16.7 | 16.7 | 19.3 | -13% |
| duration-mislabeled | 0.50 | 9.3 | 1.0 | 3.0 | -66% |
| duration-mislabeled | 0.60 | 11.1 | 4.9 | 4.4 | +13% |
| duration-mislabeled | 0.70 | 13.0 | 8.9 | 6.8 | +31% |
| duration-mislabeled | 0.80 | 14.8 | 12.8 | 10.9 | +17% |
| duration-mislabeled | 0.85 | 15.7 | 14.8 | 14.3 | +3% |
| duration-mislabeled | 0.90 | 16.7 | 16.7 | 19.3 | -13% |
| cores, cores2 | 0.50 | 9.3 | 1.0 | 5.9 | -83% |
| cores, cores2 | 0.60 | 11.1 | 4.9 | 8.3 | -40% |
| cores, cores2 | 0.70 | 13.0 | 8.9 | 11.8 | -25% |
| cores, cores2 | 0.80 | 14.8 | 12.8 | 16.8 | -24% |
| cores, cores2 | 0.85 | 15.7 | 14.8 | 20.3 | -27% |
| cores, cores2 | 0.90 | 16.7 | 16.7 | 25.3 | -34% |
| cores, cores6 | 0.50 | 9.3 | 1.0 | 2.2 | -54% |
| cores, cores6 | 0.60 | 11.1 | 4.9 | 3.1 | +62% |
| cores, cores6 | 0.70 | 13.0 | 8.9 | 4.8 | +87% |
| cores, cores6 | 0.80 | 14.8 | 12.8 | 8.2 | +55% |
| cores, cores6 | 0.85 | 15.7 | 14.8 | 11.4 | +30% |
| cores, cores6 | 0.90 | 16.7 | 16.7 | 16.6 | +1% |

| held-out | median abs error | range |
|---|---|---|
| deadlines | 342% | -710% to -180% |
| mixed | 16% | -66% to +31% |
| duration | 15% | -66% to +31% |
| duration-mislabeled | 15% | -66% to +31% |
| cores, cores2 | 31% | -83% to -24% |
| cores, cores6 | 55% | -54% to +87% |

All 36 held-out points: median abs error 31%, max 710%.

## Form: in = a + b x P-K wait R/(1-rho)

Fit on class: in = 1.66 + 0.113 x

| held-out | rho | x | predicted in | measured in | error |
|---|---|---|---|---|---|
| deadlines | 0.50 | 5.1 | 2.2 | 2.2 | +4% |
| deadlines | 0.60 | 7.7 | 2.5 | 2.7 | -6% |
| deadlines | 0.70 | 11.9 | 3.0 | 3.6 | -17% |
| deadlines | 0.80 | 20.5 | 4.0 | 5.5 | -28% |
| deadlines | 0.85 | 29.0 | 4.9 | 7.5 | -34% |
| deadlines | 0.90 | 46.1 | 6.9 | 11.1 | -38% |
| mixed | 0.50 | 18.5 | 3.8 | 3.0 | +25% |
| mixed | 0.60 | 27.8 | 4.8 | 4.4 | +9% |
| mixed | 0.70 | 43.2 | 6.5 | 6.8 | -4% |
| mixed | 0.80 | 74.1 | 10.0 | 11.0 | -9% |
| mixed | 0.85 | 104.9 | 13.5 | 14.4 | -6% |
| mixed | 0.90 | 166.6 | 20.5 | 19.7 | +4% |
| duration | 0.50 | 18.5 | 3.8 | 3.0 | +25% |
| duration | 0.60 | 27.8 | 4.8 | 4.4 | +9% |
| duration | 0.70 | 43.2 | 6.5 | 6.8 | -3% |
| duration | 0.80 | 74.1 | 10.0 | 10.9 | -8% |
| duration | 0.85 | 104.9 | 13.5 | 14.3 | -5% |
| duration | 0.90 | 166.6 | 20.5 | 19.3 | +6% |
| duration-mislabeled | 0.50 | 18.5 | 3.8 | 3.0 | +25% |
| duration-mislabeled | 0.60 | 27.8 | 4.8 | 4.4 | +9% |
| duration-mislabeled | 0.70 | 43.2 | 6.5 | 6.8 | -3% |
| duration-mislabeled | 0.80 | 74.1 | 10.0 | 10.9 | -8% |
| duration-mislabeled | 0.85 | 104.9 | 13.5 | 14.3 | -5% |
| duration-mislabeled | 0.90 | 166.6 | 20.5 | 19.3 | +6% |
| cores, cores2 | 0.50 | 18.5 | 3.8 | 5.9 | -36% |
| cores, cores2 | 0.60 | 27.8 | 4.8 | 8.3 | -42% |
| cores, cores2 | 0.70 | 43.2 | 6.5 | 11.8 | -44% |
| cores, cores2 | 0.80 | 74.1 | 10.0 | 16.8 | -40% |
| cores, cores2 | 0.85 | 104.9 | 13.5 | 20.3 | -33% |
| cores, cores2 | 0.90 | 166.6 | 20.5 | 25.3 | -19% |
| cores, cores6 | 0.50 | 18.5 | 3.8 | 2.2 | +69% |
| cores, cores6 | 0.60 | 27.8 | 4.8 | 3.1 | +57% |
| cores, cores6 | 0.70 | 43.2 | 6.5 | 4.8 | +38% |
| cores, cores6 | 0.80 | 74.1 | 10.0 | 8.2 | +22% |
| cores, cores6 | 0.85 | 104.9 | 13.5 | 11.4 | +19% |
| cores, cores6 | 0.90 | 166.6 | 20.5 | 16.6 | +24% |

| held-out | median abs error | range |
|---|---|---|
| deadlines | 23% | -38% to +4% |
| mixed | 7% | -9% to +25% |
| duration | 7% | -8% to +25% |
| duration-mislabeled | 7% | -8% to +25% |
| cores, cores2 | 38% | -44% to -19% |
| cores, cores6 | 31% | +19% to +69% |

All 36 held-out points: median abs error 18%, max 69%.

## Direct test: measured against class's measurement at the same rho

difference = (measured - class's) / class's.

| group | rho | measured | class | difference |
|---|---|---|---|---|
| duration | 0.50 | 3.0 | 3.0 | +0.2% |
| duration | 0.60 | 4.4 | 4.4 | +0.2% |
| duration | 0.70 | 6.8 | 6.8 | +0.1% |
| duration | 0.80 | 10.9 | 11.0 | -0.7% |
| duration | 0.85 | 14.3 | 14.4 | -1.1% |
| duration | 0.90 | 19.3 | 19.6 | -1.7% |
| duration-mislabeled | 0.50 | 3.0 | 3.0 | +0.4% |
| duration-mislabeled | 0.60 | 4.4 | 4.4 | +0.1% |
| duration-mislabeled | 0.70 | 6.8 | 6.8 | +0.1% |
| duration-mislabeled | 0.80 | 10.9 | 11.0 | -0.7% |
| duration-mislabeled | 0.85 | 14.3 | 14.4 | -0.9% |
| duration-mislabeled | 0.90 | 19.3 | 19.6 | -1.5% |
| mixed | 0.50 | 3.0 | 3.0 | +0.6% |
| mixed | 0.60 | 4.4 | 4.4 | +0.6% |
| mixed | 0.70 | 6.8 | 6.8 | +0.6% |
| mixed | 0.80 | 11.0 | 11.0 | +0.2% |
| mixed | 0.85 | 14.4 | 14.4 | -0.0% |
| mixed | 0.90 | 19.7 | 19.6 | +0.6% |
| cores, cores2 | 0.50 | 5.9 | 3.0 | +97.0% |
| cores, cores2 | 0.60 | 8.3 | 4.4 | +88.6% |
| cores, cores2 | 0.70 | 11.8 | 6.8 | +74.6% |
| cores, cores2 | 0.80 | 16.8 | 11.0 | +53.3% |
| cores, cores2 | 0.85 | 20.3 | 14.4 | +41.0% |
| cores, cores2 | 0.90 | 25.3 | 19.6 | +29.2% |
| cores, cores6 | 0.50 | 2.2 | 3.0 | -26.0% |
| cores, cores6 | 0.60 | 3.1 | 4.4 | -30.3% |
| cores, cores6 | 0.70 | 4.8 | 6.8 | -29.6% |
| cores, cores6 | 0.80 | 8.2 | 11.0 | -25.0% |
| cores, cores6 | 0.85 | 11.4 | 14.4 | -21.1% |
| cores, cores6 | 0.90 | 16.6 | 19.6 | -15.6% |

| group | points | median abs difference | range |
|---|---|---|---|
| duration, duration-mislabeled, mixed (other policies, same cores and mix) | 18 | 0.6% | -1.7% to +0.6% |
| cores, cores2 (2 cores) | 6 | 63.9% | +29.2% to +97.0% |
| cores, cores6 (6 cores) | 6 | 25.5% | -30.3% to -15.6% |
