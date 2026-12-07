#!/usr/bin/env python3
"""The figures REPORT.md shows, from the data directory alone.

  ./report_figures.py <session> [--data DIR] [--out DIR]

Writes OUT/report/*.png (OUT default: results/<session>). make_figures.sh runs
it after analyze.py. Each figure shows few configurations, so it can be read
at a glance; analyze.py's figures in OUT/plots/ show every configuration.

  slo-load.png          SLO-load of the five policies on each workload
  p99-<workload>.png    each request type's p99 against load, five policies
  options-slo-load.png  SLO-load: each policy plain, +cap, +promote
  options-class.png     class: p99 per request type and batch's max, hinted
                        plain / +cap / +promote (fifo for reference)
  rx-slo-load.png       SLO-load: each policy plain and +rx
  rx-deadlines.png      deadlines: tight's p99 against load, with and without +rx
  cores.png             SLO-load against server cores (class, mixed)
  overload.png          served fraction per priority level past saturation
  overhead.png          highest sustained rate per core against cores
Deterministic, like analyze.py.
"""

import argparse
import math
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import analyze as A  # noqa: E402
from lib import spec as S  # noqa: E402

plt = A.plt
np = A.np

POLICIES = ["fifo", "prio", "prio_edf", "hinted", "edf"]
LABEL = {
    "fifo": "fifo: arrival order (stock Caladan)",
    "prio": "prio: priority",
    "prio_edf": "prio_edf: priority, then deadline",
    "hinted": "hinted: priority, then deadline, then duration",
    "edf": "edf: deadline only",
    "stock": "stock: hints compiled out",
}
BASE = ["class", "mixed", "deadlines", "duration", "duration-mislabeled"]
CLASS_NAME = {"high": "HIGH", "normal": "NORMAL", "low": "LOW"}


def color(c):
    return A.COLORS.get(S.parse_config(c)[0], "#3b3a36")


def save(fig, out, name):
    os.makedirs(out, exist_ok=True)
    fig.savefig(os.path.join(out, name + ".png"), dpi=A.DPI, facecolor="white",
                metadata={"Software": None}, bbox_inches="tight")
    plt.close(fig)


def slo(wd, variant):
    """{config: (median, low, high)} of SLO-load over repeats."""
    out = {}
    for c, per in A.slo_loads(wd, variant).items():
        v = sorted(A.values(per).values())
        if v:
            out[c] = (statistics.median(v), v[0], v[-1])
    return out


def bars(ax, groups, series, get, colors, labels, hatches=None, width=0.8):
    """Grouped bars: one group per x label, one bar per series; error bar = range."""
    n = len(series)
    w = width / n
    for i, s in enumerate(series):
        xs, ys, lo, hi = [], [], [], []
        for j, g in enumerate(groups):
            v = get(g, s)
            if v is None:
                continue
            xs.append(j - width / 2 + w * (i + 0.5))
            ys.append(v[0])
            lo.append(v[0] - v[1])
            hi.append(v[2] - v[0])
        ax.bar(xs, ys, w * 0.92, color=colors[i], label=labels[i],
               hatch=(hatches[i] if hatches else None), edgecolor="white", linewidth=0.5)
        ax.errorbar(xs, ys, yerr=[lo, hi], fmt="none", ecolor="#3b3a36", elinewidth=0.7,
                    capsize=1.5)
        for x, y in zip(xs, ys):
            ax.text(x, y + 0.012, "%.2f" % y, ha="center", va="bottom", fontsize=5.5,
                    color="#3b3a36", rotation=90)
    ax.set_xticks(range(len(groups)))


def kind_title(sp, k, cal):
    cls = S.hint_fields(k)[0]
    s = S.slo_us(sp, k, cal)
    return "%s (%s): SLO %s us" % (k["name"], CLASS_NAME.get(cls, cls.upper() or "-"),
                                  A.fmt(s))


def p99_lines(ax, wd, variant, kind, configs, styles=None, field="p99"):
    for c in configs:
        xs, ys, lo, hi = A.series(wd, variant, c, kind, field, ("sweep",))
        if not xs:
            continue
        ls = (styles or {}).get(c, "-")
        ax.plot(xs, ys, color=color(c), linestyle=ls, marker=A.MARKERS.get(S.parse_config(c)[0]),
                markersize=3, linewidth=1.4, label=c)
        ax.fill_between(xs, lo, hi, color=color(c), alpha=0.12, linewidth=0)


# ---- figures ---------------------------------------------------------------

def fig_slo_load(wds, out):
    groups = [w for w in BASE if w in wds]
    vals = {w: slo(wds[w], "base") for w in groups}
    fig, ax = plt.subplots(figsize=(9.5, 3.4))
    A.axes_style(ax)
    bars(ax, groups, POLICIES, lambda g, s: vals[g].get(s),
         [A.COLORS[p] for p in POLICIES], [LABEL[p] for p in POLICIES])
    ax.set_xticklabels(groups)
    ax.set_ylim(0.4, 1.05)
    ax.set_ylabel("SLO-load (highest load meeting every SLO)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=3, frameon=False)
    ax.set_title("Each policy on each workload (4 server cores; bar: median of 3 repeats, "
                 "line: range)", loc="left")
    save(fig, out, "slo-load")


def fig_p99(wd, out):
    sp = wd.spec("base")
    ks = sp["kinds"]
    fig, axes = plt.subplots(1, len(ks), figsize=(3.1 * len(ks), 2.9), squeeze=False)
    for ax, k in zip(axes[0], ks):
        A.axes_style(ax)
        p99_lines(ax, wd, "base", k["name"], POLICIES)
        s = S.slo_us(sp, k, wd.cal)
        if s:
            ax.axhline(s, color="#b03a2e", linestyle=(0, (4, 3)), linewidth=0.9)
        ax.set_yscale("log")
        ax.set_xlim(0.48, 1.0)
        ax.set_title(kind_title(sp, k, wd.cal), loc="left")
        ax.set_xlabel("load (rho)")
    axes[0][0].set_ylabel("p99 latency (us), log scale")
    h, lab = axes[0][0].get_legend_handles_labels()
    fig.legend(h, [LABEL[x] for x in lab], loc="upper center", ncol=3, frameon=False,
               bbox_to_anchor=(0.5, -0.02))
    fig.suptitle("%s: p99 per request type against load (dashed: SLO; band: range of repeats)"
                 % wd.workload, x=0.01, ha="left", y=1.02)
    save(fig, out, "p99-" + wd.workload)


def fig_options_slo(wds, out):
    groups = [w for w in ["class", "mixed", "deadlines", "duration"] if w in wds]
    pols = ["prio", "prio_edf", "hinted", "edf"]
    fig, axes = plt.subplots(1, len(groups), figsize=(3.0 * len(groups), 3.0), squeeze=False,
                             sharey=True)
    variants = [("", "plain"), ("+cap", "+cap"), ("+promote", "+promote")]
    for ax, w in zip(axes[0], groups):
        A.axes_style(ax)
        v = slo(wds[w], "base")
        bars(ax, pols, [x[0] for x in variants], lambda g, s: v.get(g + s),
             ["#8a8780", "#2a78d6", "#eb6834"], [x[1] for x in variants])
        ax.set_xticklabels(pols)
        ax.set_ylim(0.4, 1.05)
        ax.set_title(w, loc="left")
    axes[0][0].set_ylabel("SLO-load")
    h, lab = axes[0][0].get_legend_handles_labels()
    fig.legend(h, lab, loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(0.5, -0.02))
    fig.suptitle("Anti-starvation options: SLO-load (missing bar: combination not defined "
                 "or not run on that workload)", x=0.01, ha="left", y=1.02)
    save(fig, out, "options-slo-load")


def fig_options_class(wd, out):
    sp = wd.spec("base")
    cs = ["fifo", "hinted", "hinted+cap", "hinted+promote"]
    styles = {"fifo": "-", "hinted": "-", "hinted+cap": "-.", "hinted+promote": ":"}
    cols = {"fifo": "#8a8780", "hinted": "#6250d6", "hinted+cap": "#2a78d6",
            "hinted+promote": "#eb6834"}
    ks = sp["kinds"]
    fig, axes = plt.subplots(1, len(ks) + 1, figsize=(3.0 * (len(ks) + 1), 2.9), squeeze=False)
    panels = [(k["name"], "p99", kind_title(sp, k, wd.cal), S.slo_us(sp, k, wd.cal)) for k in ks]
    panels.append(("batch", "max", "batch (LOW): maximum latency", None))
    for ax, (kind, field, title, s) in zip(axes[0], panels):
        A.axes_style(ax)
        for c in cs:
            xs, ys, lo, hi = A.series(wd, "base", c, kind, field, ("sweep",))
            if xs:
                ax.plot(xs, ys, color=cols[c], linestyle=styles[c], marker="o", markersize=2.5,
                        linewidth=1.4, label=c)
                ax.fill_between(xs, lo, hi, color=cols[c], alpha=0.12, linewidth=0)
        if s:
            ax.axhline(s, color="#b03a2e", linestyle=(0, (4, 3)), linewidth=0.9)
        ax.set_yscale("log")
        ax.set_xlim(0.48, 0.97)
        ax.set_title(title, loc="left")
        ax.set_xlabel("load (rho)")
    axes[0][0].set_ylabel("latency (us), log scale")
    h, lab = axes[0][0].get_legend_handles_labels()
    fig.legend(h, lab, loc="upper center", ncol=4, frameon=False, bbox_to_anchor=(0.5, -0.02))
    fig.suptitle("class: what +cap and +promote change (dashed: SLO)", x=0.01, ha="left", y=1.02)
    save(fig, out, "options-class")


def fig_rx_slo(wds, out):
    groups = [w for w in BASE if w in wds]
    fig, axes = plt.subplots(1, len(groups), figsize=(2.7 * len(groups), 3.0), squeeze=False,
                             sharey=True)
    for ax, w in zip(axes[0], groups):
        A.axes_style(ax)
        v = slo(wds[w], "base")
        bars(ax, POLICIES, ["", "+rx"], lambda g, s: v.get(g + s),
             ["#8a8780", "#1baf7a"], ["plain", "+rx"])
        ax.set_xticklabels(POLICIES, rotation=30, ha="right")
        ax.set_ylim(0.4, 1.05)
        ax.set_title(w, loc="left")
    axes[0][0].set_ylabel("SLO-load")
    h, lab = axes[0][0].get_legend_handles_labels()
    fig.legend(h, lab, loc="upper center", ncol=2, frameon=False, bbox_to_anchor=(0.5, -0.06))
    fig.suptitle("+rx: SLO-load of each policy with and without it", x=0.01, ha="left", y=1.02)
    save(fig, out, "rx-slo-load")


def fig_rx_deadlines(wd, out):
    sp = wd.spec("base")
    cs = ["fifo", "fifo+rx", "hinted", "hinted+rx"]
    styles = {c: ("--" if c.endswith("+rx") else "-") for c in cs}
    ks = sp["kinds"]
    fig, axes = plt.subplots(1, len(ks), figsize=(3.4 * len(ks), 2.9), squeeze=False)
    for ax, k in zip(axes[0], ks):
        A.axes_style(ax)
        p99_lines(ax, wd, "base", k["name"], cs, styles)
        s = S.slo_us(sp, k, wd.cal)
        if s:
            ax.axhline(s, color="#b03a2e", linestyle=(0, (4, 3)), linewidth=0.9)
        ax.set_yscale("log")
        ax.set_xlim(0.48, 1.0)
        ax.set_title(kind_title(sp, k, wd.cal), loc="left")
        ax.set_xlabel("load (rho)")
    axes[0][0].set_ylabel("p99 latency (us), log scale")
    h, lab = axes[0][0].get_legend_handles_labels()
    fig.legend(h, lab, loc="upper center", ncol=4, frameon=False, bbox_to_anchor=(0.5, -0.02))
    fig.suptitle("deadlines: p99 with and without +rx (dashed red: SLO)", x=0.01, ha="left",
                 y=1.02)
    save(fig, out, "rx-deadlines")


def fig_cores(wds, out):
    ws = [w for w in ["class", "mixed"] if w in wds]
    fig, axes = plt.subplots(1, len(ws), figsize=(4.2 * len(ws), 3.0), squeeze=False,
                             sharey=True)
    for ax, w in zip(axes[0], ws):
        A.axes_style(ax)
        per = {n: slo(wds[w], v) for n, v in A.CORES_VARIANTS.items()
               if v in wds[w].variants}
        for p in POLICIES:
            xs = [n for n in sorted(per) if p in per[n]]
            if not xs:
                continue
            ax.plot(xs, [per[n][p][0] for n in xs], color=A.COLORS[p], marker=A.MARKERS[p],
                    markersize=4, linewidth=1.4, label=p)
        ax.set_xticks(sorted(per))
        ax.set_xlabel("server cores")
        ax.set_ylim(0.4, 1.0)
        ax.set_title(w, loc="left")
    axes[0][0].set_ylabel("SLO-load")
    h, lab = axes[0][0].get_legend_handles_labels()
    fig.legend(h, [LABEL[x] for x in lab], loc="upper center", ncol=3, frameon=False,
               bbox_to_anchor=(0.5, -0.02))
    fig.suptitle("SLO-load against the number of server cores (median of 3 repeats)",
                 x=0.01, ha="left", y=1.02)
    save(fig, out, "cores")


def fig_overload(wd, out):
    if "overload" not in wd.variants:
        return
    cs = ["fifo", "prio", "hinted", "hinted+cap", "hinted+promote"]
    fig, axes = plt.subplots(1, 3, figsize=(9.5, 2.8), squeeze=False, sharey=True)
    for ax, cl in zip(axes[0], ["high", "normal", "low"]):
        A.axes_style(ax)
        for c in cs:
            xs, ys = [], []
            for rho in sorted(wd.by_rho("overload", c, ("overload",))):
                sh = A.class_shares(wd, "overload", c, rho, ("overload",))
                v = sh.get(cl, (None, None))[0] if sh else None
                if v is not None:
                    xs.append(rho)
                    ys.append(v)
            if xs:
                ax.plot(xs, ys, color=color(c), marker=A.MARKERS.get(S.parse_config(c)[0]),
                        linestyle=A.OPT_STYLE.get((S.parse_config(c)[1] or [""])[-1], "-"),
                        markersize=3, linewidth=1.3, label=c)
        ax.set_title(CLASS_NAME[cl] + ": share of requests answered", loc="left")
        ax.set_xlabel("offered load (rho)")
    h, lab = axes[0][0].get_legend_handles_labels()
    fig.legend(h, lab, loc="upper center", ncol=5, frameon=False, bbox_to_anchor=(0.5, -0.02))
    fig.suptitle("class past saturation: every policy serves every priority level alike",
                 x=0.01, ha="left", y=1.03)
    save(fig, out, "overload")


def fig_overhead(wd, out):
    kn = A.knees_all(wd)
    per = {}
    for v, r in kn.items():
        if v == "3class":
            continue
        for c, k in r["knees"].items():
            if k["knee"] is None or "#" in c:
                continue
            per.setdefault(c, []).append((r["cores"], k["knee"] / r["cores"] / 1000.0,
                                          k["censor"] or ""))
    cs = [c for c in ["stock", "fifo", "prio", "hinted", "hinted+cap", "hinted+promote"]
          if c in per]
    fig, ax = plt.subplots(figsize=(6.0, 3.2))
    A.axes_style(ax)
    for c in cs:
        pts = sorted(per[c])
        ls = A.OPT_STYLE.get((S.parse_config(c)[1] or [""])[-1], "-")
        ax.plot([p[0] for p in pts], [p[1] for p in pts], color=color(c), linestyle=ls,
                marker=A.MARKERS.get(S.parse_config(c)[0], "o"), markersize=4, linewidth=1.3,
                label=c)
        for p in pts:
            if p[2]:
                ax.annotate(p[2].strip(), (p[0], p[1]), fontsize=6, xytext=(3, 2),
                            textcoords="offset points", color=color(c))
    ax.set_xticks(sorted({p[0] for c in cs for p in per[c]}))
    ax.set_xlabel("server cores")
    ax.set_ylabel("knee per core (k requests/s; axis starts at 500)")
    ax.set_ylim(500, 650)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=3, frameon=False)
    ax.set_title("overhead: highest sustained rate of 1 us requests, per core", loc="left")
    save(fig, out, "overhead")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("session")
    ap.add_argument("--data")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    if a.data:
        A.DATA = a.data
    out = os.path.join(a.out or os.path.join(HERE, "results", a.session), "report")
    wds = A.load_all(a.session)
    figs = [(fig_slo_load, wds), (fig_options_slo, wds), (fig_rx_slo, wds), (fig_cores, wds)]
    for w in BASE:
        if w in wds:
            figs.append((fig_p99, wds[w]))
    if "class" in wds:
        figs += [(fig_options_class, wds["class"]), (fig_overload, wds["class"])]
    if "deadlines" in wds:
        figs.append((fig_rx_deadlines, wds["deadlines"]))
    if "overhead" in wds:
        figs.append((fig_overhead, wds["overhead"]))
    for fn, arg in figs:
        A.guarded("report " + fn.__name__, fn, arg, out)
    for n in A.NOTES:
        print("note:", n)


if __name__ == "__main__":
    main()
