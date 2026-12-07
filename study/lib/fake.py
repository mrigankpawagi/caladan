"""Simulated nodes for run.py --fake and --dry-run: no hardware, no ssh.

FakeNode answers the commands run.py sends (builds, clock pinning, starting
the IOKernel and the server, the client's loadgen runs) from a toy model, so
run.py's whole control flow (searches, restarts, sweeps, collapses, knee
stages, the skew probe, resume, error retries) runs locally and writes a
real-format session that analyze.py can read. The numbers mean nothing.

The model: utilisation rho from the offered rate and the service times; a
shared queueing delay W = 8 us x 4/cores x rho/(1-rho), split by the
configuration (a priority order gives the classes it favours 0.15 W and the
deferred classes 2.75 W, more for LOW; +cap/+promote bound the deferred tail
near 500 us); requests beyond capacity (rho > 0.97) go unanswered, the most
deferred class first. Optional faults: a client run that fails (harness
error) or a client that falls short of the target (client-limited).
"""

import math
import random
import re
import shlex
import threading

from .remote import RemoteError

CLASS_OF = {"high": 1, "normal": 2, "low": 3}


class FakeWorld:
    """State shared by the fake server and client nodes."""

    def __init__(self, seed=0, faults=0.0, client_limited=0.0, client_max_rps=8e6,
                 stop_after=0, tap=False, host_prefix="fake", firmware="14.32.1020"):
        self.files = {}
        self.iok = set()
        self.server = None         # parsed server config while the server runs
        self.builds = {}
        self.rng = random.Random(seed)
        self.faults = faults
        self.client_limited = client_limited
        self.client_max_rps = client_max_rps
        self.lock = threading.Lock()
        self.log = []
        self.stop_after = stop_after   # simulate an interruption after this many client runs
        self.client_runs = 0
        self.tap = tap                 # every flow lands on server kthread 0 (a tap device)
        self.host_prefix = host_prefix # hostnames: <prefix>-server, <prefix>-client
        self.firmware = firmware       # NIC firmware version both nodes report


class FakeNode:
    def __init__(self, name, world, ssh="fake", echo=False):
        self.name, self.world, self.ssh, self.echo = name, world, ssh + ":" + name, echo

    def _say(self, kind, text):
        self.world.log.append((self.name, kind, text))
        if self.echo:
            print("[%s %s] %s" % (self.name, kind, text), flush=True)

    # -- the Node interface --
    def run(self, cmd, timeout=120, check=True):
        self._say("run", cmd)
        w = self.world
        with w.lock:
            if "pkill" in cmd and "iokerneld" in cmd:
                w.iok.discard(self.name)
                if self.name == "server":
                    w.server = None
                return ""
            m = re.search(r"cat (\S+)/\.study_build", cmd)
            if m:
                return w.builds.get((self.name, m.group(1)), "") + "\n"
            m = re.search(r"echo '([^']*)' > (\S+)/\.study_build", cmd)
            if m:
                w.builds[(self.name, m.group(2))] = m.group(1)
                return ""
            if "ethtool -i" in cmd:
                return ("dev=fake0\ndriver: mlx5_core\nfirmware-version: %s (FAKE)\n"
                        "host=%s-%s\ncpu=Fake CPU\nnproc=10\n" % (
                            w.firmware, w.host_prefix, self.name))
            if cmd.strip() == "hostname":
                return "%s-%s\n" % (w.host_prefix, self.name)
            if "scaling_governor" in cmd:
                return "performance\n1\n     10 cpu MHz\t\t: 2400.000\n"
            if "grep MHz" in cmd:
                return "     10 cpu MHz\t\t: 2400.000\n"
            if "--calibrate" in cmd:
                return "100 us: 31900 iterations\n" * 3
            if "--mode runtime-client" in cmd:
                return self._client(cmd)
            return ""

    def bg(self, cmd, log):
        self._say("bg", cmd + "  > " + log)
        w = self.world
        with w.lock:
            if "iokerneld" in cmd:
                w.iok.add(self.name)
            elif "spawner-server" in cmd:
                if "server" not in w.iok:
                    w.files[log] = "PANIC: no iokernel\n"
                    return
                m = re.search(r"--config (\S+)", cmd)
                w.server = _parse_config(w.files.get((self.name, m.group(1)), ""))
                w.server["stock"] = "--ignore-hints" in cmd
                w.files[log] = "hints: applying\n"
            else:
                w.files[log] = ""

    def put(self, text, path):
        self._say("put", "%s <<\n%s" % (path, text.rstrip()))
        with self.world.lock:
            self.world.files[(self.name, path)] = text

    def wait_for(self, path, pattern, timeout, fail_pattern=None):
        self._say("wait", "%s /%s/" % (path, pattern))
        w = self.world
        with w.lock:
            if "iok" in path:
                if self.name in w.iok:
                    return "running dataplane"
                raise RemoteError("%s: iokernel not running" % self.name)
            text = w.files.get(path, "")
            if fail_pattern and re.search(fail_pattern, text):
                raise RemoteError("%s: %s" % (self.name, text.strip()))
            if re.search(pattern, text, re.M):
                return text.strip()
        raise RemoteError("%s: timed out waiting for /%s/ in %s" % (self.name, pattern, path))

    # -- the client's loadgen --
    def _client(self, cmd):
        w = self.world
        srv = w.server
        if srv is None or "client" not in w.iok and self.name == "client":
            return "thread 'main' panicked: no server\nCLIENT_EXIT=101\n"
        w.client_runs += 1
        if w.stop_after and w.client_runs > w.stop_after:
            raise KeyboardInterrupt("fake interruption")
        if w.faults and w.rng.random() < w.faults:
            raise RemoteError("client: fake fault (connection reset)")
        args = shlex.split(cmd.split("&&", 1)[1].split("2>&1")[0])
        opt = {}
        for i, a in enumerate(args):
            if a.startswith("--") and i + 1 < len(args) and not args[i + 1].startswith("--"):
                opt[a[2:]] = args[i + 1]
        rps = float(opt["mpps"]) * 1e6
        conns = int(opt.get("conns", 64))
        weights = ([float(x) for x in opt["conn-weights"].split(",")]
                   if "conn-weights" in opt else [1.0] * conns)
        kinds = []
        for spec in opt["kinds"].split(","):
            name, dist, weight, dl = spec.split("/")
            kinds.append({"name": name, "iters": int(dist.split(":")[1]),
                          "weight": float(weight), "deadline": int(dl)})
        hint = srv.get("hintmap", {})
        return _synth_output(w.rng, srv, kinds, hint, rps, conns, weights, w)


def _parse_config(text):
    cfg = {"kthreads": 4, "policy": "fifo", "opts": set()}
    for line in text.splitlines():
        f = line.split()
        if not f:
            continue
        if f[0] == "runtime_kthreads":
            cfg["kthreads"] = int(f[1])
        elif f[0] == "runtime_sched_policy":
            cfg["policy"] = f[1]
        elif f[0] == "runtime_sched_softirq_first":
            cfg["opts"].add("rx")
        elif f[0].startswith("runtime_sched_cap"):
            cfg["opts"].add("cap")
        elif f[0].startswith("runtime_sched_promote"):
            cfg["opts"].add("promote")
        elif f[0] == "runtime_sched_stats":
            cfg["stats"] = f[1] == "1"
    return cfg


def _synth_output(rng, srv, kinds, hint, rps, conns, weights, world):
    k = srv["kthreads"]
    iters_per_us = 319.0
    tot_w = sum(x["weight"] for x in kinds)
    svc = {x["name"]: x["iters"] / iters_per_us + 0.2 for x in kinds}
    share = {x["name"]: x["weight"] / tot_w for x in kinds}
    mean_svc = sum(share[n] * svc[n] for n in svc)
    if world.client_limited and rng.random() < world.client_limited:
        sent_frac = 0.9
    else:
        sent_frac = min(1.0, world.client_max_rps / rps) * (0.995 + 0.004 * rng.random())
    sent_rps = rps * sent_frac
    rho = sent_rps * mean_svc / k / 1e6
    # the class order the configuration imposes: rank 0 = first
    pol = "fifo" if srv.get("stock") else srv["policy"]
    deadline = {x["name"]: x["deadline"] for x in kinds}
    long_ = max(svc.values())

    def cls(n):  # the class from the kind's name heuristics (the fake has no hint map)
        if n in ("short", "tight", "tiny", "tiny-h", "loose"):
            return 1
        if n in ("batch", "tiny-l"):
            return 3
        return 2

    if pol == "fifo":
        rank = {n: 0 for n in svc}
    elif pol == "edf":
        rank = {n: deadline[n] or 10 ** 9 for n in svc}
    elif pol == "prio":
        rank = {n: cls(n) for n in svc}
    else:  # prio_edf, hinted: class, then deadline, then duration
        rank = {n: (cls(n), deadline[n] or 10 ** 9, svc[n] if pol == "hinted" else 0) for n in svc}
    order = sorted(set(rank.values()))
    pos = {n: order.index(rank[n]) for n in svc}
    nlev = len(order)
    eff = min(rho, 0.995)
    W = 8.0 * 4 / k * eff / (1 - eff) * (mean_svc / 15.0)
    lines = ["Group, Distribution, Target, Actual, Dropped, Schedule Adherance, Min, Median, "
             "90th, 99th, 99.9th, 99.99th, Max, ClientDeadlineMet, Start, StartTsc, CPU Used (%)"]
    over = max(0.0, rho - 0.97)
    rows, means, counts, segs, waits = [], {}, {}, [], []
    tot_sent = tot_ans = 0
    measure_n = int(sent_rps * 3.6)
    agg_p99 = 0.0
    for n in svc:
        if nlev == 1:
            wait = W
        else:
            f = pos[n] / (nlev - 1)
            wait = W * (0.15 + 2.6 * f * f)
        if ("cap" in srv["opts"] or "promote" in srv["opts"]) and pos[n] == nlev - 1 and nlev > 1:
            wait = min(wait, 95.0) * 1.05
            if pos[n] == 0:
                wait *= 1.1
        noise = math.exp(rng.gauss(0, 0.03))
        p99 = (svc[n] + 12 + 4.6 * wait) * noise
        # overload: the most deferred go unanswered first
        drop = 0.0
        if over > 0:
            drop = min(0.9, over * (3 if nlev == 1 else 1 + 6 * pos[n] / max(1, nlev - 1)))
        sent_n = int(measure_n * share[n])
        ans_n = int(sent_n * (1 - drop))
        tot_sent += sent_n
        tot_ans += ans_n
        p99s = [p99 * 0.1, p99 * 0.3, p99 * 0.6, p99, p99 * 1.4, p99 * 1.9, p99 * 2.6]
        if sent_n and (sent_n - ans_n) / sent_n > 0.01:
            p99s[3:6] = [float("inf")] * 3
        agg_p99 = max(agg_p99, p99s[3])
        s_rps, a_rps = int(sent_rps * share[n]), int(sent_rps * share[n] * (1 - drop))
        rows.append("kind:%s, mix, %d, %d, %d, -, %s, -, 0, 0" % (
            n, s_rps, a_rps, sent_n - ans_n, ", ".join("%.1f" % v for v in p99s)))
        means[n] = svc[n] + 12 + wait
        counts[n] = (sent_n, ans_n)
        segs.append("Segments: kind:%s mean n=%d lag=-3.00 in=8.00 rq=%.2f svc=%.2f out=2.00 "
                    "stolen=%.1f%% pktstolen=%.1f%% | tail99 n=%d lag=-3.00 in=30.00 rq=%.2f "
                    "svc=%.2f out=2.00 stolen=%.1f%% pktstolen=%.1f%% | tscerr mean=0.50 max=2.00"
                    % (n, ans_n, wait, svc[n], 10 + 5 * pos[n], 30.0, max(1, ans_n // 100),
                       4 * wait, svc[n] * 1.1, 20.0, 5.0))
        waits.append("Waits: kind:%s n=%d rq_p999=%.2f rq_max=%.2f svc_p999=%.2f svc_max=%.2f"
                     % (n, ans_n, 6 * wait, 9 * wait + 20, svc[n] * 1.2, svc[n] * 1.5))
    aproc = "%d, %d, %d, 99.90" % (int(sent_rps), int(sent_rps * tot_ans / max(1, tot_sent)),
                                   tot_sent - tot_ans)
    lat = [5.0, 15.0, 40.0, agg_p99, agg_p99 * 1.4, agg_p99 * 1.9, agg_p99 * 2.6]
    if tot_sent and (tot_sent - tot_ans) / tot_sent > 0.01:
        lat[3:6] = [float("inf")] * 3
    out = lines + ["all, mix, %s, %s, -, 0, 0, %.2f%%" % (
        aproc, ", ".join("%.1f" % v for v in lat), 100 * min(1, rho))]
    out += sorted(rows)
    out.append("Means: all=%.2f %s" % (sum(means[n] * share[n] for n in means),
                                       " ".join("kind:%s=%.2f" % (n, means[n]) for n in sorted(means))))
    out.append("Counts: all=%d/%d %s" % (tot_sent, tot_ans, " ".join(
        "kind:%s=%d/%d" % (n, counts[n][0], counts[n][1]) for n in sorted(counts))))
    out += sorted(segs) + sorted(waits)
    # requests per server RX kthread: connection i goes to (i * 7 + 3) % k
    rx_of = (lambda i: 0) if world.tap else (lambda i: (i * 7 + 3) % k)
    perk = [0.0] * k
    for i in range(conns):
        perk[rx_of(i)] += weights[i]
    tw = sum(perk)
    out.append("RxKthreads: " + " ".join("%d=%d" % (j, int(tot_ans * perk[j] / tw)) for j in range(k)))
    out.append("ConnRx: " + " ".join("%d=%d" % (i, rx_of(i)) for i in range(conns)))
    tsc = int(2.4e9 * 4)
    busy = int(tsc * k * min(1.0, rho))
    # overload: the 32-slot rings fill and threads wait in the overflow list
    ovf = int(tot_sent * max(0.0, rho - 0.95) * 4)
    stats = ""
    if srv.get("stats"):
        picks = {1: 0, 2: 0, 3: 0}
        for n in svc:
            picks[cls(n)] += counts[n][1]
        stats = (" pick_high=%d pick_normal=%d pick_low=%d pick_softirq=%d pick_calls=%d "
                 "pick_cycles=%d pick_overdue=%d pick_promoted=%d"
                 % (picks[1], picks[2], picks[3], tot_ans // 2, tot_ans, tot_ans * 60,
                    tot_ans // 50 if "cap" in srv["opts"] else 0,
                    tot_ans // 40 if "promote" in srv["opts"] else 0))
    out.append("RtStats: cycles_per_us=2400 program_cycles=%d sched_cycles=%d tsc=%d "
               "threads_stolen=%d softirqs_stolen=%d softirqs_local=%d rx_packets=%d drops=0 "
               "rq_overflow=%d hinted_overflow=%d%s"
               % (int(busy * 0.85), int(busy * 0.15), tsc, tot_ans // 10, tot_ans // 3,
                  tot_ans // 2, tot_ans, ovf, 0 if srv.get("stock") else ovf, stats))
    if sent_frac < 0.95:
        out.append("Aborting: schedule adherance is low - the client is saturating.")
    out.append("CLIENT_EXIT=0")
    return "\n".join(out) + "\n"
