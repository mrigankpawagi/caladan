"""Running commands on the nodes over ssh."""

import shlex
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor

SSH_OPTS = ["-o", "BatchMode=yes", "-o", "ConnectTimeout=15",
            "-o", "ServerAliveInterval=15"]


class RemoteError(RuntimeError):
    pass


class Node:
    def __init__(self, name, ssh, log=None):
        self.name = name
        self.ssh = ssh
        self.log = log

    def run(self, cmd, timeout=120, check=True):
        """Runs a shell command on the node; returns its stdout."""
        try:
            p = subprocess.run(["ssh"] + SSH_OPTS + [self.ssh, cmd],
                               capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired as e:
            raise RemoteError("%s: timed out after %ds: %s" % (self.name, timeout, cmd[:200])) from e
        if check and p.returncode != 0:
            raise RemoteError("%s: command failed (%d): %s\n%s" % (
                self.name, p.returncode, cmd[:200], (p.stdout + p.stderr)[-2000:]))
        return p.stdout

    def bg(self, cmd, log):
        """Starts a command in the background on the node, output to log."""
        self.run("nohup bash -c %s > %s 2>&1 < /dev/null &" % (shlex.quote(cmd), log),
                 timeout=30)

    def put(self, text, path):
        """Writes text to a file on the node."""
        p = subprocess.run(["ssh"] + SSH_OPTS + [self.ssh, "cat > %s" % shlex.quote(path)],
                           input=text, capture_output=True, text=True, timeout=60)
        if p.returncode != 0:
            raise RemoteError("%s: writing %s failed: %s" % (self.name, path, p.stderr))

    def wait_for(self, path, pattern, timeout, fail_pattern=None):
        """Waits until a line matching pattern appears in a file on the node."""
        deadline = time.time() + timeout
        while time.time() < deadline:
            out = self.run("grep -E %s %s 2>/dev/null | head -1" % (
                shlex.quote(pattern), path), check=False)
            if out.strip():
                return out.strip()
            if fail_pattern:
                bad = self.run("grep -E %s %s 2>/dev/null | head -1" % (
                    shlex.quote(fail_pattern), path), check=False)
                if bad.strip():
                    raise RemoteError("%s: %s" % (self.name, bad.strip()))
            time.sleep(0.5)
        tail = self.run("tail -15 %s" % path, check=False)
        raise RemoteError("%s: timed out waiting for /%s/ in %s\n%s" % (
            self.name, pattern, path, tail))


def parallel(fn, items):
    """Runs fn on each item concurrently; re-raises the first failure."""
    items = list(items)
    with ThreadPoolExecutor(max_workers=max(1, len(items))) as ex:
        return [f.result() for f in [ex.submit(fn, i) for i in items]]
