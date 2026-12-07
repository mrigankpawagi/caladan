# Scheduling hints in Caladan: results

Caladan runs each core's waiting requests in arrival order. An application can attach **hints** to a request: a **priority** (HIGH, NORMAL or LOW), a **deadline** and a **duration** (expected run time). This report measures whether ordering requests by those hints is worth it, what it costs, and who pays.

The design and its 15 predictions were fixed in [DESIGN.md](DESIGN.md) before any measurement (tag `study-preregistered`). Every chart and number here is regenerated from the raw data by `./make_figures.sh main` ([all tables and figures](results/main/index.md); raw data: release `hint-study-data`).

## Setup

**Testbed.** Two machines, a server and a load-generating client. Each has an Intel Xeon E5-2640 v4 (10 cores, 2.4 GHz, turbo off) and a Mellanox ConnectX-4 Lx NIC. The server runs requests on 4 cores unless a section says otherwise. Every request just burns CPU for a fixed time.

**Policies.** Each policy sorts the waiting requests by part of the same key: priority, then deadline, then duration. Ties go to the oldest request.

| Policy | Runs next |
|---|---|
| `fifo` | the oldest request: Caladan today |
| `prio` | the highest priority |
| `prio_edf` | the highest priority, then the earliest deadline |
| `hinted` | the highest priority, then the earliest deadline, then the shortest |
| `edf` | the earliest deadline, ignoring priority (included for comparison) |

Each policy can also take two anti-starvation options (§3) and one packet-handling option, `+rx` (§7).

**Workloads.** Each workload makes one hint matter.

| Workload | Requests (share, run time, hint) | Tests |
|---|---|---|
| class | short (70%, 5 µs, HIGH), long (20%, 50 µs, NORMAL), batch (10%, 50 µs, LOW) | priority |
| deadlines | tight (20%, 10 µs, due in 50 µs), loose (80%, 10 µs, due in 500 µs); all HIGH | deadline |
| duration | short (80%, 5 µs), long (20%, 50 µs); all NORMAL, duration given | duration |
| duration-mislabeled | as *duration*, but 1 in 10 long requests claims 5 µs | wrong hints |
| mixed | tight (HIGH, due 100), loose (HIGH, due 500), bulk (NORMAL, 50 µs, due 300), batch (LOW, 50 µs, due 550) | priority and deadline disagree |

**What we measure.**
- **Each request type has a p99 latency target (SLO).** If the type has a deadline, the SLO is that deadline. Otherwise it is 50 µs (the longest request, which nothing can overtake once it is running) plus 10 × the type's own run time. For example, class's short requests get 100 µs and its long requests 550 µs.
- **The headline number is SLO-load:** the highest load (ρ, the fraction of the cores' time spent on requests) at which *every* request type meets its SLO. Higher is better.
- **Repeats and comparisons.** Every configuration runs 3 times. Two configurations count as different only if every repeat differs by more than 5%; otherwise they tie.

## 1. Each policy on each workload

![SLO-load of each policy on each workload](results/main/report/slo-load.png)

- **Every hint helps where it tells requests apart, and nowhere else.**
  - Priority lifts *class* and *mixed* from 0.69 to 0.85.
  - Deadline order lifts *deadlines* from 0.71 to 0.78.
  - Duration lifts *duration* from 0.70 to 0.89.
  - A policy that doesn't read the hint a workload depends on ties `fifo`.
- **`hinted` reads every hint, so it is the best policy or tied with the best on every workload.**
- **Its only rival is `edf` on *mixed*,** where the deadlines were chosen to disagree with priority. `edf` reaches 0.88 against 0.84, which is within the 5% that counts as a tie.

## 2. Each workload: who gains and who pays

The charts show each request type's p99 against load for the five policies. The dashed line is that type's SLO, and SLO-load is where the first type crosses its line.

### class

![class: p99 per request type](results/main/report/p99-class.png)

- **Under `fifo` (and `edf`, which sees no deadlines here), short HIGH requests fail first, at ρ 0.69.** They queue behind 50 µs requests.
- **The priority policies keep short requests under 100 µs up to ρ 0.95.** At ρ 0.8 their p99 is 72 µs against 172 µs.
- **The deferred requests pay.** LOW batch's p99 rises from 220 to 350 µs at ρ 0.8, within its 550 µs SLO. Batch crosses its SLO at ρ 0.85, which sets the priority policies' SLO-load.
- **Long NORMAL requests gain slightly.**

### mixed

![mixed: p99 per request type](results/main/report/p99-mixed.png)

- **The priority policies behave as on *class*.** At ρ 0.9 both HIGH types sit near 80 µs, while LOW batch reaches 1122 µs.
- **`edf` ignores priority and runs bulk (due at 300 µs) ahead of loose HIGH requests (due at 500 µs).** At ρ 0.9 batch stays at 611 µs, while loose's p99 rises to 525 µs.
- **Who pays differs, the result doesn't:** the two approaches tie on SLO-load.

### deadlines

![deadlines: p99 per request type](results/main/report/p99-deadlines.png)

- **Every request is HIGH,** so `prio` behaves like `fifo` (0.72 and 0.71).
- **The policies that read deadlines run tight requests first.** At ρ 0.9 tight's p99 is 70 µs against 180 µs, and loose's rises from 178 to 211 µs.
- **Tight's 50 µs SLO is barely above its 40 µs latency at light load.** So even with perfect ordering it fails at ρ 0.78, and the time spent outside the scheduler decides the rest (§7).

### duration

![duration: p99 per request type](results/main/report/p99-duration.png)

- **Only `hinted` reads durations,** and it runs short requests first. At ρ 0.9 short's p99 is 91 µs against 364 µs, and long's rises from 408 to 492 µs (SLO 550).
- **SLO-load: 0.89 against 0.70** for every other policy.

### duration-mislabeled

![duration-mislabeled: p99 per request type](results/main/report/p99-duration-mislabeled.png)

- **The mislabeled long requests jump the queue.** At ρ 0.9 their p99 falls from 409 to 149 µs.
- **The short requests that wait behind them** still get 103 µs against 369 µs under `fifo`.
- **`hinted` loses only 0.01:** 0.88 against 0.89 with honest hints.

## 3. Starvation: `+cap` and `+promote`

Strict priority can delay low-priority requests without bound. Each option can be added to any priority policy:

- **`+cap` (wait limit):** every priority level has a maximum wait (its SLO minus its run time). A request that has waited longer runs before all others, oldest first.
- **`+promote`:** each fixed interval of waiting (250 µs on *class*) raises a request one priority level, from LOW to NORMAL to HIGH.

![SLO-load with the options](results/main/report/options-slo-load.png)

- **Neither option changes SLO-load on any workload.** Every option ties its plain policy (*class*: 0.84 for `+cap` and 0.88 for `+promote`, against 0.85).
- **On *duration* they tie too:** `hinted`'s long requests rarely wait long enough for either option to act.

![class: what the options change](results/main/report/options-class.png)

**What the options do change is who waits longest** (*class*):
- **Below ρ 0.85 nothing waits long enough** for either option to act.
- **Above it, the deferred requests gain.**
  - LOW batch's p99 at ρ 0.9 falls from 1106 µs to 644 µs (`+cap`) and 596 µs (`+promote`).
  - Its maximum at ρ 0.85 falls from 1671 µs to about 900 µs.
- **Short HIGH requests pay.** At ρ 0.9 their p99 rises from 82 µs to 116 µs (`+cap`) and 191 µs (`+promote`), past their 100 µs SLO.
- **Neither option bounds the worst case.** A released request still waits for the request its core is running and for the other overdue ones.

On *mixed*, `+cap` raises tight HIGH requests' maximum at ρ 0.9 from about 260 to 976–1182 µs.

**Without any option, nothing starves below saturation.** Every request type was served at every load up to ρ 0.9 under every configuration. Each priority level also receives the CPU share of its work (19.5% HIGH, 53.7% NORMAL, 26.8% LOW on *class*), whatever the policy: a non-preemptive order changes *when* a request runs, not *how much* CPU its level gets. The deferred requests' worst case does stretch: batch's maximum at ρ 0.9 is about 3.4× `fifo`'s.

## 4. More cores and uneven load

![SLO-load against cores](results/main/report/cores.png)

- **More cores make arrival order better,** so hints have less to recover. On *class*, `fifo` rises from 0.52 on 2 cores to 0.79 on 8, while `hinted` rises from 0.75 to 0.90. `hinted`'s gain shrinks from 1.46× to 1.11×.
- **Cores share work by stealing, which ignores priority.** It still mostly moves the work the busy core was deferring. On 8 cores under `hinted`, 30% of LOW requests were stolen against 8% of HIGH. Under `fifo` every level is stolen equally (18%).
- **Uneven load costs nothing.** When one of the four cores receives 40% of the requests (the others 20% each), every policy ties its balanced SLO-load, for example `hinted` at 0.85 both ways. Stealing rises from 15.5% to 19.8% of requests and absorbs the imbalance.

## 5. Past saturation

![served fraction past saturation](results/main/report/overload.png)

- **Above full load no policy protects HIGH.** At 1.1, 1.2 and 1.3 × capacity, every policy (with or without options) answers 88%, 81% and 75% of each priority level, within 1 point of `fifo` and of each other.
- **Why:** each core sorts only its 32-slot queue. In overload that queue stays full, and the backlog waits in an overflow list that admits requests in arrival order. Packets are also dropped before they become requests, regardless of priority.
- **Protecting a priority level in overload needs admission control,** not a different pick.

## 6. Cost of scheduling

**Measured with a dedicated workload:**
- 1 µs requests, all with the same hints, so every policy runs them in the same order.
- The options are set so they never fire, so any difference is pure bookkeeping.
- The load rises until the server can no longer keep p99 under 120 µs. That rate is the **knee**.
- **`stock`** is Caladan with the hint support compiled out.

![knee per core](results/main/report/overhead.png)

| Cores | stock | `fifo` | `prio` | `hinted` | `hinted+cap` | `hinted+promote` |
|---|---|---|---|---|---|---|
| 2 | 635 | 600 | 580 | 590 | 580 | 565 |
| 4 | ≥ 605 | 600 | 585 | 583 | 573 | 560 |
| 6 | 633 | 602 | 573 | 590 | 583 | ≥ 553 |
| 8 | 586 | 570 | < 568 | 583 | < 573 | 563 |

Knee per core in thousands of requests/s; ≥ and < mark knees at the edge of the tested range.

- **Compiling the hint support in costs 1–6%** (`stock` against `fifo`).
- **Sorting by hints costs another 2–3%** on 2–6 cores (`hinted` against `fifo`). It is within noise on 8 cores.
- **The options cost a further 1–2% (`+cap`) and 3–6% (`+promote`).**

**Per decision,** in cycles:

| | `fifo` | `prio` | `hinted` | `hinted+cap` | `hinted+promote` |
|---|---|---|---|---|---|
| Real runs (*class*, ρ 0.9) | 30 | 63 | 70 | 124 | 112 |
| Microbenchmark, 32 requests queued | 16 | 240–272 | 240–412 | 320–764 | 560–700 |

- **In real runs the queue is short:** `hinted`'s 70 cycles is about 29 ns, next to requests of 5–50 µs.
- **The microbenchmark shows the worst case,** a full 32-slot queue scanned on every decision ([details](results/main/pickbench.md)).

## 7. Addendum: `+rx`

**What it is.** A request reaches the server as a packet, and the scheduler only sees it once the packet has been turned into a runnable thread. Caladan does that while a core has nothing else to run, plus on a periodic check, a yield or a steal. So while a core is busy, newly arrived requests wait as packets that no policy can sort. `+rx` (`runtime_sched_softirq_first 1`) processes arrived packets before *every* decision, so the policy chooses among everything that has arrived.

**Why it might matter.** Most of a request's latency is outside the scheduler's queue. On *class* at ρ 0.8, a short request under `hinted` waits about 2 µs in the queue out of a 26 µs mean; the rest is the network, the packet path and the reply ([breakdown](results/main/plots/class-split.png)).

![SLO-load with and without +rx](results/main/report/rx-slo-load.png)

![deadlines with and without +rx](results/main/report/rx-deadlines.png)

**What it shows.**
- **It helps only where a few µs decide the SLO.** On *deadlines*, the three deadline-reading policies rise from 0.78 to 0.93, and tight's p99 at ρ 0.9 falls from 70 µs to 39 µs. Tight's 50 µs SLO is barely above its light-load latency, so seeing tight requests a few µs earlier is the difference.
- **Everywhere else it ties.** On *class* and *mixed* it makes the deferred requests slightly worse: batch's p99 at ρ 0.8 rises from 350 to 390 µs, because more new arrivals overtake them.
- **Under arrival order it changes nothing.**

**So `+rx` is worth turning on only for deadlines of a few tens of µs.**

## 8. Recommendation

1. **Use `hinted`.**
   - It is the best policy or tied with the best on every workload.
   - It needs no tuning.
   - It costs about 40 extra cycles per decision and 2–3% of peak throughput on 1 µs requests.
   - If an application only sets priorities, `prio` does the same.
2. **Add `+cap` or `+promote` only if bounding low-priority latency matters more than the HIGH tail.** Neither lets the server carry more load.
3. **Turn on `+rx` only for very tight deadlines.**
4. **For overload, add admission control;** no ordering helps there.

## 9. Pre-registered predictions

7 held, 3 held in part and 5 were refuted ([all checks](results/main/predictions.md)).

| # | Prediction | Verdict | Measured |
|---|---|---|---|
| P1 | class: priority orders 0.83–0.90, above `fifo` (0.66–0.74) | held | 0.84–0.85; 0.69 |
| P2 | class: `+promote` higher than plain; options bound batch's maximum to ≈ 650 µs | refuted | ties; maximum 829–1135 µs |
| P3 | `+rx` never helps on class or mixed, or under arrival order | held | all 57 comparisons tie |
| P4 | mixed: `edf` higher than `hinted` | refuted | 0.88 against 0.84: a tie |
| P5 | mixed: the options' effects | held in part | |
| P6 | deadlines: deadline orders higher, ≥ 0.88 with `+rx` | held | 0.78; 0.93 |
| P7 | duration: only `hinted` gains | held | 0.89 against 0.70 |
| P8 | mislabeled: `hinted` loses ≤ 0.03 | held | 0.01 |
| P9 | no starvation; batch's maximum ≤ 3 × `fifo`'s | held in part | none starve; maximum up to 3.6× |
| P10 | overload: priority levels converge | held | within 1 point |
| P11 | cores: `fifo` rises, the gain shrinks, stealing rises | held in part | stealing flat from 6 to 8 cores |
| P12 | uneven load lowers SLO-load | refuted | ties |
| P13 | cost bounds | refuted | two knees at the range's edge; 3 priority levels 5% below 1 |
| P14 | the microbenchmark: linear in depth; options ≤ 1.4× | refuted | up to 2.9× |
| P15 | configurations equal by construction tie | held | all 172 checks tie |

**What the refutations say:**
- **Options that only reorder the queue can't bound the worst case.**
- **Stealing evens out load better than expected.**
- **The cost of a decision depends on more than queue length.**

## 10. Limitations

- **Synthetic workloads.** Handlers only burn CPU, run times are constant, and hints are exact except on *duration-mislabeled*. UDP only; one machine type.
- **No preemption.** A running 50 µs request delays everyone behind it.
- **Limited view.** Each core sorts only its own 32-slot queue. The overflow list and stealing ignore hints.
- **Load excludes packet processing,** so the server saturates just below ρ 1.0.
- **Three server–client pairs.** The runs used three pairs of identical machines, with handler times matching within 0.45%. Each workload's repeats ran on one pair, with two exceptions:
  - One repeat of *duration-mislabeled* spans two pairs.
  - The cost measurements for different core counts ran on different pairs, so comparisons across core counts, and 1 against 3 priority levels, cross pairs. The cost measurement's noise is known only within a pair (two `fifo` copies, 10k requests/s apart).
- **Measurement gaps.**
  - The microbenchmark ran on one machine.
  - Cycles per decision in real runs come from loads up to ρ 0.9; the saturated cost runs did not record them.
- **Checks left open.** Three checks the predictions marked as manual were not evaluated:
  - P4: whether bulk and batch approach their SLOs together under `edf`.
  - P12: short requests' p99 on the overloaded core (latency was not recorded per core).
  - P13: whether the client limits the knee.
- **Not blind.** The predictions drew on earlier exploratory rounds.

## Reproduce

```
cd study
./run_all.sh --session main --hardware xl170 --pairs A,B   # every experiment; resumable (README.md)
./make_figures.sh main                                     # every table and chart, from data/main/
```

Without hardware, unpack the `hint-study-data` release at the repository root and run only `make_figures.sh`; it reproduces `results/main/` byte for byte.
