"""lib/sim.py: the pick rule against runtime/sched_policy.h's semantics (the
hand cases of tests/unit/sched_policy.c and its reference comparator), the
per-kind shortcut against a full scan, and the queueing basics."""
import math
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import sim, spec as S  # noqa: E402

H, N, L = 1, 2, 3
POLS = ["fifo", "prio", "prio_edf", "hinted", "edf"]
NOW = 1000000.0

# tests/unit/sched_policy.c opt_cases without helper threads: (what, option,
# caps HIGH/NORMAL/LOW, X, threads as (class, absolute deadline or 0, wait),
# the slot each policy picks in POLS order, -1 = not offered)
OPT_CASES = [
    ("overdue NORMAL beats HIGH", "cap", (50, 100, 300), 0,
     [(H, 10, 0), (N, 0, 101)], [-1, 1, 1, 1, 1]),
    ("NORMAL at its cap is not overdue", "cap", (50, 100, 300), 0,
     [(H, 0, 0), (N, 0, 100)], [-1, 0, 0, 0, 0]),
    ("LOW under its cap waits", "cap", (50, 100, 300), 0,
     [(H, 0, 0), (L, 0, 250)], [-1, 0, 0, 0, 0]),
    ("overdue: longest wait first", "cap", (50, 100, 300), 0,
     [(L, 0, 301), (N, 0, 150), (N, 5, 400)], [-1, 2, 2, 2, 2]),
    ("HIGH without a cap is never overdue", "cap", (0, 100, 300), 0,
     [(N, 0, 50), (H, 0, 100000)], [-1, 1, 1, 1, 0]),
    ("overload: an overdue HIGH runs by age", "cap", (50, 100, 300), 0,
     [(N, 0, 150), (N, 1, 160), (L, 0, 310), (N, 0, 170), (H, 0, 400), (N, 0, 190)],
     [-1, 4, 4, 4, 4]),
    ("overload: older threads before a newly overdue HIGH", "cap", (50, 100, 300), 0,
     [(N, 0, 150), (N, 1, 160), (L, 0, 310), (N, 0, 170), (H, 0, 60), (N, 0, 190)],
     [-1, 2, 2, 2, 2]),
    ("no LOW cap", "cap", (50, 100, 0), 0,
     [(N, 0, 0), (L, 0, 100000)], [-1, 0, 0, 0, 0]),
    ("readied after now: not overdue", "cap", (50, 100, 300), 0,
     [(H, 0, 0), (N, 0, -5)], [-1, 0, 0, 0, 0]),
    ("LOW promoted twice after 2X ties HIGH", "promote", (0, 0, 0), 100,
     [(L, 0, 201), (H, 0, 0)], [-1, 0, 0, 0, -1]),
    ("LOW promoted twice: deadline decides", "promote", (0, 0, 0), 100,
     [(H, 20, 0), (L, 10, 201)], [-1, 0, 1, 1, -1]),
    ("LOW promoted once: still below HIGH", "promote", (0, 0, 0), 100,
     [(H, 20, 0), (L, 10, 150)], [-1, 0, 0, 0, -1]),
    ("LOW promoted once beats NORMAL by deadline", "promote", (0, 0, 0), 100,
     [(N, 20, 0), (L, 10, 150)], [-1, 0, 1, 1, -1]),
    ("LOW at X is not promoted", "promote", (0, 0, 0), 100,
     [(N, 20, 0), (L, 10, 100)], [-1, 0, 0, 0, -1]),
    ("NORMAL never above HIGH", "promote", (0, 0, 0), 100,
     [(H, 10, 0), (N, 20, 100000)], [-1, 0, 0, 0, -1]),
    ("service time after promotion", "promote", (0, 0, 0), 100,
     [(H, 0, 0), (N, 0, 101)], [-1, 0, 0, 1, -1]),
]


def cands_of(threads):
    """(class, relative deadline, duration, arrival) as sim.choose takes them,
    in ring order; service hint 9 for HIGH, else 5, as in the C test."""
    out = []
    for cls, dl, wait in threads:
        a = NOW - wait
        out.append((cls, (dl - a) if dl else math.inf, 9.0 if cls == H else 5.0, a))
    return out


def ref_choose(pol, cands, now, caps, x):
    """tests/unit/sched_policy.c's ref_cmp, field by field."""
    def overdue(c):
        cap = (caps or {}).get(c[0], 0)
        return bool(caps) and cap and now - c[3] > cap

    def eff(c):
        cls = c[0]
        if x:
            w = now - c[3]
            cls -= (w > x) + (w > 2 * x)
        return max(1, cls)

    def before(a, b):          # a runs before b (strictly; ties: earlier slot)
        if overdue(a) != overdue(b):
            return overdue(a)
        if overdue(a):
            return a[3] < b[3]
        if pol == "fifo":
            return False
        if pol == "edf":
            return a[3] + a[1] < b[3] + b[1]
        if eff(a) != eff(b):
            return eff(a) < eff(b)
        if pol == "prio":
            return False
        da, db = a[3] + a[1], b[3] + b[1]
        if da != db:
            return da < db
        if pol == "prio_edf":
            return False
        return a[2] < b[2]
    best = 0
    for i in range(1, len(cands)):
        if before(cands[i], cands[best]):
            best = i
    return best


class PickTest(unittest.TestCase):
    def test_hand_cases(self):
        for what, opt, caps, x, threads, want in OPT_CASES:
            cands = cands_of(threads)
            c = {H: caps[0], N: caps[1], L: caps[2]} if opt == "cap" else None
            for pol, w in zip(POLS, want):
                if w < 0:
                    continue
                got = sim.choose(pol, cands, NOW, c, x if opt == "promote" else None)
                self.assertEqual(got, w, "%s, %s" % (what, pol))

    def test_plain_policies(self):
        # no options: the key order of sched_policy.h's header comment
        c = [(N, math.inf, 50.0, 10.0), (H, 300.0, 5.0, 20.0), (L, 5.0, 1.0, 30.0),
             (H, 100.0, 9.0, 40.0), (H, 60.0, 5.0, 80.0)]
        # absolute deadlines: 1: 320, 2: 35, 3: 140, 4: 140
        self.assertEqual(sim.choose("fifo", c, 100.0), 0)
        self.assertEqual(sim.choose("prio", c, 100.0), 1)         # HIGH, earliest slot
        self.assertEqual(sim.choose("prio_edf", c, 100.0), 3)     # HIGH, deadline 140, older
        self.assertEqual(sim.choose("hinted", c, 100.0), 4)       # HIGH, 140, shorter
        self.assertEqual(sim.choose("edf", c, 100.0), 2)          # LOW but due at 35

    def test_against_reference(self):
        rng = random.Random(7)
        for _ in range(3000):
            n = rng.randint(2, 12)
            cands = [(rng.choice([H, N, L]),
                      rng.choice([math.inf, 50.0, 100.0, 300.0]),
                      rng.choice([math.inf, 5.0, 50.0]),
                      float(rng.randint(0, 400))) for _ in range(n)]
            now = 400.0
            for pol in POLS:
                for opt in (None, "cap", "promote"):
                    if pol == "fifo" and opt or pol == "edf" and opt == "promote":
                        continue
                    caps = {H: 95.0, N: rng.choice([0.0, 250.0]), L: 300.0} if opt == "cap" else None
                    x = rng.choice([60.0, 100.0, 150.0]) if opt == "promote" else None
                    self.assertEqual(sim.choose(pol, cands, now, caps, x),
                                     ref_choose(pol, cands, now, caps, x), (pol, opt, cands))

    def test_per_kind_shortcut(self):
        """The simulation compares only each kind's oldest request: the same
        pick as a full scan of every queued request."""
        from collections import deque
        sp = S.load_workload("mixed")
        kt = sim.kind_table(sp)
        rng = random.Random(3)
        for config in ["fifo", "prio", "prio_edf", "hinted", "edf", "prio+cap", "hinted+cap",
                       "edf+cap", "prio+promote", "hinted+promote"]:
            policy, caps, x = sim.option_settings(sp, config)
            for _ in range(300):
                arr = sorted(rng.uniform(0, 1500) for _ in range(rng.randint(1, 20)))
                kinds = [rng.randrange(len(kt)) for _ in arr]
                queues = [deque(i for i in range(len(arr)) if kinds[i] == j) for j in range(len(kt))]
                now = 1500.0
                pick = sim._picker(policy, kt, arr, caps, x)
                j = pick(queues, now)
                full = [(kt[kinds[i]][1], kt[kinds[i]][2], kt[kinds[i]][3], arr[i])
                        for i in range(len(arr))]
                want = sim.choose(policy, full, now, caps, x)
                self.assertEqual(queues[j][0], want, config)

    def test_option_settings(self):
        self.assertEqual(sim.option_settings(S.load_workload("class"), "prio+cap"),
                         ("prio", {1: 95.0, 2: 500.0, 3: 500.0}, None))
        self.assertEqual(sim.option_settings(S.load_workload("mixed"), "hinted+promote"),
                         ("hinted", None, 250.0))
        self.assertEqual(sim.option_settings(S.load_workload("duration"), "hinted+cap")[1],
                         {1: 0.0, 2: 500.0, 3: 0.0})
        self.assertEqual(sim.option_settings(S.load_workload("class"), "hinted+rx"),
                         ("hinted", None, None))


ONE = {"id": "one", "variant": "base", "server_kthreads": 1,
       "kinds": [{"name": "k", "service_us": 10, "weight": 1, "hint": "normal"}]}


class QueueTest(unittest.TestCase):
    def test_md1_mean_wait(self):
        # M/D/1 at rho 0.5: mean wait = rho S / (2 (1 - rho)) = S / 2
        r = sim.simulate(ONE, "fifo", 0.5, seed=1, n=200000)
        self.assertAlmostEqual(r["kinds"]["k"]["wait_mean"], 5.0, delta=0.25)

    def test_deterministic(self):
        sp = S.load_workload("class")
        a = sim.simulate(sp, "prio+promote", 0.8, seed=2, n=20000)
        b = sim.simulate(sp, "prio+promote", 0.8, seed=2, n=20000)
        self.assertEqual(a, b)

    def test_percore_one_core_is_pooled(self):
        sp = dict(S.load_workload("class"), server_kthreads=1)
        a = sim.simulate(sp, "hinted", 0.7, seed=1, n=20000)
        b = sim.simulate(sp, "hinted", 0.7, seed=1, n=20000, mode="percore")
        self.assertEqual(a["kinds"], b["kinds"])

    def test_cap_bounds_wait(self):
        # +cap: once overdue, a request waits at most for the older overdue
        # ones and one service; at rho 0.85 batch's max wait stays near the cap
        sp = S.load_workload("class")
        r = sim.simulate(sp, "prio+cap", 0.85, seed=1, n=100000)
        self.assertLess(r["kinds"]["batch"]["wait_max"], 600)
        self.assertGreater(sim.simulate(sp, "prio", 0.85, seed=1, n=100000)
                           ["kinds"]["batch"]["wait_max"], 600)

    def test_ring_below_saturation_changes_nothing(self):
        sp = S.load_workload("class")
        a = sim.simulate(sp, "prio", 0.8, seed=1, n=40000)
        b = sim.simulate(sp, "prio", 0.8, seed=1, n=40000, ring=False)
        self.assertEqual(a["kinds"], b["kinds"])

    def test_ring_in_overload(self):
        # DESIGN.md P10: the full ring and the arrival-order overflow list
        # make every class's served fraction converge; without the ring,
        # strict priority would serve HIGH fully and starve LOW
        sp = S.load_workload("class", "overload")

        def served(r, names):
            return sum(r["kinds"][n]["answered"] for n in names) / sum(
                r["kinds"][n]["sent"] for n in names)
        r = sim.simulate(sp, "hinted", 1.2, seed=1, n=100000)
        self.assertLess(abs(served(r, ["short"]) - served(r, ["batch"])), 0.10)
        u = sim.simulate(sp, "hinted", 1.2, seed=1, n=100000, ring=False)
        self.assertGreater(served(u, ["short"]) - served(u, ["batch"]), 0.3)

    def test_search_uses_harness_rule(self):
        sp = S.load_workload("class")
        r = sim.Runner(n=40000)
        v, censor, binding = r.slo_load(sp, "fifo", 1, 15.0)
        self.assertTrue(0.6 <= v <= 0.85, v)
        self.assertEqual(binding, "short")
        ev = sim.evaluate(sp, r.level(sp, "fifo", 0.4, 1), 15.0)
        self.assertTrue(ev["passed"])


if __name__ == "__main__":
    unittest.main()
