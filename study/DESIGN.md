# Scheduling hints in Caladan: study design

**Pre-registered 2026-12-01**, before the first measured run (the git timestamp of the commit that adds this file is the record). Any later change is a dated note at the end; nothing above it is edited after the first run. Earlier exploratory rounds are in git history (tag `hint-study-data-v2`); they inform the predictions.

## 1. Purpose and questions

Caladan runs each core's ready threads in arrival order. An application can attach **hints** to a request's thread: a **class** (HIGH, NORMAL, LOW), a **deadline**, and a **duration** (expected service time). This study measures whether ordering by hints is worth it, what it costs, and who pays.

| | question (professor's planning review) | answered in |
|---|---|---|
| **A** | Which workloads? | §4 |
| **B** | Which graphs? Latency by request type; impact and overhead of several classes; does it scale? | §7 |
| **C** | Which policies? How is time divided among classes? Is starvation a concern? Is preemption needed? | §5, §6 (preemption: not this round) |

| earlier review (PR #5) | answered by |
|---|---|
| 1. Is overhead in a policy's cost? | SLO-load is end to end, so pick cost is inside it; the *overhead* knee and pickbench isolate it (F7, F8) |
| 2. Work stealing; scaling, uneven per-core load | cores 2/4/6/8, the skewed variant, stolen packets and threads per class (F9) |
| 3. Explainable policies | a prefix of one sort key; each option one rule with an SLO-derived constant |
| 4. Workloads explainable from service times | §4, with model predictions in §9 |
| 5. A best policy, simple and cheap | the report names one (SLO-load, cost, starvation) |

## 2. Terms

| term | meaning |
|---|---|
| kind | one request type in a workload, with a fixed service time and fixed hints |
| ρ | rate × mean handler time (measured in place) ÷ server cores; excludes packet processing |
| p99 | a kind's 99th-percentile client latency; unanswered = infinite |
| SLO | a p99 target; **every kind has one** (§4) |
| served | responses per second ≥ 99% of requests sent per second, **and** unanswered ≤ 0.1% of sent |
| pass | every kind is served and meets its SLO |
| SLO-load | highest ρ that passes, to 0.01 (§8.1); one value per configuration, workload, repeat |
| paired rule | repeat *r* of A vs repeat *r* of B: **higher**/**lower** if every ratio is > 1.05 / < 0.95; **tie** if all within ±5%; else **inconclusive** |
| collapse | > 1% unanswered, p99 > 100 ms, or the level failed to run; a failure, never excluded |
| starves | a class is not served while another class is |

## 3. Setup

| item | value |
|---|---|
| nodes | CloudLab xl170 only: Intel Xeon E5-2640 v4, 10 cores; ConnectX-4 Lx, firmware ≥ 14.32 (14.18 fails DPDK). A pair = server + client. |
| windows (UTC) | Dec 1 22:00 – Dec 2 04:00, 1 pair; Dec 2 06:00–16:00, 2 pairs; Dec 3 08:00 – Dec 4 14:00, 2 pairs. Sessions resume across windows and pairs. |
| cores | IOKernel `ias noht`; core 0 control, core 1 dataplane, cores 2–9 kthreads (guaranteed, spinning): ≤ 8 server kthreads |
| client | loadgen `runtime-client`, UDP, Poisson, up to 8 kthreads (set by calibration); 32 connections per server core |
| code | `main` 0c9217a (merged PRs #2, #4, #8, #9 `+cap`/`+promote`, #10 loadgen per-connection weights and per-kind wait/count output) + `study/` at the commit that adds this file |
| builds | hints: `CONFIG_THREAD_HINTS=y CONFIG_SCHED_TRACE=y`; `stock`: `CONFIG_THREAD_HINTS=n`, trace on. Clock 2.4 GHz, no turbo, recorded per run. |
| calibration | window 1: handler time per service time (defines ρ); client headroom per kthread count; `stock`'s light-load p99 on *overhead* (knee bound) |
| trace | server stamps per request: runqueue wait and handler time exact; rest = latency − server time |

## 4. (A) Workloads

The client picks each request's kind by its share of requests; a classifier sets its hints.

| column | meaning |
|---|---|
| service time (µs) | what the request really costs on the CPU |
| hint given to the scheduler | what the application tells the scheduler, written `class:deadline:duration` (µs; deadline relative to arrival; `–` = not given). It matches the service time everywhere except *duration-mislabeled*, where they differ on purpose. |
| SLO: p99 target (µs) | the kind's SLO, by the rule below |

**Non-preemptive floor.** Once a core starts a request, it runs it to completion. A request that arrives just after a 50 µs request started on its core waits up to 50 µs, whatever the policy. So the longest service time in the workload is a floor no policy can beat; only preemption could (§6).

**SLO rule.** If the kind has a deadline hint, its SLO is that deadline. Otherwise SLO = longest service time in the workload + 10 × the kind's own service time (its value in the service-time column). The first term is the floor; the second allows up to ten times the kind's own work for queueing and network. On *class*: short 50 + 10 × 5 = 100 µs; long 50 + 10 × 50 = 550; batch 550. Every SLO is above the kind's light-load latency; the closest is *deadlines*' tight, ≈ 40 µs at light load against its 50 µs SLO.

| workload | isolates | kind (share of requests) | service time (µs) | hint given to the scheduler (class:deadline:duration) | SLO: p99 target (µs) |
|---|---|---|---|---|---|
| **class** (4 cores) | class alone | short (0.7) | 5 | HIGH:–:– | 100 |
| | | long (0.2) | 50 | NORMAL:–:– | 550 |
| | | batch (0.1) | 50 | LOW:–:– | 550 |
| **deadlines** (4) | deadline within one class | tight (0.2) | 10 | HIGH:50:10 | 50 |
| | | loose (0.8) | 10 | HIGH:500:10 | 500 |
| **duration** (4) | duration alone | short (0.8) | 5 | NORMAL:–:5 | 100 |
| | | long (0.2) | 50 | NORMAL:–:50 | 550 |
| **duration-mislabeled** (4) | 10% of long claim 5 µs | short (0.8) / long (0.18) / liar (0.02) | 5 / 50 / 50 | NORMAL:–:5 / :50 / :5 | 100 / 550 / 550 |
| **mixed** (4) | all hints; class and deadline disagree (bulk due before loose) | tight (0.2) | 5 | HIGH:100:5 | 100 |
| | | loose (0.5) | 5 | HIGH:500:5 | 500 |
| | | bulk (0.2) | 50 | NORMAL:300:50 | 300 |
| | | batch (0.1) | 50 | LOW:550:50 | 550 |
| **cores** | *class*, *mixed* on 2, 6, 8 cores (4 = base) | | | | |
| **class, skewed** (4) | one core's flows carry 40% of requests, the others 20% each | | | | |
| **class, overload** (4) | ρ = 1.0–1.3 | | | | |
| **overhead** (2, 4, 6, 8) | cost at saturation; every pick scans a full runqueue | tiny (1) | 1 | HIGH:1000:1 | knee (§8.3) |
| **overhead, 3-class** (2) | three classes in one runqueue | tiny-h, -n, -l (⅓ each) | 1 | HIGH / NORMAL / LOW :1000:1 | knee |

**batch:** in *class* it equals long but for its class; in *mixed* its deadline is its SLO, so `edf` orders it by deadline like every other kind. **Skew:** a probe maps connections to server receive kthreads; PR #10's per-connection weights set the split; per-level counts per receive kthread verify it.

## 5. (C) Policies

The hints are packed once per thread into a 64-bit sort key: class (2 bits) | absolute deadline in µs (42) | duration in µs (20); a missing hint sorts last. A policy runs the queued thread with the smallest *prefix* of the key (ties: arrival order; helper threads first, except under `fifo`). Each kthread orders only its own runqueue (≤ 32 threads; beyond that an overflow list in arrival order). Stealing takes half of another kthread's queue in arrival order, **ignoring class**.

| configuration | reads | rule |
|---|---|---|
| `stock` | – | hints compiled out; arrival order (*overhead* only) |
| `fifo` | – | arrival order, in the hints build |
| `prio` | class | highest class first |
| `prio_edf` | class, deadline | then earliest deadline |
| `hinted` | class, deadline, duration | then shortest duration |
| `edf` (foil) | deadline | earliest deadline, ignoring class |
| `+rx` | option | `runtime_sched_softirq_first 1`: before each pick, turn arrived packets into threads; combines with every policy |
| `+cap`, `+promote` | option | anti-starvation (§6); not combined with `+rx` |

**Every configuration runs**, except four combinations the runtime rejects because they mean nothing by definition: `fifo+cap` and `fifo+promote` (`fifo` is already oldest-first), `edf+promote` (`edf` never reads class), and `+cap` with `+promote` (two anti-starvation rules at once).

| workload | configurations | count |
|---|---|---|
| class (base, overload, skewed), mixed, duration, duration-mislabeled | the **full set**: `fifo`, `prio`, `prio_edf`, `hinted`, `edf`; each of the five with `+rx`; `prio`, `prio_edf`, `hinted`, `edf` with `+cap`; `prio`, `prio_edf`, `hinted` with `+promote` | 17 each |
| deadlines | the five policies, each with and without `+rx`, plus `prio`, `prio_edf`, `hinted` and `edf` with `+cap` | 14 |
| cores 2, 6, 8 (*class*, *mixed*) | the five policies, each with and without `+rx` | 10 per workload and core count |
| overhead | `stock`, `fifo`, `prio`, `hinted`, `hinted+cap`, `hinted+promote`; on 2 cores a second `fifo` | 6 per core count (2 cores: 7) |

The options run where §6 lists them: not on *deadlines* (one class) or the cores variants. *Overhead* runs the subset above; pickbench (§8.4) measures the pick cost of every policy and option.

**A/A tests.** Some configurations should behave the same on a workload, because the hints that tell them apart are equal there (apart from helper threads, which every policy but `fifo` runs first). Both are run and measured like any other configuration. If the method calls such a pair different, that measures its noise; nothing is assumed (P15; the noise-limited rule in §8.5). Each group below is compared pair by pair.

| workload | expected to behave the same (plain, and the same groups with `+rx`) | with `+cap` or `+promote` |
|---|---|---|
| class (base, overload, skewed; cores) | `fifo` = `edf`; `prio` = `prio_edf` = `hinted` | `edf+cap` = `fifo`; `prio+cap` = `prio_edf+cap` = `hinted+cap`; `prio+promote` = `prio_edf+promote` = `hinted+promote` |
| deadlines | `fifo` = `prio`; `prio_edf` = `hinted` = `edf` | – |
| duration, -mislabeled | `fifo` = `prio` = `prio_edf` = `edf` | `prio+cap`, `prio_edf+cap`, `edf+cap`, `prio+promote`, `prio_edf+promote` = `fifo` (each orders by arrival, so an overdue or promoted thread is already the oldest) |
| mixed (and cores) | `prio_edf` = `hinted` (within a class, durations are equal) | `prio_edf+cap` = `hinted+cap`; `prio_edf+promote` = `hinted+promote` |

## 6. (C) Time division and starvation

### Two options (PR #9, unit- and hardware-tested before pre-registration)

| option | rule | constant (derived, not tuned) |
|---|---|---|
| `+cap`: `runtime_sched_cap_us <high> <normal> <low>` | A thread that has waited longer than its class's cap is **overdue**. Overdue threads of any class run oldest-first, before all others; otherwise the policy decides. Helper threads always first; runtime service threads use the HIGH cap. | cap = SLO − own duration, every class; 0 = none |
| `+promote`: `runtime_sched_promote_us <X>` | For every X µs waited, the class rises one step (LOW → NORMAL → HIGH); the policy orders it within that class by the rest of its key (`prio`: arrival). The class bits are computed at pick time. | X = lowest class's cap ÷ its steps to HIGH |

**Why HIGH has a cap:** without one, under NORMAL/LOW overload some lower thread is always overdue, so HIGH and the runtime's service threads would never run. The price: in overload `+cap` degrades toward oldest-first across all classes (P10).

"Waited" = time on a runqueue (kept across a steal), not as an unprocessed packet. Neither option reads SLOs, deadlines or durations at run time. Cost: one `rdtsc` plus a compare or two per queued thread (P13, P14).

| workload | `+cap` HIGH / NORMAL / LOW | `+promote` X | runs on |
|---|---|---|---|
| class (base, overload, skewed) | 95 / 500 / 500 | 250 | `prio`, `prio_edf`, `hinted` (both options); `edf+cap` |
| mixed | 495 (larger of tight 95, loose 495) / 250 / 500 | 250 | `prio`, `prio_edf`, `hinted` (both options); `edf+cap` |
| duration, -mislabeled | 0 / 500 / 0 | 500 | `prio`, `prio_edf`, `hinted` (both options); `edf+cap` |
| overhead | 500 / 500 / 500: all threads alike, so the order never changes (**pure cost**) | 250 | `hinted` (knee, every core count) |

No option is combined with `+rx`. On *mixed*, a promoted batch request keeps its deadline: `prio_edf` and `hinted` order it among bulk by deadline, `prio` by arrival (P5).

**Measured under every configuration:** per class, served fraction and CPU share (F3), p99, p99.9, max latency and max runqueue wait (F2, F6).

**Preemption: not this round.** The IOKernel preempts only after 100 µs (`runtime_quantum_us`); no handler exceeds 50 µs, so every run is effectively non-preemptive.

## 7. (B) Figures and tables

| # | content | question |
|---|---|---|
| F1, F2 | per kind against ρ (sweep), per configuration, median and range of repeats: p99 and SLO; mean; runqueue wait (mean, p99.9, max) | B: latency by type; C |
| F3 | per class: served fraction and CPU share against ρ, including overload | C: time division |
| F4 | scorecard: SLO-load per configuration and workload, binding kind marked | B, C |
| F5 | time per kind at ρ 0.8, 0.9: runqueue, handler, rest | B |
| F6 | favoured p99 against deferred p99 and max at ρ 0.85; deferred p99 ÷ fifo's at 0.8–0.9 | B: impact of classes; C |
| F7, F8 | cycles per pick against depth; knees per configuration and core count, with the A/A spread | B: overhead |
| F9 | SLO-load and favoured p99 at 0.9 against cores; stolen packets and threads by class; skewed vs balanced; knee per core | B: scaling |
| T1–T5 | SLO-load per repeat and verdicts; per-kind p99/mean/served at 0.8, 0.9; knee passes; A/A; predictions | all |

## 8. Procedure

### 8.1 SLO-load search (one configuration, one repeat)

1. Fresh IOKernel and server; 2 s warm-up at ρ = 0.3, discarded.
2. Test ρ = 0.40 (fail → "< 0.40") and 1.00 (pass → "≥ 1.00").
3. Bisect [0.40, 1.00] at the mid rounded to 0.01 until hi − lo ≤ 0.01. **SLO-load = lo** (8 levels).
4. After a level that did not pass, restart the server (with warm-up).

A **level** is 1 s ramp + 4 s measured (first 10% discarded), at the same offered rate for every configuration.

### 8.2 Sweeps, repeats, decisions

- **Sweep (figures):** ρ 0.50–1.00 by 0.05 on one server, low to high; restart after a collapse, stop after two in a row. Overload: ρ 1.0–1.3 by 0.1, fresh server per level.
- **Repeats:** 3 passes; a pass runs each configuration once (searches, then sweeps) on one pair, in an order shuffled by a recorded seed. If a repeat's SLO-load is > 0.05 from both others, 2 more passes run; the median of 5 is reported.
- **Decision rule:** the paired rule on SLO-load (secondary: each kind's p99 per sweep level), against `fifo`, the rung below, and (options) the plain policy.
- **A/A:** every pair within an A/A group (§5); a duplicate `fifo` in the 2-core knee; on cores 2 and 8, the two runs of `fifo` and of `hinted` (§10).

### 8.3 Overhead knee

A level (10 s, fresh server) passes if every kind is served and p99 ≤ 10 × `stock`'s light-load p99.

1. **Stage 1:** the grid of 8.5, 1 repeat → first failing level F.
2. **Stage 2:** 10 k grid, F − 60 k … F + 20 k (9 levels); 5 repeats on 2 cores, 3 on 4/6/8; configurations and levels shuffled per repeat.
3. **Knee:** highest L such that L and every stage-2 level below pass in ≥ 4 of 5 (≥ 2 of 3) repeats. Tie: within the 2-core `fifo` copies' spread (≥ one step); different: ≥ 2 steps beyond. Secondary: logistic 50% point.
4. If the client cannot reach 1.2 × the expected knee, that core count uses 2 µs requests.

### 8.4 Pickbench

Cycles per pick, every policy and option, clock pinned: depth 2–32, warm and cold; 1–3 classes; keys equal / 4 / all distinct; none or some overdue; 10 000 picks per cell.

### 8.5 Settled harness rules

- **Caps:** a class with several kinds takes the largest of their caps.
- **Knee stage 1:** a 40 k req/s grid of 10 levels, from 6 steps below to 3 above expected per-core capacity × cores (per-workload parameter: 650 k/core at 1 µs, 360 k at 2 µs); extended by 10 levels if none or the lowest fails.
- **Client-limited:** if the client sent < 97% of the target, the server restarts and the level is rerun once; if short again, the search reports "≥ lo (client-limited)".
- **Noise-limited:** if an A/A pair is called different, verdicts **of the same metric** whose ratios lie within its range are marked noise-limited (SLO-load pair → SLO-load verdicts; p99 pair at a level → p99 verdicts at that level).
- **New node pairs:** before a pair's first workload, check both NICs' firmware (≥ 14.32; a node below is replaced, not used) and rerun `cal-handler` (≈ 5 min). ρ keeps window 1's calibration throughout; any handler-time difference > 2% is reported.
- **Settled at pre-registration:** `+promote` X on *duration* is 500 µs (a NORMAL thread reaches HIGH at its cap); a search restarts the server only after a level that did not pass; the knee bound is 10 × `stock`'s light-load p99; connections = 32 × server cores; served = responses ≥ 99% of sends and unanswered ≤ 0.1%; cores 2 and 8 run `fifo` and `hinted` twice (window 2 and window 3) so every paired verdict stays within one pass, the copies doubling as an A/A test across pairs.

## 9. Pre-registered predictions

Prior knowledge: `lib/queueing.py` (mean waits: pooled M/G/k, per-core M/G/1, Cobham; `analyze.py --predict`; it orders `edf` by relative deadline); for tails (P2, P4, P5), the pooled non-preemptive simulator `lib/sim.py` (`analyze.py --simulate`, path +15–25 µs, 3 seeds; output committed in `results/model-sim.md`). It agrees with every number below except three, which are kept as stated: P6 (it gives 0.98: it has no packet processing, to which the 50 µs SLO is sensitive; the earlier measurement is the prior used), P9 (3.03× against ≤ 3×: borderline), P12 (no effect: its stealing is instant and free, the assumption skew tests); the earlier rounds (one node, loopback). Levels carry ±0.03.

| # | prediction | reason | refuted if |
|---|---|---|---|
| P1 | **class:** `fifo` = `edf` ≈ 0.66–0.74, short binds. `prio` = `prio_edf` = `hinted` ≈ 0.83–0.90, **batch** binds; higher than `fifo`. | Model: batch's `prio` wait at ρ ≈ 0.83 (pooled; 0.82 per core) equals the earlier NORMAL kind's at 0.9 (p99 ≈ 500 µs). | prio-family not higher than fifo; batch not binding |
| P2 | **class, options:** for each of `prio`, `prio_edf`, `hinted` (alike, P15): `+cap` ties plain; `+promote` higher (≈ 0.88–0.93). Batch max at ρ 0.85 ≤ ≈ 650 µs under both options (plain: above). Short p99 at 0.85 rises ≤ 20%. `edf+cap` ties `edf` and `fifo`. | Released at 500 µs, batch still ends ≥ ≈ 565 µs: `+cap` bounds the max, not the p99. Promoted to NORMAL at 250 µs, batch is older than nearly every queued long. `edf` orders *class* by arrival, so an overdue thread is already the oldest. Simulation: 0.84–0.86, same, 0.91. | an option lower than its plain policy; batch max not bounded under an option; `edf+cap` differs from `edf` |
| P3 | **`+rx`:** `fifo+rx` ties `fifo` everywhere, and so does `+rx` on every policy that orders a workload by arrival (the groups equal to `fifo` in §5). On *class* and *mixed*, at every core count, each `+rx` ties or is lower than plain. On *duration* and *-mislabeled*, `hinted+rx` ties or is higher. *Deadlines*: P6. | Earlier: `fifo+rx` tied on three workloads; a deferred kind binds *class*/*mixed* and `+rx` raised its p99 (501 → 521 µs); *duration* 0.90 vs ≥ 0.90. | an arrival-order `+rx` differs from plain; a `+rx` higher on *class*/*mixed* |
| P4 | **mixed:** `fifo` ≈ 0.66–0.74, tight binds. `prio`, `prio_edf` = `hinted` ≈ 0.83–0.90, tied, **batch** binds. `edf` higher, ≈ 0.88–0.95; bulk and batch bind together. | Batch is last under every class-first order (model mean wait 37 / 63 / 120 µs at ρ 0.80 / 0.85 / 0.90 for all three). `edf` uses absolute deadlines: batch is overtaken only by tight arriving < 450 µs, bulk < 250 µs, loose < 50 µs after it, so its wait stays bounded and all kinds' slack shrinks together. The model's relative order puts batch last for `edf` too (same 120 µs). Simulation: 0.84–0.86; `edf` 0.92. | the three not tied; batch not binding them; `edf` not higher than `hinted` |
| P5 | **mixed, options:** `hinted+promote` ≥ `prio+promote` (within the tie band), both ≥ plain; `prio+promote` bound by bulk, with lower batch p99 and higher bulk p99 at ρ 0.85–0.9. `+cap` ties plain (each of `prio`, `prio_edf`, `hinted`), but tight's max at 0.9 rises. `edf+cap` ties `edf`. `prio_edf` with each option ties `hinted` with it (P15). | Promoted to NORMAL (250 µs), batch is older than nearly every queued bulk: `prio` runs it first, `hinted` lets bulk due earlier go first. Overdue bulk (250 µs) runs before HIGH. Under `edf` an old request is already due first. Simulation: 0.87–0.88, 0.90; `+cap` = plain; `edf+cap` 0.92. | an option lower than plain; `prio+promote` higher than `hinted+promote`; `edf+cap` differs from `edf` |
| P6 | **deadlines:** `fifo` = `prio` ≈ 0.73–0.79. `prio_edf` = `hinted` = `edf` ≈ 0.79–0.85, higher. Each of these three with `+rx` ≥ 0.88, higher than plain; `fifo+rx`, `prio+rx` tie plain (P3). The four `+cap` configurations tie their plain policy (every kind is HIGH; a cap of 490 µs is rarely reached below saturation). | Earlier: 0.76, 0.82, ≥ 0.90 (`hinted+rx`) | deadline rung not higher than fifo; a deadline-ordering `+rx` not higher than plain |
| P7 | **duration:** `fifo`, `prio`, `prio_edf`, `edf` and their `+cap`/`+promote` ≈ 0.70–0.76, all tied (P15). `hinted` ≈ 0.87–0.93, higher. `hinted+cap`, `hinted+promote` **tie** `hinted`. | Earlier: 0.72 vs 0.90; long's p99 498 µs at 0.9, so its wait rarely reaches the cap. Only `hinted` reads duration; the others order by arrival. | `hinted`'s options differ from `hinted`; `hinted` not higher than `fifo` |
| P8 | **duration-mislabeled:** `hinted` within 0.03 of its *duration* value, higher than `fifo`; `hinted+cap`, `hinted+promote` tie `hinted`. The other policies and their options tie `fifo`, as on *duration* (P7). | 2% liars; earlier short p99 95 vs 85 µs. Liars sort as short. | `hinted` not higher than `fifo`; `hinted`'s options differ from `hinted` |
| P9 | **No starvation below saturation:** every kind served at ρ ≤ 0.9 everywhere; batch's max under `prio`, `prio_edf` and `hinted` ≤ 3 × fifo's. | Cobham: finite waits for ρ < 1. Earlier NORMAL max: 1.6 × fifo's. | a kind not served at ρ ≤ 0.9 |
| P10 | **Overload: priority does not protect HIGH.** At ρ 1.1–1.3, under every configuration (plain `prio`, `prio_edf`, `hinted` included), the classes' served fractions converge: HIGH's and LOW's within 10 percentage points of each other and of `fifo`'s; `rq_overflow` grows throughout. | Each kthread orders only its 32-slot ring. In sustained overload the ring stays full and the backlog waits in the overflow list, which admits threads to the ring in arrival order, so arrival order, not class, decides who is served. Seen in a functional tap-mode VM run before pre-registration: plain `hinted` answered ≈ 77% of every class. | a plain class-first policy serves HIGH ≥ 10 points more than LOW at ρ 1.1 |
| P11 | **Cores:** `fifo`'s SLO-load on *class* and *mixed* rises with cores (2: 0.50–0.60; 8: 0.78–0.88); `hinted`'s paired gain over `fifo` shrinks from 2 → 8; the stolen share rises. | Pooling (model `fifo` wait at 0.9, both mixes: 88, 41, 26, 18 µs on 2–8 cores). Earlier 2/4/6: 0.57, 0.73, 0.79. | fifo not rising; gain not shrinking |
| P12 | **Skew:** every configuration below balanced *class*; `hinted`'s gain over `fifo` smaller; stolen share higher; short p99 higher on the hot core. | Class-blind stealing: HIGH can wait on the hot core while another core steals older NORMAL work. | skew not lower than balanced |
| P13 | **Overhead:** per core count, `stock` > `fifo` by ≥ 2 steps; `prio`, `hinted` ≥ 0.95 × `fifo`; options ≥ 0.95 × `hinted`; 3 classes tie 1; knee per core within 10% from 2 to 8 cores (or a client bound). | Earlier: `stock` +4.0%, `hinted` −4.8%; options add ≈ 25 + 2/thread cycles per ≈ 1.2 µs request. | any bound missed |
| P14 | **Pickbench:** linear in depth; classes or keys change cycles by ≤ 30%; options ≤ 1.4 × `hinted` at depth 32. | Same scan; branch prediction is the only key-dependent effect. | > 30%, or > 1.4× |
| P15 | **A/A:** no pair within an A/A group (§5) is called different. | the hints that tell them apart are equal on that workload | any pair different |

## 10. Analysis, budget and schedule

- **Scripts:** `run.py` (every phase), `analyze.py` (verdicts, tables, figures; `--knee`, `--predict`), `pickbench/`. The pass rule and bisection are unit-tested. Summaries are committed; raw output goes to a release.
- **Failures:** collapses are failures and are listed. A harness failure (build, ssh, crash) reruns the cell and is recorded. Nothing is excluded after the fact.
- **Pairs:** a pass runs on one pair, so paired verdicts never mix pairs; cross-variant comparisons (cores, skew) may, and the report says so.

**Budget, in pair-hours.** One configuration × 3 repeats (search ≈ 3 min + sweep ≈ 2.5 min) ≈ 0.275 h, so a pass of the full set (17) ≈ 1.6 h; a knee or overload level ≈ 34 s.

| item | configurations | pair-hours |
|---|---|---|
| setup, builds, calibration (window 1) | | 2.5 |
| setup of later pairs (2 per window, 0.5–1 h each) | | 4.0 |
| class | full set | 17 → 4.7 |
| mixed | full set | 17 → 4.7 |
| class, overload | full set × 4 levels × 3 | 1.9 |
| class, skewed | full set | 17 → 4.7 |
| deadlines | the five policies, with and without `+rx`, plus four `+cap` (HIGH cap 490 µs) | 14 → 3.85 |
| duration | full set | 17 → 4.7 |
| duration-mislabeled | full set | 17 → 4.7 |
| cores 2, 6, 8 | *class* and *mixed*: the five policies with and without `+rx`, per core count (60); on 2 and 8, `fifo` and `hinted` a second time (8) | 68 → 18.7 |
| overhead, 2 cores | stock, fifo, fifo (A/A), prio, hinted, hinted+cap, hinted+promote; 55 levels each | 3.6 |
| overhead, 4, 6, 8 cores | stock, fifo, prio, hinted, hinted+cap, hinted+promote; 37 levels each | 6.3 |
| overhead, 3-class; pickbench | hinted (stage 2) | 0.7 |
| contingency (≈ 15%) | | 9.6 |
| **total** | | **≈ 75** (reserved: 86; `run.py --plan` computes 74.8) |

The total fits the reservation, with ≈ 13 pair-hours to spare beyond the contingency.

**Priority order** (each item complete on its own). Windows 1–2: 26 pair-hours, 24 after setting up window 2's pairs, for items 1–4 (≈ 19.9); the ≈ 4 left starts item 5 and absorbs overruns. Window 1 holds 5.6 of 6; window 2, pair A 9.2 and pair B 7.1 of 10 each, setup included. Window 3: 60 pair-hours, 58 after setup, for items 5–8 (≈ 40), the contingency, extra repeats and reruns.

Cores 2 and 8 are split: item 4 answers P11 (`fifo` against `hinted`) in window 2; item 7 runs the other configurations later, with `fifo` and `hinted` again in the same passes, so every paired verdict stays within one pass. The two copies are compared as an A/A across pairs and days.

| # | item | pair-hours | planned |
|---|---|---|---|
| 1 | calibration, *class*, *mixed* | 11.9 | window 1: calibration, then *class* passes 1–2; window 2, pair A: *class* pass 3, *mixed* |
| 2 | overload | 1.9 | window 2, pair A (pair B if A runs late) |
| 3 | overhead on 2 cores, pickbench | 3.9 | window 2, pair B |
| 4 | cores 2 and 8: `fifo`, `hinted` on *class* and *mixed* | 2.2 | window 2, pair B |
| 5 | skew | 4.7 | rest of window 2, pair B, then window 3 |
| 6 | *deadlines*, *duration* | 7.4 | window 3 |
| 7 | cores 2 and 8: the other 8 configurations per workload, with `fifo` and `hinted` again | 11.0 | window 3 |
| 8 | cores 6; overhead on 4, 8, then 6 cores (if 6 is dropped, the knee covers 2, 4, 8); *duration-mislabeled*; 3-class | 16.9 | window 3 |

## 11. Limitations and future work

- **Synthetic workloads:** CPU-only handlers, constant service times, exact hints (except *duration-mislabeled*); UDP only; one hardware type (xl170), with node pairs changing between windows.
- **Non-preemptive throughout.** *Future work:* whether preemption removes the floor a running long request sets for short ones, and at what cost.
- **Per-kthread ordering:** stealing is class-blind; policies see neither the overflow list nor other kthreads' queues; the options see only runqueue time.
- **Measurement:** only the server-side split is exact; ρ omits packet processing, so saturation comes before ρ = 1; overload depends on buffer sizes (pre-thread drops are class-blind; the overflow list is unbounded).
- **Not studied:** burstable cores and IOKernel core allocation (earlier attempts collapsed at random).
- **Not blind:** predictions draw on earlier rounds and a simulation, and *mixed*'s deadlines were chosen knowing them.

## Dated notes (after pre-registration)

- **2026-12-01, 19:00 UTC, before any measured run:** xl170s are not free until window 1, so an **additional session** runs the same protocol, unchanged, on CloudLab **c6525-25g** (AMD EPYC 7302P, 16 cores; Mellanox ConnectX-5 25 Gb), two pairs, starting now. It has its own session name and its own calibration (ρ defined from c6525 handler times), and it is reported as a **replication on different hardware**. The pre-registered predictions (§9) are judged on the xl170 sessions as planned. Where the two disagree, both are reported. The IOKernel runs without Intel bandwidth counters on AMD (`nobw`).
- **2026-12-01, 19:10 UTC:** the c6525-25g session above **did not run**: every request (4 or 2 nodes, 16 h down to 3 h) failed with "resource reservation violation" (the nodes are reserved for other projects). No data was taken on c6525. The study runs on xl170 as pre-registered.
- **2026-12-06, after the last measured run (records what happened; changes nothing above):** window 1 never started (CloudLab had one xl170 free) and window 2 took no study data (one pair's client had firmware 14.18, the other pair never started). All measurements ran from Dec 3 08:00 to Dec 4 19:10 UTC on three pairs: A and B in window 3, and C in an added reservation (Dec 3 17:00 – Dec 4 23:00). Calibration ran on pair B in window 3. Pair A's client was replaced four times under §8.5 (firmware 14.18) before one with 14.32. The `fifo`/`hinted` copies on 2 and 8 cores both ran in window 3, on different pairs for *class* and the same pair for *mixed*. *duration-mislabeled* repeat 0 spans pairs A and C, because A's window closed mid-pass. The knee runs crossed pairs (2 cores on A; 3-class on B and C; 4, 6, 8 cores on A, C, B). Details and their effect: REPORT.md §2.
