#!/usr/bin/env python3
"""Held-out test of the post-hoc two-stage explanation (REPORT.md, "The
queueing explanation").

The send->enqueue stage is taken to be FIFO and the same under every
policy. Its mean (Segments "in", policies without +rx) is tested two ways:

Workloads are named by their display names (v2.DISPLAY maps them to the ids).

1. Two functional forms, both fitted on class only (all policies without +rx,
   every load) and both reported, so the better one's error is optimistic:
     - linear in the per-core residual work R = rho E[S^2] / 2E[S]
     - the Pollaczek-Khinchine wait shape R / (1 - rho)
   Only deadlines has a different service mix, so only deadlines tests the
   form. duration, duration-mislabeled, mixed and cores' 2- and 6-core
   variants share class's mix, and the forms ignore the core count.
2. So for those, the direct test: their measured stage against class's
   measured stage at the same rho. duration, duration-mislabeled and mixed
   run other policies on class's cores and mix (does the stage depend on
   policy?); cores2 and cores6 change only the core count (does it depend
   on core count?).

  ./heldout.py [session]   -> results/heldout-<session>.md (default session: v2)
"""

import csv
import json
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lib.queueing import service_moments  # noqa: E402
from v2 import DISPLAY  # noqa: E402

# the two forms tested: the per-core residual work R, and the P-K FIFO wait
FORMS = {"residual R": lambda rho, es, es2: rho * es2 / (2 * es),
         "P-K wait R/(1-rho)": lambda rho, es, es2: rho * es2 / (2 * es) / (1 - rho)}
HELD_OUT = [("w3-deadlines", None), ("w6-mixed-hints", None), ("w2a-hol-service", None),
            ("w4-wrong-hints", None), ("w5-cores", "cores2"), ("w5-cores", "cores6")]
# the direct comparison with class's measurement: group label -> members
SAME_MIX = [("duration, duration-mislabeled, mixed (other policies, same cores and mix)",
             [("w2a-hol-service", None), ("w4-wrong-hints", None), ("w6-mixed-hints", None)]),
            ("cores, cores2 (2 cores)", [("w5-cores", "cores2")]),
            ("cores, cores6 (6 cores)", [("w5-cores", "cores6")])]


def measured(session, wid, variant=None):
    """(E[S], E[S^2], {rho: mean send->enqueue over policies without +rx
    and repeats}) for one workload."""
    d = os.path.join(HERE, "results", wid, session)
    meta = json.load(open(os.path.join(d, "meta.json")))
    spec = dict(meta["workload"])
    if variant:
        spec.update(spec.get("variants", {}).get(variant, {}))
    _, _, es, es2 = service_moments(spec, meta["calibration"])
    acc = {}
    for r in csv.DictReader(open(os.path.join(d, "segments.csv"))):
        if (variant and r.get("variant") != variant) or r["part"] != "mean":
            continue
        if "+" in r["policy"] or not r["rho"]:
            continue
        acc.setdefault(float(r["rho"]), []).append(float(r["in"]))
    return es, es2, {rho: statistics.mean(v) for rho, v in sorted(acc.items())}


def label(wid, variant):
    return DISPLAY[wid] + (", " + variant if variant else "")


def main():
    session = sys.argv[1] if len(sys.argv) > 1 else "v2"
    data = {(w, v): measured(session, w, v) for w, v in [("w2b-hol-class", None)] + HELD_OUT}
    out = ["# Held-out test of the send->enqueue stage (heldout.py, session %s)" % session, "",
           "Mean send->enqueue (us) over every policy without +rx and every repeat.", ""]
    for fname, form in FORMS.items():
        es, es2, train = data[("w2b-hol-class", None)]
        pts = [(form(rho, es, es2), y) for rho, y in train.items()]
        n = len(pts)
        mx = sum(x for x, _ in pts) / n
        my = sum(y for _, y in pts) / n
        b = sum((x - mx) * (y - my) for x, y in pts) / sum((x - mx) ** 2 for x, _ in pts)
        a = my - b * mx
        out += ["## Form: in = a + b x %s" % fname, "",
                "Fit on class: in = %.2f + %.3f x" % (a, b), "",
                "| held-out | rho | x | predicted in | measured in | error |",
                "|---|---|---|---|---|---|"]
        errs, per = [], {}
        for wid, var in HELD_OUT:
            es, es2, m = data[(wid, var)]
            for rho, y in m.items():
                x = form(rho, es, es2)
                pred = a + b * x
                e = (pred - y) / y
                errs.append(e)
                per.setdefault(label(wid, var), []).append(e)
                out.append("| %s | %.2f | %.1f | %.1f | %.1f | %+.0f%% |" % (
                    label(wid, var), rho, x, pred, y, 100 * e))
        out += ["", "| held-out | median abs error | range |", "|---|---|---|"]
        for g, es_ in per.items():
            out.append("| %s | %.0f%% | %+.0f%% to %+.0f%% |" % (
                g, 100 * statistics.median(abs(e) for e in es_), 100 * min(es_), 100 * max(es_)))
        out += ["", "All %d held-out points: median abs error %.0f%%, max %.0f%%." % (
            len(errs), 100 * statistics.median(abs(e) for e in errs),
            100 * max(abs(e) for e in errs)), ""]

    _, _, base = data[("w2b-hol-class", None)]
    out += ["## Direct test: measured against class's measurement at the same rho", "",
            "difference = (measured - class's) / class's.", "",
            "| group | rho | measured | class | difference |", "|---|---|---|---|---|"]
    summary = []
    for g, members in SAME_MIX:
        diffs = []
        for wid, var in members:
            for rho, y in data[(wid, var)][2].items():
                d = (y - base[rho]) / base[rho]
                diffs.append(d)
                out.append("| %s | %.2f | %.1f | %.1f | %+.1f%% |" % (
                    label(wid, var), rho, y, base[rho], 100 * d))
        summary.append("| %s | %d | %.1f%% | %+.1f%% to %+.1f%% |" % (
            g, len(diffs), 100 * statistics.median(abs(d) for d in diffs),
            100 * min(diffs), 100 * max(diffs)))
    out += ["", "| group | points | median abs difference | range |", "|---|---|---|---|"]
    out += summary
    path = os.path.join(HERE, "results", "heldout-%s.md" % session)
    with open(path, "w") as f:
        f.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
