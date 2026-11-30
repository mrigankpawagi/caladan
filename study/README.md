# study/: scheduling hints in Caladan

This directory holds a pre-registered study of scheduling policies that read the hints an application attaches to a request (class, deadline, expected service time). It measures a ladder of policies (`fifo`, `prio`, `prio_edf`, `hinted`, and the foil `edf`), with and without processing arrived packets before the runqueue (`+rx`), on six workloads on one CloudLab node, and measures what scheduling costs. The results are in [REPORT.md](REPORT.md).

## Documents

| file | what it is |
|---|---|
| [REPORT.md](REPORT.md) | the results, with every figure and table |
| [DESIGN-v2.md](DESIGN-v2.md) | the pre-registration: metrics, SLOs, load grid, decision rule and predictions, committed before the runs, with its dated amendments |
| [DESIGN.md](DESIGN.md) | the original plan, which DESIGN-v2.md amends |
| [calibration.json](calibration.json) | handler times measured in place (they define ρ) and the testbed notes |
| [nodes.json.example](nodes.json.example) | the harness's node description; copy it to `nodes.json` (not committed) |

DESIGN-v2.md names `analyze.predictions()`; that function is now `predictions()` in [lib/queueing.py](lib/queueing.py), unchanged.

## Scripts

| script | what it does | writes |
|---|---|---|
| [run.py](run.py) | runs one workload: builds the pushed commit on the node, then runs every configuration × repeat, shuffled per repeat | `results/<workload>/<session>/` |
| [v2.py](v2.py) | the analysis: SLO-load and the paired rule, per-kind tables, the time split, the scorecard, the W1 knee, the numbers REPORT cites (`./v2.py -h` and its docstring list the modes) | `tables*.md`, `perkind*.md`, `knee.md`, `results/scorecard-*.md`, `results/numbers-*.md`, `plots/` |
| [stages.py](stages.py) | the secondary mean-wait check at the measured busy fraction, and the runqueue stage | `results/stages-<session>.md` |
| [heldout.py](heldout.py) | the held-out test of the send → enqueue stage | `results/heldout-<session>.md` |
| [lib/queueing.py](lib/queueing.py) | textbook mean-wait predictions (Allen–Cunneen, M/G/1, Cobham) | – |
| [lib/parse.py](lib/parse.py), [lib/remote.py](lib/remote.py) | parse the client's output; run commands on the nodes | – |
| [pickbench/pickbench.c](pickbench/pickbench.c) | cycles per pick by policy and runqueue depth (`cc -O3 -march=native`) | CSV on stdout |
| [pickbench/plot.py](pickbench/plot.py) | plots pickbench's CSV | `plots/pickbench.png` |
| [pickbench/policytest.c](pickbench/policytest.c) | checks every policy against a direct comparison of the hint fields | PASS/FAIL |

## Workloads and sessions

The workload files are in [workloads/](workloads): `w1-overhead`, `w2a-hol-service`, `w2b-hol-class`, `w3-deadlines`, `w4-wrong-hints`, `w5-cores` (variants `cores2`, `cores4`, `cores6`, `burst`), `w6-mixed-hints`, and the calibrations `cal-handler` and `cal-client`. A session is one directory of results per workload: `summary.csv` (latency per run, load and request kind), `segments.csv` (the per-request time split), `counters.csv` (the runtime's counters), `raw/` (the client's output) and `meta.json` (commit, settings, run order, clock).

| session | what | workloads |
|---|---|---|
| `v2` | the main runs, 3 repeats (W1: 2, in two stages) | all; W5's burst variant here is the first, invalid run |
| `v2b` | the W5 burst rerun, a fresh server per level | `w5-cores` (burst) |
| `v2cost` | per-pick counters on (`--stats on`), 1 repeat | `w2b-hol-class` |
| `diag` | burst diagnostic: fifo at ρ = 0.7, 6 runs, IOKernel stats on | `w5-cores` (burst) |
| `cal` | in-place handler times; whether the client keeps up | `cal-handler`, `cal-client` |

The W1 workload file's `knee_rule` note cites session `s1`; that session belongs to the earlier exploratory version, which is in this branch's history.

## Plots

- `plots/v2-<workload>-<session>[-<variant>].png`: each kind's p99/SLO by load, and the SLO-load per configuration
- `plots/v2-<workload>-<session>-split.png`: where one kind's time goes at the top load
- `plots/v2-scorecard-<session>.png`: SLO-load of every configuration on every workload
- `plots/pickbench.png`: cycles per pick

## The W1 knee search (two stages)

```
./run.py workloads/w1-overhead.json --session S --repeats 2        # stage 1: the 40 k grid
./v2.py --brackets w1-overhead S                                    # per configuration: the 10 k levels inside its bracket
./run.py workloads/w1-overhead.json --session S --repeats 2 --policy <config> --rps <levels>   # stage 2, per configuration
./v2.py --knee w1-overhead S                                        # results/w1-overhead/S/knee.md
```

## Reproducing

The analysis runs from the committed data with Python 3 and matplotlib; [REPORT.md](REPORT.md#reproducing) lists every command. New runs need a node set up for Caladan (its IOKernel, DPDK and the Rust toolchain for `apps/loadgen`), `nodes.json`, and a pushed, clean commit: `run.py` builds that commit on the node and refuses uncommitted changes to the code under test.
