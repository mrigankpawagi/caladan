"""Textbook queueing predictions used by the v2 analysis (DESIGN-v2.md).

predictions() gives the predicted mean wait per policy and request kind, from
the workload's kinds and the in-place handler times in calibration.json:
  - FIFO, cores pooled into one M/G/k queue (Allen-Cunneen):
      Wq = ErlangC(k, a) / (k mu - lambda) * (1 + Cs^2) / 2
  - FIFO, each core its own M/G/1 queue with no stealing (Pollaczek-Khinchine):
      Wq = lambda_core E[S^2] / 2 / (1 - rho)
  - a priority order (non-preemptive): Cobham's split of the same residual
    term, W_c = W0 / ((1 - sigma_{c-1}) (1 - sigma_c)), with W0 = Wq (1 - rho)
    and sigma_c the load of classes c and above, so that it agrees with FIFO.
With hints set per request kind, every policy is a fixed ordering of the
kinds (kinds that tie are served FIFO among themselves).
"""

import math


def erlang_c(k, a):
    """Probability of waiting in M/M/k with offered load a = lambda / mu."""
    s = sum(a ** n / math.factorial(n) for n in range(k))
    t = a ** k / math.factorial(k) * k / (k - a)
    return t / (s + t)


def service_moments(spec, cal):
    """(p, s, E[S], E[S^2]): each kind's share of requests and handler time
    (us, from the in-place calibration), and the mix's first two moments."""
    kinds = spec["kinds"]
    tot = sum(x["weight"] for x in kinds)
    s = [cal["handler_us"][str(x["service_us"])] for x in kinds]
    p = [x["weight"] / tot for x in kinds]
    es = sum(pi * si for pi, si in zip(p, s))
    es2 = sum(pi * si * si for pi, si in zip(p, s))
    return p, s, es, es2


def predictions(spec, cal, rho, pooled=True):
    """Predicted mean wait (us) per policy and kind at utilisation rho
    (rho = rate x mean handler time / cores), or {} without rho: a dict
    {policy: {kind: wait}} for stock, fifo, prio, prio_edf, hinted and edf.
    pooled=True treats the cores as one M/G/k queue; pooled=False treats each
    core as its own M/G/1 queue."""
    if rho is None or not rho:
        return {}
    k = spec.get("rho_kthreads", spec["server_kthreads"])
    kinds = spec["kinds"]
    p, s, es, es2 = service_moments(spec, cal)
    cs2 = es2 / es ** 2 - 1
    lam = rho * k / es
    if pooled:
        wq = erlang_c(k, lam * es) / (k / es - lam) * (1 + cs2) / 2
    else:
        wq = (lam / k) * es2 / 2 / (1 - rho)
    w0 = wq * (1 - rho)

    def order_by(keyfn):
        res, sigma_prev = {}, 0.0
        for v in sorted(set(keyfn(x) for x in kinds)):
            members = [i for i, x in enumerate(kinds) if keyfn(x) == v]
            sigma = sigma_prev + sum(lam * p[i] * s[i] for i in members) / k
            for i in members:
                res[kinds[i]["name"]] = w0 / ((1 - sigma_prev) * (1 - sigma))
            sigma_prev = sigma
        return res

    def field(x, i):
        f = (x.get("hint") or "").split(":")
        v = f[i] if len(f) > i else ""
        return float(v) if v not in ("", "0") else math.inf

    rank = {"high": 1, "normal": 2, "low": 3}
    cls = lambda x: rank.get((x.get("hint") or "normal").split(":")[0], 2)
    return {"fifo": {x["name"]: wq for x in kinds},
            "prio": order_by(cls),
            "prio_edf": order_by(lambda x: (cls(x), field(x, 1))),
            "hinted": order_by(lambda x: (cls(x), field(x, 1), field(x, 2))),
            "edf": order_by(lambda x: field(x, 1)),
            "stock": {x["name"]: wq for x in kinds}}
