# study/: scheduling hints in Caladan

This directory holds a pre-registered study of scheduling policies that read the hints an application attaches to a request (class, deadline, duration: the expected service time). It measures a ladder of policies (`fifo`, `prio`, `prio_edf`, `hinted`, and the foil `edf`), with and without processing arrived packets before the runqueue (`+rx`), on six workloads on one CloudLab node, and measures what scheduling costs. The results are in [REPORT.md](REPORT.md).

The workloads are named by what they test. Files, directories and the commands below use their ids, and [DESIGN-v2.md](DESIGN-v2.md) and earlier PR comments use the old names W1–W6:

| workload | file id | old name |
|---|---|---|
| class | `w2b-hol-class` | W2b |
| deadlines | `w3-deadlines` | W3 |
| duration | `w2a-hol-service` | W2a |
| duration-mislabeled | `w4-wrong-hints` | W4 |
| mixed | `w6-mixed-hints` | W6 |
| cores | `w5-cores` | W5 |
| overhead | `w1-overhead` | W1 |

The hint DESIGN-v2.md calls *size* (`service_us` in the hints API) is called *duration*.

The code under test (the policies, `runtime_sched_softirq_first`, the `CONFIG_SCHED_TRACE` build option and the loadgen's per-request time split) is in the code PR, [#8](https://github.com/mrigankpawagi/caladan/pull/8) (branch `hint-policies`). This branch adds only `study/` on top of it.

## Folder map

```
study/
  REPORT.md            the results, with every figure and table
  DESIGN-v2.md         the pre-registration (metrics, SLOs, load grid, decision rule, predictions) and its dated amendments
  DESIGN.md            the original plan, which DESIGN-v2.md amends
  calibration.json     handler times measured in place (they define rho) and the testbed notes
  nodes.json.example   the harness's node description; copy it to nodes.json (not committed)
  run.py               the harness: runs one workload on the nodes
  v2.py                the analysis (SLO-load, paired rule, tables, plots, scorecard, overhead knee, cited numbers)
  stages.py            the secondary mean-wait check and the runqueue stage
  heldout.py           the held-out test of the send -> enqueue stage
  lib/                 queueing.py (textbook predictions), parse.py (client output), remote.py (ssh to the nodes)
  workloads/           one JSON file per workload: kinds, hints, SLOs, load grid, cores
  pickbench/           the pick-cost microbenchmark, its results and plot script
  plots/               every figure in REPORT.md
  results/             per-session summaries and the analysis outputs (below)
```

DESIGN-v2.md names `analyze.predictions()`; that function is now `predictions()` in [lib/queueing.py](lib/queueing.py), unchanged. The unit test of the policies is [tests/unit/sched_policy.c](../tests/unit/sched_policy.c) in the code PR (`make check-sched-policy` at the repository root).

## Scripts

| script | what it does | writes |
|---|---|---|
| [run.py](run.py) | runs one workload: builds the pushed commit on the node (with `CONFIG_SCHED_TRACE=y`), then runs every configuration × repeat, shuffled per repeat | `results/<workload>/<session>/` |
| [v2.py](v2.py) | the analysis: SLO-load and the paired rule, per-kind tables, the time split, the scorecard, the overhead knee, the numbers REPORT cites (`./v2.py -h` and its docstring list the modes) | `tables*.md`, `perkind*.md`, `knee.md`, `results/scorecard-*.md`, `results/numbers-*.md`, `plots/` |
| [stages.py](stages.py) | the secondary mean-wait check at the measured busy fraction, and the runqueue stage | `results/stages-<session>.md` |
| [heldout.py](heldout.py) | the held-out test of the send → enqueue stage | `results/heldout-<session>.md` |
| [lib/queueing.py](lib/queueing.py) | textbook mean-wait predictions (Allen–Cunneen, M/G/1, Cobham) | – |
| [lib/parse.py](lib/parse.py), [lib/remote.py](lib/remote.py) | parse the client's output; run commands on the nodes | – |
| [pickbench/pickbench.c](pickbench/pickbench.c) | cycles per pick by policy and runqueue depth (`cc -O3 -march=native`) | CSV on stdout |
| [pickbench/plot.py](pickbench/plot.py) | plots pickbench's CSV | `plots/pickbench.png` |

## Results layout

`results/<workload>/<session>/` holds one session of one workload. The workloads are `w1-overhead`, `w2a-hol-service`, `w2b-hol-class`, `w3-deadlines`, `w4-wrong-hints`, `w5-cores` (variants `cores2`, `cores4`, `cores6`, `burst`), `w6-mixed-hints`, and the calibrations `cal-handler` and `cal-client` (files in [workloads/](workloads)).

| file | what it is |
|---|---|
| `summary.csv` | latency per run, load and request kind (one row per configuration, repeat, load and group) |
| `segments.csv` | the per-request time split (client lag, send → enqueue, runqueue, handler, reply path), mean and slowest 1% |
| `counters.csv` | the server runtime's counters per run and load |
| `meta.json` | the commit measured, settings, shuffled run order, CPU clock |
| `tables[-<variant>].md`, `perkind[-<variant>].md`, `knee.md` | the analysis outputs REPORT cites |
| `iok-preempt.csv` | (`w5-cores/diag` only) IOKernel PREEMPT events per run, counted from the raw IOKernel logs |
| `raw/` | not in the branch: in the data release (below) |

A run is named `<config>__<variant>__r<repeat>`: `<config>` is a policy, optionally with `+rx`, or `stock` (a build with `CONFIG_THREAD_HINTS=n`); `<variant>` is the workload variant (`base` if it has none). The files at the top of `results/` (`scorecard-v2.md`, `numbers-v2.md`, `stages-v2.md`, `heldout-v2.md`) cover every workload.

| session | what | workloads |
|---|---|---|
| `v2` | the main runs, 3 repeats (overhead: 2, in two stages) | all; the burst variant of cores here is the first, invalid run |
| `v2b` | the rerun of the burst variant of cores, a fresh server per level | `w5-cores` (burst) |
| `v2cost` | per-pick counters on (`--stats on`), 1 repeat | `w2b-hol-class` |
| `diag` | burst diagnostic: fifo at ρ = 0.7, 6 runs, IOKernel stats on | `w5-cores` (burst) |
| `cal` | in-place handler times; whether the client keeps up | `cal-handler`, `cal-client` |

The overhead workload file's `knee_rule` note cites session `s1`; that session belongs to the earlier exploratory version, which is in this branch's history.

## Raw data

The client's raw output per run and load (`raw/<run>/rps<N>.out`) and the IOKernel logs of the `diag` session (`raw/<run>/rps<N>.iok`), 1,344 files, are in the release [hint-study-data-v2](https://github.com/mrigankpawagi/caladan/releases/tag/hint-study-data-v2) (tag `hint-study-data-v2`, commit 70b9c49). It holds `study/results/` exactly as of that commit; its summary files are identical to the ones here. To restore it, at the repository root:

```
gh release download hint-study-data-v2 --repo mrigankpawagi/caladan
sha256sum -c SHA256SUMS     # hint-study-data-v2.tar.gz: ad4ffe6ef98302d933878fa13e2010d99833dbe5fb32d631c1412f35ad689849
tar xzf hint-study-data-v2.tar.gz
```

No command in [REPORT.md](REPORT.md#reproducing) needs it: the analysis reads only the summaries. With the raw files present, `./v2.py --numbers v2` recounts `iok-preempt.csv` from the IOKernel logs.

## Plots

- `plots/v2-<workload>-<session>[-<variant>].png`: each kind's p99/SLO by load, and the SLO-load per configuration
- `plots/v2-<workload>-<session>-split.png`: where one kind's time goes at the top load
- `plots/v2-scorecard-<session>.png`: SLO-load of every configuration on every workload
- `plots/pickbench.png`: cycles per pick

## The overhead knee search (two stages)

```
./run.py workloads/w1-overhead.json --session S --repeats 2        # stage 1: the 40 k grid
./v2.py --brackets w1-overhead S                                    # per configuration: the 10 k levels inside its bracket
./run.py workloads/w1-overhead.json --session S --repeats 2 --policy <config> --rps <levels>   # stage 2, per configuration
./v2.py --knee w1-overhead S                                        # results/w1-overhead/S/knee.md
```

## Reproducing

The analysis runs from the committed data with Python 3 and matplotlib; [REPORT.md](REPORT.md#reproducing) lists every command. New runs need a node set up for Caladan (its IOKernel, DPDK and the Rust toolchain for `apps/loadgen`), `nodes.json`, and a pushed, clean commit: `run.py` builds that commit on the node with `CONFIG_SCHED_TRACE=y` (the per-request time split needs it) and refuses uncommitted changes to the code under test.
