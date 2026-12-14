# Artifacts: Request Hints for Microsecond-Scale Scheduling in Caladan

This archive contains the paper, the code it describes, the experiment harness, the raw data,
and the script that regenerates every figure and every number in the paper from that data.

## Layout

| Path | What it is |
|---|---|
| `paper.pdf` | the paper |
| `caladan/` | our Caladan fork at the commit the paper describes (source only; see "Submodules") |
| `caladan/study/paper/` | the paper's LaTeX source, `figures.py`, `build.sh` and the generated `figs/` and `numbers.tex` |
| `caladan/study/data/main/` | the raw data of every experiment in the paper |
| `caladan/study/data/calibration-xl170.json` | the calibration the runs used (handler times, client settings) |
| `caladan/study/` | the harness (`run_all.sh`, `run.py`, `lib/`), the analysis (`analyze.py`), the workload definitions (`workloads/`), tests, and the longer report (`REPORT.md`) with every table (`results/main/`) |
| `caladan.bundle` | the same tree as a git repository (`git clone caladan.bundle`), for re-running the experiments |
| `SUBMODULES.txt` | the pinned commits of Caladan's third-party submodules |

## Regenerate the figures and numbers

Requirements: Python 3 with `numpy` and `matplotlib` (tested with Python 3.12, matplotlib 3.6);
for the PDF, a TeX Live with `latexmk` and the ACM fonts (Ubuntu: `texlive-latex-extra`,
`texlive-fonts-extra`, `texlive-publishers`). No special hardware is needed.

```
cd caladan/study/paper
./build.sh
```

`build.sh` runs `figures.py`, which reads `../data/main/` and writes `figs/*.pdf` (every figure
in the paper) and `numbers.tex` (every number quoted in the text, used through `\N{...}`), then
builds `paper.pdf`. It takes under a minute on one core. The figure files are byte-identical to
the ones shipped here; to check, keep a copy of `figs/` and `numbers.tex` before running and
compare afterwards with `cmp`.

| Figure | Function in `figures.py` |
|---|---|
| Fig. 1, SLO-load per workload and policy | `fig_slo_load` |
| Fig. 2, *Tiers* latency and the options | `fig_tiers` |
| Fig. 3, *Conflict* latency | `fig_conflict` |
| Fig. 4, SLO-load against cores | `fig_cores` |
| Fig. 5, cost (knee relative to `fifo`) | `fig_cost` |

## What the raw data is

Each workload directory in `data/main/` holds, per measured load level, the client's and the
server's output (`raw/`) and the files `run.py` parsed from them while the experiment ran
(`lib/parse.py`): `summary.csv` (per request type: latency percentiles, counts), `segments.csv`
(per-request time split), `waits.csv`, `counters.csv` (scheduler counters, including cycles per
decision), `cells.csv` (one row per SLO-load search) and `meta.json`. `figures.py` and
`analyze.py` read these files. Host names and network addresses of the test machines are kept as
provenance; the login user name was replaced by `user`.

## Names in the paper and in the code

| Paper | Code and data |
|---|---|
| *Tiers*, *Urgency*, *Bimodal*, *Mislabeled*, *Conflict* | `class`, `deadlines`, `duration`, `duration-mislabeled`, `mixed` |
| `prio-edf` | `prio_edf` |
| options `+cap`, `+promote` | the same |

## Scope

The paper covers a subset of what was measured. The code and the data also contain a third
option, `+rx` (`runtime_sched_softirq_first`), and `study/DESIGN.md`, `study/REPORT.md` and
`study/results/main/` describe the full study, including that option and a set of predictions
written before the measurements. Where `REPORT.md` and the paper word a result differently,
the paper's wording is the more recent one.

## Re-running the experiments

This needs two machines per server–client pair with Mellanox ConnectX-4 Lx NICs (firmware
14.32 or later) and Caladan's usual setup. Re-running needs a git checkout, because Caladan
fetches its third-party code as git submodules. `caladan.bundle` is the same tree as a git
repository, with its history:

```
git clone -b study-run caladan.bundle caladan-git
cd caladan-git
git submodule update --init      # fetches the commits listed in SUBMODULES.txt
```

Then follow `study/README.md`: `./run_all.sh --session main --hardware xl170 --pairs A,B` runs
every experiment (resumable), and `./make_figures.sh main` rebuilds the full tables in
`results/main/`.

## Submodules

Caladan pins DPDK, SPDK, rdma-core, PCM and snappy as git submodules and patches them at build
time. We did not modify them, so this archive does not include them; `SUBMODULES.txt` lists the
exact commits.
