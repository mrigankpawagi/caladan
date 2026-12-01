"""The session's result files and how run.py and analyze.py share them.

results/<workload>/<session>/
  summary.csv    one row per level and group (all, class:<c>, kind:<k>);
                 failed levels get an "all" row with failed=1, never dropped
  segments.csv   the per-request time split per level and kind (mean, tail99)
  waits.csv      runqueue wait and handler time p99.9 and max per level and kind
  counters.csv   server runtime counters and requests per server RX kthread,
                 per level
  cells.csv      one row per finished cell attempt: a cell is one phase of one
                 configuration in one repeat (a search, a sweep, the overload
                 levels, a knee stage); status ok or error, and its result
  meta.json      code commit, nodes, calibration, plans and seeds, clocks
  raw/<cell>/a<attempt>/<step>-<level>.out   the client's kept output lines

Every row carries the cell id and attempt. A cell interrupted mid-way leaves
rows of an attempt with no cells.csv row; on resume run.py starts a new
attempt, and the analysis reads only the rows of each cell's last finished
attempt (valid_rows). Errored attempts stay in the files and are listed.
"""

import csv
import json
import os

BASE_FIELDS = ["session", "workload", "variant", "config", "repeat", "phase", "cell",
               "attempt", "step", "try", "rho", "load_rps", "restarted"]
SUMMARY_FIELDS = BASE_FIELDS + [
    "group", "sent_rps", "resp_rps", "dropped", "sent_n", "answered_n", "adherence",
    "p0", "p50", "p90", "p99", "p999", "p9999", "max", "deadline_met", "mean",
    "failed", "aborted", "client_limited", "collapse", "served", "level_pass", "binding",
    "error"]
CELL_FIELDS = ["session", "workload", "variant", "config", "repeat", "phase", "cell",
               "attempt", "status", "value", "censor", "binding", "levels", "started",
               "finished", "error"]


def cell_id(phase, variant, config, repeat):
    return "%s:%s:%s:r%d" % (phase, variant, config, repeat)


def append_csv(path, rows, fields=None):
    """Appends rows. If they bring columns the file lacks, the file is
    rewritten with the union of columns, so no value is silently dropped."""
    if not rows:
        return
    want = list(fields or [])
    for r in rows:
        want += [k for k in r if k not in want]
    if os.path.exists(path) and os.path.getsize(path) > 0:
        with open(path, newline="") as f:
            rd = csv.reader(f)
            have = next(rd, [])
        missing = [k for k in want if k not in have]
        if missing:
            with open(path, newline="") as f:
                old = list(csv.DictReader(f))
            fieldnames = have + missing
            with open(path, "w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=fieldnames)
                w.writeheader()
                w.writerows(old)
        else:
            fieldnames = have
        with open(path, "a", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fieldnames, restval="")
            w.writerows(rows)
            f.flush()
            os.fsync(f.fileno())
    else:
        with open(path, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=want, restval="")
            w.writeheader()
            w.writerows(rows)


def read_csv(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def finished_cells(d):
    """{cell: last finished cells.csv row} (any status)."""
    out = {}
    for r in read_csv(os.path.join(d, "cells.csv")):
        out[r["cell"]] = r
    return out


def ok_cells(d):
    """{cell: its last attempt that finished with status ok}."""
    out = {}
    for r in read_csv(os.path.join(d, "cells.csv")):
        if r["status"] == "ok":
            out[r["cell"]] = r
    return out


def next_attempt(d, cell):
    """The attempt number a new run of `cell` gets: one past any attempt
    that left rows or a cells.csv entry."""
    n = 0
    for name in ("cells.csv", "summary.csv"):
        for r in read_csv(os.path.join(d, name)):
            if r.get("cell") == cell:
                n = max(n, int(r["attempt"]))
    return n + 1


def valid_rows(d, name):
    """Rows of results file `name` that belong to each cell's last attempt
    finished with status ok."""
    ok = {c: r["attempt"] for c, r in ok_cells(d).items()}
    return [r for r in read_csv(os.path.join(d, name))
            if r.get("cell") in ok and r.get("attempt") == ok[r["cell"]]]


def load_meta(d):
    p = os.path.join(d, "meta.json")
    if os.path.exists(p):
        with open(p) as f:
            return json.load(f)
    return {}


def save_meta(d, meta):
    p = os.path.join(d, "meta.json")
    tmp = p + ".tmp"
    with open(tmp, "w") as f:
        json.dump(meta, f, indent=1, sort_keys=True)
        f.write("\n")
    os.replace(tmp, p)
