# study/: scheduling hints in Caladan

The harness and analysis for the pre-registered study in [DESIGN.md](DESIGN.md): which hint-aware scheduling policies are worth it on two nodes (server and client), what they cost, and who pays.

```
study/
  run.py              runs a workload on the two nodes (searches, sweeps, overload, knee, calibration)
  analyze.py          SLO-load, verdicts, A/A, tables, figures, predictions; --knee, --predict, --simulate, --pickbench
  lib/spec.py         workloads, configurations, the SLO and cap rules, the settled constants
  lib/rules.py        served / pass / collapse, the SLO-load search, the paired rule, the knee
  lib/parse.py        the client's output
  lib/results.py      the result files and resume bookkeeping
  lib/queueing.py     the model behind DESIGN.md section 9 (M/G/k, M/G/1, Cobham)
  lib/sim.py          the discrete-event simulation behind section 9's tails (lib/sim_report.py: --simulate)
  lib/remote.py       ssh to the nodes; lib/fake.py simulated nodes (--fake, --dry-run)
  workloads/          class, mixed, deadlines, duration, duration-mislabeled, overhead (+ variants), cal-*
  pickbench/          cycles per pick (DESIGN.md 8.4)
  tests/              unit and end-to-end tests (no hardware)
  calibration.json    measured in place; defines rho (filled by run.py --write-calibration)
  nodes.json.example  copy to nodes.json
```

## A fresh node pair (CloudLab xl170, Ubuntu 22.04)

On both nodes of the pair (once per pair; run.py then builds the tested commit itself):

```
sudo apt-get update && sudo apt-get install -y make gcc cmake pkg-config libnl-3-dev libnl-route-3-dev \
  libnuma-dev uuid-dev libssl-dev libaio-dev libcunit1-dev libclang-dev libncurses-dev meson \
  python3-pyelftools libarchive-dev nettle-dev libacl1-dev liblzma-dev libzstd-dev liblz4-dev \
  libbz2-dev zlib1g-dev libxml2-dev
curl https://sh.rustup.rs -sSf | sh -s -- -y --default-toolchain=nightly
git clone https://github.com/mrigankpawagi/caladan.git ~/caladan && cd ~/caladan
git checkout study-final-sync && make submodules
make -C ksched clean && make -C ksched && sudo ./scripts/setup_machine.sh nouintr   # Broadwell: no user interrupts
ethtool -i $(ip -o -4 addr | awk '/10\.10\.1\./{print $2}') | grep firmware      # ConnectX-4 Lx: need >= 14.32
lspci | grep -i mellanox                                                          # nic_pci for nodes.json
```

`setup_machine.sh` (ksched, sysctls) must be rerun after a reboot. A node with firmware 14.18 cannot run DPDK: swap it before calibrating.

## Before running

1. Each node pair (server and client) with Caladan's prerequisites (DPDK with the NIC, hugepages, Rust toolchain for `apps/loadgen`) and the repository cloned at `repo` on both; xl170 NICs need ConnectX-4 Lx firmware ≥ 14.32 (14.18 fails DPDK). Copy `nodes.json.example` to `nodes.json` and fill it in: one entry per pair under `"pairs"` (`A`, `B`: ssh targets, LAN IPs, NIC PCI address); shared keys (`iokernel_args`, `repo`, ...) at the top level. `--pair A` selects a pair (with one pair it is the default); the pair is recorded with every run (`meta.json`) and cell (`cells.csv`, column `pair`).
2. The code under test is `HEAD` of this checkout: commit and push. `run.py` refuses uncommitted changes in the code directories and an unpushed `HEAD`. It builds `HEAD` on both nodes with `CONFIG_THREAD_HINTS=y CONFIG_SCHED_TRACE=y`, and on the server a `stock` build (`CONFIG_THREAD_HINTS=n`) in `repo_stock` when a workload runs `stock`. Builds are keyed by the code directories' tree hashes and recorded in `meta.json`; commits that touch only `study/` do not rebuild. `HEAD` must contain PR #9 (`+cap`, `+promote`) and PR #10 (loadgen `--conn-weights`, per-kind counts and wait tails).
3. Calibrate (DESIGN.md section 3), on the first pair, in window 1:

```
./run.py --calibrate-iters --session cal --pair A          # loadgen --calibrate on the server
./run.py --write-calibration cal                           # iters_per_us -> calibration.json
./run.py cal-handler --session cal --pair A                # handler time per service time (defines rho)
./run.py cal-stock --session cal --pair A                  # stock's light-load p99 (the knee bound)
./run.py cal-client --variant all --session cal --pair A   # client reach per client kthread count
./run.py --write-calibration cal                           # handler_us, stock_light_p99_us, client_reach
```

Then set `client_kthreads` in `calibration.json` from `client_reach` (the fewest kthreads that send ≥ 97% of the highest rate needed), and commit it. `--write-calibration` warns if a service time's handler time is more than 10% off it (`iters_per_us` and cal-handler disagree: recalibrate); to pin `iters_per_us` by hand, set `iters_per_us_manual` in `calibration.json`, which `--write-calibration` then keeps (the measured value goes to the notes).

On every later pair, before its first workload (DESIGN-NOTES item 6: ρ keeps window 1's calibration), check the firmware and rerun the handler calibration into a separate file:

```
./run.py cal-handler --session cal-B --pair B
./run.py --write-calibration cal-B --calibration calibration-B.json   # compare handler_us with calibration.json; report > 2%
```

## Running

Smoke test first, on each pair: every configuration, one short level (with `runtime_sched_stats 1`, to check the server accepts it), then a check that every cell produced rows per kind, the time split, the wait tails, the RX-kthread counts and the per-class pick counters.

```
./run.py class --smoke --pair A            # results/class/smoke-<time>/, prints "smoke: OK"
./run.py mixed --smoke --pair A
./run.py overhead --smoke --pair A
./run.py deadlines --smoke --pair A        # +cap on deadlines (490/0/0)
./run.py duration --smoke --pair A         # +promote X = 500
./run.py class --variant skew --smoke --pair A   # also runs the skew probe (fails at once if the NIC sends every flow to one kthread)
```

The session runs by DESIGN.md section 10's priority order. `./run.py --plan` prints it with the windows and the budget computed from the workload files: 210 workload-variant configurations, 58.2 pair-hours of runs, 74.8 with setup, pickbench and 15% contingency, against 86 reserved. `--priority N[,M...]` runs the items' workload variants in order; finished cells are skipped, so the same command resumes after an interruption or in a later window, and a variant another process is running (the other pair, on the same `results/` directory) is skipped and left to it, so two pairs never run the same variant and each pass's paired comparisons stay on one pair.

| item | what | `--priority` runs | pair-hours |
|---|---|---|---|
| 1 | calibration (above), class, mixed | class, mixed | 9.4 + calibration |
| 2 | overload | class overload | 1.9 |
| 3 | overhead on 2 cores, pickbench (by hand, below) | overhead (knee, 2 cores) | 3.6 |
| 4 | cores 2 and 8: `fifo`, `hinted` (P11) | class and mixed `cores2a`, `cores8a` | 2.2 |
| 5 | skew | class skew | 4.7 |
| 6 | deadlines, duration | deadlines, duration | 8.5 |
| 7 | cores 2 and 8: the full set, `fifo` and `hinted` again (the copies are an A/A across pairs and days) | class and mixed `cores2`, `cores8` | 11.0 |
| 8 | cores 6; overhead 4, 8, then 6 cores; duration-mislabeled; 3-class | class/mixed cores6, overhead cores4, cores8, cores6, duration-mislabeled, overhead 3class | 16.9 |

The results directory is shared by the pairs only if both processes run on the same machine (the operator's checkout); run both from one checkout, each in its own shell or tmux window.

```
# window 1 (Dec 1 22:00 - Dec 2 04:00 UTC), pair A: calibration and smoke (above), then
./run.py class --session main --pair A                    # passes 1-2; pass 3 resumes in window 2

# window 2 (Dec 2 06:00 - 16:00 UTC): new pairs A and B (nodes.json), cal-handler and smoke on each, then
./run.py --priority 1,2 --session main --pair A           # class pass 3, mixed, overload
./run.py --priority 3,4,5 --session main --pair B         # overhead 2 cores, cores 2/8 fifo+hinted, skew; then pickbench on B's server

# window 3 (Dec 3 08:00 - Dec 4 14:00 UTC): new pairs, cal-handler and smoke on each, then on both
./run.py --priority 1,2,3,4,5,6,7,8 --session main --pair A
./run.py --priority 1,2,3,4,5,6,7,8 --session main --pair B
```

Interrupted (window end, ssh drop)? Run the same command again: finished cells are skipped, an interrupted cell restarts as a new attempt. When a `--priority` run ends it lists any variant it left to the other pair; rerun it once the other pair is done to confirm nothing is left.

- Two pairs write one session safely: every result-file write holds `results/<workload>/<session>/.lock`, `meta.json` is changed by read-modify-write under it, and a variant being run holds `.variant-<variant>.lock`. A pass therefore runs on one pair, unless it is interrupted and resumed on another; the tables name the pairs of each repeat and flag repeats that mixed pairs.
- Individual workloads still run as before: `./run.py class --variant cores2,cores8 --session main --pair B`.
- Overhead 3-class (`--variant 3class`) runs stage 2 around the 2-core `hinted` stage-1 F (the base variant's; or `--knee-f hinted=<F>`).
- `runtime_sched_stats 1` (per-class pick and wait counters, overdue and promoted picks) is on for the fixed sweeps and overload levels only, never for searches or knees (its per-pick scan is overhead); each row says which (`sched_stats`).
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
./analyze.py --predict                    # recompute DESIGN.md section 9's model numbers (lib/queueing.py)
./analyze.py --simulate                   # the simulation behind section 9's tail numbers (lib/sim.py)
```

Outputs: `results/<workload>/<session>/tables[-<variant>].md` (T1, T2, T4, F3's served fractions and overflow counts), `results/overhead/<session>/knee.md` (T3), `results/scorecard-<session>.md`, `results/scaling-<session>.md`, `results/predictions-<session>.md` (T5: each prediction held / refuted / manual, with its checks), `results/model-predictions.md`, `results/model-sim.md`, `results/pickbench.md`, and PNG figures in `plots/` (`<workload>[-<variant>]-latency|waits|classes|split|price.png`, `scorecard.png`, `tradeoff.png`, `scaling.png`, `skew.png`, `knees.png`, `pickbench.png`). `--results DIR` and `--plots DIR` relocate them (e.g. for a `--fake` session); `STUDY_STRICT=1` turns a skipped table or figure into an error.

`--simulate` (lib/sim.py) is a deterministic discrete-event simulation: Poisson arrivals, a constant service time per kind, cores pooled (per core with stealing for the skewed variant), non-preemptive, the policies and options on the sort keys of `runtime/sched_policy.h` with absolute deadlines, a 32-slot ring per core with an arrival-order overflow list, and a constant 15-25 µs network path. It finds every configuration's SLO-load by the harness's bisection and pass rule over 3 seeds and both paths, and lists each number DESIGN.md section 9 cites against its own (about 2 minutes on 256 cores; `--sim-n 100000` for a quick run).

## Results

`results/<workload>/<session>/` (see `lib/results.py`): `summary.csv` (one row per level and group; failed levels are rows, never dropped), `segments.csv` (time split per kind), `waits.csv` (runqueue wait and handler time p99.9 and max), `counters.csv` (server counters, requests per server RX kthread), `cells.csv` (each cell attempt: status, SLO-load or knee stage-1 value), `meta.json` (code commit and key, nodes, clocks, calibration, shuffled orders and their seeds, skew map), `raw/` (the client's output; not committed).

Two nodes have no shared clock: of the per-request split, runqueue wait, handler time and client lag are exact, and the rest is `in + out` (latency − runqueue − handler); `in` and `out` alone mean nothing.

## Settled constants

Each is one constant in `lib/spec.py` or one line in a workload file: `CAP_RULE` (cap = SLO − own duration, every class, the largest over a class's kinds), `SERVED_RESP_FRAC`/`SERVED_UNANSWERED`/`CLIENT_LIMIT_FRAC` (99% / 0.1% / 97%), `RESTART_AFTER` (failed level only), `CONNS_PER_CORE` (32), `OPTION_KNOBS` (the +cap/+promote config lines: class 95/500/500, mixed 495/250/500, duration 0/500/0, overhead 500/500/500; X = 250, 500 on duration), mixed's batch hint (`low:550:50`), the skew shares (`workloads/class.json`: 40/20/20/20). Every configuration runs except those the runtime rejects (`fifo+cap`, `fifo+promote`, `edf+promote`, `+cap` with `+promote`): each policy with and without `+rx`, and on class (base, overload, skewed), mixed, duration and duration-mislabeled also `+cap` and `+promote` with `prio`, `prio_edf`, `hinted`, and `edf+cap`; the core-count variants run every policy with and without `+rx`. Configurations equal by construction are both run and compared as A/A pairs (`aa_pairs`, P15). `tests/test_spec.py` pins the matrix and the pairs.

## Skew

The IOKernel steers a packet to server kthread `flow_tbl[rss_hash % kthreads]` (`iokernel/rx.c`; the table is the identity when every kthread is active, as here), with the NIC's Toeplitz hash of the 5-tuple. The client's connections use fixed local ports, so each connection's server kthread is fixed for a node pair and core count. Before the first skew run, `run.py` runs a probe (fifo, light load) and reads each connection's server RX kthread from the replies (`ConnRx`, from the `CONFIG_SCHED_TRACE` stamps), stores the map in `meta.json`, and then gives each connection a rate weight (`loadgen --conn-weights`) so that kthread 0's connections carry 40% of requests and each other kthread's 20%. Every level records requests per RX kthread (`counters.csv`, `rx_k<i>`), which verifies the split.

## Tests

```
python3 -m unittest discover -s tests      # from study/
```
