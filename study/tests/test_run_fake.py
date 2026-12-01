"""run.py's control flow end to end on simulated nodes (lib/fake.py):
searches, sweeps, restarts, resume after an interruption, harness-error
retries, the overhead knee's two stages, the skew probe, overload, smoke,
dry run and the extra-repeat rule."""
import collections
import os
import subprocess
import sys
import tempfile
import unittest

STUDY = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, STUDY)
from lib import results as R, spec as S  # noqa: E402


def run(*args, ok=True):
    p = subprocess.run([sys.executable, os.path.join(STUDY, "run.py")] + list(args),
                       capture_output=True, text=True, timeout=600)
    if ok and p.returncode != 0:
        raise AssertionError("run.py %s failed:\n%s\n%s" % (args, p.stdout[-3000:], p.stderr[-3000:]))
    return p


class FakeRunTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.res = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def d(self, workload, session):
        return os.path.join(self.res, session, workload)

    def test_search_sweep_and_resume(self):
        args = ["class", "--fake", "--session", "s", "--data", self.res,
                "--configs", "fifo,prio,hinted+cap", "--no-extra"]
        p = run(*args, "--fake-stop-after", "40", ok=False)
        self.assertNotEqual(p.returncode, 0)
        d = self.d("class", "s")
        before = R.ok_cells(d)
        self.assertTrue(before)
        interrupted_rows = R.read_csv(os.path.join(d, "summary.csv"))
        run(*args)
        cells = R.read_csv(os.path.join(d, "cells.csv"))
        ok = R.ok_cells(d)
        self.assertEqual(len(ok), 3 * 3 * 2)       # 3 configs x 3 repeats x (search, sweep)
        for c, r in before.items():                 # finished cells were not redone
            self.assertEqual(ok[c]["attempt"], r["attempt"])
        self.assertEqual(collections.Counter(r["cell"] for r in cells if r["status"] == "ok"),
                         collections.Counter({c: 1 for c in ok}))
        # the interrupted cell restarted as attempt 2; its attempt-1 rows are not valid
        partial = {r["cell"] for r in interrupted_rows} - set(before)
        self.assertEqual(len(partial), 1)
        self.assertEqual(ok[partial.pop()]["attempt"], "2")
        rows = R.valid_rows(d, "summary.csv")
        keys = [(r["cell"], r["step"], r["try"], r["group"]) for r in rows]
        self.assertEqual(len(keys), len(set(keys)))
        for c, r in ok.items():
            if r["phase"] == "search":
                self.assertTrue(r["value"])
                self.assertLessEqual(int(r["levels"]), 8 + 4)
        sweeps = [r for r in rows if r["phase"] == "sweep" and r["group"] == "all"]
        self.assertTrue(all(0.5 <= float(r["rho"]) <= 1.0 for r in sweeps))
        meta = R.load_meta(d)
        self.assertEqual(len(meta["runs"]), 2)
        plan = meta["plans"]["base|0|search"]
        self.assertEqual(sorted(plan["order"]), ["fifo", "hinted+cap", "prio"])
        self.assertIn("base", meta["specs"])
        for name in ("segments.csv", "waits.csv", "counters.csv"):
            self.assertTrue(R.valid_rows(d, name), name)

    def test_faults_are_retried_and_recorded(self):
        run("deadlines", "--fake", "--session", "f", "--data", self.res, "--configs",
            "fifo,hinted", "--repeats", "1", "--fake-faults", "0.08", "--no-extra")
        cells = R.read_csv(os.path.join(self.d("deadlines", "f"), "cells.csv"))
        errs = [c for c in cells if c["status"] == "error"]
        self.assertTrue(errs)
        for e in errs:
            # retried once; a second error gives the cell up until the next resume
            same = [c for c in cells if c["cell"] == e["cell"]]
            later = [c for c in same if int(c["attempt"]) > int(e["attempt"])]
            earlier_err = [c for c in same if int(c["attempt"]) < int(e["attempt"])
                           and c["status"] == "error"]
            self.assertTrue(later or earlier_err, e["cell"])
        missing = {e["cell"] for e in errs} - set(R.ok_cells(self.d("deadlines", "f")))
        if missing:   # resuming finishes them
            run("deadlines", "--fake", "--session", "f", "--data", self.res, "--configs",
                "fifo,hinted", "--repeats", "1", "--no-extra")
            self.assertFalse(missing - set(R.ok_cells(self.d("deadlines", "f"))))

    def test_overhead_knee(self):
        run("overhead", "--fake", "--session", "k", "--data", self.res,
            "--configs", "fifo,fifo#2,hinted")
        d = self.d("overhead", "k")
        ok = R.ok_cells(d)
        k1 = [c for c in ok.values() if c["phase"] == "knee1"]
        self.assertEqual(len(k1), 3)
        k2 = [c for c in ok.values() if c["phase"] == "knee2"]
        self.assertEqual(len(k2), 3 * 9 * 5)
        meta = R.load_meta(d)
        for c in k1:
            f = int(c["value"])
            levels = sorted({int(x["cell"].rsplit(":", 1)[1]) for x in k2 if x["config"] == c["config"]})
            self.assertEqual(levels, list(range(f - 60000, f + 20001, 10000)))
        # stage 2: configurations and levels shuffled together within a repeat
        order = meta["plans"]["base|0|knee2"]["order"]
        self.assertNotEqual([o[0] for o in order], sorted(o[0] for o in order))
        rows = [r for r in R.valid_rows(d, "summary.csv") if r["group"] == "all"]
        self.assertTrue(all(r["restarted"] == "1" for r in rows))
        keys = [(r["cell"], r["step"], r["try"]) for r in rows]
        self.assertEqual(len(keys), len(set(keys)))     # stage-1 extensions number on

    def test_skew_probe_and_weights(self):
        run("class", "--fake", "--variant", "skew", "--session", "w", "--data", self.res,
            "--configs", "hinted", "--repeats", "1", "--phases", "sweep")
        d = self.d("class", "w")
        meta = R.load_meta(d)
        self.assertIn("skew/k4/c128", meta["skew_map"])
        ok = R.ok_cells(d)
        self.assertIn("probe:skew:fifo:r0", ok)
        ctr = [r for r in R.valid_rows(d, "counters.csv") if r["phase"] == "sweep"]
        r = ctr[0]
        n = [float(r["rx_k%d" % j]) for j in range(4)]
        shares = [x / sum(n) for x in n]
        for got, want in zip(shares, [0.4, 0.2, 0.2, 0.2]):
            self.assertAlmostEqual(got, want, places=2)

    def test_overload(self):
        run("class", "--fake", "--variant", "overload", "--session", "o", "--data", self.res,
            "--configs", "prio,prio+promote", "--repeats", "1")
        rows = [r for r in R.valid_rows(self.d("class", "o"), "summary.csv") if r["group"] == "all"]
        self.assertEqual(sorted({float(r["rho"]) for r in rows}), [1.0, 1.1, 1.2, 1.3])
        self.assertEqual(len(rows), 8)

    def test_smoke_and_dry_run(self):
        p = run("mixed", "--fake", "--smoke", "--session", "sm", "--data", self.res)
        self.assertIn("smoke: OK", p.stdout)
        ok = R.ok_cells(self.d("mixed", "sm"))
        self.assertEqual(len(ok), len(S.load_workload("mixed")["configs"]))
        p = run("class", "--dry-run", "--configs", "hinted+promote", "--repeats", "1",
                "--session", "dr", "--data", self.res)
        self.assertIn("runtime_sched_promote_us 250", p.stdout)
        self.assertIn("--mode runtime-client", p.stdout)
        self.assertFalse(os.path.exists(self.d("class", "dr")))

    def test_sched_stats_on_sweeps_and_overload_only(self):
        run("class", "--fake", "--session", "st", "--data", self.res, "--configs",
            "fifo,hinted+cap", "--repeats", "1")
        run("class", "--fake", "--variant", "overload", "--session", "st", "--data", self.res,
            "--configs", "hinted", "--repeats", "1")
        d = self.d("class", "st")
        rows = [r for r in R.valid_rows(d, "summary.csv") if r["group"] == "all"]
        by = collections.defaultdict(set)
        for r in rows:
            by[r["phase"]].add(r["sched_stats"])
        self.assertEqual(by["search"], {"0"})
        self.assertEqual(by["sweep"], {"1"})
        self.assertEqual(by["overload"], {"1"})
        ctr = R.valid_rows(d, "counters.csv")
        self.assertTrue(all(r["pick_high"] for r in ctr if r["phase"] == "sweep"))
        self.assertFalse(any(r.get("pick_high") for r in ctr if r["phase"] == "search"))
        self.assertTrue(all(float(r["rq_overflow"]) > 0 for r in ctr if r["phase"] == "overload"
                            and float(r["rho"]) >= 1.1))
        p = run("class", "--dry-run", "--configs", "hinted", "--repeats", "1", "--session", "dr2",
                "--data", self.res)
        # one search (no stats), then one sweep (stats)
        out = p.stdout
        self.assertLess(out.index("runtime_sched_policy hinted"), out.index("runtime_sched_stats 1"))
        p = run("overhead", "--dry-run", "--configs", "hinted", "--session", "dr3",
                "--data", self.res)
        self.assertNotIn("runtime_sched_stats", p.stdout)

    def test_overload_analysis_p10_and_overflow(self):
        run("class", "--fake", "--variant", "overload", "--session", "ov", "--data", self.res,
            "--configs", "fifo,hinted", "--repeats", "1")
        out = os.path.join(self.res, "out")
        p = subprocess.run([sys.executable, os.path.join(STUDY, "analyze.py"), "ov",
                            "--data", self.res, "--out", out],
                           capture_output=True, text=True, timeout=600,
                           env=dict(os.environ, STUDY_STRICT="1"))
        self.assertEqual(p.returncode, 0, p.stderr[-3000:])
        with open(os.path.join(out, "class", "tables-overload.md")) as f:
            t = f.read()
        self.assertIn("rq_overflow", t)
        with open(os.path.join(out, "predictions.md")) as f:
            pr = [l for l in f if l.startswith("| P10 ")][0]
        self.assertIn("rq_overflow", pr)
        self.assertIn("hinted at 1.1: served HIGH", pr)
        # the fake serves HIGH far better than LOW under hinted: P10's refutation
        self.assertIn("| refuted |", pr)

    def test_skew_probe_fails_fast(self):
        p = run("class", "--fake", "--fake-tap", "--variant", "skew", "--session", "tap",
                "--data", self.res, "--repeats", "1")
        self.assertIn("skew: some server kthread gets no connection", p.stdout)
        cells = R.read_csv(os.path.join(self.d("class", "tap"), "cells.csv"))
        self.assertEqual([c["cell"] for c in cells], ["probe:skew:fifo:r0"])   # one attempt

    def test_two_pairs_in_parallel(self):
        args = ["--priority", "6", "--fake", "--session", "par", "--data", self.res,
                "--repeats", "1", "--phases", "search"]
        procs = [subprocess.Popen([sys.executable, os.path.join(STUDY, "run.py")] + args +
                                  ["--pair", pair], stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, text=True) for pair in ("A", "B")]
        outs = [pr.communicate(timeout=600)[0] for pr in procs]
        # each skips the variant the other holds: exit 5 (only work the other pair held)
        self.assertTrue(all(pr.returncode in (0, 5) for pr in procs), outs)
        for w in ("deadlines", "duration"):
            d = self.d(w, "par")
            ok = R.ok_cells(d)
            self.assertEqual(len(ok), len(S.load_workload(w)["configs"]), w)
            pairs = {c["pair"] for c in ok.values()}
            self.assertEqual(len(pairs), 1, (w, pairs))       # one variant, one pair
            meta = R.load_meta(d)
            self.assertTrue(all(r.get("finished") for r in meta["runs"]))
            self.assertIn("base|0|search", meta["plans"])
        # rerunning resumes: nothing left to do
        p = run(*args, "--pair", "A")
        self.assertNotIn("(attempt", p.stdout)

    def test_plan_budget(self):
        p = run("--plan")
        self.assertIn("runs: 210 configurations", p.stdout)
        self.assertIn("total with 15% contingency", p.stdout)

    def test_knee_f_from_base(self):
        p = run("overhead", "--dry-run", "--variant", "3class", "--session", "k3",
                "--data", self.res)
        self.assertIn("knee2:3class:hinted:r0", p.stdout)
        self.assertNotIn("knee1:3class", p.stdout)
        p = run("overhead", "--fake", "--variant", "3class", "--session", "k3",
                "--data", self.res, ok=False)
        self.assertIn("needs variant base's stage-1 F", p.stdout)

    def test_write_calibration_keeps_manual_iters(self):
        import json
        cal = os.path.join(self.res, "cal.json")
        with open(cal, "w") as f:
            json.dump({"iters_per_us": 1.0, "iters_per_us_manual": 300.0}, f)
        d = os.path.join(self.res, "c", "cal-iters")
        os.makedirs(d)
        with open(os.path.join(d, "iters.out"), "w") as f:
            f.write("100 us: 33000 iterations\n")
        hd = os.path.join(self.res, "c", "cal-handler")
        os.makedirs(hd)
        R.append_csv(os.path.join(hd, "cells.csv"), [{"cell": "levels:base:fifo:r0", "attempt": 1,
                                                      "status": "ok"}])
        R.append_csv(os.path.join(hd, "segments.csv"), [
            {"cell": "levels:base:fifo:r0", "attempt": 1, "group": "kind:s5", "part": "mean",
             "svc": "6.0"}])
        p = run("--write-calibration", "c", "--data", self.res, "--calibration", cal)
        with open(cal) as f:
            got = json.load(f)
        self.assertEqual(got["iters_per_us"], 300.0)
        self.assertIn("measured 330.0", got["notes"]["iters_per_us"])
        self.assertIn("WARNING: handler time of the 5 us service", p.stdout)

    def test_write_calibration_client_reach_median(self):
        """cal-client's reach per rate is the median over its repeats, not
        the last repeat's."""
        import json
        cal = os.path.join(self.res, "cal.json")
        cd = os.path.join(self.res, "c", "cal-client")
        os.makedirs(cd)
        cells, rows = [], []
        for rep, sent in enumerate(["900000", "990000", "500000"]):
            cell = "levels:c2:fifo:r%d" % rep
            cells.append({"cell": cell, "attempt": 1, "status": "ok"})
            rows.append({"cell": cell, "attempt": 1, "variant": "c2", "group": "all",
                         "load_rps": "1000000", "sent_rps": sent})
        R.append_csv(os.path.join(cd, "cells.csv"), cells)
        R.append_csv(os.path.join(cd, "summary.csv"), rows)
        run("--write-calibration", "c", "--data", self.res, "--calibration", cal)
        with open(cal) as f:
            got = json.load(f)
        self.assertEqual(got["client_reach"], {"2": {"1000000": 0.9}})

    def test_extra_repeats(self):
        d = self.d("duration", "x")
        os.makedirs(d)
        rows = []
        for rep, v in enumerate(["0.70", "0.71", "0.80"]):
            rows.append({"session": "x", "workload": "duration", "variant": "base",
                         "config": "fifo", "repeat": rep, "phase": "search",
                         "cell": R.cell_id("search", "base", "fifo", rep), "attempt": 1,
                         "status": "ok", "value": v})
        R.append_csv(os.path.join(d, "cells.csv"), rows, R.CELL_FIELDS)
        p = run("duration", "--fake", "--session", "x", "--data", self.res, "--configs",
                "fifo", "--phases", "search")
        self.assertIn("extra repeats", p.stdout)
        ok = R.ok_cells(d)
        self.assertEqual(sorted(int(c["repeat"]) for c in ok.values()), [0, 1, 2, 3, 4])
        self.assertEqual(R.load_meta(d)["extra_repeats"], {"base": ["fifo"]})


if __name__ == "__main__":
    unittest.main()
