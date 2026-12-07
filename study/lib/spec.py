"""Workloads, configurations and the study's fixed constants (DESIGN.md).

Every rule DESIGN.md settles (sections 2, 6, 8.5) is a single constant or
function here, so it lives in one place:

  CAP_RULE           how +cap's per-class cap is derived from the SLOs
  SERVED_RESP_FRAC,
  SERVED_UNANSWERED  the "served" rule (DESIGN.md section 2)
  CLIENT_LIMIT_FRAC  a level the client could not drive (section 8.1)
  RESTART_AFTER      when a search restarts the server (section 8.1)
  CONNS_PER_CORE     connections per server core (section 3)
  OPTION_KNOBS       the runtime config lines of +cap and +promote

A workload file (workloads/<name>.json) lists its kinds (service time,
weight, hint in loadgen's --hintmap syntax class:deadline_us:service_us with
0 = not given), the configurations run on it, the phases (search, sweep,
overload, knee), the A/A groups (DESIGN.md 5, "aa_groups": configurations
expected to behave the same, both run; load_workload lists every pair within
a group as "aa_pairs"), "aa_copies" (configurations run again in another
variant, compared across variants) and its variants (entries merged over the
base). Every configuration the runtime accepts is run; parse_config
rejects the combinations it refuses.
"""

import copy
import json
import math
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---- settled constants (DESIGN.md 2, 6, 8.5) --------------------------------

# +cap: the cap of a class = its kind's SLO minus its own duration
# ("slo-own", the decided rule) or additionally minus the longest duration
# in the workload ("slo-own-longest", the non-preemptive floor).
CAP_RULE = "slo-own"
SERVED_RESP_FRAC = 0.99      # responses/s >= 99% of requests sent/s
SERVED_UNANSWERED = 0.001    # unanswered <= 0.1% of sent
CLIENT_LIMIT_FRAC = 0.97     # client sent < 97% of the target: client-limited
RESTART_AFTER = "failed"     # "failed": restart the server after a failed level only; "every"
CONNS_PER_CORE = 32
# runtime config lines of the anti-starvation options (PR #9); a class
# without a cap gets 0
OPTION_KNOBS = {
    "cap": "runtime_sched_cap_us {high} {normal} {low}",
    "promote": "runtime_sched_promote_us {x}",
}

# ---- fixed procedure constants (DESIGN.md section 8) ----------------------

SEARCH_LO, SEARCH_HI = 40, 100   # hundredths of rho
WARMUP_RHO, WARMUP_S = 0.30, 2
LEVEL_RAMP_S, LEVEL_MEASURE_S, DISCARD_PCT = 1, 4, 10
SWEEP_GRID = [round(0.50 + 0.05 * i, 2) for i in range(11)]   # 0.50 ... 1.00
OVERLOAD_GRID = [1.0, 1.1, 1.2, 1.3]
COLLAPSE_UNANSWERED = 0.01       # > 1% unanswered
COLLAPSE_P99_US = 100000         # p99 > 100 ms
KNEE_LEVEL_S, KNEE_RAMP_S = 10, 1
KNEE_STAGE1_STEP, KNEE_STAGE1_LEVELS = 40000, 10
KNEE_STAGE2_STEP, KNEE_STAGE2_BELOW, KNEE_STAGE2_ABOVE = 10000, 60000, 20000
KNEE_BOUND_FACTOR = 10           # p99 <= 10 x stock's light-load p99
PAIRED_THRESH = 0.05
EXTRA_REPEAT_GAP = 0.05
BASE_REPEATS, EXTRA_REPEATS = 3, 2

POLICIES = ["fifo", "prio", "prio_edf", "hinted", "edf"]
LADDER = ["fifo", "prio", "prio_edf", "hinted"]
OPTIONS = ["rx", "cap", "promote"]
STOCK = "stock"
CLASS_RANK = {"high": 1, "normal": 2, "low": 3}
STEPS_TO_HIGH = {"normal": 1, "low": 2}


# ---- configurations -------------------------------------------------------

def parse_config(name):
    """'<policy>[+opt...][#copy]' or 'stock[#copy]' -> (policy, options,
    copy). A copy label marks a duplicate run of the same configuration (the
    overhead knee's A/A fifo); it changes nothing on the node."""
    base, _, copy_label = name.partition("#")
    policy, *opts = base.split("+")
    if policy != STOCK and policy not in POLICIES:
        raise ValueError("unknown policy '%s' in '%s'" % (policy, name))
    for o in opts:
        if o not in OPTIONS:
            raise ValueError("unknown option '+%s' in '%s'" % (o, name))
    if policy == STOCK and opts:
        raise ValueError("stock takes no options")
    # combinations the runtime rejects at startup (PR #9)
    if policy == "fifo" and ("cap" in opts or "promote" in opts):
        raise ValueError("fifo takes neither +cap nor +promote: '%s'" % name)
    if policy == "edf" and "promote" in opts:
        raise ValueError("edf takes no +promote: '%s'" % name)
    if "cap" in opts and "promote" in opts:
        raise ValueError("+cap and +promote are exclusive: '%s'" % name)
    return policy, opts, copy_label


def plain(name):
    """The configuration without its options and copy label."""
    return parse_config(name)[0]


def build_of(name):
    """Which build a configuration runs on: 'stock' (CONFIG_THREAD_HINTS=n)
    or 'hints'."""
    return "stock" if parse_config(name)[0] == STOCK else "hints"


# ---- hints, SLOs and option constants -------------------------------------

def hint_fields(kind):
    """(class, deadline_us, duration_us) of a kind; 0 = not given."""
    f = (kind.get("hint") or "normal").split(":")
    cls = f[0]
    dl = int(f[1]) if len(f) > 1 and f[1] else 0
    du = int(f[2]) if len(f) > 2 and f[2] else 0
    return cls, dl, du


def hint_display(kind):
    """DESIGN.md's notation, e.g. HIGH:100:5 or NORMAL:-:50."""
    cls, dl, du = hint_fields(kind)
    return "%s:%s:%s" % (cls.upper(), dl or "-", du or "-")


def longest_us(spec):
    return max(k["service_us"] for k in spec["kinds"])


def slo_us(spec, kind, cal=None):
    """DESIGN.md section 4: the kind's deadline if it has one, otherwise the
    longest service time + 10 x its own. Kinds marked "slo": "knee" (the
    overhead workloads) use the knee bound from calibration."""
    if kind.get("slo") == "knee":
        return knee_bound_us(cal) if cal else None
    _, dl, _ = hint_fields(kind)
    if dl:
        return dl
    return longest_us(spec) + 10 * kind["service_us"]


def knee_bound_us(cal):
    """The overhead knee's latency bound: 10 x stock's light-load p99."""
    p = (cal or {}).get("stock_light_p99_us")
    return KNEE_BOUND_FACTOR * p if p else None


def class_caps(spec, rule=None):
    """+cap's cap per class in us, every class including HIGH (a class with
    no kind gets none: 0). A workload may state them ("cap_us": {"high": ..,
    "normal": .., "low": ..}); otherwise each class's cap is derived by
    CAP_RULE from its kinds, taking the largest over the class's kinds (the
    deferred kind, e.g. long in duration, loose in mixed's HIGH)."""
    if "cap_us" in spec:
        return dict(spec["cap_us"])
    rule = rule or CAP_RULE
    caps = {}
    for k in spec["kinds"]:
        cls, _, _ = hint_fields(k)
        c = slo_us(spec, k) - k["service_us"]
        if rule == "slo-own-longest":
            c -= longest_us(spec)
        elif rule != "slo-own":
            raise ValueError("unknown CAP_RULE %s" % rule)
        caps[cls] = max(caps.get(cls, 0), c)
    return caps


def promote_us(spec, rule=None):
    """+promote's step X: the lowest class's cap / its steps to HIGH, so it
    reaches HIGH at its cap."""
    if "promote_us" in spec:
        return spec["promote_us"]
    caps = class_caps(spec, rule)
    for cls in ("low", "normal"):
        if cls in caps:
            return int(round(caps[cls] / STEPS_TO_HIGH[cls]))
    return 0


def option_lines(spec, opts):
    """Runtime config lines for a configuration's options."""
    out = []
    for o in opts:
        if o == "rx":
            out.append("runtime_sched_softirq_first 1")
        elif o == "cap":
            caps = class_caps(spec)
            out.append(OPTION_KNOBS["cap"].format(high=caps.get("high", 0),
                                                  normal=caps.get("normal", 0),
                                                  low=caps.get("low", 0)))
        elif o == "promote":
            out.append(OPTION_KNOBS["promote"].format(x=promote_us(spec)))
    return out


# ---- loading workloads ----------------------------------------------------

def load_workload(path, variant=None):
    """The workload spec with `variant` merged over the base; adds derived
    fields: id, variant, conns, slo per kind."""
    if not os.path.exists(path):
        path = os.path.join(HERE, "workloads", path if path.endswith(".json")
                            else path + ".json")
    with open(path) as f:
        base = json.load(f)
    spec = copy.deepcopy(base)
    variants = spec.pop("variants", {})
    if variant and variant != "base":
        if variant not in variants:
            raise SystemExit("workload %s has no variant %s (has: %s)" % (
                spec["id"], variant, ", ".join(variants) or "none"))
        spec.update(copy.deepcopy(variants[variant]))
    spec["variant"] = variant or "base"
    spec.setdefault("phases", ["search", "sweep"])
    spec["conns"] = spec.get("conns") or CONNS_PER_CORE * spec["server_kthreads"]
    spec["variant_names"] = ["base"] * (not base.get("no_base", False)) + list(variants)
    for c in spec["configs"]:
        parse_config(c)
    if "aa_groups" in spec:
        # every pair within each group (DESIGN.md 5), plus any listed pairs
        pairs = [list(p) for p in spec.get("aa_pairs", [])]
        for g in spec["aa_groups"]:
            pairs += [[g[i], g[j]] for i in range(len(g)) for j in range(i + 1, len(g))]
        spec["aa_pairs"] = pairs
    for a, b in spec.get("aa_pairs", []):
        if a not in spec["configs"] or b not in spec["configs"]:
            raise SystemExit("workload %s/%s: A/A pair %s = %s is not run" % (
                spec["id"], spec["variant"], a, b))
    return spec


def kind_names(spec):
    return [k["name"] for k in spec["kinds"]]


def kinds_by_class(spec):
    out = {}
    for k in spec["kinds"]:
        out.setdefault(hint_fields(k)[0], []).append(k["name"])
    return out


def handler_us(spec, cal, kind=None):
    """In-place handler time of one kind, or the request-weighted mean."""
    hu = cal["handler_us"]
    try:
        if kind is not None:
            return hu[str(kind["service_us"])]
        tot = sum(k["weight"] for k in spec["kinds"])
        return sum(k["weight"] * hu[str(k["service_us"])] for k in spec["kinds"]) / tot
    except KeyError as e:
        raise SystemExit("calibration.json has no handler time for service %s us" % e)


def rho_to_rps(spec, cal, rho):
    """Offered rate for utilisation rho = rate x mean handler time / cores."""
    return int(round(rho * spec["server_kthreads"] / handler_us(spec, cal) * 1e6, -2))


def rps_to_rho(spec, cal, rps):
    return rps * handler_us(spec, cal) / spec["server_kthreads"] / 1e6


def kinds_arg(spec, cal):
    """loadgen --kinds: name/constant:<iterations>/weight/deadline_us."""
    out = []
    for k in spec["kinds"]:
        work = int(round(k["service_us"] * cal["iters_per_us"]))
        _, dl, _ = hint_fields(k)
        out.append("%s/constant:%d/%s/%d" % (k["name"], work, k["weight"], dl))
    return ",".join(out)


def hintmap_arg(spec):
    """loadgen --hintmap: kind index = class:deadline_us:service_us."""
    return ",".join("%d=%s" % (i, k["hint"]) for i, k in enumerate(spec["kinds"])
                    if k.get("hint"))


def favoured(spec):
    return spec.get("favoured", [])


def deferred(spec):
    return spec.get("deferred", [])


def is_nan(x):
    return isinstance(x, float) and math.isnan(x)
