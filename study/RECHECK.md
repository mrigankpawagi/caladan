# Recheck: measured code against current code

Pre-registration, written and committed before any run of this recheck. Results are appended below the line at the end, after the runs.

## Purpose

The v2 sessions measured the runtime, IOKernel and loadgen at commits 699fc28, de795fb and 87114c2 (identical code under test; [REPORT.md](REPORT.md#limitations)). Review fixes merged afterwards into the code this branch builds:

- runtime service threads (TCP, RCU, ARP, the stats responder, loopback delivery) run at a fixed HIGH class;
- the plain-FIFO gate: one more flag read per pick with two or more threads queued (open from startup here, since every configuration sets `runtime_sched_policy`);
- counter bucketing (`pick_high`, `wait_cycles_high`, the new `sched_active`);
- loadgen: `ClientDeadlineMet` and the segments' flat reply path use exact latencies;
- tidy-ups without intended behaviour change.

REPORT.md says their effect on the results is "nil or tiny" but untested. This recheck tests that claim: the measured code ("old") against the current code ("new"), paired, on one node in one session.

## Code

- **old:** 699fc2828cfb3a9aab80757d3e5c7d082792b8ca, the commit the v2 sessions of W2b and W3 and W1's stage 1 record in `meta.json` (W1's stage 2 ran at 87114c2, whose runtime, IOKernel and loadgen are identical: `git diff 699fc28 87114c2 -- runtime inc iokernel apps/loadgen bindings` is empty). Built as measured: `CONFIG_THREAD_HINTS=y`; it has no `CONFIG_SCHED_TRACE` and makes the trace stores unconditionally.
- **new:** the head of this branch, built by `run.py` as usual (`CONFIG_THREAD_HINTS=y`, `CONFIG_SCHED_TRACE=y`).

## Harness change

`run.py` accepts a configuration prefix `old:` (e.g. `old:prio`). Such a configuration runs with every binary from OLD_SHA's build in a third checkout (`repo_old` in `nodes.json`): the IOKernel, the server loadgen and the client loadgen (the old loadgen, built by the old checkout). New configurations use the new checkout's binaries, as before. The runtime configuration file is the same for `old:X` and `X`. Everything else is unchanged: the per-repeat shuffle covers old and new configurations together, so they interleave in one shuffled order within each repeat. The old and new loadgen use the same payload layout (the hint word at byte 24, the same stamp fields), so either client could talk to either server, but each configuration uses its own build's client so that "old" is exactly the measured system.

## Testbed

CloudLab hp021 (xl170: Intel E5-2640 v4, 20 threads, ConnectX-4 Lx), Ubuntu 22.04, the study's single-node setup: server and client on one node, IOKernel loopback, `ias noht`, NIC 0000:03:00.1, clock pinned at 2.4 GHz by `run.py`, client 4 kthreads, `setup_machine.sh nouintr`. The v2 sessions ran on hp070, another xl170. **The hardware differs, so only the within-session old-against-new comparison is the test. Comparison to the v2 numbers is descriptive only.** The calibration (`calibration.json`: iterations per µs and handler times) is reused unchanged, so the offered rates are the v2 rates.

## Runs, in priority order

Stop where the lease or time runs out; what was completed is recorded below.

1. **W2b** (`w2b-hol-class`), the v2 grid (ρ = 0.5, 0.6, 0.7, 0.8, 0.85, 0.9), 3 repeats, session `recheck`, configurations `fifo, prio, hinted, hinted+rx` and each as `old:`:
   `./run.py workloads/w2b-hol-class.json --session recheck --policy fifo,prio,hinted,hinted+rx,old:fifo,old:prio,old:hinted,old:hinted+rx`
2. **W1** (`w1-overhead`) capacity knee for `fifo` and `hinted`, old and new, by README's two-stage recipe, 2 repeats, session `recheck`:
   - stage 1: `./run.py workloads/w1-overhead.json --session recheck --repeats 2 --policy fifo,hinted,old:fifo,old:hinted` (the 40 k grid 1.10–1.46 M, a fresh server per level, 10 s);
   - stage 2, per pair (X, old:X) for X in fifo, hinted: the levels are the union of the two configurations' brackets from `./v2.py --brackets w1-overhead recheck`, run together so the pair stays interleaved: `./run.py workloads/w1-overhead.json --session recheck --repeats 2 --policy X,old:X --rps <levels>`.
3. **W3** (`w3-deadlines`), if time remains: the v2 grid, 3 repeats, session `recheck`, `prio_edf, hinted` and each as `old:`.

## Comparisons and metrics

Each pair is (X, old:X), for X in the configurations above. No other comparison is part of the test.

- **W2b and W3, primary:** the study's paired rule as implemented in `v2.py` (`compare`): SLO-load per repeat (the scored kinds' p99 against their SLOs on the ρ grid, interpolated), and when both are censored at ≥ 0.90 (or one is and the ratio cannot clear 5%), the tie-break, the worst scored p99/SLO at ρ = 0.9. Per-repeat ratios new/old. **Tie** if all three lie within ±5%; **different** if all three lie beyond ±5% on the same side; otherwise **inconclusive**.
- **W2b and W3, secondary:** the tie-break metric (worst scored p99/SLO at ρ = 0.9) by the same paired rule for every pair, including those whose SLO-load decides. For `fifo` on W2b this metric sits deep in overload (about 3.5 in v2), where v2's A/A per-repeat ratios ranged 0.80–1.11; an inconclusive there is within the study's known noise.
- **W1:** the capacity knee by the study's rule (the highest offered load at which every repeat has zero drops and p99 ≤ 70 µs), per configuration. **Tie** if the knees of X and old:X are within one 10 k step of each other (REPORT: "one step is about the run-to-run noise here"); **different** if they are two or more steps apart.
- **Descriptive only (not part of the test):** each kind's p99 and mean latency at ρ = 0.8 and 0.9, paired new/old; and the recheck's numbers next to the v2 session's.

## Prediction

Old and new are tied under the study's paired decision rule (all repeats within ±5%) on SLO-load and on the tie-break metric for every W2b and W3 pair; W1's capacity knee of each pair is within the A/A noise band reported in REPORT (one 10 k step).

## What counts as a refutation

- Any pair called **different** (all repeats beyond ±5% on the same side) on the primary or secondary metric, or a W1 pair two or more steps apart, refutes "nil or tiny" for that configuration and workload. The result will then be reported with its direction and size.
- An **inconclusive** pair neither confirms nor refutes; it is reported as such, with its ratios.
- A run that fails or collapses is recorded, not repeated, unless the failure is in the harness (then the fix and the rerun are recorded here).

## Data

Session `recheck` under `results/<workload>/recheck/`: `summary.csv`, `segments.csv`, `counters.csv`, `meta.json` (both commits, the run order, the clock) and the analysis outputs are committed. The raw client output (`raw/`) is not committed (ignored in `.gitignore`); the full session directories are kept with the study's local backup.

## Amendment 1 (2026-11-30, before any measurement run)

Committed after the first commit of this file and before any load level of this recheck ran (the first launch of the W2b session was stopped while it was still building; no level had run and no data were written). It changes which metric is primary for W2b and W3; everything else above stands.

**Why.** On W2b only the short (HIGH) kind is scored, so the SLO-load of `prio`, `hinted` and `hinted+rx` is censored at the grid top (≥ 0.90) and the old-against-new comparison on SLO-load would fall back to the single-point tie-break. That tests one number per run.

**Primary for W2b and W3 (replaces the primary above):** every kind's p99 and mean latency at **every** grid level (ρ = 0.5 … 0.9), each compared new against old by the paired rule (per-repeat ratios new/old; tie if all three within ±5%, different if all three beyond ±5% on the same side, otherwise inconclusive). Each pair (X, old:X) thus has (kinds × 6 levels × 2 metrics) cells: 24 on W2b, 24 on W3.

**Secondary for W2b and W3:** SLO-load with its tie-break (the former primary), and the worst scored p99/SLO at ρ = 0.9 (unchanged).

**Throughput, reported per level and pair:** the rate the client sent over the offered rate, and the share answered (responses over sent), medians of repeats, new and old.

**Prediction, restated:** no primary cell is called different, and the secondary comparisons are ties; W1 unchanged (knees within one 10 k step). **Refutation, restated:** any primary or secondary cell called different, or a W1 pair two or more steps apart, refutes "nil or tiny" for that configuration, workload, kind and level; it will be reported with its direction and size. Inconclusive cells are counted and reported with their ratios; they neither confirm nor refute. For calibration: v2's 147 A/A comparisons (identical-by-construction pairs, p99 at ρ = 0.8–0.9) gave 86 ties, 61 inconclusive and no "different".

**W1:** the knee stays the metric, as above.

## Amendment 2 (2026-11-30, post hoc: after the pre-registered W1 result, before these runs)

The pre-registered runs (W2b, W1 both stages, W3) are complete. Two W1 follow-ups, **labelled post hoc**, in a separate session `recheck-posthoc` (so their repeats cannot mix with the pre-registered ones), 2 repeats each, interleaved as before:

1. `hinted` against `old:hinted` at 1.19, 1.20 and 1.21 M. In stage 1 both had one collapsed run at 1.14 M, so README's bracket rule put their stage-2 levels at 1.11–1.13 M, below the knee (1.18 M for both). These are the levels v2's stage 2 refined.
2. `fifo` against `old:fifo` at 1.22, 1.23, 1.24 and 1.25 M. The pre-registered rule called this pair different by two steps (new 1.24 M, old 1.22 M) on one collapsed run per level of `old:fifo`; two more repeats show whether that holds.

They do not change the pre-registered verdicts; they are reported next to them.

---

## Results

(After the runs.)
