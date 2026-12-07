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


# Every configuration runs except those the runtime rejects (fifo+cap,
# fifo+promote, edf+promote, cap with promote); configurations equal by
# construction run both, as A/A pairs (DESIGN.md 5, 10)
POL = ["fifo", "prio", "prio_edf", "hinted", "edf"]
RX = [p + "+rx" for p in POL]
OPT = ["prio+cap", "prio_edf+cap", "hinted+cap", "edf+cap",
       "prio+promote", "prio_edf+promote", "hinted+promote"]
FULL = POL + RX + OPT
OVERHEAD = ["stock", "fifo", "prio", "hinted", "hinted+cap", "hinted+promote"]
MATRIX = {
    ("class", "base"): FULL, ("class", "overload"): FULL, ("class", "skew"): FULL,
    ("class", "cores2"): POL + RX, ("class", "cores6"): POL + RX, ("class", "cores8"): POL + RX,
    ("class", "cores2a"): ["fifo", "hinted"], ("class", "cores8a"): ["fifo", "hinted"],
    ("mixed", "cores2a"): ["fifo", "hinted"], ("mixed", "cores8a"): ["fifo", "hinted"],
    ("mixed", "base"): FULL,
    ("mixed", "cores2"): POL + RX, ("mixed", "cores6"): POL + RX, ("mixed", "cores8"): POL + RX,
    ("deadlines", "base"): POL + RX + ["prio+cap", "prio_edf+cap", "hinted+cap", "edf+cap"],
    ("duration", "base"): FULL, ("duration-mislabeled", "base"): FULL,
    ("overhead", "base"): OVERHEAD + ["fifo#2"],
    ("overhead", "cores4"): OVERHEAD, ("overhead", "cores6"): OVERHEAD,
    ("overhead", "cores8"): OVERHEAD, ("overhead", "3class"): ["hinted"],
}


def pairs(*groups):
    """Every pair within each group, order-free (DESIGN.md 5's A/A groups)."""
    return {tuple(sorted((g[i], g[j]))) for g in groups for i in range(len(g))
            for j in range(i + 1, len(g))}


def rx(*groups):
    return list(groups) + [[c + "+rx" for c in g] for g in groups]


CLASS_PLAIN = rx(["fifo", "edf"], ["prio", "prio_edf", "hinted"])
CLASS_AA = pairs(["fifo", "edf", "edf+cap"], ["fifo+rx", "edf+rx"],
                 ["prio", "prio_edf", "hinted"], ["prio+rx", "prio_edf+rx", "hinted+rx"],
                 ["prio+cap", "prio_edf+cap", "hinted+cap"],
                 ["prio+promote", "prio_edf+promote", "hinted+promote"])
MIXED_PLAIN = rx(["prio_edf", "hinted"])
DUR_AA = pairs(["fifo", "prio", "prio_edf", "edf", "prio+cap", "prio_edf+cap", "edf+cap",
                "prio+promote", "prio_edf+promote"], ["fifo+rx", "prio+rx", "prio_edf+rx", "edf+rx"])
AA = {
    ("class", "base"): CLASS_AA, ("class", "overload"): CLASS_AA, ("class", "skew"): CLASS_AA,
    ("mixed", "base"): pairs(*MIXED_PLAIN, ["prio_edf+cap", "hinted+cap"],
                             ["prio_edf+promote", "hinted+promote"]),
    ("deadlines", "base"): pairs(*rx(["fifo", "prio"], ["prio_edf", "hinted", "edf"]),
                                 ["fifo", "prio", "prio+cap"],
                                 ["prio_edf+cap", "hinted+cap", "edf+cap"]),
    ("duration", "base"): DUR_AA, ("duration-mislabeled", "base"): DUR_AA,
    ("overhead", "base"): pairs(["fifo", "fifo#2"]),
    ("overhead", "cores2-2us"): pairs(["fifo", "fifo#2"]),
}
for _c in ("cores2", "cores6", "cores8"):
    AA[("class", _c)] = pairs(*CLASS_PLAIN)
    AA[("mixed", _c)] = pairs(*MIXED_PLAIN)


class DesignMatrixTest(unittest.TestCase):
    def test_configs(self):
        for (w, v), want in MATRIX.items():
            self.assertEqual(sorted(S.load_workload(w, v)["configs"]), sorted(want), (w, v))

    def test_aa_pairs(self):
        for w in ("class", "mixed", "deadlines", "duration", "duration-mislabeled", "overhead"):
            for v in S.load_workload(w)["variant_names"]:
                got = {tuple(sorted(p)) for p in S.load_workload(w, v).get("aa_pairs", [])}
                self.assertEqual(got, AA.get((w, v), set()), (w, v))

    def test_every_allowed_configuration_runs(self):
        # nothing is left out as identical: every policy, with and without +rx
        for w in ("class", "mixed", "deadlines", "duration", "duration-mislabeled"):
            for v in S.load_workload(w)["variant_names"]:
                sp = S.load_workload(w, v)
                self.assertNotIn("not_run", sp)
                if v.endswith("a"):          # cores2a, cores8a: the early fifo/hinted copies
                    self.assertEqual(sp["aa_copies"]["variant"], v[:-1])
                    continue
                for c in RX + POL:
                    self.assertIn(c, sp["configs"], (w, v))

    def test_option_constants(self):
        # DESIGN.md 6: +cap HIGH/NORMAL/LOW and +promote X per workload
        want = {"class": ("95 500 500", 250), "mixed": ("495 250 500", 250),
                "deadlines": ("490 0 0", None),
                "duration": ("0 500 0", 500), "duration-mislabeled": ("0 500 0", 500),
                "overhead": ("500 500 500", 250)}
        for w, (cap, x) in want.items():
            for v in S.load_workload(w)["variant_names"]:
                sp = S.load_workload(w, v)
                if any("+cap" in c or "+promote" in c for c in sp["configs"]):
                    self.assertEqual(S.option_lines(sp, ["cap"]), ["runtime_sched_cap_us " + cap])
                    if x is not None:
                        self.assertEqual(S.option_lines(sp, ["promote"]),
                                         ["runtime_sched_promote_us %d" % x])

    def test_no_pending_notes(self):
        for w in ("class", "mixed", "deadlines", "duration", "duration-mislabeled", "overhead"):
            with open(os.path.join(S.HERE, "workloads", w + ".json")) as f:
                self.assertNotIn("pending", f.read().lower(), w)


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
