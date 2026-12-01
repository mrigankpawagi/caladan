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

**Completed:** every pre-registered run (W2b; W1 stages 1 and 2; W3) and both post-hoc W1 follow-ups (amendment 2). Nothing was skipped; no run failed in the harness. Node hp021: Intel Xeon E5-2640 v4, kernel 5.15.0-203, ConnectX-4 Lx firmware 14.32.1010, gcc 11.4.0, rustc 1.102.0-nightly (2026-11-29); clock read back at 2.4 GHz with the performance governor and no turbo (each `meta.json`).

**Timeline (local time, UTC−5).** Pre-registration committed at 17:50:02 (bb341d7), amendment 1 at 17:52:58 (e9fd62a); a first launch of the W2b session was stopped while still building, before any level ran. First measured level: 17:54:02. W2b 17:53–18:19 (new = e9fd62a); W1 stage 1 18:19–19:05 (e9fd62a), stage 2 19:06–19:20 (b2d70cd); W3 19:20–19:33 (b2d70cd); amendment 2 committed at 19:33:54 (a2fbf97); post-hoc W1 19:33–19:50 (a2fbf97). The new commits differ only in `study/`; the runtime, IOKernel and loadgen built from them are the same source. Old = 699fc28 throughout. While an `old:` run was in progress, the running IOKernel, server and client were confirmed to be the binaries in `~/caladan-old`.

### Verdicts against the prediction

| workload | pair | primary (cells) | secondary | verdict |
|---|---|---|---|---|
| W2b | fifo | 22 tie, 2 inconclusive | SLO-load tie (1.007, 1.001, 1.008); p99/SLO at 0.9 tie (0.977, 0.997, 0.997) | **tie** (2 inconclusive cells) |
| W2b | prio | 22 tie, 2 inconclusive | tie-break tie (0.988, 0.988, 1.000); same for the secondary | **tie** (2 inconclusive cells) |
| W2b | hinted | 23 tie, 1 inconclusive | tie-break tie (0.988, 1.000, 1.012) | **tie** (1 inconclusive cell) |
| W2b | hinted+rx | 20 tie, 4 inconclusive | tie-break tie (1.000, 1.000, 1.000) | **tie** (4 inconclusive cells) |
| W3 | prio_edf | 23 tie, 1 inconclusive | SLO-load tie (0.999, 1.000, 1.003); p99/SLO at 0.9 tie (1.000, 1.000, 1.000) | **tie** (1 inconclusive cell) |
| W3 | hinted | 24 tie | SLO-load tie (1.000, 0.997, 1.000); p99/SLO at 0.9 tie (1.000, 1.000, 1.000) | **tie** |
| W1 | fifo | knee new 1.24 M, old 1.22 M (+20 k, +1.6%) | – | **different (new higher)** by the pre-registered rule |
| W1 | hinted | knee new 1.18 M, old 1.18 M | – | **tie** |

- **No W2b or W3 cell was called different.** Of 144 primary cells (96 on W2b, 48 on W3), 134 are ties and 10 inconclusive. Every secondary comparison is a tie. Per-repeat ratios new/old range 0.88–1.09 for p99 and 0.94–1.03 for mean latency; the ratio of medians ranges 0.96–1.05 for p99 and 0.98–1.01 for the mean. On this part, the prediction holds.
- **The 10 inconclusive cells** are all p99 cells, except one (W2b `hinted+rx`, long, ρ = 0.9, mean: 0.944, 1.027, 1.025). Eight are W2b's unscored long kind at ρ ≥ 0.8 (fifo at 0.8, `prio` at 0.85 and 0.9, `hinted` at 0.9, `hinted+rx` at 0.8, 0.85 and 0.9 twice). One is W2b fifo's short kind at 0.8. One is W3 `prio_edf`'s loose kind at 0.9. Six have ratios on both sides of 1. Four do not:
  - W2b fifo, short and long p99 at ρ = 0.8: all below 1 (0.986, 0.986, 0.921 and 0.990, 0.990, 0.944);
  - W2b `hinted`, long p99 at 0.9: all above 1 (1.012, 1.083, 1.034);
  - W3 `prio_edf`, loose p99 at 0.9: all above 1 (1.026, 1.028, 1.068).

  All are within the range of v2's A/A per-repeat ratios at ρ = 0.9 (0.80–1.11).
- **Throughput:** in every run of W2b and W3, old and new, every request sent was answered; the client sent 98.7–99.6% of the offered rate (medians per level 98.9–99.5%), with no difference between old and new ([w2b](results/w2b-hol-class/recheck/recheck.md), [w3](results/w3-deadlines/recheck/recheck.md)).
- **W1 fifo: the prediction fails by the pre-registered rule,** and the difference favours the new code. It rests on single collapsed runs: near the knee, W1 runs either pass or collapse to millisecond latency with requests unanswered. `old:fifo` passed each of 1.23, 1.24 and 1.25 M in one of its two repeats and collapsed in the other; `fifo` passed 1.23 and 1.24 M in both and collapsed at 1.25 M in both. ([knee](results/w1-overhead/recheck/knee.md), [recheck](results/w1-overhead/recheck/recheck.md))
- **W1 hinted:** a tie at 1.18 M. Both configurations had one collapsed run at 1.14 M in stage 1, so README's bracket rule sent stage 2 to 1.11–1.13 M, below the knee; this procedure could not refine the knee between 1.18 and 1.22 M. That prompted amendment 2.

### Post hoc (amendment 2): two more W1 repeats per pair, session `recheck-posthoc`

| pair | levels | new | old | knee new / old | by the W1 rule |
|---|---|---|---|---|---|
| hinted | 1.19 / 1.20 / 1.21 M | 1/2, 2/2, 1/2 | 1/2, 2/2, 1/2 | 1.20 M / 1.20 M | tie |
| fifo | 1.22 / 1.23 / 1.24 / 1.25 M | 2/2, 2/2, 2/2, 1/2 | 2/2, 1/2, 2/2, 1/2 | 1.24 M / 1.24 M | tie |

(cells: repeats passing / run; [knee](results/w1-overhead/recheck-posthoc/knee.md), [recheck](results/w1-overhead/recheck-posthoc/recheck.md)). In the post-hoc session, both pairs tie. Pooling both sessions' four repeats of fifo at 1.23–1.25 M (descriptive): the new code passed 9 of 12 runs, the old 7 of 12. The pre-registered "different" for W1 fifo therefore reflects where single collapses fell in two repeats. It does not show the old code having lower capacity, and it certainly does not show the new code costing capacity. One 10 k step is the noise REPORT states for W1. With two repeats per level, that bound is not reliable either: a knee can move by two steps on one collapse.

### Outcome

- **W2b and W3:** tie, as predicted. No primary or secondary comparison differs between the measured code and the current code. The effect of the review fixes on these workloads is within ±5% per repeat at every level for every kind's mean latency, and for p99 except at the 10 cells above, which are inconclusive and within v2's A/A noise.
- **W1:** hinted ties. Fifo is called different (new +1.6%) by the pre-registered rule; the post-hoc repeats tie, and the pooled runs show single collapses, not a shift.
- REPORT's claim that the later changes' effect is "nil or tiny" is supported for W2b and W3. For W1 there is no sign of a cost: the only difference called favours the new code, and it is not robust.

### Descriptive: against the v2 session (hp070; not part of the test)

| workload | config | v2 | new (hp021) | old (hp021) |
|---|---|---|---|---|
| W2b | fifo: SLO-load / p99/SLO at 0.9 | 0.72 / 3.49 | 0.72 / 3.41 | 0.72 / 3.49 |
| W2b | prio | ≥ 0.90 / 0.84 | ≥ 0.90 / 0.84 | ≥ 0.90 / 0.85 |
| W2b | hinted | ≥ 0.90 / 0.84 | ≥ 0.90 / 0.85 | ≥ 0.90 / 0.85 |
| W2b | hinted+rx | ≥ 0.90 / 0.60 | ≥ 0.90 / 0.60 | ≥ 0.90 / 0.60 |
| W3 | prio_edf | 0.82 / 1.28 | 0.82 / 1.28 | 0.82 / 1.28 |
| W3 | hinted | 0.82 / 1.28 | 0.82 / 1.28 | 0.82 / 1.28 |
| W1 | fifo knee | 1.25 M | 1.24 M (post hoc 1.24 M) | 1.22 M (post hoc 1.24 M) |
| W1 | hinted knee | 1.19 M | 1.18 M (post hoc 1.20 M) | 1.18 M (post hoc 1.20 M) |

The second node reproduces v2's medians within 0.01 on every W2b and W3 entry except fifo's overload ratio on W2b (3.41 new, 3.49 old, 3.49 in v2). It reproduces the W1 knees within 1–3 steps.

### Files

- `results/w2b-hol-class/recheck/`, `results/w3-deadlines/recheck/`: `recheck.md` (this comparison, by `./v2.py --recheck <workload> recheck`), plus `tables.md`, `perkind.md` and `plots/v2-<workload>-recheck.png` (`./v2.py <workload> recheck`, every configuration, old ones prefixed `old:`).
- `results/w1-overhead/recheck/`, `results/w1-overhead/recheck-posthoc/`: `knee.md` (`./v2.py --knee`) and `recheck.md`.
- Each session's `summary.csv`, `segments.csv`, `counters.csv` and `meta.json` are committed. `raw/` is not committed: it is kept, with the harness logs, in the study's local backup (`caladan-study-backup-2026-11-30/recheck-xl170/`).
