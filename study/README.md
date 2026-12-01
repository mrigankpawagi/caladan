# study/: scheduling hints in Caladan

The harness and analysis for the pre-registered study in [DESIGN.md](DESIGN.md): which hint-aware scheduling policies are worth it on two nodes (server and client), what they cost, and who pays.

```
study/
  run.py              runs a workload on the two nodes (searches, sweeps, overload, knee, calibration)
  analyze.py          SLO-load, verdicts, A/A, tables, figures, predictions; --knee, --predict, --pickbench
  lib/spec.py         workloads, configurations, the SLO and cap rules, every pending-decision constant
  lib/rules.py        served / pass / collapse, the SLO-load search, the paired rule, the knee
  lib/parse.py        the client's output
  lib/results.py      the result files and resume bookkeeping
  lib/queueing.py     the model behind DESIGN.md section 9 (M/G/k, M/G/1, Cobham)
  lib/remote.py       ssh to the nodes; lib/fake.py simulated nodes (--fake, --dry-run)
  workloads/          class, mixed, deadlines, duration, duration-mislabeled, overhead (+ variants), cal-*
  pickbench/          cycles per pick (DESIGN.md 8.4)
  tests/              unit and end-to-end tests (no hardware)
  calibration.json    measured in place; defines rho (filled by run.py --write-calibration)
  nodes.json.example  copy to nodes.json
```

## Before running

1. Two nodes with Caladan's prerequisites (DPDK with the NIC, hugepages, Rust toolchain for `apps/loadgen`) and the repository cloned at `repo` on both. Copy `nodes.json.example` to `nodes.json` and fill it in (ssh targets, LAN IPs, NIC PCI address, `iokernel_args` for the node type).
2. The code under test is `HEAD` of this checkout: commit and push. `run.py` refuses uncommitted changes in the code directories and an unpushed `HEAD`. It builds `HEAD` on both nodes with `CONFIG_THREAD_HINTS=y CONFIG_SCHED_TRACE=y`, and on the server a `stock` build (`CONFIG_THREAD_HINTS=n`) in `repo_stock` when a workload runs `stock`. Builds are keyed by the code directories' tree hashes and recorded in `meta.json`; commits that touch only `study/` do not rebuild.
3. Calibrate (DESIGN.md section 3):

```
./run.py --calibrate-iters --session cal            # loadgen --calibrate on the server
./run.py --write-calibration cal                     # iters_per_us -> calibration.json
./run.py cal-handler --session cal                   # handler time per service time (defines rho)
./run.py cal-stock --session cal                     # stock's light-load p99 (the knee bound)
./run.py cal-client --variant all --session cal      # client reach per client kthread count
./run.py --write-calibration cal                     # handler_us, stock_light_p99_us, client_reach
```

Then set `client_kthreads` in `calibration.json` from `client_reach` (the fewest kthreads that send ≥ 97% of the highest rate needed).

## Running

Smoke test first: every configuration, one short level, then a check that every cell produced rows per kind, the time split, the wait tails and the RX-kthread counts.

```
./run.py class --smoke            # results/class/smoke-<time>/, prints "smoke: OK"
./run.py overhead --smoke
./run.py class --variant skew --smoke   # also runs the skew probe
```

A full session (one session id for every workload; the order is DESIGN.md section 10's priority order):

```
./run.py class --session main
./run.py mixed --session main
./run.py class --variant overload --session main
./run.py overhead --session main                                   # knee, 2 cores; then pickbench (below)
./run.py class --variant cores2,cores8 --session main
./run.py mixed --variant cores2,cores8 --session main
./run.py class --variant skew --session main
./run.py deadlines --session main
./run.py duration --session main
./run.py class --variant cores6 --session main
./run.py mixed --variant cores6 --session main
./run.py overhead --variant cores4,cores8,cores6 --session main
./run.py duration-mislabeled --session main
./run.py overhead --variant 3class --session main --knee-f hinted=<F>   # F: hinted's stage-1 value in results/overhead/main/cells.csv
```

- Interrupted? Rerun the same command: finished cells are skipped, an interrupted one starts again as a new attempt.
- `--dry-run` prints every remote command (against simulated nodes, writing nothing); `--fake` runs the whole flow on simulated nodes.
- `--configs a,b`, `--repeats N`, `--phases search` narrow a run; `--no-extra` turns off the extra-repeat rule.
- If the client cannot reach 1.2 × the expected knee on a core count (DESIGN.md 8.3 step 4), use the overhead variants `cores<N>-2us`.

Pickbench, on the server with the clock pinned:

```
make -C pickbench && ./pickbench/pickbench > pickbench/<node-type>.csv
make -C pickbench options      # with the +cap/+promote code in runtime/sched_policy.h
```

## Analysis

```
./analyze.py main                         # every workload of session main: tables, figures, scorecard, predictions
./analyze.py --knee main                  # overhead knees only
./analyze.py --pickbench pickbench/<node-type>.csv
./analyze.py --predict                    # recompute DESIGN.md section 9's model numbers
```

Outputs: `results/<workload>/<session>/tables[-<variant>].md` (T1, T2, T4), `results/overhead/<session>/knee.md` (T3), `results/scorecard-<session>.md`, `results/scaling-<session>.md`, `results/predictions-<session>.md` (T5: each prediction held / refuted / manual, with its checks), `results/model-predictions.md`, `results/pickbench.md`, and PNG figures in `plots/` (`<workload>[-<variant>]-latency|waits|classes|split|price.png`, `scorecard.png`, `tradeoff.png`, `scaling.png`, `skew.png`, `knees.png`, `pickbench.png`). `--results DIR` and `--plots DIR` relocate them (e.g. for a `--fake` session); `STUDY_STRICT=1` turns a skipped table or figure into an error.

## Results

`results/<workload>/<session>/` (see `lib/results.py`): `summary.csv` (one row per level and group; failed levels are rows, never dropped), `segments.csv` (time split per kind), `waits.csv` (runqueue wait and handler time p99.9 and max), `counters.csv` (server counters, requests per server RX kthread), `cells.csv` (each cell attempt: status, SLO-load or knee stage-1 value), `meta.json` (code commit and key, nodes, clocks, calibration, shuffled orders and their seeds, skew map), `raw/` (the client's output; not committed).

Two nodes have no shared clock: of the per-request split, runqueue wait, handler time and client lag are exact, and the rest is `in + out` (latency − runqueue − handler); `in` and `out` alone mean nothing.

## Pending decisions

Each is one constant in `lib/spec.py` or one line in a workload file: `CAP_RULE` (cap = SLO − own duration, every class), `SERVED_RESP_FRAC`/`SERVED_UNANSWERED`/`CLIENT_LIMIT_FRAC` (99% / 0.1% / 97%), `RESTART_AFTER` (failed level only), `CONNS_PER_CORE` (32), `OPTION_KNOBS` (the +cap/+promote config lines), mixed's batch hint (`workloads/mixed.json`: `low:550:50`), the skew shares (`workloads/class.json`: 40/20/20/20).

## Skew

The IOKernel steers a packet to server kthread `flow_tbl[rss_hash % kthreads]` (`iokernel/rx.c`; the table is the identity when every kthread is active, as here), with the NIC's Toeplitz hash of the 5-tuple. The client's connections use fixed local ports, so each connection's server kthread is fixed for a node pair and core count. Before the first skew run, `run.py` runs a probe (fifo, light load) and reads each connection's server RX kthread from the replies (`ConnRx`, from the `CONFIG_SCHED_TRACE` stamps), stores the map in `meta.json`, and then gives each connection a rate weight (`loadgen --conn-weights`) so that kthread 0's connections carry 40% of requests and each other kthread's 20%. Every level records requests per RX kthread (`counters.csv`, `rx_k<i>`), which verifies the split.

## Tests

```
python3 -m unittest discover -s tests      # from study/
```
