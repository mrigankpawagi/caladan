"""Parsing recorded loadgen output (tests/fixtures/).

The .out fixtures are from the previous round (one node, IOKernel loopback):
class-prio-healthy, overhead-fifo-overloaded and deadlines-hinted from the
recheck session on xl170; class-hinted-collapse from release
the previous round's data release (w5-cores, burst variant). short-row-synthetic.out is
hand-written in the format loadgen prints when almost nothing is answered.
They predate the Counts/Waits/RxKthreads/ConnRx lines; NEW_LINES below
exercises those in the format of this round's loadgen.
"""
import math
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from lib import parse, rules, spec as S  # noqa: E402

FIX = os.path.join(HERE, "fixtures")
CAL = {"handler_us": {"1": 1.22, "5": 5.225, "10": 10.235, "50": 50.26}, "iters_per_us": 319}


def fixture(name):
    with open(os.path.join(FIX, name)) as f:
        return f.read()


NEW_LINES = """Counts: all=1000/998 kind:short=800/800 kind:long=200/198
Waits: kind:long n=198 rq_p999=410.50 rq_max=612.00 svc_p999=55.10 svc_max=60.00
Waits: kind:short n=800 rq_p999=40.00 rq_max=80.25 svc_p999=6.00 svc_max=7.50
RxKthreads: 0=400 1=200 2=199 3=199
ConnRx: 0=2 1=0 2=- 3=3
"""


class ParseTest(unittest.TestCase):
    def test_healthy(self):
        lv = parse.parse_level(fixture("class-prio-healthy.out"))
        self.assertFalse(lv["failed"])
        g = rules.group_rows(lv["rows"])
        self.assertEqual(set(g), {"all", "class:high", "class:normal", "kind:long", "kind:short"})
        self.assertEqual(g["kind:short"]["p99"], 71.0)
        self.assertEqual(g["kind:long"]["sent_rps"], 44517)
        self.assertAlmostEqual(g["kind:short"]["mean"], 20.30)
        self.assertEqual(lv["rt"]["threads_stolen"], 118170)
        self.assertEqual(len(lv["segments"]), 4)
        seg = [s for s in lv["segments"] if s["group"] == "kind:long" and s["part"] == "tail99"][0]
        self.assertAlmostEqual(seg["rq"], 176.72)
        self.assertAlmostEqual(seg["tscerr_max"], 2.70)
        self.assertEqual(lv["exit"], 0)
        self.assertIsNone(g["kind:short"]["sent_n"])

    def test_inf_and_collapse(self):
        lv = parse.parse_level(fixture("class-hinted-collapse.out"))
        g = rules.group_rows(lv["rows"])
        self.assertTrue(math.isinf(g["kind:short"]["p99"]))
        self.assertEqual(g["kind:long"]["dropped"], 9349)

    def test_short_row_is_failure(self):
        lv = parse.parse_level(fixture("short-row-synthetic.out"))
        self.assertTrue(lv["failed"])
        self.assertEqual(lv["rows"], [])

    def test_new_lines(self):
        lv = parse.parse_level(fixture("class-prio-healthy.out") + NEW_LINES)
        g = rules.group_rows(lv["rows"])
        self.assertEqual((g["all"]["sent_n"], g["all"]["answered_n"]), (1000, 998))
        self.assertEqual(g["kind:long"]["answered_n"], 198)
        self.assertEqual(lv["rx"], {0: 400, 1: 200, 2: 199, 3: 199})
        self.assertEqual(lv["connrx"], {0: 2, 1: 0, 3: 3})
        w = {x["group"]: x for x in lv["waits"]}
        self.assertEqual(w["kind:long"]["rq_max"], 612.0)

    def test_keep_lines(self):
        kept = parse.keep_lines("noise\n" + fixture("class-prio-healthy.out") + NEW_LINES)
        self.assertNotIn("noise", kept)
        self.assertIn("ConnRx:", kept)
        self.assertIn("CLIENT_EXIT=0", kept)


class EvaluateRecordedTest(unittest.TestCase):
    """The pass rule on recorded levels, under this round's SLOs."""

    def old_class(self):
        return {"id": "old", "server_kthreads": 4, "kinds": [
            {"name": "short", "service_us": 5, "weight": 0.8, "hint": "high"},
            {"name": "long", "service_us": 50, "weight": 0.2, "hint": "normal"}]}

    def test_healthy_passes(self):
        lv = parse.parse_level(fixture("class-prio-healthy.out"))
        ev = rules.evaluate_level(lv["rows"], self.old_class(), CAL, 224800)
        self.assertTrue(ev["passed"])            # short 71 <= 100, long 223 <= 550
        self.assertFalse(ev["collapse"])
        self.assertFalse(ev["client_limited"])   # sent 223117 >= 97% of 224800

    def test_collapse(self):
        lv = parse.parse_level(fixture("class-hinted-collapse.out"))
        ev = rules.evaluate_level(lv["rows"], self.old_class(), CAL, 224800)
        self.assertFalse(ev["passed"])
        self.assertTrue(ev["collapse"])
        self.assertFalse(ev["kinds"]["short"]["served"])

    def test_client_limited(self):
        lv = parse.parse_level(fixture("class-prio-healthy.out"))
        ev = rules.evaluate_level(lv["rows"], self.old_class(), CAL, 240000)
        self.assertTrue(ev["client_limited"])    # 223117 < 0.97 x 240000
        self.assertEqual(rules.outcome(ev), "client-limited")

    def test_overhead_knee_bound(self):
        lv = parse.parse_level(fixture("overhead-fifo-overloaded.out"))
        sp = S.load_workload("overhead")
        ev = rules.evaluate_level(lv["rows"], sp, CAL, 1420000, bound_us=70)
        self.assertFalse(ev["passed"])
        self.assertTrue(ev["collapse"])

    def test_deadlines(self):
        lv = parse.parse_level(fixture("deadlines-hinted.out"))
        sp = S.load_workload("deadlines")
        ev = rules.evaluate_level(lv["rows"], sp, CAL, 351700)
        # tight p99 64 > its 50 us deadline
        self.assertFalse(ev["passed"])
        self.assertEqual(ev["binding"], "tight")
        self.assertEqual(g := rules.group_rows(lv["rows"])["kind:tight"]["deadline_met"], 93.31)

    def test_failed_level(self):
        lv = parse.parse_level(fixture("short-row-synthetic.out"))
        ev = rules.evaluate_level(lv["rows"], self.old_class(), CAL, 400000, failed=lv["failed"])
        self.assertTrue(ev["failed"] and ev["collapse"] and not ev["passed"])
        self.assertFalse(ev["client_limited"])


if __name__ == "__main__":
    unittest.main()
