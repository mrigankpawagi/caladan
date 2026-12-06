# Simulated predictions (lib/sim.py) against DESIGN.md section 9

A deterministic discrete-event simulation: Poisson arrivals, constant service time per kind (handler times: 1 us: 1.22, 2 us: 2.2, 5 us: 5.225, 10 us: 10.235, 50 us: 50.26), non-preemptive, the policies and options of runtime/sched_policy.h (absolute deadlines) over a ring of 32 slots per core (the rest wait in an overflow list admitted in arrival order), a constant network and receive path of 15 or 25 us added to every latency. Pooled cores (one shared queue) unless marked per core (one queue per core, an idle core steals the oldest half of another's). the arrivals of 4 s (the harness's measured level) per level (the first 10% discarded), seeds 1, 2, 3. SLO-load: the harness's bisection and pass rule (every kind served and meeting its SLO). +rx is not modelled.

## DESIGN.md's numbers against the simulation

SLO-loads: median [min-max] over seeds and paths. Match: an SLO-load within the design's range +-0.01; a verdict by the paired rule over seeds x paths; other rows as stated. **NO** marks a mismatch.

| # | quantity | DESIGN.md | simulation | match |
|---|---|---|---|---|
| P1 | class fifo SLO-load | 0.66-0.74 (task brief: ~0.74) | 0.73 [0.72-0.75] | yes |
| P1 | class fifo binding kind | short | short | yes |
| P1 | class: edf vs fifo | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P1/P2 | class prio SLO-load | 0.83-0.90; simulation 0.84-0.86 | 0.86 [0.86-0.86] | yes |
| P1 | class prio binding kind | batch | batch | yes |
| P1 | class: prio vs fifo | higher | higher (1.16, 1.19, 1.15, 1.19, 1.16, 1.19) | yes |
| P1/P2 | class hinted SLO-load | 0.83-0.90; simulation 0.84-0.86 | 0.86 [0.86-0.86] | yes |
| P1 | class hinted binding kind | batch | batch | yes |
| P1 | class: hinted vs fifo | higher | higher (1.16, 1.19, 1.15, 1.19, 1.16, 1.19) | yes |
| P1 | class: hinted vs prio | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P2 | class prio+cap SLO-load | = plain (simulation: 0.84-0.86, 'same') | 0.86 [0.86-0.86] | yes |
| P2 | class: prio+cap vs prio | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P2 | class hinted+cap SLO-load | = plain (simulation: 0.84-0.86, 'same') | 0.86 [0.86-0.86] | yes |
| P2 | class: hinted+cap vs hinted | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P2 | class prio+promote SLO-load | 0.88-0.93; simulation 0.91 | 0.92 [0.92-0.92] | yes |
| P2 | class: prio+promote vs prio | higher | higher (1.07, 1.07, 1.07, 1.07, 1.07, 1.07) | yes |
| P2 | class hinted+promote SLO-load | 0.88-0.93; simulation 0.91 | 0.92 [0.92-0.92] | yes |
| P2 | class: hinted+promote vs hinted | higher | higher (1.07, 1.07, 1.07, 1.07, 1.07, 1.07) | yes |
| P2 | class prio batch max at rho 0.85 (path 15-25 us) | > 650 us (plain: above) | 1014-1024 | yes |
| P2 | class prio+cap batch max at rho 0.85 (path 15-25 us) | 565-650 us (released at 500, ends >= ~565) | 611-621 | yes |
| P2 | class prio+promote batch max at rho 0.85 (path 15-25 us) | <= ~650 us | 581-591 | yes |
| P2 | class hinted+cap batch max at rho 0.85 (path 15-25 us) | 565-650 us (released at 500, ends >= ~565) | 611-621 | yes |
| P2 | class hinted+promote batch max at rho 0.85 (path 15-25 us) | <= ~650 us | 581-591 | yes |
| P2 | class prio+cap short p99 at 0.85 / plain's | <= 1.20 | 1.00 (68 / 68 us) | yes |
| P2 | class prio+promote short p99 at 0.85 / plain's | <= 1.20 | 1.00 (68 / 68 us) | yes |
| P2 | class hinted+cap short p99 at 0.85 / plain's | <= 1.20 | 1.00 (68 / 68 us) | yes |
| P2 | class hinted+promote short p99 at 0.85 / plain's | <= 1.20 | 1.00 (68 / 68 us) | yes |
| P9 | class batch max at 0.80: prio / fifo | <= 3 | 2.51 (795 / 316 us) | yes |
| P9 | class batch max at 0.85: prio / fifo | <= 3 | 2.63 (1019 / 388 us) | yes |
| P9 | class batch max at 0.90: prio / fifo | <= 3 | 3.03 (1479 / 488 us) | **NO** |
| P9 | every kind served at rho 0.8-0.9 (simulated variants) | all served | all served | yes |
| P10 | class overload fifo at 1.1: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.90 / 0.90 / 0.90 (0.90 / 0.90) | yes |
| P10 | class overload prio at 1.1: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.90 / 0.90 / 0.90 (0.90 / 0.90) | yes |
| P10 | class overload prio_edf at 1.1: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.90 / 0.90 / 0.90 (0.90 / 0.90) | yes |
| P10 | class overload hinted at 1.1: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.90 / 0.90 / 0.90 (0.90 / 0.90) | yes |
| P10 | class overload edf at 1.1: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.90 / 0.90 / 0.90 (0.90 / 0.90) | yes |
| P10 | class overload fifo+rx at 1.1: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.90 / 0.90 / 0.90 (0.90 / 0.90) | yes |
| P10 | class overload prio+rx at 1.1: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.90 / 0.90 / 0.90 (0.90 / 0.90) | yes |
| P10 | class overload prio_edf+rx at 1.1: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.90 / 0.90 / 0.90 (0.90 / 0.90) | yes |
| P10 | class overload hinted+rx at 1.1: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.90 / 0.90 / 0.90 (0.90 / 0.90) | yes |
| P10 | class overload edf+rx at 1.1: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.90 / 0.90 / 0.90 (0.90 / 0.90) | yes |
| P10 | class overload prio+cap at 1.1: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.90 / 0.90 / 0.90 (0.90 / 0.90) | yes |
| P10 | class overload prio_edf+cap at 1.1: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.90 / 0.90 / 0.90 (0.90 / 0.90) | yes |
| P10 | class overload hinted+cap at 1.1: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.90 / 0.90 / 0.90 (0.90 / 0.90) | yes |
| P10 | class overload edf+cap at 1.1: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.90 / 0.90 / 0.90 (0.90 / 0.90) | yes |
| P10 | class overload prio+promote at 1.1: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.90 / 0.90 / 0.90 (0.90 / 0.90) | yes |
| P10 | class overload prio_edf+promote at 1.1: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.90 / 0.90 / 0.90 (0.90 / 0.90) | yes |
| P10 | class overload hinted+promote at 1.1: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.90 / 0.90 / 0.90 (0.90 / 0.90) | yes |
| P10 | class overload fifo at 1.2: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.81 / 0.82 / 0.81 (0.81 / 0.81) | yes |
| P10 | class overload prio at 1.2: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.81 / 0.82 / 0.81 (0.81 / 0.81) | yes |
| P10 | class overload prio_edf at 1.2: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.81 / 0.82 / 0.81 (0.81 / 0.81) | yes |
| P10 | class overload hinted at 1.2: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.81 / 0.82 / 0.81 (0.81 / 0.81) | yes |
| P10 | class overload edf at 1.2: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.81 / 0.82 / 0.81 (0.81 / 0.81) | yes |
| P10 | class overload fifo+rx at 1.2: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.81 / 0.82 / 0.81 (0.81 / 0.81) | yes |
| P10 | class overload prio+rx at 1.2: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.81 / 0.82 / 0.81 (0.81 / 0.81) | yes |
| P10 | class overload prio_edf+rx at 1.2: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.81 / 0.82 / 0.81 (0.81 / 0.81) | yes |
| P10 | class overload hinted+rx at 1.2: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.81 / 0.82 / 0.81 (0.81 / 0.81) | yes |
| P10 | class overload edf+rx at 1.2: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.81 / 0.82 / 0.81 (0.81 / 0.81) | yes |
| P10 | class overload prio+cap at 1.2: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.81 / 0.82 / 0.81 (0.81 / 0.81) | yes |
| P10 | class overload prio_edf+cap at 1.2: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.81 / 0.82 / 0.81 (0.81 / 0.81) | yes |
| P10 | class overload hinted+cap at 1.2: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.81 / 0.82 / 0.81 (0.81 / 0.81) | yes |
| P10 | class overload edf+cap at 1.2: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.81 / 0.82 / 0.81 (0.81 / 0.81) | yes |
| P10 | class overload prio+promote at 1.2: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.81 / 0.82 / 0.81 (0.81 / 0.81) | yes |
| P10 | class overload prio_edf+promote at 1.2: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.81 / 0.82 / 0.81 (0.81 / 0.81) | yes |
| P10 | class overload hinted+promote at 1.2: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.81 / 0.82 / 0.81 (0.81 / 0.81) | yes |
| P10 | class overload fifo at 1.3: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.74 / 0.74 / 0.74 (0.74 / 0.74) | yes |
| P10 | class overload prio at 1.3: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.74 / 0.74 / 0.74 (0.74 / 0.74) | yes |
| P10 | class overload prio_edf at 1.3: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.74 / 0.74 / 0.74 (0.74 / 0.74) | yes |
| P10 | class overload hinted at 1.3: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.74 / 0.74 / 0.74 (0.74 / 0.74) | yes |
| P10 | class overload edf at 1.3: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.74 / 0.74 / 0.74 (0.74 / 0.74) | yes |
| P10 | class overload fifo+rx at 1.3: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.74 / 0.74 / 0.74 (0.74 / 0.74) | yes |
| P10 | class overload prio+rx at 1.3: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.74 / 0.74 / 0.74 (0.74 / 0.74) | yes |
| P10 | class overload prio_edf+rx at 1.3: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.74 / 0.74 / 0.74 (0.74 / 0.74) | yes |
| P10 | class overload hinted+rx at 1.3: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.74 / 0.74 / 0.74 (0.74 / 0.74) | yes |
| P10 | class overload edf+rx at 1.3: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.74 / 0.74 / 0.74 (0.74 / 0.74) | yes |
| P10 | class overload prio+cap at 1.3: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.74 / 0.74 / 0.74 (0.74 / 0.74) | yes |
| P10 | class overload prio_edf+cap at 1.3: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.74 / 0.74 / 0.74 (0.74 / 0.74) | yes |
| P10 | class overload hinted+cap at 1.3: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.74 / 0.74 / 0.74 (0.74 / 0.74) | yes |
| P10 | class overload edf+cap at 1.3: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.74 / 0.74 / 0.74 (0.74 / 0.74) | yes |
| P10 | class overload prio+promote at 1.3: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.74 / 0.74 / 0.74 (0.74 / 0.74) | yes |
| P10 | class overload prio_edf+promote at 1.3: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.74 / 0.74 / 0.74 (0.74 / 0.74) | yes |
| P10 | class overload hinted+promote at 1.3: served HIGH / NORMAL / LOW (fifo's HIGH / LOW) | HIGH, LOW within 0.10 of each other and of fifo's | 0.74 / 0.74 / 0.74 (0.74 / 0.74) | yes |
| P4 | mixed fifo SLO-load | 0.66-0.74 | 0.73 [0.72-0.75] | yes |
| P4 | mixed fifo binding kind | tight | tight | yes |
| P4 | mixed prio SLO-load | 0.83-0.90; simulation 0.84-0.86 | 0.86 [0.85-0.86] | yes |
| P4 | mixed prio binding kind | batch | batch | yes |
| P4 | mixed prio_edf SLO-load | 0.83-0.90; simulation 0.84-0.86 | 0.86 [0.85-0.86] | yes |
| P4 | mixed prio_edf binding kind | batch | batch | yes |
| P4 | mixed hinted SLO-load | 0.83-0.90; simulation 0.84-0.86 | 0.86 [0.85-0.86] | yes |
| P4 | mixed hinted binding kind | batch | batch | yes |
| P4 | mixed: prio_edf vs prio | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P4 | mixed: hinted vs prio | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P4 | mixed: hinted vs prio_edf | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P4 | mixed edf SLO-load | 0.88-0.95; simulation 0.92 | 0.92 [0.91-0.93] | yes |
| P4 | mixed edf binding kind | bulk or batch | bulk | yes |
| P4 | mixed: edf vs hinted | higher | higher (1.07, 1.07, 1.07, 1.07, 1.08, 1.08) | yes |
| P4 | mixed batch mean wait under prio at 0.80 (DESIGN: M/G/k model, lib/queueing.py) | 37 us | 33 us | yes |
| P4 | mixed batch mean wait under prio at 0.85 (DESIGN: M/G/k model, lib/queueing.py) | 63 us | 56 us | yes |
| P4 | mixed batch mean wait under prio at 0.90 (DESIGN: M/G/k model, lib/queueing.py) | 120 us | 109 us | yes |
| P5 | mixed hinted+promote SLO-load | simulation 0.90 | 0.91 [0.89-0.91] | yes |
| P5 | mixed prio+promote SLO-load | simulation 0.87-0.88 | 0.89 [0.87-0.89] | yes |
| P5 | mixed: hinted+promote vs prio+promote | not lower | tie (1.02, 1.02, 1.02, 1.03, 1.02, 1.02) | yes |
| P5 | mixed prio+promote binding kind | bulk | bulk | yes |
| P5 | mixed: prio+promote vs prio | not lower | tie (1.04, 1.02, 1.03, 1.02, 1.03, 1.03) | yes |
| P5 | mixed: hinted+promote vs hinted | not lower | inconclusive (1.06, 1.05, 1.06, 1.06, 1.06, 1.06) | yes |
| P5 | mixed at 0.85: prio+promote vs hinted+promote, batch p99 and bulk p99 | batch lower, bulk higher | batch 358 vs 405, bulk 189 vs 165 us | yes |
| P5 | mixed at 0.90: prio+promote vs hinted+promote, batch p99 and bulk p99 | batch lower, bulk higher | batch 379 vs 505, bulk 322 vs 256 us | yes |
| P5 | mixed prio+cap SLO-load | = plain | 0.86 [0.85-0.86] | yes |
| P5 | mixed: prio+cap vs prio | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P5 | mixed prio+cap tight max at 0.9 vs plain | rises | 546 vs 75 us | yes |
| P5 | mixed hinted+cap SLO-load | = plain | 0.86 [0.85-0.86] | yes |
| P5 | mixed: hinted+cap vs hinted | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P5 | mixed hinted+cap tight max at 0.9 vs plain | rises | 538 vs 75 us | yes |
| P5 | mixed edf+cap SLO-load | simulation 0.92 (= edf) | 0.92 [0.91-0.93] | yes |
| P5 | mixed: edf+cap vs edf | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P6 | deadlines: prio vs fifo | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P6 | deadlines fifo SLO-load | 0.73-0.79 (earlier rounds, measured) | 0.74 [0.69-0.79] | yes |
| P6 | deadlines hinted SLO-load | 0.79-0.85 (earlier rounds, measured) | 0.98 [0.98-0.98] | **NO** |
| P6 | deadlines: hinted vs fifo | higher | higher (1.24, 1.42, 1.24, 1.42, 1.24, 1.42) | yes |
| P6 | deadlines edf SLO-load | 0.79-0.85 (earlier rounds, measured) | 0.98 [0.98-0.98] | **NO** |
| P6 | deadlines: edf vs fifo | higher | higher (1.24, 1.42, 1.24, 1.42, 1.24, 1.42) | yes |
| P6 | deadlines: edf vs hinted | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P6 | deadlines hinted+rx | >= 0.88 | not modelled | - |
| P7 | duration fifo SLO-load | 0.70-0.76 (earlier: 0.72) | 0.76 [0.74-0.77] | yes |
| P7 | duration: prio_edf vs fifo | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P7 | duration hinted SLO-load | 0.87-0.93 (earlier: 0.90) | 0.94 [0.93-0.94] | yes |
| P7 | duration: hinted vs fifo | higher | higher (1.21, 1.26, 1.22, 1.25, 1.24, 1.27) | yes |
| P7 | duration: hinted+cap vs hinted | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P7 | duration: hinted+promote vs hinted | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P8 | duration-mislabeled hinted - duration's hinted | within 0.03 | 0.93 vs 0.94 | yes |
| P8 | duration-mislabeled: hinted vs fifo | higher | higher (1.22, 1.26, 1.21, 1.24, 1.21, 1.26) | yes |
| P8 | duration-mislabeled: hinted+cap vs hinted | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P8 | duration-mislabeled: hinted+promote vs hinted | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P11 | class fifo SLO-load, 2 cores | 0.50-0.60 | 0.52 [0.50-0.55] | yes |
| P11 | class fifo SLO-load, 8 cores | 0.78-0.88 | 0.85 [0.84-0.86] | yes |
| P11 | class fifo SLO-load by cores (2, 4, 6, 8) | rising (earlier class: 0.57, 0.73, 0.79 on 2/4/6) | 2: 0.52, 4: 0.73, 6: 0.81, 8: 0.85 | yes |
| P11 | class hinted/fifo SLO-load gain by cores | shrinks 2 -> 8 | 2: 1.44, 4: 1.18, 6: 1.11, 8: 1.08 | yes |
| P11 | mixed fifo SLO-load, 2 cores | 0.50-0.60 | 0.53 [0.50-0.56] | yes |
| P11 | mixed fifo SLO-load, 8 cores | 0.78-0.88 | 0.85 [0.84-0.86] | yes |
| P11 | mixed fifo SLO-load by cores (2, 4, 6, 8) | rising (earlier class: 0.57, 0.73, 0.79 on 2/4/6) | 2: 0.53, 4: 0.73, 6: 0.81, 8: 0.85 | yes |
| P11 | mixed hinted/fifo SLO-load gain by cores | shrinks 2 -> 8 | 2: 1.43, 4: 1.17, 6: 1.11, 8: 1.07 | yes |
| P12 | class skewed vs balanced (per core, stealing): fifo | lower | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.01) | **NO** |
| P12 | class skewed vs balanced (per core, stealing): prio | lower | tie (1.01, 1.00, 1.01, 1.01, 1.01, 1.01) | **NO** |
| P12 | class skewed vs balanced (per core, stealing): prio_edf | lower | tie (1.01, 1.00, 1.01, 1.01, 1.01, 1.01) | **NO** |
| P12 | class skewed vs balanced (per core, stealing): hinted | lower | tie (1.01, 1.00, 1.01, 1.01, 1.01, 1.01) | **NO** |
| P12 | class skewed vs balanced (per core, stealing): edf | lower | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.01) | **NO** |
| P12 | class skewed vs balanced (per core, stealing): prio+cap | lower | tie (1.01, 1.01, 1.01, 1.01, 1.01, 1.00) | **NO** |
| P12 | class skewed vs balanced (per core, stealing): prio_edf+cap | lower | tie (1.01, 1.01, 1.01, 1.01, 1.01, 1.00) | **NO** |
| P12 | class skewed vs balanced (per core, stealing): hinted+cap | lower | tie (1.01, 1.01, 1.01, 1.01, 1.01, 1.00) | **NO** |
| P12 | class skewed vs balanced (per core, stealing): edf+cap | lower | tie (1.00, 1.00, 0.99, 1.00, 1.01, 1.01) | **NO** |
| P12 | class skewed vs balanced (per core, stealing): prio+promote | lower | tie (1.00, 1.00, 0.99, 1.00, 0.99, 0.99) | **NO** |
| P12 | class skewed vs balanced (per core, stealing): prio_edf+promote | lower | tie (1.00, 1.00, 0.99, 1.00, 0.99, 0.99) | **NO** |
| P12 | class skewed vs balanced (per core, stealing): hinted+promote | lower | tie (1.00, 1.00, 0.99, 1.00, 0.99, 0.99) | **NO** |
| P12 | class hinted/fifo gain, skewed vs balanced (per core) | smaller when skewed | 1.25 vs 1.25 | **NO** |
| P15 | A/A class: fifo = edf | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A class: fifo = edf+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.01, 1.00) | yes |
| P15 | A/A class: edf = edf+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.01, 1.00) | yes |
| P15 | A/A class: prio = prio_edf | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A class: prio = hinted | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A class: prio_edf = hinted | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A class: prio+cap = prio_edf+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A class: prio+cap = hinted+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A class: prio_edf+cap = hinted+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A class: prio+promote = prio_edf+promote | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A class: prio+promote = hinted+promote | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A class: prio_edf+promote = hinted+promote | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A class cores2: fifo = edf | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A class cores2: prio = prio_edf | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A class cores2: prio = hinted | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A class cores2: prio_edf = hinted | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A class cores6: fifo = edf | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A class cores6: prio = prio_edf | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A class cores6: prio = hinted | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A class cores6: prio_edf = hinted | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A class cores8: fifo = edf | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A class cores8: prio = prio_edf | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A class cores8: prio = hinted | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A class cores8: prio_edf = hinted | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A class skew: fifo = edf | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A class skew: fifo = edf+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.01, 1.00) | yes |
| P15 | A/A class skew: edf = edf+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.01, 1.00) | yes |
| P15 | A/A class skew: prio = prio_edf | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A class skew: prio = hinted | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A class skew: prio_edf = hinted | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A class skew: prio+cap = prio_edf+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A class skew: prio+cap = hinted+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A class skew: prio_edf+cap = hinted+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A class skew: prio+promote = prio_edf+promote | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A class skew: prio+promote = hinted+promote | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A class skew: prio_edf+promote = hinted+promote | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A mixed: prio_edf = hinted | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A mixed: prio_edf+cap = hinted+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A mixed: prio_edf+promote = hinted+promote | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A mixed cores2: prio_edf = hinted | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A mixed cores6: prio_edf = hinted | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A mixed cores8: prio_edf = hinted | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A deadlines: fifo = prio | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A deadlines: fifo = prio+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A deadlines: prio = prio+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A deadlines: prio_edf = hinted | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A deadlines: prio_edf = edf | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A deadlines: hinted = edf | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A deadlines: prio_edf+cap = hinted+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A deadlines: prio_edf+cap = edf+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A deadlines: hinted+cap = edf+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration: fifo = prio | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration: fifo = prio_edf | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration: fifo = edf | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration: fifo = prio+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration: fifo = prio_edf+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration: fifo = edf+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration: fifo = prio+promote | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration: fifo = prio_edf+promote | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration: prio = prio_edf | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration: prio = edf | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration: prio = prio+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration: prio = prio_edf+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration: prio = edf+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration: prio = prio+promote | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration: prio = prio_edf+promote | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration: prio_edf = edf | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration: prio_edf = prio+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration: prio_edf = prio_edf+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration: prio_edf = edf+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration: prio_edf = prio+promote | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration: prio_edf = prio_edf+promote | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration: edf = prio+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration: edf = prio_edf+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration: edf = edf+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration: edf = prio+promote | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration: edf = prio_edf+promote | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration: prio+cap = prio_edf+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration: prio+cap = edf+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration: prio+cap = prio+promote | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration: prio+cap = prio_edf+promote | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration: prio_edf+cap = edf+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration: prio_edf+cap = prio+promote | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration: prio_edf+cap = prio_edf+promote | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration: edf+cap = prio+promote | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration: edf+cap = prio_edf+promote | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration: prio+promote = prio_edf+promote | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration-mislabeled: fifo = prio | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration-mislabeled: fifo = prio_edf | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration-mislabeled: fifo = edf | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration-mislabeled: fifo = prio+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration-mislabeled: fifo = prio_edf+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration-mislabeled: fifo = edf+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration-mislabeled: fifo = prio+promote | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration-mislabeled: fifo = prio_edf+promote | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration-mislabeled: prio = prio_edf | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration-mislabeled: prio = edf | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration-mislabeled: prio = prio+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration-mislabeled: prio = prio_edf+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration-mislabeled: prio = edf+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration-mislabeled: prio = prio+promote | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration-mislabeled: prio = prio_edf+promote | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration-mislabeled: prio_edf = edf | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration-mislabeled: prio_edf = prio+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration-mislabeled: prio_edf = prio_edf+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration-mislabeled: prio_edf = edf+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration-mislabeled: prio_edf = prio+promote | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration-mislabeled: prio_edf = prio_edf+promote | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration-mislabeled: edf = prio+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration-mislabeled: edf = prio_edf+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration-mislabeled: edf = edf+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration-mislabeled: edf = prio+promote | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration-mislabeled: edf = prio_edf+promote | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration-mislabeled: prio+cap = prio_edf+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration-mislabeled: prio+cap = edf+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration-mislabeled: prio+cap = prio+promote | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration-mislabeled: prio+cap = prio_edf+promote | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration-mislabeled: prio_edf+cap = edf+cap | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration-mislabeled: prio_edf+cap = prio+promote | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration-mislabeled: prio_edf+cap = prio_edf+promote | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration-mislabeled: edf+cap = prio+promote | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration-mislabeled: edf+cap = prio_edf+promote | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |
| P15 | A/A duration-mislabeled: prio+promote = prio_edf+promote | tie | tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.00) | yes |

## SLO-load per configuration

Median [min-max] over seeds 1, 2, 3 and paths 15 / 25 us; binding kind (majority).

### class, base (4 cores, pooled)

| configuration | path 15 us | path 25 us | SLO-load | binding |
|---|---|---|---|---|
| fifo | 0.74, 0.75, 0.74 | 0.72, 0.72, 0.72 | 0.73 [0.72-0.75] | short |
| prio | 0.86, 0.86, 0.86 | 0.86, 0.86, 0.86 | 0.86 [0.86-0.86] | batch |
| prio_edf | 0.86, 0.86, 0.86 | 0.86, 0.86, 0.86 | 0.86 [0.86-0.86] | batch |
| hinted | 0.86, 0.86, 0.86 | 0.86, 0.86, 0.86 | 0.86 [0.86-0.86] | batch |
| edf | 0.74, 0.75, 0.74 | 0.72, 0.72, 0.72 | 0.73 [0.72-0.75] | short |
| fifo+rx | not modelled (= fifo) | | | |
| prio+rx | not modelled (= prio) | | | |
| prio_edf+rx | not modelled (= prio_edf) | | | |
| hinted+rx | not modelled (= hinted) | | | |
| edf+rx | not modelled (= edf) | | | |
| prio+cap | 0.86, 0.86, 0.86 | 0.86, 0.86, 0.86 | 0.86 [0.86-0.86] | batch |
| prio_edf+cap | 0.86, 0.86, 0.86 | 0.86, 0.86, 0.86 | 0.86 [0.86-0.86] | batch |
| hinted+cap | 0.86, 0.86, 0.86 | 0.86, 0.86, 0.86 | 0.86 [0.86-0.86] | batch |
| edf+cap | 0.74, 0.75, 0.75 | 0.72, 0.72, 0.72 | 0.73 [0.72-0.75] | short |
| prio+promote | 0.92, 0.92, 0.92 | 0.92, 0.92, 0.92 | 0.92 [0.92-0.92] | short |
| prio_edf+promote | 0.92, 0.92, 0.92 | 0.92, 0.92, 0.92 | 0.92 [0.92-0.92] | short |
| hinted+promote | 0.92, 0.92, 0.92 | 0.92, 0.92, 0.92 | 0.92 [0.92-0.92] | short |

### class, cores2a (2 cores, pooled)

| configuration | path 15 us | path 25 us | SLO-load | binding |
|---|---|---|---|---|
| fifo | 0.55, 0.54, 0.54 | 0.50, 0.50, 0.50 | 0.52 [0.50-0.55] | short |
| hinted | 0.76, 0.75, 0.75 | 0.76, 0.75, 0.75 | 0.75 [0.75-0.76] | batch |

### class, cores2 (2 cores, pooled)

| configuration | path 15 us | path 25 us | SLO-load | binding |
|---|---|---|---|---|
| fifo | 0.55, 0.54, 0.54 | 0.50, 0.50, 0.50 | 0.52 [0.50-0.55] | short |
| prio | 0.76, 0.75, 0.75 | 0.76, 0.75, 0.75 | 0.75 [0.75-0.76] | batch |
| prio_edf | 0.76, 0.75, 0.75 | 0.76, 0.75, 0.75 | 0.75 [0.75-0.76] | batch |
| hinted | 0.76, 0.75, 0.75 | 0.76, 0.75, 0.75 | 0.75 [0.75-0.76] | batch |
| edf | 0.55, 0.54, 0.54 | 0.50, 0.50, 0.50 | 0.52 [0.50-0.55] | short |
| fifo+rx | not modelled (= fifo) | | | |
| prio+rx | not modelled (= prio) | | | |
| prio_edf+rx | not modelled (= prio_edf) | | | |
| hinted+rx | not modelled (= hinted) | | | |
| edf+rx | not modelled (= edf) | | | |

### class, cores6 (6 cores, pooled)

| configuration | path 15 us | path 25 us | SLO-load | binding |
|---|---|---|---|---|
| fifo | 0.82, 0.82, 0.82 | 0.80, 0.80, 0.80 | 0.81 [0.80-0.82] | short |
| prio | 0.90, 0.90, 0.90 | 0.90, 0.89, 0.90 | 0.90 [0.89-0.90] | batch |
| prio_edf | 0.90, 0.90, 0.90 | 0.90, 0.89, 0.90 | 0.90 [0.89-0.90] | batch |
| hinted | 0.90, 0.90, 0.90 | 0.90, 0.89, 0.90 | 0.90 [0.89-0.90] | batch |
| edf | 0.82, 0.82, 0.82 | 0.80, 0.80, 0.80 | 0.81 [0.80-0.82] | short |
| fifo+rx | not modelled (= fifo) | | | |
| prio+rx | not modelled (= prio) | | | |
| prio_edf+rx | not modelled (= prio_edf) | | | |
| hinted+rx | not modelled (= hinted) | | | |
| edf+rx | not modelled (= edf) | | | |

### class, cores8a (8 cores, pooled)

| configuration | path 15 us | path 25 us | SLO-load | binding |
|---|---|---|---|---|
| fifo | 0.86, 0.86, 0.86 | 0.85, 0.84, 0.85 | 0.85 [0.84-0.86] | short |
| hinted | 0.93, 0.92, 0.92 | 0.92, 0.92, 0.92 | 0.92 [0.92-0.93] | batch |

### class, cores8 (8 cores, pooled)

| configuration | path 15 us | path 25 us | SLO-load | binding |
|---|---|---|---|---|
| fifo | 0.86, 0.86, 0.86 | 0.85, 0.84, 0.85 | 0.85 [0.84-0.86] | short |
| prio | 0.93, 0.92, 0.92 | 0.92, 0.92, 0.92 | 0.92 [0.92-0.93] | batch |
| prio_edf | 0.93, 0.92, 0.92 | 0.92, 0.92, 0.92 | 0.92 [0.92-0.93] | batch |
| hinted | 0.93, 0.92, 0.92 | 0.92, 0.92, 0.92 | 0.92 [0.92-0.93] | batch |
| edf | 0.86, 0.86, 0.86 | 0.85, 0.84, 0.85 | 0.85 [0.84-0.86] | short |
| fifo+rx | not modelled (= fifo) | | | |
| prio+rx | not modelled (= prio) | | | |
| prio_edf+rx | not modelled (= prio_edf) | | | |
| hinted+rx | not modelled (= hinted) | | | |
| edf+rx | not modelled (= edf) | | | |

### class, skew (4 cores, percore, shares [0.4, 0.2, 0.2, 0.2])

| configuration | path 15 us | path 25 us | SLO-load | binding |
|---|---|---|---|---|
| fifo | 0.71, 0.70, 0.70 | 0.68, 0.68, 0.68 | 0.69 [0.68-0.71] | short |
| prio | 0.87, 0.87, 0.87 | 0.86, 0.87, 0.87 | 0.87 [0.86-0.87] | batch |
| prio_edf | 0.87, 0.87, 0.87 | 0.86, 0.87, 0.87 | 0.87 [0.86-0.87] | batch |
| hinted | 0.87, 0.87, 0.87 | 0.86, 0.87, 0.87 | 0.87 [0.86-0.87] | batch |
| edf | 0.71, 0.70, 0.70 | 0.68, 0.68, 0.68 | 0.69 [0.68-0.71] | short |
| fifo+rx | not modelled (= fifo) | | | |
| prio+rx | not modelled (= prio) | | | |
| prio_edf+rx | not modelled (= prio_edf) | | | |
| hinted+rx | not modelled (= hinted) | | | |
| edf+rx | not modelled (= edf) | | | |
| prio+cap | 0.87, 0.87, 0.87 | 0.87, 0.87, 0.86 | 0.87 [0.86-0.87] | batch |
| prio_edf+cap | 0.87, 0.87, 0.87 | 0.87, 0.87, 0.86 | 0.87 [0.86-0.87] | batch |
| hinted+cap | 0.87, 0.87, 0.87 | 0.87, 0.87, 0.86 | 0.87 [0.86-0.87] | batch |
| edf+cap | 0.71, 0.70, 0.71 | 0.68, 0.68, 0.68 | 0.69 [0.68-0.71] | short |
| prio+promote | 0.90, 0.89, 0.89 | 0.90, 0.89, 0.89 | 0.89 [0.89-0.90] | short |
| prio_edf+promote | 0.90, 0.89, 0.89 | 0.90, 0.89, 0.89 | 0.89 [0.89-0.90] | short |
| hinted+promote | 0.90, 0.89, 0.89 | 0.90, 0.89, 0.89 | 0.89 [0.89-0.90] | short |

### class, skew-balanced (4 cores, percore)

| configuration | path 15 us | path 25 us | SLO-load | binding |
|---|---|---|---|---|
| fifo | 0.71, 0.70, 0.70 | 0.68, 0.68, 0.67 | 0.69 [0.67-0.71] | short |
| prio | 0.86, 0.86, 0.86 | 0.86, 0.86, 0.86 | 0.86 [0.86-0.86] | batch |
| prio_edf | 0.86, 0.86, 0.86 | 0.86, 0.86, 0.86 | 0.86 [0.86-0.86] | batch |
| hinted | 0.86, 0.86, 0.86 | 0.86, 0.86, 0.86 | 0.86 [0.86-0.86] | batch |
| edf | 0.71, 0.70, 0.70 | 0.68, 0.68, 0.67 | 0.69 [0.67-0.71] | short |
| fifo+rx | not modelled (= fifo) | | | |
| prio+rx | not modelled (= prio) | | | |
| prio_edf+rx | not modelled (= prio_edf) | | | |
| hinted+rx | not modelled (= hinted) | | | |
| edf+rx | not modelled (= edf) | | | |
| prio+cap | 0.86, 0.86, 0.86 | 0.86, 0.86, 0.86 | 0.86 [0.86-0.86] | batch |
| prio_edf+cap | 0.86, 0.86, 0.86 | 0.86, 0.86, 0.86 | 0.86 [0.86-0.86] | batch |
| hinted+cap | 0.86, 0.86, 0.86 | 0.86, 0.86, 0.86 | 0.86 [0.86-0.86] | batch |
| edf+cap | 0.71, 0.71, 0.70 | 0.68, 0.68, 0.67 | 0.69 [0.67-0.71] | short |
| prio+promote | 0.90, 0.90, 0.90 | 0.90, 0.89, 0.90 | 0.90 [0.89-0.90] | short |
| prio_edf+promote | 0.90, 0.90, 0.90 | 0.90, 0.89, 0.90 | 0.90 [0.89-0.90] | short |
| hinted+promote | 0.90, 0.90, 0.90 | 0.90, 0.89, 0.90 | 0.90 [0.89-0.90] | short |

### mixed, base (4 cores, pooled)

| configuration | path 15 us | path 25 us | SLO-load | binding |
|---|---|---|---|---|
| fifo | 0.74, 0.75, 0.74 | 0.72, 0.72, 0.72 | 0.73 [0.72-0.75] | tight |
| prio | 0.85, 0.86, 0.86 | 0.85, 0.86, 0.86 | 0.86 [0.85-0.86] | batch |
| prio_edf | 0.85, 0.86, 0.86 | 0.85, 0.86, 0.86 | 0.86 [0.85-0.86] | batch |
| hinted | 0.85, 0.86, 0.86 | 0.85, 0.86, 0.86 | 0.86 [0.85-0.86] | batch |
| edf | 0.91, 0.92, 0.93 | 0.91, 0.92, 0.93 | 0.92 [0.91-0.93] | bulk |
| fifo+rx | not modelled (= fifo) | | | |
| prio+rx | not modelled (= prio) | | | |
| prio_edf+rx | not modelled (= prio_edf) | | | |
| hinted+rx | not modelled (= hinted) | | | |
| edf+rx | not modelled (= edf) | | | |
| prio+cap | 0.85, 0.86, 0.86 | 0.85, 0.86, 0.86 | 0.86 [0.85-0.86] | batch |
| prio_edf+cap | 0.85, 0.86, 0.86 | 0.85, 0.86, 0.86 | 0.86 [0.85-0.86] | batch |
| hinted+cap | 0.85, 0.86, 0.86 | 0.85, 0.86, 0.86 | 0.86 [0.85-0.86] | batch |
| edf+cap | 0.91, 0.92, 0.93 | 0.91, 0.92, 0.93 | 0.92 [0.91-0.93] | batch |
| prio+promote | 0.88, 0.89, 0.89 | 0.87, 0.88, 0.89 | 0.89 [0.87-0.89] | bulk |
| prio_edf+promote | 0.90, 0.91, 0.91 | 0.89, 0.91, 0.91 | 0.91 [0.89-0.91] | bulk |
| hinted+promote | 0.90, 0.91, 0.91 | 0.89, 0.91, 0.91 | 0.91 [0.89-0.91] | bulk |

### mixed, cores2a (2 cores, pooled)

| configuration | path 15 us | path 25 us | SLO-load | binding |
|---|---|---|---|---|
| fifo | 0.54, 0.56, 0.56 | 0.50, 0.51, 0.51 | 0.53 [0.50-0.56] | tight |
| hinted | 0.75, 0.76, 0.75 | 0.75, 0.76, 0.75 | 0.75 [0.75-0.76] | batch |

### mixed, cores2 (2 cores, pooled)

| configuration | path 15 us | path 25 us | SLO-load | binding |
|---|---|---|---|---|
| fifo | 0.54, 0.56, 0.56 | 0.50, 0.51, 0.51 | 0.53 [0.50-0.56] | tight |
| prio | 0.75, 0.76, 0.75 | 0.75, 0.76, 0.75 | 0.75 [0.75-0.76] | batch |
| prio_edf | 0.75, 0.76, 0.75 | 0.75, 0.76, 0.75 | 0.75 [0.75-0.76] | batch |
| hinted | 0.75, 0.76, 0.75 | 0.75, 0.76, 0.75 | 0.75 [0.75-0.76] | batch |
| edf | 0.85, 0.85, 0.86 | 0.84, 0.85, 0.85 | 0.85 [0.84-0.86] | bulk |
| fifo+rx | not modelled (= fifo) | | | |
| prio+rx | not modelled (= prio) | | | |
| prio_edf+rx | not modelled (= prio_edf) | | | |
| hinted+rx | not modelled (= hinted) | | | |
| edf+rx | not modelled (= edf) | | | |

### mixed, cores6 (6 cores, pooled)

| configuration | path 15 us | path 25 us | SLO-load | binding |
|---|---|---|---|---|
| fifo | 0.82, 0.82, 0.82 | 0.80, 0.80, 0.80 | 0.81 [0.80-0.82] | tight |
| prio | 0.89, 0.89, 0.90 | 0.89, 0.89, 0.90 | 0.89 [0.89-0.90] | batch |
| prio_edf | 0.89, 0.89, 0.90 | 0.89, 0.89, 0.90 | 0.89 [0.89-0.90] | batch |
| hinted | 0.89, 0.89, 0.90 | 0.89, 0.89, 0.90 | 0.89 [0.89-0.90] | batch |
| edf | 0.95, 0.94, 0.95 | 0.94, 0.94, 0.95 | 0.94 [0.94-0.95] | bulk |
| fifo+rx | not modelled (= fifo) | | | |
| prio+rx | not modelled (= prio) | | | |
| prio_edf+rx | not modelled (= prio_edf) | | | |
| hinted+rx | not modelled (= hinted) | | | |
| edf+rx | not modelled (= edf) | | | |

### mixed, cores8a (8 cores, pooled)

| configuration | path 15 us | path 25 us | SLO-load | binding |
|---|---|---|---|---|
| fifo | 0.86, 0.86, 0.86 | 0.84, 0.85, 0.85 | 0.85 [0.84-0.86] | tight |
| hinted | 0.92, 0.92, 0.92 | 0.92, 0.91, 0.92 | 0.92 [0.91-0.92] | batch |

### mixed, cores8 (8 cores, pooled)

| configuration | path 15 us | path 25 us | SLO-load | binding |
|---|---|---|---|---|
| fifo | 0.86, 0.86, 0.86 | 0.84, 0.85, 0.85 | 0.85 [0.84-0.86] | tight |
| prio | 0.92, 0.92, 0.92 | 0.92, 0.91, 0.92 | 0.92 [0.91-0.92] | batch |
| prio_edf | 0.92, 0.92, 0.92 | 0.92, 0.91, 0.92 | 0.92 [0.91-0.92] | batch |
| hinted | 0.92, 0.92, 0.92 | 0.92, 0.91, 0.92 | 0.92 [0.91-0.92] | batch |
| edf | 0.96, 0.95, 0.97 | 0.96, 0.95, 0.96 | 0.96 [0.95-0.97] | bulk |
| fifo+rx | not modelled (= fifo) | | | |
| prio+rx | not modelled (= prio) | | | |
| prio_edf+rx | not modelled (= prio_edf) | | | |
| hinted+rx | not modelled (= hinted) | | | |
| edf+rx | not modelled (= edf) | | | |

### deadlines, base (4 cores, pooled)

| configuration | path 15 us | path 25 us | SLO-load | binding |
|---|---|---|---|---|
| fifo | 0.79, 0.79, 0.79 | 0.69, 0.69, 0.69 | 0.74 [0.69-0.79] | tight |
| prio | 0.79, 0.79, 0.79 | 0.69, 0.69, 0.69 | 0.74 [0.69-0.79] | tight |
| prio_edf | 0.98, 0.98, 0.98 | 0.98, 0.98, 0.98 | 0.98 [0.98-0.98] | tight |
| hinted | 0.98, 0.98, 0.98 | 0.98, 0.98, 0.98 | 0.98 [0.98-0.98] | tight |
| edf | 0.98, 0.98, 0.98 | 0.98, 0.98, 0.98 | 0.98 [0.98-0.98] | tight |
| fifo+rx | not modelled (= fifo) | | | |
| prio+rx | not modelled (= prio) | | | |
| prio_edf+rx | not modelled (= prio_edf) | | | |
| hinted+rx | not modelled (= hinted) | | | |
| edf+rx | not modelled (= edf) | | | |
| prio+cap | 0.79, 0.79, 0.79 | 0.69, 0.69, 0.69 | 0.74 [0.69-0.79] | tight |
| prio_edf+cap | 0.98, 0.98, 0.98 | 0.98, 0.98, 0.98 | 0.98 [0.98-0.98] | tight |
| hinted+cap | 0.98, 0.98, 0.98 | 0.98, 0.98, 0.98 | 0.98 [0.98-0.98] | tight |
| edf+cap | 0.98, 0.98, 0.98 | 0.98, 0.98, 0.98 | 0.98 [0.98-0.98] | tight |

### duration, base (4 cores, pooled)

| configuration | path 15 us | path 25 us | SLO-load | binding |
|---|---|---|---|---|
| fifo | 0.77, 0.77, 0.76 | 0.74, 0.75, 0.74 | 0.76 [0.74-0.77] | short |
| prio | 0.77, 0.77, 0.76 | 0.74, 0.75, 0.74 | 0.76 [0.74-0.77] | short |
| prio_edf | 0.77, 0.77, 0.76 | 0.74, 0.75, 0.74 | 0.76 [0.74-0.77] | short |
| hinted | 0.93, 0.94, 0.94 | 0.93, 0.94, 0.94 | 0.94 [0.93-0.94] | long |
| edf | 0.77, 0.77, 0.76 | 0.74, 0.75, 0.74 | 0.76 [0.74-0.77] | short |
| fifo+rx | not modelled (= fifo) | | | |
| prio+rx | not modelled (= prio) | | | |
| prio_edf+rx | not modelled (= prio_edf) | | | |
| hinted+rx | not modelled (= hinted) | | | |
| edf+rx | not modelled (= edf) | | | |
| prio+cap | 0.77, 0.77, 0.76 | 0.74, 0.75, 0.74 | 0.76 [0.74-0.77] | short |
| prio_edf+cap | 0.77, 0.77, 0.76 | 0.74, 0.75, 0.74 | 0.76 [0.74-0.77] | short |
| hinted+cap | 0.93, 0.94, 0.94 | 0.93, 0.94, 0.94 | 0.94 [0.93-0.94] | long |
| edf+cap | 0.77, 0.77, 0.76 | 0.74, 0.75, 0.74 | 0.76 [0.74-0.77] | short |
| prio+promote | 0.77, 0.77, 0.76 | 0.74, 0.75, 0.74 | 0.76 [0.74-0.77] | short |
| prio_edf+promote | 0.77, 0.77, 0.76 | 0.74, 0.75, 0.74 | 0.76 [0.74-0.77] | short |
| hinted+promote | 0.93, 0.94, 0.94 | 0.93, 0.94, 0.94 | 0.94 [0.93-0.94] | long |

### duration-mislabeled, base (4 cores, pooled)

| configuration | path 15 us | path 25 us | SLO-load | binding |
|---|---|---|---|---|
| fifo | 0.76, 0.77, 0.77 | 0.74, 0.74, 0.74 | 0.75 [0.74-0.77] | short |
| prio | 0.76, 0.77, 0.77 | 0.74, 0.74, 0.74 | 0.75 [0.74-0.77] | short |
| prio_edf | 0.76, 0.77, 0.77 | 0.74, 0.74, 0.74 | 0.75 [0.74-0.77] | short |
| hinted | 0.93, 0.93, 0.93 | 0.93, 0.92, 0.93 | 0.93 [0.92-0.93] | long |
| edf | 0.76, 0.77, 0.77 | 0.74, 0.74, 0.74 | 0.75 [0.74-0.77] | short |
| fifo+rx | not modelled (= fifo) | | | |
| prio+rx | not modelled (= prio) | | | |
| prio_edf+rx | not modelled (= prio_edf) | | | |
| hinted+rx | not modelled (= hinted) | | | |
| edf+rx | not modelled (= edf) | | | |
| prio+cap | 0.76, 0.77, 0.77 | 0.74, 0.74, 0.74 | 0.75 [0.74-0.77] | short |
| prio_edf+cap | 0.76, 0.77, 0.77 | 0.74, 0.74, 0.74 | 0.75 [0.74-0.77] | short |
| hinted+cap | 0.93, 0.93, 0.93 | 0.93, 0.92, 0.93 | 0.93 [0.92-0.93] | long |
| edf+cap | 0.76, 0.77, 0.77 | 0.74, 0.74, 0.74 | 0.75 [0.74-0.77] | short |
| prio+promote | 0.76, 0.77, 0.77 | 0.74, 0.74, 0.74 | 0.75 [0.74-0.77] | short |
| prio_edf+promote | 0.76, 0.77, 0.77 | 0.74, 0.74, 0.74 | 0.75 [0.74-0.77] | short |
| hinted+promote | 0.93, 0.93, 0.93 | 0.93, 0.92, 0.93 | 0.93 [0.92-0.93] | long |

## Per kind at rho 0.8, 0.85, 0.9

Median over seeds; latencies with a 20 us path: p99 / mean / max, and the runqueue wait mean / max (us).

### class (pooled)

| configuration | rho | short (SLO 100) | long (SLO 550) | batch (SLO 550) |
|---|---|---|---|---|
| fifo | 0.80 | 130 / 41 / 275; 16 / 250 | 174 / 86 / 316; 16 / 245 | 174 / 86 / 316; 16 / 246 |
| fifo | 0.85 | 166 / 49 / 346; 24 / 320 | 210 / 94 / 385; 24 / 314 | 211 / 94 / 388; 24 / 318 |
| fifo | 0.90 | 244 / 66 / 446; 41 / 420 | 287 / 111 / 481; 40 / 410 | 287 / 111 / 488; 41 / 418 |
| prio | 0.80 | 66 / 32 / 74; 7 / 49 | 136 / 82 / 228; 12 / 158 | 350 / 103 / 795; 32 / 725 |
| prio | 0.85 | 68 / 34 / 75; 9 / 50 | 145 / 86 / 245; 16 / 175 | 494 / 125 / 1019; 55 / 949 |
| prio | 0.90 | 69 / 36 / 75; 11 / 50 | 157 / 91 / 272; 20 / 202 | 778 / 176 / 1479; 106 / 1409 |
| prio_edf | 0.80 | 66 / 32 / 74; 7 / 49 | 136 / 82 / 228; 12 / 158 | 350 / 103 / 795; 32 / 725 |
| prio_edf | 0.85 | 68 / 34 / 75; 9 / 50 | 145 / 86 / 245; 16 / 175 | 494 / 125 / 1019; 55 / 949 |
| prio_edf | 0.90 | 69 / 36 / 75; 11 / 50 | 157 / 91 / 272; 20 / 202 | 778 / 176 / 1479; 106 / 1409 |
| hinted | 0.80 | 66 / 32 / 74; 7 / 49 | 136 / 82 / 228; 12 / 158 | 350 / 103 / 795; 32 / 725 |
| hinted | 0.85 | 68 / 34 / 75; 9 / 50 | 145 / 86 / 245; 16 / 175 | 494 / 125 / 1019; 55 / 949 |
| hinted | 0.90 | 69 / 36 / 75; 11 / 50 | 157 / 91 / 272; 20 / 202 | 778 / 176 / 1479; 106 / 1409 |
| edf | 0.80 | 130 / 41 / 275; 16 / 250 | 174 / 86 / 316; 16 / 245 | 174 / 86 / 316; 16 / 246 |
| edf | 0.85 | 166 / 49 / 346; 24 / 320 | 210 / 94 / 385; 24 / 314 | 211 / 94 / 388; 24 / 318 |
| edf | 0.90 | 244 / 66 / 446; 41 / 420 | 287 / 111 / 481; 40 / 410 | 287 / 111 / 488; 41 / 418 |
| prio+cap | 0.80 | 66 / 32 / 93; 7 / 68 | 136 / 82 / 248; 12 / 178 | 350 / 103 / 603; 32 / 533 |
| prio+cap | 0.85 | 68 / 34 / 121; 9 / 96 | 148 / 86 / 378; 16 / 308 | 495 / 125 / 616; 54 / 546 |
| prio+cap | 0.90 | 70 / 36 / 193; 11 / 168 | 211 / 93 / 572; 23 / 502 | 582 / 170 / 625; 100 / 555 |
| prio_edf+cap | 0.80 | 66 / 32 / 93; 7 / 68 | 136 / 82 / 248; 12 / 178 | 350 / 103 / 603; 32 / 533 |
| prio_edf+cap | 0.85 | 68 / 34 / 121; 9 / 96 | 148 / 86 / 378; 16 / 308 | 495 / 125 / 616; 54 / 546 |
| prio_edf+cap | 0.90 | 70 / 36 / 193; 11 / 168 | 211 / 93 / 572; 23 / 502 | 582 / 170 / 625; 100 / 555 |
| hinted+cap | 0.80 | 66 / 32 / 93; 7 / 68 | 136 / 82 / 248; 12 / 178 | 350 / 103 / 603; 32 / 533 |
| hinted+cap | 0.85 | 68 / 34 / 121; 9 / 96 | 148 / 86 / 378; 16 / 308 | 495 / 125 / 616; 54 / 546 |
| hinted+cap | 0.90 | 70 / 36 / 193; 11 / 168 | 211 / 93 / 572; 23 / 502 | 582 / 170 / 625; 100 / 555 |
| edf+cap | 0.80 | 124 / 41 / 169; 15 / 143 | 175 / 86 / 353; 16 / 282 | 174 / 86 / 341; 16 / 271 |
| edf+cap | 0.85 | 140 / 48 / 169; 23 / 143 | 219 / 94 / 421; 24 / 351 | 220 / 94 / 417; 24 / 347 |
| edf+cap | 0.90 | 155 / 61 / 170; 36 / 144 | 313 / 112 / 569; 41 / 499 | 313 / 112 / 551; 42 / 481 |
| prio+promote | 0.80 | 66 / 32 / 77; 7 / 52 | 142 / 83 / 347; 12 / 277 | 330 / 102 / 387; 31 / 316 |
| prio+promote | 0.85 | 68 / 34 / 151; 9 / 125 | 188 / 88 / 363; 18 / 293 | 358 / 121 / 586; 51 / 515 |
| prio+promote | 0.90 | 70 / 37 / 403; 12 / 378 | 321 / 100 / 441; 30 / 371 | 377 / 156 / 602; 86 / 532 |
| prio_edf+promote | 0.80 | 66 / 32 / 77; 7 / 52 | 142 / 83 / 347; 12 / 277 | 330 / 102 / 387; 31 / 316 |
| prio_edf+promote | 0.85 | 68 / 34 / 151; 9 / 125 | 188 / 88 / 363; 18 / 293 | 358 / 121 / 586; 51 / 515 |
| prio_edf+promote | 0.90 | 70 / 37 / 403; 12 / 378 | 321 / 100 / 441; 30 / 371 | 377 / 156 / 602; 86 / 532 |
| hinted+promote | 0.80 | 66 / 32 / 77; 7 / 52 | 142 / 83 / 347; 12 / 277 | 330 / 102 / 387; 31 / 316 |
| hinted+promote | 0.85 | 68 / 34 / 151; 9 / 125 | 188 / 88 / 363; 18 / 293 | 358 / 121 / 586; 51 / 515 |
| hinted+promote | 0.90 | 70 / 37 / 403; 12 / 378 | 321 / 100 / 441; 30 / 371 | 377 / 156 / 602; 86 / 532 |

### mixed (pooled)

| configuration | rho | tight (SLO 100) | loose (SLO 500) | bulk (SLO 300) | batch (SLO 550) |
|---|---|---|---|---|---|
| fifo | 0.80 | 130 / 41 / 258; 16 / 233 | 130 / 41 / 278; 16 / 253 | 175 / 86 / 307; 16 / 237 | 175 / 86 / 293; 16 / 223 |
| fifo | 0.85 | 168 / 49 / 323; 24 / 298 | 167 / 50 / 317; 24 / 292 | 212 / 94 / 359; 24 / 289 | 211 / 94 / 343; 24 / 273 |
| fifo | 0.90 | 251 / 67 / 437; 42 / 412 | 250 / 67 / 444; 41 / 418 | 295 / 112 / 488; 41 / 418 | 295 / 112 / 474; 42 / 404 |
| prio | 0.80 | 66 / 32 / 75; 7 / 49 | 66 / 32 / 75; 7 / 50 | 135 / 82 / 230; 12 / 160 | 351 / 103 / 732; 33 / 662 |
| prio | 0.85 | 68 / 34 / 74; 9 / 49 | 68 / 34 / 75; 9 / 49 | 144 / 86 / 278; 16 / 208 | 491 / 126 / 1137; 56 / 1067 |
| prio | 0.90 | 69 / 36 / 75; 11 / 49 | 69 / 36 / 76; 11 / 50 | 156 / 91 / 285; 21 / 215 | 798 / 179 / 1570; 109 / 1500 |
| prio_edf | 0.80 | 65 / 30 / 75; 5 / 49 | 69 / 32 / 81; 7 / 55 | 135 / 82 / 230; 12 / 160 | 351 / 103 / 732; 33 / 662 |
| prio_edf | 0.85 | 68 / 32 / 74; 7 / 49 | 71 / 35 / 82; 9 / 56 | 144 / 86 / 278; 16 / 208 | 491 / 126 / 1137; 56 / 1067 |
| prio_edf | 0.90 | 69 / 34 / 75; 9 / 49 | 72 / 37 / 83; 12 / 58 | 156 / 91 / 285; 21 / 215 | 798 / 179 / 1570; 109 / 1500 |
| hinted | 0.80 | 65 / 30 / 75; 5 / 49 | 69 / 32 / 81; 7 / 55 | 135 / 82 / 230; 12 / 160 | 351 / 103 / 732; 33 / 662 |
| hinted | 0.85 | 68 / 32 / 74; 7 / 49 | 71 / 35 / 82; 9 / 56 | 144 / 86 / 278; 16 / 208 | 491 / 126 / 1137; 56 / 1067 |
| hinted | 0.90 | 69 / 34 / 75; 9 / 49 | 72 / 37 / 83; 12 / 58 | 156 / 91 / 285; 21 / 215 | 798 / 179 / 1570; 109 / 1500 |
| edf | 0.80 | 54 / 29 / 73; 4 / 48 | 223 / 48 / 366; 22 / 341 | 115 / 76 / 209; 6 / 139 | 311 / 105 / 454; 34 / 384 |
| edf | 0.85 | 55 / 30 / 73; 4 / 48 | 277 / 62 / 455; 37 / 429 | 131 / 78 / 289; 8 / 219 | 368 / 124 / 532; 54 / 462 |
| edf | 0.90 | 57 / 30 / 169; 5 / 144 | 360 / 92 / 568; 67 / 543 | 205 / 84 / 404; 14 / 334 | 453 / 162 / 655; 92 / 585 |
| prio+cap | 0.80 | 66 / 32 / 75; 7 / 49 | 66 / 32 / 75; 7 / 50 | 135 / 82 / 230; 12 / 160 | 352 / 103 / 613; 33 / 543 |
| prio+cap | 0.85 | 68 / 34 / 146; 9 / 121 | 68 / 34 / 149; 9 / 124 | 149 / 86 / 347; 16 / 277 | 492 / 125 / 616; 55 / 546 |
| prio+cap | 0.90 | 70 / 37 / 546; 12 / 520 | 70 / 37 / 544; 12 / 518 | 216 / 94 / 440; 23 / 370 | 585 / 174 / 629; 103 / 559 |
| prio_edf+cap | 0.80 | 65 / 30 / 75; 5 / 49 | 69 / 32 / 81; 7 / 56 | 135 / 82 / 230; 12 / 160 | 352 / 103 / 613; 33 / 543 |
| prio_edf+cap | 0.85 | 68 / 32 / 111; 7 / 85 | 71 / 35 / 192; 9 / 167 | 149 / 86 / 347; 16 / 277 | 492 / 125 / 616; 55 / 546 |
| prio_edf+cap | 0.90 | 69 / 34 / 538; 9 / 513 | 74 / 38 / 550; 13 / 525 | 216 / 94 / 440; 23 / 370 | 585 / 174 / 629; 103 / 559 |
| hinted+cap | 0.80 | 65 / 30 / 75; 5 / 49 | 69 / 32 / 81; 7 / 56 | 135 / 82 / 230; 12 / 160 | 352 / 103 / 613; 33 / 543 |
| hinted+cap | 0.85 | 68 / 32 / 111; 7 / 85 | 71 / 35 / 192; 9 / 167 | 149 / 86 / 347; 16 / 277 | 492 / 125 / 616; 55 / 546 |
| hinted+cap | 0.90 | 69 / 34 / 538; 9 / 513 | 74 / 38 / 550; 13 / 525 | 216 / 94 / 440; 23 / 370 | 585 / 174 / 629; 103 / 559 |
| edf+cap | 0.80 | 54 / 29 / 73; 4 / 48 | 223 / 48 / 366; 22 / 341 | 115 / 76 / 209; 6 / 139 | 311 / 105 / 454; 34 / 384 |
| edf+cap | 0.85 | 55 / 30 / 73; 4 / 48 | 277 / 62 / 455; 37 / 429 | 131 / 78 / 289; 8 / 219 | 368 / 124 / 532; 54 / 462 |
| edf+cap | 0.90 | 57 / 31 / 525; 5 / 500 | 360 / 92 / 556; 67 / 530 | 205 / 84 / 435; 14 / 365 | 453 / 162 / 608; 92 / 538 |
| prio+promote | 0.80 | 66 / 32 / 75; 7 / 49 | 66 / 32 / 75; 7 / 50 | 143 / 83 / 330; 12 / 260 | 329 / 102 / 397; 32 / 327 |
| prio+promote | 0.85 | 68 / 34 / 143; 9 / 118 | 68 / 34 / 154; 9 / 129 | 189 / 88 / 353; 18 / 283 | 358 / 121 / 582; 51 / 511 |
| prio+promote | 0.90 | 70 / 37 / 415; 12 / 390 | 70 / 37 / 422; 12 / 396 | 322 / 101 / 459; 31 / 388 | 379 / 159 / 603; 89 / 533 |
| prio_edf+promote | 0.80 | 65 / 30 / 75; 5 / 49 | 69 / 32 / 81; 7 / 55 | 139 / 82 / 263; 12 / 193 | 345 / 102 / 507; 32 / 437 |
| prio_edf+promote | 0.85 | 68 / 32 / 94; 7 / 69 | 71 / 35 / 163; 9 / 138 | 165 / 87 / 345; 17 / 275 | 405 / 123 / 600; 53 / 530 |
| prio_edf+promote | 0.90 | 69 / 34 / 188; 9 / 162 | 73 / 38 / 545; 13 / 520 | 256 / 98 / 435; 27 / 364 | 505 / 166 / 676; 95 / 606 |
| hinted+promote | 0.80 | 65 / 30 / 75; 5 / 49 | 69 / 32 / 81; 7 / 55 | 139 / 82 / 263; 12 / 193 | 345 / 102 / 507; 32 / 437 |
| hinted+promote | 0.85 | 68 / 32 / 94; 7 / 69 | 71 / 35 / 163; 9 / 138 | 165 / 87 / 345; 17 / 275 | 405 / 123 / 600; 53 / 530 |
| hinted+promote | 0.90 | 69 / 34 / 188; 9 / 162 | 73 / 38 / 545; 13 / 520 | 256 / 98 / 435; 27 / 364 | 505 / 166 / 676; 95 / 606 |

### deadlines (pooled)

| configuration | rho | tight (SLO 50) | loose (SLO 500) |
|---|---|---|---|
| fifo | 0.80 | 55 / 34 / 99; 4 / 68 | 55 / 34 / 102; 4 / 71 |
| fifo | 0.85 | 65 / 36 / 119; 6 / 89 | 65 / 36 / 121; 6 / 91 |
| fifo | 0.90 | 86 / 41 / 156; 10 / 126 | 86 / 41 / 160; 10 / 130 |
| prio | 0.80 | 55 / 34 / 99; 4 / 68 | 55 / 34 / 102; 4 / 71 |
| prio | 0.85 | 65 / 36 / 119; 6 / 89 | 65 / 36 / 121; 6 / 91 |
| prio | 0.90 | 86 / 41 / 156; 10 / 126 | 86 / 41 / 160; 10 / 130 |
| prio_edf | 0.80 | 37 / 31 / 43; 1 / 13 | 61 / 35 / 109; 5 / 79 |
| prio_edf | 0.85 | 37 / 32 / 43; 1 / 13 | 73 / 37 / 136; 7 / 106 |
| prio_edf | 0.90 | 37 / 32 / 45; 2 / 14 | 99 / 43 / 185; 13 / 155 |
| hinted | 0.80 | 37 / 31 / 43; 1 / 13 | 61 / 35 / 109; 5 / 79 |
| hinted | 0.85 | 37 / 32 / 43; 1 / 13 | 73 / 37 / 136; 7 / 106 |
| hinted | 0.90 | 37 / 32 / 45; 2 / 14 | 99 / 43 / 185; 13 / 155 |
| edf | 0.80 | 37 / 31 / 43; 1 / 13 | 61 / 35 / 109; 5 / 79 |
| edf | 0.85 | 37 / 32 / 43; 1 / 13 | 73 / 37 / 136; 7 / 106 |
| edf | 0.90 | 37 / 32 / 45; 2 / 14 | 99 / 43 / 185; 13 / 155 |
| prio+cap | 0.80 | 55 / 34 / 99; 4 / 68 | 55 / 34 / 102; 4 / 71 |
| prio+cap | 0.85 | 65 / 36 / 119; 6 / 89 | 65 / 36 / 121; 6 / 91 |
| prio+cap | 0.90 | 86 / 41 / 156; 10 / 126 | 86 / 41 / 160; 10 / 130 |
| prio_edf+cap | 0.80 | 37 / 31 / 43; 1 / 13 | 61 / 35 / 109; 5 / 79 |
| prio_edf+cap | 0.85 | 37 / 32 / 43; 1 / 13 | 73 / 37 / 136; 7 / 106 |
| prio_edf+cap | 0.90 | 37 / 32 / 45; 2 / 14 | 99 / 43 / 185; 13 / 155 |
| hinted+cap | 0.80 | 37 / 31 / 43; 1 / 13 | 61 / 35 / 109; 5 / 79 |
| hinted+cap | 0.85 | 37 / 32 / 43; 1 / 13 | 73 / 37 / 136; 7 / 106 |
| hinted+cap | 0.90 | 37 / 32 / 45; 2 / 14 | 99 / 43 / 185; 13 / 155 |
| edf+cap | 0.80 | 37 / 31 / 43; 1 / 13 | 61 / 35 / 109; 5 / 79 |
| edf+cap | 0.85 | 37 / 32 / 43; 1 / 13 | 73 / 37 / 136; 7 / 106 |
| edf+cap | 0.90 | 37 / 32 / 45; 2 / 14 | 99 / 43 / 185; 13 / 155 |

### duration (pooled)

| configuration | rho | short (SLO 100) | long (SLO 550) |
|---|---|---|---|
| fifo | 0.80 | 119 / 39 / 251; 14 / 226 | 164 / 84 / 278; 14 / 208 |
| fifo | 0.85 | 154 / 46 / 342; 21 / 317 | 199 / 91 / 376; 21 / 306 |
| fifo | 0.90 | 222 / 62 / 463; 36 / 438 | 267 / 107 / 495; 36 / 425 |
| prio | 0.80 | 119 / 39 / 251; 14 / 226 | 164 / 84 / 278; 14 / 208 |
| prio | 0.85 | 154 / 46 / 342; 21 / 317 | 199 / 91 / 376; 21 / 306 |
| prio | 0.90 | 222 / 62 / 463; 36 / 438 | 267 / 107 / 495; 36 / 425 |
| prio_edf | 0.80 | 119 / 39 / 251; 14 / 226 | 164 / 84 / 278; 14 / 208 |
| prio_edf | 0.85 | 154 / 46 / 342; 21 / 317 | 199 / 91 / 376; 21 / 306 |
| prio_edf | 0.90 | 222 / 62 / 463; 36 / 438 | 267 / 107 / 495; 36 / 425 |
| hinted | 0.80 | 66 / 31 / 75; 6 / 50 | 195 / 88 / 380; 18 / 310 |
| hinted | 0.85 | 68 / 33 / 76; 8 / 51 | 243 / 98 / 476; 28 / 406 |
| hinted | 0.90 | 69 / 36 / 76; 10 / 51 | 338 / 119 / 649; 49 / 578 |
| edf | 0.80 | 119 / 39 / 251; 14 / 226 | 164 / 84 / 278; 14 / 208 |
| edf | 0.85 | 154 / 46 / 342; 21 / 317 | 199 / 91 / 376; 21 / 306 |
| edf | 0.90 | 222 / 62 / 463; 36 / 438 | 267 / 107 / 495; 36 / 425 |
| prio+cap | 0.80 | 119 / 39 / 251; 14 / 226 | 164 / 84 / 278; 14 / 208 |
| prio+cap | 0.85 | 154 / 46 / 342; 21 / 317 | 199 / 91 / 376; 21 / 306 |
| prio+cap | 0.90 | 222 / 62 / 463; 36 / 438 | 267 / 107 / 495; 36 / 425 |
| prio_edf+cap | 0.80 | 119 / 39 / 251; 14 / 226 | 164 / 84 / 278; 14 / 208 |
| prio_edf+cap | 0.85 | 154 / 46 / 342; 21 / 317 | 199 / 91 / 376; 21 / 306 |
| prio_edf+cap | 0.90 | 222 / 62 / 463; 36 / 438 | 267 / 107 / 495; 36 / 425 |
| hinted+cap | 0.80 | 66 / 31 / 75; 6 / 50 | 195 / 88 / 380; 18 / 310 |
| hinted+cap | 0.85 | 68 / 33 / 76; 8 / 51 | 243 / 98 / 476; 28 / 406 |
| hinted+cap | 0.90 | 69 / 36 / 134; 10 / 108 | 338 / 119 / 608; 49 / 537 |
| edf+cap | 0.80 | 119 / 39 / 251; 14 / 226 | 164 / 84 / 278; 14 / 208 |
| edf+cap | 0.85 | 154 / 46 / 342; 21 / 317 | 199 / 91 / 376; 21 / 306 |
| edf+cap | 0.90 | 222 / 62 / 463; 36 / 438 | 267 / 107 / 495; 36 / 425 |
| prio+promote | 0.80 | 119 / 39 / 251; 14 / 226 | 164 / 84 / 278; 14 / 208 |
| prio+promote | 0.85 | 154 / 46 / 342; 21 / 317 | 199 / 91 / 376; 21 / 306 |
| prio+promote | 0.90 | 222 / 62 / 463; 36 / 438 | 267 / 107 / 495; 36 / 425 |
| prio_edf+promote | 0.80 | 119 / 39 / 251; 14 / 226 | 164 / 84 / 278; 14 / 208 |
| prio_edf+promote | 0.85 | 154 / 46 / 342; 21 / 317 | 199 / 91 / 376; 21 / 306 |
| prio_edf+promote | 0.90 | 222 / 62 / 463; 36 / 438 | 267 / 107 / 495; 36 / 425 |
| hinted+promote | 0.80 | 66 / 31 / 75; 6 / 50 | 195 / 88 / 380; 18 / 310 |
| hinted+promote | 0.85 | 68 / 33 / 76; 8 / 51 | 243 / 98 / 476; 28 / 406 |
| hinted+promote | 0.90 | 69 / 36 / 134; 10 / 108 | 338 / 119 / 608; 49 / 537 |

### duration-mislabeled (pooled)

| configuration | rho | short (SLO 100) | long (SLO 550) | liar (SLO 550) |
|---|---|---|---|---|
| fifo | 0.80 | 118 / 39 / 271; 14 / 245 | 162 / 84 / 312; 14 / 242 | 164 / 84 / 257; 14 / 187 |
| fifo | 0.85 | 155 / 47 / 356; 21 / 331 | 198 / 91 / 383; 21 / 313 | 202 / 92 / 339; 22 / 268 |
| fifo | 0.90 | 228 / 62 / 508; 36 / 483 | 274 / 106 / 545; 36 / 475 | 278 / 107 / 545; 37 / 475 |
| prio | 0.80 | 118 / 39 / 271; 14 / 245 | 162 / 84 / 312; 14 / 242 | 164 / 84 / 257; 14 / 187 |
| prio | 0.85 | 155 / 47 / 356; 21 / 331 | 198 / 91 / 383; 21 / 313 | 202 / 92 / 339; 22 / 268 |
| prio | 0.90 | 228 / 62 / 508; 36 / 483 | 274 / 106 / 545; 36 / 475 | 278 / 107 / 545; 37 / 475 |
| prio_edf | 0.80 | 118 / 39 / 271; 14 / 245 | 162 / 84 / 312; 14 / 242 | 164 / 84 / 257; 14 / 187 |
| prio_edf | 0.85 | 155 / 47 / 356; 21 / 331 | 198 / 91 / 383; 21 / 313 | 202 / 92 / 339; 22 / 268 |
| prio_edf | 0.90 | 228 / 62 / 508; 36 / 483 | 274 / 106 / 545; 36 / 475 | 278 / 107 / 545; 37 / 475 |
| hinted | 0.80 | 65 / 31 / 84; 6 / 59 | 205 / 90 / 403; 19 / 332 | 110 / 77 / 119; 6 / 49 |
| hinted | 0.85 | 67 / 33 / 87; 8 / 62 | 263 / 101 / 573; 30 / 502 | 112 / 78 / 121; 8 / 51 |
| hinted | 0.90 | 68 / 36 / 88; 10 / 62 | 380 / 123 / 752; 53 / 682 | 113 / 81 / 121; 10 / 51 |
| edf | 0.80 | 118 / 39 / 271; 14 / 245 | 162 / 84 / 312; 14 / 242 | 164 / 84 / 257; 14 / 187 |
| edf | 0.85 | 155 / 47 / 356; 21 / 331 | 198 / 91 / 383; 21 / 313 | 202 / 92 / 339; 22 / 268 |
| edf | 0.90 | 228 / 62 / 508; 36 / 483 | 274 / 106 / 545; 36 / 475 | 278 / 107 / 545; 37 / 475 |
| prio+cap | 0.80 | 118 / 39 / 271; 14 / 245 | 162 / 84 / 312; 14 / 242 | 164 / 84 / 257; 14 / 187 |
| prio+cap | 0.85 | 155 / 47 / 356; 21 / 331 | 198 / 91 / 383; 21 / 313 | 202 / 92 / 339; 22 / 268 |
| prio+cap | 0.90 | 228 / 62 / 508; 36 / 483 | 274 / 106 / 545; 36 / 475 | 278 / 107 / 545; 37 / 475 |
| prio_edf+cap | 0.80 | 118 / 39 / 271; 14 / 245 | 162 / 84 / 312; 14 / 242 | 164 / 84 / 257; 14 / 187 |
| prio_edf+cap | 0.85 | 155 / 47 / 356; 21 / 331 | 198 / 91 / 383; 21 / 313 | 202 / 92 / 339; 22 / 268 |
| prio_edf+cap | 0.90 | 228 / 62 / 508; 36 / 483 | 274 / 106 / 545; 36 / 475 | 278 / 107 / 545; 37 / 475 |
| hinted+cap | 0.80 | 65 / 31 / 84; 6 / 59 | 205 / 90 / 403; 19 / 332 | 110 / 77 / 119; 6 / 49 |
| hinted+cap | 0.85 | 67 / 33 / 87; 8 / 62 | 263 / 101 / 571; 30 / 501 | 112 / 78 / 121; 8 / 51 |
| hinted+cap | 0.90 | 69 / 36 / 381; 10 / 356 | 380 / 123 / 629; 53 / 558 | 114 / 81 / 370; 10 / 299 |
| edf+cap | 0.80 | 118 / 39 / 271; 14 / 245 | 162 / 84 / 312; 14 / 242 | 164 / 84 / 257; 14 / 187 |
| edf+cap | 0.85 | 155 / 47 / 356; 21 / 331 | 198 / 91 / 383; 21 / 313 | 202 / 92 / 339; 22 / 268 |
| edf+cap | 0.90 | 228 / 62 / 508; 36 / 483 | 274 / 106 / 545; 36 / 475 | 278 / 107 / 545; 37 / 475 |
| prio+promote | 0.80 | 118 / 39 / 271; 14 / 245 | 162 / 84 / 312; 14 / 242 | 164 / 84 / 257; 14 / 187 |
| prio+promote | 0.85 | 155 / 47 / 356; 21 / 331 | 198 / 91 / 383; 21 / 313 | 202 / 92 / 339; 22 / 268 |
| prio+promote | 0.90 | 228 / 62 / 508; 36 / 483 | 274 / 106 / 545; 36 / 475 | 278 / 107 / 545; 37 / 475 |
| prio_edf+promote | 0.80 | 118 / 39 / 271; 14 / 245 | 162 / 84 / 312; 14 / 242 | 164 / 84 / 257; 14 / 187 |
| prio_edf+promote | 0.85 | 155 / 47 / 356; 21 / 331 | 198 / 91 / 383; 21 / 313 | 202 / 92 / 339; 22 / 268 |
| prio_edf+promote | 0.90 | 228 / 62 / 508; 36 / 483 | 274 / 106 / 545; 36 / 475 | 278 / 107 / 545; 37 / 475 |
| hinted+promote | 0.80 | 65 / 31 / 84; 6 / 59 | 205 / 90 / 403; 19 / 332 | 110 / 77 / 119; 6 / 49 |
| hinted+promote | 0.85 | 67 / 33 / 87; 8 / 62 | 263 / 101 / 571; 30 / 501 | 112 / 78 / 121; 8 / 51 |
| hinted+promote | 0.90 | 69 / 36 / 381; 10 / 356 | 380 / 123 / 629; 53 / 558 | 114 / 81 / 370; 10 / 299 |

## class, overload: served fraction per class

Answered / sent per class (completed by the last arrival + 1000 us), median over seeds; short's p99 (path 20 us).

| configuration | rho | HIGH | NORMAL | LOW | short p99 |
|---|---|---|---|---|---|
| fifo | 1.0 | 1.00 | 1.00 | 1.00 | 7274 |
| fifo | 1.1 | 0.90 | 0.90 | 0.90 | 360631 |
| fifo | 1.2 | 0.81 | 0.82 | 0.81 | 661154 |
| fifo | 1.3 | 0.74 | 0.74 | 0.74 | 915553 |
| prio | 1.0 | 1.00 | 1.00 | 1.00 | 5678 |
| prio | 1.1 | 0.90 | 0.90 | 0.90 | 359183 |
| prio | 1.2 | 0.81 | 0.82 | 0.81 | 659757 |
| prio | 1.3 | 0.74 | 0.74 | 0.74 | 914226 |
| prio_edf | 1.0 | 1.00 | 1.00 | 1.00 | 5678 |
| prio_edf | 1.1 | 0.90 | 0.90 | 0.90 | 359183 |
| prio_edf | 1.2 | 0.81 | 0.82 | 0.81 | 659757 |
| prio_edf | 1.3 | 0.74 | 0.74 | 0.74 | 914226 |
| hinted | 1.0 | 1.00 | 1.00 | 1.00 | 5678 |
| hinted | 1.1 | 0.90 | 0.90 | 0.90 | 359183 |
| hinted | 1.2 | 0.81 | 0.82 | 0.81 | 659757 |
| hinted | 1.3 | 0.74 | 0.74 | 0.74 | 914226 |
| edf | 1.0 | 1.00 | 1.00 | 1.00 | 7274 |
| edf | 1.1 | 0.90 | 0.90 | 0.90 | 360631 |
| edf | 1.2 | 0.81 | 0.82 | 0.81 | 661154 |
| edf | 1.3 | 0.74 | 0.74 | 0.74 | 915553 |
| fifo+rx | 1.0 | 1.00 | 1.00 | 1.00 | 7274 |
| fifo+rx | 1.1 | 0.90 | 0.90 | 0.90 | 360631 |
| fifo+rx | 1.2 | 0.81 | 0.82 | 0.81 | 661154 |
| fifo+rx | 1.3 | 0.74 | 0.74 | 0.74 | 915553 |
| prio+rx | 1.0 | 1.00 | 1.00 | 1.00 | 5678 |
| prio+rx | 1.1 | 0.90 | 0.90 | 0.90 | 359183 |
| prio+rx | 1.2 | 0.81 | 0.82 | 0.81 | 659757 |
| prio+rx | 1.3 | 0.74 | 0.74 | 0.74 | 914226 |
| prio_edf+rx | 1.0 | 1.00 | 1.00 | 1.00 | 5678 |
| prio_edf+rx | 1.1 | 0.90 | 0.90 | 0.90 | 359183 |
| prio_edf+rx | 1.2 | 0.81 | 0.82 | 0.81 | 659757 |
| prio_edf+rx | 1.3 | 0.74 | 0.74 | 0.74 | 914226 |
| hinted+rx | 1.0 | 1.00 | 1.00 | 1.00 | 5678 |
| hinted+rx | 1.1 | 0.90 | 0.90 | 0.90 | 359183 |
| hinted+rx | 1.2 | 0.81 | 0.82 | 0.81 | 659757 |
| hinted+rx | 1.3 | 0.74 | 0.74 | 0.74 | 914226 |
| edf+rx | 1.0 | 1.00 | 1.00 | 1.00 | 7274 |
| edf+rx | 1.1 | 0.90 | 0.90 | 0.90 | 360631 |
| edf+rx | 1.2 | 0.81 | 0.82 | 0.81 | 661154 |
| edf+rx | 1.3 | 0.74 | 0.74 | 0.74 | 915553 |
| prio+cap | 1.0 | 1.00 | 1.00 | 1.00 | 7274 |
| prio+cap | 1.1 | 0.90 | 0.90 | 0.90 | 360635 |
| prio+cap | 1.2 | 0.81 | 0.82 | 0.81 | 661154 |
| prio+cap | 1.3 | 0.74 | 0.74 | 0.74 | 915555 |
| prio_edf+cap | 1.0 | 1.00 | 1.00 | 1.00 | 7274 |
| prio_edf+cap | 1.1 | 0.90 | 0.90 | 0.90 | 360635 |
| prio_edf+cap | 1.2 | 0.81 | 0.82 | 0.81 | 661154 |
| prio_edf+cap | 1.3 | 0.74 | 0.74 | 0.74 | 915555 |
| hinted+cap | 1.0 | 1.00 | 1.00 | 1.00 | 7274 |
| hinted+cap | 1.1 | 0.90 | 0.90 | 0.90 | 360635 |
| hinted+cap | 1.2 | 0.81 | 0.82 | 0.81 | 661154 |
| hinted+cap | 1.3 | 0.74 | 0.74 | 0.74 | 915555 |
| edf+cap | 1.0 | 1.00 | 1.00 | 1.00 | 7274 |
| edf+cap | 1.1 | 0.90 | 0.90 | 0.90 | 360631 |
| edf+cap | 1.2 | 0.81 | 0.82 | 0.81 | 661154 |
| edf+cap | 1.3 | 0.74 | 0.74 | 0.74 | 915553 |
| prio+promote | 1.0 | 1.00 | 1.00 | 1.00 | 7274 |
| prio+promote | 1.1 | 0.90 | 0.90 | 0.90 | 360635 |
| prio+promote | 1.2 | 0.81 | 0.82 | 0.81 | 661154 |
| prio+promote | 1.3 | 0.74 | 0.74 | 0.74 | 915555 |
| prio_edf+promote | 1.0 | 1.00 | 1.00 | 1.00 | 7274 |
| prio_edf+promote | 1.1 | 0.90 | 0.90 | 0.90 | 360635 |
| prio_edf+promote | 1.2 | 0.81 | 0.82 | 0.81 | 661154 |
| prio_edf+promote | 1.3 | 0.74 | 0.74 | 0.74 | 915555 |
| hinted+promote | 1.0 | 1.00 | 1.00 | 1.00 | 7274 |
| hinted+promote | 1.1 | 0.90 | 0.90 | 0.90 | 360635 |
| hinted+promote | 1.2 | 0.81 | 0.82 | 0.81 | 661154 |
| hinted+promote | 1.3 | 0.74 | 0.74 | 0.74 | 915555 |

## Mismatches

- P9: class batch max at 0.90: prio / fifo: DESIGN.md <= 3, simulation 3.03 (1479 / 488 us)
- P6: deadlines hinted SLO-load: DESIGN.md 0.79-0.85 (earlier rounds, measured), simulation 0.98 [0.98-0.98]
- P6: deadlines edf SLO-load: DESIGN.md 0.79-0.85 (earlier rounds, measured), simulation 0.98 [0.98-0.98]
- P12: class skewed vs balanced (per core, stealing): fifo: DESIGN.md lower, simulation tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.01)
- P12: class skewed vs balanced (per core, stealing): prio: DESIGN.md lower, simulation tie (1.01, 1.00, 1.01, 1.01, 1.01, 1.01)
- P12: class skewed vs balanced (per core, stealing): prio_edf: DESIGN.md lower, simulation tie (1.01, 1.00, 1.01, 1.01, 1.01, 1.01)
- P12: class skewed vs balanced (per core, stealing): hinted: DESIGN.md lower, simulation tie (1.01, 1.00, 1.01, 1.01, 1.01, 1.01)
- P12: class skewed vs balanced (per core, stealing): edf: DESIGN.md lower, simulation tie (1.00, 1.00, 1.00, 1.00, 1.00, 1.01)
- P12: class skewed vs balanced (per core, stealing): prio+cap: DESIGN.md lower, simulation tie (1.01, 1.01, 1.01, 1.01, 1.01, 1.00)
- P12: class skewed vs balanced (per core, stealing): prio_edf+cap: DESIGN.md lower, simulation tie (1.01, 1.01, 1.01, 1.01, 1.01, 1.00)
- P12: class skewed vs balanced (per core, stealing): hinted+cap: DESIGN.md lower, simulation tie (1.01, 1.01, 1.01, 1.01, 1.01, 1.00)
- P12: class skewed vs balanced (per core, stealing): edf+cap: DESIGN.md lower, simulation tie (1.00, 1.00, 0.99, 1.00, 1.01, 1.01)
- P12: class skewed vs balanced (per core, stealing): prio+promote: DESIGN.md lower, simulation tie (1.00, 1.00, 0.99, 1.00, 0.99, 0.99)
- P12: class skewed vs balanced (per core, stealing): prio_edf+promote: DESIGN.md lower, simulation tie (1.00, 1.00, 0.99, 1.00, 0.99, 0.99)
- P12: class skewed vs balanced (per core, stealing): hinted+promote: DESIGN.md lower, simulation tie (1.00, 1.00, 0.99, 1.00, 0.99, 0.99)
- P12: class hinted/fifo gain, skewed vs balanced (per core): DESIGN.md smaller when skewed, simulation 1.25 vs 1.25

