"""results/model-sim.md: the simulation of lib/sim.py against the numbers
DESIGN.md section 9 states (./analyze.py --simulate [workload ...]).

For every workload variant (pooled cores; the skewed variant and its
balanced reference also per core with stealing) and every configuration the
harness runs, it finds the SLO-load by the harness's bisection and pass rule,
for 3 seeds and a network path of 15 and 25 us; it also gives each kind's
p99, mean and max latency (path 20 us) and runqueue wait at rho 0.8, 0.85
and 0.9, and each class's served fraction in overload. Then it lists, for
each number DESIGN.md cites, the design's value, the simulation's and
whether they match.

Match rule: an SLO-load matches if the median over seeds and paths lies in
the design's range widened by 0.01 (one search step); a "tie" if the paired
rule (5%) over seeds x paths calls it a tie; other quantities as stated in
the row. +rx is not modelled (packet processing is outside the model).
"""

import os
import statistics
from collections import Counter

from . import rules as RU
from . import sim
from . import spec as S

LEVELS = (0.8, 0.85, 0.9)
OVERLOAD = (1.0, 1.1, 1.2, 1.3)
TABLE_PATH = 20.0
WORKLOADS = ["class", "mixed", "deadlines", "duration", "duration-mislabeled"]


def modelled(config):
    return "rx" not in S.parse_config(config)[1]


def plan(workloads):
    """[(spec, mode, shares)]: the variants simulated."""
    out = []
    for w in workloads:
        base = S.load_workload(w)
        for v in base["variant_names"]:
            sp = S.load_workload(w, v)
            if "search" not in sp["phases"]:
                continue
            if sp.get("skew"):
                out.append((sp, "percore", tuple(sp["skew"])))
                out.append((dict(sp, variant="skew-balanced"), "percore", None))
            else:
                out.append((sp, "pooled", None))
    return out


class SimData:
    def __init__(self, workloads, cal, n, procs=None):
        self.cal, self.n = cal, n
        self.variants = plan(workloads)
        jobs = []
        for sp, mode, shares in self.variants:
            for c in sp["configs"]:
                if modelled(c):
                    for seed in sim.SEEDS:
                        jobs.append((sp, c, seed, n, cal, mode, shares))
        self.slo = sim.run_jobs(sim._slo_job, jobs, procs)
        ljobs = []
        for sp, mode, shares in self.variants:
            if sp["variant"] not in ("base", "skew", "skew-balanced"):
                continue
            for c in sp["configs"]:
                if modelled(c):
                    for rho in LEVELS:
                        for seed in sim.SEEDS:
                            ljobs.append((sp, c, rho, seed, n, cal, mode, shares))
        self.overload_spec = None
        if "class" in workloads:
            ov = S.load_workload("class", "overload")
            self.overload_spec = ov
            for c in ov["configs"]:
                for rho in OVERLOAD:
                    for seed in sim.SEEDS:
                        ljobs.append((ov, c, rho, seed, n, cal, "pooled", None))
        self.lv = sim.run_jobs(sim._level_job, ljobs, procs)

    def find(self, w, v):
        for sp, mode, shares in self.variants:
            if sp["id"] == w and sp["variant"] == v:
                return sp, mode, shares
        return None, None, None

    # -- SLO-loads --
    def slo_values(self, w, v, c):
        """{(seed, path): value} or {} if not simulated."""
        sp, mode, shares = self.find(w, v)
        if sp is None:
            return {}
        out = {}
        for seed in sim.SEEDS:
            key = (sp["id"], sp["variant"], sp["server_kthreads"], c, seed, mode, tuple(shares or ()))
            if key in self.slo:
                for p, (val, censor, binding) in self.slo[key].items():
                    out[(seed, p)] = (val, censor, binding)
        return out

    def median(self, w, v, c):
        vals = [x[0] for x in self.slo_values(w, v, c).values() if x[0] is not None]
        return statistics.median(vals) if vals else None

    def spread(self, w, v, c):
        vals = [x[0] for x in self.slo_values(w, v, c).values() if x[0] is not None]
        return (min(vals), max(vals)) if vals else (None, None)

    def binding(self, w, v, c):
        b = [x[2] for x in self.slo_values(w, v, c).values() if x[2]]
        return Counter(b).most_common(1)[0][0] if b else None

    def label(self, w, v, c):
        m = self.median(w, v, c)
        if m is None:
            return "-"
        lo, hi = self.spread(w, v, c)
        cens = {x[1] for x in self.slo_values(w, v, c).values() if x[1]}
        s = "%.2f [%.2f-%.2f]" % (m, lo, hi)
        if cens:
            s += " (%s)" % ",".join(sorted(cens))
        return s

    def paired(self, w, v, a, b, v2=None):
        """Paired rule over seeds x paths: a in variant v against b in v2 (or v)."""
        xa = {k: x[0] for k, x in self.slo_values(w, v, a).items()}
        xb = {k: x[0] for k, x in self.slo_values(w, v2 or v, b).items()}
        return RU.paired(xa, xb)

    # -- fixed levels --
    def level(self, w, v, c, rho, seed):
        sp, mode, shares = self.find(w, v) if v != "overload" else (self.overload_spec, "pooled", None)
        if sp is None:
            return None
        key = (sp["id"], sp["variant"], sp["server_kthreads"], c, round(rho, 4), seed, mode,
               tuple(shares or ()))
        return self.lv.get(key)

    def kstat(self, w, v, c, rho, kind, field, path=TABLE_PATH):
        """Median over seeds of one kind's statistic (latencies with `path`)."""
        xs = []
        for seed in sim.SEEDS:
            r = self.level(w, v, c, rho, seed)
            if r and kind in r["kinds"]:
                st = sim.with_path(r["kinds"][kind], path) if not field.startswith("wait") \
                    and field not in ("sent", "answered") else r["kinds"][kind]
                xs.append(st[field])
        return statistics.median(xs) if xs else None

    def served(self, c, rho, cls):
        """Overload: median over seeds of the class's answered / sent."""
        sp = self.overload_spec
        names = [k["name"] for k in sp["kinds"] if S.hint_fields(k)[0] == cls]
        xs = []
        for seed in sim.SEEDS:
            r = self.level("class", "overload", c, rho, seed)
            if r:
                s = sum(r["kinds"][n]["sent"] for n in names)
                a = sum(r["kinds"][n]["answered"] for n in names)
                xs.append(a / s if s else None)
        xs = [x for x in xs if x is not None]
        return statistics.median(xs) if xs else None


def f2(x):
    return "-" if x is None else "%.2f" % x


def f0(x):
    return "-" if x is None else ("inf" if x == float("inf") else "%.0f" % x)


def in_rng(x, lo, hi, tol=0.01):
    return x is not None and lo - tol - 1e-9 <= x <= hi + tol + 1e-9


def design_checks(D, workloads):
    """[(prediction, quantity, DESIGN.md, simulation, match)] (match: True,
    False or None = not comparable)."""
    rows = []

    def add(p, q, want, got, ok):
        rows.append((p, q, want, got, ok))

    def slo_row(p, w, v, c, want, lo, hi, what=None):
        m = D.median(w, v, c)
        add(p, what or "%s%s %s SLO-load" % (w, "" if v == "base" else " " + v, c), want,
            D.label(w, v, c), in_rng(m, lo, hi) if m is not None else None)
        return m

    def bind_row(p, w, v, c, want_kinds):
        b = D.binding(w, v, c)
        add(p, "%s%s %s binding kind" % (w, "" if v == "base" else " " + v, c),
            " or ".join(want_kinds), b or "-", b in want_kinds if b else None)

    def tie_row(p, w, v, a, b, want="tie", v2=None, what=None):
        verdict, rr = D.paired(w, v, a, b, v2)
        ok = None if verdict == "n/a" else (verdict == want if want != "not lower"
                                             else verdict != "lower")
        add(p, what or "%s: %s vs %s" % (w, a, b), want, "%s (%s)" % (
            verdict, ", ".join("%.2f" % x for x in rr[:6])), ok)

    if "class" in workloads:
        slo_row("P1", "class", "base", "fifo", "0.66-0.74 (task brief: ~0.74)", 0.66, 0.74)
        bind_row("P1", "class", "base", "fifo", ["short"])
        tie_row("P1", "class", "base", "edf", "fifo", "tie")
        for c in ("prio", "hinted"):
            slo_row("P1/P2", "class", "base", c, "0.83-0.90; simulation 0.84-0.86", 0.84, 0.86)
            bind_row("P1", "class", "base", c, ["batch"])
            tie_row("P1", "class", "base", c, "fifo", "higher")
        tie_row("P1", "class", "base", "hinted", "prio", "tie")
        for c in ("prio+cap", "hinted+cap"):
            slo_row("P2", "class", "base", c, "= plain (simulation: 0.84-0.86, 'same')", 0.84, 0.86)
            tie_row("P2", "class", "base", c, S.plain(c), "tie")
        for c in ("prio+promote", "hinted+promote"):
            slo_row("P2", "class", "base", c, "0.88-0.93; simulation 0.91", 0.91, 0.91)
            tie_row("P2", "class", "base", c, S.plain(c), "higher")
        for c in ("prio", "prio+cap", "prio+promote", "hinted+cap", "hinted+promote"):
            lo = D.kstat("class", "base", c, 0.85, "batch", "max", 15.0)
            hi = D.kstat("class", "base", c, 0.85, "batch", "max", 25.0)
            if hi is None:
                continue
            if "+" in c:
                want, ok = "<= ~650 us", hi <= 650
                if "cap" in c:
                    want, ok = "565-650 us (released at 500, ends >= ~565)", hi <= 650 and lo >= 565
            else:
                want, ok = "> 650 us (plain: above)", lo > 650
            add("P2", "class %s batch max at rho 0.85 (path 15-25 us)" % c, want,
                "%s-%s" % (f0(lo), f0(hi)), ok)
        for c in ("prio+cap", "prio+promote", "hinted+cap", "hinted+promote"):
            a = D.kstat("class", "base", c, 0.85, "short", "p99")
            b = D.kstat("class", "base", S.plain(c), 0.85, "short", "p99")
            if a and b:
                add("P2", "class %s short p99 at 0.85 / plain's" % c, "<= 1.20",
                    "%.2f (%s / %s us)" % (a / b, f0(a), f0(b)), a / b <= 1.2)
        for rho in LEVELS:
            a = D.kstat("class", "base", "prio", rho, "batch", "max")
            b = D.kstat("class", "base", "fifo", rho, "batch", "max")
            if a and b:
                add("P9", "class batch max at %.2f: prio / fifo" % rho, "<= 3",
                    "%.2f (%s / %s us)" % (a / b, f0(a), f0(b)), a / b <= 3)
        bad = []
        for (sp, mode, shares) in D.variants:
            for c in sp["configs"]:
                if not modelled(c) or sp["variant"] not in ("base", "skew", "skew-balanced"):
                    continue
                for rho in LEVELS:
                    for seed in sim.SEEDS:
                        r = D.level(sp["id"], sp["variant"], c, rho, seed)
                        if r:
                            for k, st in r["kinds"].items():
                                if st["sent"] and (st["sent"] - st["answered"]) / st["sent"] > S.SERVED_UNANSWERED:
                                    bad.append("%s/%s %s %.2f %s" % (sp["id"], sp["variant"], c, rho, k))
        add("P9", "every kind served at rho 0.8-0.9 (simulated variants)", "all served",
            "all served" if not bad else "not served: " + "; ".join(sorted(set(bad))[:6]), not bad)
        if D.overload_spec:
            for rho in (1.1, 1.2, 1.3):
                f = {x: D.served("fifo", rho, x) for x in ("high", "low")}
                for c in D.overload_spec["configs"]:
                    h, n_, l_ = (D.served(c, rho, x) for x in ("high", "normal", "low"))
                    if h is None or l_ is None:
                        continue
                    ok = (abs(h - l_) <= 0.10 + 1e-9 and abs(h - f["high"]) <= 0.10 + 1e-9
                          and abs(l_ - f["low"]) <= 0.10 + 1e-9)
                    add("P10", "class overload %s at %.1f: served HIGH / NORMAL / LOW (fifo's "
                        "HIGH / LOW)" % (c, rho),
                        "HIGH, LOW within 0.10 of each other and of fifo's",
                        "%s / %s / %s (%s / %s)" % (f2(h), f2(n_), f2(l_), f2(f["high"]),
                                                    f2(f["low"])), ok)
    if "mixed" in workloads:
        slo_row("P4", "mixed", "base", "fifo", "0.66-0.74", 0.66, 0.74)
        bind_row("P4", "mixed", "base", "fifo", ["tight"])
        for c in ("prio", "prio_edf", "hinted"):
            slo_row("P4", "mixed", "base", c, "0.83-0.90; simulation 0.84-0.86", 0.84, 0.86)
            bind_row("P4", "mixed", "base", c, ["batch"])
        tie_row("P4", "mixed", "base", "prio_edf", "prio", "tie")
        tie_row("P4", "mixed", "base", "hinted", "prio", "tie")
        tie_row("P4", "mixed", "base", "hinted", "prio_edf", "tie")
        slo_row("P4", "mixed", "base", "edf", "0.88-0.95; simulation 0.92", 0.92, 0.92)
        bind_row("P4", "mixed", "base", "edf", ["bulk", "batch"])
        tie_row("P4", "mixed", "base", "edf", "hinted", "higher")
        for rho, want in zip(LEVELS, (37, 63, 120)):
            got = D.kstat("mixed", "base", "prio", rho, "batch", "wait_mean")
            add("P4", "mixed batch mean wait under prio at %.2f (DESIGN: M/G/k model, "
                "lib/queueing.py)" % rho, "%d us" % want, "%s us" % f0(got),
                None if got is None else abs(got - want) <= 0.15 * want)
        slo_row("P5", "mixed", "base", "hinted+promote", "simulation 0.90", 0.90, 0.90)
        slo_row("P5", "mixed", "base", "prio+promote", "simulation 0.87-0.88", 0.87, 0.88)
        tie_row("P5", "mixed", "base", "hinted+promote", "prio+promote", "not lower")
        bind_row("P5", "mixed", "base", "prio+promote", ["bulk"])
        for c in ("prio+promote", "hinted+promote"):
            tie_row("P5", "mixed", "base", c, S.plain(c), "not lower")
        for rho in (0.85, 0.9):
            a = D.kstat("mixed", "base", "prio+promote", rho, "batch", "p99")
            b = D.kstat("mixed", "base", "hinted+promote", rho, "batch", "p99")
            c_ = D.kstat("mixed", "base", "prio+promote", rho, "bulk", "p99")
            d_ = D.kstat("mixed", "base", "hinted+promote", rho, "bulk", "p99")
            if None not in (a, b, c_, d_):
                add("P5", "mixed at %.2f: prio+promote vs hinted+promote, batch p99 and bulk p99"
                    % rho, "batch lower, bulk higher",
                    "batch %s vs %s, bulk %s vs %s us" % (f0(a), f0(b), f0(c_), f0(d_)),
                    a < b and c_ > d_)
        for c in ("prio+cap", "hinted+cap"):
            slo_row("P5", "mixed", "base", c, "= plain", *(lambda m: (m, m))(
                D.median("mixed", "base", S.plain(c)) or 0))
            tie_row("P5", "mixed", "base", c, S.plain(c), "tie")
            a = D.kstat("mixed", "base", c, 0.9, "tight", "max")
            b = D.kstat("mixed", "base", S.plain(c), 0.9, "tight", "max")
            if a and b:
                add("P5", "mixed %s tight max at 0.9 vs plain" % c, "rises",
                    "%s vs %s us" % (f0(a), f0(b)), a > b)
        slo_row("P5", "mixed", "base", "edf+cap", "simulation 0.92 (= edf)", 0.92, 0.92)
        tie_row("P5", "mixed", "base", "edf+cap", "edf", "tie")
    if "deadlines" in workloads:
        tie_row("P6", "deadlines", "base", "prio", "fifo", "tie")
        slo_row("P6", "deadlines", "base", "fifo", "0.73-0.79 (earlier rounds, measured)", 0.73, 0.79)
        for c in ("hinted", "edf"):
            slo_row("P6", "deadlines", "base", c, "0.79-0.85 (earlier rounds, measured)", 0.79, 0.85)
            tie_row("P6", "deadlines", "base", c, "fifo", "higher")
        tie_row("P6", "deadlines", "base", "edf", "hinted", "tie")
        add("P6", "deadlines hinted+rx", ">= 0.88", "not modelled", None)
    if "duration" in workloads:
        slo_row("P7", "duration", "base", "fifo", "0.70-0.76 (earlier: 0.72)", 0.70, 0.76)
        tie_row("P7", "duration", "base", "prio_edf", "fifo", "tie")
        slo_row("P7", "duration", "base", "hinted", "0.87-0.93 (earlier: 0.90)", 0.87, 0.93)
        tie_row("P7", "duration", "base", "hinted", "fifo", "higher")
        for c in ("hinted+cap", "hinted+promote"):
            tie_row("P7", "duration", "base", c, "hinted", "tie")
    if "duration-mislabeled" in workloads and "duration" in workloads:
        a, b = D.median("duration-mislabeled", "base", "hinted"), D.median("duration", "base", "hinted")
        add("P8", "duration-mislabeled hinted - duration's hinted", "within 0.03",
            "%s vs %s" % (f2(a), f2(b)), None if a is None or b is None else abs(a - b) <= 0.03 + 1e-9)
        tie_row("P8", "duration-mislabeled", "base", "hinted", "fifo", "higher")
        for c in ("hinted+cap", "hinted+promote"):
            tie_row("P8", "duration-mislabeled", "base", c, "hinted", "tie")
    for w in ("class", "mixed"):
        if w not in workloads:
            continue
        meds = {}
        for cores, v in ((2, "cores2"), (4, "base"), (6, "cores6"), (8, "cores8")):
            meds[cores] = D.median(w, v, "fifo")
        if meds.get(2) is not None:
            add("P11", "%s fifo SLO-load, 2 cores" % w, "0.50-0.60", D.label(w, "cores2", "fifo"),
                in_rng(meds[2], 0.50, 0.60))
        if meds.get(8) is not None:
            add("P11", "%s fifo SLO-load, 8 cores" % w, "0.78-0.88", D.label(w, "cores8", "fifo"),
                in_rng(meds[8], 0.78, 0.88))
        ks = [k for k in sorted(meds) if meds[k] is not None]
        if len(ks) >= 2:
            add("P11", "%s fifo SLO-load by cores (2, 4, 6, 8)" % w, "rising (earlier class: 0.57, 0.73, 0.79 on 2/4/6)",
                ", ".join("%d: %.2f" % (k, meds[k]) for k in ks),
                all(meds[a] < meds[b] for a, b in zip(ks, ks[1:])))
        gains = {}
        for cores, v in ((2, "cores2"), (4, "base"), (6, "cores6"), (8, "cores8")):
            vv, rr = D.paired(w, v, "hinted", "fifo")
            if rr:
                gains[cores] = statistics.median(rr)
        if 2 in gains and 8 in gains:
            add("P11", "%s hinted/fifo SLO-load gain by cores" % w, "shrinks 2 -> 8",
                ", ".join("%d: %.2f" % (k, gains[k]) for k in sorted(gains)), gains[8] < gains[2])
    if "class" in workloads and D.find("class", "skew")[0] is not None:
        for c in S.load_workload("class", "skew")["configs"]:
            if modelled(c):
                tie_row("P12", "class", "skew", c, c, "lower", v2="skew-balanced",
                        what="class skewed vs balanced (per core, stealing): %s" % c)
        a = D.paired("class", "skew", "hinted", "fifo")[1]
        b = D.paired("class", "skew-balanced", "hinted", "fifo")[1]
        if a and b:
            add("P12", "class hinted/fifo gain, skewed vs balanced (per core)", "smaller when skewed",
                "%.2f vs %.2f" % (statistics.median(a), statistics.median(b)),
                statistics.median(a) < statistics.median(b))
    for sp, mode, shares in D.variants:
        if sp["variant"] == "skew-balanced":
            continue
        for x, y in sp.get("aa_pairs", []):
            if modelled(x) and modelled(y):
                tie_row("P15", sp["id"], sp["variant"], y, x, "tie",
                        what="A/A %s%s: %s = %s" % (sp["id"], "" if sp["variant"] == "base"
                                                     else " " + sp["variant"], x, y))
    return rows


def report(workloads=None, cal=None, n=sim.N_REQUESTS, out_path=None, procs=None):
    workloads = workloads or WORKLOADS
    D = SimData(workloads, cal, n, procs)
    hu = (cal or {}).get("handler_us") or {}
    lines = ["# Simulated predictions (lib/sim.py) against DESIGN.md section 9", "",
             "A deterministic discrete-event simulation: Poisson arrivals, constant service "
             "time per kind (handler times: %s), non-preemptive, the policies and options of "
             "runtime/sched_policy.h (absolute deadlines) over a ring of %d slots per core "
             "(the rest wait in an overflow list admitted in arrival order), a constant "
             "network and receive path of 15 or 25 us added to every latency. Pooled cores "
             "(one shared queue) unless "
             "marked per core (one queue per core, an idle core steals the oldest half of "
             "another's). %s per level (the first %d%% discarded), seeds %s. "
             "SLO-load: the harness's bisection and pass rule (every kind served and meeting "
             "its SLO). +rx is not modelled." % (
                 ", ".join("%s us: %s" % (k, v) for k, v in sorted(hu.items(), key=lambda kv: float(kv[0])))
                 or "nominal", sim.RING_SLOTS, "%d requests" % n if n else
                 "the arrivals of %d s (the harness's measured level)" % S.LEVEL_MEASURE_S,
                 S.DISCARD_PCT, ", ".join(map(str, sim.SEEDS))), "",
             "## DESIGN.md's numbers against the simulation", "",
             "SLO-loads: median [min-max] over seeds and paths. Match: an SLO-load within the "
             "design's range +-0.01; a verdict by the paired rule over seeds x paths; other rows "
             "as stated. **NO** marks a mismatch.", "",
             "| # | quantity | DESIGN.md | simulation | match |", "|---|---|---|---|---|"]
    checks = design_checks(D, workloads)
    for p, q, want, got, ok in checks:
        lines.append("| %s | %s | %s | %s | %s |" % (p, q, want, got,
                                                    {True: "yes", False: "**NO**", None: "-"}[ok]))
    lines += ["", "## SLO-load per configuration", "",
              "Median [min-max] over seeds %s and paths 15 / 25 us; binding kind (majority)." %
              ", ".join(map(str, sim.SEEDS)), ""]
    for sp, mode, shares in D.variants:
        w, v = sp["id"], sp["variant"]
        lines += ["### %s, %s (%d cores, %s%s)" % (w, v, sp["server_kthreads"], mode,
                                                     ", shares %s" % list(shares) if shares else ""),
                  "", "| configuration | path 15 us | path 25 us | SLO-load | binding |",
                  "|---|---|---|---|---|"]
        for c in sp["configs"]:
            if not modelled(c):
                lines.append("| %s | not modelled (= %s) | | | |" % (c, S.plain(c)))
                continue
            vals = D.slo_values(w, v, c)
            per = []
            for p in sim.PATHS_US:
                xs = [vals[(s, p)][0] for s in sim.SEEDS if (s, p) in vals]
                per.append(", ".join(f2(x) for x in xs))
            lines.append("| %s | %s | %s | %s | %s |" % (c, per[0], per[1], D.label(w, v, c),
                                                         D.binding(w, v, c) or "-"))
        lines.append("")
    lines += ["## Per kind at rho 0.8, 0.85, 0.9", "",
              "Median over seeds; latencies with a %.0f us path: p99 / mean / max, and the "
              "runqueue wait mean / max (us)." % TABLE_PATH, ""]
    for sp, mode, shares in D.variants:
        w, v = sp["id"], sp["variant"]
        if v not in ("base",):
            continue
        ks = S.kind_names(sp)
        lines += ["### %s (%s)" % (w, mode), "",
                  "| configuration | rho | " + " | ".join(
                      "%s (SLO %d)" % (k, S.slo_us(sp, kk)) for k, kk in zip(ks, sp["kinds"])) + " |",
                  "|---|---|" + "---|" * len(ks)]
        for c in sp["configs"]:
            if not modelled(c):
                continue
            for rho in LEVELS:
                cells = []
                for k in ks:
                    cells.append("%s / %s / %s; %s / %s" % tuple(
                        f0(D.kstat(w, v, c, rho, k, f)) for f in ("p99", "mean", "max",
                                                                   "wait_mean", "wait_max")))
                lines.append("| %s | %.2f | %s |" % (c, rho, " | ".join(cells)))
        lines.append("")
    if D.overload_spec:
        lines += ["## class, overload: served fraction per class", "",
                  "Answered / sent per class (completed by the last arrival + %.0f us), median "
                  "over seeds; short's p99 (path %.0f us)." % (sim.DRAIN_US, TABLE_PATH), "",
                  "| configuration | rho | HIGH | NORMAL | LOW | short p99 |", "|---|---|---|---|---|---|"]
        for c in D.overload_spec["configs"]:
            for rho in OVERLOAD:
                lines.append("| %s | %.1f | %s | %s | %s | %s |" % (
                    c, rho, f2(D.served(c, rho, "high")), f2(D.served(c, rho, "normal")),
                    f2(D.served(c, rho, "low")), f0(D.kstat("class", "overload", c, rho, "short", "p99"))))
        lines.append("")
    mism = [(p, q, want, got) for p, q, want, got, ok in checks if ok is False]
    lines += ["## Mismatches", ""]
    lines += ["- %s: %s: DESIGN.md %s, simulation %s" % m for m in mism] or ["none"]
    lines.append("")
    if out_path:
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        with open(out_path, "w") as f:
            f.write("\n".join(lines) + "\n")
    return lines, checks
