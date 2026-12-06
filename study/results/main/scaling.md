# Scaling, session main

## class: SLO-load against cores

| config | 2 | 4 | 6 | 8 |
|---|---|---|---|---|
| fifo | 0.52 | 0.69 | 0.75 | 0.79 |
| fifo+rx | 0.52 | 0.68 | 0.75 | 0.79 |
| prio | 0.75 | 0.85 | 0.88 | 0.90 |
| prio+rx | 0.75 | 0.84 | 0.88 | 0.90 |
| prio+cap | - | 0.84 | - | - |
| prio+promote | - | 0.88 | - | - |
| prio_edf | 0.74 | 0.84 | 0.88 | 0.90 |
| prio_edf+rx | 0.74 | 0.84 | 0.88 | 0.90 |
| prio_edf+cap | - | 0.84 | - | - |
| prio_edf+promote | - | 0.88 | - | - |
| hinted | 0.75 | 0.85 | 0.88 | 0.90 |
| hinted+rx | 0.75 | 0.84 | 0.87 | 0.89 |
| hinted+cap | - | 0.84 | - | - |
| hinted+promote | - | 0.88 | - | - |
| edf | 0.51 | 0.69 | 0.75 | 0.79 |
| edf+rx | 0.51 | 0.69 | 0.76 | 0.79 |
| edf+cap | - | 0.68 | - | - |

## class: stolen work per class at rho 0.9 (threads / packets, %)

- fifo high: 2 cores 9.0 / 10.5, 4 cores 15.5 / 25.7, 6 cores 18.2 / 36.3, 8 cores 18.0 / 43.3
- fifo normal: 2 cores 8.9 / 10.7, 4 cores 15.4 / 25.5, 6 cores 18.1 / 36.3, 8 cores 18.1 / 43.3
- fifo low: 2 cores 9.0 / 10.7, 4 cores 15.5 / 25.7, 6 cores 18.4 / 36.5, 8 cores 18.2 / 43.3
- hinted high: 2 cores 2.2 / 11.3, 4 cores 5.2 / 27.3, 6 cores 6.9 / 38.2, 8 cores 8.0 / 45.5
- hinted normal: 2 cores 6.4 / 11.3, 4 cores 13.3 / 27.3, 6 cores 17.4 / 38.2, 8 cores 18.3 / 45.5
- hinted low: 2 cores 19.1 / 11.3, 4 cores 27.9 / 27.2, 6 cores 31.0 / 38.3, 8 cores 29.6 / 45.5

## mixed: SLO-load against cores

| config | 2 | 4 | 6 | 8 |
|---|---|---|---|---|
| fifo | 0.51 | 0.68 | 0.75 | 0.79 |
| fifo+rx | 0.51 | 0.68 | 0.75 | 0.79 |
| prio | 0.75 | 0.84 | 0.88 | 0.90 |
| prio+rx | 0.76 | 0.84 | 0.88 | 0.89 |
| prio+cap | - | 0.84 | - | - |
| prio+promote | - | 0.85 | - | - |
| prio_edf | 0.75 | 0.84 | 0.88 | 0.90 |
| prio_edf+rx | 0.73 | 0.84 | 0.87 | 0.89 |
| prio_edf+cap | - | 0.84 | - | - |
| prio_edf+promote | - | 0.86 | - | - |
| hinted | 0.75 | 0.84 | 0.88 | 0.90 |
| hinted+rx | 0.74 | 0.83 | 0.87 | 0.89 |
| hinted+cap | - | 0.84 | - | - |
| hinted+promote | - | 0.86 | - | - |
| edf | 0.83 | 0.88 | 0.91 | 0.92 |
| edf+rx | 0.81 | 0.88 | 0.90 | 0.92 |
| edf+cap | - | 0.88 | - | - |

## mixed: stolen work per class at rho 0.9 (threads / packets, %)

- fifo high: 2 cores 9.4 / 10.4, 4 cores 15.2 / 25.4, 6 cores 18.4 / 35.6, 8 cores 18.4 / 42.7
- fifo normal: 2 cores 9.5 / 10.3, 4 cores 15.4 / 25.5, 6 cores 18.3 / 35.7, 8 cores 18.4 / 42.9
- fifo low: 2 cores 9.6 / 10.2, 4 cores 15.4 / 25.7, 6 cores 18.2 / 35.5, 8 cores 18.4 / 42.8
- hinted high: 2 cores 2.2 / 11.0, 4 cores 5.5 / 26.9, 6 cores 7.1 / 38.7, 8 cores 8.0 / 44.9
- hinted normal: 2 cores 6.0 / 11.0, 4 cores 13.3 / 26.9, 6 cores 17.2 / 38.5, 8 cores 17.9 / 45.1
- hinted low: 2 cores 18.8 / 11.0, 4 cores 28.3 / 27.0, 6 cores 30.8 / 38.9, 8 cores 29.5 / 45.1

## Overhead knee per core

| config | cores | knee | per core |
|---|---|---|---|
| fifo | 2 | 1200000 | 600000 |
| hinted | 2 | 1180000 | 590000 |
| hinted+cap | 2 | 1160000 | 580000 |
| hinted+promote | 2 | 1130000 | 565000 |
| prio | 2 | 1160000 | 580000 |
| stock | 2 | 1270000 | 635000 |
| fifo | 4 | 2400000 | 600000 |
| hinted | 4 | 2330000 | 582500 |
| hinted+cap | 4 | 2290000 | 572500 |
| hinted+promote | 4 | 2240000 | 560000 |
| prio | 4 | 2340000 | 585000 |
| stock | 4 | 2420000 | 605000 |
| fifo | 6 | 3610000 | 601667 |
| hinted | 6 | 3540000 | 590000 |
| hinted+cap | 6 | 3500000 | 583333 |
| hinted+promote | 6 | 3320000 | 553333 |
| prio | 6 | 3440000 | 573333 |
| stock | 6 | 3800000 | 633333 |
| fifo | 8 | 4560000 | 570000 |
| hinted | 8 | 4660000 | 582500 |
| hinted+cap | 8 | 4580000 | 572500 |
| hinted+promote | 8 | 4500000 | 562500 |
| prio | 8 | 4540000 | 567500 |
| stock | 8 | 4690000 | 586250 |
