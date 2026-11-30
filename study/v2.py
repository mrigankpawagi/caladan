#!/usr/bin/env python3
"""Analysis for the v2 study (DESIGN-v2.md): SLO-load, the paired decision
rule, price, mean waits against predictions, per-request time split, and
the W1 knee.

  ./v2.py <workload> <session> [--variant V]
        results/<workload>/<session>/tables[-V].md (SLO-load, p99 and mean waits at
        rho >= 0.8, price, time split, mean-wait check), perkind[-V].md (p99, mean
        latency and throughput per kind at rho 0.8 and 0.9) and
        plots/v2-<workload>-<session>[-V].png
  ./v2.py --split <kind> <workload> <session> [--variant V]
        plots/v2-<workload>-<session>[-V]-split.png: where <kind>'s time goes at the top load
  ./v2.py --scorecard <session>
        results/scorecard-<session>.md and plots/v2-scorecard-<session>.png (all
        workloads but W1 and W5), then prints the A/A spread table
  ./v2.py --knee w1-overhead <session>
        results/w1-overhead/<session>/knee.md: the W1 capacity table
  ./v2.py --numbers <session> [--cost-session v2cost] [--rerun-session v2b]
                                [--diag-session diag]
        results/numbers-<session>.md: the numbers REPORT.md cites that no table
        states (A/A tests, the mean-wait check by kind of cell, +rx per kind,
        W3's conserved mean wait, timing outliers, the in-run pick cost, W5 burst)
  ./v2.py --recheck <workload> <session>
        results/<workload>/<session>/recheck.md: each configuration X against
        old:X, the same configuration on the measured code (RECHECK.md)
  ./v2.py --brackets w1-overhead <session>
        prints, per configuration, the stage-2 levels of the W1 knee search (a
        10k grid inside the stage-1 bracket), for run.py --rps

Definitions (fixed in DESIGN-v2.md before the runs):
- ratio(rho) = max over scored kinds of p99 / SLO (inf if the level failed)
- SLO-load = the first grid point where ratio > 1, interpolated linearly in
  ratio from the point before; ">= top" if it never exceeds 1; "< bottom" if
  the first point already does
- a difference between two configurations counts if, in every repeat, the
  paired ratio of their values lies beyond +-5% on the same side
"""

import argparse
import csv
import json
import math
import os
import statistics
import sys
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.colors as mcolors  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lib.queueing import predictions  # noqa: E402

LADDER = ["stock", "fifo", "prio", "prio_edf", "hinted", "edf"]
# cells where the ladder makes two configurations identical by construction
# (DESIGN-v2.md): workload -> groups of policies that must tie
CONSTRUCTION_TIES = {
    "w2b-hol-class": [["prio", "prio_edf", "hinted"], ["fifo", "edf"]],
    "w3-deadlines": [["fifo", "prio"], ["prio_edf", "hinted", "edf"]],
    "w2a-hol-service": [["fifo", "prio", "prio_edf", "edf"]],
    "w4-wrong-hints": [["fifo", "prio", "prio_edf", "edf"]],
    "w6-mixed-hints": [["prio_edf", "hinted"]],
}
# the scorecard's workloads, ordered by the information they need
WORKLOAD_ORDER = [("w2b-hol-class", "W2b class"), ("w3-deadlines", "W3 deadline"),
                  ("w2a-hol-service", "W2a size"), ("w4-wrong-hints", "W4 wrong size"),
                  ("w6-mixed-hints", "W6 all hints")]
COLORS = {"stock": "#52514e", "fifo": "#898781", "prio": "#2a78d6", "prio_edf": "#1baf7a",
          "hinted": "#6250d6", "edf": "#eb6834"}
MARKERS = {"stock": "*", "fifo": "o", "prio": "s", "prio_edf": "D", "hinted": "P", "edf": "^"}
THRESH = 0.05


def order(configs):
    """Ladder order, each policy followed by its +rx variant."""
    def key(c):
        base, _, extra = c.partition("+")
        return (LADDER.index(base) if base in LADDER else 99, extra)
    return sorted(configs, key=key)


def style(c):
    base, _, extra = c.partition("+")
    return COLORS.get(base, "#52514e"), MARKERS.get(base, "o"), "--" if extra else "-"


def fnum(v):
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return x


def iok_preempts(d):
    """IOKernel PREEMPT events per run of session directory `d`: counted from
    the IOKernel logs raw/<run>/rps<N>.iok when they are present, and then
    saved to iok-preempt.csv, which is read when they are not (the raw files
    are in the data release, not in the branch)."""
    path = os.path.join(d, "iok-preempt.csv")
    raw = os.path.join(d, "raw")
    if not os.path.isdir(raw):
        return [int(r["preempt"]) for r in csv.DictReader(open(path))]
    rows = []
    for run in sorted(os.listdir(raw)):
        for fn in sorted(os.listdir(os.path.join(raw, run))):
            if fn.endswith(".iok"):
                rows.append((run, fn[:-len(".iok")], sum(
                    int(l.split()[2]) for l in open(os.path.join(raw, run, fn))
                    if len(l.split()) == 3 and l.split()[1] == "PREEMPT")))
    if rows:
        with open(path, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["run", "level", "preempt"])
            w.writerows(rows)
    return [n for _, _, n in rows]


def load_session(wid, session, variant=None):
    d = os.path.join(HERE, "results", wid, session)
    meta = json.load(open(os.path.join(d, "meta.json")))
    rows = [r for r in csv.DictReader(open(os.path.join(d, "summary.csv")))
            if variant is None or r.get("variant") == variant]
    segs = []
    if os.path.exists(os.path.join(d, "segments.csv")):
        segs = [r for r in csv.DictReader(open(os.path.join(d, "segments.csv")))
                if variant is None or r.get("variant") == variant]
    ctr = []
    if os.path.exists(os.path.join(d, "counters.csv")):
        ctr = [r for r in csv.DictReader(open(os.path.join(d, "counters.csv")))
               if variant is None or r.get("variant") == variant]
    spec = dict(meta["workload"])
    return d, meta, spec, rows, segs, ctr


def slo_load(points, grid):
    """points: {rho: ratio}. Returns (value, censor) with censor in
    {"", ">=", "<"}."""
    prev = None
    for rho in grid:
        r = points.get(rho, math.inf)
        if r > 1:
            if prev is None:
                return grid[0], "<"
            r0 = points[prev]
            if math.isinf(r):
                return prev, ""
            return prev + (1 - r0) / (r - r0) * (rho - prev), ""
        prev = rho
    return grid[-1], ">="


def paired(a, b):
    """Decision rule: 'higher'/'lower' if every paired ratio a/b is beyond
    +-THRESH on the same side; 'tie' only if every ratio is within +-THRESH;
    otherwise 'inconclusive'. a, b: {repeat: value}."""
    ratios = [a[r] / b[r] for r in a if r in b and b[r] and a[r] is not None
              and not math.isinf(a[r]) and not math.isinf(b[r])]
    if not ratios:
        return "n/a", []
    if all(x > 1 + THRESH for x in ratios):
        return "higher", ratios
    if all(x < 1 - THRESH for x in ratios):
        return "lower", ratios
    if all(abs(x - 1) <= THRESH for x in ratios):
        return "tie", ratios
    return "inconclusive", ratios


def compare(c1, c2, sload, top_ratio):
    """c1 against c2 on SLO-load by the paired rule; when both are censored
    at the top of the grid (or the SLO-load comparison cannot clear the
    threshold because one is censored there), the tie-break compares the
    scored kinds' worst p99/SLO at the top load (lower is better), under the
    same rule. Returns (verdict, basis, ratios); verdict is 'better',
    'worse', 'tie' or 'inconclusive'."""
    a, b = sload.get(c1, {}), sload.get(c2, {})
    cens = lambda per: all(cz == ">=" for _, cz in per.values()) if per else False
    if not (cens(a) and cens(b)):
        v, rr = paired({k: x for k, (x, _) in a.items()}, {k: x for k, (x, _) in b.items()})
        if v in ("higher", "lower") or not (cens(a) or cens(b)):
            return {"higher": "better", "lower": "worse"}.get(v, v), "SLO-load", rr
    v, rr = paired(top_ratio.get(c1, {}), top_ratio.get(c2, {}))
    return {"higher": "worse", "lower": "better"}.get(v, v), "p99/SLO at top load", rr


def config_metrics(spec, rows):
    """Per-configuration cells of a session: p99, mean and min latency by
    (config, kind, rho) and repeat, SLO-load per repeat, and the worst
    scored p99/SLO at the top load per repeat."""
    kinds = {k["name"]: k for k in spec["kinds"]}
    scored = [n for n, k in kinds.items() if k.get("scored")]
    grid = sorted(set(float(r["rho"]) for r in rows if r["rho"]))
    configs = order(set(r["policy"] for r in rows))
    reps = sorted(set(int(r["repeat"]) for r in rows))

    p99 = defaultdict(dict)      # (config, kind, rho) -> {repeat: p99}
    mean = defaultdict(dict)
    p0 = defaultdict(dict)
    for r in rows:
        if not r["rho"] or not r["group"].startswith("kind:"):
            if r["group"] == "all" and int(r.get("failed") or 0) and r["rho"]:
                for n in kinds:  # a failed level fails every kind
                    p99[(r["policy"], n, float(r["rho"]))][int(r["repeat"])] = math.inf
            continue
        n = r["group"][5:]
        key = (r["policy"], n, float(r["rho"]))
        v = fnum(r["p99"])
        p99[key][int(r["repeat"])] = math.inf if v is None else v
        mean[key][int(r["repeat"])] = fnum(r["mean"])
        p0[key][int(r["repeat"])] = fnum(r["p0"])

    # SLO-load per config and repeat
    sload = {}
    for c in configs:
        per = {}
        for rep in reps:
            pts = {}
            for rho in grid:
                vals = [p99[(c, n, rho)].get(rep) for n in scored]
                if any(v is None for v in vals):
                    continue
                pts[rho] = max(v / kinds[n]["slo_us"] for n, v in zip(scored, vals))
            if pts:
                per[rep] = slo_load(pts, grid)
        sload[c] = per

    top = grid[-1]
    top_ratio = {}
    for c in configs:
        per = {}
        for rep in reps:
            vals = [p99[(c, n, top)].get(rep) for n in scored]
            if all(v is not None for v in vals):
                per[rep] = max(v / kinds[n]["slo_us"] for n, v in zip(scored, vals))
        top_ratio[c] = per
    return dict(kinds=kinds, scored=scored, grid=grid, configs=configs, reps=reps, p99=p99,
                mean=mean, p0=p0, sload=sload, top_ratio=top_ratio)


def analyze_workload(wid, session, variant=None):
    d, meta, spec, rows, segs, ctr = load_session(wid, session, variant)
    if variant:
        spec = dict(spec, **spec.get("variants", {}).get(variant, {}))
    cal = meta["calibration"]
    m = config_metrics(spec, rows)
    kinds, scored, grid, configs, reps = (m["kinds"], m["scored"], m["grid"], m["configs"],
                                          m["reps"])
    p99, mean, p0, sload, top_ratio = m["p99"], m["mean"], m["p0"], m["sload"], m["top_ratio"]
    price = [n for n, k in kinds.items() if not k.get("scored")]
    top = grid[-1]

    def med(dct):
        xs = [x for x in dct.values() if x is not None]
        return statistics.median(xs) if xs else None

    out = ["# %s%s, session %s" % (wid, " (%s)" % variant if variant else "", session), "",
           spec.get("title", ""), "",
           "Scored kinds: %s (SLO %s). Price: %s. %d repeats; configurations in ladder order."
           % (", ".join(scored), ", ".join("%s %d us" % (n, kinds[n]["slo_us"]) for n in scored),
              ", ".join(price) or "none", len(reps)), ""]

    out += ["## SLO-load", "",
            "Highest rho at which every scored kind's p99 <= its SLO, per repeat (>= means it "
            "never crossed within the grid). Compared by the paired rule; when the SLO-load "
            "cannot decide because of the grid top, by the worst scored p99/SLO at rho %.2f."
            % top, "",
            "| config | SLO-load (median) | per repeat | worst p99/SLO at top | vs fifo | "
            "vs the rung below |", "|---|---|---|---|---|---|"]
    for c in configs:
        per = sload[c]
        if not per:
            continue
        vals = [v for v, _ in per.values()]
        cens = set(cz for _, cz in per.values())
        m = statistics.median(vals)
        def verdict_vs(other):
            if c == other or other not in sload:
                return ""
            v, basis, rr = compare(c, other, sload, top_ratio)
            return "%s on %s (%s)" % (v, basis, ", ".join("%.2f" % x for x in rr))
        base, _, extra = c.partition("+")
        below = base if extra else (LADDER[LADDER.index(base) - 1]
                                          if base in LADDER and LADDER.index(base) > 1 else "")
        tr = top_ratio.get(c, {})
        out.append("| %s | %s%.2f | %s | %s | %s | %s |" % (
            c, ">=" if cens == {">="} else ("<" if cens == {"<"} else ""), m,
            ", ".join("%s%.2f" % (cz, v) for v, cz in (per[k] for k in sorted(per))),
            "%.2f" % statistics.median(tr.values()) if tr else "-",
            verdict_vs("fifo"), (verdict_vs(below) if below and base != "edf" else
                                 verdict_vs("prio_edf") if base == "edf" else "")))
    out.append("")

    for rho in [x for x in grid if x >= 0.8]:
        out += ["## rho = %.2f" % rho, "",
                "p99 per kind (median of repeats), its ratio to the SLO, mean wait (mean minus "
                "min latency) and the predicted mean wait (pooled / per core).", ""]
        pred = predictions(spec, cal, rho)
        predc = predictions(spec, cal, rho, pooled=False)
        hdr = "| config | " + " | ".join("%s p99 | %s wait (pred)" % (n, n) for n in kinds) + " |"
        out += [hdr, "|" + "---|" * (hdr.count("|") - 1)]
        for c in configs:
            cells = []
            for n in kinds:
                k = (c, n, rho)
                pv = med(p99[k])
                wv = [mean[k][r] - p0[k][r] for r in mean[k]
                      if mean[k][r] is not None and p0[k].get(r) is not None]
                base = c.split("+")[0]
                pr = pred.get(base, {}).get(n)
                pc = predc.get(base, {}).get(n)
                slo = kinds[n].get("slo_us")
                cells.append("%s%s | %s (%s)" % (
                    "-" if pv is None else ("inf" if math.isinf(pv) else "%.0f" % pv),
                    " (%.2f)" % (pv / slo) if pv is not None and slo and not math.isinf(pv) else "",
                    "%.1f" % statistics.median(wv) if wv else "-",
                    "%.1f/%.0f" % (pr, pc) if pr is not None else "-"))
            out.append("| %s | %s |" % (c, " | ".join(cells)))
        out.append("")
        if price and "fifo" in configs:
            out += ["Price at rho %.2f: unscored kinds' p99 against fifo (paired)." % rho, ""]
            for c in configs:
                if c == "fifo":
                    continue
                for n in price:
                    v, rr = paired(p99[(c, n, rho)], p99[("fifo", n, rho)])
                    if rr:
                        out.append("- %s, %s: %s (%s)" % (c, n, v, ", ".join("%.2f" % x for x in rr)))
            out.append("")

    # per-request split at the top load
    if segs:
        top = grid[-1]
        out += ["## Where the time goes at rho = %.2f (us; mean over repeats)" % top, "",
                "lag = client send minus schedule; in = send to server enqueue (delivery and "
                "RX-queue wait, plus classification); rq = runqueue; svc = handler; out = reply "
                "path; thread stolen = the handler ran on another kthread than the one that "
                "queued it; packet stolen = the packet was processed by another kthread than the "
                "owner of its RX queue.", ""]
        out += ["| config | kind | part | lag | in | rq | svc | out | thread stolen % | "
                "packet stolen % |", "|---|---|---|---|---|---|---|---|---|---|"]
        acc = defaultdict(list)
        for s in segs:
            if s["rho"] and abs(float(s["rho"]) - top) < 1e-9:
                acc[(s["policy"], s["group"][5:], s["part"])].append(s)
        for c in configs:
            for n in kinds:
                for part in ("mean", "tail99"):
                    xs = acc.get((c, n, part))
                    if not xs:
                        continue
                    f = lambda k: statistics.mean(float(x[k]) for x in xs)
                    out.append("| %s | %s | %s | %.1f | %.1f | %.1f | %.1f | %.1f | %.0f | %s |" % (
                        c, n, part, f("lag"), f("in"), f("rq"), f("svc"), f("out"), f("stolen"),
                        "%.0f" % f("pktstolen") if "pktstolen" in xs[0] else "-"))
        out.append("")
    if ctr and any(c.get("antagonist_rate") for c in ctr):
        out += ["## Batch job's work rate (units/s, median of repeats)", "",
                "| config | " + " | ".join("%.2f" % g for g in grid) + " |",
                "|---|" + "---|" * len(grid)]
        ar = defaultdict(list)
        for r in ctr:
            if r.get("antagonist_rate"):
                ar[(r["policy"], float(r["rho"]))].append(float(r["antagonist_rate"]))
        for c in configs:
            out.append("| %s | %s |" % (c, " | ".join(
                "%.0f" % statistics.median(ar[(c, g)]) if ar.get((c, g)) else "-" for g in grid)))
        out.append("")

    out += ["## Mean-wait check (pre-registered)", "",
            "dwait = growth of the kind's mean latency over rho %.2f, net of the change in "
            "its handler time, paired by repeat; predicted = pred(rho) - pred(%.2f) pooled / "
            "per core." % (grid[0], grid[0]), ""]
    out += delta_wait_table(wid, spec, cal, rows, segs)
    out.append("")
    name = "%s-%s%s" % (wid, session, "-" + variant if variant else "")
    suffix = "-" + variant if variant else ""
    with open(os.path.join(d, "tables%s.md" % suffix), "w") as f:
        f.write("\n".join(out) + "\n")
    with open(os.path.join(d, "perkind%s.md" % suffix), "w") as f:
        f.write("\n".join(perkind_table(wid, session, variant, spec, rows, configs, grid))
                + "\n")
    plot_workload(name, spec, kinds, scored, configs, grid, p99, sload, segs)
    return {"sload": sload, "configs": configs, "scored": scored, "top_ratio": top_ratio}


def savefig(fig, name):
    """Writes plots/<name>.png and closes the figure."""
    os.makedirs(os.path.join(HERE, "plots"), exist_ok=True)
    fig.savefig(os.path.join(HERE, "plots", name + ".png"), dpi=150,
                facecolor=fig.get_facecolor(), bbox_inches="tight")
    plt.close(fig)


def perkind_table(wid, session, variant, spec, rows, configs, grid, loads=(0.8, 0.9)):
    """Per configuration at each of `loads`: the rate the client sent, the
    share of it answered, and every kind's p99 and mean latency (medians of
    repeats); then the range of sent/offered and answered/sent over every
    run and load."""
    kinds = [k["name"] for k in spec["kinds"]]
    cell = defaultdict(list)
    for r in rows:
        if r["rho"]:
            cell[(r["policy"], float(r["rho"]), r["group"])].append(r)

    def med(xs):
        xs = [x for x in xs if x is not None]
        return statistics.median(xs) if xs else None

    out = ["# %s%s, session %s: latency per kind and throughput" % (
        wid, " (%s)" % variant if variant else "", session), "",
           "Medians of repeats. sent = requests per second the client sent; answered = "
           "responses / requests sent; p99 and mean latency in us.", ""]
    for rho in [x for x in loads if x in grid]:
        offered = med([fnum(r["load_rps"]) for c in configs
                       for r in cell[(c, rho, "all")]])
        out += ["## rho = %.2f (offered %.0f req/s)" % (rho, offered), "",
                "| config | sent | answered | " + " | ".join(
                    "%s p99 | %s mean" % (n, n) for n in kinds) + " |",
                "|---|---|---|" + "---|---|" * len(kinds)]
        for c in configs:
            al = cell[(c, rho, "all")]
            if not al:
                continue
            failed = sum(int(r.get("failed") or 0) for r in al)
            sent = med([fnum(r["sent_rps"]) for r in al])
            ans = med([fnum(r["resp_rps"]) / fnum(r["sent_rps"]) for r in al
                       if fnum(r["sent_rps"]) and fnum(r["resp_rps"]) is not None])
            cells = []
            for n in kinds:
                ks = cell[(c, rho, "kind:" + n)]
                p = med([fnum(r["p99"]) if fnum(r["p99"]) is not None else math.inf
                         for r in ks])
                m = med([fnum(r["mean"]) for r in ks])
                cells += ["-" if p is None else "inf" if math.isinf(p) else "%.0f" % p,
                          "-" if m is None else "%.1f" % m]
            out.append("| %s | %s | %s%s | %s |" % (
                c, "-" if sent is None else "%.0f" % sent,
                "-" if ans is None else "%.1f%%" % (100 * ans),
                " (%d failed)" % failed if failed else "", " | ".join(cells)))
        out.append("")
    al = [r for r in rows if r["rho"] and r["group"] == "all"]
    so = [fnum(r["sent_rps"]) / fnum(r["load_rps"]) for r in al if fnum(r["sent_rps"])]
    ans = [fnum(r["resp_rps"]) / fnum(r["sent_rps"]) for r in al
           if fnum(r["sent_rps"]) and fnum(r["resp_rps"]) is not None]
    failed = sum(int(r.get("failed") or 0) for r in al)
    out.append("Over all %d runs and loads: the client sent %.1f-%.1f%% of the offered rate; "
               "%.1f-%.1f%% of the requests sent were answered; %d levels failed." % (
                   len(al), 100 * min(so), 100 * max(so), 100 * min(ans), 100 * max(ans),
                   failed))
    return out


def setup_axes(ax):
    ax.set_facecolor("#fcfcfb")
    ax.grid(axis="y", color="#e1e0d9", linewidth=0.6)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)


def plot_workload(name, spec, kinds, scored, configs, grid, p99, sload, segs):
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9,
                         "axes.edgecolor": "#c3c2b7", "axes.labelcolor": "#52514e",
                         "xtick.color": "#898781", "ytick.color": "#898781"})
    names = list(kinds)
    fig, axes = plt.subplots(1, len(names) + 1, figsize=(3.3 * (len(names) + 1), 3.6))
    fig.patch.set_facecolor("#fcfcfb")
    for ax, n in zip(axes, names):
        setup_axes(ax)
        slo = kinds[n]["slo_us"]
        for c in configs:
            ys = []
            for g in grid:
                vals = [v for v in p99[(c, n, g)].values()]
                ys.append(statistics.median(vals) / slo if vals else None)
            pts = [(g, y) for g, y in zip(grid, ys) if y is not None and not math.isinf(y)]
            col, mk, ls = style(c)
            ax.plot([p[0] for p in pts], [p[1] for p in pts], color=col, marker=mk,
                    linestyle=ls, linewidth=1.8, markersize=4.5, markeredgecolor="#fcfcfb",
                    label=c)
        ax.axhline(1, color="#898781", linestyle=(0, (4, 3)), linewidth=1)
        ax.set_title("%s p99 / SLO (%d us)%s" % (n, slo, "" if n in scored else ", price"),
                     fontsize=9.5, loc="left", color="#0b0b0b")
        ax.set_xlabel("offered load (rho)")
        ax.set_ylim(bottom=0)
    ax = axes[-1]
    setup_axes(ax)
    xs, labels = [], []
    for i, c in enumerate(configs):
        per = sload.get(c)
        if not per:
            continue
        vals = sorted(v for v, _ in per.values())
        col, _, ls = style(c)
        m = statistics.median(vals)
        ax.bar(i, m, color=col, width=0.7, hatch="//" if ls == "--" else None,
               edgecolor="#fcfcfb", linewidth=1)
        ax.plot([i, i], [vals[0], vals[-1]], color="#0b0b0b", linewidth=1)
        ge = all(cz == ">=" for _, cz in per.values())
        crowded = len(configs) > 6  # upright labels would overlap
        ax.annotate((">=%.2f" if ge else "%.2f") % m, (i, m), xytext=(0, 3),
                    textcoords="offset points", ha="center", va="bottom", fontsize=7.5,
                    color="#0b0b0b", rotation=90 if crowded else 0)
        xs.append(i)
        labels.append(c)
    ax.set_xticks(xs, labels, rotation=45, ha="right")
    ax.set_ylim(min(grid) - 0.05, max(grid) + (0.16 if len(configs) > 6 else 0.08))
    ax.set_title("SLO-load (higher is better)", fontsize=9.5, loc="left", color="#0b0b0b")
    h, lab = axes[0].get_legend_handles_labels()
    fig.legend(h, lab, loc="upper center", ncol=min(len(lab), 10), frameon=False, fontsize=8.5,
               bbox_to_anchor=(0.5, 1.06))
    fig.suptitle("%s: %s" % (name, spec.get("title", "")), x=0.01, ha="left", y=1.14,
                 fontsize=10.5, color="#0b0b0b")
    fig.tight_layout()
    savefig(fig, "v2-%s" % name)


def knee_levels(rows, bound):
    """W1's pass rule per run and level: {(config, rps): {repeat: passed}},
    passed = the level did not fail, has zero drops and p99 <= bound us."""
    ok = defaultdict(dict)
    for r in rows:
        if r["group"] != "all":
            continue
        p = fnum(r.get("p99"))
        ok[(r["policy"], int(r["load_rps"]))][int(r["repeat"])] = (
            not int(r.get("failed") or 0) and p is not None and not math.isinf(p)
            and p <= bound and (fnum(r.get("dropped")) or 0) == 0)
    return ok


def knee(wid, session, bound=70.0):
    d, meta, spec, rows, segs, ctr = load_session(wid, session)
    configs = order(set(r["policy"] for r in rows))
    ok = knee_levels(rows, bound)  # (config, rps) -> {repeat: pass}
    grid = sorted(set(int(r["load_rps"]) for r in rows))
    out = ["# %s, session %s: capacity (knee)" % (wid, session), "",
           "Capacity = highest offered load at which every repeat has zero drops and p99 <= "
           "%d us; a fresh server for every level. Each cell: repeats passing / run." % bound, "",
           "| config | capacity | vs fifo | contiguous | " + " | ".join("%.2fM" % (g / 1e6) for g in grid)
           + " |", "|---|---|---|---|" + "---|" * len(grid)]
    caps, contig = {}, {}
    for c in configs:
        tested = [g for g in grid if ok.get((c, g))]
        passing = [g for g in tested if all(ok[(c, g)].values())]
        # pre-registered: the highest level that passes in every repeat
        caps[c] = max(passing) if passing else None
        # for reference: the highest level below which every tested level passes
        cg = None
        for g in tested:
            if all(ok[(c, g)].values()):
                cg = g
            else:
                break
        contig[c] = cg
    for c in configs:
        cells = []
        for g in grid:
            v = ok.get((c, g), {})
            cells.append("%d/%d" % (sum(v.values()), len(v)) if v else "-")
        rel = ("%+.1f%%" % ((caps[c] - caps["fifo"]) / caps["fifo"] * 100)
               if caps.get(c) and caps.get("fifo") else "-")
        out.append("| %s | %s | %s | %s | %s |" % (
            c, "%.2fM" % (caps[c] / 1e6) if caps[c] else "< %.2fM" % (grid[0] / 1e6), rel,
            "%.2fM" % (contig[c] / 1e6) if contig[c] else "-", " | ".join(cells)))
    open(os.path.join(d, "knee.md"), "w").write("\n".join(out) + "\n")
    print("\n".join(out))
    return caps


def delta_wait_cells(wid, spec, cal, rows, segs):
    """The pre-registered mean-wait check (DESIGN-v2.md, amendments), one
    dict per (config, rho >= 0.8, kind): measured dwait(rho) =
    [mean(rho) - mean(base)] - [handler(rho) - handler(base)], paired within
    each repeat (median over repeats), against the predicted pred(rho) -
    pred(base), pooled (lo) and per core (hi); base is the lowest load.
    Pass: within +-25% of pooled for fifo-like configurations (fifo, stock,
    and those tied with fifo by construction), within [pooled, per core]
    for the others."""
    grid = sorted(set(float(r["rho"]) for r in rows if r["rho"]))
    base_rho = grid[0]
    reps = sorted(set(int(r["repeat"]) for r in rows))
    mean = {}
    for r in rows:
        if r["rho"] and r["group"].startswith("kind:") and fnum(r["mean"]) is not None:
            mean[(r["policy"], r["group"][5:], float(r["rho"]), int(r["repeat"]))] = fnum(r["mean"])
    svc = {}
    for x in segs:
        if x["rho"] and x["part"] == "mean":
            svc[(x["policy"], x["group"][5:], float(x["rho"]), int(x["repeat"]))] = float(x["svc"])
    kinds = [k["name"] for k in spec["kinds"]]
    p0, c0 = predictions(spec, cal, base_rho), predictions(spec, cal, base_rho, pooled=False)
    cells = []
    for c in order(set(r["policy"] for r in rows)):
        base = c.split("+")[0]
        fifo_like = base in ("fifo", "stock") or any(
            "fifo" in g and base in g for g in CONSTRUCTION_TIES.get(wid, []))
        for rho in [g for g in grid if g >= 0.8]:
            p1, c1 = predictions(spec, cal, rho), predictions(spec, cal, rho, pooled=False)
            for n in kinds:
                ds = []
                for rep in reps:
                    k1, k0 = (c, n, rho, rep), (c, n, base_rho, rep)
                    if k1 in mean and k0 in mean and k1 in svc and k0 in svc:
                        ds.append((mean[k1] - mean[k0]) - (svc[k1] - svc[k0]))
                cell = {"config": c, "rho": rho, "kind": n, "fifo_like": fifo_like,
                        "rx": "+" in c, "m": None}
                if ds and base in p1:
                    m = statistics.median(ds)
                    lo, hi = p1[base][n] - p0[base][n], c1[base][n] - c0[base][n]
                    ok = (abs(m - lo) <= 0.25 * lo if fifo_like
                          else min(lo, hi) <= m <= max(lo, hi))
                    # favoured / deferred: predicted to wait less / more than under fifo
                    fl = p1["fifo"][n] - p0["fifo"][n]
                    role = ("fifo-like" if fifo_like else "favoured" if lo < fl - 1e-9
                            else "deferred" if lo > fl + 1e-9 else "unchanged")
                    cell.update(m=m, lo=lo, hi=hi, ok=ok, role=role)
                cells.append(cell)
    return cells


def delta_wait_table(wid, spec, cal, rows, segs):
    """The mean-wait check as markdown lines (see delta_wait_cells)."""
    cells = delta_wait_cells(wid, spec, cal, rows, segs)
    kinds = [k["name"] for k in spec["kinds"]]
    out = ["| config | rho | " + " | ".join("%s dwait meas (pooled / per core) ok" % k
                                            for k in kinds) + " |",
           "|---|---|" + "---|" * len(kinds)]
    byrow = defaultdict(dict)
    for x in cells:
        byrow[(x["config"], x["rho"])][x["kind"]] = x
    for (c, rho), row in byrow.items():
        out.append("| %s | %.2f | %s |" % (c, rho, " | ".join(
            "-" if row[n]["m"] is None else "%.1f (%.1f / %.0f) %s" % (
                row[n]["m"], row[n]["lo"], row[n]["hi"], "yes" if row[n]["ok"] else "NO")
            for n in kinds)))
    verdicts = [x["ok"] for x in cells if x["m"] is not None and not x["rx"]]
    out.append("")
    out.append("Pre-registered check passes in %d of %d cells (policies without +rx)."
               % (sum(verdicts), len(verdicts)))
    return out


def scorecard(session):
    """SLO-load of every configuration on every workload, ladder order."""
    res = {}
    for wid, _ in WORKLOAD_ORDER:
        try:
            res[wid] = analyze_workload(wid, session)
        except FileNotFoundError:
            pass
    configs = order(set(c for r in res.values() for c in r["configs"]))
    lines = ["# Ladder scorecard, session %s" % session, "",
             "SLO-load (median of repeats; >= means it never crossed within the grid, followed "
             "by the pre-registered tie-break in brackets: the worst scored p99/SLO at rho 0.9, "
             "lower is better). Workloads ordered by the information they need. Cells marked = "
             "must tie with the others marked = in the same column by construction.", "",
             "| config | " + " | ".join(lab for wid, lab in WORKLOAD_ORDER if wid in res) + " |",
             "|---|" + "---|" * len(res)]
    fig, ax = plt.subplots(figsize=(1.8 * len(res) + 2.2, 0.55 * len(configs) + 1.6))
    fig.patch.set_facecolor("#fcfcfb")
    ax.set_facecolor("#fcfcfb")
    cols = [wid for wid, _ in WORKLOAD_ORDER if wid in res]
    cmap = mcolors.LinearSegmentedColormap.from_list("seq", ["#f0efec", "#86b6ef", "#2a78d6",
                                                             "#184f95"])
    for i, c in enumerate(configs):
        cells = []
        for j, wid in enumerate(cols):
            per = res[wid]["sload"].get(c)
            if not per:
                cells.append("-")
                continue
            m = statistics.median(v for v, _ in per.values())
            ge = all(cz == ">=" for _, cz in per.values())
            tie = any(c.split("+")[0] in g and "+" not in c
                      for g in CONSTRUCTION_TIES.get(wid, []))
            tr = res[wid]["top_ratio"].get(c, {})
            txt = "%s%.2f%s" % (">=" if ge else "", m, " =" if tie else "")
            cell = txt
            if ge and tr:  # the pre-registered tie-break inside censored cells
                cell += " (%.2f)" % statistics.median(tr.values())
                txt += "\n(%.2f)" % statistics.median(tr.values())
            cells.append(cell)
            shade = min(max((m - 0.7) / 0.2, 0.0), 1.0)  # floats: an int indexes the colormap
            ax.add_patch(plt.Rectangle((j, i), 0.96, 0.9, color=cmap(shade)))
            ax.text(j + 0.48, i + 0.45, txt, ha="center", va="center", fontsize=8,
                    color="#ffffff" if shade > 0.55 else "#0b0b0b")
        lines.append("| %s | %s |" % (c, " | ".join(cells)))
    ax.set_xlim(0, len(cols))
    ax.set_ylim(len(configs), 0)
    ax.set_xticks([j + 0.48 for j in range(len(cols))],
                  [lab for wid, lab in WORKLOAD_ORDER if wid in res], fontsize=8.5)
    ax.xaxis.tick_top()
    ax.set_yticks([i + 0.45 for i in range(len(configs))], configs, fontsize=8.5)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.tick_params(length=0)
    ax.set_title("SLO-load: highest load meeting every scored SLO (higher is better; "
                 "= marks a tie by construction;\nin brackets for >=0.90: worst scored "
                 "p99/SLO at rho 0.9, lower is better)", fontsize=9.5, loc="left", pad=28,
                 color="#0b0b0b")
    fig.tight_layout()
    savefig(fig, "v2-scorecard-%s" % session)
    out = os.path.join(HERE, "results", "scorecard-%s.md" % session)
    open(out, "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


def timesplit(wid, session, kind, variant=None):
    """Where the scored kind's time goes at the top load: mean and slowest 1%,
    per configuration (client lag, which is negative, is left out)."""
    d, meta, spec, rows, segs, ctr = load_session(wid, session, variant)
    grid = sorted(set(float(r["rho"]) for r in rows if r["rho"]))
    top = grid[-1]
    acc = defaultdict(list)
    for x in segs:
        if x["rho"] and abs(float(x["rho"]) - top) < 1e-9 and x["group"] == "kind:" + kind:
            acc[(x["policy"], x["part"])].append(x)
    configs = order(set(c for c, _ in acc))
    parts = [("in", "send to enqueue (delivery, RX queue)", "#eb6834"),
             ("rq", "runqueue", "#2a78d6"), ("svc", "handler", "#c3c2b7"),
             ("out", "reply path", "#898781")]
    fig, axes = plt.subplots(1, 2, figsize=(10, 0.42 * len(configs) + 1.6), sharey=True)
    fig.patch.set_facecolor("#fcfcfb")
    for ax, part, title in zip(axes, ("mean", "tail99"), ("mean request", "slowest 1%")):
        setup_axes(ax)
        ax.grid(axis="x", color="#e1e0d9", linewidth=0.6)
        ax.grid(axis="y", visible=False)
        for i, c in enumerate(configs):
            xs = acc.get((c, part))
            if not xs:
                continue
            left = 0
            for k, lab, col in parts:
                v = statistics.mean(float(x[k]) for x in xs)
                ax.barh(i, v, left=left, color=col, height=0.7, edgecolor="#fcfcfb",
                        linewidth=1, label=lab if i == 0 else None)
                left += v
            ax.annotate("%.0f" % left, (left, i), xytext=(3, 0), textcoords="offset points",
                        va="center", fontsize=7.5, color="#0b0b0b")
        ax.set_yticks(range(len(configs)), configs)
        ax.set_title("%s: %s" % (kind, title), fontsize=9.5, loc="left", color="#0b0b0b")
        ax.set_xlabel("us")
    axes[0].invert_yaxis()  # shared axis: once, so the ladder reads top-down
    h, lab = axes[0].get_legend_handles_labels()
    fig.legend(h, lab, loc="upper center", ncol=4, frameon=False, fontsize=8.5,
               bbox_to_anchor=(0.5, 1.04))
    fig.suptitle("%s at rho %.2f: where %s requests spend their time" % (wid, top, kind),
                 x=0.01, ha="left", y=1.1, fontsize=10.5, color="#0b0b0b")
    fig.tight_layout()
    savefig(fig, "v2-%s-%s%s-split" % (wid, session, "-" + variant if variant else ""))


def aa_noise(session):
    """Configurations identical by construction, used as A/A tests: the spread
    of their medians per metric (max/min - 1), per workload and load."""
    out = ["| workload | identical configs | rho | scored p99 spread | price p99 spread |",
           "|---|---|---|---|---|"]
    for wid, _ in WORKLOAD_ORDER:
        try:
            d, meta, spec, rows, segs, ctr = load_session(wid, session)
        except FileNotFoundError:
            continue
        kinds = {k["name"]: k for k in spec["kinds"]}
        for group in CONSTRUCTION_TIES.get(wid, []):
            for rho in ("0.8", "0.9"):
                def spread(names):
                    vals = []
                    for c in group:
                        xs = [fnum(r["p99"]) for r in rows if r["policy"] == c and r["rho"] == rho
                              and r["group"] in ["kind:" + n for n in names]]
                        xs = [x for x in xs if x is not None and not math.isinf(x)]
                        if xs:
                            vals.append(statistics.median(xs))
                    return "%.1f%%" % ((max(vals) / min(vals) - 1) * 100) if len(vals) > 1 else "-"
                sc = [n for n, k in kinds.items() if k.get("scored")]
                pr = [n for n, k in kinds.items() if not k.get("scored")]
                out.append("| %s | %s | %s | %s | %s |" % (
                    wid, ", ".join(group), rho, spread(sc), spread(pr) if pr else "-"))
    return out


def knee_brackets(wid, session, bound=70.0):
    """Stage-2 levels: a 10k grid strictly inside each configuration's
    stage-1 bracket (last level passing in every repeat, first failing)."""
    d, meta, spec, rows, segs, ctr = load_session(wid, session)
    grid = sorted(set(int(r["load_rps"]) for r in rows))
    ok = knee_levels(rows, bound)
    out = {}
    for c in order(set(r["policy"] for r in rows)):
        last = None
        for g in grid:
            v = ok.get((c, g), {})
            if v and all(v.values()):
                last = g
            else:
                break
        if last is None or last == grid[-1]:
            out[c] = []
            continue
        nxt = grid[grid.index(last) + 1]
        out[c] = list(range(last + 10000, nxt, 10000))
    return out


def aa_comparisons(wid, rows, spec, loads=(0.8, 0.85, 0.9)):
    """A/A tests: every pair of configurations identical by construction,
    on every kind's p99, at each of `loads`, under the paired rule. Returns
    (verdict, ratios, rho) per comparison."""
    p99 = defaultdict(dict)
    for r in rows:
        if r["rho"] and r["group"].startswith("kind:"):
            v = fnum(r["p99"])
            p99[(r["policy"], r["group"][5:], float(r["rho"]))][int(r["repeat"])] = (
                math.inf if v is None else v)
    out = []
    for group in CONSTRUCTION_TIES.get(wid, []):
        for i, a in enumerate(group):
            for b in group[i + 1:]:
                for k in spec["kinds"]:
                    for rho in loads:
                        v, rr = paired(p99[(a, k["name"], rho)], p99[(b, k["name"], rho)])
                        out.append((v, rr, rho))
    return out


def numbers(session, cost_session, rerun_session, diag_session):
    """results/numbers-<session>.md: the numbers REPORT.md cites that no
    table states directly."""
    out = ["# Numbers cited in REPORT.md (v2.py --numbers, session %s)" % session, ""]

    # 1. A/A tests
    allc = []
    for wid, _ in WORKLOAD_ORDER:
        d, meta, spec, rows, segs, ctr = load_session(wid, session)
        allc += [(wid,) + c for c in aa_comparisons(wid, rows, spec)]
    cnt = defaultdict(int)
    for c in allc:
        cnt[c[1]] += 1
    r09 = [x for c in allc if c[3] == 0.9 for x in c[2]]
    out += ["## A/A tests", "",
            "Every pair of configurations identical by construction (CONSTRUCTION_TIES), on "
            "every kind's p99, at rho 0.8, 0.85 and 0.9, under the paired rule.", "",
            "- comparisons: %d; %s" % (len(allc), ", ".join(
                "%s %d" % (v, cnt[v]) for v in ("tie", "inconclusive", "higher", "lower", "n/a")
                if cnt[v])),
            "- paired ratios at rho 0.9 (later configuration over earlier, in "
            "CONSTRUCTION_TIES order): %.2f to %.2f" % (min(r09), max(r09)), ""]

    # 2. the mean-wait check, by kind of cell
    out += ["## Mean-wait check, by kind of cell (policies without +rx)", "",
            "measured / pooled = measured dwait over the pooled prediction. fifo-like = fifo "
            "and configurations tied with it by construction; favoured / deferred = kinds the "
            "policy is predicted to make wait less / more than fifo does.", "",
            "| workload | cells | role | passing | measured / pooled | above per-core bound |",
            "|---|---|---|---|---|---|"]
    tot, ok = 0, 0
    for wid, _ in WORKLOAD_ORDER:
        d, meta, spec, rows, segs, ctr = load_session(wid, session)
        cells = [x for x in delta_wait_cells(wid, spec, meta["calibration"], rows, segs)
                 if x["m"] is not None and not x["rx"]]
        tot += len(cells)
        ok += sum(x["ok"] for x in cells)
        for role in ("fifo-like", "favoured", "deferred", "unchanged"):
            xs = [x for x in cells if x["role"] == role]
            if not xs:
                continue
            q = [x["m"] / x["lo"] for x in xs]
            out.append("| %s | %d | %s | %d | %.2f to %.2f | %d |" % (
                wid, len(xs), role, sum(x["ok"] for x in xs), min(q), max(q),
                sum(x["m"] > max(x["lo"], x["hi"]) for x in xs)))
            passing = ["%s %s %.2f" % (x["config"], x["kind"], x["rho"]) for x in xs if x["ok"]]
            if passing and role != "deferred":
                out.append("| | | passing: %s | | | |" % "; ".join(passing))
    out += ["", "Total: %d of %d cells pass." % (ok, tot), ""]

    # 3. what +rx does to each kind's p99, and W3's conserved mean wait
    out += ["## +rx against the same policy without it, per kind, at rho 0.9", "",
            "Per-repeat paired ratios p99(X+rx) / p99(X), and the paired rule's verdict.", "",
            "| workload | policy X | kind | scored | ratios | verdict |", "|---|---|---|---|---|---|"]
    rxv, rxn = defaultdict(list), defaultdict(int)
    for wid, _ in WORKLOAD_ORDER:
        d, meta, spec, rows, segs, ctr = load_session(wid, session)
        p99 = defaultdict(dict)
        for r in rows:
            if r["rho"] and float(r["rho"]) == 0.9 and r["group"].startswith("kind:"):
                v = fnum(r["p99"])
                p99[(r["policy"], r["group"][5:])][int(r["repeat"])] = math.inf if v is None else v
        configs = order(set(r["policy"] for r in rows))
        for c in [c for c in configs if c + "+rx" in configs]:
            for k in spec["kinds"]:
                v, rr = paired(p99[(c + "+rx", k["name"])], p99[(c, k["name"])])
                out.append("| %s | %s | %s | %s | %s | %s |" % (
                    wid, c, k["name"], "yes" if k.get("scored") else "no",
                    ", ".join("%.3f" % x for x in rr), v))
                rxv[{"lower": "lower", "higher": "higher"}.get(v, "tie or inconclusive")] += rr
                rxn[{"lower": "lower", "higher": "higher"}.get(v, "tie or inconclusive")] += 1
    out.append("")
    for v in ("lower", "higher", "tie or inconclusive"):
        if rxn[v]:
            out.append("- %s: %d cells, per-repeat ratios %.3f to %.3f" % (
                v, rxn[v], min(rxv[v]), max(rxv[v])))
    out.append("")
    try:
        d, meta, spec, rows, segs, ctr = load_session("w3-deadlines", session)
        w = {k["name"]: k["weight"] for k in spec["kinds"]}
        wait = defaultdict(list)
        for r in rows:
            if r["rho"] and r["group"].startswith("kind:") and fnum(r["mean"]) is not None:
                wait[(r["policy"], float(r["rho"]), r["group"][5:])].append(
                    fnum(r["mean"]) - fnum(r["p0"]))
        configs = order(set(r["policy"] for r in rows))
        grid = sorted(set(float(r["rho"]) for r in rows if r["rho"]))

        def mw(c, rho):
            return sum(w[n] * statistics.median(wait[(c, rho, n)]) for n in w) / sum(w.values())
        dev, devrx = [], []
        for c in configs:
            ref = "fifo+rx" if "+rx" in c else "fifo"
            for rho in grid:
                (devrx if "+rx" in c else dev).append((mw(c, rho) / mw(ref, rho) - 1, c, rho))
        out += ["## W3: mean wait across orders (Kleinrock's conservation law)", "",
                "Request-weighted mean wait (mean minus min latency, median of repeats per kind) "
                "of each configuration against fifo's (fifo+rx's for +rx configurations), at "
                "every load.", "",
                "- without +rx: %+.1f%% to %+.1f%% (at rho 0.9: %+.1f%% to %+.1f%%)" % (
                    100 * min(dev)[0], 100 * max(dev)[0],
                    100 * min(x for x in dev if x[2] == 0.9)[0],
                    100 * max(x for x in dev if x[2] == 0.9)[0]),
                "- with +rx: %+.1f%% to %+.1f%% (at rho 0.9: %+.1f%% to %+.1f%%)" % (
                    100 * min(devrx)[0], 100 * max(devrx)[0],
                    100 * min(x for x in devrx if x[2] == 0.9)[0],
                    100 * max(x for x in devrx if x[2] == 0.9)[0]), ""]
    except FileNotFoundError:
        pass

    # 4. timing outliers in the per-request split
    n = bad = 0
    worst = 0.0
    for wid in [w for w, _ in WORKLOAD_ORDER] + ["w5-cores"]:
        d, meta, spec, rows, segs, ctr = load_session(wid, session)
        for x in segs:
            if x["part"] != "mean" or x.get("variant") == "burst":
                continue
            n += 1
            e = fnum(x.get("tscerr_max")) or 0
            if e > 5:
                bad += 1
                worst = max(worst, e)
    out += ["## Timing outliers", "",
            "Segments rows (one per configuration, load, kind and repeat) of W2a, W2b, W3, W4, "
            "W6 and W5 cores2/4/6, session %s, in which at least one request's server "
            "timestamps disagree with the client's own latency by more than 5 us "
            "(tscerr_max): %d of %d, up to %.0f us." % (session, bad, n, worst), ""]

    # 5. in-run pick cost
    try:
        d, meta, spec, rows, segs, ctr = load_session("w2b-hol-class", cost_session)
    except FileNotFoundError:
        ctr = []
    if ctr:
        k = spec["server_kthreads"]
        out += ["## In-run pick cost (W2b, session %s, runtime_sched_stats on)" % cost_session,
                "", "cycles per call = pick_cycles / pick_calls (each call is timed by two "
                "clock reads, included); threads per pick = pick_scanned / picks; CPU share = "
                "pick_cycles / (tsc x %d kthreads)." % k, "",
                "| config | rho | cycles per call | threads per pick | CPU share |",
                "|---|---|---|---|---|"]
        key, key89, tpp, cpu = [], [], [], []
        for r in sorted(ctr, key=lambda r: (order([r["policy"]]), float(r["rho"]))):
            calls, cyc = int(r["pick_calls"]), int(r["pick_cycles"])
            picks = sum(int(r["pick_" + c]) for c in ("high", "normal", "low", "softirq"))
            rho = float(r["rho"])
            c = cyc / calls
            t = int(r["pick_scanned"]) / picks
            sh = cyc / (int(r["tsc"]) * k)
            out.append("| %s | %.2f | %.1f | %.2f | %.3f%% |" % (r["policy"], rho, c, t, 100 * sh))
            if r["policy"] != "fifo":
                key.append(c)
                cpu.append(sh)
                if rho >= 0.8:
                    key89.append(c)
            if rho >= 0.8:
                tpp.append(t)
        out += ["", "- key policies: %.0f to %.0f cycles per call at rho 0.8-0.9, %.0f to %.0f "
                "over all loads; at most %.2f%% of server CPU" % (
                    min(key89), max(key89), min(key), max(key), 100 * max(cpu)),
                "- threads per pick at rho 0.8-0.9: %.1f to %.1f" % (min(tpp), max(tpp)), ""]

    # 6. W5 burst
    out += ["## W5 burst (2 guaranteed + 2 burstable cores, a batch job)", "",
            "collapsed = the level failed, a request was never answered (p99 inf), or p99 > "
            "100 ms; healthy = not collapsed. cores = the server's cores in use, "
            "(program_cycles + sched_cycles) / tsc. batch = the batch job's work rate "
            "(units/s). Paired batch ratios: the policy's run against fifo's at the same load "
            "and repeat, where both are healthy.", ""]
    for sess in (session, rerun_session):
        try:
            d, meta, spec, rows, segs, ctr = load_session("w5-cores", sess, "burst")
        except FileNotFoundError:
            continue
        state = {}
        for r in rows:
            if r["group"] == "all" and r["rho"]:
                p = fnum(r["p99"])
                state[(r["policy"], int(r["repeat"]), float(r["rho"]))] = (
                    int(r.get("failed") or 0) or p is None or math.isinf(p) or p > 100000)
        cr = {(r["policy"], int(r["repeat"]), float(r["rho"])): r for r in ctr}
        configs = order(set(c for c, _, _ in state))
        reps = sorted(set(rp for _, rp, _ in state))
        hi = sorted(set(rho for _, _, rho in state if rho >= 0.6))
        cores_at = defaultdict(list)
        out += ["### Session %s" % sess, "",
                "| config | collapsed at rho %s | cores at rho %s (healthy runs, range) | "
                "batch rate vs fifo, paired (healthy pairs) |" % (
                    "-".join("%.1f" % x for x in (hi[0], hi[-1])), ", ".join("%.1f" % x for x in hi)),
                "|---|---|---|---|"]
        total = 0
        for c in configs:
            col = [(rp, rho) for rp in reps for rho in hi if state.get((c, rp, rho), True)]
            total += len(col)
            cores = []
            for rho in hi:
                xs = [(int(cr[(c, rp, rho)]["program_cycles"]) + int(cr[(c, rp, rho)]["sched_cycles"]))
                      / int(cr[(c, rp, rho)]["tsc"]) for rp in reps
                      if (c, rp, rho) in cr and not state.get((c, rp, rho), True)]
                cores_at[rho] += xs
                cores.append("%.2f-%.2f" % (min(xs), max(xs)) if xs else "-")
            rat = []
            for rp in reps:
                for rho in hi:
                    a, b = (c, rp, rho), ("fifo", rp, rho)
                    if (c != "fifo" and a in cr and b in cr and not state.get(a, True)
                            and not state.get(b, True) and fnum(cr[a].get("antagonist_rate"))
                            and fnum(cr[b].get("antagonist_rate"))):
                        rat.append(fnum(cr[a]["antagonist_rate"]) / fnum(cr[b]["antagonist_rate"]))
            out.append("| %s | %d/%d | %s | %s |" % (
                c, len(col), len(reps) * len(hi), ", ".join(cores),
                "%.3f to %.3f (%d)" % (min(rat), max(rat), len(rat)) if rat else "-"))
        out += ["", "Collapsed runs at rho >= 0.6: %d of %d. Healthy runs' cores, all "
                "policies: %s." % (total, len(configs) * len(reps) * len(hi), "; ".join(
                    "%.2f-%.2f at rho %.1f" % (min(v), max(v), rho)
                    for rho, v in sorted(cores_at.items()) if v)), ""]
        bad = [(c, rp, rho) for (c, rp, rho), v in sorted(state.items()) if v and rho >= 0.6]
        out += ["Collapsed runs:", "", "| config | repeat | rho | p99 (us) | cores | parks | batch |",
                "|---|---|---|---|---|---|---|"]
        p99s = {(r["policy"], int(r["repeat"]), float(r["rho"])): r["p99"]
                for r in rows if r["group"] == "all" and r["rho"]}
        for b in bad:
            x = cr.get(b)
            out.append("| %s | %d | %.1f | %s | %s | %s | %s |" % (
                b[0], b[1], b[2], p99s.get(b, "not run"),
                "%.2f" % ((int(x["program_cycles"]) + int(x["sched_cycles"])) / int(x["tsc"]))
                if x and x.get("tsc") else "-", x["parks"] if x and x.get("parks") else "-",
                "%.0f" % fnum(x["antagonist_rate"]) if x and fnum(x.get("antagonist_rate"))
                else "-"))
        out.append("")
        lo = [fnum(cr[k]["antagonist_rate"]) for k in cr if k[2] == min(r for _, _, r in cr)
              and fnum(cr[k].get("antagonist_rate"))]
        if lo:
            out += ["Batch rate at the lowest load (rho %.1f): %.0f to %.0f." % (
                min(r for _, _, r in cr), min(lo), max(lo)), ""]
    try:
        d, meta, spec, rows, segs, ctr = load_session("w5-cores", diag_session, "burst")
        cores = [(int(r["program_cycles"]) + int(r["sched_cycles"])) / int(r["tsc"]) for r in ctr]
        rate = [fnum(r["antagonist_rate"]) for r in ctr]
        pre = iok_preempts(d)
        failed = sum(1 for r in rows if r["group"] == "all" and (
            int(r.get("failed") or 0) or fnum(r["p99"]) is None or fnum(r["p99"]) > 100000))
        out += ["### Session %s (fifo, one level, a fresh server per run)" % diag_session, "",
                "- runs: %d, collapsed: %d" % (len(ctr), failed),
                "- cores: %.2f to %.2f; batch rate: %.0f to %.0f; IOKernel PREEMPT events per "
                "run: %d to %d" % (min(cores), max(cores), min(rate), max(rate), min(pre),
                                   max(pre)), ""]
    except FileNotFoundError:
        pass
    path = os.path.join(HERE, "results", "numbers-%s.md" % session)
    with open(path, "w") as f:
        f.write("\n".join(out) + "\n")
    print("\n".join(out))


def recheck(wid, session, ref="v2", bound=70.0):
    """RECHECK.md: each configuration X against old:X (the same configuration
    on the measured code) in one session. W2b/W3: the paired rule on
    SLO-load (compare, with its tie-break) and, for every pair, on the worst
    scored p99/SLO at the top load; W1: the knee, tie within one 10 k step.
    Then the session `ref`'s numbers, for description only.
    Writes results/<wid>/<session>/recheck.md."""
    d, meta, spec, rows, segs, ctr = load_session(wid, session)
    configs = order(set(r["policy"] for r in rows))
    pairs = [c for c in configs if not c.startswith("old:") and "old:" + c in configs]
    out = ["# %s, session %s: new code against old (RECHECK.md)" % (wid, session), "",
           "old = %s; new = %s. Ratios are new/old per repeat."
           % (", ".join(sorted(set((r.get("old_sha") or "")[:10] for r in meta["runs"]) - {""})),
              ", ".join(sorted(set(r["code_sha"][:10] for r in meta["runs"])))), ""]
    _, _, rspec, rrows, _, _ = load_session(wid, ref)
    if wid == "w1-overhead":
        def caps(rows_):
            ok = knee_levels(rows_, bound)
            grid = sorted(set(int(r["load_rps"]) for r in rows_))
            res = {}
            for c in set(r["policy"] for r in rows_):
                passing = [g for g in grid if ok.get((c, g)) and all(ok[(c, g)].values())]
                res[c] = max(passing) if passing else None
            return res
        cap, rcap = caps(rows), caps(rrows)
        out += ["Knee: highest offered load at which every repeat has zero drops and p99 <= "
                "%d us. Tie if new and old are within one 10 k step; different if two or more "
                "steps apart." % bound, "",
                "| config | new knee | old knee | new - old | verdict | %s knee (descriptive) |"
                % ref, "|---|---|---|---|---|---|"]
        for c in pairs:
            a, b = cap.get(c), cap.get("old:" + c)
            if a is None or b is None:
                v, diff = "n/a", "-"
            else:
                steps = abs(a - b) / 10000
                v = "tie" if steps <= 1 else "different (new %s)" % ("higher" if a > b else
                                                                     "lower")
                diff = "%+d k (%+.1f%%)" % ((a - b) / 1000, (a - b) / b * 100)
            f = lambda x: "%.2fM" % (x / 1e6) if x else "-"
            out.append("| %s | %s | %s | %s | %s | %s |" % (c, f(a), f(b), diff, v,
                                                             f(rcap.get(c))))
    else:
        m = config_metrics(spec, rows)
        rm = config_metrics(rspec, rrows)
        sload, top_ratio = m["sload"], m["top_ratio"]
        fmt_sl = lambda per: ", ".join("%s%.2f" % (cz, v) for v, cz in
                                       (per[k] for k in sorted(per))) if per else "-"
        fmt_tr = lambda per: ", ".join("%.2f" % per[k] for k in sorted(per)) if per else "-"
        name = {"better": "different (new better)", "worse": "different (new worse)",
                "higher": "different (new worse)", "lower": "different (new better)"}
        p99, mean = m["p99"], m["mean"]
        med = lambda dct: statistics.median(dct.values()) if dct else None
        # primary (amendment 1): every kind's p99 and mean at every level, paired
        out += ["## Primary: every kind's p99 and mean at every level", "",
                "Per-repeat ratios new/old; tie if all within +-5%, different if all beyond "
                "on the same side, otherwise inconclusive. Values are medians of repeats (us).",
                ""]
        tally = defaultdict(lambda: defaultdict(int))
        for c in pairs:
            o = "old:" + c
            out += ["### %s" % c, "",
                    "| rho | kind | p99 new | p99 old | p99 ratios | p99 | mean new | mean old "
                    "| mean ratios | mean |", "|---|---|---|---|---|---|---|---|---|---|"]
            for rho in m["grid"]:
                for n in m["kinds"]:
                    cells = []
                    for dd in (p99, mean):
                        a_, b_ = dd[(c, n, rho)], dd[(o, n, rho)]
                        v, rr = paired(a_, b_)
                        v = name.get(v, v)
                        tally[c][v] += 1
                        tally["all"][v] += 1
                        cells += ["%.1f" % med(a_) if a_ else "-", "%.1f" % med(b_) if b_ else "-",
                                  ", ".join("%.3f" % x for x in rr), v]
                    out.append("| %.2f | %s | %s |" % (rho, n, " | ".join(cells)))
            out.append("")
        out += ["Primary tally (cells): " + "; ".join(
            "%s: %s" % (c, ", ".join("%s %d" % (k, v) for k, v in sorted(tally[c].items())))
            for c in pairs + ["all"]), ""]
        # throughput per level
        sent, ans = defaultdict(list), defaultdict(list)
        for r in rows:
            if r["group"] == "all" and r["rho"] and fnum(r.get("sent_rps")):
                key = (r["policy"], float(r["rho"]))
                sent[key].append(fnum(r["sent_rps"]) / fnum(r["load_rps"]))
                if fnum(r.get("resp_rps")) is not None:
                    ans[key].append(fnum(r["resp_rps"]) / fnum(r["sent_rps"]))
        out += ["## Throughput per level", "",
                "sent/offered and answered/sent, medians of repeats, new / old.", "",
                "| config | " + " | ".join("%.2f" % g for g in m["grid"]) + " |",
                "|---|" + "---|" * len(m["grid"])]
        pct = lambda xs: "%.1f%%" % (100 * statistics.median(xs)) if xs else "-"
        for c in pairs:
            o = "old:" + c
            out.append("| %s | %s |" % (c, " | ".join(
                "%s / %s; %s / %s" % (pct(sent[(c, g)]), pct(sent[(o, g)]), pct(ans[(c, g)]),
                                      pct(ans[(o, g)])) for g in m["grid"])))
        out.append("")
        out += ["## Secondary: SLO-load (the study's rule, with its tie-break) and the worst "
                "scored p99/SLO at rho %.2f, paired, for every pair" % m["grid"][-1], "",
                "| config | SLO-load new | SLO-load old | SLO-load rule | p99/SLO at top new | "
                "p99/SLO at top old | secondary |", "|---|---|---|---|---|---|---|"]
        for c in pairs:
            o = "old:" + c
            v, basis, rr = compare(c, o, sload, top_ratio)
            v2_, rr2 = paired(top_ratio.get(c, {}), top_ratio.get(o, {}))
            out.append("| %s | %s | %s | %s on %s (%s) | %s | %s | %s (%s) |" % (
                c, fmt_sl(sload.get(c)), fmt_sl(sload.get(o)), name.get(v, v), basis,
                ", ".join("%.3f" % x for x in rr), fmt_tr(top_ratio.get(c)),
                fmt_tr(top_ratio.get(o)), name.get(v2_, v2_),
                ", ".join("%.3f" % x for x in rr2)))
        out.append("")
        out += ["## Descriptive: medians against session %s (another node, hp070; not part "
                "of the test)" % ref, "",
                "| config | SLO-load %s | new | old | p99/SLO at top %s | new | old |" % (ref, ref),
                "|---|---|---|---|---|---|---|"]
        def msl(per):
            if not per:
                return "-"
            cens = set(cz for _, cz in per.values())
            return "%s%.2f" % (">=" if cens == {">="} else "",
                               statistics.median(v for v, _ in per.values()))
        mtr = lambda per: "%.2f" % statistics.median(per.values()) if per else "-"
        for c in pairs:
            out.append("| %s | %s | %s | %s | %s | %s | %s |" % (
                c, msl(rm["sload"].get(c)), msl(sload.get(c)), msl(sload.get("old:" + c)),
                mtr(rm["top_ratio"].get(c)), mtr(top_ratio.get(c)),
                mtr(top_ratio.get("old:" + c))))
    out.append("")
    open(os.path.join(d, "recheck.md"), "w").write("\n".join(out))
    print("\n".join(out))


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("args", nargs="+")
    ap.add_argument("--variant")
    ap.add_argument("--knee", action="store_true")
    ap.add_argument("--recheck", action="store_true")
    ap.add_argument("--brackets", action="store_true")
    ap.add_argument("--scorecard", action="store_true")
    ap.add_argument("--split", help="kind for the time-split figure")
    ap.add_argument("--numbers", action="store_true")
    ap.add_argument("--cost-session", default="v2cost")
    ap.add_argument("--rerun-session", default="v2b")
    ap.add_argument("--diag-session", default="diag")
    a = ap.parse_args()
    if a.numbers:
        numbers(a.args[0], a.cost_session, a.rerun_session, a.diag_session)
        return
    if a.recheck:
        recheck(*a.args)
        return
    if a.knee:
        knee(*a.args)
        return
    if a.brackets:
        print(json.dumps(knee_brackets(*a.args)))
        return
    if a.scorecard:
        scorecard(a.args[0])
        print("\n".join(aa_noise(a.args[0])))
        return
    if a.split:
        timesplit(a.args[0], a.args[1], a.split, a.variant)
        return
    res = analyze_workload(a.args[0], a.args[1], a.variant)
    d = os.path.join(HERE, "results", a.args[0], a.args[1])
    print(open(os.path.join(d, "tables%s.md" % ("-" + a.variant if a.variant else ""))).read())


if __name__ == "__main__":
    main()
