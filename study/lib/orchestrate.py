"""run_all.sh: the whole study plan for one session, hardware and one or two
node pairs, resumable (rerun the same command after any interruption).

  ./run_all.sh --session main --hardware xl170 --pairs A,B

In order (every step a run.py command; its output goes to the terminal,
prefixed, and to data/<session>/logs/<pair>-<step>.log):

1. Calibration of the hardware, on the first pair, if
   data/calibration-<hardware>.json is missing or incomplete:
   loadgen --calibrate (iterations per us), cal-handler (defines rho),
   cal-stock (the knee bound), cal-client (client kthreads), each from the
   session data/calibration-<hardware>/. Another hardware's file is never
   touched.
0. Per pair: --pair-info (hostnames; NIC firmware against the hardware's
   minimum: below it, the run stops before anything runs).
2. Per pair, in parallel, once per node pair (by hostnames) and code
   version: cal-handler into
   data/<session>/setup/<pair>-<server>-<client>/ (handler times compared
   with the calibration's; > 2% is reported, DESIGN.md 8.5), and the smoke
   checks (class, mixed, overhead, deadlines, duration, class skew). A
   smoke failure stops everything with the pair, workload and log named
   (its smoke directory is moved aside, so the rerun smokes afresh).
3. The priority items (DESIGN.md 10; --items narrows them), one run.py
   --priority process per pair in parallel: each variant runs on one pair
   (variant locks), a variant the other pair holds is left to it. Further
   rounds (at most 3) pick up what a round left in error (cells in error,
   overhead 3class waiting for the base knee).
4. Pickbench on each pair's server (data/<session>/pickbench/).

Arguments after "--" go to every step-3 run.py (e.g. -- --repeats 1).
"""

import argparse
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import threading
import time

STUDY = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = os.path.join(STUDY, "run.py")
sys.path.insert(0, STUDY)
from lib import spec as S  # noqa: E402

SMOKE = [("class", "base"), ("mixed", "base"), ("overhead", "base"), ("deadlines", "base"),
         ("duration", "base"), ("class", "skew")]
# cal-client: only the kthread-count variants (write_calibration reads c2-c8;
# "all" would also run the base variant's levels, unused)
CAL_STEPS = [("cal-handler", "base"), ("cal-stock", "base"), ("cal-client", "c2,c4,c6,c8")]
HANDLER_TOL = 0.02
STOP_GRACE_S = 60  # after Ctrl-C: how long a run.py step may take to stop
_PRINT = threading.Lock()


def say(msg):
    with _PRINT:
        print(time.strftime("%H:%M:%S"), "[run_all]", msg, flush=True)


class Stop(RuntimeError):
    """A step failed in a way the operator must fix before rerunning."""


class Runner:
    def __init__(self, a):
        self.a = a
        self.root = os.path.join(a.data, a.session)
        self.logs = os.path.join(self.root, "logs")
        os.makedirs(self.logs, exist_ok=True)
        self.procs = set()

    def common(self):
        a = self.a
        out = ["--hardware", a.hardware, "--data", a.data]
        if a.fake:
            out.append("--fake")
            out += a.fake_args
        else:
            out += ["--nodes", a.nodes]
        return out

    def step(self, pair, name, argv, extra=()):
        """Runs one run.py command; returns (exit code, output)."""
        cmd = [sys.executable, RUN] + list(argv) + self.common() + list(extra)
        tag = "%s %s" % (pair or "-", name)
        path = os.path.join(self.logs, "%s-%s.log" % (pair or "all", re.sub(r"[^\w.-]+", "_", name)))
        say("%s: %s" % (tag, " ".join(os.path.relpath(c, STUDY) if c.startswith(STUDY) else c
                                       for c in cmd[1:])))
        out = []
        with open(path, "a") as lf:
            lf.write("\n# %s %s\n" % (time.strftime("%Y-%m-%dT%H:%M:%S"), " ".join(cmd)))
            p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                 cwd=STUDY, bufsize=1)

            def pump():
                for line in p.stdout:
                    out.append(line)
                    lf.write(line)
                    lf.flush()
                    if not self.a.quiet:
                        with _PRINT:
                            sys.stdout.write("[%s] %s" % (tag, line))
                            sys.stdout.flush()
            t = threading.Thread(target=pump, daemon=True)
            self.procs.add(p)
            t.start()
            try:
                while t.is_alive():
                    t.join(0.5)
                rc = p.wait()
            except KeyboardInterrupt:
                # let run.py end its cell (remote cleanup, logs, meta.json)
                # while its output still reaches the log
                self.settle()
                t.join(5)
                raise
            finally:
                self.procs.discard(p)
        if rc:
            say("%s: exit %d (log: %s)" % (tag, rc, os.path.relpath(path)))
        return rc, "".join(out)

    def must(self, pair, name, argv, extra=()):
        rc, out = self.step(pair, name, argv, extra)
        if rc:
            raise Stop("pair %s, %s failed (exit %d): see %s" % (
                pair, name, rc, os.path.join(self.logs, "%s-%s.log" % (pair or "all", name))))
        return out

    def parallel(self, fn, pairs):
        """fn(pair) for each pair in a thread; re-raises the first Stop."""
        res, errs = {}, []

        def one(p):
            try:
                res[p] = fn(p)
            except Exception as e:  # noqa: BLE001
                errs.append(e)
        ts = [threading.Thread(target=one, args=(p,), daemon=True) for p in pairs]
        for t in ts:
            t.start()
        for t in ts:
            while t.is_alive():
                t.join(0.5)
        if errs:
            raise errs[0]
        return res

    def settle(self, grace=STOP_GRACE_S):
        """After Ctrl-C: waits for the running run.py steps to stop. A
        Ctrl-C in the terminal reaches them too (one process group): each
        ends its cell attempt, kills the remote IOKernel and server, saves
        the logs, releases its variant lock and exits within seconds. One
        still running after `grace` s (only run_all.sh was signalled) gets
        SIGINT, and after twice that SIGTERM. A second Ctrl-C forces
        SIGTERM at once. Rerunning before they stopped would find the
        variants locked or have the old run kill the new run's servers."""
        live = [p for p in list(self.procs) if p.poll() is None]
        if not live:
            return
        say("interrupted: waiting for %d run.py step(s) to stop (kill the remote servers, save "
            "logs); Ctrl-C again to force" % len(live))
        t0 = time.time()
        sent = False
        try:
            while any(p.poll() is None for p in live):
                if not sent and time.time() - t0 > grace:
                    for p in live:
                        if p.poll() is None:
                            p.send_signal(signal.SIGINT)
                    sent = True
                if time.time() - t0 > 2 * grace:
                    break
                time.sleep(0.2)
        except KeyboardInterrupt:
            pass
        self.kill_all()

    def kill_all(self):
        for p in list(self.procs):
            try:
                if p.poll() is None:
                    p.terminate()
            except OSError:
                pass


# ---- 1. calibration -------------------------------------------------------

def service_times():
    out = set()
    for f in sorted(os.listdir(os.path.join(STUDY, "workloads"))):
        if f.endswith(".json") and not f.startswith("cal-"):
            sp = S.load_workload(f[:-5])
            for v in sp["variant_names"]:
                for k in S.load_workload(f[:-5], v)["kinds"]:
                    out.add(str(k["service_us"]))
    return out


def missing_calibration(cal):
    miss = []
    if not cal.get("iters_per_us"):
        miss.append("iters_per_us")
    hu = cal.get("handler_us") or {}
    gone = sorted(service_times() - {k for k, v in hu.items() if v}, key=float)
    if gone:
        miss.append("handler_us for %s us" % ",".join(gone))
    if not cal.get("stock_light_p99_us"):
        miss.append("stock_light_p99_us")
    if not cal.get("client_kthreads"):
        miss.append("client_kthreads")
    return miss


def load_json(path):
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return {}


# iters_per_us against cal-handler: a long service's handler time this far
# off the service time means the requests' work is not what the workloads
# name (every run would be mislabelled): stop before anything runs
ITERS_TOL = 0.25
ITERS_CHECK_MIN_US = 10


def inconsistent_calibration(cal, path):
    bad = ["%s us: handler %.2f us (%+.0f%%)" % (s, h, 100 * (h / float(s) - 1))
           for s, h in sorted((cal.get("handler_us") or {}).items(), key=lambda kv: float(kv[0]))
           if h and float(s) >= ITERS_CHECK_MIN_US and abs(h / float(s) - 1) > ITERS_TOL]
    if not bad:
        return None
    hs = [(float(s), h) for s, h in (cal.get("handler_us") or {}).items()
          if h and float(s) >= ITERS_CHECK_MIN_US]
    fix = cal.get("iters_per_us", 0) * sum(s for s, _ in hs) / sum(h for _, h in hs)
    d = os.path.join(os.path.dirname(path), os.path.splitext(os.path.basename(path))[0])
    return ("calibration %s: iters_per_us %s does not give the named service times (%s; more "
            "than %.0f%% off), so every run would be mislabelled. Replace the file with "
            "{\"iters_per_us_manual\": %.1f}, delete %s/cal-handler, cal-stock and cal-client "
            "(they ran with the wrong work), and rerun" % (
                os.path.relpath(path), cal.get("iters_per_us"), "; ".join(bad), 100 * ITERS_TOL,
                fix, os.path.relpath(d)))


def calibrate(r, hw, pair):
    a = r.a
    path = os.path.join(a.data, hw["calibration"])
    miss = missing_calibration(load_json(path))
    if not miss:
        bad = inconsistent_calibration(load_json(path), path)
        if bad:
            raise Stop(bad)
        say("calibration: %s is complete" % os.path.relpath(path))
        return
    csess = "calibration-%s" % a.hardware
    say("calibration of %s on pair %s (missing: %s) into %s" % (
        a.hardware, pair, "; ".join(miss), os.path.relpath(path)))
    if not load_json(path).get("iters_per_us"):
        if not os.path.exists(os.path.join(a.data, csess, "cal-iters", "iters.out")):
            r.must(pair, "cal-iters", ["--calibrate-iters", "--session", csess, "--pair", pair])
        r.must(pair, "write-calibration", ["--write-calibration", csess])
    for w, v in CAL_STEPS:
        r.must(pair, w, [w, "--variant", v, "--session", csess, "--pair", pair])
    r.must(pair, "write-calibration", ["--write-calibration", csess])
    miss = missing_calibration(load_json(path))
    if miss:
        raise Stop("calibration incomplete after its runs (%s): see %s and data/%s/" % (
            "; ".join(miss), os.path.relpath(path), csess))
    bad = inconsistent_calibration(load_json(path), path)
    if bad:
        raise Stop(bad)
    say("calibration: %s written" % os.path.relpath(path))


# ---- 2. a node pair's setup ------------------------------------------------

def short(h):
    return re.sub(r"[^\w-]+", "_", (h or "unknown").split(".")[0])


def check_pair(r, pair):
    a = r.a
    rc, out = r.step(pair, "pair-info", ["--pair-info", "--session", a.session, "--pair", pair])
    line = next((l for l in out.splitlines() if l.startswith("PAIRINFO ")), None)
    if line is None:
        raise Stop("pair %s: --pair-info failed (exit %d): see %s" % (
            pair, rc, os.path.join(r.logs, "%s-pair-info.log" % pair)))
    info = json.loads(line[len("PAIRINFO "):])
    if rc or info["problems"]:
        raise Stop("pair %s: %s" % (pair, "; ".join(info["problems"]) or "exit %d" % rc))
    return info


def setup_pair(r, hw, pair, info):
    a = r.a
    n = info["nodes"]
    sid = "%s-%s-%s" % (pair, short(n["server"].get("host")), short(n["client"].get("host")))
    sdir = os.path.join(r.root, "setup", sid)
    okf = os.path.join(sdir, "setup.json")
    done = load_json(okf)
    if done.get("code_key") == info["code_key"]:
        say("pair %s (%s): set up already (%s)" % (pair, sid, os.path.relpath(okf)))
        return info
    ssess = "%s/setup/%s" % (a.session, sid)
    say("pair %s: new node pair or code (%s): handler check and smoke" % (pair, sid))
    r.must(pair, "setup-cal-handler", ["cal-handler", "--session", ssess, "--pair", pair])
    pcal = os.path.join(sdir, "calibration-pair.json")
    r.must(pair, "setup-write-calibration", ["--write-calibration", ssess, "--calibration", pcal])
    main_hu = load_json(os.path.join(a.data, hw["calibration"])).get("handler_us") or {}
    diffs = {}
    for k, v in sorted((load_json(pcal).get("handler_us") or {}).items(), key=lambda kv: float(kv[0])):
        if main_hu.get(k) and v:
            d = v / main_hu[k] - 1
            diffs[k] = round(d, 4)
            if abs(d) > HANDLER_TOL:
                say("REPORT: pair %s (%s): handler time of the %s us service %.3f us vs "
                    "calibration's %.3f (%+.1f%% > %.0f%%; rho keeps the calibration's)" % (
                        pair, sid, k, v, main_hu[k], 100 * d, 100 * HANDLER_TOL))
    smoke_sess = ssess + "/smoke"
    for w, v in SMOKE:
        rc, _ = r.step(pair, "smoke-%s-%s" % (w, v),
                       [w, "--variant", v, "--smoke", "--session", smoke_sess, "--pair", pair])
        if rc:
            sd = os.path.join(sdir, "smoke")
            aside = os.path.join(sdir, "smoke-failed-%s" % time.strftime("%Y%m%dT%H%M%S"))
            if os.path.isdir(sd):
                shutil.move(sd, aside)
            raise Stop("pair %s (%s): smoke %s/%s FAILED (exit %d): see %s; its data moved to %s. "
                       "Fix the pair (or replace a node) and rerun the same command." % (
                           pair, sid, w, v, rc,
                           os.path.join(r.logs, "%s-smoke-%s-%s.log" % (pair, w, v)), aside))
    rec = {"pair": pair, "setup": sid, "code_key": info["code_key"], "code_sha": info["code_sha"],
           "nodes": n, "handler_us": load_json(pcal).get("handler_us"), "handler_vs_calibration":
           diffs, "smoke": "OK", "finished": time.strftime("%Y-%m-%dT%H:%M:%S")}
    os.makedirs(sdir, exist_ok=True)
    with open(okf, "w") as f:
        json.dump(rec, f, indent=1, sort_keys=True)
        f.write("\n")
    say("pair %s (%s): smoke OK" % (pair, sid))
    return info


# ---- 3, 4. the plan and pickbench -------------------------------------------

def run_plan(r, pairs):
    """One run.py --priority per pair, in parallel, in rounds until a round
    leaves nothing in error (run.py exit 0, or 5: it skipped only variants
    the other pair held, which that pair then finished, else it exits 3).
    A later round picks up cells in error and variants waiting for another
    (overhead 3class needs the base knee); at most 3 rounds."""
    a = r.a
    argv = ["--priority", a.items, "--session", a.session]
    for rnd in (1, 2, 3):
        res = r.parallel(lambda p: r.step(p, "plan-round%d" % rnd, argv + ["--pair", p],
                                          a.extra)[0], pairs)
        bad = [p for p in pairs if res[p] not in (0, 5)]
        if not bad:
            say("plan: round %d finished with nothing left" % rnd)
            return []
        say("plan: round %d left work on %s (cells in error, or a variant waiting for another)"
            % (rnd, ",".join(bad)))
    return bad


def main(argv=None):
    ap = argparse.ArgumentParser(prog="run_all.sh", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--session", required=True)
    ap.add_argument("--hardware", required=True, help="hardware/<NAME>.json: xl170, c6525")
    ap.add_argument("--pairs", required=True, help="A or A,B: entries of nodes.json's \"pairs\"")
    ap.add_argument("--data", default=os.environ.get("STUDY_DATA") or os.path.join(STUDY, "data"))
    ap.add_argument("--nodes", default=os.path.join(STUDY, "nodes.json"))
    ap.add_argument("--items", default=",".join(str(i) for i in range(1, 9)),
                    help="priority items (default: all, 1-8)")
    ap.add_argument("--no-pickbench", action="store_true")
    ap.add_argument("--quiet", action="store_true", help="steps' output only to the logs")
    ap.add_argument("--fake", action="store_true", help="simulated nodes (tests)")
    ap.add_argument("--fake-arg", dest="fake_args", action="append", default=[],
                    help=argparse.SUPPRESS)
    argv = list(sys.argv[1:] if argv is None else argv)
    extra = []
    if "--" in argv:
        i = argv.index("--")
        argv, extra = argv[:i], argv[i + 1:]
    a = ap.parse_args(argv)
    a.extra = extra
    a.data = os.path.abspath(a.data)
    pairs = [p for p in a.pairs.split(",") if p]
    if not 1 <= len(pairs) <= 2 or len(set(pairs)) != len(pairs):
        ap.error("--pairs: one or two distinct pairs (A or A,B)")
    hwp = os.path.join(STUDY, "hardware", "%s.json" % a.hardware)
    if not os.path.exists(hwp):
        ap.error("--hardware %s: no %s" % (a.hardware, os.path.relpath(hwp)))
    hw = load_json(hwp)
    if not a.fake:
        if not os.path.exists(a.nodes):
            ap.error("%s missing: copy nodes.json.example and fill in the pairs" % a.nodes)
        have = load_json(a.nodes).get("pairs") or {}
        gone = [p for p in pairs if p not in have]
        if gone:
            ap.error("nodes.json has no pair %s (has: %s)" % (",".join(gone), ",".join(sorted(have))))
    sj = load_json(os.path.join(a.data, a.session, "session.json"))
    if sj.get("hardware") and sj["hardware"] != a.hardware:
        ap.error("session %s is on hardware %s: choose another session name" % (
            a.session, sj["hardware"]))
    r = Runner(a)
    t0 = time.time()
    say("session %s, hardware %s, pairs %s, items %s, data %s" % (
        a.session, a.hardware, ",".join(pairs), a.items, a.data))
    try:
        infos = r.parallel(lambda p: check_pair(r, p), pairs)
        calibrate(r, hw, pairs[0])
        r.parallel(lambda p: setup_pair(r, hw, p, infos[p]), pairs)
        left = run_plan(r, pairs)
        if not a.no_pickbench:
            r.parallel(lambda p: r.must(p, "pickbench", ["--pickbench", "--session", a.session,
                                                         "--pair", p]), pairs)
    except Stop as e:
        say("STOPPED: %s" % e)
        return 1
    except KeyboardInterrupt:
        r.settle()
        say("interrupted: rerun the same command to resume")
        return 130
    say("finished in %.1f h" % ((time.time() - t0) / 3600))
    if left:
        say("NOT COMPLETE: work left on %s after three rounds (errors; see %s): rerun the same "
            "command" % (",".join(left), os.path.relpath(r.logs)))
        return 3
    say("complete: data in %s; figures: ./make_figures.sh %s%s" % (
        os.path.relpath(r.root), a.session,
        "" if a.data == os.path.join(STUDY, "data") else " --data %s" % a.data))
    return 0


if __name__ == "__main__":
    sys.exit(main())
