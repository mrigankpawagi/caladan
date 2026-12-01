"""A small synthetic session in run.py's result schema, for the analysis tests.

write_session(root, session) writes <root>/<session>/<workload>/ (the data layout) for
  class    base (search + sweep), cores2 (search + sweep), overload (overload)
  overhead base (knee1 + knee2: stock, fifo, fifo#2, hinted)
with summary.csv, segments.csv, waits.csv, counters.csv, cells.csv and
meta.json. Latencies are made up so that each configuration's SLO-load is a
chosen value per repeat (TRUTH): the binding kind's p99 = SLO x (rho / L)^6,
the other kinds stay below their SLO. A client-limited first try is injected
in one search (edf, repeat 1, at rho 1.00) to exercise reruns.
"""

import math
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
from lib import results as R  # noqa: E402
from lib import rules as RU  # noqa: E402
from lib import spec as S  # noqa: E402

CAL = {"handler_us": {"1": 1.22, "2": 2.2, "5": 5.225, "10": 10.235, "50": 50.26},
       "iters_per_us": 318.99, "stock_light_p99_us": 7.0}

# (variant, config) -> ([L per repeat], binding kind); L is never a level
TRUTH = {
    ("base", "fifo"): ([0.685, 0.695, 0.675], "short"),
    ("base", "edf"): ([0.725, 0.735, 0.715], "short"),      # A/A pair called different
    ("base", "prio"): ([0.865, 0.875, 0.855], "batch"),
    ("base", "hinted"): ([0.865, 0.875, 0.855], "batch"),
    ("base", "hinted+cap"): ([0.915, 0.925, 0.905], "batch"),  # within the A/A range
    ("base", "hinted+rx"): ([0.845, 0.855, 0.835], "batch"),
    ("cores2", "fifo"): ([0.555, 0.565, 0.545], "short"),
    ("cores2", "hinted"): ([0.755, 0.765, 0.745], "batch"),
    ("skew", "fifo"): ([0.615, 0.625, 0.605], "short"),
    ("skew", "hinted"): ([0.805, 0.815, 0.795], "batch"),
}
KNEE_TRUTH = {"stock": 1360000, "fifo": 1300000, "fifo#2": 1310000, "hinted": 1250000}


def kind_rows(spec, cal, config, rho, L, binding, load_rps, collapse=False, client_limited=False,
              served_frac=None):
    """Group rows of one level: all + kind:<k>."""
    rows = []
    tot_w = sum(k["weight"] for k in spec["kinds"])
    sent_all = ans_all = 0
    worst = 0.0
    for k in spec["kinds"]:
        slo = S.slo_us(spec, k, cal)
        f = (rho / L) ** 6
        p99 = slo * f if k["name"] == binding else slo * 0.6 * f
        p99 = round(p99, 1)
        sent = load_rps * k["weight"] / tot_w * (0.9 if client_limited else 0.995)
        frac = 1.0
        if served_frac is not None:
            frac = served_frac.get(k["name"], 1.0)
        if collapse:
            frac = 0.95
        sent_n = int(sent * 3.6)
        ans_n = int(round(sent_n * frac))
        if frac < 0.99:
            p99 = math.inf
        worst = max(worst, p99)
        sent_all += sent_n
        ans_all += ans_n
        rows.append({"group": "kind:" + k["name"], "sent_rps": int(sent), "resp_rps": int(sent * frac),
                     "dropped": sent_n - ans_n, "sent_n": sent_n, "answered_n": ans_n,
                     "adherence": "-", "p0": round(k["service_us"] + 7, 1),
                     "p50": round(k["service_us"] + 12, 1), "p90": round(p99 * 0.6, 1)
                     if not math.isinf(p99) else "inf",
                     "p99": "inf" if math.isinf(p99) else p99,
                     "p999": "inf" if math.isinf(p99) else round(p99 * 1.3, 1),
                     "p9999": "inf" if math.isinf(p99) else round(p99 * 1.6, 1),
                     "max": round(min(p99, 1e6) * 2 if not math.isinf(p99) else 5e5, 1),
                     "deadline_met": "-", "mean": round(k["service_us"] + 10 + 20 * rho, 2)})
    allrow = {"group": "all", "sent_rps": int(sum(r["sent_rps"] for r in rows)),
              "resp_rps": int(sum(r["resp_rps"] for r in rows)),
              "dropped": sent_all - ans_all, "sent_n": sent_all, "answered_n": ans_all,
              "adherence": 99.9, "p0": 7.0, "p50": 15.0, "p90": 40.0,
              "p99": "inf" if math.isinf(worst) or collapse else worst, "p999": "inf",
              "p9999": "inf", "max": 9e5, "deadline_met": "-", "mean": 30.0}
    return [allrow] + rows


class Writer:
    def __init__(self, root, workload, session, specs):
        self.d = os.path.join(root, session, workload)
        os.makedirs(self.d, exist_ok=True)
        self.workload, self.session, self.specs = workload, session, specs
        self.summary, self.segs, self.waits, self.ctr, self.cells = [], [], [], [], []
        R.save_meta(self.d, {"specs": specs, "calibration": CAL, "session": session})

    def base(self, variant, config, repeat, phase, step, try_, rho, load_rps):
        return {"session": self.session, "workload": self.workload, "variant": variant,
                "config": config, "repeat": repeat, "phase": phase,
                "cell": R.cell_id(phase, variant, config, repeat), "attempt": 1,
                "step": step, "try": try_, "rho": "" if rho is None else rho,
                "load_rps": load_rps, "restarted": 0}

    def level(self, variant, config, repeat, phase, step, try_, rho, load_rps, rows, bound=None):
        sp = self.specs[variant]
        b = self.base(variant, config, repeat, phase, step, try_, rho, load_rps)
        ev = RU.evaluate_level(rows, sp, CAL, load_rps, bound_us=bound)
        for r in rows:
            row = dict(b, **r)
            if r["group"] == "all":
                row.update(failed=int(ev["failed"]), client_limited=int(ev["client_limited"]),
                           collapse=int(ev["collapse"]), level_pass=int(ev["passed"]),
                           binding=ev["binding"] or "")
            self.summary.append(row)
        for k in sp["kinds"]:
            n = 1000
            for part, f in (("mean", 1.0), ("tail99", 5.0)):
                self.segs.append(dict(b, group="kind:" + k["name"], part=part, n=n, lag=-4.0,
                                      **{"in": 11.0 * f, "rq": 3.0 * f * (1 + (rho or 0)),
                                         "svc": float(k["service_us"]), "out": 2.0,
                                         "stolen": 10.0 + 2 * sp["server_kthreads"],
                                         "pktstolen": 30.0 + sp["server_kthreads"],
                                         "tscerr_mean": 0.5, "tscerr_max": 2.0}))
            self.waits.append(dict(b, group="kind:" + k["name"], n=n, rq_p999=50.0 * (rho or 1),
                                   rq_max=100.0 * (rho or 1), svc_p999=k["service_us"] + 1.0,
                                   svc_max=k["service_us"] + 5.0))
        c = dict(b, threads_stolen=100, softirqs_stolen=50, tsc=10 ** 10)
        shares = sp.get("skew") or [1 / sp["server_kthreads"]] * sp["server_kthreads"]
        for i, x in enumerate(shares):
            c["rx_k%d" % i] = int(round(10000 * x))
        self.ctr.append(c)
        return ev

    def cell(self, variant, config, repeat, phase, value="", censor="", binding="", levels=0):
        self.cells.append({"session": self.session, "workload": self.workload, "variant": variant,
                           "config": config, "repeat": repeat, "phase": phase,
                           "cell": R.cell_id(phase, variant, config, repeat), "attempt": 1,
                           "status": "ok", "value": value, "censor": censor,
                           "binding": binding or "", "levels": levels,
                           "started": "2026-12-01T00:00:00", "finished": "2026-12-01T00:01:00",
                           "error": ""})

    def flush(self):
        R.append_csv(os.path.join(self.d, "summary.csv"), self.summary, R.SUMMARY_FIELDS)
        R.append_csv(os.path.join(self.d, "segments.csv"), self.segs, R.BASE_FIELDS)
        R.append_csv(os.path.join(self.d, "waits.csv"), self.waits, R.BASE_FIELDS)
        R.append_csv(os.path.join(self.d, "counters.csv"), self.ctr, R.BASE_FIELDS)
        R.append_csv(os.path.join(self.d, "cells.csv"), self.cells, R.CELL_FIELDS)


def write_class(root, session):
    specs = {v: S.load_workload("class", v) for v in ("base", "cores2", "overload", "skew")}
    w = Writer(root, "class", session, specs)
    for (variant, config), (Ls, binding) in sorted(TRUTH.items()):
        sp = specs[variant]
        for rep, L in enumerate(Ls):
            s = RU.Search()
            step = 0
            injected = False
            while (lvl := s.next()) is not None:
                rho = lvl / 100
                rps = S.rho_to_rps(sp, CAL, rho)
                cl = (config == "edf" and rep == 1 and lvl == 100 and not injected)
                try_ = 1 if (config == "edf" and rep == 1 and lvl == 100 and injected) else 0
                rows = kind_rows(sp, CAL, config, rho, L, binding, rps, client_limited=cl)
                ev = w.level(variant, config, rep, "search", step, try_, rho, rps, rows)
                s.record(lvl, RU.outcome(ev), ev["binding"])
                if cl:
                    injected = True
                else:
                    step += 1
            w.cell(variant, config, rep, "search", "%.2f" % s.rho, s.censor, s.binding, step)
            # the sweep
            for i, rho in enumerate(S.SWEEP_GRID):
                rps = S.rho_to_rps(sp, CAL, rho)
                collapse = config == "fifo" and rho >= 1.0
                rows = kind_rows(sp, CAL, config, rho, L, binding, rps, collapse=collapse)
                w.level(variant, config, rep, "sweep", i, 0, rho, rps, rows)
            w.cell(variant, config, rep, "sweep")
    # overload: strict priority leaves lower classes the remainder
    sp = specs["overload"]
    share = {"short": 0.195, "long": 0.537, "batch": 0.268}
    for config in ("fifo", "prio", "hinted", "hinted+cap"):
        for rep in range(3):
            for i, rho in enumerate(S.OVERLOAD_GRID):
                cap = 1 / rho
                if config == "fifo":
                    fr = {k: cap for k in share}
                else:
                    left = cap - share["short"]
                    fr = {"short": 1.0, "long": min(1.0, left / share["long"])}
                    left -= fr["long"] * share["long"]
                    fr["batch"] = max(0.0, left / share["batch"])
                    if config.endswith("+cap"):
                        fr["batch"] = min(1.0, fr["batch"] + 0.2)
                        fr["long"] = max(0.0, fr["long"] - 0.2 * share["batch"] / share["long"])
                rps = S.rho_to_rps(sp, CAL, rho)
                rows = kind_rows(sp, CAL, config, rho, 2.0, "short", rps, served_frac=fr)
                w.level("overload", config, rep, "overload", i, 0, rho, rps, rows)
            w.cell("overload", config, rep, "overload")
    w.flush()
    return w.d


def write_overhead(root, session):
    sp = S.load_workload("overhead")
    w = Writer(root, "overhead", session, {"base": sp})
    bound = S.knee_bound_us(CAL)

    def rows_for(config, rps, rep):
        ok = rps <= KNEE_TRUTH[config]
        if config == "hinted" and rep == 0 and rps == KNEE_TRUTH[config] - 10000:
            ok = False   # one noisy failure: still 4 of 5
        p = 20.0 if ok else 200.0
        return [{"group": "all", "sent_rps": int(rps * 0.995), "resp_rps": int(rps * 0.995),
                 "dropped": 0, "sent_n": int(rps * 10), "answered_n": int(rps * 10),
                 "adherence": 99.9, "p0": 5, "p50": 8, "p90": 12, "p99": p, "p999": p * 2,
                 "p9999": p * 3, "max": p * 4, "deadline_met": "-", "mean": 9.0},
                {"group": "kind:tiny", "sent_rps": int(rps * 0.995), "resp_rps": int(rps * 0.995),
                 "dropped": 0, "sent_n": int(rps * 10), "answered_n": int(rps * 10),
                 "adherence": "-", "p0": 5, "p50": 8, "p90": 12, "p99": p, "p999": p * 2,
                 "p9999": p * 3, "max": p * 4, "deadline_met": "-", "mean": 9.0}]
    for config in sorted(KNEE_TRUTH):
        passes = {}
        for i, rps in enumerate(RU.stage1_levels(sp)):
            ev = w.level("base", config, 0, "knee1", i, 0, None, rps, rows_for(config, rps, 0), bound)
            passes[rps] = [ev["passed"]]
        w.cell("base", config, 0, "knee1")
        f = RU.first_failing(passes)
        for rep in range(5):
            for i, rps in enumerate(RU.stage2_levels(f)):
                w.level("base", config, rep, "knee2", i, 0, None, rps, rows_for(config, rps, rep), bound)
            w.cell("base", config, rep, "knee2")
    w.flush()
    return w.d


def write_session(root, session="synth"):
    write_class(root, session)
    write_overhead(root, session)
    return root


if __name__ == "__main__":
    print(write_session(sys.argv[1] if len(sys.argv) > 1 else "/tmp/synth-data"))
