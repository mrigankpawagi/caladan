#!/usr/bin/env python3
"""Runs the study's workloads on two nodes (DESIGN.md section 8).

  ./run.py class --session main                     # base variant: 3 passes of searches + sweeps
  ./run.py class --variant overload --session main  # overload levels
  ./run.py class --variant all --session main       # base and every variant in turn
  ./run.py overhead --session main                  # knee: stage 1, then stage 2
  ./run.py class --session main --configs fifo,hinted --repeats 1
  ./run.py class --smoke                            # every configuration, one short level
  ./run.py class --dry-run                          # print every remote command (simulated nodes)
  ./run.py class --fake --session t                 # the whole flow on simulated nodes
  ./run.py --calibrate-iters --session cal          # loadgen --calibrate on the server
  ./run.py --write-calibration cal                  # data/calibration-<hw>.json from data/cal/cal-*
  ./run.py --plan                                   # DESIGN.md 10's priority items and windows
  ./run.py --priority 4,5,6 --session main --pair B # those items' variants in order (resumable)
  ./run.py --pair-info --session main --pair A      # hostnames, NIC firmware (checked), CPU
  ./run.py --pickbench --session main --pair A      # pickbench on the pair's server
  ./run.py --migrate results                        # old results/<W>/<S>/ -> data/<S>/<W>/

run_all.sh drives all of these for a whole session (README.md, Reproduce).
Every mode takes --hardware NAME (hardware/<NAME>.json: IOKernel arguments,
clock pinning, NIC firmware minimum, core limits, calibration file; required
on real nodes, default xl170 on simulated ones) and --data DIR (default
study/data, gitignored: every measured byte goes there).

Two pairs: nodes.json "pairs" {"A": {...}, "B": {...}}, chosen by --pair; two
processes may write one session (lib/results.py locks files and meta.json,
and each variant being run, so one variant runs on one pair at a time; a
variant the other pair holds is skipped). The pair is recorded per run and
cell.

A configuration is '<policy>[+rx][+cap][+promote][#copy]' (policy: fifo,
prio, prio_edf, hinted, edf) or 'stock' (fifo on a build with
CONFIG_THREAD_HINTS=n). The workload file lists the configurations, phases
and variants (workloads/<name>.json; lib/spec.py has the constants).

Phases (each one cell per configuration and repeat):
  search    SLO-load bisection (8.1): fresh IOKernel and server, 2 s warm-up at
            rho 0.3, levels 0.40, 1.00, then bisection to 0.01; the server is
            restarted (with warm-up) after a failed level; a client-limited
            level is rerun once
  sweep     rho 0.50 ... 1.00 by 0.05 on one server, low to high; restart after
            a collapse, stop after two collapses in a row (runtime_sched_stats 1)
  overload  rho 1.0, 1.1, 1.2, 1.3, a fresh server per level (runtime_sched_stats 1)
  knee      overhead (8.3): stage 1 (40 k grid, 1 repeat), stage 2 (10 k grid
            F-60k ... F+20k, 5 or 3 repeats, configurations and levels shuffled)
  levels    calibration: the listed rates once, a fresh server per level
A pass runs every configuration once, searches then sweeps, each in an order
shuffled by a seed (session, workload, variant, pass, phase) recorded in
meta.json. After 3 passes, if some configuration has a repeat whose SLO-load
is > 0.05 from both others, 2 more passes run (--no-extra disables).

Resuming: rerun the same command with the same --session; finished cells are
skipped, an interrupted cell starts again as a new attempt (the analysis reads
each cell's last finished attempt). Every level is appended to the CSVs as
soon as it finishes. A harness failure (ssh, crash) ends the cell's attempt
as an error, recorded; the cell is retried once.

Code under test: HEAD of this checkout, which must be clean in the code
directories and pushed. Both nodes build it with CONFIG_THREAD_HINTS=y and
CONFIG_SCHED_TRACE=y (and the server a stock build in repo_stock); a build is
keyed by the code directories' tree hashes, so commits to study/ alone do not
rebuild. Data: data/<session>/<workload>/ (lib/results.py); the hardware's
calibration is data/calibration-<hardware>.json (from the session
data/calibration-<hardware>/), copied into data/<session>/ at every run.
Every row and cell records hardware, pair, node hostnames and commit.
"""

import argparse
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lib import parse, results as R, rules, spec as S  # noqa: E402
from lib.remote import Node, RemoteError, parallel  # noqa: E402

CODE_DIRS = ["runtime", "iokernel", "inc", "base", "net", "bindings", "apps/loadgen",
             "build", "Makefile", "shared.mk"]
KILL = ("pkill -9 -x loadgen; sudo pkill -9 iokerneld; sleep 1; true")
LOADGEN = "apps/loadgen/target/release/loadgen"
SERVER_LOG, IOK_LOG = "/tmp/study_server.log", "/tmp/study_iok.log"


def log(msg):
    print(time.strftime("%H:%M:%S"), msg, flush=True)


class HarnessError(RuntimeError):
    pass


class FatalCellError(HarnessError):
    """A harness failure that a retry cannot fix: the cell is not retried."""


# ---- code and builds ------------------------------------------------------

def git(*args):
    return subprocess.check_output(["git", "-C", HERE] + list(args), text=True).strip()


def code_version(check=True):
    """(HEAD sha, code key). Refuses uncommitted code or an unpushed HEAD.
    The code key hashes the tree of every code directory, so it changes only
    when code under test changes."""
    root = git("rev-parse", "--show-toplevel")
    dirs = [d for d in CODE_DIRS if os.path.exists(os.path.join(root, d))]
    if check:
        dirty = git("status", "--porcelain", "--untracked-files=no", "--",
                    *[os.path.join(root, d) for d in dirs])
        if dirty:
            sys.exit("uncommitted changes to code under test; commit and push first:\n" + dirty)
    sha = git("rev-parse", "HEAD")
    if check and not git("branch", "-r", "--contains", sha):
        sys.exit("HEAD %s is not pushed" % sha[:10])
    trees = [git("rev-parse", "HEAD:%s" % d) for d in dirs]
    import hashlib
    key = hashlib.sha1(" ".join(trees).encode()).hexdigest()[:16]
    return sha, key


def build_cmd(cfg, repo, sha, key, flavour):
    """Shell command building `sha` in `repo` on a node: hints (both nodes) or
    stock (server, CONFIG_THREAD_HINTS=n). Both set CONFIG_SCHED_TRACE=y."""
    overrides = dict(cfg.get("build_config", {}))
    overrides["CONFIG_THREAD_HINTS"] = "y" if flavour == "hints" else "n"
    overrides["CONFIG_SCHED_TRACE"] = "y"
    sed = "; ".join(
        "(grep -q '^%s=' build/config && sed -i 's/^%s=.*/%s=%s/' build/config || "
        "echo '%s=%s' >> build/config)" % (k, k, k, v, k, v) for k, v in sorted(overrides.items()))
    jobs = cfg.get("make_jobs") or "$(nproc)"
    clone = ""
    if flavour == "stock":
        main = cfg["repo"]
        clone = ("[ -d {r} ] || git clone -q {m} {r}; cd {r}; "
                 "git remote set-url origin $(git -C {m} remote get-url origin); "
                 "[ -d deps/pcm/build ] || (cp -r {m}/deps {r}/ && cp -r {m}/rdma-core {r}/ && "
                 "cp -r {m}/dpdk {r}/); ").format(r=repo, m=main)
    return (
        "set -e; %s cd %s; git fetch -q origin; git checkout -q -f --detach %s; "
        "git checkout -q -- build/config; %s; "
        "make clean > /dev/null 2>&1; make -j%s > /tmp/study_make_%s.log 2>&1; "
        "make -C bindings/cc -j%s > /tmp/study_make_cc_%s.log 2>&1; "
        "cd apps/loadgen && touch build.rs src/main.rs; "
        "env %s cargo build --release > /tmp/study_cargo_%s.log 2>&1; "
        "echo '%s %s' > %s/.study_build"
        % (clone, repo, sha, sed, jobs, flavour, jobs, flavour, cfg.get("cargo_env", ""),
           flavour, key, flavour, repo))


def ensure_builds(cfg, nodes, sha, key, need_stock):
    """Builds the code on both nodes (hints) and the stock build on the
    server, unless the recorded build key already matches."""
    jobs = []
    for n in nodes.distinct():
        jobs.append((n, cfg["repo"], "hints"))
    if need_stock:
        jobs.append((nodes.server, cfg["repo_stock"], "stock"))

    def one(job):
        node, repo, flavour = job
        want = "%s %s" % (key, flavour)
        if node.run("cat %s/.study_build 2>/dev/null" % repo, check=False).strip() == want:
            return
        log("building %s (%s, code %s) on %s" % (sha[:10], flavour, key, node.name))
        node.run(build_cmd(cfg, repo, sha, key, flavour), timeout=3600)
    # the stock build may copy deps from the main checkout: build that first
    parallel(one, [j for j in jobs if j[2] == "hints"])
    parallel(one, [j for j in jobs if j[2] == "stock"])


def load_hardware(name):
    """hardware/<name>.json: the per-hardware settings (README.md)."""
    p = os.path.join(HERE, "hardware", "%s.json" % name)
    if not os.path.exists(p):
        have = sorted(f[:-5] for f in os.listdir(os.path.join(HERE, "hardware")) if f.endswith(".json"))
        sys.exit("--hardware %s: no hardware/%s.json (have: %s)" % (name, name, ", ".join(have)))
    with open(p) as f:
        hw = json.load(f)
    hw.setdefault("name", name)
    return hw


def apply_hardware(cfg, hw):
    """The profile's IOKernel arguments and clock command replace nodes.json's
    (a differing nodes.json value is reported and ignored)."""
    cfg = dict(cfg)
    for role in ("server", "client"):
        if role in cfg and "iokernel_args" in cfg[role]:
            if cfg[role]["iokernel_args"] != hw["iokernel_args"]:
                log("WARNING: nodes.json %s iokernel_args %r ignored: hardware %s uses %r" % (
                    role, cfg[role]["iokernel_args"], hw["name"], hw["iokernel_args"]))
            cfg[role] = {k: v for k, v in cfg[role].items() if k != "iokernel_args"}
    if cfg.get("iokernel_args") not in (None, hw["iokernel_args"]):
        log("WARNING: nodes.json iokernel_args %r ignored: hardware %s uses %r" % (
            cfg["iokernel_args"], hw["name"], hw["iokernel_args"]))
    cfg["iokernel_args"] = hw["iokernel_args"]
    if cfg.get("clock_cmd") and cfg["clock_cmd"] != hw["clock"]["cmd"]:
        log("WARNING: nodes.json clock_cmd ignored: hardware %s pins the clock by %s" % (
            hw["name"], hw["clock"]["method"]))
    cfg["clock_cmd"] = hw["clock"]["cmd"]
    return cfg


def check_spec_fits(spec, hw):
    if spec["server_kthreads"] > hw["max_server_kthreads"]:
        raise HarnessError("%s/%s needs %d server kthreads; hardware %s has at most %d" % (
            spec["id"], spec["variant"], spec["server_kthreads"], hw["name"],
            hw["max_server_kthreads"]))


def fw_tuple(v):
    return tuple(int(x) for x in re.findall(r"\d+", v or "")[:2])


def pair_info(cfg, nodes, hw):
    """Each node's hostname, NIC driver and firmware, CPU model and count.
    Checks the firmware against the hardware's minimum."""
    def one(role):
        node = nodes.server if role == "server" else nodes.client
        pci, ip = node_cfg(cfg, role, "nic_pci", ""), cfg[role]["ip"]
        out = node.run(
            "dev=$(ls /sys/bus/pci/devices/%s/net 2>/dev/null | head -1); "
            "[ -n \"$dev\" ] || dev=$(ip -o -4 addr | awk '$4 ~ /^%s\\//{print $2}' | head -1); "
            "echo \"dev=$dev\"; ethtool -i \"$dev\" 2>/dev/null | grep -E '^(driver|firmware-version):'; "
            "echo \"host=$(hostname)\"; echo \"cpu=$(lscpu | sed -n 's/^Model name: *//p')\"; "
            "echo \"nproc=$(nproc)\"" % (pci, ip.replace(".", "\\.")), timeout=60, check=False)
        info = {"ssh": node.ssh, "ip": ip, "nic_pci": pci}
        for line in out.splitlines():
            k, _, v = line.partition("=") if "=" in line.split(":")[0] else line.partition(":")
            k = k.strip()
            if k in ("dev", "host", "cpu", "nproc", "driver", "firmware-version"):
                info[{"firmware-version": "firmware", "dev": "nic_dev"}.get(k, k)] = v.strip()
        return role, info
    info = dict(parallel(one, ["server", "client"]))
    problems = []
    fmin = hw["nic"].get("firmware_min")
    for role, i in sorted(info.items()):
        if not i.get("host"):
            problems.append("%s: no hostname (ssh %s failed?)" % (role, i["ssh"]))
        if fmin and i.get("firmware"):
            if fw_tuple(i["firmware"]) < fw_tuple(fmin):
                problems.append("%s %s: NIC firmware %s < %s (%s): replace the node" % (
                    role, i.get("host"), i["firmware"], fmin, hw["nic"].get("why", "")))
        elif fmin:
            log("WARNING: %s %s: NIC firmware not readable (ethtool -i); check >= %s by hand" % (
                role, i.get("host"), fmin))
        if hw.get("cpu_match") and i.get("cpu") and hw["cpu_match"] not in i["cpu"]:
            log("WARNING: %s %s: CPU %r is not hardware %s's (%s)" % (
                role, i.get("host"), i["cpu"], hw["name"], hw["cpu_match"]))
    return info, problems


def pin_clock(node, cfg):
    """Fixed CPU clock: performance governor, turbo/boost off (the hardware
    profile's command: Intel intel_pstate/no_turbo, AMD cpufreq/boost).
    Returns what it reads back."""
    cmd = cfg.get("clock_cmd") or (
        "for c in /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor; do "
        "echo performance | sudo tee $c > /dev/null; done; "
        "[ -e /sys/devices/system/cpu/intel_pstate/no_turbo ] && "
        "echo 1 | sudo tee /sys/devices/system/cpu/intel_pstate/no_turbo > /dev/null; "
        "[ -e /sys/devices/system/cpu/cpufreq/boost ] && "
        "echo 0 | sudo tee /sys/devices/system/cpu/cpufreq/boost > /dev/null; true")
    node.run(cmd, check=False)
    return node.run(
        "cat /sys/devices/system/cpu/cpu2/cpufreq/scaling_governor "
        "/sys/devices/system/cpu/intel_pstate/no_turbo /sys/devices/system/cpu/cpufreq/boost "
        "2>/dev/null; grep MHz /proc/cpuinfo | sort | uniq -c", check=False).strip()


def read_clock(node):
    return " / ".join(x.strip() for x in node.run(
        "grep MHz /proc/cpuinfo | awk '{print int($4)}' | sort -n | uniq -c",
        check=False).strip().splitlines())


# ---- nodes ----------------------------------------------------------------

class Nodes:
    def __init__(self, server, client):
        self.server, self.client = server, client

    def distinct(self):
        """One node if server and client share it (the IOKernel then loops
        packets between the two runtimes), else both."""
        return [self.server] if self.server.ssh == self.client.ssh else [self.server, self.client]


def node_cfg(cfg, role, key, default=None):
    return cfg[role].get(key, cfg.get(key, default))


def runtime_config(cfg, role, kthreads, config=None, spec=None, stats=False):
    """A runtime config file for the server (with the configuration's policy
    and options, and runtime_sched_stats 1 if stats) or the client."""
    lines = ["host_addr %s" % cfg[role]["ip"],
             "host_netmask %s" % node_cfg(cfg, role, "netmask"),
             "host_gateway %s" % node_cfg(cfg, role, "gateway"),
             "runtime_kthreads %d" % kthreads,
             "runtime_guaranteed_kthreads %d" % kthreads,
             "runtime_spinning_kthreads %d" % kthreads,
             "runtime_priority lc"]
    lines += cfg.get("runtime_extra", {}).get(role, [])
    if config:
        policy, opts, _ = S.parse_config(config)
        if policy != S.STOCK:
            lines.append("runtime_sched_policy %s" % policy)
            lines += S.option_lines(spec, opts)
            if stats:
                lines.append("runtime_sched_stats 1")
    return "\n".join(lines) + "\n"


# ---- one session ----------------------------------------------------------

class Session:
    def __init__(self, args, cfg, nodes, cal, workload, sha, key, out_root):
        self.args, self.cfg, self.nodes, self.cal = args, cfg, nodes, cal
        self.workload, self.sha, self.key = workload, sha, key
        self.dir = os.path.join(out_root, args.session, workload)
        os.makedirs(self.dir, exist_ok=True)
        self.meta = {}
        self.server_up = None   # (config, spec id) the running server was started with
        self.stats_on = False   # the running server has runtime_sched_stats 1
        self.levels_run = 0
        self.unfinished = 0     # cells whose last attempt ended in an error
        self.run_id = None
        self.raw_dir = None     # the running cell attempt's raw/ directory
        # recorded with every row and cell
        hosts = getattr(args, "hosts", {}) or {}
        self.ident = {"hardware": args.hardware, "pair": args.pair or "",
                      "server_host": hosts.get("server", ""), "client_host": hosts.get("client", ""),
                      "code_sha": sha}

        def init(m):
            m.setdefault("session", args.session)
            m.setdefault("workload", workload)
            for k in ("runs", "specs", "plans", "skew_map"):
                m.setdefault(k, [] if k == "runs" else {})
            m["calibration"] = cal
        self.update_meta(init)

    def update_meta(self, fn):
        """Changes meta.json by fn(meta), as a read-modify-write under the
        session lock (another pair's process may write it too)."""
        if self.args.dry_run:
            fn(self.meta)
        else:
            self.meta = R.update_meta(self.dir, fn)

    def put_meta(self, section, key, value):
        def fn(m):
            m.setdefault(section, {})[key] = value
        self.update_meta(fn)

    def start_run(self, run):
        self.run_id = run["id"]
        self.update_meta(lambda m: m.setdefault("runs", []).append(run))

    def update_run(self, **fields):
        def fn(m):
            for r in m.get("runs", []):
                if r.get("id") == self.run_id:
                    r.update(fields)
        self.update_meta(fn)

    # -- server lifecycle --
    def kill(self):
        parallel(lambda n: n.run(KILL, timeout=60, check=False), self.nodes.distinct())
        self.server_up = None

    def start_server(self, spec, config, warm=True, stats=False):
        """stats: runtime_sched_stats 1 (per-class pick and wait counters,
        overdue and promoted picks), for the fixed sweeps and overload levels
        only: its per-pick bookkeeping would distort searches and knees."""
        cfg, nodes = self.cfg, self.nodes
        if self.server_up is not None:
            self.save_logs()
        self.kill()
        stats = stats and S.build_of(config) != "stock"
        repo = cfg["repo_stock"] if S.build_of(config) == "stock" else cfg["repo"]

        def iok(node):
            role = "server" if node is nodes.server else "client"
            r = repo if role == "server" else cfg["repo"]
            node.bg("cd %s && exec sudo ./iokerneld %s nicpci %s" % (
                r, node_cfg(cfg, role, "iokernel_args", "ias"), node_cfg(cfg, role, "nic_pci")),
                IOK_LOG)
            node.wait_for(IOK_LOG, "running dataplane", 60, fail_pattern="PANIC|panic|Error|failed")
        parallel(iok, nodes.distinct())
        nodes.server.put(runtime_config(cfg, "server", spec["server_kthreads"], config, spec,
                                        stats=stats),
                         "/tmp/study_server.config")
        nodes.client.put(runtime_config(cfg, "client", self.client_kthreads(spec)),
                         "/tmp/study_client.config")
        if S.build_of(config) == "stock":
            hints = "--ignore-hints"
        else:
            hm = S.hintmap_arg(spec)
            hints = "--hintmap %s" % hm if hm else ""
        nodes.server.bg("cd %s && exec ./%s %s:%d --config /tmp/study_server.config "
                        "--mode spawner-server --transport udp --fakework %s %s" % (
                            repo, LOADGEN, cfg["server"]["ip"], cfg["port"],
                            self.cal.get("fakework", "sqrt"), hints), SERVER_LOG)
        nodes.server.wait_for(SERVER_LOG, "^hints:", 30,
                              fail_pattern="panicked|bad config|Aborted|unknown runtime|PANIC")
        self.server_up = (config, spec["variant"])
        self.stats_on = stats
        if warm:
            self.client_run(spec, S.rho_to_rps(spec, self.cal, S.WARMUP_RHO) if "rps" not in spec
                            else min(spec["rps"]) // 2, S.WARMUP_S, 0)

    def save_logs(self):
        """Copies the IOKernel logs (both nodes) and the server's log of the
        running cell attempt into its raw/ directory (each start of the
        server truncates them, so this runs before a restart and at the end
        of the attempt). The files number on: iok-server-1.log, ..."""
        if self.args.dry_run or not self.raw_dir:
            return
        for node in self.nodes.distinct():
            for path, tag in ((IOK_LOG, "iok"), (SERVER_LOG, "server")):
                if tag == "server" and node is not self.nodes.server:
                    continue
                try:
                    text = node.run("tail -c 200000 %s 2>/dev/null" % path, timeout=60, check=False)
                except (RemoteError, subprocess.TimeoutExpired):
                    continue
                if not text:
                    continue
                os.makedirs(self.raw_dir, exist_ok=True)
                base = "%s-%s" % (tag, node.name) if tag == "iok" else tag
                n = 1
                while os.path.exists(os.path.join(self.raw_dir, "%s-%d.log" % (base, n))):
                    n += 1
                with open(os.path.join(self.raw_dir, "%s-%d.log" % (base, n)), "w") as f:
                    f.write(text)

    def client_kthreads(self, spec):
        return spec.get("client_kthreads") or self.cal.get("client_kthreads") or \
            self.cfg.get("client_kthreads", 8)

    def client_run(self, spec, rps, measure_s, ramp_s, weights=None):
        cfg = self.cfg
        timeout = measure_s + ramp_s + 30
        mpps = "%.6f" % (rps / 1e6)
        cw = " --conn-weights %s" % ",".join("%.6g" % w for w in weights) if weights else ""
        cmd = ("cd %s && timeout %d ./%s %s:%d --config /tmp/study_client.config "
               "--mode runtime-client --transport udp --mpps %s --start_mpps %s --samples 1 "
               "--runtime %d --rampup %d --conns %d --discard_pct %d --kinds '%s' "
               "--groups both --runtime_stat%s 2>&1; echo \"CLIENT_EXIT=$?\""
               % (cfg["repo"], timeout, LOADGEN, cfg["server"]["ip"], cfg["port"], mpps, mpps,
                  measure_s, ramp_s, spec["conns"], S.DISCARD_PCT, S.kinds_arg(spec, self.cal), cw))
        return self.nodes.client.run(cmd, timeout=timeout + 30, check=False)

    # -- one level --
    def level(self, ctx, step, rho, rps, try_no=0, restarted=False, measure_s=None, ramp_s=None,
              bound_us=None):
        """Runs one level and appends its rows. Returns the evaluation."""
        spec = ctx["spec"]
        measure_s = measure_s or (S.KNEE_LEVEL_S if ctx["phase"].startswith("knee")
                                  else S.LEVEL_MEASURE_S)
        ramp_s = S.LEVEL_RAMP_S if ramp_s is None else ramp_s
        if self.args.smoke:
            measure_s, ramp_s = 1, 0
        weights = self.skew_weights(spec) if spec.get("skew") and ctx["phase"] != "probe" else None
        out = self.client_run(spec, rps, measure_s, ramp_s, weights)
        self.levels_run += 1
        raw = self.raw_dir = self.raw_of(ctx)
        if not self.args.dry_run:
            os.makedirs(raw, exist_ok=True)
            with open(os.path.join(raw, "%02d-%d-t%d.out" % (step, rps, try_no)), "w") as f:
                f.write(parse.keep_lines(out))
        lv = parse.parse_level(out)
        ev = rules.evaluate_level(lv["rows"], spec, self.cal, rps, failed=lv["failed"],
                                  bound_us=bound_us)
        base = {"session": self.args.session, "workload": self.workload,
                "variant": spec["variant"], "config": ctx["config"], "repeat": ctx["repeat"],
                "phase": ctx["phase"], "cell": ctx["cell"], "attempt": ctx["attempt"],
                "step": step, "try": try_no, "rho": "%.4f" % rho if rho is not None else "",
                "load_rps": rps, "restarted": int(restarted), "sched_stats": int(self.stats_on)}
        base.update(self.ident)
        rows = []
        for r in lv["rows"]:
            row = dict(base, **{k: r.get(k) for k in parse.ROW_FIELDS + ["mean", "sent_n",
                                                                       "answered_n"]})
            row.update(failed=int(lv["failed"]), aborted=int(lv["aborted"]))
            if r["group"] == "all":
                row.update(client_limited=int(ev["client_limited"]), collapse=int(ev["collapse"]),
                           level_pass=int(ev["passed"]), binding=ev["binding"] or "")
            elif r["group"].startswith("kind:"):
                k = ev["kinds"].get(r["group"][5:], {})
                row.update(served=int(bool(k.get("served"))))
            rows.append(row)
        if not any(r["group"] == "all" for r in lv["rows"]):
            rows.append(dict(base, group="all", failed=1, aborted=int(lv["aborted"]),
                             client_limited=0, collapse=1, level_pass=0,
                             binding=ev["binding"] or "",
                             error=(out.strip().splitlines() or ["no output"])[-1][:200]))
        counters = dict(base, **lv["rt"])
        for k, v in lv["rx"].items():
            counters["rx_k%d" % k] = v
        segs = [dict(base, **s) for s in lv["segments"]]
        waits = [dict(base, **w) for w in lv["waits"]]
        if not self.args.dry_run:
            R.append_csv(os.path.join(self.dir, "summary.csv"), rows, R.SUMMARY_FIELDS)
            R.append_csv(os.path.join(self.dir, "segments.csv"), segs, R.BASE_FIELDS)
            R.append_csv(os.path.join(self.dir, "waits.csv"), waits, R.BASE_FIELDS)
            if lv["rt"] or lv["rx"]:
                R.append_csv(os.path.join(self.dir, "counters.csv"), [counters], R.BASE_FIELDS)
        allrow = next((r for r in lv["rows"] if r["group"] == "all"), None)
        log("  %-34s %-6s rho %-5s %8d rps  %s" % (
            ctx["cell"], "t%d" % try_no if try_no else "", "%.2f" % rho if rho is not None else "-",
            rps, "FAILED TO RUN" if ev["failed"] else "%s p99=%s%s%s" % (
                "pass" if ev["passed"] else "FAIL(%s)" % ev["binding"], allrow["p99"],
                " client-limited" if ev["client_limited"] else "",
                " collapse" if ev["collapse"] else "")))
        ev["lv"] = lv
        return ev

    def raw_of(self, ctx):
        return os.path.join(self.dir, "raw", ctx["cell"].replace(":", "_").replace("#", "_"),
                            "a%d" % ctx["attempt"])

    # -- phases --
    def run_search(self, ctx):
        spec = ctx["spec"]
        s = rules.Search()
        # searches run without runtime_sched_stats; a smoke level (no
        # measurement) turns it on to check that the server accepts it
        self.start_server(spec, ctx["config"], stats=bool(self.args.smoke))
        step, restarted, tries = 0, False, 0
        while (lvl := s.next()) is not None:
            rho = lvl / 100
            ev = self.level(ctx, step, rho, S.rho_to_rps(spec, self.cal, rho), try_no=tries,
                            restarted=restarted)
            out = rules.outcome(ev)
            s.record(lvl, out, ev["binding"])
            tries = tries + 1 if out == "client-limited" and not s.done else 0
            step += 1
            restarted = False
            if not s.done and rules.needs_restart(out):
                self.start_server(spec, ctx["config"])
                restarted = True
            if self.args.smoke:
                break
        return {"value": "%.2f" % s.rho if s.rho is not None else "", "censor": s.censor or "",
                "binding": s.binding or "", "levels": step}

    def run_sweep(self, ctx):
        spec = ctx["spec"]
        self.start_server(spec, ctx["config"], stats=True)
        collapses, step, restarted = 0, 0, False
        for rho in S.SWEEP_GRID:
            ev = self.level(ctx, step, rho, S.rho_to_rps(spec, self.cal, rho), restarted=restarted)
            step += 1
            restarted = False
            if ev["collapse"]:
                collapses += 1
                if collapses >= 2:
                    log("  two collapses in a row: sweep stops")
                    break
                self.start_server(spec, ctx["config"], stats=True)
                restarted = True
            else:
                collapses = 0
        return {"levels": step}

    def run_fresh_levels(self, ctx, levels, bound_us=None, first_step=0, stats=False):
        """A fresh server for every level (overload, knee, calibration)."""
        spec = ctx["spec"]
        evs = []
        for step, (rho, rps) in enumerate(levels, first_step):
            self.start_server(spec, ctx["config"], stats=stats)
            evs.append((rps, self.level(ctx, step, rho, rps, restarted=True, bound_us=bound_us,
                                        measure_s=spec.get("measure_s"))))
        return evs

    def run_overload(self, ctx):
        spec = ctx["spec"]
        self.run_fresh_levels(ctx, [(r, S.rho_to_rps(spec, self.cal, r)) for r in S.OVERLOAD_GRID],
                              stats=True)
        return {"levels": len(S.OVERLOAD_GRID)}

    def run_levels(self, ctx):
        spec = ctx["spec"]
        lv = [(S.rps_to_rho(spec, self.cal, r) if self.cal.get("handler_us") and
               all(str(k["service_us"]) in self.cal["handler_us"] for k in spec["kinds"]) else None,
               r) for r in spec["rps"]]
        self.run_fresh_levels(ctx, lv)
        return {"levels": len(lv)}

    def knee_bound(self):
        b = S.knee_bound_us(self.cal)
        if b is None:
            if self.args.fake or self.args.dry_run or self.args.smoke:
                return 70.0
            raise HarnessError("the calibration file has no stock_light_p99_us: run the cal-stock "
                               "calibration first (DESIGN.md 3, 8.3)")
        return b

    def run_knee1(self, ctx):
        spec = ctx["spec"]
        bound = self.knee_bound()
        levels = rules.stage1_levels(spec)
        if self.args.smoke:
            levels = levels[:1]
        passes = {}
        rho = lambda r: S.rps_to_rho(spec, self.cal, r)
        for rps, ev in self.run_fresh_levels(ctx, [(rho(r), r) for r in levels], bound):
            passes[rps] = [ev["passed"]]
        f = rules.first_failing(passes)
        if f is None and not self.args.smoke:
            # every level passed: extend the grid upward once
            more = [levels[-1] + S.KNEE_STAGE1_STEP * (i + 1) for i in range(S.KNEE_STAGE1_LEVELS)]
            log("  stage 1: no failing level; extending to %d" % more[-1])
            for rps, ev in self.run_fresh_levels(ctx, [(rho(r), r) for r in more], bound,
                                                 first_step=len(passes)):
                passes[rps] = [ev["passed"]]
            f = rules.first_failing(passes)
        elif f == levels[0] and not self.args.smoke:
            more = [levels[0] - S.KNEE_STAGE1_STEP * (i + 1) for i in range(S.KNEE_STAGE1_LEVELS)]
            more = [r for r in more if r > 0][::-1]
            log("  stage 1: the lowest level failed; extending down to %d" % more[0])
            for rps, ev in self.run_fresh_levels(ctx, [(rho(r), r) for r in more], bound,
                                                 first_step=len(passes)):
                passes[rps] = [ev["passed"]]
            f = rules.first_failing(passes)
        censor = "" if f is not None else ">="
        if f is None:
            f = max(passes) + S.KNEE_STAGE1_STEP
        return {"value": str(f), "censor": censor, "levels": len(passes)}

    def run_knee2_level(self, ctx):
        spec = ctx["spec"]
        rps = ctx["level"]
        self.run_fresh_levels(ctx, [(S.rps_to_rho(spec, self.cal, rps), rps)], self.knee_bound())
        return {"levels": 1}

    def run_probe(self, ctx):
        """Skew: which server RX kthread each client connection's flow lands
        on (fixed local ports, so fixed per node pair and core count)."""
        spec = ctx["spec"]
        self.start_server(spec, ctx["config"], warm=False)
        ev = self.level(ctx, 0, S.WARMUP_RHO, S.rho_to_rps(spec, self.cal, S.WARMUP_RHO),
                        measure_s=2, ramp_s=0)
        connrx = ev["lv"]["connrx"]
        if len(connrx) != spec["conns"]:
            raise HarnessError("skew probe: %d of %d connections mapped (needs a loadgen with "
                               "ConnRx output and CONFIG_SCHED_TRACE=y)" % (len(connrx), spec["conns"]))
        per = {}
        for k in connrx.values():
            per[k] = per.get(k, 0) + 1
        missing = [j for j in range(spec["server_kthreads"]) if not per.get(j)]
        if missing:
            # a property of the node pair (e.g. a tap device hashes every
            # flow to kthread 0): retrying or restarting cannot change it
            raise FatalCellError("skew: some server kthread gets no connection (kthreads %s; "
                                 "connections per kthread %s)" % (
                                     ",".join(map(str, missing)), dict(sorted(per.items()))))
        key = "%s/k%d/c%d" % (spec["variant"], spec["server_kthreads"], spec["conns"])
        self.put_meta("skew_map", key, {str(i): k for i, k in sorted(connrx.items())})
        return {"levels": 1, "value": json.dumps(sorted(set(connrx.values())))}

    def skew_weights(self, spec):
        """Per-connection weights giving server kthread j the share skew[j]
        of requests (kthread 0 is the hot one), split evenly over its
        connections."""
        key = "%s/k%d/c%d" % (spec["variant"], spec["server_kthreads"], spec["conns"])
        m = self.meta["skew_map"].get(key)
        if not m:
            raise HarnessError("no skew map for %s: the probe has not run" % key)
        shares = spec["skew"]
        if len(shares) != spec["server_kthreads"]:
            raise HarnessError("skew %s needs one share per server kthread" % shares)
        n = {}
        for c, k in m.items():
            n[k] = n.get(k, 0) + 1
        if any(n.get(j, 0) == 0 for j in range(len(shares))):
            raise HarnessError("skew: some server kthread gets no connection: %s" % n)
        return [shares[m[str(i)]] / n[m[str(i)]] for i in range(spec["conns"])]

    # -- cells --
    def run_cell(self, ctx):
        """Runs one cell with one retry on a harness error; records each
        attempt in cells.csv."""
        fn = {"search": self.run_search, "sweep": self.run_sweep, "overload": self.run_overload,
              "knee1": self.run_knee1, "knee2": self.run_knee2_level, "levels": self.run_levels,
              "probe": self.run_probe, "smoke": self.run_search}[ctx["phase"]]
        for retry in range(2):
            ctx["attempt"] = R.next_attempt(self.dir, ctx["cell"]) if not self.args.dry_run else 1
            self.raw_dir = self.raw_of(ctx)
            started = time.strftime("%Y-%m-%dT%H:%M:%S")
            log("%s (attempt %d)" % (ctx["cell"], ctx["attempt"]))
            row = {"session": self.args.session, "workload": self.workload,
                   "variant": ctx["spec"]["variant"], "config": ctx["config"],
                   "repeat": ctx["repeat"], "phase": ctx["phase"], "cell": ctx["cell"],
                   "attempt": ctx["attempt"], "started": started}
            row.update(self.ident)
            fatal = False
            try:
                res = fn(ctx)
                row.update(status="ok", **res)
            except (RemoteError, HarnessError, subprocess.TimeoutExpired) as e:
                msg = str(e).strip().splitlines()[0][:300] if str(e).strip() else repr(e)
                log("  HARNESS ERROR: %s" % msg)
                row.update(status="error", error=msg)
                fatal = isinstance(e, FatalCellError)
            finally:
                try:
                    self.save_logs()
                    self.kill()
                except (RemoteError, subprocess.TimeoutExpired):
                    pass
            row["finished"] = time.strftime("%Y-%m-%dT%H:%M:%S")
            try:
                row["clock"] = read_clock(self.nodes.server)
            except (RemoteError, subprocess.TimeoutExpired):
                pass
            if not self.args.dry_run:
                R.append_csv(os.path.join(self.dir, "cells.csv"), [row], R.CELL_FIELDS)
            if row["status"] == "ok" or fatal:
                break
        if row["status"] != "ok":
            self.unfinished += 1
        return row


# ---- planning -------------------------------------------------------------

def shuffled(items, seed):
    out = list(items)
    random.Random(seed).shuffle(out)
    return out


def seed_of(session, workload, variant, repeat, phase):
    return "%s|%s|%s|%d|%s" % (session, workload, variant, repeat, phase)


def run_variant(sess, spec, args):
    """Every pass of one variant: the cells in their shuffled order, skipping
    finished ones; extra repeats if the rule asks."""
    configs = args.configs.split(",") if args.configs else spec["configs"]
    for c in configs:
        S.parse_config(c)
    variant = spec["variant"]
    sess.put_meta("specs", variant, spec)
    done = R.ok_cells(sess.dir) if not args.dry_run else {}
    phases = ["smoke"] if args.smoke else (args.phases.split(",") if args.phases else spec["phases"])
    repeats = 1 if args.smoke else args.repeats

    def ctx(phase, config, repeat, level=None):
        cell = R.cell_id(phase, variant, config, repeat)
        if level is not None:
            cell += ":%d" % level
        return {"spec": spec, "phase": phase, "config": config, "repeat": repeat,
                "cell": cell, "level": level}

    def do(c):
        if c["cell"] in done:
            return done[c["cell"]]
        return sess.run_cell(c)

    if spec.get("skew") and "probe" not in [p for p in phases]:
        key = "%s/k%d/c%d" % (variant, spec["server_kthreads"], spec["conns"])
        if key not in sess.meta["skew_map"]:
            pr = do(ctx("probe", "fifo", 0))
            if pr.get("status") != "ok":
                log("skew probe failed: skipping variant %s" % variant)
                return

    def passes(reps):
        for rep in reps:
            for phase in phases:
                if phase == "knee":
                    continue
                order = shuffled(configs, seed_of(args.session, spec["id"], variant, rep, phase))
                sess.put_meta("plans", "%s|%d|%s" % (variant, rep, phase), {
                    "seed": seed_of(args.session, spec["id"], variant, rep, phase), "order": order})
                for c in order:
                    do(ctx(phase, c, rep))

    passes(range(repeats))
    if "search" in phases and not args.smoke and not args.no_extra and repeats == S.BASE_REPEATS:
        cells = R.ok_cells(sess.dir) if not args.dry_run else {}
        extra = []
        for c in configs:
            vals = [float(cells[R.cell_id("search", variant, c, r)]["value"])
                    for r in range(repeats) if R.cell_id("search", variant, c, r) in cells
                    and cells[R.cell_id("search", variant, c, r)]["value"]]
            if rules.needs_extra_repeats(vals):
                extra.append(c)
        if extra:
            log("extra repeats (SLO-load spread > %.2f): %s" % (S.EXTRA_REPEAT_GAP, ", ".join(extra)))
            sess.put_meta("extra_repeats", variant, extra)
            passes(range(repeats, repeats + S.EXTRA_REPEATS))
    if "knee" in phases:
        run_knee(sess, spec, configs, args, ctx, do)


def run_knee(sess, spec, configs, args, ctx, do):
    variant = spec["variant"]
    order = shuffled(configs, seed_of(args.session, spec["id"], variant, 0, "knee1"))
    sess.put_meta("plans", "%s|0|knee1" % variant, {
        "order": order, "seed": seed_of(args.session, spec["id"], variant, 0, "knee1")})
    forced = dict(x.split("=") for x in args.knee_f.split(",")) if args.knee_f else {}
    src = spec.get("knee_f_from")
    if src and not forced and not args.smoke:
        # stage 2 around another variant's stage-1 F (3class: the 2-core
        # hinted F), so this variant runs no stage 1 of its own
        cells = R.ok_cells(sess.dir) if not args.dry_run else {}
        for c in configs:
            r = cells.get(R.cell_id("knee1", src, c, 0))
            if r and r.get("value"):
                forced[c] = r["value"]
            elif args.dry_run:
                forced[c] = str(rules.stage1_levels(spec)[6])
        missing = [c for c in configs if c not in forced]
        if missing:
            raise HarnessError("knee of variant %s needs variant %s's stage-1 F for %s: run "
                               "that first, or give --knee-f" % (variant, src, ",".join(missing)))
    f = {}
    for c in order:
        if c in forced:
            f[c] = int(float(forced[c]))
            continue
        r = do(ctx("knee1", c, 0))
        if r.get("status") == "ok" and r.get("value"):
            f[c] = int(float(r["value"]))
    if args.smoke:
        return
    reps = spec.get("knee", {}).get("stage2_repeats", 5)
    sess.put_meta("knee_f", variant, f)
    for rep in range(reps):
        cells = [(c, l) for c in configs if c in f for l in rules.stage2_levels(f[c])]
        seed = seed_of(args.session, spec["id"], variant, rep, "knee2")
        cells = shuffled(cells, seed)
        sess.put_meta("plans", "%s|%d|knee2" % (variant, rep), {"seed": seed, "order": cells})
        for c, l in cells:
            do(ctx("knee2", c, rep, l))


# ---- calibration ----------------------------------------------------------

CALIBRATE_US, CALIBRATE_RUNS = 10, 5


def calibrate_iters(sess):
    """loadgen --calibrate on one thread (--conns 1), CALIBRATE_RUNS times.
    By default loadgen calibrates on 10 threads at once; on the config's one
    kthread they time each other's work: a VM rehearsal measured 60-74
    iterations per us that way, against 465 on one thread, which matches
    cal-handler's handler times. A 10 us target: the calibration counts
    down one iteration at a time from the doubling's overshoot, and at
    100 us one thread takes minutes."""
    out = sess.nodes.server.run(
        "cd %s && for i in $(seq %d); do ./%s --calibrate %d --conns 1 --fakework %s --config "
        "/tmp/study_server.config 2>&1 | grep iterations; done" % (
            sess.cfg["repo"], CALIBRATE_RUNS, LOADGEN, CALIBRATE_US,
            sess.cal.get("fakework", "sqrt")), timeout=600, check=False)
    with open(os.path.join(sess.dir, "iters.out"), "w") as f:
        f.write(out)
    log(out.strip())


def needed_client_rps(cal):
    """The highest rates the priority items ask of the client: (searches,
    sweeps and overload: rho 1.3 at most; knees: 1.2 x the expected knee,
    DESIGN.md 8.3 step 4)."""
    main = knee = 0.0
    for it in sorted(PRIORITY):
        for w, v in PRIORITY[it]:
            sp = S.load_workload(w, v)
            if "knee" in sp["phases"]:
                k = sp.get("knee", {}).get("expected_per_core_rps", 650000)
                knee = max(knee, 1.2 * k * sp["server_kthreads"])
            else:
                top = max(S.OVERLOAD_GRID) if "overload" in sp["phases"] else 1.0
                main = max(main, S.rho_to_rps(sp, cal, top))
    return main, knee


def choose_client_kthreads(cal):
    """The fewest client kthreads whose calibration run sent >= 97% of the
    offered rate at the lowest tested rate >= the highest rate needed (the
    highest tested rate if none is that high): first for every workload
    including the knees; if no count reaches the knees' rate, the count with
    the best reach at the highest tested rate (the knee then may be
    client-limited: DESIGN.md 8.3 step 4). Returns (kthreads, why)."""
    reach = cal.get("client_reach") or {}
    if not reach:
        return None, "no client_reach"
    main, knee = needed_client_rps(cal)

    def at(k, need):
        rates = sorted(reach[k], key=float)
        r = next((r for r in rates if float(r) >= need), rates[-1])
        return r, reach[k][r]
    ks = sorted(reach, key=int)
    for need, what in ((max(main, knee), "every workload"), (main, "searches, sweeps, overload")):
        for k in ks:
            r, v = at(k, need)
            if v >= S.CLIENT_LIMIT_FRAC:
                why = "%s: highest rate needed %.0f rps; %s kthreads sent %.1f%% of %s rps" % (
                    what, need, k, 100 * v, r)
                if need < knee:
                    best = max(ks, key=lambda k2: (at(k2, knee)[1], -int(k2)))
                    if int(best) > int(k):
                        k = best
                    why += ("; no count reaches the knees' %.0f rps: %s kthreads (best reach), "
                            "the knee may be client-limited (DESIGN.md 8.3 step 4)" % (knee, k))
                    log("WARNING: client_kthreads: " + why)
                return int(k), why
    best = max(ks, key=lambda k2: (at(k2, main)[1], -int(k2)))
    why = ("no client kthread count sends %.0f%% of %.0f rps: %s kthreads (best reach); runs at "
           "the top rates may be client-limited" % (100 * S.CLIENT_LIMIT_FRAC, main, best))
    log("WARNING: client_kthreads: " + why)
    return int(best), why


def write_calibration(session, out_root, path=None):
    """The calibration file (data/calibration-<hardware>.json) from the
    calibration sessions: iterations per us
    (cal-iters), handler time per service time (cal-handler: Segments svc
    means), stock's light-load p99 (cal-stock: the median over repeats of
    the all row's p99) and the client's reach per kthread count and rate
    (cal-client: the median over repeats of sent / offered),
    from <out_root>/<session>/cal-*/. client_kthreads is set from the reach
    (choose_client_kthreads) unless set already.

    A manual iterations-per-us value is kept: if the file has
    "iters_per_us_manual", iters_per_us is set to it and the measured value
    only goes to the notes. Warns if a service time's handler time differs
    from it by more than 10% (iters_per_us and cal-handler disagree: the
    requests' work is not the service time the workloads name)."""
    import re
    import statistics
    cal = json.load(open(path)) if os.path.exists(path) else {}
    notes = cal.setdefault("notes", {})
    d = os.path.join(out_root, session, "cal-iters", "iters.out")
    if os.path.exists(d):
        found = re.findall(r"(\d+) us: (\d+) iterations", open(d).read())
        its = [int(n) for _, n in found]
        if its:
            measured = statistics.median([int(n) / int(us) for us, n in found])
            notes["iters_per_us"] = "loadgen --calibrate %s --conns 1 on the server, session %s: %s" % (
                found[0][0], session, its)
            if cal.get("iters_per_us_manual"):
                notes["iters_per_us"] += " (measured %.1f; kept the manual %s)" % (
                    measured, cal["iters_per_us_manual"])
            else:
                cal["iters_per_us"] = measured
    if cal.get("iters_per_us_manual"):
        cal["iters_per_us"] = cal["iters_per_us_manual"]
    d = os.path.join(out_root, session, "cal-handler")
    segs = R.valid_rows(d, "segments.csv")
    if segs:
        spec = json.load(open(os.path.join(HERE, "workloads", "cal-handler.json")))
        svc = {k["name"]: k["service_us"] for k in spec["kinds"]}
        hu = cal.setdefault("handler_us", {})
        for name, s in svc.items():
            xs = [float(r["svc"]) for r in segs if r["group"] == "kind:" + name and r["part"] == "mean"]
            if xs:
                hu[str(s)] = round(statistics.median(xs), 3)
        notes["handler_us"] = "mean handler time per service time at light load, session %s" % session
    d = os.path.join(out_root, session, "cal-stock")
    rows = [r for r in R.valid_rows(d, "summary.csv") if r["group"] == "all"]
    # a level that failed to run has no p99: it is left out and counted in the note
    p99s = [rules.fnum(r["p99"]) for r in rows if rules.fnum(r["p99"]) is not None]
    if p99s:
        cal["stock_light_p99_us"] = statistics.median(p99s)
        notes["stock_light_p99_us"] = "stock, overhead traffic at light load, session %s%s" % (
            session, "" if len(p99s) == len(rows) else
            " (%d of %d levels failed to run, left out)" % (len(rows) - len(p99s), len(rows)))
    reach = {}
    for v in ("c2", "c4", "c6", "c8"):
        rows = [r for r in R.valid_rows(os.path.join(out_root, session, "cal-client"), "summary.csv")
                if r["group"] == "all" and r["variant"] == v]
        if rows:
            # the median over the repeats (one row per rate and repeat)
            per = {}
            for r in rows:
                # a level that failed to run sent nothing that was measured: it is left out
                if rules.fnum(r["sent_rps"]) is None:
                    continue
                per.setdefault(r["load_rps"], []).append(
                    rules.fnum(r["sent_rps"]) / float(r["load_rps"]))
            if per:
                reach[v[1:]] = {k: round(statistics.median(xs), 4) for k, xs in per.items()}
    for s_us, h in sorted((cal.get("handler_us") or {}).items(), key=lambda kv: float(kv[0])):
        if h and abs(h / float(s_us) - 1) > 0.10:
            log("WARNING: handler time of the %s us service is %.3f us (%+.0f%%): iters_per_us "
                "(%s) and cal-handler disagree by more than 10%%; recalibrate (--calibrate-iters) "
                "or set iters_per_us_manual" % (s_us, h, 100 * (h / float(s_us) - 1),
                                                cal.get("iters_per_us")))
    if reach:
        cal["client_reach"] = reach
        notes["client_reach"] = "sent / offered per client kthread count and rate, session %s" % session
        if not cal.get("client_kthreads") and cal.get("handler_us"):
            k, why = choose_client_kthreads(cal)
            if k:
                cal["client_kthreads"] = k
                notes["client_kthreads"] = "chosen by run.py: " + why
            else:
                log("WARNING: client_kthreads not set: " + why)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w") as f:
        json.dump(cal, f, indent=1, sort_keys=True)
        f.write("\n")
    print(json.dumps(cal, indent=1, sort_keys=True))


# ---- main -----------------------------------------------------------------

# DESIGN.md 10: the priority order, each item complete on its own, and the
# windows it is planned for. Calibration (item 1's first part) has its own
# commands (README.md); pickbench (item 3) runs on the server by hand.
PRIORITY = {
    1: [("class", "base"), ("mixed", "base")],
    2: [("class", "overload")],
    3: [("overhead", "base")],
    4: [("class", "cores2a"), ("mixed", "cores2a"), ("class", "cores8a"), ("mixed", "cores8a")],
    5: [("class", "skew")],
    6: [("deadlines", "base"), ("duration", "base")],
    7: [("class", "cores2"), ("mixed", "cores2"), ("class", "cores8"), ("mixed", "cores8")],
    8: [("class", "cores6"), ("mixed", "cores6"), ("overhead", "cores4"), ("overhead", "cores8"),
        ("overhead", "cores6"), ("duration-mislabeled", "base"), ("overhead", "3class")],
}
PRIORITY_TITLES = {
    1: "calibration (separately), class, mixed",
    2: "class overload",
    3: "overhead on 2 cores (pickbench by hand)",
    4: "cores 2 and 8: fifo, hinted on class and mixed",
    5: "class skewed",
    6: "deadlines, duration",
    7: "cores 2 and 8: the full set, fifo and hinted again",
    8: "cores 6; overhead on 4, 8, then 6 cores; duration-mislabeled; overhead 3-class",
}
WINDOWS = [
    ("window 1", "Dec 1 22:00 - Dec 2 04:00 UTC", {
        "A": "calibration and smoke (README.md); then ./run.py class (passes 1-2; pass 3 "
             "resumes in window 2)"}),
    ("window 2", "Dec 2 06:00 - 16:00 UTC", {
        "A": "cal-handler and smoke if the pair is new; --priority 1,2 (class pass 3, mixed, "
             "overload)",
        "B": "cal-handler and smoke; --priority 3,4,5 (overhead 2 cores, cores 2 and 8 fifo "
             "and hinted, skew); pickbench on its server"}),
    ("window 3", "Dec 3 08:00 - Dec 4 14:00 UTC", {
        "A": "cal-handler and smoke if new; --priority 1,2,3,4,5,6,7,8 (what is left, in order)",
        "B": "the same command: each takes the next unfinished variant the other does not hold; "
             "then extra repeats and reruns"}),
]


# DESIGN.md 10's unit costs, in pair-hours
COST_CONFIG_3REPEATS = 0.275      # one configuration's 3 searches and 3 sweeps
COST_LEVEL_S = 34.0               # one fresh-server level (overload, knee)
COST_FIXED = [("setup, builds, calibration (window 1)", 2.5),
              ("setup of later pairs (2 per window, 0.5-1 h each)", 4.0),
              ("pickbench", 0.3)]
CONTINGENCY = 0.15


def variant_cost(workload, variant):
    """(configurations, pair-hours) of one workload variant, from its file."""
    sp = S.load_workload(workload, variant)
    n = len(sp["configs"])
    h = 0.0
    if "search" in sp["phases"] or "sweep" in sp["phases"]:
        h += n * COST_CONFIG_3REPEATS
    if "overload" in sp["phases"]:
        h += n * len(S.OVERLOAD_GRID) * S.BASE_REPEATS * COST_LEVEL_S / 3600
    if "knee" in sp["phases"]:
        reps = sp.get("knee", {}).get("stage2_repeats", 5)
        stage1 = 0 if sp.get("knee_f_from") else S.KNEE_STAGE1_LEVELS
        h += n * (stage1 + 9 * reps) * COST_LEVEL_S / 3600
    return n, h


def budget():
    """[(item, [(workload/variant, configurations, pair-hours)])], fixed, total."""
    items = []
    for it in sorted(PRIORITY):
        items.append((it, [("%s/%s" % wv,) + variant_cost(*wv) for wv in PRIORITY[it]]))
    runs = sum(h for _, rows in items for _, _, h in rows)
    fixed = sum(h for _, h in COST_FIXED)
    total = (runs + fixed) * (1 + CONTINGENCY)
    return items, runs, fixed, total


def plan_text():
    items, runs, fixed, total = budget()
    out = ["Priority order (DESIGN.md 10; ./run.py --priority N --pair P --session main), with "
           "the budget computed from the workload files (pair-hours: %.3f per configuration's "
           "3 searches and sweeps, %.0f s per fresh-server level):" % (COST_CONFIG_3REPEATS,
                                                                       COST_LEVEL_S)]
    ncfg = 0
    for it, rows in items:
        out.append("  %d  %s: %.1f pair-hours" % (it, PRIORITY_TITLES[it], sum(r[2] for r in rows)))
        for name, n, h in rows:
            out.append("       %-28s %2d configurations  %5.2f" % (name, n, h))
            ncfg += n
    out.append("  runs: %d configurations (workload variants x configurations), %.1f pair-hours"
               % (ncfg, runs))
    for name, h in COST_FIXED:
        out.append("  + %s: %.1f" % (name, h))
    out.append("  total with %.0f%% contingency: %.1f pair-hours (windows: 6 + 2 x 10 + 2 x 30 = "
               "86 pair-hours)" % (100 * CONTINGENCY, total))
    out.append("Windows:")
    for name, when, pairs in WINDOWS:
        out.append("  %s, %s" % (name, when))
        for p, what in sorted(pairs.items()):
            out.append("    pair %s: %s" % (p, what))
    return "\n".join(out)


def pair_cfg(cfg, args):
    """nodes.json for one pair: with a "pairs" map, the chosen entry merged
    over the top-level keys (repo, port, iokernel_args, ...)."""
    pairs = cfg.get("pairs")
    if not pairs:
        if args.pair:
            sys.exit("--pair %s: nodes.json has no \"pairs\"" % args.pair)
        return cfg
    if not args.pair:
        if len(pairs) != 1:
            sys.exit("nodes.json has pairs %s: choose one with --pair" % ", ".join(sorted(pairs)))
        args.pair = next(iter(pairs))
    if args.pair not in pairs:
        sys.exit("--pair %s: nodes.json has %s" % (args.pair, ", ".join(sorted(pairs))))
    out = {k: v for k, v in cfg.items() if k != "pairs"}
    out.update(pairs[args.pair])
    return out


FAKE_NODES = {"server": {"ssh": "fake-server", "ip": "10.10.1.1", "nic_pci": "0000:00:00.0"},
              "client": {"ssh": "fake-client", "ip": "10.10.1.2", "nic_pci": "0000:00:00.0"},
              "netmask": "255.255.255.0", "gateway": "10.10.1.254", "port": 5000,
              "iokernel_args": "ias noht", "repo": "~/caladan", "repo_stock": "~/caladan-stock",
              "client_kthreads": 8, "cargo_env": ""}


def session_root(data, session):
    """data/<first component of the session>: a setup session
    ('main/setup/A-...') belongs to its session's directory."""
    return os.path.join(data, session.split("/")[0])


def record_session(args, hw, info=None):
    """data/<session>/session.json: the session's hardware (a session is one
    hardware; another is refused) and each node pair seen, by hostnames."""
    root = session_root(args.data, args.session)
    os.makedirs(root, exist_ok=True)
    path = os.path.join(root, "session.json")
    with R.locked(root):
        cur = json.load(open(path)) if os.path.exists(path) else {}
        if cur.get("hardware") and cur["hardware"] != hw["name"]:
            sys.exit("session %s is on hardware %s (data/%s/session.json): use another session "
                     "name for %s" % (os.path.basename(root), cur["hardware"],
                                      os.path.basename(root), hw["name"]))
        cur.setdefault("session", os.path.basename(root))
        cur["hardware"] = hw["name"]
        cur["hardware_profile"] = hw
        if info:
            key = "%s|%s|%s" % (args.pair or "-", info["server"].get("host", ""),
                                info["client"].get("host", ""))
            ent = cur.setdefault("pairs", {}).setdefault(key, {"first_seen": time.strftime(
                "%Y-%m-%dT%H:%M:%S")})
            ent.update(pair=args.pair or "", nodes=info, last_seen=time.strftime("%Y-%m-%dT%H:%M:%S"))
        tmp = path + ".tmp.%d" % os.getpid()
        with open(tmp, "w") as f:
            json.dump(cur, f, indent=1, sort_keys=True)
            f.write("\n")
        os.replace(tmp, path)


def copy_calibration(args, cal_path):
    """The calibration a session runs with, copied into data/<session>/
    (the data release then needs nothing else)."""
    if not os.path.exists(cal_path):
        return
    root = session_root(args.data, args.session)
    dst = os.path.join(root, os.path.basename(cal_path))
    if os.path.abspath(dst) == os.path.abspath(cal_path):
        return
    os.makedirs(root, exist_ok=True)
    with open(cal_path) as f:
        text = f.read()
    if not os.path.exists(dst) or open(dst).read() != text:
        with open(dst, "w") as f:
            f.write(text)


def migrate(old, data):
    """Moves the old layout results/<workload>/<session>/ to
    data/<session>/<workload>/ (the tables and figures there are
    regenerated by make_figures.sh)."""
    moved = 0
    for w in sorted(os.listdir(old)):
        wd = os.path.join(old, w)
        if not os.path.isdir(wd) or w == "plots":
            continue
        for sess in sorted(os.listdir(wd)):
            src = os.path.join(wd, sess)
            if not os.path.isdir(src) or not any(os.path.exists(os.path.join(src, f)) for f in (
                    "cells.csv", "summary.csv", "meta.json", "iters.out")):
                continue
            dst = os.path.join(data, sess, w)
            if os.path.exists(dst):
                sys.exit("--migrate: %s exists; not overwriting" % dst)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.move(src, dst)
            log("moved %s -> %s" % (src, dst))
            moved += 1
    log("migrated %d session directories into %s" % (moved, data))


def fake_pickbench_csv():
    lines = ["config,classes,keys,overdue,depth,case,median_cycles,p99_cycles"]
    for c, base in (("fifo", 10), ("prio", 24), ("prio_edf", 27), ("hinted", 30), ("edf", 26),
                    ("prio+cap", 33), ("hinted+cap", 36), ("hinted+promote", 37)):
        for cl in (1, 2, 3):
            for keys in ("equal", "distinct"):
                for case in ("warm", "cold"):
                    for d in (2, 4, 8, 16, 32):
                        m = base + 3 * d + (4 if case == "cold" else 0)
                        lines.append("%s,%d,%s,none,%d,%s,%d,%d" % (c, cl, keys, d, case, m, 2 * m))
    return "\n".join(lines) + "\n"


def run_pickbench(args, cfg, nodes, sha, key):
    """Pickbench (DESIGN.md 8.4) on the pair's server, clock pinned, with the
    +cap/+promote options: data/<session>/pickbench/<pair>-<host>.csv.
    Skipped if that file exists."""
    host = args.hosts.get("server") or "server"
    d = os.path.join(session_root(args.data, args.session), "pickbench")
    out = os.path.join(d, "%s-%s.csv" % (args.pair or "-", host))
    if os.path.exists(out):
        log("pickbench: %s exists" % out)
        return
    ensure_builds(cfg, nodes, sha, key, False)
    nodes.server.run(KILL, timeout=60, check=False)
    clock = pin_clock(nodes.server, cfg)
    log("pickbench on %s (pair %s)" % (host, args.pair))
    if args.fake:
        text, err = fake_pickbench_csv(), "fake"
    else:
        text = nodes.server.run(
            "cd %s/study/pickbench && make -s clean && make -s options > /tmp/study_pickbench_make.log "
            "2>&1 && taskset -c 2 ./pickbench 2> /tmp/study_pickbench.err" % cfg["repo"], timeout=7200)
        err = nodes.server.run("cat /tmp/study_pickbench.err", check=False)
    if not text.startswith("config,"):
        sys.exit("pickbench on %s: unexpected output:\n%s" % (host, text[:500]))
    os.makedirs(d, exist_ok=True)
    with open(out + ".tmp", "w") as f:
        f.write(text)
    with open(os.path.join(d, "%s-%s.meta.json" % (args.pair or "-", host)), "w") as f:
        json.dump({"host": host, "pair": args.pair, "hardware": args.hardware, "code_sha": sha,
                   "clock": clock, "stderr": err, "finished": time.strftime("%Y-%m-%dT%H:%M:%S")},
                  f, indent=1, sort_keys=True)
        f.write("\n")
    os.replace(out + ".tmp", out)
    log("pickbench: %s (%d rows)" % (out, text.count("\n") - 1))


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("workload", nargs="?")
    ap.add_argument("--variant", help="variant name, comma list, or 'all' (default: base)")
    ap.add_argument("--session", help="session id (default: now; 'smoke-<now>' with --smoke)")
    ap.add_argument("--configs", help="comma-separated (default: the workload's list)")
    ap.add_argument("--phases", help="comma-separated subset of the workload's phases")
    ap.add_argument("--repeats", type=int, default=S.BASE_REPEATS)
    ap.add_argument("--no-extra", action="store_true", help="never run the 2 extra passes")
    ap.add_argument("--knee-f", help="CONFIG=RPS,...: stage 2 around this F, skipping stage 1")
    ap.add_argument("--smoke", action="store_true",
                    help="each configuration once, one short level: validates the pipeline")
    ap.add_argument("--dry-run", action="store_true",
                    help="print every remote command against simulated nodes; write nothing")
    ap.add_argument("--fake", action="store_true", help="simulated nodes (lib/fake.py)")
    ap.add_argument("--fake-faults", type=float, default=0.0,
                    help="--fake: probability a client run fails (harness error)")
    ap.add_argument("--fake-client-limited", type=float, default=0.0)
    ap.add_argument("--fake-stop-after", type=int, default=0, help=argparse.SUPPRESS)
    ap.add_argument("--fake-tap", action="store_true", help=argparse.SUPPRESS)
    ap.add_argument("--fake-firmware", default="14.32.1020", help=argparse.SUPPRESS)
    ap.add_argument("--nodes", default=os.path.join(HERE, "nodes.json"))
    ap.add_argument("--hardware", help="hardware profile: hardware/<NAME>.json (xl170, c6525); "
                    "required on real nodes")
    ap.add_argument("--data", default=os.environ.get("STUDY_DATA") or os.path.join(HERE, "data"),
                    help="the data directory (default study/data; gitignored)")
    ap.add_argument("--calibration", help="default: <data>/calibration-<hardware>.json")
    ap.add_argument("--calibrate-iters", action="store_true")
    ap.add_argument("--write-calibration", metavar="SESSION")
    ap.add_argument("--pair", help="the node pair: an entry of nodes.json's \"pairs\" "
                    "(merged over its top-level keys); recorded with every run and cell")
    ap.add_argument("--priority", metavar="ITEMS",
                    help="run DESIGN.md 10's priority items in order (e.g. 1 or 4,5,6), "
                    "skipping finished cells and variants another pair is running; exit 3 if "
                    "work is left in error, 5 if only variants another pair held were skipped")
    ap.add_argument("--plan", action="store_true",
                    help="print the priority items and the window plan, then exit")
    ap.add_argument("--pair-info", action="store_true",
                    help="print the pair's hostnames, NIC firmware and CPU as JSON (exit 4 if a "
                    "NIC's firmware is below the hardware's minimum)")
    ap.add_argument("--pickbench", action="store_true", help="pickbench on the pair's server")
    ap.add_argument("--migrate", metavar="OLD_RESULTS",
                    help="move OLD_RESULTS/<workload>/<session>/ to <data>/<session>/<workload>/")
    args = ap.parse_args()

    if args.plan:
        print(plan_text())
        return
    if args.migrate:
        migrate(args.migrate, args.data)
        return
    simulated = args.fake or args.dry_run
    if not args.hardware:
        if not simulated and not args.write_calibration:
            ap.error("--hardware is required on real nodes (%s)" % ", ".join(sorted(
                f[:-5] for f in os.listdir(os.path.join(HERE, "hardware")) if f.endswith(".json"))))
        args.hardware = "xl170"
    hw = load_hardware(args.hardware)
    args.calibration = args.calibration or os.path.join(args.data, hw["calibration"])

    if args.write_calibration:
        write_calibration(args.write_calibration, args.data, args.calibration)
        return
    modes = [m for m in ("calibrate_iters", "priority", "pair_info", "pickbench") if getattr(args, m)]
    if not args.workload and not modes:
        ap.error("a workload (or --priority, --calibrate-iters, --pair-info, --pickbench) is required")
    if (args.workload and modes) or len(modes) > 1:
        ap.error("give one of: a workload, --priority, --calibrate-iters, --pair-info, --pickbench")
    if (args.pickbench or args.pair_info) and not args.session:
        ap.error("--pickbench and --pair-info need --session")
    args.session = args.session or (("smoke-" if args.smoke else "") + time.strftime("%Y%m%d-%H%M%S"))
    cal = json.load(open(args.calibration)) if os.path.exists(args.calibration) else {}
    if simulated:
        cal = dict({"fakework": "sqrt", "iters_per_us": 319.0, "stock_light_p99_us": 7.0,
                    "handler_us": {"1": 1.22, "2": 2.2, "5": 5.225, "10": 10.235, "50": 50.26}},
                   **{k: v for k, v in cal.items() if v})
        from lib.fake import FakeNode, FakeWorld
        world = FakeWorld(seed=1,
                          faults=args.fake_faults, client_limited=args.fake_client_limited,
                          stop_after=args.fake_stop_after, tap=args.fake_tap,
                          host_prefix="fake-%s" % (args.pair or "A").lower(),
                          firmware=args.fake_firmware)
        cfg = apply_hardware(FAKE_NODES, hw)
        nodes = Nodes(FakeNode("server", world, echo=args.dry_run),
                      FakeNode("client", world, echo=args.dry_run))
        sha, key = code_version(check=False)
    else:
        if not cal.get("iters_per_us") and not args.calibrate_iters and not args.pair_info:
            sys.exit("%s has no iters_per_us: run --calibrate-iters and --write-calibration "
                     "first (run_all.sh does)" % args.calibration)
        cfg = apply_hardware(pair_cfg(json.load(open(args.nodes)), args), hw)
        nodes = Nodes(Node("server", cfg["server"]["ssh"]), Node("client", cfg["client"]["ssh"]))
        sha, key = code_version(check=not args.pair_info)
    info, problems = pair_info(cfg, nodes, hw)
    args.hosts = {r: info[r].get("host", "") for r in info}
    if args.pair_info:
        print("PAIRINFO " + json.dumps({"pair": args.pair, "hardware": hw["name"], "code_sha": sha,
                                        "code_key": key, "nodes": info, "problems": problems},
                                       sort_keys=True))
        if not args.dry_run:
            record_session(args, hw, info)
        for p in problems:
            log("ERROR: " + p)
        sys.exit(4 if problems else 0)
    if problems:
        sys.exit("pair %s: %s" % (args.pair, "; ".join(problems)))
    out_root = tempfile.mkdtemp(prefix="study-dry-") if args.dry_run else args.data
    args.hw = hw
    if not args.dry_run:
        record_session(args, hw, info)
        copy_calibration(args, args.calibration)

    if args.pickbench:
        run_pickbench(args, cfg, nodes, sha, key)
        return

    if args.calibrate_iters:
        sess = Session(args, cfg, nodes, cal, "cal-iters", sha, key, out_root)
        ensure_builds(cfg, nodes, sha, key, False)
        nodes.server.run(KILL, timeout=60, check=False)
        pin_clock(nodes.server, cfg)
        nodes.server.put(runtime_config(cfg, "server", 1), "/tmp/study_server.config")
        nodes.server.bg("cd %s && exec sudo ./iokerneld %s nicpci %s" % (
            cfg["repo"], node_cfg(cfg, "server", "iokernel_args", "ias"),
            node_cfg(cfg, "server", "nic_pci")), IOK_LOG)
        nodes.server.wait_for(IOK_LOG, "running dataplane", 60)
        calibrate_iters(sess)
        sess.kill()
        return

    if args.priority:
        items = [int(x) for x in args.priority.split(",")]
        for it in items:
            if it not in PRIORITY:
                ap.error("--priority: items are %s" % ", ".join(map(str, sorted(PRIORITY))))
        busy, bad = [], []
        for it in items:
            log("priority item %d: %s" % (it, PRIORITY_TITLES[it]))
            for w, v in PRIORITY[it]:
                st = run_workload(args, cfg, nodes, cal, sha, key, out_root, w, [v])
                if st["skipped"]:
                    busy.append("%s/%s" % (w, v))
                if st["errors"] or st["unfinished"]:
                    bad.append("%s/%s" % (w, v))
        if busy:
            log("left to the other pair (running there): %s; rerun this command when it is "
                "done to check that nothing is left" % ", ".join(busy))
        if bad:
            log("unfinished (errors; rerun the same command to retry): %s" % ", ".join(bad))
        if args.dry_run:
            shutil.rmtree(out_root, ignore_errors=True)
        if bad:
            sys.exit(3)
        if busy:
            sys.exit(5)
        log("priority items %s: done" % args.priority)
        return
    base = S.load_workload(args.workload)
    variants = (base["variant_names"] if args.variant == "all" else
                (args.variant or "base").split(","))
    st = run_workload(args, cfg, nodes, cal, sha, key, out_root, args.workload, variants)
    if args.smoke and st["smoke_problems"]:
        sys.exit(2)


def run_workload(args, cfg, nodes, cal, sha, key, out_root, workload, variants):
    """Runs the variants of one workload in one session; a variant another
    process (pair) is running is skipped. Returns {skipped: [variants
    another pair holds], errors: [variants not run], unfinished: cells left
    in error, smoke_problems}."""
    base = S.load_workload(workload)
    specs = [S.load_workload(workload, v) for v in variants]
    for sp in specs:
        check_spec_fits(sp, args.hw)
    sess = Session(args, cfg, nodes, cal, base["id"], sha, key, out_root)
    need_stock = any(S.build_of(c) == "stock" for sp in specs
                     for c in (args.configs.split(",") if args.configs else sp["configs"]))
    run = {"id": "%s-%d-%s" % (time.strftime("%Y%m%dT%H%M%S"), os.getpid(),
                                "-".join(variants)),
           "pair": args.pair or "", "code_sha": sha, "code_key": key,
           "args": {k: v for k, v in vars(args).items() if k != "hw"},
           "variants": variants, "hardware": args.hw["name"], "hosts": args.hosts,
           "nodes": {"server": cfg["server"], "client": cfg["client"],
                     "iokernel_args": cfg.get("iokernel_args"), "clock_method":
                     args.hw["clock"]["method"]},
           "started": time.strftime("%Y-%m-%dT%H:%M:%S")}
    sess.start_run(run)
    log("%s, session %s, variants %s, code %s (%s)%s%s" % (
        base["id"], args.session, ",".join(variants), sha[:10], key,
        ", pair %s" % args.pair if args.pair else "",
        " [dry run: nothing is written]" if args.dry_run else ""))
    for sp in specs:
        log("  %s: %d kthreads, %d conns, kinds %s, hintmap %s, configs %s, phases %s" % (
            sp["variant"], sp["server_kthreads"], sp["conns"], S.kinds_arg(sp, cal),
            S.hintmap_arg(sp) or "-", ",".join(sp["configs"]), ",".join(sp["phases"])))
    ensure_builds(cfg, nodes, sha, key, need_stock)
    sess.update_run(clock={n.name: pin_clock(n, cfg) for n in nodes.distinct()})
    skipped, errors = [], []
    try:
        for sp in specs:
            try:
                if args.dry_run:
                    run_variant(sess, sp, args)
                    continue
                with R.variant_lock(sess.dir, sp["variant"], "pair %s" % (args.pair or "-")):
                    run_variant(sess, sp, args)
            except R.Busy as e:
                log("skipping %s/%s: %s" % (base["id"], sp["variant"], e))
                skipped.append(sp["variant"])
            except HarnessError as e:
                log("ERROR, variant %s/%s not run: %s" % (base["id"], sp["variant"], e))
                errors.append(sp["variant"])
    finally:
        try:
            sess.kill()
        except (RemoteError, subprocess.TimeoutExpired):
            pass
        sess.update_run(finished=time.strftime("%Y-%m-%dT%H:%M:%S"), levels=sess.levels_run,
                        skipped=skipped, errors=errors)
    smoke_problems = smoke_report(sess) if args.smoke and not args.dry_run else 0
    if args.dry_run and not args.priority:
        shutil.rmtree(out_root, ignore_errors=True)
    log("done: %s (%d levels)" % (os.path.relpath(sess.dir, HERE) if not args.dry_run else
                                  "dry run", sess.levels_run))
    return {"skipped": skipped, "errors": errors, "unfinished": sess.unfinished,
            "smoke_problems": smoke_problems}


def smoke_report(sess):
    """What a smoke run must show before real sessions: every configuration
    ran, rows per kind parsed, the trace lines present (each cell's last
    attempt). Returns the number of incomplete cells."""
    rows = R.read_csv(os.path.join(sess.dir, "summary.csv"))
    cells = sorted(R.finished_cells(sess.dir).values(), key=lambda c: c["cell"])
    segs = R.read_csv(os.path.join(sess.dir, "segments.csv"))
    waits = R.read_csv(os.path.join(sess.dir, "waits.csv"))
    ctr = R.read_csv(os.path.join(sess.dir, "counters.csv"))
    print("\nsmoke check (%s):" % sess.dir)
    print("%-26s %-6s %-8s %-6s %-5s %-5s %-5s %-5s %s" % (
        "cell", "status", "sent", "kinds", "segs", "waits", "rx", "stats", "p99 per kind"))
    problems = 0
    for c in cells:
        rs = [r for r in rows if r["cell"] == c["cell"] and r["attempt"] == c["attempt"]]
        allr = next((r for r in rs if r["group"] == "all"), {})
        kinds = [r for r in rs if r["group"].startswith("kind:")]
        sg = [r for r in segs if r["cell"] == c["cell"] and r["attempt"] == c["attempt"]]
        wt = [r for r in waits if r["cell"] == c["cell"] and r["attempt"] == c["attempt"]]
        rx = [r for r in ctr if r["cell"] == c["cell"] and r["attempt"] == c["attempt"]
              and any(k.startswith("rx_k") and r[k] for k in r)]
        # runtime_sched_stats 1 (smoke turns it on for every hints build):
        # the per-class pick counters must be there
        st = [r for r in ctr if r["cell"] == c["cell"] and r["attempt"] == c["attempt"]
              and any(r.get(k) not in (None, "", "0") for k in ("pick_high", "pick_normal",
                                                                "pick_low"))]
        want_st = c["config"] != "stock" and c["phase"] == "smoke"
        ok = (c["status"] == "ok" and kinds and sg and wt and (rx or c["phase"] == "levels")
              and (st or not want_st))
        problems += not ok
        print("%-26s %-6s %-8s %-6d %-5d %-5d %-5s %-5s %s" % (
            c["cell"][:26], c["status"], allr.get("sent_rps", "-"), len(kinds), len(sg), len(wt),
            "yes" if rx else "NO", "yes" if st else ("NO" if want_st else "-"),
            " ".join("%s=%s" % (r["group"][5:], r["p99"]) for r in kinds)))
    if not cells:
        problems += 1
    print("smoke: %s" % ("OK" if not problems else "%d cell(s) incomplete" % problems))
    return problems


if __name__ == "__main__":
    main()
