"""Workload files against DESIGN.md section 4/6 tables, and configuration
parsing."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import spec as S  # noqa: E402

WORKLOADS = ["class", "mixed", "deadlines", "duration", "duration-mislabeled", "overhead",
             "cal-handler", "cal-client", "cal-stock"]


def slos(name, variant=None):
    sp = S.load_workload(name, variant)
    return {k["name"]: S.slo_us(sp, k) for k in sp["kinds"]}


class WorkloadTest(unittest.TestCase):
    def test_all_load(self):
        for w in WORKLOADS:
            base = S.load_workload(w)
            for v in base["variant_names"]:
                sp = S.load_workload(w, v)
                self.assertEqual(sp["conns"], S.CONNS_PER_CORE * sp["server_kthreads"])
                for c in sp["configs"]:
                    S.parse_config(c)
                self.assertTrue(all(k["weight"] > 0 for k in sp["kinds"]))  # relative weights
                for pair in sp.get("aa_pairs", []):
                    for c in pair:
                        self.assertIn(c, sp["configs"], (w, v, pair))

    def test_weights_design_table(self):
        w = lambda n: {k["name"]: k["weight"] for k in S.load_workload(n)["kinds"]}
        self.assertEqual(w("class"), {"short": 0.7, "long": 0.2, "batch": 0.1})
        self.assertEqual(w("mixed"), {"tight": 0.2, "loose": 0.5, "bulk": 0.2, "batch": 0.1})
        self.assertEqual(w("deadlines"), {"tight": 0.2, "loose": 0.8})
        self.assertEqual(w("duration-mislabeled"), {"short": 0.8, "long": 0.18, "liar": 0.02})

    def test_slos_design_table(self):
        self.assertEqual(slos("class"), {"short": 100, "long": 550, "batch": 550})
        self.assertEqual(slos("deadlines"), {"tight": 50, "loose": 500})
        self.assertEqual(slos("duration"), {"short": 100, "long": 550})
        self.assertEqual(slos("duration-mislabeled"), {"short": 100, "long": 550, "liar": 550})
        self.assertEqual(slos("mixed"), {"tight": 100, "loose": 500, "bulk": 300, "batch": 550})

    def test_caps(self):
        # cap = SLO - own duration, every class (DESIGN.md 6, as decided)
        self.assertEqual(S.class_caps(S.load_workload("class")),
                         {"high": 95, "normal": 500, "low": 500})
        self.assertEqual(S.promote_us(S.load_workload("class")), 250)
        self.assertEqual(S.class_caps(S.load_workload("mixed"))["normal"], 250)
        self.assertEqual(S.class_caps(S.load_workload("mixed"))["low"], 500)
        self.assertEqual(S.promote_us(S.load_workload("mixed")), 250)
        self.assertEqual(S.class_caps(S.load_workload("duration")), {"normal": 500})
        self.assertEqual(S.promote_us(S.load_workload("duration")), 500)
        self.assertEqual(S.option_lines(S.load_workload("class"), ["cap"]),
                         ["runtime_sched_cap_us 95 500 500"])
        self.assertEqual(S.option_lines(S.load_workload("duration"), ["cap", "rx"])[0],
                         "runtime_sched_cap_us 0 500 0")
        self.assertEqual(S.class_caps(S.load_workload("class"), "slo-own-longest")["low"], 450)

    def test_variants(self):
        self.assertEqual(S.load_workload("class", "cores8")["conns"], 256)
        self.assertEqual(S.load_workload("class", "skew")["skew"], [0.4, 0.2, 0.2, 0.2])
        self.assertEqual(S.load_workload("class", "overload")["phases"], ["overload"])
        self.assertEqual(S.load_workload("overhead")["phases"], ["knee"])
        self.assertEqual(len(S.load_workload("overhead", "3class")["kinds"]), 3)
        with self.assertRaises(SystemExit):
            S.load_workload("class", "nope")

    def test_rho(self):
        cal = {"handler_us": {"5": 5.0, "50": 50.0}}
        sp = S.load_workload("class")
        # mean handler 0.7 x 5 + 0.3 x 50 = 18.5 us; 4 cores
        self.assertEqual(S.rho_to_rps(sp, cal, 1.0), int(round(4 / 18.5e-6, -2)))
        self.assertAlmostEqual(S.rps_to_rho(sp, cal, S.rho_to_rps(sp, cal, 0.8)), 0.8, places=3)

    def test_loadgen_args(self):
        sp = S.load_workload("mixed")
        self.assertEqual(S.hintmap_arg(sp),
                         "0=high:100:5,1=high:500:5,2=normal:300:50,3=low:550:50")
        self.assertTrue(S.kinds_arg(sp, {"iters_per_us": 100}).startswith(
            "tight/constant:500/0.2/100,"))
        self.assertEqual(S.hint_display(S.load_workload("duration")["kinds"][0]), "NORMAL:-:5")


class ConfigTest(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(S.parse_config("hinted+rx"), ("hinted", ["rx"], ""))
        self.assertEqual(S.parse_config("fifo#2"), ("fifo", [], "2"))
        self.assertEqual(S.build_of("stock"), "stock")
        self.assertEqual(S.build_of("prio+cap"), "hints")

    def test_rejected(self):
        for bad in ["fifo+cap", "fifo+promote", "edf+promote", "hinted+cap+promote",
                    "stock+rx", "lifo", "hinted+fast"]:
            with self.assertRaises(ValueError, msg=bad):
                S.parse_config(bad)


if __name__ == "__main__":
    unittest.main()
