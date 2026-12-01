"""A small discrete-event simulation of the study's workloads (DESIGN.md
section 9: the tails behind P2, P4, P5 and the SLO-loads the model of
lib/queueing.py cannot give).

What it models
  - Poisson arrivals at rate lambda = rho x cores / mean handler time (the
    harness's rho, lib/spec.py rho_to_rps); each request's kind drawn by
    weight. Common random numbers: for one seed the unit inter-arrival gaps,
    kinds and cores are the same at every rho, so levels differ only in rate.
  - a constant service time per kind: its in-place handler time
    (calibration.json, else the earlier round's), the time a core is busy
  - k cores, non-preemptive:
      pooled   one shared queue, any idle core takes the next request (the
               approximation behind DESIGN.md's simulated numbers)
      percore  each request lands on one core (uniformly, or by `shares`
               for the skewed variant); an idle core with an empty queue
               steals the oldest half of another core's queue (the first
               non-empty one from a random start), like Caladan's kthreads
  - the policies of runtime/sched_policy.h, on the same sort-key semantics:
      fifo      oldest first
      prio      class (HIGH < NORMAL < LOW), then oldest
      prio_edf  class, then absolute deadline (arrival + relative), then oldest
      hinted    class, deadline, then duration hint, then oldest
      edf       absolute deadline only (none sorts last), then oldest
    a missing hint sorts last; ties go to the oldest (the earliest ring slot)
      +cap      a request that has waited more than its class's cap (> cap,
                0 = none) is overdue; overdue requests run first, oldest
                first; otherwise the policy decides
      +promote  for each X waited (> X, > 2X) the class rises one step, never
                above HIGH; the policy orders by the raised class and the rest
                of the key
      +rx       not modelled (packet processing is outside the model): +rx
                is simulated as its plain policy
  - the runqueue ring (pooled: 32 slots per core): the policy orders only
    the requests in the ring; the others wait in an overflow list that
    admits them in arrival order (so in overload, arrival order decides:
    DESIGN.md P10). Not modelled per core.
  - a constant network and receive path, added to every request's latency
    (DESIGN.md: 15-25 us); helper threads and packet processing are not
    modelled. A request's wait (for +cap, +promote) runs from its arrival,
    as enqueue_tsc is set when a thread is readied, overflow list included.

Every request of one kind has the same hints, so within a kind the policy
order is arrival order (an older request of a kind has an earlier deadline,
a longer wait and so a class at least as high). The simulation therefore
keeps one FIFO per kind and compares only the kinds' oldest requests.

Outputs per kind: latency p99, p99.9, mean and max (with the path), runqueue
wait mean and max, sent and answered (completed by the last arrival + 1 ms;
DRAIN_US). The pass rule is the harness's (lib/rules.py evaluate_level:
every kind served and meeting its SLO), and the SLO-load search is the
harness's bisection (lib/rules.py Search).

  ./analyze.py --simulate [workload ...]   results/model-sim.md
"""

import heapq
import math
import random
from collections import deque

import numpy as np

from . import rules
from . import spec as S

INF = math.inf
RING_SLOTS = 32          # runtime RUNTIME_RQ_SIZE: slots per kthread's ring
DRAIN_US = 1000.0        # a request completed later than last arrival + this is unanswered
DISCARD_FRAC = S.DISCARD_PCT / 100.0
LEVEL_US = S.LEVEL_MEASURE_S * 1e6   # a simulated level: the harness's measured 4 s
N_REQUESTS = None        # requests per level: None = as many as arrive in LEVEL_US
SEEDS = (1, 2, 3)
PATHS_US = (15.0, 25.0)
CLASS_KEY = {"high": 1, "normal": 2, "low": 3}


# ---- kinds and pick functions ---------------------------------------------

def kind_table(spec, cal=None):
    """Per kind: (name, class key 1-3, relative deadline or INF, duration
    hint or INF, service time in us). Service time = the in-place handler
    time from cal["handler_us"] if there, else the nominal service time."""
    hu = (cal or {}).get("handler_us") or {}
    out = []
    for k in spec["kinds"]:
        cls, dl, du = S.hint_fields(k)
        svc = float(hu.get(str(k["service_us"]), k["service_us"]))
        out.append((k["name"], CLASS_KEY[cls], float(dl) if dl else INF,
                    float(du) if du else INF, svc))
    return out


def option_settings(spec, config):
    """(policy, cap per class key {1,2,3} in us (0 = none) or None, promote X
    or None) as lib/spec.py derives them for the runtime."""
    policy, opts, _ = S.parse_config(config)
    if policy == S.STOCK:
        policy = "fifo"
    caps = promote = None
    if "cap" in opts:
        c = S.class_caps(spec)
        caps = {1: float(c.get("high", 0)), 2: float(c.get("normal", 0)),
                3: float(c.get("low", 0))}
    if "promote" in opts:
        promote = float(S.promote_us(spec))
    return policy, caps, promote


def sort_key(policy, cls, dl_abs, dur):
    """The order of sched_policy.h: smaller runs first (equal keys: the
    earlier ring slot)."""
    if policy == "fifo":
        return ()
    if policy == "prio":
        return (cls,)
    if policy == "prio_edf":
        return (cls, dl_abs)
    if policy == "hinted":
        return (cls, dl_abs, dur)
    if policy == "edf":
        return (dl_abs,)
    raise ValueError("unknown policy %s" % policy)


def promoted_class(cls, wait, x):
    """+promote: one step per X waited (strictly more), never above HIGH."""
    up = (wait > x) + (wait > 2 * x)
    return max(1, cls - up)


def choose(policy, cands, now, caps=None, promote=None):
    """Picks one of `cands`, the queued requests in ring order (oldest slot
    first), each (class key, relative deadline, duration, arrival time)
    (absolute deadline = arrival + relative), at time `now`; returns its
    index. The rule of sched_policy.h's choose functions (without helper
    threads): +cap's overdue requests first, the earliest arrival first;
    otherwise the smallest key, ties to the earliest slot."""
    if caps:
        best, oldest = None, INF
        for i, (cls, dl, du, a) in enumerate(cands):
            c = caps.get(cls, 0.0)
            if c and now - a > c and a < oldest:
                best, oldest = i, a
        if best is not None:
            return best
    best, bkey = 0, None
    for i, (cls, dl, du, a) in enumerate(cands):
        if promote:
            cls = promoted_class(cls, now - a, promote)
        k = sort_key(policy, cls, a + dl, du)
        if bkey is None or k < bkey:
            best, bkey = i, k
    return best


def _picker(policy, kt, arr, caps, promote):
    """A fast pick over per-kind FIFOs: returns the kind whose oldest request
    runs next, or -1 if all are empty. The ring holds requests in arrival
    order, so the earlier ring slot of choose() is the earlier arrival."""
    K = len(kt)
    cls = [k[1] for k in kt]
    dl = [k[2] for k in kt]
    du = [k[3] for k in kt]
    capk = [(caps or {}).get(c, 0.0) for c in cls] if caps else None
    X = promote

    def pick(queues, now, limit=None):
        """limit: only requests with an index below it are in the ring."""
        best, bkey = -1, None
        if capk:
            oldest = INF
            for j in range(K):
                q = queues[j]
                if q and (limit is None or q[0] < limit):
                    a = arr[q[0]]
                    if capk[j] and now - a > capk[j] and a < oldest:
                        best, oldest = j, a
            if best >= 0:
                return best
        for j in range(K):
            q = queues[j]
            if not q or (limit is not None and q[0] >= limit):
                continue
            a = arr[q[0]]
            c = cls[j]
            if X:
                w = now - a
                c = max(1, c - (w > X) - (w > 2 * X))
            if policy == "fifo":
                key = (a,)
            elif policy == "prio":
                key = (c, a)
            elif policy == "prio_edf":
                key = (c, a + dl[j], a)
            elif policy == "hinted":
                key = (c, a + dl[j], du[j], a)
            else:
                key = (a + dl[j], a)
            if bkey is None or key < bkey:
                best, bkey = j, key
        return best
    return pick


# ---- arrivals --------------------------------------------------------------

_ARRIVALS = {}


def arrivals(spec, seed, n, cores=1, shares=None):
    """(unit gaps cumulated, kind index, core index) for one seed: common
    random numbers across rates and configurations."""
    key = (tuple(k["weight"] for k in spec["kinds"]), seed, n, cores, tuple(shares or ()))
    if key in _ARRIVALS:
        return _ARRIVALS[key]
    rng = random.Random("sim|%s|%d" % (key[0], seed))
    w = [k["weight"] for k in spec["kinds"]]
    tot = sum(w)
    cum, s = [], 0.0
    for x in w:
        s += x / tot
        cum.append(s)
    cs = shares or [1.0 / cores] * cores
    ccum, s = [], 0.0
    for x in cs:
        s += x / sum(cs)
        ccum.append(s)
    t, ts, ks, cr = 0.0, [], [], []
    for _ in range(n):
        t += rng.expovariate(1.0)
        ts.append(t)
        u = rng.random()
        ks.append(next((j for j, c in enumerate(cum) if u < c), len(w) - 1))
        u = rng.random()
        cr.append(next((j for j, c in enumerate(ccum) if u < c), len(cs) - 1))
    _ARRIVALS[key] = (ts, ks, cr)
    return _ARRIVALS[key]


# ---- the two machines -------------------------------------------------------

def _run_pooled(arr, kinds, svc, k, pick, t_stop, ring=None):
    """One shared queue, k cores. Returns start times (None: never started).

    ring: the runqueue's slots (None: unbounded). The policy sees only the
    requests in the ring; the rest wait in an overflow list that admits them
    in arrival order as slots free up, so the ring always holds the oldest
    queued requests: those with an index below `bound`."""
    N = len(arr)
    start = [None] * N
    queues = [deque() for _ in svc]
    nq = 0
    busy = []
    free = k
    i = 0
    bound, in_ring = 0, 0
    while True:
        ta = arr[i] if i < N else INF
        if busy and busy[0] <= ta:
            now = heapq.heappop(busy)
            if now > t_stop:
                break
            if nq:
                j = pick(queues, now, bound if ring else None)
                r = queues[j].popleft()
                nq -= 1
                start[r] = now
                heapq.heappush(busy, now + svc[j])
                if ring:
                    in_ring -= 1
                    if bound < i:           # admit the oldest overflowed request
                        bound += 1
                        in_ring += 1
            else:
                free += 1
        elif i < N:
            j = kinds[i]
            if free:
                free -= 1
                start[i] = ta
                heapq.heappush(busy, ta + svc[j])
                bound = i + 1
            else:
                queues[j].append(i)
                nq += 1
                if ring and in_ring < ring and bound == i:
                    in_ring += 1
                    bound = i + 1
            i += 1
        else:
            break
    return start


def _run_percore(arr, kinds, cores_of, svc, k, pick, t_stop, rng):
    """One queue per core; an idle core with an empty queue steals the
    oldest half of the first non-empty queue from a random start."""
    N = len(arr)
    K = len(svc)
    start = [None] * N
    queues = [[deque() for _ in range(K)] for _ in range(k)]
    nq = [0] * k
    idle = [True] * k
    events = []        # (completion time, core)

    def run_next(c, now):
        j = pick(queues[c], now)
        r = queues[c][j].popleft()
        nq[c] -= 1
        start[r] = now
        idle[c] = False
        heapq.heappush(events, (now + svc[j], c))

    def steal(thief, now):
        off = rng.randrange(k)
        for d in range(k):
            v = (off + d) % k
            if v == thief or not nq[v]:
                continue
            m = (nq[v] + 1) // 2
            for _ in range(m):
                # the victim's oldest request across its kind FIFOs
                jb, ab = -1, INF
                for j in range(K):
                    q = queues[v][j]
                    if q and arr[q[0]] < ab:
                        jb, ab = j, arr[q[0]]
                queues[thief][jb].append(queues[v][jb].popleft())
            nq[v] -= m
            nq[thief] += m
            return True
        return False

    i = 0
    while True:
        ta = arr[i] if i < N else INF
        if events and events[0][0] <= ta:
            now, c = heapq.heappop(events)
            if now > t_stop:
                break
            idle[c] = True
            if nq[c] or steal(c, now):
                run_next(c, now)
        elif i < N:
            c = cores_of[i]
            queues[c][kinds[i]].append(i)
            nq[c] += 1
            if idle[c]:
                run_next(c, ta)
            else:
                for d in range(k):
                    if idle[d] and steal(d, ta):
                        run_next(d, ta)
                        break
            i += 1
        else:
            break
    return start


# ---- one level --------------------------------------------------------------

def simulate(spec, config, rho, seed=1, n=N_REQUESTS, mode="pooled", cal=None, shares=None,
             ring=True):
    """Simulates one level: the arrivals of LEVEL_US (n=None) or n requests.
    Returns {"rho", "duration_us", "kinds": {name:
    {sent, answered, p99, p999, mean, max, wait_mean, wait_p99, wait_max}},
    "all": {...}}; latencies exclude the network path (add it with
    with_path or level_rows). Requests in the first 10% of the arrivals
    are discarded, as in the harness."""
    kt = kind_table(spec, cal)
    policy, caps, promote = option_settings(spec, config)
    cores = spec["server_kthreads"]
    w = [k["weight"] for k in spec["kinds"]]
    mean_svc = sum(wi * k[4] for wi, k in zip(w, kt)) / sum(w)
    lam = rho * cores / mean_svc                 # requests per us
    if n is None:
        # the same unit-gap sequence at every rate (common random numbers):
        # generate enough and keep the arrivals within LEVEL_US
        m = int(lam * LEVEL_US * 1.01 + 10 * math.sqrt(lam * LEVEL_US) + 100)
        m = 1 << max(10, (m - 1).bit_length())      # few distinct lengths to cache
        ts, ks, cr = arrivals(spec, seed, m, cores, shares)
        n = next((i for i, t in enumerate(ts) if t > lam * LEVEL_US), len(ts))
        ts, ks, cr = ts[:n], ks[:n], cr[:n]
    else:
        ts, ks, cr = arrivals(spec, seed, n, cores, shares)
    arr = [t / lam for t in ts]
    svc = [k[4] for k in kt]
    pick = _picker(policy, kt, arr, caps, promote)
    t_stop = arr[-1] + DRAIN_US
    if mode == "pooled":
        start = _run_pooled(arr, ks, svc, cores, pick, t_stop,
                            RING_SLOTS * cores if ring else None)
    elif mode == "percore":
        start = _run_percore(arr, ks, cr, svc, cores, pick, t_stop,
                             random.Random("steal|%d" % seed))
    else:
        raise ValueError("mode %s" % mode)
    first = int(n * DISCARD_FRAC)
    t0, t1 = arr[first], arr[-1]
    out = {"rho": rho, "config": config, "mode": mode, "seed": seed,
           "duration_us": t1 - t0, "kinds": {}}
    lat_all = []
    sent_all = ans_all = 0
    for j, k in enumerate(kt):
        idx = [r for r in range(first, n) if ks[r] == j]
        done = [r for r in idx if start[r] is not None and start[r] + svc[j] <= t_stop]
        waits = np.array([start[r] - arr[r] for r in done]) if done else np.array([])
        lat = waits + svc[j]
        out["kinds"][k[0]] = _stats(len(idx), len(done), lat, waits)
        lat_all.append(lat)
        sent_all += len(idx)
        ans_all += len(done)
    la = np.concatenate(lat_all) if lat_all else np.array([])
    out["all"] = _stats(sent_all, ans_all, la, None)
    return out


def _stats(sent, answered, lat, waits):
    d = {"sent": sent, "answered": answered}
    if len(lat):
        d.update(p99=float(np.percentile(lat, 99)), p999=float(np.percentile(lat, 99.9)),
                 mean=float(lat.mean()), max=float(lat.max()))
    else:
        d.update(p99=INF, p999=INF, mean=INF, max=INF)
    if waits is not None:
        if len(waits):
            d.update(wait_mean=float(waits.mean()), wait_p99=float(np.percentile(waits, 99)),
                     wait_max=float(waits.max()))
        else:
            d.update(wait_mean=INF, wait_p99=INF, wait_max=INF)
    return d


def with_path(st, path_us):
    """A kind's stats with the constant path added to its latencies."""
    d = dict(st)
    for f in ("p99", "p999", "mean", "max"):
        d[f] = st[f] + path_us
    return d


def level_rows(res, path_us):
    """The level as rows in the client-output format lib/rules.py reads."""
    D = res["duration_us"] / 1e6
    rows = []
    for g, st in [("all", res["all"])] + [("kind:" + n, s) for n, s in res["kinds"].items()]:
        s = with_path(st, path_us)
        rows.append({"group": g, "sent_n": s["sent"], "answered_n": s["answered"],
                     "sent_rps": s["sent"] / D if D else 0, "resp_rps": s["answered"] / D if D else 0,
                     "p99": s["p99"] if s["answered"] else None})
    return rows


def evaluate(spec, res, path_us):
    """The harness's pass rule on a simulated level (lib/rules.py)."""
    return rules.evaluate_level(level_rows(res, path_us), spec, None, None)


# ---- the SLO-load search ---------------------------------------------------

class Runner:
    """Memoises simulated levels so searches at several paths share them."""

    def __init__(self, n=N_REQUESTS, cal=None, mode="pooled"):
        self.n, self.cal, self.mode = n, cal, mode
        self.cache = {}

    def level(self, spec, config, rho, seed, shares=None):
        key = (spec["id"], spec.get("variant"), spec["server_kthreads"], config,
               round(rho, 4), seed, self.mode, tuple(shares or ()))
        if key not in self.cache:
            self.cache[key] = simulate(spec, config, rho, seed, self.n, self.mode, self.cal,
                                       shares)
        return self.cache[key]

    def slo_load(self, spec, config, seed, path_us, shares=None):
        """(value, censor, binding) by the harness's bisection."""
        s = rules.Search()
        while (lvl := s.next()) is not None:
            ev = evaluate(spec, self.level(spec, config, lvl / 100, seed, shares), path_us)
            s.record(lvl, "pass" if ev["passed"] else "fail", ev["binding"])
        return s.rho, s.censor, s.binding


def _slo_job(args):
    spec, config, seed, n, cal, mode, shares = args
    r = Runner(n, cal, mode)
    out = {}
    for p in PATHS_US:
        out[p] = r.slo_load(spec, config, seed, p, shares)
    return (spec["id"], spec.get("variant"), spec["server_kthreads"], config, seed, mode,
            tuple(shares or ())), out


def _level_job(args):
    spec, config, rho, seed, n, cal, mode, shares = args
    return ((spec["id"], spec.get("variant"), spec["server_kthreads"], config, round(rho, 4),
             seed, mode, tuple(shares or ())),
            simulate(spec, config, rho, seed, n, mode, cal, shares))


def run_jobs(fn, jobs, procs=None):
    """Runs jobs in worker processes (results are keyed, so the output does
    not depend on the order they finish in)."""
    import multiprocessing as mp
    import os
    procs = procs or min(len(jobs), max(1, (os.cpu_count() or 2) - 1), 64)
    if procs <= 1 or len(jobs) <= 1:
        return dict(map(fn, jobs))
    with mp.get_context("fork").Pool(procs) as pool:
        return dict(pool.map(fn, jobs, chunksize=1))
