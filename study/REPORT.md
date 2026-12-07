# Scheduling hints in Caladan: results

Design and predictions: [DESIGN.md](DESIGN.md), fixed before any measurement (tag `study-preregistered`). Every chart and table below is regenerated from the raw data by `./make_figures.sh main`; the raw data is the release `hint-study-data`. Full tables: [results/main/](results/main/index.md).

## Setup

**Machines.** A server and a load-generating client, each with an Intel Xeon E5-2640 v4 (10 cores, 2.4 GHz, turbo off) and a Mellanox ConnectX-4 Lx. The server uses 4 cores unless noted. Every request burns CPU for a fixed time.

**Policies**

| Policy | Runs next |
|---|---|
| `fifo` | the oldest request: Caladan today |
| `prio` | the highest priority |
| `prio_edf` | the highest priority, then the earliest deadline |
| `hinted` | the highest priority, then the earliest deadline, then the shortest |
| `edf` | the earliest deadline, ignoring priority |

**Options**

| Option | Effect |
|---|---|
| `+cap` | Each priority level has a maximum wait (its SLO minus its run time). A request that has waited longer runs first, oldest first. |
| `+promote` | Each fixed interval of waiting (250 µs on *class*) raises a request one priority level. |
| `+rx` | Arrived packets become runnable requests before every decision, instead of only when a core is idle. |

**Workloads**

| Workload | Request types (share, run time, hints) |
|---|---|
| class | short (70%, 5 µs, HIGH); long (20%, 50 µs, NORMAL); batch (10%, 50 µs, LOW) |
| deadlines | tight (20%, 10 µs, due in 50 µs); loose (80%, 10 µs, due in 500 µs); all HIGH |
| duration | short (80%, 5 µs); long (20%, 50 µs); all NORMAL, duration given |
| duration-mislabeled | as *duration*, but 1 in 10 long requests claims 5 µs |
| mixed | tight (HIGH, 5 µs, due in 100 µs); loose (HIGH, 5 µs, due in 500 µs); bulk (NORMAL, 50 µs, due in 300 µs); batch (LOW, 50 µs, due in 550 µs) |

**Metrics**

| Metric | Definition |
|---|---|
| ρ (load) | the fraction of the server cores' time spent running requests |
| SLO | a request type's p99 target: its deadline if it has one, else 50 µs + 10 × its own run time |
| SLO-load | the highest ρ at which every request type meets its SLO (median of 3 repeats) |

Two configurations are called different only if every repeat differs by more than 5%; otherwise they tie.

---

# Data

## 1. SLO-load of each policy on each workload

![SLO-load of each policy on each workload](results/main/report/slo-load.png)

| Workload | `fifo` | `prio` | `prio_edf` | `hinted` | `edf` |
|---|---|---|---|---|---|
| class | 0.69 | 0.85 | 0.84 | 0.85 | 0.69 |
| mixed | 0.68 | 0.84 | 0.84 | 0.84 | 0.88 |
| deadlines | 0.71 | 0.72 | 0.78 | 0.78 | 0.78 |
| duration | 0.70 | 0.70 | 0.70 | 0.89 | 0.69 |
| duration-mislabeled | 0.70 | 0.70 | 0.70 | 0.88 | 0.70 |

## 2. p99 per request type against load

Dashed line: the SLO; band: the range of repeats. Tables at ρ 0.8 and 0.9: [class](results/main/class/tables.md), [mixed](results/main/mixed/tables.md), [deadlines](results/main/deadlines/tables.md), [duration](results/main/duration/tables.md), [duration-mislabeled](results/main/duration-mislabeled/tables.md).

![class](results/main/report/p99-class.png)

![mixed](results/main/report/p99-mixed.png)

![deadlines](results/main/report/p99-deadlines.png)

![duration](results/main/report/p99-duration.png)

![duration-mislabeled](results/main/report/p99-duration-mislabeled.png)

## 3. `+cap` and `+promote`

![SLO-load with the options](results/main/report/options-slo-load.png)

![class: p99 and batch's maximum with the options](results/main/report/options-class.png)

Under `hinted` on *class*, p99 in µs at ρ 0.9:

| | short | long | batch |
|---|---|---|---|
| `fifo` | 384 | 430 | 434 |
| `hinted` | 82 | 291 | 1106 |
| `hinted+cap` | 116 | 441 | 644 |
| `hinted+promote` | 191 | 410 | 596 |

## 4. Server cores

![SLO-load against cores](results/main/report/cores.png)

Share of requests stolen by another core at ρ 0.9 on *class*, by priority level:

| Cores | `fifo` (each level) | `hinted` HIGH | `hinted` NORMAL | `hinted` LOW |
|---|---|---|---|---|
| 2 | 9% | 2% | 6% | 19% |
| 4 | 16% | 5% | 13% | 28% |
| 6 | 18% | 7% | 17% | 31% |
| 8 | 18% | 8% | 18% | 30% |

**Uneven load.** One of the 4 cores receives 40% of the requests and the others 20% each ([tables](results/main/class/tables-skew.md)).

| | `fifo` | `prio` | `prio_edf` | `hinted` | `edf` |
|---|---|---|---|---|---|
| Balanced | 0.69 | 0.85 | 0.84 | 0.85 | 0.69 |
| Uneven | 0.68 | 0.85 | 0.85 | 0.85 | 0.69 |

## 5. Past saturation

![served fraction past saturation](results/main/report/overload.png)

## 6. Cost of scheduling

Measured with 1 µs requests that all carry the same hints, so every policy runs them in the same order; the options are set never to fire. The **knee** is the highest rate with every request served and p99 ≤ 120 µs. `stock` is Caladan with the hint support compiled out.

![knee per core](results/main/report/overhead.png)

Knee per core, in thousands of requests/s (≥ and < mark knees at the edge of the tested range):

| Cores | stock | `fifo` | `prio` | `hinted` | `hinted+cap` | `hinted+promote` |
|---|---|---|---|---|---|---|
| 2 | 635 | 600 | 580 | 590 | 580 | 565 |
| 4 | ≥ 605 | 600 | 585 | 583 | 573 | 560 |
| 6 | 633 | 602 | 573 | 590 | 583 | ≥ 553 |
| 8 | 586 | 570 | < 568 | 583 | < 573 | 563 |

Three priority levels instead of one (2 cores, `hinted`): 560 against 590.

Cycles per scheduling decision:

| | `fifo` | `prio` | `hinted` | `hinted+cap` | `hinted+promote` |
|---|---|---|---|---|---|
| Real runs (*class*, ρ 0.9) | 30 | 63 | 70 | 124 | 112 |
| Microbenchmark, 32 requests queued, warm cache ([details](results/main/pickbench.md)) | 16 | 240–272 | 240–412 | 320–764 | 560–700 |

## 7. `+rx`

![SLO-load with and without +rx](results/main/report/rx-slo-load.png)

![deadlines with and without +rx](results/main/report/rx-deadlines.png)

![where a request's time goes, class](results/main/plots/class-split.png)

---

# Analysis

## Findings

**Which policy (§1, §2).**
- **Each hint raises SLO-load exactly on the workload where it tells requests apart.**
  - Priority: *class* and *mixed*, 0.69 → 0.85.
  - Deadline: *deadlines*, 0.71 → 0.78.
  - Duration: *duration*, 0.70 → 0.89.
  - A policy that doesn't read the deciding hint ties `fifo`.
- **`hinted` reads all three hints, so it is the best policy or tied with it everywhere.**
- **`edf` on *mixed*** runs bulk (NORMAL, due at 300 µs) before loose (HIGH, due at 500 µs) and reaches 0.88 against 0.84, which is within the 5% that counts as a tie.

**Who gains and who pays (§2).**
- **The favoured request types gain, and the deferred ones pay within their SLOs.**
  - On *class* at ρ 0.8, short HIGH's p99 goes 172 → 72 µs, and batch LOW's 220 → 350 µs (SLO 550).
  - On *duration* at ρ 0.9, short's goes 364 → 91 µs, and long's 408 → 492 µs (SLO 550).
- **Wrong hints are cheap.** On *duration-mislabeled* the mislabeled requests jump ahead (409 → 149 µs), the truly short ones still get 103 µs against 369, and SLO-load drops only 0.01.
- **On *mixed*, `edf` makes loose HIGH requests pay** (525 µs) instead of LOW batch (611 µs against 1122 under `hinted`).

**Starvation and time division (§3, §5).**
- **Below saturation nothing starves:** every request type was served at every ρ ≤ 0.9 under every configuration.
- **Each priority level's CPU share equals its share of the work,** whatever the policy (*class*: 19.5% HIGH, 53.7% NORMAL, 26.8% LOW). Ordering changes when a request runs, not how much CPU its level receives.
- **The deferred requests' worst case stretches:** batch's maximum at ρ 0.9 is about 3.4× `fifo`'s.
- **`+cap` and `+promote` tie their plain policy's SLO-load on every workload.**
  - Above ρ 0.85 they cut batch's p99 roughly in half (1106 → 644 and 596 µs) and its maximum at ρ 0.85 from 1671 to about 900 µs.
  - Short HIGH pays: 82 → 116 and 191 µs.
  - Neither bounds the worst case, because a released request still waits for the running request and for the other released ones.
- **Past saturation (1.1–1.3 × capacity), every policy answers 88%, 81% and 75% of every priority level,** within 1 point of `fifo`. Each core sorts only its 32-slot queue; the backlog waits in an arrival-order overflow list, and packets are dropped before they become requests. No ordering protects HIGH there; admission control would have to.

**Scaling (§4).**
- **More cores make arrival order better,** so the gain from hints shrinks: 1.46× on 2 cores to 1.11× on 8 (*class*).
- **Stealing ignores priority, yet mostly moves deferred work:** under `hinted`, LOW is stolen 4–9× as often as HIGH (30% against 8% on 8 cores).
- **Uneven load costs nothing:** every policy ties its balanced SLO-load, as stealing rises from 15.5% to 19.8% of requests.

**Cost (§6).**
- **Compiling hints in costs 1–6% of peak throughput.**
- **Sorting by them (`hinted`) costs another 2–3%** on 2–6 cores, and is within noise on 8.
- **The options cost 1–2% (`+cap`) and 3–6% (`+promote`) more.**
- **Per decision,** `hinted` takes 70 cycles against `fifo`'s 30 (about 17 ns more) in real runs. A full 32-request queue costs up to 412 cycles, and up to 764 with the options.

**`+rx` (§7).**
- **Most of a request's latency is outside the scheduler's queue.** On *class* at ρ 0.8, a short request under `hinted` spends about 2 µs of its 26 µs mean waiting in the queue; the rest is the network, the packet path and the reply.
- **Turning packets into requests before every decision helps only where a few µs decide the SLO.** On *deadlines* (tight SLO 50 µs, about 40 µs at light load), the deadline-reading policies go 0.78 → 0.93, and tight's p99 at ρ 0.9 goes 70 → 39 µs.
- **Everywhere else it ties,** and it lets new arrivals overtake deferred requests a little more (*class* batch p99 at ρ 0.8: 350 → 390 µs).

## Answers to the planning questions

| Question | Answer |
|---|---|
| Which workloads? | One per hint (*class*, *deadlines*, *duration*), one with wrong hints, one where hints disagree (*mixed*), plus core counts, uneven load, overload and a cost workload. |
| Latency by request type | §2: favoured types gain 2–4× in p99, deferred types pay within their SLOs. |
| Impact and overhead of several priority levels | §1–2 for impact. §6 for overhead: 2–3% of peak throughput, and 5% more with three levels in one queue. |
| Does it scale? | The gain shrinks with cores (1.46× → 1.11×); uneven load is absorbed by stealing (§4). |
| How is time divided? | By work, not by priority: each level's CPU share equals its offered work below saturation (§5). |
| Is starvation a concern? | Not below saturation. The options trade HIGH's tail for LOW's but don't raise SLO-load (§3). |
| Is preemption needed? | Not studied. Every request here runs ≤ 50 µs, under Caladan's 100 µs preemption quantum. |

## Recommendation

1. **Use `hinted`:** best or tied on every workload, no tuning, about 2–3% of peak throughput. If an application sets only priorities, `prio` is equivalent.
2. **Add `+cap` or `+promote` only if low-priority latency matters more than the HIGH tail.**
3. **Turn on `+rx` only for very tight deadlines.**
4. **For overload, use admission control;** no ordering helps.

## Pre-registered predictions

7 held, 3 held in part, 5 refuted ([all checks](results/main/predictions.md)).

| # | Prediction | Verdict | Measured |
|---|---|---|---|
| P1 | class: priority orders 0.83–0.90, above `fifo` (0.66–0.74) | held | 0.84–0.85; 0.69 |
| P2 | class: `+promote` higher than plain; options bound batch's maximum to ≈ 650 µs | refuted | ties; maximum 829–1135 µs |
| P3 | `+rx` never helps on class or mixed, or under arrival order | held | all 57 comparisons tie |
| P4 | mixed: `edf` higher than `hinted` | refuted | 0.88 against 0.84: a tie |
| P5 | mixed: the options' effects | held in part | |
| P6 | deadlines: deadline orders higher; ≥ 0.88 with `+rx` | held | 0.78; 0.93 |
| P7 | duration: only `hinted` gains | held | 0.89 against 0.70 |
| P8 | mislabeled: `hinted` loses ≤ 0.03 | held | 0.01 |
| P9 | no starvation; batch's maximum ≤ 3 × `fifo`'s | held in part | none starve; maximum up to 3.6× |
| P10 | overload: priority levels converge | held | within 1 point |
| P11 | cores: `fifo` rises, the gain shrinks, stealing rises | held in part | stealing flat from 6 to 8 cores |
| P12 | uneven load lowers SLO-load | refuted | ties |
| P13 | cost bounds | refuted | two knees at the range's edge; 3 priority levels 5% below 1 |
| P14 | microbenchmark: linear in depth; options ≤ 1.4× | refuted | up to 2.9× |
| P15 | configurations equal by construction tie | held | all 172 checks tie |

## Limitations

- **Synthetic workloads.** Handlers only burn CPU, run times are constant, and hints are exact except on *duration-mislabeled*. UDP only; one machine type; no preemption.
- **Limited view.** Each core sorts only its own 32-slot queue. The overflow list and stealing ignore hints.
- **Load excludes packet processing,** so the server saturates just below ρ 1.0.
- **Three pairs.** The runs used three identical server–client pairs, whose handler times matched within 0.45%. Each workload's repeats ran on one pair, with two exceptions:
  - One repeat of *duration-mislabeled* spans two pairs.
  - The cost measurements for different core counts, and for three priority levels, ran on different pairs, so those comparisons cross pairs.
- **Measurement gaps.**
  - The microbenchmark ran on one machine.
  - Cycles per decision in real runs come from loads up to ρ 0.9.
- **Checks left open.** Three checks the predictions marked as manual were not evaluated:
  - P4: whether bulk and batch approach their SLOs together under `edf`.
  - P12: short requests' p99 on the loaded core (latency was not recorded per core).
  - P13: whether the client limits the knee.
- **Not blind.** The predictions drew on earlier exploratory rounds.

## Reproduce

```
cd study
./run_all.sh --session main --hardware xl170 --pairs A,B   # every experiment; resumable (README.md)
./make_figures.sh main                                     # every table and chart, from data/main/
```

Without hardware, unpack the `hint-study-data` release at the repository root and run only `make_figures.sh`.
