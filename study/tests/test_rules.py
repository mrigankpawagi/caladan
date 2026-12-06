"""The decision rules on synthetic data: served, pass, collapse, the SLO-load
search, the paired rule, extra repeats, the knee."""
import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import rules, spec as S  # noqa: E402

CAL = {"handler_us": {"5": 5.0, "50": 50.0}, "iters_per_us": 300}
SPEC = {"id": "t", "server_kthreads": 4, "kinds": [
    {"name": "short", "service_us": 5, "weight": 0.8, "hint": "high"},
    {"name": "long", "service_us": 50, "weight": 0.2, "hint": "normal"}]}


def row(group, sent, resp, p99, sent_n=None, answered_n=None):
    return {"group": group, "sent_rps": sent, "resp_rps": resp, "p99": p99,
            "sent_n": sent_n, "answered_n": answered_n}


def level(short_p99=50, long_p99=300, sent=100000, resp=100000, all_p99=None, **kw):
    return [row("all", sent, resp, all_p99 if all_p99 is not None else max(short_p99, long_p99)),
            row("kind:short", 0.8 * sent, 0.8 * resp, short_p99),
            row("kind:long", 0.2 * sent, 0.2 * resp, long_p99)]


class ServedTest(unittest.TestCase):
    def test_thresholds_counts(self):
        self.assertTrue(rules.served(row("k", 1000, 1000, 1, 100000, 99900)))   # 0.1% unanswered
        self.assertFalse(rules.served(row("k", 1000, 1000, 1, 100000, 99899)))  # just above
        self.assertFalse(rules.served(row("k", 1000, 989, 1, 100000, 100000)))  # < 99% resp rate

    def test_thresholds_rates_fallback(self):
        self.assertTrue(rules.served(row("k", "100000", "99900", "5")))
        self.assertFalse(rules.served(row("k", "100000", "99800", "5")))
        self.assertFalse(rules.served(None))
        self.assertFalse(rules.served(row("k", "0", "0", "-")))

    def test_strings_and_inf(self):
        self.assertTrue(math.isinf(rules.p99_of({"p99": "inf"})))
        self.assertTrue(math.isinf(rules.p99_of({"p99": ""})))
        self.assertTrue(math.isinf(rules.p99_of(None)))


class LevelTest(unittest.TestCase):
    def test_slo_rule(self):
        self.assertEqual(S.slo_us(SPEC, SPEC["kinds"][0]), 100)
        self.assertEqual(S.slo_us(SPEC, SPEC["kinds"][1]), 550)

    def test_pass_and_binding(self):
        ev = rules.evaluate_level(level(100, 550), SPEC, CAL, 100000)
        self.assertTrue(ev["passed"])
        ev = rules.evaluate_level(level(101, 550), SPEC, CAL, 100000)
        self.assertFalse(ev["passed"])
        self.assertEqual(ev["binding"], "short")
        ev = rules.evaluate_level(level(150, 1650), SPEC, CAL, 100000)
        self.assertEqual(ev["binding"], "long")   # 3.0 x SLO vs 1.5 x

    def test_unserved_binds_first(self):
        rows = level(50, 300)
        rows[1] = row("kind:short", 80000, 79000, 50)
        ev = rules.evaluate_level(rows, SPEC, CAL, 100000)
        self.assertFalse(ev["passed"])
        self.assertEqual(ev["binding"], "short")

    def test_missing_kind_fails(self):
        ev = rules.evaluate_level(level()[:2], SPEC, CAL, 100000)
        self.assertFalse(ev["passed"])
        self.assertEqual(ev["binding"], "long")

    def test_collapse(self):
        self.assertFalse(rules.evaluate_level(level(), SPEC, CAL, 100000)["collapse"])
        self.assertTrue(rules.evaluate_level(level(sent=100000, resp=98900), SPEC, CAL,
                                             100000)["collapse"])
        self.assertTrue(rules.evaluate_level(level(all_p99=100001), SPEC, CAL, 100000)["collapse"])
        self.assertTrue(rules.evaluate_level([], SPEC, CAL, 100000)["collapse"])

    def test_client_limited(self):
        self.assertFalse(rules.evaluate_level(level(sent=97000, resp=97000), SPEC, CAL,
                                              100000)["client_limited"])
        ev = rules.evaluate_level(level(sent=96999, resp=96999), SPEC, CAL, 100000)
        self.assertTrue(ev["client_limited"])
        self.assertEqual(rules.outcome(ev), "client-limited")

    def test_restart(self):
        self.assertFalse(rules.needs_restart("pass"))
        self.assertTrue(rules.needs_restart("fail"))
        self.assertTrue(rules.needs_restart("client-limited"))


def run_search(threshold, limited=()):
    """Search against a configuration that passes every level <= threshold
    (hundredths); levels in `limited` are client-limited (once each, or always
    if listed twice)."""
    s = rules.Search()
    seen = {}
    while (lvl := s.next()) is not None:
        seen[lvl] = seen.get(lvl, 0) + 1
        if lvl in limited and seen[lvl] <= list(limited).count(lvl):
            s.record(lvl, "client-limited")
        else:
            s.record(lvl, "pass" if lvl <= threshold else "fail", "x")
    return s


class SearchTest(unittest.TestCase):
    def test_every_threshold(self):
        for t in range(30, 105):
            s = run_search(t)
            levels = [l for l, _ in s.history]
            if t < 40:
                self.assertEqual((s.value, s.censor, levels), (40, "<", [40]))
            elif t >= 100:
                self.assertEqual((s.value, s.censor, levels), (100, ">=", [40, 100]))
            else:
                self.assertEqual((s.value, s.censor), (t, ""), t)
                self.assertLessEqual(len(levels), 8, (t, levels))
                self.assertEqual(levels[:2], [40, 100])
                self.assertEqual(len(set(levels)), len(levels))
                self.assertEqual(s.binding, "x")

    def test_sequence(self):
        s = run_search(83)
        # 40, 100, then (lo + hi) / 2 rounded to 0.01, halves up
        self.assertEqual([l for l, _ in s.history], [40, 100, 70, 85, 78, 82, 84, 83])
        self.assertAlmostEqual(s.rho, 0.83)

    def test_client_limited_rerun_once(self):
        s = run_search(83, limited=[70])
        levels = [l for l, _ in s.history]
        self.assertEqual(levels[:4], [40, 100, 70, 70])
        self.assertEqual((s.value, s.censor), (83, ""))

    def test_client_limited_twice_stops(self):
        s = run_search(83, limited=[85, 85])
        self.assertEqual([l for l, _ in s.history], [40, 100, 70, 85, 85])
        self.assertEqual((s.value, s.censor), (70, "client-limited"))
        self.assertEqual(rules.search_label(0.70, "client-limited"), ">= 0.70 (client-limited)")

    def test_record_checks_level(self):
        s = rules.Search()
        with self.assertRaises(AssertionError):
            s.record(50, "pass")


class PairedTest(unittest.TestCase):
    def test_verdicts(self):
        b = {0: 0.70, 1: 0.70, 2: 0.70}
        self.assertEqual(rules.paired({0: 0.80, 1: 0.75, 2: 0.74}, b)[0], "higher")
        self.assertEqual(rules.paired({0: 0.60, 1: 0.66, 2: 0.65}, b)[0], "lower")
        self.assertEqual(rules.paired({0: 0.70, 1: 0.73, 2: 0.67}, b)[0], "tie")
        self.assertEqual(rules.paired({0: 0.80, 1: 0.70, 2: 0.70}, b)[0], "inconclusive")
        self.assertEqual(rules.paired({0: 0.80, 1: 0.60, 2: 0.70}, b)[0], "inconclusive")
        self.assertEqual(rules.paired({}, b), ("n/a", []))

    def test_boundary(self):
        # exactly 5% is a tie, not higher
        self.assertEqual(rules.paired({0: 1.05}, {0: 1.0})[0], "tie")
        self.assertEqual(rules.paired({0: 1.0501}, {0: 1.0})[0], "higher")

    def test_pairs_by_repeat(self):
        v, r = rules.paired({0: 2.0, 1: 1.0}, {1: 1.0, 2: 5.0})
        self.assertEqual(r, [1.0])

    def test_extra_repeats(self):
        self.assertTrue(rules.needs_extra_repeats([0.70, 0.71, 0.80]))
        self.assertFalse(rules.needs_extra_repeats([0.70, 0.75, 0.80]))   # 0.05 is not > 0.05
        self.assertFalse(rules.needs_extra_repeats([0.70, 0.72, 0.74]))
        self.assertFalse(rules.needs_extra_repeats([0.70, 0.90]))


class KneeTest(unittest.TestCase):
    def test_stage_grids(self):
        sp = {"server_kthreads": 2, "knee": {"expected_per_core_rps": 650000}}
        l1 = rules.stage1_levels(sp)
        self.assertEqual(len(l1), 10)
        self.assertEqual(l1[1] - l1[0], 40000)
        self.assertEqual(l1[6], 1300000)
        self.assertEqual(rules.stage2_levels(1300000),
                         list(range(1240000, 1320001, 10000)))
        self.assertEqual(len(rules.stage2_levels(1300000)), 9)
        self.assertEqual(rules.first_failing({1: [True], 2: [False], 3: [True]}), 2)
        self.assertIsNone(rules.first_failing({1: [True]}))

    def test_knee(self):
        p = {10: [1, 1, 1, 1, 1], 20: [1, 1, 1, 1, 0], 30: [1, 1, 1, 0, 0], 40: [1, 1, 1, 1, 1]}
        self.assertEqual(rules.knee(p), (20, ""))           # 4 of 5; 30 breaks the run
        self.assertEqual(rules.knee({10: [1, 0, 1], 20: [0, 0, 1]}), (10, ""))  # 2 of 3
        self.assertEqual(rules.knee({10: [0, 0, 1], 20: [1, 1, 1]}), (10, "<"))
        self.assertEqual(rules.knee({10: [1, 1, 1], 20: [1, 1, 1]}), (20, ">="))

    def test_compare(self):
        self.assertEqual(rules.knee_compare(100, 110, 0, 10), "tie")
        self.assertEqual(rules.knee_compare(100, 130, 0, 10), "different")
        self.assertEqual(rules.knee_compare(100, 120, 0, 10), "inconclusive")
        self.assertEqual(rules.knee_compare(100, 150, 20, 10), "different")
        self.assertEqual(rules.knee_compare(100, 135, 20, 10), "inconclusive")

    def test_logistic(self):
        p = {x: [1] * 5 for x in range(100, 150, 10)}
        p.update({x: [0] * 5 for x in range(150, 200, 10)})
        p[140] = [1, 1, 1, 0, 0]
        p[150] = [1, 1, 0, 0, 0]
        point, ci = rules.logistic_knee(p, boots=200)
        self.assertTrue(140 < point < 150, point)
        self.assertTrue(ci[0] <= point <= ci[1])
        self.assertEqual(rules.logistic_knee(p, boots=50), rules.logistic_knee(p, boots=50))
        self.assertIsNone(rules.logistic_fit([1, 2], [1, 1]))


if __name__ == "__main__":
    unittest.main()
