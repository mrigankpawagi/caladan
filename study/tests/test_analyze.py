"""Tests of analyze.py on a synthetic session (tests/synth.py)."""

import filecmp
import glob
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyze as A  # noqa: E402
import synth  # noqa: E402
from lib import results as R  # noqa: E402


class AnalyzeSynthetic(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="study-analyze-")
        cls.res = os.path.join(cls.tmp, "data")
        cls.out = os.path.join(cls.tmp, "out")
        synth.write_session(cls.res, "synth")
        A.DATA, A.OUT, A.STRICT, A.QUIET = cls.res, cls.out, True, True
        A.PLOTS = os.path.join(cls.tmp, "plots1")
        cls.wds, cls.verdicts, cls.kn, cls.ps = A.analyze_session("synth")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_slo_load_replay_matches_cells(self):
        wd = self.wds["class"]
        self.assertEqual(wd.warnings, [])
        for v in ("base", "cores2"):
            sl = A.slo_loads(wd, v)
            for cell in wd.cells.values():
                if cell["variant"] != v or cell["phase"] != "search":
                    continue
                got = sl[cell["config"]][int(cell["repeat"])]
                self.assertAlmostEqual(got["value"], float(cell["value"]))
                self.assertEqual(got["censor"], cell["censor"])
        # truth: L just above x.xx5 -> the search lands on x.xx
        V = self.verdicts[("class", "base")]
        self.assertEqual([V.sl["fifo"][r]["value"] for r in range(3)], [0.68, 0.69, 0.67])
        self.assertEqual(V.binding("fifo"), "short")
        self.assertEqual(V.binding("prio"), "batch")

    def test_client_limited_rerun_replayed(self):
        wd = self.wds["class"]
        lv = wd.levels[("base", "edf", 1, "search")]
        self.assertTrue(any(L.try_ == 1 and L.rho == 1.0 for L in lv))
        self.assertAlmostEqual(A.slo_loads(wd, "base")["edf"][1]["value"], 0.73)

    def test_paired_verdicts_and_noise(self):
        V = self.verdicts[("class", "base")]
        other, v, rr, noise = V.slo_verdicts[("prio", "vs fifo")]
        self.assertEqual((other, v, noise), ("fifo", "higher", False))
        other, v, rr, noise = V.slo_verdicts[("hinted", "vs rung below")]
        self.assertEqual((other, v), ("prio", "tie"))
        other, v, rr, noise = V.slo_verdicts[("hinted+cap", "vs plain")]
        self.assertEqual((other, v, noise), ("hinted", "higher", True))
        other, v, rr, noise = V.slo_verdicts[("hinted+rx", "vs plain")]
        self.assertEqual((other, v), ("hinted", "tie"))
        aa = {(a, b): v for m, a, b, v, rr in V.aa if m == "SLO-load"}
        self.assertEqual(aa[("prio", "hinted")], "tie")
        self.assertEqual(aa[("fifo", "edf")], "higher")

    def test_knees(self):
        b = self.kn["base"]
        K = {c: k["knee"] for c, k in b["knees"].items()}
        self.assertEqual(K, synth.KNEE_TRUTH)
        self.assertEqual(b["aa_spread"], 10000)
        self.assertEqual(b["knees"]["hinted"]["repeats"], 5)
        self.assertTrue(os.path.exists(os.path.join(self.out, "overhead", "knee.md")))

    def test_skew(self):
        wd = self.wds["class"]
        sh = A.rx_shares(wd, "skew")
        self.assertAlmostEqual(sh[0], 0.4)
        self.assertTrue(os.path.exists(os.path.join(self.tmp, "plots1", "skew.png")))
        p12 = [p for p in self.ps if p.num == "P12"][0]
        self.assertEqual(p12.refuted, False)

    def test_predictions(self):
        st = {p.num: p.status for p in self.ps}
        self.assertEqual(len(st), 15)
        self.assertEqual(st["P13"], "held")
        self.assertEqual(st["P15"], "refuted")      # the synthetic fifo = edf pair differs
        self.assertEqual(st["P9"], "held")
        self.assertEqual(st["P4"], "no data")
        self.assertTrue(os.path.exists(os.path.join(self.out, "predictions.md")))

    def test_tables_written(self):
        d = os.path.join(self.out, "class")
        for f in ("tables.md", "tables-cores2.md", "tables-overload.md"):
            self.assertTrue(os.path.exists(os.path.join(d, f)), f)
        with open(os.path.join(d, "tables.md")) as f:
            t = f.read()
        self.assertIn("**noise-limited**", t)
        self.assertIn("## T2: rho = 0.80", t)

    def test_figures_deterministic(self):
        first = sorted(glob.glob(os.path.join(self.tmp, "plots1", "*.png")))
        names = {os.path.basename(p) for p in first}
        for n in ("class-latency.png", "class-waits.png", "class-classes.png", "class-split.png",
                  "class-price.png", "scorecard.png", "tradeoff.png", "scaling.png", "knees.png"):
            self.assertIn(n, names)
        A.PLOTS = os.path.join(self.tmp, "plots2")
        A.analyze_session("synth")
        for p in first:
            q = os.path.join(self.tmp, "plots2", os.path.basename(p))
            self.assertTrue(filecmp.cmp(p, q, shallow=False), os.path.basename(p))

    def test_missing_data_does_not_crash(self):
        # a session with only part of a workload: no sweep, no cells for some
        d = os.path.join(self.res, "partial", "class")
        os.makedirs(d)
        rows = [r for r in R.read_csv(os.path.join(self.res, "synth", "class", "summary.csv"))
                if r["phase"] == "search" and r["config"] == "fifo"]
        cells = [r for r in R.read_csv(os.path.join(self.res, "synth", "class", "cells.csv"))
                 if r["phase"] == "search" and r["config"] == "fifo"]
        R.append_csv(os.path.join(d, "summary.csv"), rows)
        R.append_csv(os.path.join(d, "cells.csv"), cells)
        A.STRICT, A.OUT = False, os.path.join(self.tmp, "out-partial")
        try:
            A.analyze_session("partial", ["class"])
        finally:
            A.STRICT, A.OUT = True, self.out


class Pickbench(unittest.TestCase):
    def test_pickbench(self):
        tmp = tempfile.mkdtemp(prefix="study-pick-")
        try:
            A.OUT, A.PLOTS, A.STRICT = tmp, tmp, True
            path = os.path.join(tmp, "pick.csv")
            with open(path, "w") as f:
                f.write("config,classes,keys,overdue,depth,case,median_cycles,p99_cycles\n")
                for c, base in (("fifo", 10), ("hinted", 30), ("hinted+cap", 36)):
                    for cl in (1, 2, 3):
                        for keys in ("equal", "distinct"):
                            for case in ("warm", "cold"):
                                for d in (2, 4, 8, 16, 32):
                                    f.write("%s,%d,%s,none,%d,%s,%d,%d\n" % (
                                        c, cl, keys, d, case, base + 3 * d, 2 * (base + 3 * d)))
            rows = A.pickbench(path)
            self.assertTrue(os.path.exists(os.path.join(tmp, "pickbench.png")))
            p = A.evaluate_predictions("pick", {}, {}, None, rows)
            self.assertEqual([x.status for x in p if x.num == "P14"], ["held"])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class Predict(unittest.TestCase):
    def test_model_numbers(self):
        tmp = tempfile.mkdtemp(prefix="study-predict-")
        try:
            A.OUT = tmp
            res = A.predict(os.path.join(tmp, "no-calibration.json"), quiet=True)
            p11 = [r for r in res if r[0] == "P11"]
            self.assertEqual(len(p11), 4)
            self.assertTrue(all(r[4] for r in p11), p11)
            p4 = [r for r in res if r[0] == "P4"][0]
            self.assertTrue(p4[4], p4)
            self.assertTrue(os.path.exists(os.path.join(tmp, "model-predictions.md")))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
