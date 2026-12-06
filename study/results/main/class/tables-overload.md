# class, session main, variant overload

Class alone, three classes: short HIGH, long NORMAL, batch LOW (batch = long but for its class)

Kinds: short 5 us, weight 0.7, hint HIGH:-:-, SLO 100 us; long 50 us, weight 0.2, hint NORMAL:-:-, SLO 550 us; batch 50 us, weight 0.1, hint LOW:-:-, SLO 550 us.
Server cores: 4; connections: 128.

## Collapsed or failed levels (counted as failures)

| config | repeat | phase | rho | what |
|---|---|---|---|---|
| edf | 0 | overload | 1.00 | collapse |
| edf | 0 | overload | 1.10 | collapse |
| edf | 0 | overload | 1.20 | collapse |
| edf | 0 | overload | 1.30 | collapse |
| edf | 1 | overload | 1.00 | collapse |
| edf | 1 | overload | 1.10 | collapse |
| edf | 1 | overload | 1.20 | collapse |
| edf | 1 | overload | 1.30 | collapse |
| edf | 2 | overload | 1.00 | collapse |
| edf | 2 | overload | 1.10 | collapse |
| edf | 2 | overload | 1.20 | collapse |
| edf | 2 | overload | 1.30 | collapse |
| edf+cap | 0 | overload | 1.00 | collapse |
| edf+cap | 0 | overload | 1.10 | collapse |
| edf+cap | 0 | overload | 1.20 | collapse |
| edf+cap | 0 | overload | 1.30 | collapse |
| edf+cap | 1 | overload | 1.00 | collapse |
| edf+cap | 1 | overload | 1.10 | collapse |
| edf+cap | 1 | overload | 1.20 | collapse |
| edf+cap | 1 | overload | 1.30 | collapse |
| edf+cap | 2 | overload | 1.00 | collapse |
| edf+cap | 2 | overload | 1.10 | collapse |
| edf+cap | 2 | overload | 1.20 | collapse |
| edf+cap | 2 | overload | 1.30 | collapse |
| edf+rx | 0 | overload | 1.00 | collapse |
| edf+rx | 0 | overload | 1.10 | collapse |
| edf+rx | 0 | overload | 1.20 | collapse |
| edf+rx | 0 | overload | 1.30 | collapse |
| edf+rx | 1 | overload | 1.00 | collapse |
| edf+rx | 1 | overload | 1.10 | collapse |
| edf+rx | 1 | overload | 1.20 | collapse |
| edf+rx | 1 | overload | 1.30 | collapse |
| edf+rx | 2 | overload | 1.00 | collapse |
| edf+rx | 2 | overload | 1.10 | collapse |
| edf+rx | 2 | overload | 1.20 | collapse |
| edf+rx | 2 | overload | 1.30 | collapse |
| fifo | 0 | overload | 1.00 | collapse |
| fifo | 0 | overload | 1.10 | collapse |
| fifo | 0 | overload | 1.20 | collapse |
| fifo | 0 | overload | 1.30 | collapse |
| fifo | 1 | overload | 1.00 | collapse |
| fifo | 1 | overload | 1.10 | collapse |
| fifo | 1 | overload | 1.20 | collapse |
| fifo | 1 | overload | 1.30 | collapse |
| fifo | 2 | overload | 1.00 | collapse |
| fifo | 2 | overload | 1.10 | collapse |
| fifo | 2 | overload | 1.20 | collapse |
| fifo | 2 | overload | 1.30 | collapse |
| fifo+rx | 0 | overload | 1.00 | collapse |
| fifo+rx | 0 | overload | 1.10 | collapse |
| fifo+rx | 0 | overload | 1.20 | collapse |
| fifo+rx | 0 | overload | 1.30 | collapse |
| fifo+rx | 1 | overload | 1.00 | collapse |
| fifo+rx | 1 | overload | 1.10 | collapse |
| fifo+rx | 1 | overload | 1.20 | collapse |
| fifo+rx | 1 | overload | 1.30 | collapse |
| fifo+rx | 2 | overload | 1.00 | collapse |
| fifo+rx | 2 | overload | 1.10 | collapse |
| fifo+rx | 2 | overload | 1.20 | collapse |
| fifo+rx | 2 | overload | 1.30 | collapse |
| hinted | 0 | overload | 1.00 | collapse |
| hinted | 0 | overload | 1.10 | collapse |
| hinted | 0 | overload | 1.20 | collapse |
| hinted | 0 | overload | 1.30 | collapse |
| hinted | 1 | overload | 1.00 | collapse |
| hinted | 1 | overload | 1.10 | collapse |
| hinted | 1 | overload | 1.20 | collapse |
| hinted | 1 | overload | 1.30 | collapse |
| hinted | 2 | overload | 1.00 | collapse |
| hinted | 2 | overload | 1.10 | collapse |
| hinted | 2 | overload | 1.20 | collapse |
| hinted | 2 | overload | 1.30 | collapse |
| hinted+cap | 0 | overload | 1.00 | collapse |
| hinted+cap | 0 | overload | 1.10 | collapse |
| hinted+cap | 0 | overload | 1.20 | collapse |
| hinted+cap | 0 | overload | 1.30 | collapse |
| hinted+cap | 1 | overload | 1.00 | collapse |
| hinted+cap | 1 | overload | 1.10 | collapse |
| hinted+cap | 1 | overload | 1.20 | collapse |
| hinted+cap | 1 | overload | 1.30 | collapse |
| hinted+cap | 2 | overload | 1.00 | collapse |
| hinted+cap | 2 | overload | 1.10 | collapse |
| hinted+cap | 2 | overload | 1.20 | collapse |
| hinted+cap | 2 | overload | 1.30 | collapse |
| hinted+promote | 0 | overload | 1.00 | collapse |
| hinted+promote | 0 | overload | 1.10 | collapse |
| hinted+promote | 0 | overload | 1.20 | collapse |
| hinted+promote | 0 | overload | 1.30 | collapse |
| hinted+promote | 1 | overload | 1.00 | collapse |
| hinted+promote | 1 | overload | 1.10 | collapse |
| hinted+promote | 1 | overload | 1.20 | collapse |
| hinted+promote | 1 | overload | 1.30 | collapse |
| hinted+promote | 2 | overload | 1.00 | collapse |
| hinted+promote | 2 | overload | 1.10 | collapse |
| hinted+promote | 2 | overload | 1.20 | collapse |
| hinted+promote | 2 | overload | 1.30 | collapse |
| hinted+rx | 0 | overload | 1.00 | collapse |
| hinted+rx | 0 | overload | 1.10 | collapse |
| hinted+rx | 0 | overload | 1.20 | collapse |
| hinted+rx | 0 | overload | 1.30 | collapse |
| hinted+rx | 1 | overload | 1.00 | collapse |
| hinted+rx | 1 | overload | 1.10 | collapse |
| hinted+rx | 1 | overload | 1.20 | collapse |
| hinted+rx | 1 | overload | 1.30 | collapse |
| hinted+rx | 2 | overload | 1.00 | collapse |
| hinted+rx | 2 | overload | 1.10 | collapse |
| hinted+rx | 2 | overload | 1.20 | collapse |
| hinted+rx | 2 | overload | 1.30 | collapse |
| prio | 0 | overload | 1.00 | collapse |
| prio | 0 | overload | 1.10 | collapse |
| prio | 0 | overload | 1.20 | collapse |
| prio | 0 | overload | 1.30 | collapse |
| prio | 1 | overload | 1.00 | collapse |
| prio | 1 | overload | 1.10 | collapse |
| prio | 1 | overload | 1.20 | collapse |
| prio | 1 | overload | 1.30 | collapse |
| prio | 2 | overload | 1.00 | collapse |
| prio | 2 | overload | 1.10 | collapse |
| prio | 2 | overload | 1.20 | collapse |
| prio | 2 | overload | 1.30 | collapse |
| prio+cap | 0 | overload | 1.00 | collapse |
| prio+cap | 0 | overload | 1.10 | collapse |
| prio+cap | 0 | overload | 1.20 | collapse |
| prio+cap | 0 | overload | 1.30 | collapse |
| prio+cap | 1 | overload | 1.00 | collapse |
| prio+cap | 1 | overload | 1.10 | collapse |
| prio+cap | 1 | overload | 1.20 | collapse |
| prio+cap | 1 | overload | 1.30 | collapse |
| prio+cap | 2 | overload | 1.00 | collapse |
| prio+cap | 2 | overload | 1.10 | collapse |
| prio+cap | 2 | overload | 1.20 | collapse |
| prio+cap | 2 | overload | 1.30 | collapse |
| prio+promote | 0 | overload | 1.00 | collapse |
| prio+promote | 0 | overload | 1.10 | collapse |
| prio+promote | 0 | overload | 1.20 | collapse |
| prio+promote | 0 | overload | 1.30 | collapse |
| prio+promote | 1 | overload | 1.00 | collapse |
| prio+promote | 1 | overload | 1.10 | collapse |
| prio+promote | 1 | overload | 1.20 | collapse |
| prio+promote | 1 | overload | 1.30 | collapse |
| prio+promote | 2 | overload | 1.00 | collapse |
| prio+promote | 2 | overload | 1.10 | collapse |
| prio+promote | 2 | overload | 1.20 | collapse |
| prio+promote | 2 | overload | 1.30 | collapse |
| prio+rx | 0 | overload | 1.00 | collapse |
| prio+rx | 0 | overload | 1.10 | collapse |
| prio+rx | 0 | overload | 1.20 | collapse |
| prio+rx | 0 | overload | 1.30 | collapse |
| prio+rx | 1 | overload | 1.00 | collapse |
| prio+rx | 1 | overload | 1.10 | collapse |
| prio+rx | 1 | overload | 1.20 | collapse |
| prio+rx | 1 | overload | 1.30 | collapse |
| prio+rx | 2 | overload | 1.00 | collapse |
| prio+rx | 2 | overload | 1.10 | collapse |
| prio+rx | 2 | overload | 1.20 | collapse |
| prio+rx | 2 | overload | 1.30 | collapse |
| prio_edf | 0 | overload | 1.00 | collapse |
| prio_edf | 0 | overload | 1.10 | collapse |
| prio_edf | 0 | overload | 1.20 | collapse |
| prio_edf | 0 | overload | 1.30 | collapse |
| prio_edf | 1 | overload | 1.00 | collapse |
| prio_edf | 1 | overload | 1.10 | collapse |
| prio_edf | 1 | overload | 1.20 | collapse |
| prio_edf | 1 | overload | 1.30 | collapse |
| prio_edf | 2 | overload | 1.00 | collapse |
| prio_edf | 2 | overload | 1.10 | collapse |
| prio_edf | 2 | overload | 1.20 | collapse |
| prio_edf | 2 | overload | 1.30 | collapse |
| prio_edf+cap | 0 | overload | 1.00 | collapse |
| prio_edf+cap | 0 | overload | 1.10 | collapse |
| prio_edf+cap | 0 | overload | 1.20 | collapse |
| prio_edf+cap | 0 | overload | 1.30 | collapse |
| prio_edf+cap | 1 | overload | 1.00 | collapse |
| prio_edf+cap | 1 | overload | 1.10 | collapse |
| prio_edf+cap | 1 | overload | 1.20 | collapse |
| prio_edf+cap | 1 | overload | 1.30 | collapse |
| prio_edf+cap | 2 | overload | 1.00 | collapse |
| prio_edf+cap | 2 | overload | 1.10 | collapse |
| prio_edf+cap | 2 | overload | 1.20 | collapse |
| prio_edf+cap | 2 | overload | 1.30 | collapse |
| prio_edf+promote | 0 | overload | 1.00 | collapse |
| prio_edf+promote | 0 | overload | 1.10 | collapse |
| prio_edf+promote | 0 | overload | 1.20 | collapse |
| prio_edf+promote | 0 | overload | 1.30 | collapse |
| prio_edf+promote | 1 | overload | 1.00 | collapse |
| prio_edf+promote | 1 | overload | 1.10 | collapse |
| prio_edf+promote | 1 | overload | 1.20 | collapse |
| prio_edf+promote | 1 | overload | 1.30 | collapse |
| prio_edf+promote | 2 | overload | 1.00 | collapse |
| prio_edf+promote | 2 | overload | 1.10 | collapse |
| prio_edf+promote | 2 | overload | 1.20 | collapse |
| prio_edf+promote | 2 | overload | 1.30 | collapse |
| prio_edf+rx | 0 | overload | 1.00 | collapse |
| prio_edf+rx | 0 | overload | 1.10 | collapse |
| prio_edf+rx | 0 | overload | 1.20 | collapse |
| prio_edf+rx | 0 | overload | 1.30 | collapse |
| prio_edf+rx | 1 | overload | 1.00 | collapse |
| prio_edf+rx | 1 | overload | 1.10 | collapse |
| prio_edf+rx | 1 | overload | 1.20 | collapse |
| prio_edf+rx | 1 | overload | 1.30 | collapse |
| prio_edf+rx | 2 | overload | 1.00 | collapse |
| prio_edf+rx | 2 | overload | 1.10 | collapse |
| prio_edf+rx | 2 | overload | 1.20 | collapse |
| prio_edf+rx | 2 | overload | 1.30 | collapse |

## F3: served fraction per class and the overflow list (class-overload, rho >= 0.9)

Median of repeats. rq_overflow / hinted_overflow: threads readied into the overflow list during the level (the 32-slot ring was full).

| config | rho | HIGH served | NORMAL served | LOW served | rq_overflow | hinted_overflow |
|---|---|---|---|---|---|---|
| fifo | 1.00 | 0.981 | 0.981 | 0.981 | 822614 | 656011 |
| fifo | 1.10 | 0.884 | 0.884 | 0.884 | 758358 | 604224 |
| fifo | 1.20 | 0.809 | 0.807 | 0.808 | 755178 | 601180 |
| fifo | 1.30 | 0.747 | 0.746 | 0.746 | 751814 | 598984 |
| prio | 1.00 | 0.971 | 0.972 | 0.971 | 862512 | 687857 |
| prio | 1.10 | 0.878 | 0.878 | 0.877 | 836225 | 666764 |
| prio | 1.20 | 0.805 | 0.805 | 0.805 | 833084 | 663928 |
| prio | 1.30 | 0.741 | 0.743 | 0.743 | 827337 | 659027 |
| prio_edf | 1.00 | 0.973 | 0.973 | 0.972 | 850586 | 678498 |
| prio_edf | 1.10 | 0.877 | 0.877 | 0.878 | 836938 | 667215 |
| prio_edf | 1.20 | 0.804 | 0.804 | 0.804 | 831594 | 663164 |
| prio_edf | 1.30 | 0.742 | 0.741 | 0.742 | 827701 | 659833 |
| hinted | 1.00 | 0.973 | 0.973 | 0.973 | 866802 | 691313 |
| hinted | 1.10 | 0.879 | 0.878 | 0.879 | 836867 | 667447 |
| hinted | 1.20 | 0.805 | 0.804 | 0.805 | 831532 | 662494 |
| hinted | 1.30 | 0.742 | 0.742 | 0.742 | 828739 | 660712 |
| edf | 1.00 | 0.976 | 0.976 | 0.976 | 878538 | 701410 |
| edf | 1.10 | 0.879 | 0.880 | 0.880 | 837903 | 668122 |
| edf | 1.20 | 0.805 | 0.807 | 0.805 | 831853 | 662431 |
| edf | 1.30 | 0.743 | 0.744 | 0.744 | 830246 | 661874 |
| fifo+rx | 1.00 | 0.979 | 0.980 | 0.979 | 797453 | 635963 |
| fifo+rx | 1.10 | 0.883 | 0.882 | 0.882 | 763341 | 608590 |
| fifo+rx | 1.20 | 0.810 | 0.808 | 0.809 | 753621 | 600631 |
| fifo+rx | 1.30 | 0.745 | 0.746 | 0.746 | 751115 | 598261 |
| prio+rx | 1.00 | 0.973 | 0.973 | 0.974 | 860283 | 685549 |
| prio+rx | 1.10 | 0.878 | 0.877 | 0.879 | 836633 | 667214 |
| prio+rx | 1.20 | 0.804 | 0.804 | 0.804 | 831214 | 662747 |
| prio+rx | 1.30 | 0.743 | 0.743 | 0.741 | 828894 | 660625 |
| prio_edf+rx | 1.00 | 0.972 | 0.972 | 0.973 | 849369 | 677392 |
| prio_edf+rx | 1.10 | 0.878 | 0.877 | 0.878 | 835002 | 665532 |
| prio_edf+rx | 1.20 | 0.804 | 0.805 | 0.804 | 831397 | 662926 |
| prio_edf+rx | 1.30 | 0.741 | 0.743 | 0.743 | 827260 | 659284 |
| hinted+rx | 1.00 | 0.973 | 0.973 | 0.973 | 867520 | 691868 |
| hinted+rx | 1.10 | 0.878 | 0.878 | 0.879 | 836059 | 666065 |
| hinted+rx | 1.20 | 0.806 | 0.807 | 0.804 | 832736 | 663839 |
| hinted+rx | 1.30 | 0.744 | 0.743 | 0.743 | 829259 | 660781 |
| edf+rx | 1.00 | 0.975 | 0.976 | 0.975 | 877407 | 700003 |
| edf+rx | 1.10 | 0.882 | 0.882 | 0.881 | 838391 | 668222 |
| edf+rx | 1.20 | 0.806 | 0.806 | 0.806 | 834560 | 665563 |
| edf+rx | 1.30 | 0.744 | 0.743 | 0.744 | 830265 | 661990 |
| prio+cap | 1.00 | 0.967 | 0.967 | 0.966 | 858622 | 685089 |
| prio+cap | 1.10 | 0.874 | 0.874 | 0.874 | 832080 | 662853 |
| prio+cap | 1.20 | 0.801 | 0.802 | 0.801 | 828411 | 660684 |
| prio+cap | 1.30 | 0.741 | 0.740 | 0.740 | 825057 | 658198 |
| prio_edf+cap | 1.00 | 0.968 | 0.969 | 0.968 | 861619 | 686875 |
| prio_edf+cap | 1.10 | 0.875 | 0.875 | 0.875 | 832097 | 663547 |
| prio_edf+cap | 1.20 | 0.802 | 0.802 | 0.803 | 828142 | 660665 |
| prio_edf+cap | 1.30 | 0.741 | 0.740 | 0.741 | 825488 | 658072 |
| hinted+cap | 1.00 | 0.969 | 0.969 | 0.969 | 859826 | 685275 |
| hinted+cap | 1.10 | 0.875 | 0.876 | 0.874 | 833043 | 664105 |
| hinted+cap | 1.20 | 0.802 | 0.801 | 0.803 | 828832 | 661123 |
| hinted+cap | 1.30 | 0.741 | 0.740 | 0.741 | 826238 | 659078 |
| edf+cap | 1.00 | 0.966 | 0.966 | 0.965 | 852299 | 679377 |
| edf+cap | 1.10 | 0.875 | 0.875 | 0.876 | 831675 | 663130 |
| edf+cap | 1.20 | 0.802 | 0.801 | 0.801 | 828253 | 660092 |
| edf+cap | 1.30 | 0.740 | 0.738 | 0.740 | 824594 | 657247 |
| prio+promote | 1.00 | 0.971 | 0.971 | 0.971 | 853067 | 680251 |
| prio+promote | 1.10 | 0.878 | 0.878 | 0.878 | 838132 | 668181 |
| prio+promote | 1.20 | 0.805 | 0.806 | 0.804 | 832143 | 663379 |
| prio+promote | 1.30 | 0.742 | 0.743 | 0.743 | 827180 | 659452 |
| prio_edf+promote | 1.00 | 0.969 | 0.969 | 0.969 | 869931 | 693304 |
| prio_edf+promote | 1.10 | 0.875 | 0.875 | 0.877 | 834172 | 664986 |
| prio_edf+promote | 1.20 | 0.803 | 0.805 | 0.801 | 828429 | 660012 |
| prio_edf+promote | 1.30 | 0.740 | 0.742 | 0.740 | 827978 | 659995 |
| hinted+promote | 1.00 | 0.970 | 0.970 | 0.970 | 878803 | 701024 |
| hinted+promote | 1.10 | 0.877 | 0.876 | 0.877 | 834362 | 664966 |
| hinted+promote | 1.20 | 0.802 | 0.804 | 0.802 | 830254 | 661719 |
| hinted+promote | 1.30 | 0.741 | 0.741 | 0.743 | 825568 | 658114 |

## Node pairs

Pairs per repeat: r0: B; r1: B; r2: B.
