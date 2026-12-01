# Scheduling hints in Caladan

Caladan's runtime runs each core's ready threads in arrival order. This study asks whether that order should instead use *hints* that an application attaches to a request: its class (HIGH, NORMAL or LOW), its deadline, and its duration (expected service time). It adds a ladder of simple policies that read those hints, measures them on six workloads chosen to be explainable from their service times, and measures what scheduling costs.

**The answer:** one rule, `hinted` (class, then earliest deadline, then shortest duration), keeps every latency target up to a load of 0.90 or more (the median of three repeats) on every workload but one: 0.82 on the *deadlines* workload, against 0.72–0.76 for arrival order. It costs at most 4.8% of capacity in a deliberate worst case. Processing arrived packets before the runqueue (`+rx`) helps the requests the order favours, but costs more than the 5% budget, so it stays opt-in.

The study answers five questions from a review of an earlier exploratory version:

1. Is the cost of scheduling counted? ([Overhead](#overhead))
2. How do policies interact with Caladan's load balancing across cores? ([cores](#cores-core-count-and-burstable-cores), [Where a request's time goes](#where-a-requests-time-goes))
3. Are the policies explainable? ([Policies](#policies))
4. Are the workloads few, interesting, and explainable from service times? ([Workloads](#workloads), [The queueing explanation](#the-queueing-explanation))
5. Is there a best policy that is cheap to run and simple to understand? ([Summary](#summary))

**Workload names.** The workloads are named here by what they test. Files and directories keep their ids, and [DESIGN-v2.md](DESIGN-v2.md) and earlier PR comments use the old names W1–W6:

| workload | file id | old name |
|---|---|---|
| class | `w2b-hol-class` | W2b |
| deadlines | `w3-deadlines` | W3 |
| duration | `w2a-hol-service` | W2a |
| duration-mislabeled | `w4-wrong-hints` | W4 |
| mixed | `w6-mixed-hints` | W6 |
| cores | `w5-cores` | W5 |
| overhead | `w1-overhead` | W1 |

The hint DESIGN-v2.md calls *size*, the expected service time (`service_us` in the hints API), is called *duration* here.

![SLO-load: every configuration on every workload](plots/v2-scorecard-v2.png)

## How to read this report

**Terms.**
- **ρ (rho), the offered load:** the request rate times the mean handler time, divided by the server's cores. At ρ = 0.9 the handlers alone keep the cores 90% busy. Handler times were measured in place ([calibration.json](calibration.json)). Packet processing is not included, so the cores are a little busier than ρ.
- **p99:** the 99th-percentile latency of one request kind, measured by the client.
- **SLO:** a latency target per request kind: its p99 must stay at or below the SLO. Kinds with an SLO are *scored*. The others are *price* kinds: their latency shows what an order costs the work it defers.
- **SLO-load:** the highest load at which every scored kind meets its SLO, on the grid ρ = 0.5, 0.6, 0.7, 0.8, 0.85, 0.9, interpolated between grid points. "≥ 0.90" means it never failed within the grid. Higher is better.
- **The paired rule:** each configuration runs 3 times, interleaved with the others in a shuffled order. Two configurations differ only if all three per-repeat ratios lie beyond ±5% on the same side. They tie if all three lie within ±5%; anything else is *inconclusive*. When both SLO-loads are "≥ 0.90", the tie-break compares the worst scored p99/SLO at ρ = 0.9.

**Design.** The metrics, SLOs, load grid, decision rule and predictions were pre-registered in [DESIGN-v2.md](DESIGN-v2.md) before any measurement run; it amends [DESIGN.md](DESIGN.md), the original plan. It was amended twice before the main runs, after independent methods and design reviews. Between those two amendments, a one-repeat harness check of `fifo` and `hinted+rx` on *class* ran; its data were committed with the second amendment (699fc28) and are not used here. A third amendment, and a note after the rerun it called for, concern only the burst runs of *cores*. Results that were not pre-registered are labelled **post hoc**.

**Data.** Unless labelled otherwise, every number comes from session `v2`: server and client on one node, 3 interleaved repeats (*overhead*: 2), the CPU clock pinned at 2.4 GHz. Other sessions, labelled where used: `v2cost` (*class* with per-pick counters on), `v2b` (the rerun of *cores*' burst variant) and `diag` (a diagnostic of that variant). Every number is in a file under [results/](results) written by a committed script ([README.md](README.md)). The numbers no table states directly are in [results/numbers-v2.md](results/numbers-v2.md).

**History.** An earlier exploratory version of this study is in this branch's history ([REPORT-v1.md at 863d9ab](https://github.com/mrigankpawagi/caladan/blob/863d9ab22aaa1fe29b1f7a29dde11085d4531a86/study/REPORT-v1.md)).

## Summary

- **The ladder climbs as the information it reads allows.** `fifo` reaches an SLO-load of 0.72–0.76 on every workload. `prio` lifts the workloads with classes (*class*, *mixed*) to ≥ 0.90. `prio_edf` lifts *deadlines* from 0.76 to 0.82. `hinted` lifts the duration workloads (*duration*, *duration-mislabeled*) from 0.72 to 0.90.
- **Ties hold.** Every pair of configurations the ladder makes identical by construction ties on SLO-load (*class*'s `prio` family and *mixed*'s `prio_edf` and `hinted` through the tie-break). On p99, the decision rule called none of the 147 such A/A comparisons different.
- **The best policy is `hinted`.** It is one rule with no tuned constants. It reaches ≥ 0.90 or 0.90 on every workload except *deadlines* (0.82), and costs 4.8% of capacity against `fifo` in the worst case, inside the pre-registered 5% budget.
- **`+rx` is an opt-in with a trade.** It lowers the favoured kinds' worst p99/SLO by 29% on *class* and *mixed* (48% for *deadlines*' tight kind) and lifts *deadlines* to ≥ 0.90. It costs a further 2.5% of capacity (`hinted+rx` −7.2% against `fifo`, outside the budget), and 13 of the 25 kind–policy cells it does not help are worse in every repeat, by 5–46%.
- **The price is paid by the kinds the order defers.** At ρ = 0.9, *class*'s long requests' p99 is 18–44% above fifo's, and *mixed*'s bulk work's 25–35% (30–58% with `+rx`).
- **Most of a favoured request's remaining wait happens before it becomes a thread,** in its core's receive queue, where no policy can act ([Where a request's time goes](#where-a-requests-time-goes)).
- **Ordering matters most on few cores,** and did not change how the IOKernel grants burstable cores ([cores](#cores-core-count-and-burstable-cores)).

## Workloads

Each workload is a mix of request kinds with constant service times. The client picks each request's kind at random by weight, and a classifier on the server gives each kind its hint. A hint is written class:deadline:duration, with the deadline relative to arrival and the duration the expected service time, both in µs; "–" means not given. The workload files are in [workloads/](workloads).

| workload | what it tests | kind (weight) | service (µs) | hint | SLO (µs) | server cores |
|---|---|---|---|---|---|---|
| class | class alone separates the kinds | short (0.8) | 5 | HIGH:–:– | 100 | 4 |
| | | long (0.2) | 50 | NORMAL:–:– | price | |
| deadlines | a deadline within one class | tight (0.2) | 10 | HIGH:50:10 | 50 | 4 |
| | | loose (0.8) | 10 | HIGH:500:10 | 500 | |
| duration | duration alone separates the kinds | short (0.8) | 5 | NORMAL:–:5 | 100 | 4 |
| | | long (0.2) | 50 | NORMAL:–:50 | 550 | |
| duration-mislabeled | *duration* with 10% of long requests claiming 5 µs | short (0.8) | 5 | NORMAL:–:5 | 100 | 4 |
| | | long (0.18) | 50 | NORMAL:–:50 | 550 | |
| | | liar (0.02) | 50 | NORMAL:–:5 | 550 | |
| mixed | class and deadline disagree | tight (0.2) | 5 | HIGH:100:5 | 100 | 4 |
| | | loose (0.6) | 5 | HIGH:300:5 | 300 | |
| | | bulk (0.2) | 50 | NORMAL:100:50 | price | |
| cores | *class*'s traffic on fewer or more cores, and next to a batch job | as *class* | | | | 2, 4 or 6; or 2 guaranteed + 2 burstable |
| overhead | the policies' cost at saturation | tiny (1) | 1 | HIGH:1000:1 | (knee: p99 ≤ 70) | 2 |

The workloads are ordered by the information they need: *class* needs the class, *deadlines* the deadline within a class, *duration* the duration, *duration-mislabeled* the duration when some durations are wrong, and *mixed* every hint, with class and deadline in conflict. In *cores*' burst variant, a best-effort batch job runs on the cores the server does not hold, and the IOKernel lends the server up to 2 more cores when it is congested.

## Policies

Each thread's hints are packed once, when they are set, into a 64-bit sort key: class first, then deadline, then duration ([runtime/sched_policy.h](../runtime/sched_policy.h)). Each policy runs the queued thread with the smallest *prefix* of that key. So each rung of the ladder reads one more hint, and only breaks the ties the rung below leaves. Threads that tie run in arrival order.

| configuration | reads | rule |
|---|---|---|
| `stock` | – | Caladan built without hint support (`CONFIG_THREAD_HINTS=n`): arrival order. The baseline for the cost of carrying hints (*overhead* only). |
| `fifo` | nothing | arrival order, in a build with hints |
| `prio` | class | highest class first |
| `prio_edf` | class, deadline | highest class, then earliest deadline |
| `hinted` | class, deadline, duration | highest class, then earliest deadline, then shortest duration |
| `edf` (foil) | deadline | earliest deadline, ignoring class |
| `+rx` | added to a policy | `runtime_sched_softirq_first 1`: before each pick, turn the packets that have arrived into threads, so the policy sees new requests and their hints. By default a core processes its packets only when its runqueue is empty, a 50 µs watchdog fires, a thread yields, or an idle core steals the work. |

`edf` is a foil: it shows what happens when deadlines are trusted over class. Every policy except `fifo` runs the runtime's own packet and timer threads first. [tests/unit/sched_policy.c](../tests/unit/sched_policy.c) (`make check-sched-policy` at the repository root) checks each policy against a direct comparison of the hint fields.

In each workload, some rungs are identical by construction, because the hints that would separate them are missing. These must tie, so they serve as A/A tests of the harness:

| workload | identical by construction |
|---|---|
| class | `prio` = `prio_edf` = `hinted`; `fifo` = `edf` |
| deadlines | `fifo` = `prio`; `prio_edf` = `hinted` = `edf` |
| duration, duration-mislabeled | `fifo` = `prio` = `prio_edf` = `edf` |
| mixed | `prio_edf` = `hinted` |

## Results per workload

For each workload:
- **The figure** shows each kind's p99 divided by its SLO as the load rises (below 1 meets the SLO; dashed lines are `+rx`), and the SLO-load per configuration.
- **The first table** is the SLO-load per repeat, with the paired rule's verdict against `fifo` and against the rung below (for `edf`, against `prio_edf`; for a `+rx` configuration, against the same policy without it). Ratios are per repeat.
- **The other tables** give each kind's p99 and mean latency (µs) at ρ = 0.8 and 0.9, the rate the client sent (req/s), and the share of it answered.

Predictions are from DESIGN-v2.md. The full tables, with the price comparisons, mean waits and time split, are in `results/<workload>/v2/tables.md`; these tables are in `perkind.md` next to them.

**Throughput.** In every run of *class*, *deadlines*, *duration*, *duration-mislabeled*, *mixed* and the core-count variants of *cores*, every request sent was answered and no load level failed. The client sent 98.2–99.7% of the offered rate (the last line of each `perkind.md`). Only the burst variant of *cores* lost requests (below).

### class: class alone

![class](plots/v2-w2b-hol-class-v2.png)

| config | SLO-load (median) | per repeat | worst p99/SLO at top | vs fifo | vs the rung below |
|---|---|---|---|---|---|
| fifo | 0.72 | 0.73, 0.72, 0.72 | 3.49 |  |  |
| fifo+rx | 0.72 | 0.72, 0.72, 0.72 | 3.66 | tie on SLO-load (0.99, 1.00, 1.00) | tie on SLO-load (0.99, 1.00, 1.00) |
| prio | >=0.90 | >=0.90, >=0.90, >=0.90 | 0.84 | better on SLO-load (1.24, 1.25, 1.25) | better on SLO-load (1.24, 1.25, 1.25) |
| prio+rx | >=0.90 | >=0.90, >=0.90, >=0.90 | 0.60 | better on SLO-load (1.24, 1.25, 1.25) | better on p99/SLO at top load (0.71, 0.71, 0.71) |
| prio_edf | >=0.90 | >=0.90, >=0.90, >=0.90 | 0.85 | better on SLO-load (1.24, 1.25, 1.25) | tie on p99/SLO at top load (1.00, 1.01, 1.01) |
| prio_edf+rx | >=0.90 | >=0.90, >=0.90, >=0.90 | 0.60 | better on SLO-load (1.24, 1.25, 1.25) | better on p99/SLO at top load (0.71, 0.71, 0.71) |
| hinted | >=0.90 | >=0.90, >=0.90, >=0.90 | 0.84 | better on SLO-load (1.24, 1.25, 1.25) | tie on p99/SLO at top load (1.00, 0.99, 0.99) |
| hinted+rx | >=0.90 | >=0.90, >=0.90, >=0.90 | 0.60 | better on SLO-load (1.24, 1.25, 1.25) | better on p99/SLO at top load (0.71, 0.71, 0.71) |
| edf | 0.72 | 0.72, 0.72, 0.72 | 3.37 | tie on SLO-load (0.99, 1.00, 1.00) | worse on SLO-load (0.80, 0.80, 0.80) |
| edf+rx | 0.72 | 0.72, 0.72, 0.72 | 3.85 | tie on SLO-load (1.00, 1.00, 0.99) | worse on SLO-load (0.80, 0.80, 0.80) |

At ρ = 0.80 (offered 224800 req/s):

| config | sent | answered | short p99 | short mean | long p99 | long mean |
|---|---|---|---|---|---|---|
| fifo | 223306 | 100.0% | 147 | 26.2 | 194 | 71.2 |
| fifo+rx | 223035 | 100.0% | 150 | 26.9 | 197 | 72.0 |
| prio | 223060 | 100.0% | 70 | 20.1 | 216 | 73.1 |
| prio+rx | 223005 | 100.0% | 58 | 18.6 | 224 | 75.0 |
| prio_edf | 222935 | 100.0% | 71 | 20.2 | 224 | 73.6 |
| prio_edf+rx | 223139 | 100.0% | 58 | 18.7 | 230 | 75.0 |
| hinted | 223524 | 100.0% | 71 | 20.2 | 229 | 74.2 |
| hinted+rx | 223325 | 100.0% | 58 | 18.7 | 230 | 75.2 |
| edf | 222723 | 100.0% | 146 | 26.1 | 193 | 71.1 |
| edf+rx | 223059 | 100.0% | 149 | 26.7 | 195 | 71.9 |

At ρ = 0.90 (offered 253000 req/s):

| config | sent | answered | short p99 | short mean | long p99 | long mean |
|---|---|---|---|---|---|---|
| fifo | 251139 | 100.0% | 349 | 61.6 | 396 | 107.0 |
| fifo+rx | 250941 | 100.0% | 366 | 65.3 | 413 | 110.5 |
| prio | 250817 | 100.0% | 84 | 31.8 | 502 | 117.6 |
| prio+rx | 251416 | 100.0% | 60 | 26.1 | 559 | 129.3 |
| prio_edf | 251088 | 100.0% | 85 | 32.4 | 551 | 122.2 |
| prio_edf+rx | 251045 | 100.0% | 60 | 26.0 | 525 | 122.9 |
| hinted | 251041 | 100.0% | 84 | 31.8 | 501 | 117.8 |
| hinted+rx | 250855 | 100.0% | 60 | 25.8 | 521 | 121.7 |
| edf | 251025 | 100.0% | 337 | 60.3 | 385 | 105.3 |
| edf+rx | 251046 | 100.0% | 385 | 68.0 | 427 | 113.1 |

- `fifo` = `edf` = 0.72. The `prio` family is ≥ 0.90 (tie-break 0.84–0.85, a tie); with `+rx`, 0.60.
- The price: long requests' p99 at ρ = 0.9 is 18–44% above fifo's under the `prio` family.
- Prediction: the shape held; fifo's level was missed (0.75–0.85 predicted).

### deadlines: a deadline within a class

![deadlines](plots/v2-w3-deadlines-v2.png)

| config | SLO-load (median) | per repeat | worst p99/SLO at top | vs fifo | vs the rung below |
|---|---|---|---|---|---|
| fifo | 0.76 | 0.76, 0.76, 0.76 | 2.60 |  |  |
| fifo+rx | 0.76 | 0.76, 0.76, 0.76 | 2.88 | tie on SLO-load (0.99, 1.00, 1.00) | tie on SLO-load (0.99, 1.00, 1.00) |
| prio | 0.76 | 0.76, 0.76, 0.76 | 2.66 | tie on SLO-load (1.00, 1.00, 1.00) | tie on SLO-load (1.00, 1.00, 1.00) |
| prio+rx | 0.76 | 0.76, 0.76, 0.76 | 2.96 | tie on SLO-load (0.99, 1.00, 0.99) | tie on SLO-load (1.00, 0.99, 0.99) |
| prio_edf | 0.82 | 0.82, 0.82, 0.82 | 1.28 | better on SLO-load (1.08, 1.09, 1.08) | better on SLO-load (1.08, 1.08, 1.08) |
| prio_edf+rx | >=0.90 | >=0.90, >=0.90, >=0.90 | 0.66 | better on SLO-load (1.18, 1.18, 1.18) | better on SLO-load (1.09, 1.09, 1.09) |
| hinted | 0.82 | 0.82, 0.82, 0.82 | 1.28 | better on SLO-load (1.08, 1.08, 1.09) | tie on SLO-load (1.00, 1.00, 1.00) |
| hinted+rx | >=0.90 | >=0.90, >=0.90, >=0.90 | 0.66 | better on SLO-load (1.18, 1.18, 1.18) | better on SLO-load (1.09, 1.09, 1.09) |
| edf | 0.82 | 0.82, 0.82, 0.82 | 1.28 | better on SLO-load (1.07, 1.08, 1.09) | tie on SLO-load (1.00, 1.00, 1.00) |
| edf+rx | >=0.90 | >=0.90, >=0.90, >=0.90 | 0.66 | better on SLO-load (1.18, 1.18, 1.18) | better on SLO-load (1.09, 1.09, 1.09) |

At ρ = 0.80 (offered 312700 req/s):

| config | sent | answered | tight p99 | tight mean | loose p99 | loose mean |
|---|---|---|---|---|---|---|
| fifo | 310750 | 100.0% | 58 | 20.0 | 57 | 20.0 |
| fifo+rx | 310095 | 100.0% | 59 | 20.3 | 59 | 20.3 |
| prio | 310926 | 100.0% | 57 | 20.0 | 57 | 20.0 |
| prio+rx | 310714 | 100.0% | 59 | 20.3 | 59 | 20.3 |
| prio_edf | 310578 | 100.0% | 46 | 18.2 | 62 | 20.6 |
| prio_edf+rx | 310444 | 100.0% | 30 | 16.7 | 70 | 21.2 |
| hinted | 310797 | 100.0% | 45 | 18.1 | 61 | 20.5 |
| hinted+rx | 311052 | 100.0% | 30 | 16.8 | 69 | 21.3 |
| edf | 310871 | 100.0% | 45 | 18.1 | 62 | 20.5 |
| edf+rx | 310664 | 100.0% | 30 | 16.8 | 69 | 21.2 |

At ρ = 0.90 (offered 351700 req/s):

| config | sent | answered | tight p99 | tight mean | loose p99 | loose mean |
|---|---|---|---|---|---|---|
| fifo | 349697 | 100.0% | 130 | 33.5 | 130 | 33.5 |
| fifo+rx | 349317 | 100.0% | 144 | 35.6 | 143 | 35.5 |
| prio | 349498 | 100.0% | 133 | 33.5 | 132 | 33.5 |
| prio+rx | 349876 | 100.0% | 148 | 36.1 | 148 | 36.0 |
| prio_edf | 348916 | 100.0% | 64 | 25.0 | 155 | 36.0 |
| prio_edf+rx | 349286 | 100.0% | 33 | 18.5 | 181 | 40.4 |
| hinted | 349502 | 100.0% | 64 | 24.9 | 147 | 35.5 |
| hinted+rx | 349324 | 100.0% | 33 | 18.6 | 190 | 41.8 |
| edf | 349669 | 100.0% | 64 | 25.0 | 148 | 35.5 |
| edf+rx | 349111 | 100.0% | 33 | 18.5 | 183 | 40.7 |

- `fifo` = `prio` = 0.76. `prio_edf` = `hinted` = `edf` = 0.82, with paired ratios 1.07–1.09 against fifo. With `+rx`, the deadline-aware rules reach ≥ 0.90, and the tight kind's p99 drops 48%.
- Mean wait is conserved across orders (Kleinrock's law): the request-weighted mean wait is within −0.4% to +2.0% of fifo's at every load (with `+rx`, up to +6.9% of `fifo+rx`'s).
- Prediction: the shape held; the levels were missed (0.85–0.9 predicted for the deadline rung).

### duration: duration alone

![duration](plots/v2-w2a-hol-service-v2.png)

| config | SLO-load (median) | per repeat | worst p99/SLO at top | vs fifo | vs the rung below |
|---|---|---|---|---|---|
| fifo | 0.72 | 0.72, 0.72, 0.72 | 3.48 |  |  |
| prio | 0.72 | 0.72, 0.73, 0.72 | 3.59 | tie on SLO-load (1.00, 1.00, 1.00) | tie on SLO-load (1.00, 1.00, 1.00) |
| prio_edf | 0.72 | 0.72, 0.72, 0.72 | 3.58 | tie on SLO-load (1.00, 0.99, 1.00) | tie on SLO-load (1.00, 0.99, 1.00) |
| hinted | 0.90 | >=0.90, >=0.90, 0.90 | 0.91 | better on SLO-load (1.25, 1.24, 1.24) | better on SLO-load (1.24, 1.25, 1.24) |
| hinted+rx | >=0.90 | >=0.90, >=0.90, >=0.90 | 0.98 | better on SLO-load (1.25, 1.24, 1.25) | inconclusive on p99/SLO at top load (1.13, 1.08, 0.98) |
| edf | 0.72 | 0.72, 0.72, 0.72 | 3.47 | tie on SLO-load (1.00, 1.00, 1.00) | tie on SLO-load (1.00, 1.00, 1.00) |

At ρ = 0.80 (offered 224800 req/s):

| config | sent | answered | short p99 | short mean | long p99 | long mean |
|---|---|---|---|---|---|---|
| fifo | 223231 | 100.0% | 146 | 26.1 | 193 | 71.2 |
| prio | 222988 | 100.0% | 141 | 25.7 | 188 | 70.8 |
| prio_edf | 223695 | 100.0% | 146 | 25.9 | 193 | 71.0 |
| hinted | 223287 | 100.0% | 71 | 20.3 | 221 | 73.6 |
| hinted+rx | 222975 | 100.0% | 58 | 18.5 | 230 | 75.0 |
| edf | 222926 | 100.0% | 148 | 26.4 | 192 | 71.4 |

At ρ = 0.90 (offered 253000 req/s):

| config | sent | answered | short p99 | short mean | long p99 | long mean |
|---|---|---|---|---|---|---|
| fifo | 250762 | 100.0% | 348 | 61.0 | 392 | 106.0 |
| prio | 250717 | 100.0% | 359 | 61.3 | 406 | 106.6 |
| prio_edf | 250879 | 100.0% | 358 | 62.0 | 402 | 107.0 |
| hinted | 251273 | 100.0% | 85 | 32.0 | 498 | 118.2 |
| hinted+rx | 251528 | 100.0% | 60 | 26.0 | 540 | 126.0 |
| edf | 251128 | 100.0% | 347 | 62.6 | 396 | 107.6 |

- Only `hinted` separates: 0.90 (one repeat just below), against 0.72 for the four rungs that are fifo here.
- With `+rx`, the scored long kind gets worse (p99 540 vs 498 µs at ρ = 0.9), and `hinted+rx` against `hinted` is inconclusive.
- Prediction: held.

### duration-mislabeled: wrong durations

![duration-mislabeled](plots/v2-w4-wrong-hints-v2.png)

| config | SLO-load (median) | per repeat | worst p99/SLO at top | vs fifo | vs the rung below |
|---|---|---|---|---|---|
| fifo | 0.72 | 0.72, 0.72, 0.72 | 3.47 |  |  |
| prio | 0.72 | 0.72, 0.72, 0.72 | 3.67 | tie on SLO-load (1.00, 1.00, 0.99) | tie on SLO-load (1.00, 1.00, 0.99) |
| prio_edf | 0.72 | 0.72, 0.72, 0.72 | 3.66 | tie on SLO-load (1.00, 1.00, 1.00) | tie on SLO-load (1.00, 1.00, 1.00) |
| hinted | 0.90 | 0.90, >=0.90, >=0.90 | 0.96 | better on SLO-load (1.25, 1.25, 1.25) | better on SLO-load (1.25, 1.25, 1.25) |
| hinted+rx | 0.90 | 0.89, >=0.90, 0.90 | 1.03 | better on SLO-load (1.24, 1.25, 1.24) | tie on SLO-load (0.99, 1.00, 0.99) |
| edf | 0.72 | 0.72, 0.72, 0.72 | 3.64 | tie on SLO-load (1.00, 1.00, 1.00) | tie on SLO-load (1.00, 1.00, 1.00) |

At ρ = 0.80 (offered 224800 req/s):

| config | sent | answered | short p99 | short mean | long p99 | long mean | liar p99 | liar mean |
|---|---|---|---|---|---|---|---|---|
| fifo | 223352 | 100.0% | 144 | 26.1 | 188 | 71.0 | 190 | 71.4 |
| prio | 223099 | 100.0% | 142 | 25.7 | 188 | 70.7 | 193 | 70.7 |
| prio_edf | 222598 | 100.0% | 147 | 26.2 | 193 | 71.2 | 191 | 71.1 |
| hinted | 222863 | 100.0% | 75 | 20.7 | 235 | 74.7 | 121 | 65.8 |
| hinted+rx | 223190 | 100.0% | 62 | 19.2 | 249 | 76.3 | 107 | 64.3 |
| edf | 223149 | 100.0% | 149 | 26.3 | 194 | 71.5 | 195 | 71.3 |

At ρ = 0.90 (offered 253000 req/s):

| config | sent | answered | short p99 | short mean | long p99 | long mean | liar p99 | liar mean |
|---|---|---|---|---|---|---|---|---|
| fifo | 251055 | 100.0% | 347 | 60.8 | 393 | 105.8 | 391 | 106.3 |
| prio | 251602 | 100.0% | 367 | 64.2 | 414 | 109.6 | 416 | 109.3 |
| prio_edf | 251355 | 100.0% | 366 | 64.0 | 411 | 109.2 | 418 | 109.0 |
| hinted | 250949 | 100.0% | 95 | 33.2 | 526 | 119.3 | 141 | 78.3 |
| hinted+rx | 250946 | 100.0% | 80 | 27.3 | 567 | 128.9 | 125 | 72.5 |
| edf | 251117 | 100.0% | 364 | 62.8 | 416 | 108.5 | 417 | 108.6 |

- `hinted` stays at 0.90. Short requests' p99 at ρ = 0.9 is 95 µs, against 85 in *duration*: most of the gain survives 10% of long requests lying.
- With `+rx`, the long kind's p99 is 567 vs 526 µs against its 550 µs SLO, and `hinted+rx` crosses at 0.89 in 2 of 3 repeats.
- Prediction: held.

### mixed: every hint given; class and deadline disagree

![mixed](plots/v2-w6-mixed-hints-v2.png)

| config | SLO-load (median) | per repeat | worst p99/SLO at top | vs fifo | vs the rung below |
|---|---|---|---|---|---|
| fifo | 0.72 | 0.72, 0.72, 0.72 | 3.45 |  |  |
| fifo+rx | 0.72 | 0.72, 0.72, 0.72 | 3.91 | tie on SLO-load (0.99, 0.99, 0.99) | tie on SLO-load (0.99, 0.99, 0.99) |
| prio | >=0.90 | >=0.90, >=0.90, >=0.90 | 0.85 | better on SLO-load (1.24, 1.24, 1.24) | better on SLO-load (1.24, 1.24, 1.24) |
| prio+rx | >=0.90 | >=0.90, >=0.90, >=0.90 | 0.60 | better on SLO-load (1.24, 1.24, 1.24) | better on p99/SLO at top load (0.71, 0.71, 0.71) |
| prio_edf | >=0.90 | >=0.90, >=0.90, >=0.90 | 0.82 | better on SLO-load (1.24, 1.24, 1.24) | tie on p99/SLO at top load (0.96, 0.96, 0.96) |
| prio_edf+rx | >=0.90 | >=0.90, >=0.90, >=0.90 | 0.58 | better on SLO-load (1.24, 1.24, 1.24) | better on p99/SLO at top load (0.71, 0.71, 0.71) |
| hinted | >=0.90 | >=0.90, >=0.90, >=0.90 | 0.82 | better on SLO-load (1.24, 1.24, 1.24) | tie on p99/SLO at top load (1.00, 1.00, 1.00) |
| hinted+rx | >=0.90 | >=0.90, >=0.90, >=0.90 | 0.58 | better on SLO-load (1.24, 1.24, 1.24) | better on p99/SLO at top load (0.71, 0.71, 0.71) |
| edf | 0.73 | 0.73, 0.73, 0.73 | 3.33 | tie on SLO-load (1.01, 1.01, 1.01) | worse on SLO-load (0.81, 0.82, 0.81) |
| edf+rx | 0.73 | 0.73, 0.73, 0.73 | 3.44 | tie on SLO-load (1.00, 1.01, 1.01) | worse on SLO-load (0.81, 0.81, 0.81) |

At ρ = 0.80 (offered 224800 req/s):

| config | sent | answered | tight p99 | tight mean | loose p99 | loose mean | bulk p99 | bulk mean |
|---|---|---|---|---|---|---|---|---|
| fifo | 223332 | 100.0% | 145 | 26.2 | 143 | 26.1 | 190 | 71.2 |
| fifo+rx | 223306 | 100.0% | 151 | 26.7 | 150 | 26.6 | 196 | 71.7 |
| prio | 223271 | 100.0% | 71 | 20.2 | 71 | 20.3 | 224 | 73.7 |
| prio+rx | 223065 | 100.0% | 58 | 18.7 | 58 | 18.7 | 231 | 75.3 |
| prio_edf | 223076 | 100.0% | 69 | 18.8 | 75 | 21.0 | 227 | 74.2 |
| prio_edf+rx | 223294 | 100.0% | 57 | 16.9 | 62 | 19.4 | 235 | 75.7 |
| hinted | 223200 | 100.0% | 68 | 18.8 | 75 | 20.9 | 221 | 73.6 |
| hinted+rx | 223150 | 100.0% | 57 | 16.8 | 62 | 19.3 | 232 | 75.1 |
| edf | 223045 | 100.0% | 134 | 24.4 | 263 | 33.8 | 180 | 69.5 |
| edf+rx | 222905 | 100.0% | 139 | 24.3 | 284 | 37.5 | 184 | 69.5 |

At ρ = 0.90 (offered 253000 req/s):

| config | sent | answered | tight p99 | tight mean | loose p99 | loose mean | bulk p99 | bulk mean |
|---|---|---|---|---|---|---|---|---|
| fifo | 250787 | 100.0% | 345 | 62.6 | 347 | 62.4 | 391 | 107.5 |
| fifo+rx | 251152 | 100.0% | 391 | 68.3 | 394 | 68.5 | 437 | 113.6 |
| prio | 250740 | 100.0% | 85 | 32.4 | 85 | 32.4 | 505 | 119.8 |
| prio+rx | 251218 | 100.0% | 60 | 26.1 | 60 | 26.2 | 561 | 129.5 |
| prio_edf | 250871 | 100.0% | 82 | 28.7 | 91 | 33.6 | 508 | 120.3 |
| prio_edf+rx | 251143 | 100.0% | 58 | 22.3 | 68 | 27.5 | 553 | 128.3 |
| hinted | 251184 | 100.0% | 82 | 28.6 | 91 | 33.4 | 491 | 117.8 |
| hinted+rx | 251119 | 100.0% | 58 | 22.3 | 68 | 27.3 | 519 | 124.5 |
| edf | 250764 | 100.0% | 333 | 56.4 | 539 | 97.6 | 383 | 101.3 |
| edf+rx | 251022 | 100.0% | 344 | 56.1 | 551 | 109.4 | 392 | 101.2 |

- `prio` = `prio_edf` = `hinted` ≥ 0.90, as predicted; `hinted` = `prio_edf` exactly, a construction check. Bulk work pays: its p99 at ρ = 0.9 is 25–35% above fifo's (30–58% with `+rx`).
- **`edf` = 0.73, a tie with fifo, failing on both scored kinds** (tight p99 333 µs, loose 539 µs at ρ = 0.9).
- The prediction (`edf` ≈ 0.85, failing on loose) was **wrong in magnitude and mechanism.** The second amendment gave tight and bulk the same 100 µs deadline, so `edf` serves them in arrival order, and tight waits behind 50 µs bulk jobs. In effect *mixed* tested "equal deadline offsets reduce EDF to FIFO". It does not show that class must come before deadline: the ladder's class-first order is justified by what the hints mean, not by this measurement.

### cores: core count and burstable cores

**2, 4 and 6 cores:** *class*'s traffic under `fifo`, `prio`, `hinted` and `hinted+rx`.

![cores, 2 cores](plots/v2-w5-cores-v2-cores2.png)

![cores, 6 cores](plots/v2-w5-cores-v2-cores6.png)

2 cores:

| config | SLO-load (median) | per repeat | worst p99/SLO at top | vs fifo | vs the rung below |
|---|---|---|---|---|---|
| fifo | 0.57 | 0.57, 0.57, 0.58 | 5.77 |  |  |
| prio | >=0.90 | >=0.90, >=0.90, >=0.90 | 0.89 | better on SLO-load (1.58, 1.57, 1.54) | better on SLO-load (1.58, 1.57, 1.54) |
| hinted | >=0.90 | >=0.90, >=0.90, >=0.90 | 0.89 | better on SLO-load (1.58, 1.57, 1.54) |  |
| hinted+rx | >=0.90 | >=0.90, >=0.90, >=0.90 | 0.60 | better on SLO-load (1.58, 1.57, 1.54) | better on p99/SLO at top load (0.67, 0.67, 0.67) |

4 cores:

| config | SLO-load (median) | per repeat | worst p99/SLO at top | vs fifo | vs the rung below |
|---|---|---|---|---|---|
| fifo | 0.73 | 0.72, 0.73, 0.73 | 3.60 |  |  |
| prio | >=0.90 | >=0.90, >=0.90, >=0.90 | 0.84 | better on SLO-load (1.24, 1.24, 1.24) | better on SLO-load (1.24, 1.24, 1.24) |
| hinted | >=0.90 | >=0.90, >=0.90, >=0.90 | 0.84 | better on SLO-load (1.24, 1.24, 1.24) |  |
| hinted+rx | >=0.90 | >=0.90, >=0.90, >=0.90 | 0.59 | better on SLO-load (1.24, 1.24, 1.24) | better on p99/SLO at top load (0.70, 0.70, 0.70) |

6 cores:

| config | SLO-load (median) | per repeat | worst p99/SLO at top | vs fifo | vs the rung below |
|---|---|---|---|---|---|
| fifo | 0.79 | 0.79, 0.79, 0.78 | 2.58 |  |  |
| prio | >=0.90 | >=0.90, >=0.90, >=0.90 | 0.84 | better on SLO-load (1.14, 1.14, 1.15) | better on SLO-load (1.14, 1.14, 1.15) |
| hinted | >=0.90 | >=0.90, >=0.90, >=0.90 | 0.84 | better on SLO-load (1.14, 1.14, 1.15) |  |
| hinted+rx | >=0.90 | >=0.90, >=0.90, >=0.90 | 0.60 | better on SLO-load (1.14, 1.14, 1.15) | better on p99/SLO at top load (0.70, 0.71, 0.71) |

- **Ordering's gain shrinks as more cores pool the queue.** At ρ = 0.9, fifo's short-request p99/SLO is 5.77, 3.60 and 2.58 on 2, 4 and 6 cores, against 0.89, 0.84 and 0.84 for `prio`. The runqueue wait `prio` removes is 81 → 7, 36 → 5 and 22 → 4.5 µs. The SLO-load ratios (medians ≥ 1.57, ≥ 1.24, ≥ 1.14) are lower bounds, because `prio` is censored at the top of the grid.
- **Caladan balances load at two levels, and both were measured per request.** At ρ = 0.9, idle cores steal the *packet processing* of 10%, 25% and 34% of requests on 2, 4 and 6 cores, and steal the *threads* of 9%, 15% and 19% under fifo. Stealing is higher at light load: 44% of packets at ρ = 0.5 in *class*. The per-variant tables, with the time split, are `results/w5-cores/v2/tables-cores*.md` and `perkind-cores*.md`.

**Burstable cores:** 2 guaranteed and 2 burstable cores next to a best-effort batch job (the rerun, session `v2b`, with a fresh server per level). The pre-registered prediction: at ρ ≥ 0.6, the batch job's work rate is at least 5% lower under `prio` and `hinted` than under `fifo`.

![cores, burst variant, rerun](plots/v2-w5-cores-v2b-burst.png)

- **No effect of ordering on the IOKernel's core grants was detected, in the runs where the cores were granted. The prediction failed.** Every policy used the same cores (3.10–3.12 at ρ = 0.7 and 3.43–3.45 at 0.8, over healthy runs). Paired within each repeat at loads where both runs were healthy, the batch job's rate relative to fifo was 0.955–1.004 for `prio` (4 pairs), 1.000–1.028 for `hinted` (5) and 0.996–1.004 for `hinted+rx` (3). None reaches the predicted 5% drop.
- **Post hoc, untested:** grants may simply track the total work, leaving the order no room to matter.
- Separately, 12 of the 36 runs at ρ ≥ 0.6 collapsed, under every policy, losing up to 40% of requests ([Limitations](#limitations); every collapsed run is listed in [results/numbers-v2.md](results/numbers-v2.md)).

## Overhead

Measured three ways.

**1. The pick itself (microbenchmark).** [pickbench](pickbench/pickbench.c) compiles the policies unchanged and times one pick (the choice, plus closing the gap in the ring) on random hints, by runqueue depth, with the threads in cache, or flushed ("cold"). Median cycles per pick ([pickbench/results-v2-hp070.csv](pickbench/results-v2-hp070.csv)):

| policy | depth 2 | depth 4 | depth 8 | depth 16 | depth 32 | depth 32, cold |
|---|---|---|---|---|---|---|
| `fifo` | 16 | 16 | 16 | 16 | 16 | 8 |
| `prio` | 68 | 80 | 104 | 180 | 288 | 832 |
| `prio_edf` | 72 | 84 | 124 | 244 | 436 | 908 |
| `hinted` | 68 | 84 | 124 | 244 | 428 | 900 |
| `edf` | 72 | 84 | 128 | 252 | 456 | 936 |

![pickbench](plots/pickbench.png)

The pre-registered "all key policies within 15% of each other at every depth" **failed** for `prio`, which costs less than the others in cache at depths 8 to 32 (288 against 428–456 cycles at depth 32). A likely reason, not tested: `prio`'s 2-bit class gives fewer distinct key values, so its "new minimum" branch is easier to predict.

**2. In real runs** (*class*, session `v2cost`, per-pick counters on): 52–68 cycles per policy call for every key policy at ρ = 0.8–0.9, and 38–68 over all loads. That includes timing the call: `fifo`, whose choice is immediate, measures 28–30. The policy uses at most 0.11% of the server's CPU, and a pick sees 1.3–2.9 threads on average at ρ = 0.8–0.9 ([numbers](results/numbers-v2.md)).

**3. Capacity at saturation (*overhead*, a deliberate worst case).** 1 µs requests on 2 cores, and every thread carries identical hints, so every pick scans the whole ring (32 deep at saturation). The capacity knee is the highest offered load at which every repeat has zero drops and p99 ≤ 70 µs. Each level runs on a fresh server for 10 s. The search uses a 40 k grid, then a 10 k grid inside each configuration's bracket, 2 repeats each. "Contiguous" is the highest load below which every tested load passed ([knee.md](results/w1-overhead/v2/knee.md)).

| configuration | knee | vs `fifo` | contiguous |
|---|---|---|---|
| `stock` | 1.30 M | +4.0% | 1.30 M |
| `fifo` | 1.25 M | +0.0% | 1.25 M |
| `prio` | 1.22 M | -2.4% | 1.22 M |
| `prio_edf` | 1.21 M | -3.2% | 1.18 M |
| `hinted` | 1.19 M | -4.8% | 1.19 M |
| `hinted+rx` | 1.16 M | -7.2% | 1.16 M |
| `edf` | 1.21 M | -3.2% | 1.21 M |

Against the pre-registered predictions:
- **`stock` above `fifo` by more than one 10 k step:** holds. Carrying hints costs 4% here: the classifier on every packet, and the hint fields.
- **Each key policy within 5% of `fifo`:** holds by the pre-registered rule, at the margin, and not robustly. `hinted` is at −4.8%, one step from the bound; `prio_edf`'s contiguous knee is 1.18 M (−5.6%); each level ran only twice.
- **`hinted+rx` has the lowest knee:** holds. `+rx` costs a further 2.5% (1.16 M against `hinted`'s 1.19 M).
- **The four key policies within one 10 k step of each other:** **fails.** They span three steps (1.19–1.22 M, 2.5%), with `hinted` lowest. One step is about the run-to-run noise here: `prio_edf` passes 1.20 M and 1.21 M in both repeats, but 1.19 M in only one.

Below saturation, the policy's cost does not show in latency (item 2).

## Where a request's time goes

Client and server share one node's clock, so every request's latency splits into parts: client lag; *send → enqueue* (delivery, and waiting in the receiving core's RX queue until the packet becomes a thread); the runqueue; the handler; and the reply path. The parts agree with the client's own latency to within 0.5 µs on average, its µs truncation. Rare outliers of about 180 µs exist. Repeats of the same cell with and without one agree within run-to-run spread (for example, *class* `hinted+rx`'s slowest-1% send → enqueue is 44.5 µs with an outlier, against 45.1 and 45.1 without), so the tail numbers stand.

![class at rho 0.9](plots/v2-w2b-hol-class-v2-split.png)

**Short requests in *class* at ρ = 0.9:**
- **fifo:** the tail is head-of-line blocking in the runqueue. The slowest 1% wait 420 µs there.
- **Class-aware ordering removes that almost entirely:** 8 µs. The tail moves to send → enqueue: 78 µs.
- **The rest of the path is flat with load:** the reply path stays at 2.1 µs from ρ = 0.5 to 0.9, and the client lag at −4 µs.
- **send → enqueue grows** from 3 µs to 20 µs (mean), identically under every policy without `+rx`.
- **In the slowest 1%,** only 1.3% of these packets were stolen (27% overall): they waited on their own core's RX queue behind a long handler.

**`+rx` moves that waiting into the runqueue,** where a policy can order it: the slowest 1% falls from 78 to 45 µs, and p99 from 84 to 60 µs.

![deadlines at rho 0.9](plots/v2-w3-deadlines-v2-split.png)

**The `+rx` interaction.** Pre-registered: hint-aware policies gain 20–45%, and fifo stays within ±10%. The falsifier fired in part. The pattern, **post hoc** ([numbers](results/numbers-v2.md)):
- **A kind gains only if its policy ranks it above the work it now overtakes.** At ρ = 0.9, 15 kind–policy cells are lower in every repeat: *class*'s and *duration*'s short kind and *mixed*'s tight kind by 29%, *mixed*'s loose kind by 25–29%, *duration-mislabeled*'s short and lying kinds by 11–18%, and *deadlines*' tight kind under deadline-aware rules by 48%, above the pre-registered 20–45% range.
- **No other kind gains.** Of the other 25 cells, 13 are worse in every repeat, by 5–46%, and 12 are ties or inconclusive (−10% to +24%). The worse ones include every kind under orders whose hint carries no information in that workload: `prio` on *deadlines*, `edf` on *class*, and fifo, which rose up to +20% on *deadlines* and +14% on *mixed*, violating the pre-registered ±10%.

## The queueing explanation

**Pre-registered check: failed.** Mean waits were predicted with textbook formulas ([lib/queueing.py](lib/queueing.py)): pooled M/G/k (Allen–Cunneen) and per-core M/G/1, with Cobham's priority split. Measured as growth over ρ = 0.5, net of handler time, the check passes in only 40 of 180 cells ([numbers](results/numbers-v2.md)):
- the fifo-like cells measure 1.25–1.99× the pooled prediction (*deadlines*' `fifo` and `prio` 1.68–1.99×, the others 1.25–1.55×); 3 of them pass (*duration-mislabeled* `prio` at ρ = 0.8, at 1.25×);
- the favoured kinds are above even the per-core bound (*class* short under `prio` at 0.9: 21.6 µs vs 4.0–12), except four *mixed* `edf` cells (tight and bulk at ρ = 0.8 and 0.85), which land inside the bracket;
- 33 of the 36 deferred cells land inside the bracket.

**Pre-registered secondary check: holds** ([stages.py](stages.py), [table](results/stages-v2.md)). The busy fraction includes packet processing, so it exceeds ρ: 0.838, 0.885 and 0.932 at ρ = 0.8, 0.85 and 0.9 in *class*. At the measured busy fraction, the pooled prediction for fifo is within −1% to +10% of the measured growth in all 15 fifo cells (five workloads, ρ = 0.8–0.9). At the nominal ρ it is 22–50% short. The quantitative SLO-load misses come from the same gap, and are reported as one finding: fifo-like rungs 0.72–0.76 (predicted 0.75–0.85), and *deadlines*' deadline rung 0.82 (predicted 0.85–0.9).

**Post hoc: two stages.** A request waits first in a FIFO stage every policy shares (send → enqueue), then in the runqueue, which the policy orders.

- **The runqueue stage** ([stages.py](stages.py)). Subtracting the measured first stage leaves the favoured kinds' runqueue part. **3 of 4 fall inside the priority model's bracket** at the busy fraction, and *mixed* tight falls below it. The bracket spans about 3× (pooled to per core), so this is weak evidence, not a match:

| kind | measured | predicted (pooled – per core) |
|---|---|---|
| class: short | 4.8 µs | 4.2–12 |
| deadlines: tight | 1.8 µs | 1.0–3 |
| mixed: loose | 6.1 µs | 4.6–13 |
| mixed: tight | 1.4 µs | 3.2–8 (below) |

- **The first stage, held-out test** ([heldout.py](heldout.py), [table](results/heldout-v2.md)). Two forms were tried, both fitted on *class* only and both reported, so the better one's error is optimistic: linear in the per-core residual work R = ρ·E[S²]/2E[S], and the Pollaczek–Khinchine shape R/(1−ρ).
  - **The form is tested only on *deadlines*,** the one held-out workload with another service mix. The P-K form transfers there only at light load: +4% at ρ = 0.5, then −28% to −38% at ρ ≥ 0.8. The linear form fails outright.
  - **Policy-independence holds.** *duration*, *duration-mislabeled* and *mixed* share *class*'s cores and service mix, so the direct test is *class*'s own measurement. They match it within a median 0.6% (−1.7% to +0.6%) at every load: the stage does not depend on policy.
  - **Core count matters.** On 2 cores the stage is 29–97% above *class*'s (4 cores), and on 6 cores 16–30% below. That packet stealing pools it is a post-hoc guess, and untested.

## Noise and the decision rule

- **The decision rule** is stated in [How to read this report](#how-to-read-this-report).
- **A/A tests.** The configurations identical by construction were compared on every kind's p99 at ρ = 0.8, 0.85 and 0.9, pair by pair ([numbers](results/numbers-v2.md); the spread of medians is printed by `./v2.py --scorecard v2`):
  - **Medians** differ by 0–4.8% on scored kinds at ρ = 0.8 and 0.9, except one group at 8.4% (*duration-mislabeled*'s fifo-like rungs at 0.9), and by up to 10% on price kinds.
  - **Per repeat,** paired ratios range 0.80–1.11 at ρ = 0.9 (widest in *duration-mislabeled*'s fifo-like cells near saturation).
  - **The rule held up:** because it needs all three repeats beyond ±5% on the same side, it called none of the 147 A/A comparisons different (86 ties, 61 inconclusive).
  - **Consequence:** price differences *between* hint-aware configurations are within this noise, so only differences against fifo are reported.
- **Predictions were committed before the runs** they predict, and the identical-by-construction cells are reported as construction checks, never as wins.

## Limitations

- **One node.** Server and client share it through the IOKernel's loopback, with no directpath. Absolute latencies include that path; comparisons are within identical conditions.
- **Synthetic CPU-only handlers** with constant service times per kind. Hints are set per request kind by a classifier.
- **ρ omits packet processing.** The busy fraction runs about 0.03–0.06 above ρ.
- **Rare timing outliers.** In 306 of 2232 (configuration, load, kind, repeat) cells of *class*, *deadlines*, *duration*, *duration-mislabeled*, *mixed* and the core-count variants of *cores*, at least one request's timestamps disagree with the client's own measurement by more than 5 µs (up to 246 µs). They barely move the means, but can enter the slowest-1% subsets.
- **send → enqueue mixes delivery and RX-queue wait.** There is no IOKernel arrival stamp. Delivery is attributed from the flat reply path and the light-load value.
- **Stealing is not hint-aware.** An idle core steals threads and packets in arrival order; hint-aware stealing is not tested here.
- **The smoke run.** A one-repeat harness check of `fifo` and `hinted+rx` on *class* ran between the first and second design amendments (data committed in 699fc28). It is not used in any result.
- **The burst variant of *cores* (2 guaranteed + 2 burstable cores, a best-effort batch job).**
  - **First runs (session `v2`):** one server instance swept all six levels. Many levels collapsed: 19 of 36 runs at ρ ≥ 0.6 (fifo 3/9, `prio` 7/9, `hinted` 3/9, `hinted+rx` 6/9). Collapsed means a failed level, unanswered requests (infinite p99), or p99 > 100 ms. In two of them the server stayed at exactly 2.0 cores with zero parks; the others ran at 2.0–3.2 cores. Collapses were not monotone in load, and the batch job's rate was lost to a harness bug.
  - **Diagnostic (session `diag`):** fifo at ρ = 0.7, a fresh server for each of 6 runs, IOKernel statistics on. All 6 were healthy: 3.1 cores, about 55 k batch-job preemptions per run, and the batch job at about 1.70 M units/s.
  - From that diagnostic, the third amendment concluded that the collapses came from state carried over between levels. **The rerun refuted that.**
  - **The rerun (session `v2b`):** a fresh server per level, prediction unchanged. Collapses still occurred at random levels from ρ = 0.6 up: fifo 3/9, `prio` 3/9, `hinted` 2/9 and `hinted+rx` 4/9, 12 of 36 runs. In 9 of the 12, the server ran at 2.0–2.6 cores while the batch job ran at 1.81–1.83 M units/s, faster than at the lowest load (1.78–1.79 M): the IOKernel did not reclaim the burstable cores. In the other 3, the server had 2.5–3.2 cores and the batch job 1.63–1.69 M. The diagnostic's 6 healthy runs happened to fall at a level that was healthy in all 3 rerun repeats of fifo.
  - **Why the IOKernel sometimes fails to reclaim cores** from a best-effort job here (one node, loopback, `noht`) is not diagnosed. It occurs under every policy.
  - **The pre-registered question was answered from the healthy runs:** no policy effect on cores granted (within 0.06 cores at a load) or on the batch job's rate (paired ratios −4.5% to +2.8%).
- **Runtime changes merged after the measurements:** review fixes to the hints API and scheduler, merged into this branch. The runs used commits 699fc28, de795fb and 87114c2, whose runtime, IOKernel and loadgen code are identical (last changed in 1d015ce). The later changes' expected effect on these runs is nil or tiny, but they have not been re-measured:
  - **Plain-FIFO gate.** A runqueue stays FIFO until a thread gets a class or a policy is set. Every configuration here sets `runtime_sched_policy`, so the gate is open from startup. Each pop with two or more threads queued now reads one more flag.
  - **Runtime service threads run as HIGH.** These are TCP, RCU, ARP and the stats responder. In these UDP-only runs they are rarely runnable. The stats responder answers once per load step.
  - **Counters.** `pick_high` and `wait_cycles_high` no longer include those service threads. A new `sched_active` stat is reported. No table here uses either.
  - **Loadgen.** `ClientDeadlineMet` compares exact latencies instead of whole microseconds. No table here uses it: the metrics are latency-based. A segment's "flat reply path" term now uses the exact latency too.
  - **Tidy-ups without behaviour change:** the sort key's setter, comments, `runtime_sched_softirq_first` now rejecting values other than 0 and 1, and named constants in loadgen.

## Reproducing

The analysis, from the committed data (Python 3 with matplotlib):

```
cd study
./v2.py w2b-hol-class v2                  # tables.md, perkind.md, plots/v2-w2b-hol-class-v2.png
./v2.py w5-cores v2 --variant cores2      # likewise for a variant of cores (cores4, cores6, burst)
./v2.py w5-cores v2b --variant burst      # the burst rerun
./v2.py --split short w2b-hol-class v2    # the time-split figure (also: --split tight w3-deadlines v2)
./v2.py --scorecard v2                    # the scorecard, then the A/A spread of medians
./v2.py --knee w1-overhead v2             # overhead capacity
./v2.py --numbers v2                      # results/numbers-v2.md
./stages.py v2                            # results/stages-v2.md
./heldout.py v2                           # results/heldout-v2.md
pickbench/plot.py                         # plots/pickbench.png
(cd .. && make check-sched-policy)        # the policy unit test, tests/unit/sched_policy.c
```

The branch holds each session's summaries (`summary.csv`, `segments.csv`, `counters.csv`, `meta.json`), from which every command above runs. The client's raw output and the IOKernel logs (`raw/` in each session) are in the release [hint-study-data-v2](https://github.com/mrigankpawagi/caladan/releases/tag/hint-study-data-v2), which holds `study/results/` as of 70b9c49. To restore them, at the repository root:

```
gh release download hint-study-data-v2 --repo mrigankpawagi/caladan
sha256sum -c SHA256SUMS
tar xzf hint-study-data-v2.tar.gz
```

New runs need a node set up for Caladan and a `nodes.json` (from [nodes.json.example](nodes.json.example)). [README.md](README.md) describes the harness, the sessions and the two-stage knee search of *overhead*. `run.py` builds the code under test with `CONFIG_SCHED_TRACE=y`, which records the per-request data the time split needs; the measured commits made the same stores unconditionally.

```
./run.py workloads/w2b-hol-class.json --session mine   # every configuration, 3 repeats
./v2.py w2b-hol-class mine
```
