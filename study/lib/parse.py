"""Parsing one loadgen client invocation's output (--groups both).

Lines read:
  all, ... / class:<c>, ... / kind:<k>, ...   result rows (ROW_FIELDS)
  Means: all=.. kind:x=..                      mean latency of answered requests
  Counts: all=<sent>/<answered> kind:x=..      exact request counts (measured part)
  Segments: kind:x mean ... | tail99 ... | tscerr mean=.. max=..
  Waits: kind:x n=.. rq_p999=.. rq_max=.. svc_p999=.. svc_max=..
  RxKthreads: <k>=<requests> ...               answered requests per server RX kthread
  ConnRx: <conn>=<kthread> ...                 each connection's server RX kthread
  RtStats: key=delta ...                       server runtime counters over the level
  Aborting: schedule adherance is low          the client saturated
  CLIENT_EXIT=<code>                           the harness's own marker

Counts, Waits, RxKthreads and ConnRx are absent from older loadgen builds;
everything that uses them falls back (see rules.py).

Segments on two nodes: lag, rq, svc and the stolen fractions are exact; "in"
and "out" each mix the two nodes' clocks, but in + out (= latency - rq - svc
from the send) is exact. The analysis uses rest = in + out only.
"""

ROW_FIELDS = ["group", "dist", "sent_rps", "resp_rps", "dropped", "adherence",
              "p0", "p50", "p90", "p99", "p999", "p9999", "max", "deadline_met"]
KEEP_PREFIXES = ("Group,", "all,", "class:", "kind:", "RtStats:", "Means:", "Segments:",
                 "Counts:", "Waits:", "RxKthreads:", "ConnRx:", "WARNING", "Aborting",
                 "CLIENT_EXIT=", "thread '", "HARNESS",
                 # the reason a client failed: a panic's message, stat-connection errors
                 "called `", "Stat receive error", "Failed to read stats", "Failed to parse stats",
                 "Error", "error:")


def _num(v):
    v = v.strip()
    if v in ("-", ""):
        return None
    if v.lower() in ("inf", "infinity"):
        return float("inf")
    return float(v.rstrip("%"))


def keep_lines(text):
    """The lines of a client's output worth keeping in raw/."""
    return "\n".join(l for l in text.splitlines() if l.startswith(KEEP_PREFIXES)) + "\n"


def _kv(s):
    out = {}
    for kv in s.split():
        k, sep, v = kv.partition("=")
        if sep:
            out[k] = v
    return out


def parse_level(text):
    """Parses one client invocation.

    Returns a dict:
      rows      one dict per group (ROW_FIELDS + mean, sent_n, answered_n)
      rt        server counter deltas (ints)
      segments  dicts: group, part (mean / tail99), n, lag, in, rq, svc, out,
                stolen, pktstolen, tscerr_mean, tscerr_max
      waits     dicts: group, n, rq_p999, rq_max, svc_p999, svc_max
      rx        {server kthread: answered requests}
      connrx    {connection index: server kthread}
      failed    no "all" row (loadgen's short row: almost nothing answered,
                or the client crashed)
      aborted   loadgen's "schedule adherance is low" abort
      exit      the client's exit code, if the harness marker is present
    """
    rows, rt, means, counts = [], {}, {}, {}
    segments, waits, rx, connrx = [], [], {}, {}
    res = {"failed": False, "aborted": False, "exit": None}
    for line in text.splitlines():
        if line.startswith("RtStats: "):
            for k, v in _kv(line[len("RtStats: "):]).items():
                try:
                    rt[k] = int(v)
                except ValueError:
                    pass
        elif line.startswith("Means: "):
            means = {k: float(v) for k, v in _kv(line[len("Means: "):]).items()}
        elif line.startswith("Counts: "):
            for k, v in _kv(line[len("Counts: "):]).items():
                s, _, a = v.partition("/")
                counts[k] = (int(s), int(a))
        elif line.startswith("Segments: "):
            segments += _parse_segments_line(line)
        elif line.startswith("Waits: "):
            group, *rest = line[len("Waits: "):].split()
            w = {"group": group}
            for k, v in _kv(" ".join(rest)).items():
                w[k] = float(v)
            waits.append(w)
        elif line.startswith("RxKthreads: "):
            rx = {int(k): int(v) for k, v in _kv(line[len("RxKthreads: "):]).items()}
        elif line.startswith("ConnRx: "):
            connrx = {int(k): int(v) for k, v in _kv(line[len("ConnRx: "):]).items()
                      if v != "-"}
        elif line.startswith(("all, ", "class:", "kind:")):
            parts = [p.strip() for p in line.split(",")]
            if len(parts) < 14:
                continue  # loadgen's short row: almost no responses
            row = {"group": parts[0], "dist": parts[1]}
            for name, v in zip(ROW_FIELDS[2:], parts[2:14]):
                row[name] = _num(v)
            rows.append(row)
        elif "Aborting: schedule adherance is low" in line:
            res["aborted"] = True
        elif line.startswith("CLIENT_EXIT="):
            try:
                res["exit"] = int(line.split("=", 1)[1])
            except ValueError:
                pass
    for r in rows:
        r["mean"] = means.get(r["group"])
        s, a = counts.get(r["group"], (None, None))
        r["sent_n"], r["answered_n"] = s, a
    if not any(r["group"] == "all" for r in rows):
        res["failed"] = True
    res.update(rows=rows, rt=rt, segments=segments, waits=waits, rx=rx, connrx=connrx)
    return res


def _parse_segments_line(line):
    head, *parts = line[len("Segments: "):].split(" | ")
    group, which, *kvs = head.split()
    blocks = [(which, kvs)] + [(p.split()[0], p.split()[1:]) for p in parts]
    out, err = [], {}
    for which, kvs in blocks:
        vals = dict(kv.split("=") for kv in kvs)
        if which == "tscerr":
            err = {"tscerr_mean": float(vals["mean"]), "tscerr_max": float(vals["max"])}
            continue
        row = {"group": group, "part": which}
        for k, v in vals.items():
            row[k] = float(v.rstrip("%"))
        out.append(row)
    for r in out:
        r.update(err)
    return out


def parse_segments(text):
    """The Segments lines alone (kept for callers of the older API)."""
    return parse_level(text)["segments"]
