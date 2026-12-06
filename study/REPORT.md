# Scheduling hints in Caladan: results

The study was pre-registered in [DESIGN.md](DESIGN.md) (tag `study-preregistered`, 2026-12-01 08:18 UTC) before any measured run. It ran on CloudLab xl170 node pairs from Dec 3, 08:00 UTC to Dec 4, 19:10 UTC. Every number below comes from [results/main/](results/main/index.md), which `./make_figures.sh main` regenerates from the raw data. The raw data is published as the GitHub release `hint-study-data`; unpack it into `study/data/` to rerun the analysis without hardware ([README.md](README.md), Reproduce).

## 1. The short answer

- **Hints help, and `hinted` is the policy to use.** `hinted` orders by priority, then deadline, then duration. On every workload it is the best policy or tied with the best. Compared with arrival order (`fifo`, what Caladan does today), it raises the load a 4-core server carries within every request type's SLO:

  | Workload | `fifo` | `hinted` | Gain |
  |---|---|---|---|
  | class | 0.69 | 0.85 | 23% |
  | mixed | 0.68 | 0.84 | 24% |
  | duration | 0.70 | 0.89 | 27% |
  | deadlines | 0.71 | 0.78 | 10% |

  On deadlines, `hinted+rx` reaches 0.93 (31%).
- **Each hint pays off only where it distinguishes requests.** Priority alone (`prio`) gets the whole gain on *class*, and nothing on *duration* or *deadlines*. Duration matters only on *duration*. Deadline order matters on *deadlines*, and in *mixed* when it is used instead of priority (`edf` 0.88, a tie with `hinted`'s 0.84 under the paired rule).
- **The favoured requests gain, the deferred ones pay, and the deferred ones can afford it.** On *class* at ρ 0.8, short HIGH requests' p99 falls from 172 to 72 µs (SLO 100). LOW batch's p99 rises from 220 to 350 µs (SLO 550). Below saturation no request type starves: 14,067 of 14,067 (kind, level) cells at ρ ≤ 0.9 were served. The deferred requests' worst case does stretch: batch's maximum latency at ρ 0.9 is about 3.4× `fifo`'s.
- **Past saturation, hints decide nothing.** At 1.1–1.3 × capacity every policy serves every priority level the same fraction (88%, 81%, 75%), within 1 point of `fifo`. Each core orders only its 32-slot runqueue, and the backlog waits outside it in arrival order.
- **Wrong hints are cheap.** When 1 in 10 long requests claims to be short, `hinted` drops from 0.89 to 0.88.
- **The cost is small but measurable.**
  - Each pick takes 58–70 cycles under `hinted`, against 30 under `fifo` (ρ 0.8–0.9, about 15 ns more).
  - The highest throughput the server sustains on 1 µs requests (the knee) is 2–3% below `fifo`'s on 2–6 cores, and within noise on 8.
  - Compiling the hint support in at all costs 1–6% of that throughput against stock Caladan.
- **The anti-starvation options trade the HIGH tail for the LOW worst case, not for load.** `+cap` and `+promote` tie their plain policy on SLO-load everywhere. They cut batch's p99 at ρ 0.9 from 1106 to 644 µs (`+cap`) and to 596 µs (`+promote`). In exchange short's p99 rises from 82 to 116 and 191 µs, and each pick costs about twice as much.
- **More cores shrink the gain.** `hinted` over `fifo` on *class* is 1.46× on 2 cores, 1.23× on 4, 1.17× on 6 and 1.11× on 8. Stealing takes LOW work disproportionately (30% of LOW threads on 8 cores, against 8% of HIGH). An uneven core (40% of requests on one of four) costs nothing: stealing absorbs it.
- **Most of the remaining latency is outside the scheduler's reach.** Under every priority policy, a short request's runqueue wait at ρ 0.8 is about 2 µs out of a 26 µs mean. The rest is packet processing, the IOKernel and the wire, before the request becomes a thread that hints can sort. `+rx` attacks part of that: it processes arrived packets before every pick. It helps only where a few µs decide the SLO: *deadlines*' 50 µs tight requests (0.78 → 0.93).

Of 15 pre-registered predictions, 7 held, 3 held in part and 5 were refuted (§9). The refutations concern the options' effect on worst-case waits, the size of overheads, *mixed*'s winner and skew. None changes the recommendation above.

## 2. What ran

| | |
|---|---|
| Hardware | CloudLab xl170: Xeon E5-2640 v4, 10 cores at 2.4 GHz with turbo off; ConnectX-4 Lx with firmware ≥ 14.32. Three server+client pairs: A (hp074 + hp058), B (hp075 + hp055) and C. |
| Code | `main` 0c9217a plus `study/` at e85fa2c. Policies: `runtime/sched_policy.h`; options: PRs #9 and #10. |
| Volume | 210 configurations of workload variants with 3 repeats each (overhead: 3–5); pickbench; about 84 pair-hours (A 28 h, B 30 h, C 26 h). |
| Calibration | handler time per service: 1.22, 2.21, 5.21, 10.20 and 50.17 µs; stock's light-load p99 is 12 µs (knee bound 120 µs); 8 client kthreads. Each new pair's handler times matched within 0.45% (bound: 2%). |
| Failures | Collapses happened only at ρ 1.00 (every policy; ρ leaves out packet processing, so saturation comes just before 1.0) and on *deadlines* at 0.97 for the three deadline-ordering `+rx` configurations. Outside calibration, no level was limited by the client. No cell is left in error. |

### Deviations from the plan

None of these changes a workload, configuration, rule or prediction.

1. **Schedule.**
   - Window 1 (Dec 1–2) never started, because CloudLab had only one xl170 free.
   - In window 2, one pair got a client with bad firmware, the other never started, and no study data was taken (a rehearsal ran in a separate data directory).
   - All study data comes from window 3 (pairs A and B, Dec 3 08:00 – Dec 4 14:00) and an extra reservation for pair C (Dec 3 17:00 – Dec 4 23:00). Calibration therefore ran on pair B in window 3, not in window 1.
2. **Pair A's client was replaced four times.** The first four clients CloudLab gave it had NIC firmware 14.18, and the pre-registered rule (§8.5) replaces such a node. The fifth (hp058) had 14.32.
3. **Copies of `fifo` and `hinted` on 2 and 8 cores** were planned for windows 2 and 3. Both copies ran in window 3, on different pairs for *class* and on the same pair for *mixed*. All eight copy pairs tie (P15).
4. **One repeat spans two pairs.** *duration-mislabeled* repeat 0 started on pair A and finished on pair C when A's window closed, so its paired verdicts compare configurations measured on two pairs. Repeats 1 and 2 ran on C alone, and all three repeats agree.
5. **Overhead runs cross pairs.** The 2-core knee ran on A, the 3-class knee on B and C, and 4, 6 and 8 cores on A, C and B. Comparisons across core counts, and 1 against 3 priority levels, are therefore across pairs. The knee has an A/A test only within a pair: the two `fifo` copies on 2 cores, 10k req/s apart.
6. **The knee runs recorded no scheduler counters** (`sched_stats` off), so in-run cycles per pick (§6) come from the main workloads' sweeps.
7. **Some knees fall at the edge of their stage-2 grid** and are reported as ≥ or < the edge: stock on 4 cores, `hinted+promote` on 6, and `prio` and `hinted+cap` on 8.

## 3. Which policy wins, per workload (question A)

SLO-load is the highest ρ at which every request type meets its SLO: the median of 3 repeats, with the request type that fails first in parentheses. **Bold** marks the best value and anything tied with it under the paired rule. Full table: [scorecard](results/main/scorecard.md).

| Workload (4 cores) | `fifo` | `prio` | `prio_edf` | `hinted` | `edf` | Best with an option |
|---|---|---|---|---|---|---|
| class | 0.69 (short) | **0.85** (batch) | **0.84** | **0.85** | 0.69 | `+promote` 0.88 (tie) |
| mixed | 0.68 (tight) | **0.84** (batch) | **0.84** | **0.84** | **0.88** (bulk) | `+promote` 0.85–0.86 (tie) |
| deadlines | 0.71 (tight) | 0.72 | 0.78 | 0.78 | 0.78 | **`+rx` 0.93** on `prio_edf`, `hinted` and `edf` |
| duration | 0.70 (short) | 0.70 | 0.70 | **0.89** (long) | 0.69 | `hinted+rx` 0.90 (tie) |
| duration-mislabeled | 0.70 | 0.70 | 0.70 | **0.88** (short) | 0.70 | – |
| class, skewed | 0.68 | **0.85** | **0.85** | **0.85** | 0.69 | `+promote` 0.87 (tie) |

The structure is simple:
- A policy gains exactly when it reads the hint that tells the workload's requests apart. Otherwise it ties `fifo`: all 172 of P15's A/A checks tie.
- `hinted` reads every hint, so it is never worse than the best of the others.
- Its only rival is `edf`, on *mixed*, where the deadlines were set to disagree with priority. Running bulk (NORMAL, due at 300 µs) before loose HIGH requests (due at 500 µs) lets `edf` keep batch within 611 µs p99 at ρ 0.9, where the priority-first orders let it reach 1059–1134 µs. The loose HIGH requests pay with 525 µs. The paired rule calls 0.88 against 0.84 a tie.

## 4. Latency by request type (question B)

On *class* ([T2](results/main/class/tables.md), [F1](results/main/plots/class-latency.png)), p99 in µs:

| ρ | Policy | short (HIGH, SLO 100) | long (NORMAL, 550) | batch (LOW, 550) |
|---|---|---|---|---|
| 0.80 | `fifo` | 172 | 218 | 220 |
| 0.80 | `hinted` | **72** | 186 | 350 |
| 0.90 | `fifo` | 384 | 430 | 434 |
| 0.90 | `hinted` | **82** | 291 | 1106 |
| 0.90 | `hinted+cap` | 116 | 441 | 644 |
| 0.90 | `hinted+promote` | 191 | 410 | 596 |

**Where the time goes** ([F5](results/main/plots/class-split.png)). At ρ 0.8 a short request's mean is 34 µs under `fifo`, of which 10 µs is runqueue wait. Under `hinted` the mean is 26 µs, of which 2 µs is runqueue wait. The remaining 19–20 µs is outside the runqueue under every policy: wire, IOKernel, RX queue, reply. Hints can remove the runqueue part only, so short requests' p99 under any priority order stays near 70–80 µs until ρ 0.9.

**The other workloads** at ρ 0.9, p99 in µs:

| Workload | Favoured request type: `fifo` → best | Deferred request type: `fifo` → best |
|---|---|---|
| deadlines | tight 180 → 70 (`hinted`), 39 (`hinted+rx`) | loose 178 → 211, 254 |
| duration | short 364 → 91 (`hinted`), 66 (`+rx`) | long 408 → 492, 538 |
| duration-mislabeled | short 369 → 103 (`hinted`) | long 411 → 542; mislabeled 409 → 149 |
| mixed | tight 370 → 81 (`hinted`) | batch 416 → 1122 (`hinted`), 611 (`edf`) |

On *duration-mislabeled*, the mislabeled requests jump the queue: their p99 falls from 409 to 149 µs. The truly short requests then wait behind them, but they still beat `fifo` by 3.6× (103 against 369 µs).

## 5. Time division and starvation (question C)

**CPU share follows the work, not the priority** ([F3](results/main/plots/class-classes.png)). On *class*, HIGH gets about 19.5% of handler time, NORMAL 53.7% and LOW 26.8% under every policy, at every load including overload. That is each priority level's share of the offered work: 0.7 × 5, 0.2 × 50 and 0.1 × 50 µs. A non-preemptive order changes when a request runs, never how much CPU its priority level receives, as long as everything is served.

**No starvation below saturation, but long waits** (P9):
- Every request type was served at every level up to ρ 0.9 under every configuration.
- Batch's maximum latency under the priority-first orders is 2.1–2.9× `fifo`'s at ρ 0.8 and 3.4–3.6× at ρ 0.9 (3594 µs for `prio` against 1001 µs for `fifo`).

**The two options** ([T2](results/main/class/tables.md), P2, P5):
- **SLO-load:** `+cap` and `+promote` tie their plain policy on every workload (class 0.84 and 0.88 against 0.85; the pre-registered prediction was that `+promote` would be higher).
- **Batch's worst case:** both cut batch's p99 at ρ 0.9 roughly in half (1106 → 644 and 596 µs), but neither bounds the maximum near the 650 µs predicted: at ρ 0.85 it is 829–1135 µs.
- **What gets released:** a request released by `+cap` after its cap still waits for whatever its core is running, and for the other overdue requests before it.
- **Who pays:** HIGH. On *mixed*, `+cap` raises tight's maximum at ρ 0.9 from about 260 to 976–1182 µs, as predicted.

**Overload** ([F3](results/main/plots/class-overload-classes.png), P10). From ρ 1.1 to 1.3, every configuration served HIGH, NORMAL and LOW within 0.3 points of each other and within 1 point of `fifo`, at 88%, 81% and 75% respectively. In sustained overload each core's 32-slot runqueue stays full (0.83 million overflows per level under the class-aware policies). The backlog waits in an overflow list that admits threads in arrival order, and packets are dropped before they become threads, regardless of priority. **Protecting HIGH in overload needs admission control or a class-aware overflow, not a different pick.**

## 6. Overhead (question B)

### The knee

The highest rate a configuration sustains on 1 µs requests ([knee.md](results/main/overhead/knee.md), [F8](results/main/plots/knees.png)), in thousands of requests per second (k req/s) per core:

| Cores | stock | `fifo` | `prio` | `hinted` | `hinted+cap` | `hinted+promote` |
|---|---|---|---|---|---|---|
| 2 | 635 | 600 | 580 | 590 | 580 | 565 |
| 4 | ≥ 605 | 600 | 585 | 583 | 573 | 560 |
| 6 | 633 | 602 | 573 | 590 | 583 | ≥ 553 |
| 8 | 586 | 570 | < 568 | 583 | < 573 | 563 |

- **The hint support itself costs 1–6%** (stock against `fifo`, which is the same order with hints compiled in and the trace stamps on).
- **`hinted` costs 2–3% more on 2–6 cores.** On 8 cores it measured 2% above `fifo`; 8 cores is the noisiest count, with two knees at a grid edge.
- **The options cost 1–2% (`+cap`) and 3–6% (`+promote`) more than `hinted`.**
- **Three priority levels in one runqueue** gave a 1,120k req/s knee against 1,180k for one level (−5%, 2 cores). That comparison crosses pairs (§2, deviation 5).

### Cycles per pick

| | `fifo` | `prio` | `hinted` | `hinted+cap` | `hinted+promote` |
|---|---|---|---|---|---|
| In-run, *class* sweep at ρ 0.9 | 30 | 63 | 70 | 124 | 112 |
| Pickbench, depth 32, warm cache | 16 | 240–272 | 240–412 | 320–764 | 560–700 |

- **In-run costs are small.** At 2.4 GHz, `hinted`'s 70 cycles is 29 ns against `fifo`'s 13 ns, next to 5–50 µs requests.
- **Pickbench shows the worst case** ([pickbench.md](results/main/pickbench.md), [F7](results/main/plots/pickbench.png)): a full 32-slot runqueue scanned on every pick.
  - The scan's cost depends on the keys: all distinct cost up to 1.7× all equal for `hinted`, because the branch predictor stops helping.
  - The options read the clock and test each queued thread, up to 2.9× `hinted` at depth 32.
  - A cold cache costs about 830 cycles for any scanning policy.
- **Real runs rarely see that depth.** At ρ 0.9 the runqueue overflowed at most 13 times per level under the priority policies.

## 7. Scaling and uneven load (question B)

SLO-load against server cores ([scaling.md](results/main/scaling.md), [F9](results/main/plots/scaling.png)):

| Cores | *class* `fifo` | *class* `hinted` | Gain | *mixed* `fifo` | *mixed* `hinted` | *mixed* `edf` |
|---|---|---|---|---|---|---|
| 2 | 0.52 | 0.75 | 1.46× | 0.51 | 0.75 | 0.83 |
| 4 | 0.69 | 0.85 | 1.23× | 0.68 | 0.84 | 0.88 |
| 6 | 0.75 | 0.88 | 1.17× | 0.75 | 0.88 | 0.91 |
| 8 | 0.79 | 0.90 | 1.11× | 0.79 | 0.90 | 0.92 |

- **More cores pool the load better,** so arrival order waits less and there is less for hints to recover.
- **Stealing is blind to priority but not neutral.**
  - Under `fifo` every priority level is stolen alike: 9% of threads on 2 cores, 18% on 6 and 8.
  - Under `hinted` LOW threads wait longest, so they are the ones still queued when an idle core steals: 30% of LOW threads on 8 cores, against 8% of HIGH. That suits the priority order, since stolen work is work the owning core was deferring.
- **Skew costs nothing** ([skew](results/main/class/tables-skew.md)). With one core receiving 39.8% of requests and the others 20.1% each (target 40/20/20/20), every configuration ties its balanced SLO-load, for example `hinted` 0.85 against 0.85. Stealing rose from 15.5% to 19.8% of threads and absorbed the imbalance.

## 8. Recommendation

1. **Use `hinted` as the hint-aware policy.**
   - It is never worse than any other policy on SLO-load: tied or best on all six base workloads.
   - It needs no constants.
   - It costs about 15 ns per pick and 2–3% of peak throughput on 1 µs requests.
   - If only priority is ever set, `prio` gives the same result.
2. **Turn on `+rx` only for deadlines of a few tens of µs.** It ties or slightly lowers everything else, because it brings packets in ahead of deferred work.
3. **Add `+promote` (or `+cap`) only when bounded LOW latency matters more than HIGH's tail.** Neither raises the load the server can carry, both double the pick cost, and the HIGH tail pays.
4. **Do not expect any pick order to protect a priority level in overload.** That needs admission control at the RX path or a class-aware overflow list (future work).

## 9. Pre-registered predictions

Evaluated mechanically by `analyze.py` ([predictions.md](results/main/predictions.md), T5).

| # | Prediction (short form) | Verdict | What the data says |
|---|---|---|---|
| P1 | class: `fifo` ≈ `edf` 0.66–0.74; priority orders 0.83–0.90, batch fails first | **held** | 0.69; 0.84–0.85 |
| P2 | class options: `+cap` ties; `+promote` higher; batch maximum ≤ ≈ 650 µs at ρ 0.85 | **refuted** | both tie plain; batch maximum 829–1135 µs |
| P3 | `+rx` ties under arrival order, ties or is lower on class and mixed | **held** | all 57 comparisons tie |
| P4 | mixed: `edf` higher than `hinted` | **refuted** | 0.88 against 0.84: a tie under the paired rule |
| P5 | mixed options | **held in part** | as predicted except bulk's p99 at 0.9 (tie, not higher) |
| P6 | deadlines: deadline orders higher; `+rx` ≥ 0.88 | **held** | 0.78; 0.93 |
| P7 | duration: only `hinted` gains (0.87–0.93) | **held** | 0.89; everything else 0.69–0.70 |
| P8 | mislabeled: `hinted` within 0.03 of duration | **held** | 0.88 against 0.89 |
| P9 | no starvation; batch maximum ≤ 3 × `fifo`'s | **held in part** | all request types served; maximum up to 3.3× at ρ 0.85 and 3.4–3.6× at 0.9 |
| P10 | overload: priority levels converge | **held** | within 0.3 points of each other, 1 point of `fifo` |
| P11 | cores: `fifo` rises, gain shrinks, stolen share rises | **held in part** | stolen share flat from 6 to 8 cores (18%) |
| P12 | skew lowers SLO-load | **refuted** | every configuration ties balanced |
| P13 | overhead bounds | **refuted** | 4-core stock only ≥ 1 step above `fifo` (grid edge); 6-core `+promote` < 0.95 × `hinted` (grid edge); 3 levels 5% below 1 (across pairs) |
| P14 | pickbench: linear in depth; keys ≤ 30%; options ≤ 1.4× | **refuted** | key effect up to 2.6×; options up to 2.9× |
| P15 | no A/A pair called different | **held** | all 172 checks tie |

**What the refutations teach:**
- **P2 and P9:** an anti-starvation rule that only reorders the queue cannot bound the worst case. A released request still waits for the running request and for the other released ones.
- **P12:** stealing is better at evening out load than the model, which assumed free and instant stealing yet still predicted a loss, gave it credit for.
- **P13 and P14:** the cost of a scan depends on more than its length (branch prediction, cache state). The overhead bounds were set too tight for a 10k req/s grid with three repeats.
- **P4:** the gap between `edf` and `hinted` on *mixed* (4%) is smaller than the method's 5% resolution.

## 10. Limitations

- **Synthetic workloads.** Handlers are CPU-only with constant service times, and hints are exact except on *duration-mislabeled*. UDP only; one hardware type, with node pairs changing between windows.
- **Non-preemptive throughout.** The longest request sets a floor for everyone; preemption is future work.
- **Each core orders only its own 32 slots.** Neither the overflow list nor stealing reads hints.
- **ρ leaves out packet processing,** so the real saturation point is just below 1.0.
- **The paired rule resolves 5%.** p99 at a single sweep level is noisier: several A/A pairs are inconclusive there ([T4](results/main/class/tables.md)), so the secondary per-level verdicts are marked noise-limited where they fall within that spread.
- **Not blind.** The predictions drew on earlier rounds and a simulation.

## Reproduce

```
cd study
./run_all.sh --session main --hardware xl170 --pairs A,B   # needs nodes.json; resumable
./make_figures.sh main                                     # from data/main/ alone
```

Without hardware: download the `hint-study-data` release, unpack it so that `study/data/main/` exists, and run `./make_figures.sh main`. The output is identical to [results/main/](results/main/index.md).
