"""The study's decision rules (DESIGN.md sections 2 and 8), shared by run.py
(which needs them online, to steer searches) and analyze.py (which
recomputes every verdict from the recorded rows).

Rows may come straight from parse.parse_level (numbers) or from a CSV
(strings); fnum() reads both.
"""

import math
import random

from . import spec as S


def fnum(v):
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v)
    v = str(v).strip()
    if v in ("", "-", "None"):
        return None
    if v.lower() in ("inf", "infinity"):
        return math.inf
    try:
        return float(v.rstrip("%"))
    except ValueError:
        return None


# ---- one level ------------------------------------------------------------

def unanswered_frac(row):
    """Share of the requests sent that were never answered: exact from the
    Counts line, else 1 - responses/sent from the rates (the same interval
    divides both, so this is the count ratio up to rounding)."""
    sn, an = fnum(row.get("sent_n")), fnum(row.get("answered_n"))
    if sn:
        return (sn - (an or 0)) / sn
    s, r = fnum(row.get("sent_rps")), fnum(row.get("resp_rps"))
    if not s:
        return None
    return max(0.0, 1 - (r or 0) / s)


def served(row):
    """DESIGN.md: responses/s >= 99% of requests sent/s, and unanswered <=
    0.1% of sent. A missing row or one with nothing sent is not served."""
    if row is None:
        return False
    s, r = fnum(row.get("sent_rps")), fnum(row.get("resp_rps"))
    u = unanswered_frac(row)
    if not s or r is None or u is None:
        return False
    return r >= S.SERVED_RESP_FRAC * s and u <= S.SERVED_UNANSWERED + 1e-12


def p99_of(row):
    """A kind's p99; unanswered (or no row) = infinite."""
    if row is None:
        return math.inf
    v = fnum(row.get("p99"))
    return math.inf if v is None else v


def group_rows(rows):
    return {r["group"]: r for r in rows}


def evaluate_level(rows, spec, cal, target_rps, failed=False, bound_us=None):
    """Pass/fail of one level. rows: the level's group rows. Returns a dict:
      kinds        {kind: {"served", "p99", "slo", "ratio", "ok"}}
      passed       every kind served and p99 <= its SLO (bound_us replaces
                   every SLO for the overhead knee)
      collapse     failed to run, > 1% unanswered, or p99 > 100 ms (all requests)
      client_limited  the client sent < 97% of the target rate
      failed       no "all" row
      binding      the kind furthest beyond its SLO (unserved first), if not passed
    """
    g = group_rows(rows)
    allrow = g.get("all")
    failed = failed or allrow is None
    kinds = {}
    for k in spec["kinds"]:
        row = g.get("kind:" + k["name"])
        slo = bound_us if bound_us is not None else S.slo_us(spec, k, cal)
        p = p99_of(row)
        sv = served(row)
        ratio = p / slo if slo else math.inf
        kinds[k["name"]] = {"served": sv, "p99": p, "slo": slo, "ratio": ratio,
                            "ok": sv and slo is not None and p <= slo}
    sent = fnum(allrow.get("sent_rps")) if allrow else None
    client_limited = (not failed and sent is not None and target_rps
                      and sent < S.CLIENT_LIMIT_FRAC * target_rps)
    u = unanswered_frac(allrow) if allrow else None
    collapse = (failed or u is None or u > S.COLLAPSE_UNANSWERED
                or p99_of(allrow) > S.COLLAPSE_P99_US)
    passed = not failed and all(v["ok"] for v in kinds.values())
    binding = None
    if not passed and kinds:
        binding = max(kinds, key=lambda n: (not kinds[n]["served"], kinds[n]["ratio"]))
    return {"kinds": kinds, "passed": passed, "collapse": bool(collapse),
            "client_limited": bool(client_limited), "failed": failed, "binding": binding}


def outcome(ev):
    """A search's view of a level: 'client-limited', 'pass' or 'fail'."""
    if ev["client_limited"]:
        return "client-limited"
    return "pass" if ev["passed"] else "fail"


def needs_restart(out):
    """Whether the server restarts (with warm-up) before the next level."""
    return S.RESTART_AFTER == "every" or out != "pass"


# ---- the SLO-load search (DESIGN.md section 8.1) -------------------------

class Search:
    """Bisection for the SLO-load, in hundredths of rho.

    Test 0.40 (fail: '< 0.40') and 1.00 (pass: '>= 1.00'); then bisect
    [lo, hi] at mid = (lo + hi) / 2 rounded to 0.01 (halves round up), pass
    -> lo = mid, else hi = mid, until hi - lo <= 0.01. SLO-load = lo. A
    client-limited level is rerun once; client-limited again ends the search
    at '>= lo (client-limited)'.

      s = Search()
      while (lvl := s.next()) is not None:
          s.record(lvl, outcome_of(lvl))
      s.value, s.censor, s.binding
    """

    def __init__(self, lo=S.SEARCH_LO, hi=S.SEARCH_HI):
        self.bottom, self.top = lo, hi
        self.lo, self.hi = None, None
        self.value, self.censor, self.binding = None, None, None
        self.done = False
        self.history = []          # (level, outcome)
        self._retry = None

    def next(self):
        if self.done:
            return None
        if self._retry is not None:
            return self._retry
        if not self.history:
            return self.bottom
        if self.lo is None:
            return self.bottom
        if self.hi is None:
            return self.top
        return (self.lo + self.hi + 1) // 2

    def record(self, level, out, binding=None):
        assert not self.done and level == self.next(), (level, self.next())
        self.history.append((level, out))
        if out == "client-limited":
            if self._retry is None:
                self._retry = level
                return
            self._retry = None
            self._finish(self.lo, "client-limited")
            return
        self._retry = None
        if out == "pass":
            self.lo = level
            if level == self.top:
                self._finish(self.top, ">=")
                return
        else:
            self.binding = binding
            if level == self.bottom:
                self._finish(self.bottom, "<")
                return
            self.hi = level
        if self.lo is not None and self.hi is not None and self.hi - self.lo <= 1:
            self._finish(self.lo, "")

    def _finish(self, value, censor):
        self.value, self.censor, self.done = value, censor, True
        if censor in (">=", "client-limited"):
            self.binding = None

    @property
    def rho(self):
        return None if self.value is None else self.value / 100


def search_label(value, censor):
    if value is None:
        return "-"
    v = "%.2f" % value
    return {"": v, "<": "< " + v, ">=": ">= " + v,
            "client-limited": ">= %s (client-limited)" % v}.get(censor, v)


# ---- comparisons ---------------------------------------------------------

def paired(a, b, thresh=None):
    """DESIGN.md's paired rule on {repeat: value} dicts: 'higher'/'lower' if
    every ratio a/b is > 1.05 / < 0.95; 'tie' if all within +-5%; else
    'inconclusive'. Returns (verdict, ratios)."""
    t = S.PAIRED_THRESH if thresh is None else thresh
    ratios = []
    for r in sorted(a):
        x, y = fnum(a[r]), fnum(b.get(r))
        if x is None or y is None or not y or math.isinf(x) or math.isinf(y):
            continue
        ratios.append(x / y)
    if not ratios:
        return "n/a", []
    if all(x > 1 + t for x in ratios):
        return "higher", ratios
    if all(x < 1 - t for x in ratios):
        return "lower", ratios
    if all(abs(x - 1) <= t + 1e-12 for x in ratios):
        return "tie", ratios
    return "inconclusive", ratios


def needs_extra_repeats(values):
    """DESIGN.md 8.2: some repeat's SLO-load is > 0.05 from both others
    (with three repeats)."""
    vals = [v for v in values if v is not None]
    if len(vals) != S.BASE_REPEATS:
        return False
    for i, v in enumerate(vals):
        others = vals[:i] + vals[i + 1:]
        if all(round(abs(v - w), 6) > S.EXTRA_REPEAT_GAP for w in others):
            return True
    return False


# ---- the overhead knee (DESIGN.md section 8.3) ---------------------------

def stage1_levels(spec):
    """Stage 1: a 40 k grid of 10 levels around the expected knee, which
    scales with cores (expected per core x cores, from 6 steps below to 3
    above)."""
    k = spec.get("knee", {})
    centre = int(round(k.get("expected_per_core_rps", 650000) * spec["server_kthreads"], -4))
    return [centre + S.KNEE_STAGE1_STEP * (i - 6) for i in range(S.KNEE_STAGE1_LEVELS)]


def first_failing(passes):
    """passes: {rps: [bool]} from stage 1 -> the lowest failing level, or None."""
    for rps in sorted(passes):
        if not all(passes[rps]):
            return rps
    return None


def stage2_levels(f):
    """Stage 2: a 10 k grid from F - 60 k to F + 20 k (9 levels)."""
    return list(range(f - S.KNEE_STAGE2_BELOW, f + S.KNEE_STAGE2_ABOVE + 1, S.KNEE_STAGE2_STEP))


def knee(passes, need=None):
    """Highest level L such that L and every level below pass in >= need
    repeats (need = repeats - 1: 4 of 5, 2 of 3). Returns (L, censor):
    censor '<' if the lowest level already fails, '>=' if every level passes."""
    if not passes:
        return None, ""
    if need is None:
        need = max(len(v) for v in passes.values()) - 1
    best = None
    levels = sorted(passes)
    for rps in levels:
        if sum(bool(x) for x in passes[rps]) >= need:
            best = rps
        else:
            break
    if best is None:
        return levels[0], "<"
    return best, ">=" if best == levels[-1] else ""


def knee_compare(ka, kb, aa_spread, step=S.KNEE_STAGE2_STEP):
    """Two knees: 'tie' within the A/A spread (at least one step), 'different'
    at >= 2 steps beyond it, else 'inconclusive'."""
    if ka is None or kb is None:
        return "n/a"
    spread = max(aa_spread or 0, step)
    d = abs(ka - kb)
    if d <= spread:
        return "tie"
    if d >= spread + 2 * step:
        return "different"
    return "inconclusive"


def logistic_fit(xs, ys, iters=100):
    """Maximum-likelihood logistic regression of pass (1/0) on level; returns
    the 50% point -a/b, or None if it does not exist (no crossing)."""
    if not xs or len(set(ys)) < 2:
        return None
    mx = sum(xs) / len(xs)
    sx = (max(xs) - min(xs)) or 1.0
    z = [(x - mx) / sx for x in xs]
    a, b = 0.0, 0.0
    for _ in range(iters):
        ga = gb = haa = hab = hbb = 0.0
        for zi, yi in zip(z, ys):
            t = a + b * zi
            p = 1 / (1 + math.exp(-max(-500, min(500, t))))
            ga += yi - p
            gb += (yi - p) * zi
            w = p * (1 - p) + 1e-9
            haa += w
            hab += w * zi
            hbb += w * zi * zi
        det = haa * hbb - hab * hab
        if abs(det) < 1e-12:
            break
        da = (hbb * ga - hab * gb) / det
        db = (-hab * ga + haa * gb) / det
        a, b = a + da, b + db
        if abs(da) < 1e-9 and abs(db) < 1e-9:
            break
        if abs(b) > 1e4:   # perfectly separated: the crossing is between levels
            break
    if b == 0:
        return None
    return mx + (-a / b) * sx


def logistic_knee(passes, boots=1000, seed=0):
    """Secondary knee: the logistic 50% point and a bootstrap 95% interval
    (resampling the repeats at each level, fixed seed)."""
    xs = [x for x in sorted(passes) for _ in passes[x]]
    ys = [int(bool(v)) for x in sorted(passes) for v in passes[x]]
    point = logistic_fit(xs, ys)
    rng = random.Random(seed)
    pts = []
    for _ in range(boots):
        bx, by = [], []
        for x in sorted(passes):
            v = passes[x]
            for _ in v:
                bx.append(x)
                by.append(int(bool(rng.choice(v))))
        p = logistic_fit(bx, by)
        if p is not None:
            pts.append(p)
    pts.sort()
    ci = (pts[int(0.025 * len(pts))], pts[min(len(pts) - 1, int(0.975 * len(pts)))]) if pts else None
    return point, ci
