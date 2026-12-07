# study/: scheduling hints in Caladan

The harness and analysis for the pre-registered study in [DESIGN.md](DESIGN.md): which hint-aware scheduling policies are worth it on two nodes (server and client), what they cost, and who pays.

Two entry points: **`run_all.sh`** runs every experiment of a session and writes all measured data to `data/` (gitignored, published as a release, never committed); **`make_figures.sh`** regenerates every figure and table of the report from that data alone into `results/<session>/` (committed, and what the report links).

```
study/
  run_all.sh          the whole study for a session: calibration, pair checks and smoke, DESIGN.md 10's items, pickbench
  make_figures.sh     every figure and table from data/<session>/ into results/<session>/
  hardware/           per-hardware settings: xl170.json, c6525.json
  run.py              one step (a workload, calibration, pair info, pickbench); run_all.sh drives it
  report_figures.py   the figures REPORT.md shows (results/<session>/report/)
  analyze.py          SLO-load, verdicts, A/A, tables, figures, predictions; --knee, --predict, --simulate, --pickbench
  lib/orchestrate.py  run_all.sh's steps
  lib/spec.py         workloads, configurations, the SLO and cap rules, the settled constants
  lib/rules.py        served / pass / collapse, the SLO-load search, the paired rule, the knee
  lib/parse.py        the client's output
  lib/results.py      the data files, the data directory's layout and resume bookkeeping
  lib/queueing.py     the model behind DESIGN.md section 9 (M/G/k, M/G/1, Cobham)
  lib/sim.py          the discrete-event simulation behind section 9's tails (lib/sim_report.py: --simulate)
  lib/remote.py       ssh to the nodes; lib/fake.py simulated nodes (--fake, --dry-run)
  workloads/          class, mixed, deadlines, duration, duration-mislabeled, overhead (+ variants), cal-*
  pickbench/          cycles per pick (DESIGN.md 8.4)
  tests/              unit and end-to-end tests (no hardware)
  nodes.json.example  copy to nodes.json
  data/               (gitignored) everything measured
  results/<session>/  (committed) make_figures.sh's output; results/model-sim.md: the pre-registered simulation
```

## Reproduce

**(a) Nodes.** Get one or two node pairs (server + client each) of one hardware type: CloudLab `xl170` (hardware profile `xl170`) or `c6525-25g` (profile `c6525`). Set each node up (below), then copy `nodes.json.example` to `nodes.json` and fill in one entry per pair under `"pairs"` (`A`, `B`): each pair's `server` and `client` with `ssh` (user@host), `ip` (experiment LAN) and `nic_pci` (`lspci | grep -i mellanox`); shared keys (`repo`, `repo_stock`, `netmask`, `gateway`, `port`) at the top level. IOKernel arguments and clock pinning come from the hardware profile, not from nodes.json. The code under test is `HEAD` of this checkout: commit and push first (run.py refuses uncommitted code or an unpushed `HEAD`, and builds `HEAD` on the nodes itself).

**(b) Run everything** (from `study/`, in tmux; one command per session):

```
./run_all.sh --session main --hardware xl170 --pairs A,B
```

It runs, in order: a check of each pair (hostnames; NIC firmware against the profile's minimum: below it, stop); the hardware's calibration on the first pair if `data/calibration-<hardware>.json` is missing or incomplete (iterations per µs, `cal-handler`: defines ρ, `cal-stock`: the knee bound, `cal-client`: chooses `client_kthreads`; another hardware's calibration is never touched; if the 10 and 50 µs services' handler times are > 25% off the named times, it stops and prints the `iters_per_us_manual` to set); per new node pair (by hostnames) or new code, a handler-time check against the calibration (> 2% reported, DESIGN.md 8.5) and the smoke checks (class, mixed, overhead, deadlines, duration, class skew; a failure stops everything, naming the pair, workload and log); DESIGN.md 10's priority items 1-8 in order, one process per pair, each variant on one pair (variant locks), in rounds until nothing is left in error; then pickbench on each pair's server. Interrupted (window end, ssh drop, Ctrl-C)? **Rerun the same command**: finished calibration, setup and cells are skipped; an interrupted cell restarts as a new attempt. Next window with new nodes: update `nodes.json` (same pair names) and rerun; the new pairs get their check and smoke automatically. `--items 1,2` narrows the items; `--pairs A` runs on one pair; `--data DIR` moves the data; arguments after `--` go to every plan step (e.g. `-- --repeats 1`). Logs: `data/<session>/logs/<pair>-<step>.log`. Exit status: 0 complete, 1 stopped (message says why), 3 work left in error (rerun), 130 interrupted.

**(c) Figures and tables:**

```
./make_figures.sh main                     # data/main/ -> results/main/ (PNG + Markdown; index.md lists them)
./make_figures.sh main --data /path/to/data --out /tmp/main-figs
```

It reads only `data/<session>/` and writes F1-F9 (`plots/`), T1, T2, T4 (`<workload>/tables[-<variant>].md`), T3 (`overhead/knee.md`), `scorecard.md`, `scaling.md`, `predictions.md` (T5), `model-predictions.md`, `model-sim.md` and `pickbench[-<node>].md`, into a fresh directory that replaces `results/<session>/`. Rerunning gives byte-identical files. Needs Python 3 with matplotlib and numpy.

**(d) Without hardware:** download the session's data release, unpack it so that `data/<session>/` exists, and run only (c).

### Data layout (`data/`, gitignored)

```
data/calibration-<hardware>.json        the hardware's calibration (rho, knee bound, client kthreads)
data/calibration-<hardware>/cal-*/      its runs
data/<session>/session.json             hardware (one per session) and every node pair seen: hostnames, NIC firmware, CPU
data/<session>/calibration-<hw>.json    the calibration the session ran with (all make_figures.sh needs besides the rows)
data/<session>/<workload>/              summary.csv, segments.csv, waits.csv, counters.csv, cells.csv, meta.json, raw/
data/<session>/setup/<pair>-<server>-<client>/   that pair's cal-handler, smoke, setup.json
data/<session>/pickbench/<pair>-<host>.csv      pickbench per server (+ .meta.json: clock, commit)
data/<session>/logs/                    run_all.sh's step logs
```

Every row of the CSVs and every `cells.csv` row records `hardware`, `pair`, `server_host`, `client_host` and `code_sha`. `raw/<cell>/a<attempt>/` holds the client's output per level and the IOKernel's and server's logs. A session made with the old layout (`results/<workload>/<session>/`) moves with `./run.py --migrate results`.

### Hardware profiles (`hardware/<name>.json`)

| profile | nodes | IOKernel | server kthreads | clock | NIC firmware |
|---|---|---|---|---|---|
| `xl170` | Intel Xeon E5-2640 v4, 10 cores | `ias noht` | ≤ 8 (2/4/6/8) | performance governor, `intel_pstate/no_turbo` 1 (2.4 GHz) | ConnectX-4 Lx ≥ 14.32 |
| `c6525` | AMD EPYC 7302P, 16 cores (c6525-25g) | `ias nobw noht` | ≤ 8 (2/4/6/8, as the design; cores 10-15 idle) | performance governor, `cpufreq/boost` 0 | ConnectX-5: recorded |

Each profile also names its calibration file. A session is one hardware (`session.json`); use another session name for another hardware.

### A fresh node pair (CloudLab xl170 or c6525-25g, Ubuntu 22.04)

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
ethtool -i $(ip -o -4 addr | awk '/10\.10\.1\./{print $2}') | grep firmware      # xl170 ConnectX-4 Lx: need >= 14.32
lspci | grep -i mellanox                                                          # nic_pci for nodes.json
```

`setup_machine.sh` (ksched, sysctls) must be rerun after a reboot. run_all.sh checks the NIC firmware against the hardware profile (xl170: ≥ 14.32; a node with 14.18 cannot run DPDK and stops the run: swap it) and records it (c6525's ConnectX-5: recorded only).

## Single steps (run.py)

run_all.sh is a sequence of these; each takes `--hardware`, `--data`, `--pair`, and resumes like the whole.

```
./run.py --pair-info --session main --pair A --hardware xl170          # hostnames, NIC firmware (exit 4 if too old), CPU
./run.py --calibrate-iters --session calibration-xl170 --pair A --hardware xl170
./run.py --write-calibration calibration-xl170 --hardware xl170       # -> data/calibration-xl170.json
./run.py cal-handler --session calibration-xl170 --pair A --hardware xl170
./run.py class --smoke --session main/setup/test --pair A --hardware xl170   # prints "smoke: OK", else exit 2
./run.py --priority 1,2 --session main --pair A --hardware xl170      # items in order; exit 3: work in error, 5: left to the other pair
./run.py class --variant cores2,cores8 --session main --pair B --hardware xl170
./run.py --pickbench --session main --pair A --hardware xl170
./run.py --plan                                                       # DESIGN.md 10's items, windows and budget
```

`./run.py --plan` prints the priority order with the budget computed from the workload files: 210 workload-variant configurations, 58.2 pair-hours of runs, 74.8 with setup, pickbench and 15% contingency, against 86 reserved.

| item | what | `--priority` runs | pair-hours |
|---|---|---|---|
| 1 | calibration (run_all.sh), class, mixed | class, mixed | 9.4 + calibration |
| 2 | overload | class overload | 1.9 |
| 3 | overhead on 2 cores, pickbench (run_all.sh, at the end) | overhead (knee, 2 cores) | 3.6 |
| 4 | cores 2 and 8: `fifo`, `hinted` (P11) | class and mixed `cores2a`, `cores8a` | 2.2 |
| 5 | skew | class skew | 4.7 |
| 6 | deadlines, duration | deadlines, duration | 8.5 |
| 7 | cores 2 and 8: the full set, `fifo` and `hinted` again (the copies are an A/A across pairs and days) | class and mixed `cores2`, `cores8` | 11.0 |
| 8 | cores 6; overhead 4, 8, then 6 cores; duration-mislabeled; 3-class | class/mixed cores6, overhead cores4, cores8, cores6, duration-mislabeled, overhead 3class | 16.9 |

- Two pairs write one session safely when both processes run from one checkout (run_all.sh does): every data-file write holds `data/<session>/<workload>/.lock`, `meta.json` is changed by read-modify-write under it, and a variant being run holds `.variant-<variant>.lock`. A pass therefore runs on one pair, unless it is interrupted and resumed on another; the tables name the pairs of each repeat and flag repeats that mixed pairs.
- Overhead 3-class (`--variant 3class`) runs stage 2 around the 2-core `hinted` stage-1 F (the base variant's; or `--knee-f hinted=<F>`).
- `runtime_sched_stats 1` (per-class pick and wait counters, overdue and promoted picks) is on for the fixed sweeps and overload levels only, never for searches or knees (its per-pick scan is overhead); each row says which (`sched_stats`).
- `--dry-run` prints every remote command (against simulated nodes, writing nothing); `--fake` runs the whole flow on simulated nodes (`./run_all.sh ... --fake` too).
- `--configs a,b`, `--repeats N`, `--phases search` narrow a run; `--no-extra` turns off the extra-repeat rule.
- If the client cannot reach 1.2 × the expected knee on a core count (DESIGN.md 8.3 step 4), use the overhead variants `cores<N>-2us`.
- Calibration by hand: `iters_per_us_manual` in the calibration file pins iterations per µs (`--write-calibration` keeps it and notes the measured value); it warns if a service time's handler time is > 10% off.

## Analysis (analyze.py; make_figures.sh runs all of it)

```
./analyze.py main                         # data/main/ -> results/main/: tables, figures, scorecard, predictions
./analyze.py --knee main                  # overhead knees only
./analyze.py --pickbench FILE.csv --out DIR
./analyze.py --predict --cal FILE         # DESIGN.md section 9's model numbers (lib/queueing.py)
./analyze.py --simulate --cal FILE        # the simulation behind section 9's tail numbers (lib/sim.py)
```

`--data DIR` and `--out DIR` (`--plots DIR`) relocate input and output; `STUDY_STRICT=1` turns a skipped table or figure into an error. `--simulate` (lib/sim.py) is a deterministic discrete-event simulation: Poisson arrivals, a constant service time per kind, cores pooled (per core with stealing for the skewed variant), non-preemptive, the policies and options on the sort keys of `runtime/sched_policy.h` with absolute deadlines, a 32-slot ring per core with an arrival-order overflow list, and a constant 15-25 µs network path. It finds every configuration's SLO-load by the harness's bisection and pass rule over 3 seeds and both paths, and lists each number DESIGN.md section 9 cites against its own (about 2 minutes on 256 cores; `--sim-n 100000` for a quick run; `make_figures.sh --sim-n N` passes it on).

Two nodes have no shared clock: of the per-request split, runqueue wait, handler time and client lag are exact, and the rest is `in + out` (latency − runqueue − handler); `in` and `out` alone mean nothing.

## Settled constants

Each is one constant in `lib/spec.py` or one line in a workload file: `CAP_RULE` (cap = SLO − own duration, every class, the largest over a class's kinds), `SERVED_RESP_FRAC`/`SERVED_UNANSWERED`/`CLIENT_LIMIT_FRAC` (99% / 0.1% / 97%), `RESTART_AFTER` (failed level only), `CONNS_PER_CORE` (32), `OPTION_KNOBS` (the +cap/+promote config lines: class 95/500/500, mixed 495/250/500, duration 0/500/0, overhead 500/500/500; X = 250, 500 on duration), mixed's batch hint (`low:550:50`), the skew shares (`workloads/class.json`: 40/20/20/20). Every configuration runs except those the runtime rejects (`fifo+cap`, `fifo+promote`, `edf+promote`, `+cap` with `+promote`): each policy with and without `+rx`, and on class (base, overload, skewed), mixed, duration and duration-mislabeled also `+cap` and `+promote` with `prio`, `prio_edf`, `hinted`, and `edf+cap`; the core-count variants run every policy with and without `+rx`. Configurations equal by construction are both run and compared as A/A pairs (`aa_pairs`, P15). `tests/test_spec.py` pins the matrix and the pairs.

## Skew

The IOKernel steers a packet to server kthread `flow_tbl[rss_hash % kthreads]` (`iokernel/rx.c`; the table is the identity when every kthread is active, as here), with the NIC's Toeplitz hash of the 5-tuple. The client's connections use fixed local ports, so each connection's server kthread is fixed for a node pair and core count. Before the first skew run, `run.py` runs a probe (fifo, light load) and reads each connection's server RX kthread from the replies (`ConnRx`, from the `CONFIG_SCHED_TRACE` stamps), stores the map in `meta.json`, and then gives each connection a rate weight (`loadgen --conn-weights`) so that kthread 0's connections carry 40% of requests and each other kthread's 20%. Every level records requests per RX kthread (`counters.csv`, `rx_k<i>`), which verifies the split.

## Tests

```
python3 -m unittest discover -s tests      # from study/; tests/test_run_all.py runs run_all.sh and make_figures.sh on fake nodes
```
