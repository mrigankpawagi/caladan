#!/usr/bin/env python3
"""Every figure in the paper, and every number its text quotes, from the data.

  ./figures.py [--session main] [--data DIR] [--out DIR]

Reads the per-run files of study/data/<session>/ (summary.csv, segments.csv,
counters.csv, cells.csv, meta.json; written by run.py from the raw client and
server output kept in raw/) through analyze.py's loaders, and writes:

  OUT/figs/slo-load.pdf     Fig. 2  SLO-load of each policy on each workload
  OUT/figs/tiers.pdf        Fig. 3  Tiers: p99 per request type, and the options
  OUT/figs/conflict.pdf     Fig. 4  Conflict: p99 per request type
  OUT/figs/cores.pdf        Fig. 5  SLO-load against server cores
  OUT/figs/cost.pdf         Fig. 6  knee throughput against fifo, per core count
  OUT/numbers.tex           \\N{key}: every number the text quotes

OUT defaults to this directory. The paper renames the workloads (class ->
Tiers, deadlines -> Urgency, duration -> Bimodal, duration-mislabeled ->
Mislabeled, mixed -> Conflict). The +rx configurations are measured and feed
analyze.py's noise estimates, but no figure or number here shows them.
Deterministic: the same data gives byte-identical files.
"""

import argparse
import math
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STUDY = os.path.dirname(HERE)
sys.path.insert(0, STUDY)
import analyze as A  # noqa: E402
from lib import spec as S  # noqa: E402

plt = A.plt
np = A.np

NAME = {"class": "Tiers", "deadlines": "Urgency", "duration": "Bimodal",
        "duration-mislabeled": "Mislabeled", "mixed": "Conflict"}
ORDER = ["class", "deadlines", "duration", "duration-mislabeled", "mixed"]
POLICIES = ["fifo", "prio", "prio_edf", "hinted", "edf"]
PLABEL = {"fifo": "fifo", "prio": "prio", "prio_edf": "prio-edf", "hinted": "hinted",
          "edf": "edf", "stock": "stock", "hinted+cap": "hinted+cap",
          "hinted+promote": "hinted+promote"}
COL = dict(A.COLORS)
COL.update({"hinted+cap": "#2a78d6", "hinted+promote": "#eb6834"})
COL["prio"] = "#5aa0e6"
COL["edf"] = "#eb6834"
COL["hinted+promote"] = "#d4a017"
MARK = dict(A.MARKERS)
MARK.update({"hinted+cap": "v", "hinted+promote": "X"})
CLS = {"high": "HIGH", "normal": "NORMAL", "low": "LOW"}
COLW, FULLW = 3.33, 7.0
SLO_COLOR = "#b03a2e"

plt.rcParams.update({
    "font.size": 7, "axes.titlesize": 7, "axes.labelsize": 7, "legend.fontsize": 6.5,
    "xtick.labelsize": 6.5, "ytick.labelsize": 6.5, "pdf.fonttype": 42, "ps.fonttype": 42,
    "axes.linewidth": 0.6, "lines.linewidth": 1.2, "savefig.dpi": 300,
})

NUM = {}


def put(key, value, f="%.2f"):
    """Record a number for the text; None is an error at LaTeX time, not here."""
    if value is None or (isinstance(value, float) and math.isnan(value)):
        NUM[key] = None
    elif isinstance(value, str):
        NUM[key] = value
    else:
        NUM[key] = f % value


def save(fig, out, name):
    os.makedirs(out, exist_ok=True)
    fig.savefig(os.path.join(out, name + ".pdf"), bbox_inches="tight", pad_inches=0.02,
                metadata={"CreationDate": None, "ModDate": None, "Producer": None,
                          "Creator": None})
    plt.close(fig)


def style(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(length=2, width=0.5)
    ax.grid(axis="y", color="#e5e3dc", linewidth=0.5)
    ax.set_axisbelow(True)


def near(d, rho):
    for k in d:
        if abs(k - rho) < 1e-6:
            return d[k]
    return None


def slo(wd, variant="base"):
    """{config: (median, [repeat values])}."""
    out = {}
    for c, per in A.slo_loads(wd, variant).items():
        v = sorted(A.values(per).values())
        if v:
            out[c] = (statistics.median(v), v)
    return out


def at(wd, config, kind, rho, field="p99", variant="base"):
    """Median over repeats of a kind's field at load rho (sweep levels)."""
    reps = A.kind_metric(wd, variant, config, kind, rho, field, ("sweep",))
    if not reps:
        rhos = wd.by_rho(variant, config, ("sweep",))
        for k in rhos:
            if abs(k - rho) < 1e-6:
                reps = A.kind_metric(wd, variant, config, kind, k, field, ("sweep",))
    vals = [v for v in reps.values() if v is not None and not math.isinf(v)]
    return statistics.median(vals) if vals else None


def log_ticks(ax, lo, hi):
    ticks = [t for t in [5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000] if lo <= t <= hi]
    ax.set_yscale("log")
    ax.set_ylim(lo, hi)
    ax.set_yticks(ticks)
    ax.set_yticklabels([str(t) for t in ticks])
    ax.minorticks_off()


def lines(ax, wd, kind, configs, field="p99", variant="base", xmax=0.95):
    for c in configs:
        xs, ys, lo, hi = A.series(wd, variant, c, kind, field, ("sweep",))
        pts = [(x, y, a, b) for x, y, a, b in zip(xs, ys, lo, hi) if x <= xmax + 1e-9]
        if not pts:
            continue
        xs, ys, lo, hi = (list(t) for t in zip(*pts))
        ls = {"hinted+cap": "-.", "hinted+promote": ":"}.get(c, "-")
        ax.plot(xs, ys, color=COL[c], linestyle=ls, marker=MARK.get(c, "o"), markersize=2.4,
                linewidth=1.1, label=PLABEL[c])
        ax.fill_between(xs, lo, hi, color=COL[c], alpha=0.15, linewidth=0)


def kind_label(sp, k, cal, show_slo=True):
    cls = S.hint_fields(k)[0]
    s = S.slo_us(sp, k, cal)
    lab = "%s (%s, %s µs)" % (k["name"], CLS.get(cls, cls), A.fmt(S.handler_us(sp, cal, k)))
    if show_slo and s:
        lab += ", SLO %s µs" % A.fmt(s)
    return lab


# ---- Fig. 2: SLO-load ------------------------------------------------------

def fig_slo_load(wds, out):
    groups = [w for w in ORDER if w in wds]
    vals = {w: slo(wds[w]) for w in groups}
    for w in groups:
        for c, (m, _) in vals[w].items():
            if "+rx" not in c:
                put("slo.%s.%s" % (w, c), m)
        f, h = vals[w].get("fifo"), vals[w].get("hinted")
        if f and h:
            put("gain.%s" % w, 100 * (h[0] / f[0] - 1), "%.0f")
    fig, ax = plt.subplots(figsize=(FULLW, 1.9))
    style(ax)
    n = len(POLICIES)
    width = 0.82
    w1 = width / n
    for i, p in enumerate(POLICIES):
        for j, g in enumerate(groups):
            v = vals[g].get(p)
            if v is None:
                continue
            x = j - width / 2 + w1 * (i + 0.5)
            ax.bar(x, v[0], w1 * 0.9, color=COL[p], label=PLABEL[p] if j == 0 else None,
                   edgecolor="white", linewidth=0.4)
            ax.scatter([x] * len(v[1]), v[1], s=2.5, color="#1f1e1b", zorder=3, linewidth=0)
            ax.text(x, v[0] + 0.02, "%.2f" % v[0], ha="center", va="bottom", fontsize=5,
                    rotation=90, color="#3b3a36")
    ax.set_xticks(range(len(groups)))
    ax.set_xticklabels([NAME[g] for g in groups])
    ax.set_ylim(0, 1.12)
    ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_ylabel("SLO-load")
    ax.legend(loc="upper left", bbox_to_anchor=(1.0, 1.0), frameon=False, handlelength=1.2)
    save(fig, out, "slo-load")


# ---- Fig. 3: Tiers p99 and the options --------------------------------------

def fig_tiers(wd, out):
    sp = wd.spec("base")
    ks = sp["kinds"]
    cs = ["fifo", "hinted", "hinted+cap", "hinted+promote"]
    for c in cs + ["prio", "prio_edf", "edf"]:
        for k in ks:
            for rho in (0.8, 0.85, 0.9):
                put("p99.class.%s.%s.%s" % (c, k["name"], rho), at(wd, c, k["name"], rho), "%.0f")
        for rho in (0.85, 0.9):
            put("max.class.%s.batch.%s" % (c, rho), at(wd, c, "batch", rho, "max"), "%.0f")
    for k in ks:
        put("slo.us.class.%s" % k["name"], S.slo_us(sp, k, wd.cal), "%.0f")
    m_f, m_h = NUM.get("max.class.fifo.batch.0.9"), NUM.get("max.class.hinted.batch.0.9")
    if m_f and m_h:
        put("maxratio.class", float(m_h) / float(m_f), "%.1f")
    fig, axes = plt.subplots(1, 4, figsize=(FULLW, 1.75))
    panels = [(k["name"], "p99", kind_label(sp, k, wd.cal), S.slo_us(sp, k, wd.cal))
              for k in ks]
    panels.append(("batch", "max", "batch: maximum latency", None))
    for ax, (kind, field, title, s) in zip(axes, panels):
        style(ax)
        lines(ax, wd, kind, cs, field, xmax=0.95)
        if s:
            ax.axhline(s, color=SLO_COLOR, linestyle=(0, (4, 3)), linewidth=0.8)
        log_ticks(ax, 100 if field == "max" else 10, 5000 if field == "max" else 2000)
        ax.set_xlim(0.48, 0.97)
        ax.set_title(title, loc="left", fontsize=6.5)
        ax.set_xlabel("load ρ")
    axes[0].set_ylabel("latency (µs)")
    h, lab = axes[0].get_legend_handles_labels()
    fig.legend(h, lab, loc="upper center", ncol=4, frameon=False, bbox_to_anchor=(0.5, 0.02))
    fig.tight_layout(w_pad=0.6)
    save(fig, out, "tiers")


# ---- Fig. 4: Conflict -------------------------------------------------------

def fig_conflict(wd, out):
    sp = wd.spec("base")
    ks = sp["kinds"]
    cs = ["fifo", "hinted", "edf"]
    for c in cs + ["prio", "prio_edf"]:
        for k in ks:
            for rho in (0.8, 0.85, 0.9):
                put("p99.mixed.%s.%s.%s" % (c, k["name"], rho), at(wd, c, k["name"], rho), "%.0f")
    for k in ks:
        put("slo.us.mixed.%s" % k["name"], S.slo_us(sp, k, wd.cal), "%.0f")
    fig, axes = plt.subplots(1, len(ks), figsize=(FULLW, 1.75))
    for ax, k in zip(axes, ks):
        style(ax)
        lines(ax, wd, k["name"], cs, xmax=0.95)
        s = S.slo_us(sp, k, wd.cal)
        if s:
            ax.axhline(s, color=SLO_COLOR, linestyle=(0, (4, 3)), linewidth=0.8)
        log_ticks(ax, 10, 5000)
        ax.set_xlim(0.48, 0.97)
        ax.set_title(kind_label(sp, k, wd.cal), loc="left", fontsize=6.5)
        ax.set_xlabel("load ρ")
    axes[0].set_ylabel("p99 latency (µs)")
    h, lab = axes[0].get_legend_handles_labels()
    fig.legend(h, lab, loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(0.5, 0.02))
    fig.tight_layout(w_pad=0.6)
    save(fig, out, "conflict")


# ---- Fig. 5: cores ----------------------------------------------------------

def fig_cores(wds, out):
    ws = [w for w in ["class", "mixed"] if w in wds]
    cs = ["fifo", "prio", "hinted", "edf"]
    fig, axes = plt.subplots(1, len(ws), figsize=(COLW, 1.6), sharey=True, squeeze=False)
    for ax, w in zip(axes[0], ws):
        style(ax)
        per = {n: slo(wds[w], v) for n, v in A.CORES_VARIANTS.items()
               if v in wds[w].variants}
        for n in sorted(per):
            for c in cs + ["prio_edf"]:
                if c in per[n]:
                    put("slo.%s.cores%d.%s" % (w, n, c), per[n][c][0])
            if "fifo" in per[n] and "hinted" in per[n]:
                put("ratio.%s.cores%d" % (w, n), per[n]["hinted"][0] / per[n]["fifo"][0], "%.2f")
        for c in cs:
            xs = [n for n in sorted(per) if c in per[n]]
            ax.plot(xs, [per[n][c][0] for n in xs], color=COL[c], marker=MARK[c], markersize=3,
                    linewidth=1.1, label=PLABEL[c])
        ax.set_xticks(sorted(per))
        ax.set_xlabel("server cores")
        ax.set_ylim(0, 1.0)
        ax.set_title(NAME[w], loc="left")
    axes[0][0].set_ylabel("SLO-load")
    h, lab = axes[0][0].get_legend_handles_labels()
    fig.legend(h, lab, loc="upper center", ncol=4, frameon=False, bbox_to_anchor=(0.5, 0.02))
    fig.tight_layout(w_pad=0.5)
    save(fig, out, "cores")
    if "class" in wds:
        wd = wds["class"]
        for n, v in A.CORES_VARIANTS.items():
            if v not in wd.variants:
                continue
            for c in ("fifo", "hinted"):
                for cl, (th, _pk) in A.stolen_by_class(wd, v, c, 0.9).items():
                    put("stolen.cores%d.%s.%s" % (n, c, cl), th, "%.0f")
        if "skew" in wd.variants:
            for c, (m, _) in slo(wd, "skew").items():
                if "+rx" not in c:
                    put("slo.class.skew.%s" % c, m)


# ---- Fig. 6: cost -----------------------------------------------------------

def fig_cost(wd, out):
    kn = A.knees_all(wd)
    cores_v = {}
    for v, r in kn.items():
        if v in ("base", "cores4", "cores6", "cores8"):
            cores_v[r["cores"]] = r
    cs = ["stock", "prio", "hinted", "hinted+cap", "hinted+promote"]
    fig, ax = plt.subplots(figsize=(COLW, 1.9))
    style(ax)
    ax.axhline(0, color=COL["fifo"], linewidth=0.8)
    offs = {c: (i - (len(cs) - 1) / 2) * 0.22 for i, c in enumerate(cs)}
    for n, r in sorted(cores_v.items()):
        f = r["knees"].get("fifo")
        if not f or not f["logistic"]:
            continue
        fp = f["logistic"]
        put("knee.cores%d.fifo" % n, f["knee"] / n / 1000.0 if f["knee"] else None, "%.0f")
        if f["ci"]:
            lo, hi = (100 * (x / fp - 1) for x in f["ci"])
            ax.add_patch(plt.Rectangle((n - 0.7, lo), 1.4, hi - lo, color=COL["fifo"],
                                       alpha=0.18, linewidth=0))
        for c in cs:
            k = r["knees"].get(c)
            if not k or not k["logistic"]:
                continue
            ci = k["ci"]
            ok = (not k["censor"] and ci and all(math.isfinite(x) for x in ci)
                  and (ci[1] - ci[0]) < 0.2 * fp)
            if ok:
                d = 100 * (k["logistic"] / fp - 1)
            else:
                # knee at the edge of the tested range, or no usable interval:
                # the step-search knee against fifo's step knee
                d = 100 * (k["knee"] / f["knee"] - 1)
            put("cost.cores%d.%s" % (n, c), d, "%.1f")
            put("knee.cores%d.%s" % (n, c), k["knee"] / n / 1000.0 if k["knee"] else None, "%.0f")
            put("censor.cores%d.%s" % (n, c), k["censor"] or "", "%s")
            x = n + offs[c]
            if ok:
                ax.errorbar([x], [d], yerr=[[d - 100 * (ci[0] / fp - 1)],
                                            [100 * (ci[1] / fp - 1) - d]],
                            fmt="none", ecolor=COL[c], elinewidth=0.7, capsize=1.2)
            hollow = not ok
            ax.plot([x], [d], marker=MARK.get(c, "o"), markersize=3.6, linestyle="none",
                    color=COL[c], markerfacecolor="white" if hollow else COL[c],
                    markeredgewidth=0.8, label=PLABEL[c] if n == min(cores_v) else None)
    ax.set_xticks(sorted(cores_v))
    ax.set_xlabel("server cores")
    ax.set_ylabel("knee vs. fifo (%)")
    ax.set_ylim(-9, 9)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.28), ncol=3, frameon=False,
              handlelength=1.0, columnspacing=0.8)
    save(fig, out, "cost")
    if "3class" in kn:
        k = kn["3class"]["knees"].get("hinted")
        b = cores_v.get(2, {}).get("knees", {}).get("hinted")
        if k and b and k["knee"] and b["knee"]:
            put("knee.3class.hinted", k["knee"] / 2000.0, "%.0f")
            put("cost.3class", 100 * (k["knee"] / b["knee"] - 1), "%.1f")
    for n, r in sorted(cores_v.items()):
        if r.get("aa_spread") is not None and r["knees"].get("fifo", {}).get("knee"):
            put("aa.cores%d" % n, 100 * r["aa_spread"] / r["knees"]["fifo"]["knee"], "%.1f")


def cycles(wd):
    """Mean cycles per scheduling decision (decisions with >= 2 runnable
    threads; sched_stats on) at rho 0.9, median over repeats."""
    for c in ["fifo", "prio", "prio_edf", "hinted", "hinted+cap", "hinted+promote"]:
        cyc = A.counter_at(wd, "base", c, 0.9, ("sweep",), "pick_cycles")
        calls = A.counter_at(wd, "base", c, 0.9, ("sweep",), "pick_calls")
        vals = [cyc[r] / calls[r] for r in cyc if calls.get(r)]
        put("cyc.%s" % c, statistics.median(vals) if vals else None, "%.0f")
    if NUM.get("cyc.fifo") and NUM.get("cyc.hinted"):
        d = float(NUM["cyc.hinted"]) - float(NUM["cyc.fifo"])
        put("cyc.extra", d, "%.0f")
        cpu = A.counter_at(wd, "base", "hinted", 0.9, ("sweep",), "cycles_per_us")
        put("cyc.extra.ns", d / statistics.median(cpu.values()) * 1000 if cpu else None, "%.0f")


def pickbench(session):
    """Median cycles per decision at queue depth 32, warm cache: the range
    over the microbenchmark's cases (1-3 classes, key patterns)."""
    rows = []
    for path in A.find_pickbench_csvs(session):
        rows += A.load_pickbench(path)
    per = {}
    for r in rows:
        if r["depth"] == 32 and r.get("case") == "warm" and r["median_cycles"] is not None:
            per.setdefault(r["config"], []).append(r["median_cycles"])
    for c, v in per.items():
        put("pb.%s.lo" % c, min(v), "%.0f")
        put("pb.%s.hi" % c, max(v), "%.0f")


def other_numbers(wds):
    if "class" in wds:
        wd = wds["class"]
        sh = A.class_shares(wd, "base", "hinted", 0.9, ("sweep",))
        for cl, (_served, cpu) in sh.items():
            put("cpushare.%s" % cl, 100 * cpu if cpu is not None else None, "%.1f")
        if "overload" in wd.variants:
            for c in ("fifo", "hinted"):
                for rho in sorted(wd.by_rho("overload", c, ("overload",))):
                    s = A.class_shares(wd, "overload", c, rho, ("overload",))
                    for cl, (served, _cpu) in s.items():
                        put("ovl.%s.%s.%.1f" % (c, cl, rho),
                            100 * served if served is not None else None, "%.0f")
    for w in ("duration", "duration-mislabeled", "deadlines"):
        if w not in wds:
            continue
        wd = wds[w]
        sp = wd.spec("base")
        for k in sp["kinds"]:
            put("slo.us.%s.%s" % (w, k["name"]), S.slo_us(sp, k, wd.cal), "%.0f")
            for c in ("fifo", "prio_edf", "hinted", "edf"):
                for rho in (0.8, 0.9):
                    put("p99.%s.%s.%s.%s" % (w, c, k["name"], rho),
                        at(wd, c, k["name"], rho), "%.0f")


def write_numbers(path):
    missing = sorted(k for k, v in NUM.items() if v is None)
    lines = ["% Generated by figures.py from the data; do not edit.",
             "\\makeatletter"]
    for k in sorted(NUM):
        if NUM[k] is None:
            continue
        lines.append("\\@namedef{num@%s}{%s}" % (k, NUM[k]))
    lines += ["\\makeatother",
              "\\newcommand{\\N}[1]{\\ifcsname num@#1\\endcsname\\csname num@#1\\endcsname"
              "\\else\\errmessage{figures.py did not produce the number #1}\\fi}"]
    with open(path, "w") as f:
        f.write("\n".join(lines) + "\n")
    return missing


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--session", default="main")
    ap.add_argument("--data")
    ap.add_argument("--out", default=HERE)
    a = ap.parse_args(argv)
    if a.data:
        A.DATA = a.data
    figs = os.path.join(a.out, "figs")
    wds = A.load_all(a.session, ["class", "deadlines", "duration", "duration-mislabeled",
                                 "mixed", "overhead"])
    fig_slo_load(wds, figs)
    if "class" in wds:
        fig_tiers(wds["class"], figs)
        cycles(wds["class"])
    if "mixed" in wds:
        fig_conflict(wds["mixed"], figs)
    fig_cores(wds, figs)
    if "overhead" in wds:
        fig_cost(wds["overhead"], figs)
    other_numbers(wds)
    pickbench(a.session)
    missing = write_numbers(os.path.join(a.out, "numbers.tex"))
    for w in wds.values():
        for x in getattr(w, "warnings", []):
            print("warning:", x)
    if missing:
        print("not available:", ", ".join(missing))
    print("figures.py: %d figures in %s, %d numbers" % (
        len([f for f in os.listdir(figs) if f.endswith(".pdf")]), figs, len(NUM)))


if __name__ == "__main__":
    main()
