#!/usr/bin/env python3
"""The study's analysis (DESIGN.md sections 7-10). make_figures.sh runs every
mode for one session; it reads only the data directory (DATA, default
study/data: DATA/<session>/<W>/, written by run.py) and writes only OUT
(default study/results/<session>/), PNG figures in OUT/plots/.

  ./analyze.py <session> [--workload W ...]
        every DATA/<session>/<W>/ present: per workload and variant
        OUT/<W>/tables[-<variant>].md (T1 SLO-load with verdicts and binding
        kind, T2 per-kind p99/mean/served at rho 0.8 and 0.9, T4 A/A,
        secondary per-kind verdicts, collapses, errored attempts) and figures
        plots/<W>[-<variant>]-{latency,waits,classes,split,price}.png
        (F1, F2, F3, F5, F6); then across workloads OUT/scorecard.md with
        plots/scorecard.png (F4), plots/tradeoff.png (+cap/+promote),
        OUT/scaling.md and plots/scaling.png (F9), plots/skew.png, the
        overhead knees (as --knee), pickbench (DATA/<session>/pickbench/*.csv:
        the first as OUT/pickbench.md and plots/pickbench.png, the others as
        pickbench-<name>) and OUT/predictions.md (T5: P1-P15)
  ./analyze.py --knee <session>
        OUT/overhead/knee.md (T3) and plots/knees.png (F8)
  ./analyze.py --predict [--cal FILE]
        recomputes DESIGN.md section 9's model numbers (lib/queueing.py) and
        compares them with the numbers DESIGN.md states;
        OUT/model-predictions.md
  ./analyze.py --simulate [WORKLOAD ...] [--sim-n N] [--cal FILE]
        the discrete-event simulation of lib/sim.py (tails, options, edf with
        absolute deadlines) for every configuration of the named workloads
        (default: class, mixed, deadlines, duration, duration-mislabeled),
        against the numbers DESIGN.md section 9 cites; OUT/model-sim.md
  ./analyze.py --pickbench FILE.csv
        plots/pickbench.png (F7) and OUT/pickbench.md

Options: --data DIR (or $STUDY_DATA), --out DIR and --plots DIR (default
OUT/plots); --pickbench-csv FILE gives P14 its data in the main mode;
--cal FILE (default: the calibration-*.json copied into DATA/<session>/).
STUDY_STRICT=1 re-raises errors that otherwise skip one table or figure
with a note.

Rules (lib/rules.py, the same code run.py steers by): a level passes if every
kind is served and meets its SLO; the SLO-load is replayed from the recorded
search levels and checked against cells.csv; verdicts use the paired rule.
An A/A pair (spec aa_pairs) called different makes every higher/lower verdict
of that workload variant whose ratios all lie within the pair's ratio range
(symmetric in log) "noise-limited". The time split uses rest = in + out (the
two nodes' clocks cancel only in the sum).

Outputs are deterministic: PNG only, no timestamps or software metadata,
sorted iteration and fixed seeds.
"""

import argparse
import glob
import json
import math
import os
import statistics
import sys
from collections import Counter, defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lib import queueing as Q  # noqa: E402
from lib import results as R  # noqa: E402
from lib import rules as RU  # noqa: E402
from lib import sim as SIM  # noqa: E402
from lib import sim_report as SIMR  # noqa: E402
from lib import spec as S  # noqa: E402

DATA = os.environ.get("STUDY_DATA") or os.path.join(HERE, "data")   # input: DATA/<session>/<W>/
OUT = os.path.join(HERE, "results")      # output (main() sets results/<session>)
PLOTS = os.path.join(OUT, "plots")
STRICT = os.environ.get("STUDY_STRICT") == "1"
QUIET = False
NOTES = []

# the earlier round's in-place handler times, used only if the calibration
# has none (said so in the output)
FALLBACK_HANDLER = {"1": 1.22, "2": 2.2, "5": 5.225, "10": 10.235, "50": 50.26}
WORKLOADS = ["class", "mixed", "deadlines", "duration", "duration-mislabeled", "overhead"]
CORES_VARIANTS = {2: "cores2", 4: "base", 6: "cores6", 8: "cores8"}
COLORS = {"stock": "#3b3a36", "fifo": "#8a8780", "prio": "#2a78d6", "prio_edf": "#1baf7a",
          "hinted": "#6250d6", "edf": "#eb6834"}
MARKERS = {"stock": "*", "fifo": "o", "prio": "s", "prio_edf": "D", "hinted": "P", "edf": "^"}
OPT_STYLE = {"": "-", "rx": "--", "cap": "-.", "promote": ":"}
CLASS_ORDER = ["high", "normal", "low"]
DPI = 120

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.titlesize": 8.5,
                     "axes.edgecolor": "#b9b8b0", "axes.labelcolor": "#3b3a36",
                     "xtick.color": "#6b6a64", "ytick.color": "#6b6a64",
                     "svg.hashsalt": "study", "path.simplify": False})


# ---- small helpers --------------------------------------------------------

def note(msg):
    NOTES.append(msg)


def guarded(what, fn, *a, **k):
    """Runs one table or figure; on an error (missing data) notes it and
    goes on, unless STUDY_STRICT=1."""
    try:
        return fn(*a, **k)
    except Exception as e:  # noqa: BLE001
        if STRICT:
            raise
        note("%s skipped: %s: %s" % (what, type(e).__name__, e))
        return None


def fnum(v):
    return RU.fnum(v)


def med(xs):
    xs = [x for x in xs if x is not None and not (isinstance(x, float) and math.isnan(x))]
    return statistics.median(xs) if xs else None


def fmt(v, f="%.0f"):
    if v is None:
        return "-"
    if isinstance(v, float) and math.isinf(v):
        return "inf"
    return f % v


def rkey(rho):
    return None if rho is None else round(float(rho), 2)


def config_key(c):
    pol, opts, cp = S.parse_config(c)
    order = [S.STOCK] + S.POLICIES
    return (order.index(pol), len(opts), [S.OPTIONS.index(o) for o in opts], cp)


def sort_configs(cs):
    return sorted(set(cs), key=config_key)


def style(c):
    pol, opts, cp = S.parse_config(c)
    ls = OPT_STYLE.get(opts[-1] if opts else "", "-")
    return COLORS.get(pol, "#3b3a36"), MARKERS.get(pol, "o"), ls, 0.55 if cp else 1.0


def variant_key(v):
    order = ["base", "cores2", "cores4", "cores6", "cores8", "overload", "skew", "3class"]
    return (order.index(v) if v in order else len(order), v)


def name_of(workload, variant):
    return workload if variant == "base" else "%s-%s" % (workload, variant)


def savefig(fig, name):
    os.makedirs(PLOTS, exist_ok=True)
    path = os.path.join(PLOTS, name + ".png")
    fig.savefig(path, dpi=DPI, facecolor="white", metadata={"Software": None},
                bbox_inches="tight")
    plt.close(fig)
    return path


def axes_style(ax):
    ax.set_facecolor("white")
    ax.grid(axis="y", color="#e6e5df", linewidth=0.6)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)


def write(path, lines):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write("\n".join(lines).rstrip() + "\n")
    return path


def load_calibration(meta=None, path=None):
    """The calibration a session recorded, else the file at path, else
    the earlier round's handler times (noted)."""
    if meta and meta.get("calibration", {}).get("handler_us"):
        return meta["calibration"]
    p = path or ""
    cal = {}
    if os.path.exists(p):
        with open(p) as f:
            cal = json.load(f)
    hu = cal.get("handler_us") or {}
    if not all(k in hu for k in FALLBACK_HANDLER):
        cal = dict(cal)
        cal["handler_us"] = dict(FALLBACK_HANDLER, **{k: v for k, v in hu.items() if v})
        cal["_fallback"] = True
    return cal


# ---- one workload's session -----------------------------------------------

class Level:
    __slots__ = ("variant", "config", "repeat", "phase", "cell", "step", "try_", "rho",
                 "load_rps", "rows", "_ev")

    def __init__(self, r):
        self.variant, self.config = r["variant"], r["config"]
        self.repeat, self.phase, self.cell = int(r["repeat"]), r["phase"], r.get("cell")
        self.step = int(fnum(r.get("step")) or 0)
        self.try_ = int(fnum(r.get("try")) or 0)
        self.rho = rkey(fnum(r.get("rho")))
        self.load_rps = fnum(r.get("load_rps"))
        self.rows = {}
        self._ev = None

    def row(self, group):
        return self.rows.get(group)

    @property
    def failed(self):
        a = self.rows.get("all")
        return a is None or fnum(a.get("failed")) == 1


class Workload:
    """One workload's session: valid rows grouped into levels."""

    def __init__(self, workload, session):
        self.workload, self.session = workload, session
        self.d = os.path.join(DATA, session, workload)
        if not os.path.isdir(self.d):
            raise FileNotFoundError(self.d)
        self.meta = R.load_meta(self.d)
        self.cal = load_calibration(self.meta)
        if self.cal.get("_fallback"):
            note("%s/%s: no calibrated handler times recorded; the earlier round's are used"
                 % (workload, session))
        self.rows = R.valid_rows(self.d, "summary.csv")
        self.segs = R.valid_rows(self.d, "segments.csv")
        self.waits = R.valid_rows(self.d, "waits.csv")
        self.ctr = R.valid_rows(self.d, "counters.csv")
        self.cells = R.ok_cells(self.d)
        self.all_cells = R.read_csv(os.path.join(self.d, "cells.csv"))
        self.warnings = []
        self._specs = {}
        lv = defaultdict(dict)
        for r in self.rows:
            k = (r["variant"], r["config"], int(r["repeat"]), r["phase"])
            L0 = Level(r)
            st = (L0.cell or "", L0.step, L0.try_)   # knee stage 2: one cell per level
            L = lv[k].setdefault(st, L0)
            L.rows[r["group"]] = r
        self.levels = {k: [v[s] for s in sorted(v)] for k, v in lv.items()}
        self.variants = sorted({k[0] for k in self.levels}
                               | {c["variant"] for c in self.cells.values()}, key=variant_key)
        # side tables indexed by level
        self.seg_ix = defaultdict(list)
        for x in self.segs:
            self.seg_ix[(x["variant"], x["config"], x["phase"], rkey(fnum(x.get("rho"))),
                         x["group"], x.get("part"))].append(x)
        self.wait_ix = defaultdict(list)
        for x in self.waits:
            self.wait_ix[(x["variant"], x["config"], x["phase"], rkey(fnum(x.get("rho"))),
                          x["group"])].append(x)

    def spec(self, variant):
        if variant not in self._specs:
            sp = (self.meta.get("specs") or {}).get(variant)
            if not sp:
                sp = S.load_workload(self.workload, variant)
            self._specs[variant] = sp
        return self._specs[variant]

    def bound(self, variant):
        return S.knee_bound_us(self.cal)

    def ev(self, L):
        if L._ev is None:
            sp = self.spec(L.variant)
            bound = None
            if L.phase.startswith("knee") or any(k.get("slo") == "knee" for k in sp["kinds"]):
                bound = self.bound(L.variant)
            L._ev = RU.evaluate_level(list(L.rows.values()), sp, self.cal, L.load_rps,
                                      failed=L.failed, bound_us=bound)
            if bound is None and L.phase.startswith("knee"):
                a = L.rows.get("all") or {}
                L._ev["passed"] = fnum(a.get("level_pass")) == 1
        return L._ev

    def configs(self, variant, phases=None):
        cs = {k[1] for k in self.levels if k[0] == variant and (phases is None or k[3] in phases)}
        cs |= {c["config"] for c in self.cells.values() if c["variant"] == variant
               and (phases is None or c["phase"] in phases)}
        order = self.spec(variant).get("configs", [])
        return sorted(cs, key=lambda c: (order.index(c) if c in order else 99, config_key(c)))

    def repeats(self, variant, phase):
        return sorted({k[2] for k in self.levels if k[0] == variant and k[3] == phase})

    def phase_levels(self, variant, config, phase):
        """{repeat: [Level]} with only the last try of each step of each cell
        (a repeat may hold several cells: the knee's stage 2 runs one cell
        per level)."""
        out = {}
        for (v, c, rep, ph), lv in self.levels.items():
            if v == variant and c == config and ph == phase:
                last = {}
                for L in lv:
                    last[(L.cell or "", L.step)] = L
                out[rep] = [last[k] for k in sorted(last, key=lambda k: (
                    last[k].load_rps if ph == "knee2" else 0, k))]
        return out

    def by_rho(self, variant, config, phases=("sweep", "overload")):
        """{rho: {repeat: Level}} over the given phases (last try per level)."""
        out = defaultdict(dict)
        for ph in phases:
            for rep, lv in self.phase_levels(variant, config, ph).items():
                for L in lv:
                    out[L.rho][rep] = L
        return dict(out)


# ---- SLO-load -------------------------------------------------------------

def replay_search(wd, levels):
    """Replays the SLO-load search over a cell's recorded levels (every try,
    in order; else the last try of each step)."""
    last = {}
    for L in levels:
        last[L.step] = L
    for seq in (levels, [last[s] for s in sorted(last)]):
        s = RU.Search()
        ok = True
        for L in seq:
            if s.done:
                ok = False
                break
            ev = wd.ev(L)
            lvl = int(round(L.rho * 100))
            try:
                s.record(lvl, RU.outcome(ev), ev["binding"])
            except AssertionError:
                ok = False
                break
        if ok and s.done:
            return s
    return None


def cell_value(c):
    v = fnum(c.get("value"))
    if v is not None and v > 1.5:
        v /= 100
    return v


def slo_loads(wd, variant):
    """{config: {repeat: {"value", "censor", "binding", "levels"}}}"""
    out = {}
    for c in wd.configs(variant, ("search",)):
        per = {}
        reps = sorted({k[2] for k in wd.levels if k[:2] == (variant, c) and k[3] == "search"}
                      | {int(x["repeat"]) for x in wd.cells.values()
                         if x["variant"] == variant and x["config"] == c and x["phase"] == "search"})
        for rep in reps:
            lv = wd.levels.get((variant, c, rep, "search"), [])
            cid = R.cell_id("search", variant, c, rep)
            cell = wd.cells.get(cid)
            s = replay_search(wd, lv) if lv else None
            if s is not None:
                rec = {"value": s.rho, "censor": s.censor, "binding": s.binding,
                       "levels": len({L.step for L in lv})}
                if cell is not None:
                    cv = cell_value(cell)
                    # no SLO-load (censored below the first level) on both
                    # sides is agreement
                    same = (cv is None and s.rho is None) or (
                        cv is not None and s.rho is not None and abs(cv - s.rho) <= 1e-6)
                    if not same or (cell.get("censor") or "") != (s.censor or ""):
                        wd.warnings.append("%s: replayed SLO-load %s differs from cells.csv %s %s"
                                           % (cid, RU.search_label(s.rho, s.censor),
                                              cell.get("value"), cell.get("censor")))
            elif cell is not None and cell_value(cell) is not None:
                rec = {"value": cell_value(cell), "censor": cell.get("censor") or "",
                       "binding": cell.get("binding") or None, "levels": len(lv)}
                if lv:
                    wd.warnings.append("%s: search replay failed; cells.csv value used" % cid)
            else:
                continue
            per[rep] = rec
        if per:
            out[c] = per
    return out


def values(per):
    return {r: x["value"] for r, x in per.items() if x["value"] is not None}


def majority(xs):
    xs = [x for x in xs if x]
    if not xs:
        return None
    cnt = Counter(xs)
    return sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]


def targets(c, present):
    """The comparisons DESIGN.md 8.2 asks for: vs fifo, vs the rung below,
    and (options) vs the plain policy."""
    pol, opts, cp = S.parse_config(c)
    out = []
    if pol == S.STOCK:
        return [("vs fifo", "fifo")] if "fifo" in present else []
    if c != "fifo" and "fifo" in present:
        out.append(("vs fifo", "fifo"))
    if opts:
        base = pol + ("#" + cp if cp else "")
        if base in present:
            out.append(("vs plain", base))
        elif pol in present:
            out.append(("vs plain", pol))
    elif pol in S.LADDER and S.LADDER.index(pol) > 1:
        for lower in reversed(S.LADDER[:S.LADDER.index(pol)]):
            if lower in present:
                out.append(("vs rung below", lower))
                break
    return out


class Verdicts:
    """Paired verdicts of one workload variant, with the A/A noise range."""

    def __init__(self, wd, variant):
        self.wd, self.variant = wd, variant
        self.spec = wd.spec(variant)
        self.sl = slo_loads(wd, variant)
        self.p99 = sweep_p99(wd, variant)
        self.aa = []          # (metric, a, b, verdict, ratios)
        present = set(self.sl)
        for a, b in self.spec.get("aa_pairs", []):
            if a in self.sl and b in self.sl:
                v, rr = RU.paired(values(self.sl[b]), values(self.sl[a]))
                self.aa.append(("SLO-load", a, b, v, rr))
            for kind in S.kind_names(self.spec):
                for rho in sorted({k[2] for k in self.p99 if k[1] == kind}):
                    pa, pb = self.p99.get((a, kind, rho)), self.p99.get((b, kind, rho))
                    if pa and pb:
                        v, rr = RU.paired(pb, pa)
                        if v != "n/a":
                            self.aa.append(("p99 %s @%.2f" % (kind, rho), a, b, v, rr))
        # an A/A pair called different sets the noise range of its own
        # metric: SLO-load for SLO-load verdicts, p99 at a level for the
        # per-level p99 verdicts at that level
        self.noise_dev, self.p99_dev = 0.0, defaultdict(float)
        for m, a, b, v, rr in self.aa:
            if v not in ("higher", "lower"):
                continue
            dev = max(abs(math.log(x)) for x in rr if x > 0)
            if m == "SLO-load":
                self.noise_dev = max(self.noise_dev, dev)
            else:
                rho = float(m.rsplit("@", 1)[1])
                self.p99_dev[rho] = max(self.p99_dev[rho], dev)
        self.slo_verdicts = {}   # (config, label) -> (other, verdict, ratios, noise)
        for c in sort_configs(present):
            for label, other in targets(c, present):
                v, rr = RU.paired(values(self.sl[c]), values(self.sl[other]))
                self.slo_verdicts[(c, label)] = (other, v, rr, self.noise_limited(v, rr))

    def noise_limited(self, v, rr, rho=None):
        dev = self.noise_dev if rho is None else self.p99_dev.get(rho, 0.0)
        if v not in ("higher", "lower") or not dev or not rr:
            return False
        return all(abs(math.log(x)) <= dev + 1e-12 for x in rr if x > 0)

    def verdict(self, a, b):
        """SLO-load verdict of a against b (any two configurations)."""
        if a not in self.sl or b not in self.sl:
            return "n/a", []
        return RU.paired(values(self.sl[a]), values(self.sl[b]))

    def median(self, c):
        if c not in self.sl:
            return None
        return med(list(values(self.sl[c]).values()))

    def binding(self, c):
        return majority([x["binding"] for x in self.sl.get(c, {}).values()])


def sweep_p99(wd, variant, phases=("sweep",)):
    """{(config, kind, rho): {repeat: p99}} (failed level: every kind inf)."""
    out = defaultdict(dict)
    sp = wd.spec(variant)
    for c in wd.configs(variant, phases):
        for rho, reps in wd.by_rho(variant, c, phases).items():
            for rep, L in reps.items():
                for k in S.kind_names(sp):
                    out[(c, k, rho)][rep] = (math.inf if L.failed
                                             else RU.p99_of(L.row("kind:" + k)))
    return dict(out)


def kind_metric(wd, variant, config, kind, rho, field, phases=("sweep", "overload")):
    """{repeat: value of a kind row's field} at rho."""
    reps = wd.by_rho(variant, config, phases).get(rho, {})
    out = {}
    for rep, L in reps.items():
        r = L.row("kind:" + kind)
        if field == "p99":
            out[rep] = math.inf if L.failed else RU.p99_of(r)
        elif field == "served_frac":
            u = RU.unanswered_frac(r) if r else None
            out[rep] = None if u is None else 1 - u
        elif field == "served":
            out[rep] = RU.served(r) and not L.failed
        else:
            out[rep] = fnum(r.get(field)) if r else None
    return out


# ---- per workload tables --------------------------------------------------

def verdict_cell(other, v, rr, noise):
    if v == "n/a":
        return "-"
    return "%s %s (%s)%s" % (v, other, ", ".join("%.3f" % x for x in rr),
                             " **noise-limited**" if noise else "")


def workload_tables(wd, variant):
    sp = wd.spec(variant)
    V = Verdicts(wd, variant)
    kinds = S.kind_names(sp)
    out = ["# %s, session %s%s" % (wd.workload, wd.session,
                                    "" if variant == "base" else ", variant " + variant), "",
           sp.get("title", ""), "",
           "Kinds: " + "; ".join("%s %s us, weight %s, hint %s, SLO %s us" % (
               k["name"], k["service_us"], k["weight"], S.hint_display(k),
               fmt(S.slo_us(sp, k, wd.cal))) for k in sp["kinds"]) + ".",
           "Server cores: %d; connections: %d." % (sp["server_kthreads"], sp.get("conns", 0)), ""]
    if V.sl:
        out += ["## T1: SLO-load", "",
                "Per repeat (search, DESIGN.md 8.1); median; binding kind (the kind beyond its "
                "SLO at the lowest failing level). Verdicts by the paired rule (ratios this / "
                "other per repeat).", "",
                "| config | median | per repeat | binding | vs fifo | vs rung below | vs plain |",
                "|---|---|---|---|---|---|---|"]
        extra = []
        for c in sort_configs(V.sl):
            per = V.sl[c]
            cells = []
            for label in ("vs fifo", "vs rung below", "vs plain"):
                x = V.slo_verdicts.get((c, label))
                cells.append(verdict_cell(*x) if x else "")
            out.append("| %s | %s | %s | %s | %s |" % (
                c, fmt(V.median(c), "%.2f"),
                ", ".join(RU.search_label(per[r]["value"], per[r]["censor"]) for r in sorted(per)),
                V.binding(c) or "-", " | ".join(cells)))
            if RU.needs_extra_repeats([per[r]["value"] for r in sorted(per)][:S.BASE_REPEATS]):
                extra.append(c)
        out.append("")
        if extra:
            out += ["Extra repeats are due (a repeat > %.2f from both others): %s; the median "
                    "above uses every repeat present." % (S.EXTRA_REPEAT_GAP, ", ".join(extra)), ""]
    # A/A
    if V.aa:
        out += ["## T4: A/A pairs (identical by construction)", "",
                "| metric | pair | verdict | ratios |", "|---|---|---|---|"]
        for m, a, b, v, rr in V.aa:
            out.append("| %s | %s = %s | %s | %s |" % (m, a, b, v, ", ".join("%.3f" % x for x in rr)))
        out += ["", "A/A noise range on SLO-load: %s. On p99: %s." % (
            "none (no pair called different)" if not V.noise_dev else
            "ratios within x%.3f either way" % math.exp(V.noise_dev),
            ", ".join("x%.3f at %.2f" % (math.exp(d), r) for r, d in sorted(V.p99_dev.items()))
            or "none"), ""]
    # T2
    for rho in (0.8, 0.9):
        cs = [c for c in wd.configs(variant, ("sweep", "overload"))
              if rho in wd.by_rho(variant, c)]
        if not cs:
            continue
        out += ["## T2: rho = %.2f" % rho, "",
                "Medians of repeats: p99 and mean latency (us), served = answered / sent.", "",
                "| config | " + " | ".join("%s p99 | %s mean | %s served" % (k, k, k)
                                          for k in kinds) + " |",
                "|---|" + "---|---|---|" * len(kinds)]
        for c in cs:
            cells = []
            for k in kinds:
                p = med(list(kind_metric(wd, variant, c, k, rho, "p99").values()))
                m = med(list(kind_metric(wd, variant, c, k, rho, "mean").values()))
                s = med(list(kind_metric(wd, variant, c, k, rho, "served_frac").values()))
                cells += [fmt(p), fmt(m, "%.1f"), fmt(None if s is None else 100 * s, "%.2f%%")]
            out.append("| %s | %s |" % (c, " | ".join(cells)))
        out.append("")
    # secondary verdicts
    if V.p99 and V.sl:
        rhos = sorted({k[2] for k in V.p99})
        out += ["## Secondary: each kind's p99 per sweep level, paired rule", "",
                "H = higher p99 (worse), L = lower, T = tie, I = inconclusive; * = noise-limited.",
                "", "| comparison | kind | " + " | ".join("%.2f" % r for r in rhos) + " |",
                "|---|---|" + "---|" * len(rhos)]
        for c in sort_configs(V.sl):
            for label, other in targets(c, set(V.sl)):
                for k in kinds:
                    cells = []
                    for rho in rhos:
                        a, b = V.p99.get((c, k, rho)), V.p99.get((other, k, rho))
                        if not a or not b:
                            cells.append("")
                            continue
                        v, rr = RU.paired(a, b)
                        ab = {"higher": "H", "lower": "L", "tie": "T", "inconclusive": "I"}.get(v, "-")
                        cells.append(ab + ("*" if V.noise_limited(v, rr, rho) else ""))
                    out.append("| %s %s %s | %s | %s |" % (c, label, other, k, " | ".join(cells)))
        out.append("")
    # collapses and failures
    coll = []
    for (v, c, rep, ph), lv in sorted(wd.levels.items()):
        if v != variant:
            continue
        for L in lv:
            ev = wd.ev(L)
            if ev["collapse"] or ev["failed"]:
                coll.append("| %s | %d | %s | %s | %s |" % (
                    c, rep, ph, fmt(L.rho, "%.2f"),
                    "failed to run" if ev["failed"] else "collapse"))
    if coll:
        out += ["## Collapsed or failed levels (counted as failures)", "",
                "| config | repeat | phase | rho | what |", "|---|---|---|---|---|"] + coll + [""]
    errs = [c for c in wd.all_cells if c["variant"] == variant and c["status"] != "ok"]
    if errs:
        out += ["## Errored cell attempts (rerun; kept for the record)", "",
                "| cell | attempt | error |", "|---|---|---|"]
        out += ["| %s | %s | %s |" % (c["cell"], c["attempt"], (c.get("error") or "")[:120])
                for c in errs] + [""]
    out += f3_table(wd, variant)
    pairs = defaultdict(set)
    for c in wd.cells.values():
        if c["variant"] == variant and c.get("pair"):
            pairs[c["repeat"]].add(c["pair"])
    if pairs:
        mixed = {r: p for r, p in pairs.items() if len(p) > 1}
        out += ["## Node pairs", "",
                "Pairs per repeat: %s." % "; ".join("r%s: %s" % (r, ", ".join(sorted(p)))
                                                     for r, p in sorted(pairs.items()))]
        if mixed:
            out.append("**Repeats %s ran on more than one pair**: their paired verdicts mix "
                       "pairs (DESIGN.md 10)." % ", ".join("r%s" % r for r in sorted(mixed)))
        out.append("")
    sk = skew_check(wd, variant)
    if sk:
        out += sk
    if wd.warnings:
        out += ["## Warnings", ""] + ["- " + w for w in wd.warnings] + [""]
    suffix = "" if variant == "base" else "-" + variant
    write(os.path.join(OUT, wd.workload, "tables%s.md" % suffix), out)
    return V


def rx_shares(wd, variant, config=None):
    """Observed share of answered requests per server RX kthread, summed over
    the variant's levels (counters.csv rx_k<i>)."""
    tot = defaultdict(float)
    for r in wd.ctr:
        if r["variant"] != variant or (config and r["config"] != config):
            continue
        if r.get("phase") in ("probe", "warmup"):
            continue
        for k, v in r.items():
            if k.startswith("rx_k") and k[4:].isdigit() and fnum(v):
                tot[int(k[4:])] += fnum(v)
    s = sum(tot.values())
    return {k: tot[k] / s for k in sorted(tot)} if s else {}


def skew_check(wd, variant):
    sp = wd.spec(variant)
    if not sp.get("skew"):
        return []
    out = ["## Skew check: share of requests per server RX kthread", "",
           "Target: %s." % ", ".join("%.0f%%" % (100 * x) for x in sp["skew"]), "",
           "| config | " + " | ".join("k%d" % i for i in range(len(sp["skew"]))) + " |",
           "|---|" + "---|" * len(sp["skew"])]
    for c in wd.configs(variant):
        sh = rx_shares(wd, variant, c)
        if sh:
            out.append("| %s | %s |" % (c, " | ".join(
                "%.1f%%" % (100 * sh.get(i, 0)) for i in range(len(sp["skew"])))))
    return out + [""]


# ---- per workload figures -------------------------------------------------

def series(wd, variant, config, kind, field, phases=("sweep", "overload")):
    """(rhos, medians, lows, highs) of a kind row field over the levels."""
    xs, ys, lo, hi = [], [], [], []
    for rho, reps in sorted(wd.by_rho(variant, config, phases).items()):
        vals = list(kind_metric(wd, variant, config, kind, rho, field, phases).values())
        vals = [v for v in vals if v is not None and not (isinstance(v, float) and math.isinf(v))]
        if not vals:
            continue
        xs.append(rho)
        ys.append(statistics.median(vals))
        lo.append(min(vals))
        hi.append(max(vals))
    return xs, ys, lo, hi


def plot_lines(ax, wd, variant, kind, field, configs, phases=("sweep", "overload")):
    for c in configs:
        xs, ys, lo, hi = series(wd, variant, c, kind, field, phases)
        if not xs:
            continue
        col, mk, ls, al = style(c)
        ax.plot(xs, ys, color=col, marker=mk, linestyle=ls, alpha=al, linewidth=1.4,
                markersize=3.5, label=c)
        ax.fill_between(xs, lo, hi, color=col, alpha=0.12 * al, linewidth=0)


def legend(fig, axes):
    seen = {}
    for ax in np.ravel(axes):
        for h, lab in zip(*ax.get_legend_handles_labels()):
            seen.setdefault(lab, h)
    if seen:
        fig.legend(list(seen.values()), list(seen.keys()), loc="upper center",
                   ncol=min(len(seen), 7), frameon=False, bbox_to_anchor=(0.5, -0.01))


def fig_latency(wd, variant):
    """F1: each kind's p99 against rho, SLO line, median and range of repeats."""
    sp = wd.spec(variant)
    cs = wd.configs(variant, ("sweep", "overload"))
    if not cs:
        return None
    ks = sp["kinds"]
    fig, axes = plt.subplots(1, len(ks), figsize=(3.2 * len(ks), 3.0), squeeze=False)
    for ax, k in zip(axes[0], ks):
        axes_style(ax)
        plot_lines(ax, wd, variant, k["name"], "p99", cs)
        slo = S.slo_us(sp, k, wd.cal)
        if slo:
            ax.axhline(slo, color="#b03a2e", linestyle=(0, (4, 3)), linewidth=0.9)
        ax.set_yscale("log")
        ax.set_title("%s (%s): p99, SLO %s us" % (k["name"], S.hint_display(k), fmt(slo)), loc="left")
        ax.set_xlabel("rho")
    axes[0][0].set_ylabel("p99 latency (us)")
    legend(fig, axes)
    fig.suptitle("%s, session %s: p99 per kind (median, range of repeats)"
                 % (name_of(wd.workload, variant), wd.session), y=1.01, x=0.01, ha="left")
    return savefig(fig, name_of(wd.workload, variant) + "-latency")


def wait_series(wd, variant, config, kind, which):
    xs, ys = [], []
    for rho in sorted(wd.by_rho(variant, config)):
        vals = []
        for ph in ("sweep", "overload"):
            if which == "rq_mean":
                vals += [fnum(x.get("rq")) for x in wd.seg_ix.get(
                    (variant, config, ph, rho, "kind:" + kind, "mean"), [])]
            else:
                vals += [fnum(x.get(which)) for x in wd.wait_ix.get(
                    (variant, config, ph, rho, "kind:" + kind), [])]
        m = med(vals)
        if m is not None:
            xs.append(rho)
            ys.append(m)
    return xs, ys


def fig_waits(wd, variant):
    """F2: mean latency, and server runqueue wait (mean, p99.9, max)."""
    sp = wd.spec(variant)
    cs = wd.configs(variant, ("sweep", "overload"))
    if not cs:
        return None
    ks = S.kind_names(sp)
    cols = [("mean", "mean latency"), ("rq_mean", "runqueue wait, mean"),
            ("rq_p999", "runqueue wait, p99.9"), ("rq_max", "runqueue wait, max")]
    fig, axes = plt.subplots(len(ks), 4, figsize=(12, 2.4 * len(ks)), squeeze=False)
    for i, k in enumerate(ks):
        for j, (f, title) in enumerate(cols):
            ax = axes[i][j]
            axes_style(ax)
            for c in cs:
                col, mk, ls, al = style(c)
                if f == "mean":
                    xs, ys, _, _ = series(wd, variant, c, k, "mean")
                else:
                    xs, ys = wait_series(wd, variant, c, k, f)
                if xs:
                    ax.plot(xs, ys, color=col, marker=mk, linestyle=ls, alpha=al,
                            linewidth=1.3, markersize=3, label=c)
            ax.set_title("%s: %s (us)" % (k, title), loc="left")
            if any(ax.get_lines()):
                ax.set_yscale("log")
            if i == len(ks) - 1:
                ax.set_xlabel("rho")
    legend(fig, axes)
    fig.suptitle("%s, session %s: latency and server runqueue wait (median of repeats)"
                 % (name_of(wd.workload, variant), wd.session), y=1.01, x=0.01, ha="left")
    return savefig(fig, name_of(wd.workload, variant) + "-waits")


def class_shares(wd, variant, config, rho, phases):
    """{class: (served fraction, CPU share)} medians of repeats at rho."""
    sp = wd.spec(variant)
    reps = wd.by_rho(variant, config, phases).get(rho, {})
    acc = defaultdict(lambda: ([], []))
    for rep, L in reps.items():
        sent, ans, cpu = defaultdict(float), defaultdict(float), defaultdict(float)
        for k in sp["kinds"]:
            cls = S.hint_fields(k)[0]
            r = L.row("kind:" + k["name"])
            if r is None:
                continue
            s, a = fnum(r.get("sent_n")), fnum(r.get("answered_n"))
            if not s:
                s, a = fnum(r.get("sent_rps")), fnum(r.get("resp_rps"))
            sent[cls] += s or 0
            ans[cls] += a or 0
            cpu[cls] += (fnum(r.get("resp_rps")) or 0) * S.handler_us(sp, wd.cal, k)
        tot = sum(cpu.values())
        for cls in sent:
            acc[cls][0].append(ans[cls] / sent[cls] if sent[cls] else None)
            acc[cls][1].append(cpu[cls] / tot if tot else None)
    return {cls: (med(a), med(b)) for cls, (a, b) in acc.items()}


def counter_at(wd, variant, config, rho, phases, field):
    """{repeat: a counters.csv field} at rho (last try of the level)."""
    out = {}
    for r in wd.ctr:
        if (r["variant"] == variant and r["config"] == config and r["phase"] in phases
                and rkey(fnum(r.get("rho"))) == rkey(rho)):
            v = fnum(r.get(field))
            if v is not None:
                out[int(r["repeat"])] = v      # rows are in run order: the last try wins
    return out


def overflow_at(wd, variant, config, rho, phases):
    """Median over repeats of threads readied into the overflow list per
    level (rq_overflow) and of those with hints (hinted_overflow)."""
    return (med(list(counter_at(wd, variant, config, rho, phases, "rq_overflow").values())),
            med(list(counter_at(wd, variant, config, rho, phases, "hinted_overflow").values())))


def f3_table(wd, variant):
    """F3's numbers: per class served fraction, and the overflow counts, at
    the sweep's top levels and in overload."""
    sp = wd.spec(variant)
    classes = [c for c in CLASS_ORDER if c in S.kinds_by_class(sp)]
    out = []
    for w, v, ph in f3_sources(wd, variant):
        cs = w.configs(v, ph)
        rows = []
        for c in cs:
            for rho in sorted(w.by_rho(v, c, ph)):
                if rho < 0.9 - 1e-9:
                    continue
                sh = class_shares(w, v, c, rho, ph)
                ov, hov = overflow_at(w, v, c, rho, ph)
                rows.append("| %s | %.2f | %s | %s | %s |" % (
                    c, rho, " | ".join(fmt(sh.get(k, (None,))[0], "%.3f") for k in classes),
                    fmt(ov), fmt(hov)))
        if rows:
            out += ["## F3: served fraction per class and the overflow list (%s, rho >= 0.9)"
                    % name_of(w.workload, v), "",
                    "Median of repeats. rq_overflow / hinted_overflow: threads readied into "
                    "the overflow list during the level (the 32-slot ring was full).", "",
                    "| config | rho | " + " | ".join("%s served" % k.upper() for k in classes)
                    + " | rq_overflow | hinted_overflow |",
                    "|---|---|" + "---|" * len(classes) + "---|---|"] + rows + [""]
    return out


def f3_sources(wd, variant):
    srcs = [(wd, variant, ("sweep", "overload"))]
    if wd.workload == "class" and variant == "base" and "overload" in wd.variants:
        srcs.append((wd, "overload", ("overload",)))
    return srcs


def fig_classes(wd, variant):
    """F3: per class, served fraction and CPU share against rho (with overload)."""
    sp = wd.spec(variant)
    classes = [c for c in CLASS_ORDER if c in S.kinds_by_class(sp)]
    srcs = f3_sources(wd, variant)
    cs = sort_configs(set().union(*[set(w.configs(v, ph)) for w, v, ph in srcs]))
    if not cs:
        return None
    fig, axes = plt.subplots(3, len(classes), figsize=(3.2 * len(classes), 7.4), squeeze=False)
    for j in range(len(classes)):
        # bottom row: threads readied into the overflow list per level (all
        # classes; rq_overflow), one panel per figure, the others blank
        ax = axes[2][j]
        axes_style(ax)
        if j:
            ax.axis("off")
            continue
        for c in cs:
            pts = {}
            for w, v, ph in srcs:
                for rho in sorted(w.by_rho(v, c, ph)):
                    ov = overflow_at(w, v, c, rho, ph)[0]
                    if ov is not None and rho not in pts:
                        pts[rho] = ov
            pts = sorted(pts.items())
            if pts:
                col, mk, ls, al = style(c)
                ax.plot([p[0] for p in pts], [p[1] for p in pts], color=col, marker=mk,
                        linestyle=ls, alpha=al, linewidth=1.3, markersize=3)
        ax.set_title("rq_overflow per level", loc="left")
        ax.set_xlabel("rho")
    for j, cls in enumerate(classes):
        for i, title in enumerate(("served fraction", "CPU share")):
            ax = axes[i][j]
            axes_style(ax)
            for c in cs:
                pts = {}
                for w, v, ph in srcs:   # the variant's own levels first
                    for rho in sorted(w.by_rho(v, c, ph)):
                        x = class_shares(w, v, c, rho, ph).get(cls)
                        if x and x[i] is not None and rho not in pts:
                            pts[rho] = x[i]
                pts = sorted(pts.items())
                if pts:
                    col, mk, ls, al = style(c)
                    ax.plot([p[0] for p in pts], [p[1] for p in pts], color=col, marker=mk,
                            linestyle=ls, alpha=al, linewidth=1.3, markersize=3, label=c)
            ax.set_title("%s: %s" % (cls.upper(), title), loc="left")
    legend(fig, axes)
    fig.suptitle("%s, session %s: time division per class (median of repeats)"
                 % (name_of(wd.workload, variant), wd.session), y=1.01, x=0.01, ha="left")
    return savefig(fig, name_of(wd.workload, variant) + "-classes")


def split_parts(wd, variant, config, rho, kind, part="mean"):
    """(rq, svc, rest) means over repeats; rest = in + out."""
    xs = wd.seg_ix.get((variant, config, "sweep", rho, "kind:" + kind, part), [])
    if not xs:
        return None
    f = lambda k: statistics.mean(fnum(x.get(k)) or 0 for x in xs)  # noqa: E731
    return f("rq"), f("svc"), f("in") + f("out")


def fig_split(wd, variant):
    """F5: where each kind's time goes at rho 0.8 and 0.9."""
    sp = wd.spec(variant)
    cs = wd.configs(variant, ("sweep",))
    ks = S.kind_names(sp)
    rhos = [r for r in (0.8, 0.9) if any(split_parts(wd, variant, c, r, k)
                                         for c in cs for k in ks)]
    if not rhos:
        return None
    fig, axes = plt.subplots(len(rhos), len(ks), figsize=(3.4 * len(ks), 0.28 * len(cs) * len(rhos) + 1.8),
                             squeeze=False)
    parts = [("runqueue", "#2a78d6"), ("handler", "#c9c8c0"), ("rest (wire, IOKernel, RX queue, reply)", "#eb6834")]
    for i, rho in enumerate(rhos):
        for j, k in enumerate(ks):
            ax = axes[i][j]
            axes_style(ax)
            ax.grid(axis="y", visible=False)
            ax.grid(axis="x", color="#e6e5df", linewidth=0.6)
            for y, c in enumerate(cs):
                p = split_parts(wd, variant, c, rho, k)
                if not p:
                    continue
                left = 0
                for v, (lab, col) in zip(p, parts):
                    ax.barh(y, v, left=left, color=col, height=0.7,
                            label=lab if (y == 0 and i == 0 and j == 0) else None)
                    left += v
            ax.set_yticks(range(len(cs)), cs)
            ax.invert_yaxis()
            ax.set_title("%s at rho %.2f (mean, us)" % (k, rho), loc="left")
    legend(fig, axes)
    fig.suptitle("%s, session %s: where the time goes" % (name_of(wd.workload, variant), wd.session),
                 y=1.01, x=0.01, ha="left")
    return savefig(fig, name_of(wd.workload, variant) + "-split")


def fig_price(wd, variant, rho=0.85):
    """F6: favoured kind's p99 against deferred kinds' p99 and max at rho
    0.85; deferred p99 / fifo's at 0.8-0.9."""
    sp = wd.spec(variant)
    fav, dfr = S.favoured(sp), S.deferred(sp)
    cs = wd.configs(variant, ("sweep",))
    if not fav or not dfr or not cs:
        return None
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.4))
    ax = axes[0]
    axes_style(ax)
    for c in cs:
        fx = [med(list(kind_metric(wd, variant, c, k, rho, "p99").values())) for k in fav]
        fx = [x for x in fx if x is not None]
        dp = [med(list(kind_metric(wd, variant, c, k, rho, "p99").values())) for k in dfr]
        dm = [med(list(kind_metric(wd, variant, c, k, rho, "max").values())) for k in dfr]
        dp, dm = [x for x in dp if x is not None], [x for x in dm if x is not None]
        if not fx or not dp:
            continue
        col, mk, ls, al = style(c)
        x = max(fx)
        ax.scatter([x], [max(dp)], color=col, marker=mk, alpha=al, s=28, label=c, zorder=3)
        if dm:
            ax.scatter([x], [max(dm)], facecolors="none", edgecolors=col, marker=mk, alpha=al,
                       s=28, zorder=3)
            ax.plot([x, x], [max(dp), max(dm)], color=col, alpha=0.4 * al, linewidth=0.8)
    ax.set_xlabel("favoured p99 (us): %s" % ", ".join(fav))
    ax.set_ylabel("deferred p99 (filled) and max (hollow), us")
    ax.set_yscale("log")
    ax.set_title("price and protection at rho %.2f" % rho, loc="left")
    ax = axes[1]
    axes_style(ax)
    rhos = [0.8, 0.85, 0.9]
    others = [c for c in cs if c != "fifo"]
    width = 0.8 / max(1, len(others))
    for i, c in enumerate(others):
        ys = []
        for r in rhos:
            rr = []
            for k in dfr:
                a = kind_metric(wd, variant, c, k, r, "p99")
                b = kind_metric(wd, variant, "fifo", k, r, "p99")
                rr += RU.paired(a, b)[1]
            ys.append(med(rr))
        col, mk, ls, al = style(c)
        ax.bar([j + i * width for j in range(len(rhos))], [y or 0 for y in ys], width=width,
               color=col, alpha=al, hatch=None if ls == "-" else "//", edgecolor="white",
               label=c)
    ax.axhline(1, color="#6b6a64", linewidth=0.8)
    ax.set_xticks([j + 0.4 - width / 2 for j in range(len(rhos))], ["%.2f" % r for r in rhos])
    ax.set_xlabel("rho")
    ax.set_title("deferred p99 / fifo's (median paired ratio)", loc="left")
    legend(fig, axes)
    fig.suptitle("%s, session %s" % (name_of(wd.workload, variant), wd.session), y=1.01, x=0.01,
                 ha="left")
    return savefig(fig, name_of(wd.workload, variant) + "-price")


# ---- across workloads -----------------------------------------------------

def load_all(session, workloads=None):
    out = {}
    names = workloads or sorted(set(WORKLOADS) | {
        os.path.basename(p) for p in glob.glob(os.path.join(DATA, session, "*"))
        if os.path.exists(os.path.join(p, "cells.csv"))})
    for w in sorted(names, key=lambda w: (WORKLOADS.index(w) if w in WORKLOADS else 99, w)):
        try:
            out[w] = Workload(w, session)
        except FileNotFoundError:
            continue
    return out


def scorecard(session, wds, verdicts):
    """F4 and its table: SLO-load of every configuration on every workload."""
    cols = [(w, v) for w in wds for v in wds[w].variants if (w, v) in verdicts and verdicts[(w, v)].sl]
    if not cols:
        return None
    configs = sort_configs({c for col in cols for c in verdicts[col].sl})
    lines = ["# Scorecard, session %s" % session, "",
             "SLO-load, median of repeats (binding kind); = marks a construction pair (A/A).", "",
             "| config | " + " | ".join(name_of(*c) for c in cols) + " |",
             "|---|" + "---|" * len(cols)]
    for c in configs:
        cells = []
        for col in cols:
            V = verdicts[col]
            if c not in V.sl:
                cells.append("")
                continue
            aa = any(c in p for p in V.spec.get("aa_pairs", []))
            cells.append("%s%s (%s)" % (fmt(V.median(c), "%.2f"), " =" if aa else "",
                                        V.binding(c) or "-"))
        lines.append("| %s | %s |" % (c, " | ".join(cells)))
    write(os.path.join(OUT, "scorecard.md"), lines + [""])
    fig, axes = plt.subplots(1, len(cols), figsize=(2.0 * len(cols) + 1.5, 0.32 * len(configs) + 1.6),
                             sharey=True, squeeze=False)
    for ax, col in zip(axes[0], cols):
        axes_style(ax)
        ax.grid(axis="y", visible=False)
        ax.grid(axis="x", color="#e6e5df", linewidth=0.6)
        V = verdicts[col]
        for y, c in enumerate(configs):
            if c not in V.sl:
                continue
            per = V.sl[c]
            colr, mk, ls, al = style(c)
            xs = [per[r]["value"] for r in sorted(per)]
            ax.scatter(xs, [y] * len(xs), color=colr, marker=mk, s=14, alpha=0.8 * al, zorder=3)
            m = V.median(c)
            ax.plot([m, m], [y - 0.35, y + 0.35], color="#111111", linewidth=1.2)
            b = V.binding(c)
            if b:
                ax.annotate(b, (m, y), xytext=(4, -3), textcoords="offset points", fontsize=6,
                            color="#3b3a36")
        ax.set_xlim(0.38, 1.02)
        ax.set_title(name_of(*col), loc="left")
        ax.set_xlabel("SLO-load (rho)")
    axes[0][0].set_yticks(range(len(configs)), configs)
    axes[0][0].invert_yaxis()
    fig.suptitle("Scorecard, session %s: SLO-load per repeat (dots), median (bar), binding kind"
                 % session, y=1.01, x=0.01, ha="left")
    return savefig(fig, "scorecard")


def fig_tradeoff(session, wds):
    """+cap/+promote: what the options cost the favoured kinds and buy the
    deferred ones (below saturation at rho 0.85; class overload: served
    fractions)."""
    panels = []
    for w in ("class", "mixed", "duration"):
        if w in wds and "base" in wds[w].variants and wds[w].configs("base", ("sweep",)):
            panels.append((w, "base", 0.85))
    ov = wds.get("class")
    orhos = []
    if ov is not None and "overload" in ov.variants:
        orhos = sorted({rho for c in ov.configs("overload", ("overload",))
                        for rho in ov.by_rho("overload", c, ("overload",)) if rho > 1.0})
    n = len(panels) + len(orhos)
    if not n:
        return None
    fig, axes = plt.subplots(1, n, figsize=(3.4 * n, 3.3), squeeze=False)
    i = 0
    for w, v, rho in panels:
        wd = wds[w]
        sp = wd.spec(v)
        ax = axes[0][i]
        i += 1
        axes_style(ax)
        pts = {}
        for c in wd.configs(v, ("sweep",)):
            fx = [med(list(kind_metric(wd, v, c, k, rho, "p99").values())) for k in S.favoured(sp)]
            dm = [med(list(kind_metric(wd, v, c, k, rho, "max").values())) for k in S.deferred(sp)]
            fx, dm = [x for x in fx if x is not None], [x for x in dm if x is not None]
            if fx and dm:
                pts[c] = (max(fx), max(dm))
        draw_tradeoff(ax, pts)
        ax.set_xlabel("favoured p99 (us)")
        ax.set_ylabel("deferred max latency (us)")
        ax.set_title("%s at rho %.2f" % (w, rho), loc="left")
    for rho in orhos:
        ax = axes[0][i]
        i += 1
        axes_style(ax)
        pts = {}
        for c in ov.configs("overload", ("overload",)):
            sh = class_shares(ov, "overload", c, rho, ("overload",))
            if "high" in sh and "low" in sh and sh["high"][0] is not None and sh["low"][0] is not None:
                pts[c] = (sh["high"][0], sh["low"][0])
        draw_tradeoff(ax, pts)
        ax.set_xlabel("HIGH served fraction")
        ax.set_ylabel("LOW served fraction")
        ax.set_title("class overload at rho %.2f" % rho, loc="left")
    legend(fig, axes)
    fig.suptitle("+cap / +promote trade-off, session %s (arrows: plain -> option)" % session,
                 y=1.01, x=0.01, ha="left")
    return savefig(fig, "tradeoff")


def draw_tradeoff(ax, pts):
    for c in sort_configs(pts):
        col, mk, ls, al = style(c)
        ax.scatter([pts[c][0]], [pts[c][1]], color=col, marker=mk, s=30, alpha=al, label=c,
                   zorder=3, facecolors=col if ls == "-" else "none", edgecolors=col)
        pol, opts, cp = S.parse_config(c)
        if opts and opts[-1] in ("cap", "promote") and pol in pts:
            ax.annotate("", xy=pts[c], xytext=pts[pol],
                        arrowprops={"arrowstyle": "->", "color": col, "lw": 0.9,
                                    "linestyle": "dashdot" if opts[-1] == "cap" else "dotted"})


def stolen_by_class(wd, variant, config, rho=0.9):
    """{class: (threads stolen %, packets stolen %)}, request-weighted over
    the class's kinds, median of repeats."""
    sp = wd.spec(variant)
    out = {}
    for cls, ks in S.kinds_by_class(sp).items():
        per = defaultdict(lambda: [0.0, 0.0, 0.0])
        for k in ks:
            for x in wd.seg_ix.get((variant, config, "sweep", rho, "kind:" + k, "mean"), []):
                n = fnum(x.get("n")) or 0
                a = per[x["repeat"]]
                a[0] += n
                a[1] += n * (fnum(x.get("stolen")) or 0)
                a[2] += n * (fnum(x.get("pktstolen")) or 0)
        th = med([a[1] / a[0] for a in per.values() if a[0]])
        pk = med([a[2] / a[0] for a in per.values() if a[0]])
        if th is not None:
            out[cls] = (th, pk)
    return out


def knees_all(wd):
    """{variant: knee result dict} for the overhead workload."""
    out = {}
    for v in wd.variants:
        r = knee_variant(wd, v)
        if r:
            out[v] = r
    return out


def fig_scaling(session, wds, verdicts):
    """F9: SLO-load and favoured p99 against cores; stolen work per class;
    knee per core."""
    rows = []
    for w in ("class", "mixed"):
        if w in wds and any((w, CORES_VARIANTS[c]) in verdicts for c in CORES_VARIANTS):
            rows.append(w)
    kn = knees_all(wds["overhead"]) if "overhead" in wds else {}
    if not rows and not kn:
        return None
    ncols = 4
    fig, axes = plt.subplots(max(1, len(rows)), ncols, figsize=(3.3 * ncols, 2.9 * max(1, len(rows))),
                             squeeze=False)
    lines = ["# Scaling, session %s" % session, ""]
    for i, w in enumerate(rows):
        wd = wds[w]
        cfgs = sort_configs({c for cores, v in CORES_VARIANTS.items() if (w, v) in verdicts
                             for c in verdicts[(w, v)].sl})
        ax = axes[i][0]
        axes_style(ax)
        lines += ["## %s: SLO-load against cores" % w, "",
                  "| config | " + " | ".join("%d" % c for c in CORES_VARIANTS) + " |",
                  "|---|" + "---|" * len(CORES_VARIANTS)]
        for c in cfgs:
            xs, ys = [], []
            for cores, v in CORES_VARIANTS.items():
                V = verdicts.get((w, v))
                if V and c in V.sl:
                    xs.append(cores)
                    ys.append(V.median(c))
            if xs:
                col, mk, ls, al = style(c)
                ax.plot(xs, ys, color=col, marker=mk, linestyle=ls, alpha=al, label=c)
                lines.append("| %s | %s |" % (c, " | ".join(
                    fmt(ys[xs.index(k)], "%.2f") if k in xs else "-" for k in CORES_VARIANTS)))
        lines.append("")
        ax.set_title("%s: SLO-load" % w, loc="left")
        ax.set_xticks(list(CORES_VARIANTS))
        ax = axes[i][1]
        axes_style(ax)
        for c in cfgs:
            xs, ys = [], []
            for cores, v in CORES_VARIANTS.items():
                if v not in wd.variants:
                    continue
                fav = S.favoured(wd.spec(v))
                vals = [med(list(kind_metric(wd, v, c, k, 0.9, "p99").values())) for k in fav]
                vals = [x for x in vals if x is not None and not math.isinf(x)]
                if vals:
                    xs.append(cores)
                    ys.append(max(vals))
            if xs:
                col, mk, ls, al = style(c)
                ax.plot(xs, ys, color=col, marker=mk, linestyle=ls, alpha=al, label=c)
        ax.set_title("%s: favoured p99 at rho 0.9 (us)" % w, loc="left")
        ax.set_xticks(list(CORES_VARIANTS))
        ax = axes[i][2]
        axes_style(ax)
        lines += ["## %s: stolen work per class at rho 0.9 (threads / packets, %%)" % w, ""]
        for c in [x for x in cfgs if S.parse_config(x)[0] in ("fifo", "hinted") and
                  not S.parse_config(x)[1]]:
            for cls in CLASS_ORDER:
                xs, th, pk = [], [], []
                for cores, v in CORES_VARIANTS.items():
                    if v in wd.variants:
                        s = stolen_by_class(wd, v, c).get(cls)
                        if s:
                            xs.append(cores)
                            th.append(s[0])
                            pk.append(s[1])
                if xs:
                    col, mk, ls, al = style(c)
                    ax.plot(xs, th, color=col, marker=mk, alpha=[1, 0.7, 0.45][CLASS_ORDER.index(cls)],
                            linestyle="-", label="%s %s threads" % (c, cls))
                    ax.plot(xs, pk, color=col, marker=mk, alpha=[1, 0.7, 0.45][CLASS_ORDER.index(cls)],
                            linestyle=":", label="%s %s packets" % (c, cls))
                    lines.append("- %s %s: %s" % (c, cls, ", ".join(
                        "%d cores %.1f / %.1f" % (x, a, b) for x, a, b in zip(xs, th, pk))))
        lines.append("")
        ax.set_title("%s: stolen threads (solid) / packets (dotted), %%" % w, loc="left", fontsize=7.5)
        if ax.get_lines():
            ax.legend(fontsize=5.5, frameon=False, ncol=2)
        ax.set_xticks(list(CORES_VARIANTS))
        axes[i][3].axis("off")
    ax = axes[0][3]
    ax.axis("on")
    axes_style(ax)
    if kn:
        lines += ["## Overhead knee per core", "", "| config | cores | knee | per core |",
                  "|---|---|---|---|"]
        per = defaultdict(list)
        for v, res in sorted(kn.items(), key=lambda kv: variant_key(kv[0])):
            if v not in ("base", "cores4", "cores6", "cores8"):
                continue
            for c, k in sorted(res["knees"].items()):
                if k["knee"] is not None and S.parse_config(c)[2] == "":
                    per[c].append((res["cores"], k["knee"] / res["cores"]))
                    lines.append("| %s | %d | %.0f | %.0f |" % (c, res["cores"], k["knee"],
                                                                k["knee"] / res["cores"]))
        for c in sort_configs(per):
            pts = sorted(per[c])
            col, mk, ls, al = style(c)
            ax.plot([p[0] for p in pts], [p[1] / 1e3 for p in pts], color=col, marker=mk,
                    linestyle=ls, alpha=al, label=c)
        lines.append("")
    ax.set_title("overhead: knee per core (k req/s)", loc="left")
    ax.set_xticks(list(CORES_VARIANTS))
    for a in np.ravel(axes):
        if a.axison:
            a.set_xlabel("server cores")
    legend(fig, [a for i, row in enumerate(axes) for j, a in enumerate(row) if j != 2])
    fig.suptitle("Scaling, session %s" % session, y=1.01, x=0.01, ha="left")
    write(os.path.join(OUT, "scaling.md"), lines)
    return savefig(fig, "scaling")


def fig_skew(session, wds, verdicts):
    """Skewed against balanced class: SLO-load, and the observed RX split."""
    wd = wds.get("class")
    if wd is None or "skew" not in wd.variants:
        return None
    Vs, Vb = verdicts.get(("class", "skew")), verdicts.get(("class", "base"))
    fig, axes = plt.subplots(1, 2, figsize=(8.5, 3.0))
    ax = axes[0]
    axes_style(ax)
    cs = sort_configs(set(Vs.sl) if Vs else set())
    for y, c in enumerate(cs):
        col, mk, ls, al = style(c)
        if Vb and c in Vb.sl:
            ax.scatter(list(values(Vb.sl[c]).values()), [y - 0.12] * len(Vb.sl[c]), color=col,
                       marker=mk, alpha=0.35, s=16)
        ax.scatter(list(values(Vs.sl[c]).values()), [y + 0.12] * len(Vs.sl[c]), color=col,
                   marker=mk, s=16)
    ax.set_yticks(range(len(cs)), cs)
    ax.invert_yaxis()
    ax.set_xlabel("SLO-load (faint: balanced, solid: skewed)")
    ax = axes[1]
    axes_style(ax)
    sp = wd.spec("skew")
    tgt = sp.get("skew", [])
    sh = rx_shares(wd, "skew")
    ks = list(range(max(len(tgt), len(sh))))
    ax.bar([k - 0.2 for k in ks], [tgt[k] if k < len(tgt) else 0 for k in ks], width=0.4,
           color="#c9c8c0", label="target")
    ax.bar([k + 0.2 for k in ks], [sh.get(k, 0) for k in ks], width=0.4, color="#2a78d6",
           label="observed")
    ax.set_xticks(ks, ["k%d" % k for k in ks])
    ax.set_title("share of requests per server RX kthread", loc="left")
    ax.legend(frameon=False)
    fig.suptitle("class, skewed load, session %s" % session, y=1.01, x=0.01, ha="left")
    return savefig(fig, "skew")


# ---- the overhead knee ----------------------------------------------------

def knee_variant(wd, variant):
    """Stage 1 F, stage 2 passes, knee, logistic point per configuration."""
    sp = wd.spec(variant)
    cs = wd.configs(variant, ("knee1", "knee2"))
    if not cs:
        return None
    res = {"cores": sp["server_kthreads"], "knees": {}, "stage1": {}, "passes": {}}
    for c in cs:
        s1 = defaultdict(list)
        for rep, lv in wd.phase_levels(variant, c, "knee1").items():
            for L in lv:
                s1[int(L.load_rps)].append(wd.ev(L)["passed"])
        s2 = defaultdict(list)
        for rep, lv in sorted(wd.phase_levels(variant, c, "knee2").items()):
            for L in lv:
                s2[int(L.load_rps)].append(wd.ev(L)["passed"])
        res["stage1"][c] = dict(s1)
        res["passes"][c] = dict(s2)
        if s2:
            n = max(len(v) for v in s2.values())
            k, cens = RU.knee(dict(s2), need=max(1, n - 1))
            point, ci = RU.logistic_knee(dict(s2))
        else:
            k, cens, point, ci, n = None, "", None, None, 0
        res["knees"][c] = {"knee": k, "censor": cens, "F": RU.first_failing(dict(s1)) if s1 else None,
                           "logistic": point, "ci": ci, "repeats": n}
    fifos = [c for c in cs if S.parse_config(c)[0] == "fifo" and not S.parse_config(c)[1]]
    kf = [res["knees"][c]["knee"] for c in fifos if res["knees"][c]["knee"] is not None]
    res["aa_spread"] = (max(kf) - min(kf)) if len(kf) >= 2 else None
    res["fifo_knee"] = res["knees"].get("fifo", {}).get("knee")
    return res


def knee_report(session, wd):
    kn = knees_all(wd)
    if not kn:
        return None
    lines = ["# overhead: knees, session %s" % session, "",
             "A level passes if every kind is served and p99 <= %s us (10 x stock's light-load "
             "p99). Knee = highest stage-2 level such that it and every level below pass in >= "
             "repeats - 1 repeats. Tie: within the fifo copies' spread (at least one 10 k step); "
             "different: >= 2 steps beyond it. Logistic: 50%% point with a bootstrap 95%% "
             "interval (1000 resamples, seed 0)." % fmt(S.knee_bound_us(wd.cal)), ""]
    for v, res in sorted(kn.items(), key=lambda kv: variant_key(kv[0])):
        spread = res["aa_spread"]
        lines += ["## %s (%d cores)" % (name_of("overhead", v), res["cores"]), "",
                  "A/A spread (fifo copies): %s." % (fmt(spread) if spread is not None else
                                                      "n/a (one fifo copy)"), "",
                  "| config | stage-1 F | knee | per core | vs fifo | logistic 50% (95% CI) |",
                  "|---|---|---|---|---|---|"]
        base_spread = spread if spread is not None else kn.get("base", {}).get("aa_spread")
        for c in sort_configs(res["knees"]):
            k = res["knees"][c]
            vs = ""
            if c != "fifo" and res["fifo_knee"] is not None and k["knee"] is not None:
                vs = "%s (%+.0f)" % (RU.knee_compare(k["knee"], res["fifo_knee"], base_spread),
                                     k["knee"] - res["fifo_knee"])
            lines.append("| %s | %s | %s%s | %s | %s | %s |" % (
                c, fmt(k["F"]), {"<": "< ", ">=": ">= "}.get(k["censor"], ""), fmt(k["knee"]),
                fmt(k["knee"] / res["cores"] if k["knee"] else None), vs,
                "%s (%s)" % (fmt(k["logistic"]), "%s-%s" % (fmt(k["ci"][0]), fmt(k["ci"][1]))
                             if k["ci"] else "-")))
        levels = sorted({l for c in res["passes"] for l in res["passes"][c]})
        if levels:
            lines += ["", "T3: stage-2 passes / repeats", "",
                      "| config | " + " | ".join("%.0fk" % (l / 1e3) for l in levels) + " |",
                      "|---|" + "---|" * len(levels)]
            for c in sort_configs(res["passes"]):
                p = res["passes"][c]
                lines.append("| %s | %s |" % (c, " | ".join(
                    "%d/%d" % (sum(p[l]), len(p[l])) if l in p else "" for l in levels)))
        lines.append("")
    if "3class" in kn and "base" in kn:
        a = kn["3class"]["knees"].get("hinted", {}).get("knee")
        b = kn["base"]["knees"].get("hinted", {}).get("knee")
        lines += ["1 vs 3 classes (hinted): %s vs %s: %s" % (
            fmt(b), fmt(a), RU.knee_compare(a, b, kn["base"]["aa_spread"])), ""]
    write(os.path.join(OUT, "overhead", "knee.md"), lines)
    # F8
    vs = sorted(kn, key=variant_key)
    fig, axes = plt.subplots(1, len(vs), figsize=(3.4 * len(vs), 3.0), squeeze=False)
    for ax, v in zip(axes[0], vs):
        axes_style(ax)
        res = kn[v]
        for c in sort_configs(res["passes"]):
            p = res["passes"][c]
            xs = sorted(p)
            col, mk, ls, al = style(c)
            ax.plot([x / 1e3 for x in xs], [sum(p[x]) / len(p[x]) for x in xs], color=col,
                    marker=mk, linestyle=ls, alpha=al, label=c, markersize=3)
            k = res["knees"][c]["knee"]
            if k:
                ax.axvline(k / 1e3, color=col, alpha=0.4 * al, linewidth=0.8, linestyle=ls)
        ax.set_title("%s (%d cores)" % (name_of("overhead", v), res["cores"]), loc="left")
        ax.set_xlabel("offered load (k req/s)")
        ax.set_ylim(-0.05, 1.05)
    axes[0][0].set_ylabel("share of repeats passing")
    legend(fig, axes)
    fig.suptitle("Overhead knees, session %s (vertical lines: knee)" % session, y=1.01, x=0.01,
                 ha="left")
    savefig(fig, "knees")
    if not QUIET:
        print("\n".join(lines))
    return kn


# ---- pickbench ------------------------------------------------------------

def load_pickbench(path):
    rows = R.read_csv(path)
    for r in rows:
        r["depth"] = int(fnum(r["depth"]))
        r["median_cycles"] = fnum(r["median_cycles"])
        r["p99_cycles"] = fnum(r.get("p99_cycles"))
    return rows


def pickbench(path, name="pickbench"):
    """F7 and a table: cycles per pick against depth (plots/<name>.png,
    OUT/<name>.md)."""
    rows = load_pickbench(path)
    if not rows:
        return None
    cases = sorted({r["case"] for r in rows})
    classes = sorted({r["classes"] for r in rows})
    keys = sorted({r["keys"] for r in rows})
    od = sorted({r["overdue"] for r in rows})
    key_sel = keys[-1] if "distinct" not in keys else "distinct"
    od_sel = "none" if "none" in od else od[0]
    fig, axes = plt.subplots(len(cases), len(classes), figsize=(3.2 * len(classes), 2.7 * len(cases)),
                             squeeze=False, sharey=True)
    for i, case in enumerate(cases):
        for j, cl in enumerate(classes):
            ax = axes[i][j]
            axes_style(ax)
            for c in sort_configs({r["config"] for r in rows}):
                pts = sorted((r["depth"], r["median_cycles"]) for r in rows
                             if r["config"] == c and r["case"] == case and r["classes"] == cl
                             and r["keys"] == key_sel and r["overdue"] == od_sel)
                if pts:
                    col, mk, ls, al = style(c)
                    ax.plot([p[0] for p in pts], [p[1] for p in pts], color=col, marker=mk,
                            linestyle=ls, alpha=al, label=c, markersize=3)
            ax.set_title("%s, %s class(es)" % (case, cl), loc="left")
            ax.set_xscale("log", base=2)
            if i == len(cases) - 1:
                ax.set_xlabel("runqueue depth")
        axes[i][0].set_ylabel("cycles per pick (median)")
    legend(fig, axes)
    fig.suptitle("Pickbench (keys %s, overdue %s)" % (key_sel, od_sel), y=1.01, x=0.01, ha="left")
    savefig(fig, name)
    lines = ["# Pickbench: median cycles per pick at depth 32", "", "Source: pair %s's server" % os.path.basename(path).split("-")[0], "",
             "| config | case | classes | keys | overdue | median | p99 |", "|---|---|---|---|---|---|---|"]
    for r in sorted(rows, key=lambda r: (config_key(r["config"]), r["case"], r["classes"], r["keys"],
                                         r["overdue"], r["depth"])):
        if r["depth"] == max(x["depth"] for x in rows):
            lines.append("| %s | %s | %s | %s | %s | %s | %s |" % (
                r["config"], r["case"], r["classes"], r["keys"], r["overdue"],
                fmt(r["median_cycles"]), fmt(r["p99_cycles"])))
    write(os.path.join(OUT, name + ".md"), lines)
    return rows


def find_pickbench_csvs(session):
    """DATA/<session>/pickbench/*.csv (one per server node), sorted."""
    return sorted(glob.glob(os.path.join(DATA, session, "pickbench", "*.csv")))


# ---- predictions (T5) -----------------------------------------------------

TOL = 0.03   # DESIGN.md 9: predicted levels carry +-0.03


class P:
    """One prediction's evaluation: checks (text, ok or None) and the
    refutation test."""

    def __init__(self, num, text):
        self.num, self.text = num, text
        self.checks = []
        self.refuted = None   # True / False / None (undecidable)
        self.status = None

    def check(self, text, ok):
        self.checks.append((text, ok))
        return ok

    def finish(self):
        if self.status:
            return self
        if self.refuted is True:
            self.status = "refuted"
        elif self.refuted is None and not self.checks:
            self.status = "no data"
        elif self.refuted is None:
            self.status = "inconclusive"
        elif all(ok for _, ok in self.checks if ok is not None):
            self.status = "held"
        else:
            self.status = "held in part"
        return self


def in_range(x, lo, hi):
    return x is not None and lo - TOL - 1e-9 <= x <= hi + TOL + 1e-9


def arrival_order(spec):
    """The plain policies that order this workload by arrival: those in the
    A/A group with fifo (DESIGN.md 5)."""
    for g in spec.get("aa_groups", []):
        if "fifo" in g:
            return [c for c in g if "+" not in c]
    return ["fifo"]


def arrival_group(spec):
    """Every configuration in the A/A group with fifo (options included)."""
    for g in spec.get("aa_groups", []):
        if "fifo" in g:
            return list(g)
    return ["fifo"]


def cores_variant(verdicts, w, cores):
    """The variant holding fifo and hinted on `cores` cores: base for 4, the
    early copy (cores<N>a, DESIGN.md 10 item 4) if run, else the full set."""
    if cores == 4:
        return "base"
    for v in ("cores%da" % cores, "cores%d" % cores):
        x = verdicts.get((w, v))
        if x and "fifo" in x.sl:
            return v
    return "cores%d" % cores


def evaluate_predictions(session, wds, verdicts, kn, pick_rows):
    ps = []
    V = lambda w, v="base": verdicts.get((w, v))  # noqa: E731
    vs = lambda Vx, a, b: Vx.verdict(a, b)[0] if Vx else "n/a"  # noqa: E731

    # P1
    p = P("P1", "class: fifo = edf ~0.66-0.74, short binds; prio = prio_edf = hinted ~0.83-0.90, "
                "batch binds; higher than fifo")
    x = V("class")
    if x and "fifo" in x.sl:
        p.check("fifo = edf: %s" % vs(x, "edf", "fifo"), vs(x, "edf", "fifo") == "tie")
        p.check("fifo median %s in 0.66-0.74 (+-0.03)" % fmt(x.median("fifo"), "%.2f"),
                in_range(x.median("fifo"), 0.66, 0.74))
        p.check("fifo binds: %s" % x.binding("fifo"), x.binding("fifo") == "short")
        for c in ("prio_edf", "hinted"):
            p.check("prio = %s: %s" % (c, vs(x, c, "prio")), vs(x, c, "prio") == "tie")
        ref = False
        for c in ("prio", "prio_edf", "hinted"):
            if c in x.sl:
                p.check("%s median %s in 0.83-0.90" % (c, fmt(x.median(c), "%.2f")),
                        in_range(x.median(c), 0.83, 0.90))
                v = vs(x, c, "fifo")
                p.check("%s vs fifo: %s" % (c, v), v == "higher")
                p.check("%s binds: %s" % (c, x.binding(c)), x.binding(c) == "batch")
                ref = ref or v != "higher" or x.binding(c) != "batch"
        p.refuted = ref
    ps.append(p.finish())

    # P2
    p = P("P2", "class options, each of prio, prio_edf, hinted: +cap ties plain; +promote higher "
                "(~0.88-0.93); batch max at 0.85 <= ~650 us under both (plain above); short p99 "
                "at 0.85 rises <= 20%; edf+cap ties edf and fifo")
    x = V("class")
    wd = wds.get("class")
    if x:
        ref, any_ = False, False
        for base in ("prio", "prio_edf", "hinted"):
            if base not in x.sl:
                continue
            bp = med(list(kind_metric(wd, "base", base, "batch", 0.85, "max").values()))
            if bp is not None:
                p.check("%s batch max at 0.85: %s us > 650" % (base, fmt(bp)), bp > 650)
            for o in ("cap", "promote"):
                c = base + "+" + o
                if c not in x.sl:
                    continue
                any_ = True
                v = vs(x, c, base)
                want = "tie" if o == "cap" else "higher"
                p.check("%s vs %s: %s (predicted %s)" % (c, base, v, want), v == want)
                ref = ref or v == "lower"
                if o == "promote":
                    p.check("%s median %s in 0.88-0.93" % (c, fmt(x.median(c), "%.2f")),
                            in_range(x.median(c), 0.88, 0.93))
                bm = med(list(kind_metric(wd, "base", c, "batch", 0.85, "max").values()))
                if bm is not None:
                    p.check("%s batch max at 0.85: %s us <= 650" % (c, fmt(bm)), bm <= 650)
                    ref = ref or bm > 650
                rr = RU.paired(kind_metric(wd, "base", c, "short", 0.85, "p99"),
                               kind_metric(wd, "base", base, "short", 0.85, "p99"))[1]
                if rr:
                    p.check("%s short p99 / plain at 0.85: %.3f <= 1.2" % (c, med(rr)),
                            med(rr) <= 1.2)
        if "edf+cap" in x.sl:
            any_ = True
            for other in ("edf", "fifo"):
                if other in x.sl:
                    v = vs(x, "edf+cap", other)
                    p.check("edf+cap vs %s: %s" % (other, v), v == "tie")
                    ref = ref or (other == "edf" and v in ("higher", "lower"))
        p.refuted = ref if any_ else None
    ps.append(p.finish())

    # P3
    p = P("P3", "+rx: on every policy that orders a workload by arrival (the A/A group with fifo) "
                "+rx ties plain; on class and mixed, every core count, each +rx ties or is lower "
                "than plain; on duration and -mislabeled hinted+rx ties or is higher")
    ref, any_ = False, False
    for (w, v), x in sorted(verdicts.items()):
        if w not in ("class", "mixed", "deadlines", "duration", "duration-mislabeled"):
            continue
        arrival = arrival_order(x.spec)
        for c in sort_configs(x.sl):
            pol, opts, _ = S.parse_config(c)
            if opts != ["rx"] or pol not in x.sl:
                continue
            vv = vs(x, c, pol)
            if pol in arrival:
                any_ = True
                p.check("%s: %s vs %s %s (arrival order: tie)" % (name_of(w, v), c, pol, vv),
                        vv == "tie")
                ref = ref or vv in ("higher", "lower")
            elif w in ("class", "mixed"):
                any_ = True
                p.check("%s: %s vs %s %s (tie or lower)" % (name_of(w, v), c, pol, vv),
                        vv in ("tie", "lower"))
                ref = ref or vv == "higher"
            elif w in ("duration", "duration-mislabeled") and pol == "hinted":
                p.check("%s: hinted+rx vs hinted %s (tie or higher)" % (name_of(w, v), vv),
                        vv in ("tie", "higher"))
        if w in ("class", "mixed"):
            for c in sort_configs(x.sl):
                pol, opts, _ = S.parse_config(c)
                if opts == ["rx"] and pol in arrival and pol in x.sl:
                    vv = vs(x, c, pol)
                    ref = ref or vv == "higher"
    p.refuted = ref if any_ else None
    ps.append(p.finish())

    # P4
    p = P("P4", "mixed: fifo ~0.66-0.74, tight binds; prio, prio_edf = hinted ~0.83-0.90, tied, "
                "batch binds; edf higher (~0.88-0.95), bulk and batch bind together")
    x = V("mixed")
    if x and "fifo" in x.sl:
        p.check("fifo median %s in 0.66-0.74" % fmt(x.median("fifo"), "%.2f"),
                in_range(x.median("fifo"), 0.66, 0.74))
        p.check("fifo binds: %s" % x.binding("fifo"), x.binding("fifo") == "tight")
        three = [c for c in ("prio", "prio_edf", "hinted") if c in x.sl]
        ref = False
        for i, a in enumerate(three):
            p.check("%s median %s in 0.83-0.90" % (a, fmt(x.median(a), "%.2f")),
                    in_range(x.median(a), 0.83, 0.90))
            p.check("%s binds: %s" % (a, x.binding(a)), x.binding(a) == "batch")
            ref = ref or (x.binding(a) is not None and x.binding(a) != "batch")
            for b in three[i + 1:]:
                v = vs(x, b, a)
                p.check("%s vs %s: %s" % (b, a, v), v == "tie")
                ref = ref or v in ("higher", "lower")
        if "edf" in x.sl:
            p.check("edf median %s in 0.88-0.95" % fmt(x.median("edf"), "%.2f"),
                    in_range(x.median("edf"), 0.88, 0.95))
            p.check("edf binds: %s (bulk or batch)" % x.binding("edf"),
                    x.binding("edf") in ("bulk", "batch"))
            p.check("edf: bulk and batch near their SLOs together: manual (T2)", None)
            if "hinted" in x.sl:
                v = vs(x, "edf", "hinted")
                p.check("edf vs hinted: %s" % v, v == "higher")
                ref = ref or v != "higher"
        p.refuted = ref
    ps.append(p.finish())

    # P5
    p = P("P5", "mixed options: hinted+promote >= prio+promote (tie band), both >= plain; "
                "prio+promote bound by bulk, lower batch and higher bulk p99 at 0.85-0.9; +cap "
                "ties plain but tight's max at 0.9 rises; edf+cap ties edf")
    x, wd = V("mixed"), wds.get("mixed")
    if x and any(c in x.sl for c in ("prio+promote", "hinted+promote", "prio+cap",
                                     "hinted+cap", "edf+cap")):
        ref = False
        for c in ("prio+cap", "prio_edf+cap", "hinted+cap", "prio+promote", "prio_edf+promote",
                  "hinted+promote", "edf+cap"):
            pl = S.plain(c)
            if c in x.sl and pl in x.sl:
                v = vs(x, c, pl)
                want = ("tie",) if "cap" in c else ("tie", "higher")
                p.check("%s vs %s: %s" % (c, pl, v), v in want)
                ref = ref or v == "lower" or (c == "edf+cap" and v == "higher")
        if "prio+promote" in x.sl and "hinted+promote" in x.sl:
            v = vs(x, "prio+promote", "hinted+promote")
            p.check("prio+promote vs hinted+promote: %s (tie or lower)" % v, v in ("tie", "lower"))
            ref = ref or v == "higher"
            p.check("prio+promote binds: %s" % x.binding("prio+promote"),
                    x.binding("prio+promote") == "bulk")
            for rho in (0.85, 0.9):
                for kind, want in (("batch", "lower"), ("bulk", "higher")):
                    vv, rr = RU.paired(kind_metric(wd, "base", "prio+promote", kind, rho, "p99"),
                                       kind_metric(wd, "base", "hinted+promote", kind, rho, "p99"))
                    if rr:
                        p.check("%s p99 prio+promote vs hinted+promote at %.2f: %s"
                                % (kind, rho, vv), vv == want)
        for o in ("cap", "promote"):
            a_, b_ = "prio_edf+" + o, "hinted+" + o
            if a_ in x.sl and b_ in x.sl:
                vv = vs(x, a_, b_)
                p.check("%s = %s: %s (P15)" % (a_, b_, vv), vv == "tie")
        for c in ("prio+cap", "prio_edf+cap", "hinted+cap"):
            if c not in x.sl or not wd:
                continue
            a = med(list(kind_metric(wd, "base", c, "tight", 0.9, "max").values()))
            b = med(list(kind_metric(wd, "base", S.plain(c), "tight", 0.9, "max").values()))
            if a is not None and b is not None:
                p.check("%s tight max at 0.9: %s vs plain %s us (rises)" % (c, fmt(a), fmt(b)),
                        a > b)
        p.refuted = ref
    ps.append(p.finish())

    # P6
    p = P("P6", "deadlines: fifo = prio ~0.73-0.79; prio_edf = hinted = edf ~0.79-0.85, higher; "
                "each of these three with +rx >= 0.88, higher than plain; fifo+rx, prio+rx tie "
                "plain (P3)")
    x = V("deadlines")
    if x and "fifo" in x.sl:
        p.check("fifo = prio: %s" % vs(x, "prio", "fifo"), vs(x, "prio", "fifo") == "tie")
        p.check("fifo median %s in 0.73-0.79" % fmt(x.median("fifo"), "%.2f"),
                in_range(x.median("fifo"), 0.73, 0.79))
        ref = False
        for c in ("prio_edf", "hinted", "edf"):
            if c in x.sl:
                v = vs(x, c, "fifo")
                p.check("%s vs fifo: %s (median %s, 0.79-0.85)" % (c, v, fmt(x.median(c), "%.2f")),
                        v == "higher" and in_range(x.median(c), 0.79, 0.85))
                ref = ref or v != "higher"
            if c + "+rx" in x.sl and c in x.sl:
                v = vs(x, c + "+rx", c)
                m = x.median(c + "+rx")
                p.check("%s+rx median %s >= 0.88, vs %s %s" % (c, fmt(m, "%.2f"), c, v),
                        (m or 0) >= 0.88 - TOL and v == "higher")
                ref = ref or v != "higher"
        for a_, b_ in (("prio_edf", "hinted"), ("prio_edf", "edf"), ("hinted", "edf")):
            if a_ in x.sl and b_ in x.sl:
                v = vs(x, b_, a_)
                p.check("%s = %s: %s" % (a_, b_, v), v == "tie")
        for c in ("fifo", "prio"):
            if c + "+rx" in x.sl and c in x.sl:
                v = vs(x, c + "+rx", c)
                p.check("%s+rx vs %s: %s (tie)" % (c, c, v), v == "tie")
        p.refuted = ref
    ps.append(p.finish())

    # P7
    p = P("P7", "duration: fifo, prio, prio_edf, edf and their +cap/+promote ~0.70-0.76, all "
                "tied; hinted ~0.87-0.93, higher; hinted+cap, hinted+promote tie hinted")
    x = V("duration")
    if x and "hinted" in x.sl:
        ref = False
        for c in arrival_group(x.spec):
            if c in x.sl and c != "fifo":
                v = vs(x, c, "fifo")
                p.check("%s vs fifo: %s (tie)" % (c, v), v == "tie")
        p.check("fifo median %s in 0.70-0.76" % fmt(x.median("fifo"), "%.2f"),
                in_range(x.median("fifo"), 0.70, 0.76))
        v = vs(x, "hinted", "fifo")
        p.check("hinted median %s in 0.87-0.93, vs fifo %s" % (fmt(x.median("hinted"), "%.2f"), v),
                in_range(x.median("hinted"), 0.87, 0.93) and v == "higher")
        ref = ref or (v != "higher" and v != "n/a")
        for c in ("hinted+cap", "hinted+promote"):
            if c in x.sl:
                v = vs(x, c, "hinted")
                p.check("%s vs hinted: %s" % (c, v), v == "tie")
                ref = ref or v in ("higher", "lower")
        p.refuted = ref
    ps.append(p.finish())

    # P8
    p = P("P8", "duration-mislabeled: hinted within 0.03 of duration's, higher than fifo; "
                "hinted+cap, hinted+promote tie hinted; the other policies and options tie fifo")
    x, y = V("duration-mislabeled"), V("duration")
    if x and "hinted" in x.sl and "fifo" in x.sl:
        v = vs(x, "hinted", "fifo")
        p.check("hinted vs fifo: %s" % v, v == "higher")
        ref = v != "higher"
        if y and "hinted" in y.sl:
            d = abs(x.median("hinted") - y.median("hinted"))
            p.check("|hinted - duration's hinted| = %.2f <= 0.03" % d, d <= 0.03 + 1e-9)
        for c in ("hinted+cap", "hinted+promote"):
            if c in x.sl:
                vv = vs(x, c, "hinted")
                p.check("%s vs hinted: %s" % (c, vv), vv == "tie")
                ref = ref or vv in ("higher", "lower")
        for c in arrival_group(x.spec):
            if c in x.sl and c != "fifo":
                vv = vs(x, c, "fifo")
                p.check("%s vs fifo: %s (tie)" % (c, vv), vv == "tie")
        p.refuted = ref
    ps.append(p.finish())

    # P9
    p = P("P9", "no starvation below saturation: every kind served at rho <= 0.9; batch max "
                "under prio, prio_edf, hinted <= 3 x fifo's")
    bad, n = [], 0
    for (w, v) in sorted(verdicts):
        wd = wds[w]
        if v == "overload":
            continue
        sp = wd.spec(v)
        for c in wd.configs(v, ("sweep",)):
            for rho, reps in wd.by_rho(v, c, ("sweep",)).items():
                if rho > 0.9 + 1e-9:
                    continue
                for rep, L in reps.items():
                    for k in S.kind_names(sp):
                        n += 1
                        if L.failed or not RU.served(L.row("kind:" + k)):
                            bad.append("%s %s r%d %.2f %s" % (name_of(w, v), c, rep, rho, k))
    if n:
        p.check("kinds served at rho <= 0.9: %d of %d%s" % (n - len(bad), n,
                ("; not served: " + "; ".join(bad[:8])) if bad else ""), not bad)
        p.refuted = bool(bad)
        wd = wds.get("class")
        if wd and "base" in wd.variants:
            for rho in (0.8, 0.85, 0.9):
                b = med(list(kind_metric(wd, "base", "fifo", "batch", rho, "max").values()))
                for c in ("prio", "prio_edf", "hinted"):
                    a = med(list(kind_metric(wd, "base", c, "batch", rho, "max").values()))
                    if a is not None and b:
                        p.check("class batch max at %.2f: %s %s / fifo %s = %.2f <= 3" % (
                            rho, c, fmt(a), fmt(b), a / b), a / b <= 3)
    ps.append(p.finish())

    # P10
    p = P("P10", "overload: at 1.1-1.3 every configuration's HIGH and LOW served fractions within "
                 "10 points of each other and of fifo's; rq_overflow grows throughout")
    wd = wds.get("class")
    if wd and "overload" in wd.variants:
        ref = None
        for rho in (1.1, 1.2, 1.3):
            f = class_shares(wd, "overload", "fifo", rho, ("overload",))
            for c in wd.configs("overload", ("overload",)):
                sh = class_shares(wd, "overload", c, rho, ("overload",))
                if not sh or "high" not in sh or "low" not in sh:
                    continue
                hi, lo = sh["high"][0], sh["low"][0]
                if hi is None or lo is None:
                    continue
                txt = "%s at %.1f: served HIGH %.3f, LOW %.3f" % (c, rho, hi, lo)
                ok = abs(hi - lo) <= 0.10 + 1e-9
                if c != "fifo" and f.get("high") and f.get("low") and \
                        f["high"][0] is not None and f["low"][0] is not None:
                    txt += " (fifo %.3f, %.3f)" % (f["high"][0], f["low"][0])
                    ok = ok and abs(hi - f["high"][0]) <= 0.10 + 1e-9 and \
                        abs(lo - f["low"][0]) <= 0.10 + 1e-9
                p.check(txt, ok)
                if c in ("prio", "prio_edf", "hinted") and abs(rho - 1.1) < 1e-9:
                    ref = bool(ref) or hi - lo >= 0.10 - 1e-9
                ov = overflow_at(wd, "overload", c, rho, ("overload",))[0]
                p.check("%s at %.1f: rq_overflow %s > 0" % (c, rho, fmt(ov)),
                        None if ov is None else ov > 0)
        p.refuted = ref
    ps.append(p.finish())

    # P11
    p = P("P11", "cores: fifo's SLO-load on class and mixed rises with cores (2: 0.50-0.60; "
                 "8: 0.78-0.88); hinted's paired gain over fifo shrinks 2 -> 8; stolen share rises")
    refs = []
    for w in ("class", "mixed"):
        meds, gains, stol = {}, {}, {}
        wd = wds.get(w)
        for cores in CORES_VARIANTS:
            v = cores_variant(verdicts, w, cores)
            x = V(w, v)
            if x and "fifo" in x.sl:
                meds[cores] = x.median("fifo")
                if "hinted" in x.sl:
                    gains[cores] = med(x.verdict("hinted", "fifo")[1])
                s_ = stolen_by_class(wd, v, "fifo") if wd else {}
                if s_:
                    stol[cores] = statistics.mean(t for t, _ in s_.values())
        if len(meds) < 2:
            continue
        ks = sorted(meds)
        rising = all(meds[a_] < meds[b_] for a_, b_ in zip(ks, ks[1:]))
        p.check("%s fifo medians by cores: %s" % (w, ", ".join("%d: %.2f" % (k, meds[k])
                                                                for k in ks)), rising)
        if 2 in meds:
            p.check("%s 2 cores fifo %.2f in 0.50-0.60" % (w, meds[2]),
                    in_range(meds[2], 0.50, 0.60))
        if 8 in meds:
            p.check("%s 8 cores fifo %.2f in 0.78-0.88" % (w, meds[8]),
                    in_range(meds[8], 0.78, 0.88))
        shrink = None
        if gains.get(2) and gains.get(8):
            shrink = gains[8] < gains[2]
            p.check("%s hinted/fifo gain: %s" % (w, ", ".join("%d: %.3f" % (k, gains[k])
                                                             for k in sorted(gains))), shrink)
        if len(stol) >= 2:
            ks2 = sorted(stol)
            p.check("%s fifo threads stolen at 0.9: %s" % (w, ", ".join(
                "%d: %.1f%%" % (k, stol[k]) for k in ks2)),
                all(stol[a_] < stol[b_] for a_, b_ in zip(ks2, ks2[1:])))
        if not rising or shrink is False:
            refs.append(True)
        else:
            refs.append(False if shrink is not None else None)
    if refs:
        p.refuted = True if True in refs else (None if None in refs else False)
    ps.append(p.finish())

    # P12
    p = P("P12", "skew: every configuration's SLO-load below balanced class; hinted's gain "
                 "smaller; stolen share higher; short p99 higher on the hot core")
    xs, xb = V("class", "skew"), V("class", "base")
    if xs and xb:
        ref = False
        for c in sort_configs(xs.sl):
            if c in xb.sl:
                v, rr = RU.paired(values(xs.sl[c]), values(xb.sl[c]))
                p.check("%s skew vs balanced: %s (%s vs %s)" % (c, v, fmt(xs.median(c), "%.2f"),
                                                               fmt(xb.median(c), "%.2f")), v == "lower")
                ref = ref or v in ("higher", "tie")
        if "hinted" in xs.sl and "fifo" in xs.sl and "hinted" in xb.sl and "fifo" in xb.sl:
            gs, gb = med(xs.verdict("hinted", "fifo")[1]), med(xb.verdict("hinted", "fifo")[1])
            if gs and gb:
                p.check("hinted/fifo gain skewed %.3f < balanced %.3f" % (gs, gb), gs < gb)
        wd = wds["class"]
        a, b = stolen_by_class(wd, "skew", "fifo"), stolen_by_class(wd, "base", "fifo")
        if a and b:
            sa, sb = statistics.mean(t for t, _ in a.values()), statistics.mean(t for t, _ in b.values())
            p.check("fifo threads stolen at 0.9: skewed %.1f%% > balanced %.1f%%" % (sa, sb), sa > sb)
        p.check("short p99 on the hot core: manual (needs per-core latency)", None)
        p.refuted = ref
    ps.append(p.finish())

    # P13
    p = P("P13", "overhead, per core count: stock > fifo by >= 2 steps; prio, hinted >= 0.95 x "
                 "fifo; options >= 0.95 x hinted; 3 classes tie 1; knee per core within 10% "
                 "from 2 to 8 cores (or a client bound)")
    if kn and "base" in kn:
        ref = False
        aa = kn["base"]["aa_spread"]
        for v in sorted(kn, key=variant_key):
            if v == "3class":
                continue
            K = {c: k["knee"] for c, k in kn[v]["knees"].items()}
            lab = "%d cores%s" % (kn[v]["cores"], " (2 us)" if v.endswith("-2us") else "")
            if K.get("stock") and K.get("fifo"):
                ok = (K["stock"] - K["fifo"] >= 2 * S.KNEE_STAGE2_STEP and
                      RU.knee_compare(K["stock"], K["fifo"], aa) == "different")
                p.check("%s: stock %s vs fifo %s (A/A spread %s)" % (
                    lab, fmt(K["stock"]), fmt(K["fifo"]), fmt(aa)), ok)
                ref = ref or not ok
            for c in ("prio", "hinted"):
                if K.get(c) and K.get("fifo"):
                    ok = K[c] >= 0.95 * K["fifo"]
                    p.check("%s: %s %s >= 0.95 x fifo %s" % (lab, c, fmt(K[c]), fmt(K["fifo"])),
                            ok)
                    ref = ref or not ok
            for c in ("hinted+cap", "hinted+promote"):
                if K.get(c) and K.get("hinted"):
                    ok = K[c] >= 0.95 * K["hinted"]
                    p.check("%s: %s %s >= 0.95 x hinted %s" % (lab, c, fmt(K[c]),
                                                               fmt(K["hinted"])), ok)
                    ref = ref or not ok
        if "3class" in kn:
            a_ = kn["3class"]["knees"].get("hinted", {}).get("knee")
            hb = kn["base"]["knees"].get("hinted", {}).get("knee")
            v = RU.knee_compare(a_, hb, aa)
            p.check("3 classes %s vs 1 class %s: %s" % (fmt(a_), fmt(hb), v), v == "tie")
            ref = ref or v == "different"
        for c in ("fifo", "hinted"):
            per = {kn[v]["cores"]: kn[v]["knees"][c]["knee"] / kn[v]["cores"]
                   for v in ("base", "cores4", "cores6", "cores8")
                   if v in kn and kn[v]["knees"].get(c, {}).get("knee")}
            if len(per) >= 2:
                ok = max(per.values()) / min(per.values()) <= 1.10
                p.check("%s knee per core: %s" % (c, ", ".join("%d: %.0f" % (k, per[k])
                                                               for k in sorted(per))), ok)
                ref = ref or not ok
        p.check("client bound (2 us fallback) applies: manual", None)
        p.refuted = ref
    ps.append(p.finish())

    # P14
    p = P("P14", "pickbench: cost linear in depth; classes or keys change cycles by <= 30%; "
                 "+cap/+promote <= 1.4 x hinted at depth 32")
    if pick_rows:
        ref = False
        groups = defaultdict(list)
        for r in pick_rows:
            groups[(r["config"], r["case"], r["classes"], r["keys"], r["overdue"])].append(
                (r["depth"], r["median_cycles"]))
        worst = 1.0
        for g, pts in sorted(groups.items()):
            if len(pts) >= 3:
                x = np.array([a for a, _ in pts], float)
                y = np.array([b for _, b in pts], float)
                A = np.vstack([x, np.ones_like(x)]).T
                sol, res, _, _ = np.linalg.lstsq(A, y, rcond=None)
                ss = float(((y - y.mean()) ** 2).sum())
                r2 = 1 - float(((A @ sol - y) ** 2).sum()) / ss if ss else 1.0
                worst = min(worst, r2)
        p.check("linear in depth: worst R^2 %.3f >= 0.9" % worst, worst >= 0.9)
        dmax = max(r["depth"] for r in pick_rows)
        spread = defaultdict(list)
        for r in pick_rows:
            if r["depth"] == dmax and r["overdue"] in ("none", "0", ""):
                spread[(r["config"], r["case"])].append(r["median_cycles"])
        sp = max((max(v) / min(v) for v in spread.values() if min(v) > 0), default=1.0)
        p.check("classes/keys effect at depth %d: max/min %.2f <= 1.30" % (dmax, sp), sp <= 1.30)
        ref = ref or sp > 1.30
        for o in ("hinted+cap", "hinted+promote"):
            ratios = []
            for r in pick_rows:
                if r["config"] == o and r["depth"] == dmax:
                    h = [q["median_cycles"] for q in pick_rows if q["config"] == "hinted" and
                         q["depth"] == dmax and q["case"] == r["case"] and
                         q["classes"] == r["classes"] and q["keys"] == r["keys"]]
                    if h and h[0]:
                        ratios.append(r["median_cycles"] / h[0])
            if ratios:
                p.check("%s / hinted at depth %d: up to %.2f <= 1.4" % (o, dmax, max(ratios)),
                        max(ratios) <= 1.4)
                ref = ref or max(ratios) > 1.4
        p.refuted = ref
    ps.append(p.finish())

    # P15
    p = P("P15", "A/A: no pair within an A/A group (DESIGN.md 5) is called different; nor the "
                 "copies of fifo and hinted on cores 2 and 8, nor the 2-core knee's fifo copies")
    any_, ref = False, False
    for (w, v), x in sorted(verdicts.items()):
        for m, a, b, vv, rr in x.aa:
            if m != "SLO-load":
                continue
            any_ = True
            p.check("%s %s = %s: %s" % (name_of(w, v), a, b, vv), vv not in ("higher", "lower"))
            ref = ref or vv in ("higher", "lower")
        cp = x.spec.get("aa_copies")
        y = verdicts.get((w, cp["variant"])) if cp else None
        if y:
            for c in cp["configs"]:
                if c in x.sl and c in y.sl:
                    vv, rr = RU.paired(values(x.sl[c]), values(y.sl[c]))
                    if vv == "n/a":
                        continue
                    any_ = True
                    p.check("%s %s = %s %s (copies, across pairs and days): %s" % (
                        name_of(w, v), c, name_of(w, cp["variant"]), c, vv),
                        vv not in ("higher", "lower"))
                    ref = ref or vv in ("higher", "lower")
    if kn:
        for v, res in sorted(kn.items()):
            if res["aa_spread"] is not None:
                any_ = True
                p.check("%s fifo copies' knee spread: %s" % (name_of("overhead", v),
                                                           fmt(res["aa_spread"])),
                        res["aa_spread"] <= S.KNEE_STAGE2_STEP)
    p.refuted = ref if any_ else None
    ps.append(p.finish())

    lines = ["# Pre-registered predictions, session %s (T5)" % session, "",
             "Evaluated from the data by analyze.py. Status: held / held in part (not refuted, "
             "some descriptive check missed) / refuted (the refutation criterion of DESIGN.md "
             "section 9 is met) / inconclusive / no data. Predicted levels carry +-%.2f. Checks "
             "marked manual need a human." % TOL, "",
             "| # | status | prediction | checks |", "|---|---|---|---|"]
    for p in ps:
        ck = "<br>".join("%s %s" % ({True: "yes", False: "NO", None: "manual"}[ok], t)
                         for t, ok in p.checks) or "-"
        lines.append("| %s | %s | %s | %s |" % (p.num, p.status, p.text, ck))
    write(os.path.join(OUT, "predictions.md"), lines + [""])
    return ps


# ---- model predictions (--predict) ---------------------------------------

EARLIER_CLASS = {"id": "earlier-class", "server_kthreads": 4, "kinds": [
    {"name": "short", "service_us": 5, "weight": 0.8, "hint": "high"},
    {"name": "long", "service_us": 50, "weight": 0.2, "hint": "normal"}]}


def solve_rho(f, target, lo=0.3, hi=0.995):
    """rho at which increasing f(rho) reaches target (bisection)."""
    if f(lo) > target or f(hi) < target:
        return None
    for _ in range(60):
        mid = (lo + hi) / 2
        if f(mid) < target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def predict(cal_path=None, quiet=False):
    cal = load_calibration(None, cal_path)
    lines = ["# Model predictions (lib/queueing.py) against DESIGN.md section 9", "",
             "Handler times: %s%s." % (", ".join("%s us: %.3f" % (k, v) for k, v in sorted(
                 cal["handler_us"].items(), key=lambda kv: float(kv[0]))),
                 " (the earlier round's; no calibration file)" if cal.get("_fallback") else ""),
             "Waits are mean runqueue waits in us: pooled = cores as one M/G/k queue "
             "(Allen-Cunneen), per core = each core its own M/G/1 queue; priority orders split "
             "the same residual by Cobham.", "",
             "## Numbers DESIGN.md states", "",
             "| prediction | quantity | DESIGN.md | model | match |", "|---|---|---|---|---|"]
    res = []
    cls = S.load_workload("class")
    for cores, want in zip((2, 4, 6, 8), (88, 41, 26, 18)):
        sp = dict(cls, server_kthreads=cores)
        got = Q.predictions(sp, cal, 0.9)["fifo"]["short"]
        ok = abs(got - want) <= 0.5
        res.append(("P11", "class fifo wait at rho 0.9, %d cores (pooled)" % cores, "%d" % want,
                    "%.1f" % got, ok))
    mixed = S.load_workload("mixed")
    for pol in ("prio", "prio_edf", "hinted"):
        for rho, want in ((0.8, 37), (0.85, 63), (0.9, 120)):
            got = Q.predictions(mixed, cal, rho)[pol]["batch"]
            res.append(("P4", "mixed batch mean wait under %s at rho %.2f (pooled)" % (pol, rho),
                        "%d" % want, "%.1f" % got, abs(got - want) <= 0.03 * want + 0.5))
    got = Q.predictions(mixed, cal, 0.9)["edf"]["batch"]
    res.append(("P4", "mixed batch mean wait under edf (relative deadlines) at rho 0.90 "
                "(pooled): batch last, as under the class-first orders", "120", "%.1f" % got,
                abs(got - 120) <= 0.03 * 120 + 0.5))
    for pooled, lab, want in ((True, "pooled", 0.83), (False, "per core", 0.82)):
        ref = Q.predictions(EARLIER_CLASS, cal, 0.9, pooled=pooled)["prio"]["long"]
        r = solve_rho(lambda x: Q.predictions(cls, cal, x, pooled=pooled)["prio"]["batch"], ref)
        res.append(("P1", "rho at which class batch's prio wait equals the earlier NORMAL "
                    "kind's at 0.9 (%s; earlier wait %.1f us)" % (lab, ref), "~%.2f" % want,
                    fmt(r, "%.3f"), r is not None and abs(r - want) <= 0.01))
    for r in res:
        lines.append("| %s | %s | %s | %s | %s |" % (r[0], r[1], r[2], r[3], "yes" if r[4] else "NO"))
    lines += ["", "## Mean waits per policy and kind (pooled / per core, us)", ""]
    for w in ("class", "mixed", "deadlines", "duration", "duration-mislabeled"):
        sp = S.load_workload(w)
        ks = S.kind_names(sp)
        lines += ["### %s (%d cores)" % (w, sp["server_kthreads"]), "",
                  "| policy | rho | " + " | ".join(ks) + " |", "|---|---|" + "---|" * len(ks)]
        for pol in ("fifo", "prio", "prio_edf", "hinted", "edf"):
            for rho in (0.8, 0.85, 0.9):
                a = Q.predictions(sp, cal, rho)[pol]
                b = Q.predictions(sp, cal, rho, pooled=False)[pol]
                lines.append("| %s | %.2f | %s |" % (pol, rho, " | ".join(
                    "%.1f / %.1f" % (a[k], b[k]) for k in ks)))
        lines.append("")
    write(os.path.join(OUT, "model-predictions.md"), lines)
    if not quiet:
        print("\n".join(lines))
    return res


def simulate(workloads=None, cal_path=None, n=None, quiet=False):
    """results/model-sim.md (lib/sim_report.py)."""
    cal = load_calibration(None, cal_path)
    for w in workloads or []:
        if w not in SIMR.WORKLOADS:
            sys.exit("--simulate: no simulation for %s (has: %s)" % (w, ", ".join(SIMR.WORKLOADS)))
    lines, checks = SIMR.report(workloads or None, cal, n or SIM.N_REQUESTS,
                                os.path.join(OUT, "model-sim.md"))
    if not quiet:
        print("\n".join(lines))
    return checks


# ---- driver ---------------------------------------------------------------

def analyze_session(session, workloads=None, pick_csv=None):
    wds = load_all(session, workloads)
    if not wds:
        sys.exit("no %s/<workload>/ under %s" % (session, DATA))
    verdicts = {}
    for w, wd in wds.items():
        for v in wd.variants:
            if wd.configs(v, ("search",)) or wd.configs(v, ("sweep", "overload")):
                V = guarded("%s tables" % name_of(w, v), workload_tables, wd, v)
                if V is not None:
                    verdicts[(w, v)] = V
                for fn in (fig_latency, fig_waits, fig_classes, fig_split, fig_price):
                    guarded("%s %s" % (name_of(w, v), fn.__name__), fn, wd, v)
    guarded("scorecard", scorecard, session, wds, verdicts)
    guarded("tradeoff", fig_tradeoff, session, wds)
    guarded("scaling", fig_scaling, session, wds, verdicts)
    guarded("skew", fig_skew, session, wds, verdicts)
    kn = guarded("knees", knee_report, session, wds["overhead"]) if "overhead" in wds else None
    csvs = [pick_csv] if pick_csv else find_pickbench_csvs(session)
    pick_rows = guarded("pickbench", pickbench, csvs[0]) if csvs else None
    for c in csvs[1:]:
        guarded("pickbench %s" % c, pickbench, c,
                "pickbench-" + os.path.splitext(os.path.basename(c))[0])
    ps = guarded("predictions", evaluate_predictions, session, wds, verdicts, kn, pick_rows)
    for w, wd in wds.items():
        for x in wd.warnings:
            print("WARNING:", x)
    for n in NOTES:
        print("note:", n)
    if ps:
        print("predictions: " + ", ".join("%s %s" % (p.num, p.status) for p in ps))
    return wds, verdicts, kn, ps


def session_calibration(session):
    """The calibration copied into DATA/<session>/ (calibration-<hw>.json)."""
    c = sorted(glob.glob(os.path.join(DATA, session, "calibration-*.json"))) if session else []
    return c[0] if c else None


def main(argv=None):
    global DATA, OUT, PLOTS
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("session", nargs="?")
    ap.add_argument("--workload", action="append")
    ap.add_argument("--knee", action="store_true")
    ap.add_argument("--predict", action="store_true")
    ap.add_argument("--simulate", nargs="*", metavar="WORKLOAD")
    ap.add_argument("--sim-n", type=int, help="requests per simulated level (default: those "
                    "arriving in the harness's %d s level)" % S.LEVEL_MEASURE_S)
    ap.add_argument("--cal")
    ap.add_argument("--pickbench", metavar="CSV")
    ap.add_argument("--pickbench-csv")
    ap.add_argument("--data", help="the data directory (default study/data)")
    ap.add_argument("--out", help="the output directory (default study/results/<session>)")
    ap.add_argument("--plots", help="the figures' directory (default OUT/plots)")
    a = ap.parse_args(argv)
    if a.data:
        DATA = a.data
    OUT = a.out or os.path.join(HERE, "results", a.session or "model")
    PLOTS = a.plots or os.path.join(OUT, "plots")
    a.cal = a.cal or session_calibration(a.session)
    if a.predict:
        predict(a.cal)
        return
    if a.simulate is not None:
        simulate(a.simulate, a.cal, a.sim_n)
        return
    if a.pickbench:
        pickbench(a.pickbench)
        return
    if not a.session:
        ap.error("a session is needed")
    if a.knee:
        wd = Workload("overhead", a.session)
        knee_report(a.session, wd)
        for x in NOTES:
            print("note:", x)
        return
    analyze_session(a.session, a.workload, a.pickbench_csv)


if __name__ == "__main__":
    main()
