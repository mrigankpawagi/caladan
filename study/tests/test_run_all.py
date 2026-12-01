"""The two entry points end to end on simulated nodes: run_all.sh (calibration,
per-pair setup and smoke, the priority items split over two pairs,
pickbench; resume) and make_figures.sh (from the data directory alone,
byte-identical when rerun)."""
import filecmp
import json
import os
import subprocess
import tempfile
import unittest

STUDY = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAST = ["--items", "6", "--", "--repeats", "1", "--phases", "search", "--no-extra"]


def sh(*args, ok=True):
    p = subprocess.run(list(args), capture_output=True, text=True, timeout=1200, cwd=STUDY)
    if ok and p.returncode != 0:
        raise AssertionError("%s failed (%d):\n%s\n%s" % (args, p.returncode, p.stdout[-4000:],
                                                          p.stderr[-4000:]))
    return p


def same_tree(a, b):
    cmp = filecmp.dircmp(a, b)
    diff = cmp.left_only + cmp.right_only + cmp.diff_files + cmp.funny_files
    for sub in cmp.common_dirs:
        diff += [os.path.join(sub, x) for x in same_tree(os.path.join(a, sub), os.path.join(b, sub))]
    # dircmp compares shallowly by stat; compare contents too
    for f in cmp.common_files:
        if not filecmp.cmp(os.path.join(a, f), os.path.join(b, f), shallow=False):
            diff.append(f)
    return sorted(set(diff))


class RunAllFake(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.data = os.path.join(self.tmp.name, "data")

    def tearDown(self):
        self.tmp.cleanup()

    def run_all(self, *extra, ok=True):
        return sh("./run_all.sh", "--session", "e2e", "--hardware", "xl170", "--pairs", "A,B",
                  "--fake", "--quiet", "--data", self.data, *extra, ok=ok)

    def test_run_all_then_make_figures(self):
        p = self.run_all(*FAST)
        self.assertIn("complete: data in", p.stdout)
        d = os.path.join(self.data, "e2e")
        cal = os.path.join(self.data, "calibration-xl170.json")
        with open(cal) as f:
            c = json.load(f)
        for k in ("iters_per_us", "handler_us", "stock_light_p99_us", "client_kthreads"):
            self.assertTrue(c.get(k), k)
        self.assertTrue(os.path.exists(os.path.join(d, "calibration-xl170.json")))
        with open(os.path.join(d, "session.json")) as f:
            sj = json.load(f)
        self.assertEqual(sj["hardware"], "xl170")
        self.assertEqual(sorted(v["pair"] for v in sj["pairs"].values()), ["A", "B"])
        setups = sorted(os.listdir(os.path.join(d, "setup")))
        self.assertEqual(setups, ["A-fake-a-server-fake-a-client", "B-fake-b-server-fake-b-client"])
        for s in setups:
            with open(os.path.join(d, "setup", s, "setup.json")) as f:
                self.assertEqual(json.load(f)["smoke"], "OK")
        self.assertEqual(sorted(f for f in os.listdir(os.path.join(d, "pickbench"))
                                if f.endswith(".csv")), ["A-fake-a-server.csv", "B-fake-b-server.csv"])
        # every row records hardware, pair, hostnames and commit; one variant, one pair
        import sys
        sys.path.insert(0, STUDY)
        from lib import results as R
        for w in ("deadlines", "duration"):
            cells = R.read_csv(os.path.join(d, w, "cells.csv"))
            rows = R.read_csv(os.path.join(d, w, "summary.csv"))
            self.assertTrue(cells and rows)
            for r in cells + rows:
                self.assertEqual(r["hardware"], "xl170")
                self.assertTrue(r["code_sha"])
                self.assertEqual(r["server_host"], "fake-%s-server" % r["pair"].lower())
                self.assertEqual(r["client_host"], "fake-%s-client" % r["pair"].lower())
            self.assertEqual(len({r["pair"] for r in cells}), 1, w)
        # rerunning resumes: setup is not redone, no cell runs again
        n_cells = {w: len(R.read_csv(os.path.join(d, w, "cells.csv"))) for w in ("deadlines", "duration")}
        p = self.run_all(*FAST)
        self.assertIn("set up already", p.stdout)
        self.assertIn("calibration: ", p.stdout)
        for w, n in n_cells.items():
            self.assertEqual(len(R.read_csv(os.path.join(d, w, "cells.csv"))), n, w)
        # another hardware's session name is refused; its calibration is separate
        p = sh("./run_all.sh", "--session", "e2e", "--hardware", "c6525", "--pairs", "A", "--fake",
               "--quiet", "--data", self.data, ok=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("hardware xl170", p.stderr)
        # make_figures.sh from the data directory alone, twice: identical outputs
        outs = [os.path.join(self.tmp.name, "fig%d" % i) for i in (1, 2)]
        for o in outs:
            sh("./make_figures.sh", "e2e", "--data", self.data, "--out", o, "--sim-n", "20000")
        for f in ("index.md", "scorecard.md", "predictions.md", "model-predictions.md",
                  "model-sim.md", "pickbench.md", "deadlines/tables.md", "duration/tables.md",
                  "plots/scorecard.png", "plots/pickbench.png"):
            self.assertTrue(os.path.exists(os.path.join(outs[0], f)), f)
        self.assertEqual(same_tree(*outs), [])
        # a rerun into the same directory replaces it with identical files
        sh("./make_figures.sh", "e2e", "--data", self.data, "--out", outs[1], "--sim-n", "20000")
        self.assertEqual(same_tree(*outs), [])

    def test_old_firmware_stops(self):
        p = self.run_all("--fake-arg=--fake-firmware=14.18.1000", *FAST, ok=False)
        self.assertEqual(p.returncode, 1)
        self.assertIn("NIC firmware 14.18.1000", p.stdout)
        self.assertIn("< 14.32", p.stdout)
        self.assertIn("STOPPED", p.stdout)
        self.assertFalse(os.path.exists(os.path.join(self.data, "e2e", "deadlines")))


class CalibrationCheck(unittest.TestCase):
    def test_iters_disagreeing_with_handler_times_stops(self):
        import sys
        sys.path.insert(0, STUDY)
        from lib import orchestrate as O
        ok = {"iters_per_us": 460.0, "handler_us": {"1": 1.58, "2": 2.58, "5": 5.44, "10": 10.19,
                                                    "50": 48.1}}
        self.assertIsNone(O.inconsistent_calibration(ok, "/d/calibration-x.json"))
        # loadgen --calibrate on 10 threads sharing one kthread (a VM rehearsal)
        bad = {"iters_per_us": 73.58, "handler_us": {"1": 0.46, "10": 1.9, "50": 8.26}}
        msg = O.inconsistent_calibration(bad, "/d/calibration-x.json")
        self.assertIn("iters_per_us_manual", msg)
        self.assertIn("50 us: handler 8.26 us", msg)

if __name__ == "__main__":
    unittest.main()
