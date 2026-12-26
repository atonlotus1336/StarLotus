"""Supervise one read-only Verified Execution worker per trusted project session."""
import argparse
import json
import os
from pathlib import Path
import queue
import stat
import subprocess
import sys
import threading
import time

HERE = Path(__file__).resolve().parent
WORKER = HERE.parent / "verified-execution" / "worker.py"
sys.path.insert(0, str(HERE.parent / "change-tools"))
from contract import LIMIT, digest, load, read, require, target, unique


def location(path):
    path = Path(path).absolute()
    for node in (*reversed(path.parents), path):
        info = node.lstat()
        require(not stat.S_ISLNK(info.st_mode) and
                not getattr(info, "st_file_attributes", 0) & 1024, "Linked input")
    return path.resolve(strict=True)


def exchange(child, request, replies):
    """The caller can interrupt either a blocked write or a blocked read."""
    try:
        child.stdin.write(request)
        child.stdin.flush()
        raw = child.stdout.readline(8193)
        require(raw.endswith(b"\n") and len(raw) <= 8192, "Missing or large reply")
        replies.put(json.loads(raw.decode(), object_pairs_hook=unique))
    except (OSError, ValueError, RecursionError):
        replies.put(None)


def limits(number, maximum):
    require(type(number) in (int, float) and 0 < number <= maximum, "Invalid time limit")
    return number


class Session:
    """One user, one project, one source revision, one policy. Always close after use."""

    def __init__(self, root, policy, *, jobs=32, timeout=5, idle=30, mode="auto"):
        require(type(jobs) is int and 1 <= jobs <= 256, "Invalid job limit")
        require(mode in ("on", "auto"), "Host must enable the runtime and verification")
        self.jobs = jobs
        self.timeout = limits(timeout, 60)
        self.idle = limits(idle, 300)
        self.root = location(root)
        self.policy = location(policy)
        require(self.root.is_dir() and not self.policy.is_relative_to(self.root),
                "Supply a project and separate policy")
        rules = read(self.policy)
        obj = json.loads(rules.decode("utf-8-sig"), object_pairs_hook=unique)
        require(type(obj) is dict, "Invalid policy")
        self.source = target(self.root, obj.get("file"))
        self.version = digest(rules)
        self.original = digest(read(self.source))
        self.identity = self.root.stat()
        self.generation = 0
        self.count = 0
        self.child = None
        self.timer = None
        self.closed = False
        self.lock = threading.Lock()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()

    def _stop(self):
        if self.timer:
            self.timer.cancel()
            self.timer = None
        proc = self.child
        if proc is not None:
            if proc.poll() is None:
                proc.kill()
            proc.wait(timeout=5)
            proc.stdin.close()
            proc.stdout.close()
            self.child = None

    def close(self):
        with self.lock:
            self.closed = True
            self._stop()

    def _expire(self):
        with self.lock:
            if self.timer is threading.current_thread():
                self._stop()

    def _unchanged(self):
        try:
            return (location(self.root) == self.root and
                    os.path.samestat(self.identity, self.root.stat()) and
                    location(self.policy) == self.policy and
                    digest(read(self.policy)) == self.version and
                    digest(read(self.source)) == self.original)
        except (ValueError, OSError, RuntimeError):
            return False

    def _start(self):
        self.child = subprocess.Popen(
            [sys.executable, "-IB", str(WORKER), str(self.root), str(self.policy),
             "--jobs", str(self.jobs)], cwd=WORKER.parent, stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, close_fds=True,
            env={k: os.environ[k] for k in ("SYSTEMROOT", "WINDIR", "LANG", "LC_ALL", "PATH")
                 if k in os.environ})
        self.generation += 1
        self.count = 0

    def check(self, attempts, *, cancel=None):
        """A failure never resends a draft. Only verified results carry a review ID."""
        if not self.lock.acquire(blocking=False):
            return {"status": "busy"}
        try:
            if self.closed:
                return {"status": "closed"}
            if self.timer:
                self.timer.cancel()
                self.timer = None
            if cancel is not None and cancel.is_set():
                self._stop()
                return {"status": "cancelled"}
            if not self._unchanged():
                self.closed = True
                self._stop()
                return {"status": "stale"}
            try:
                require(type(attempts) is list and 1 <= len(attempts) <= 3, "Invalid count")
                for change in attempts:
                    require(type(change) is dict and
                            set(change) in ({"file", "before", "after", "sha256"},
                                            {"file", "sha256", "content"}) and
                            set(change) == set(attempts[0]) and
                            all(type(v) is str and len(v) <= LIMIT for v in change.values()) and
                            change["file"] == self.source.name and change["sha256"] == self.original and
                            change.get("before") == attempts[0].get("before"), "Invalid request")
                request = json.dumps(attempts, ensure_ascii=False).encode() + b"\n"
                require(len(request) <= LIMIT, "Request too large")
            except (ValueError, TypeError):
                self._stop()
                return {"status": "blocked"}
            return self._dispatch(request, cancel, len(attempts))
        except (OSError, subprocess.SubprocessError, RuntimeError):
            self._stop()
            return {"status": "unavailable"}
        finally:
            self.lock.release()

    _exchange = staticmethod(exchange)

    def _dispatch(self, request, cancel, size):
        deadline = time.monotonic() + self.timeout
        if self.child is not None and self.child.poll() is not None:
            self._stop()
        if self.child is None:
            self._start()
        self.count += 1
        replies = queue.Queue(1)
        thread = threading.Thread(target=self._exchange, args=(self.child, request, replies), daemon=True)
        thread.start()
        try:
            while thread.is_alive():
                if cancel is not None and cancel.is_set():
                    break
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    break
                thread.join(min(0.02, remaining))
            if cancel is not None and cancel.is_set():
                return {"status": "cancelled"}
            if time.monotonic() >= deadline:
                return {"status": "timeout"}
            if not self._unchanged():
                self.closed = True
                return {"status": "stale"}
            response = replies.get_nowait()
            if (type(response) is not dict or response.get("job") != self.count or
                    response.get("status") not in ("verified", "rejected")):
                return {"status": "unavailable"}
            result = dict(status=response["status"], generation=self.generation, job=self.count)
            if response["status"] == "verified":
                token = response.get("id")
                choice = response.get("selected")
                if (type(token) is not str or len(token) != 64 or
                        any(c not in "0123456789abcdef" for c in token) or
                        type(choice) is not int or not 0 <= choice < size):
                    return {"status": "unavailable"}
                result.update(id=token, selected=choice)
            if self.count < self.jobs:
                timer = threading.Timer(self.idle, self._expire)
                timer.daemon = True
                timer.start()
                self.timer = timer
            return result
        finally:
            if self.timer is None:
                self._stop()
                thread.join(timeout=1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--project", type=Path)
    parser.add_argument("--policy", type=Path)
    parser.add_argument("--requests", nargs="+", type=Path)
    parser.add_argument("--jobs", type=int, default=32)
    parser.add_argument("--timeout", type=float, default=5)
    parser.add_argument("--mode", choices=("auto", "on", "watch", "off"), default="auto")
    args = parser.parse_args()
    if args.mode in ("off", "watch"):
        print(json.dumps({"status": args.mode, "checked": 0}))
        return 2
    if args.self_test:
        from tempfile import TemporaryDirectory
        from contract import fixture
        with TemporaryDirectory() as tmp:
            root = Path(tmp).resolve() / "sample"
            root.mkdir()
            change, rules = fixture(root)
            policy = root.parent / "policy.json"
            policy.write_text(json.dumps(rules), encoding="utf-8")
            with Session(root, policy) as session:
                first = session.check([change])
                second = session.check([dict(change, after="wrong")])
                require(first["status"] == "verified" and second["status"] == "rejected"
                        and second["job"] == 2, "Self-test failed")
            print("PASS")
            return 0
    if not (args.project and args.policy and args.requests and len(args.requests) <= 256):
        parser.error("Supply --project, --policy and --requests with 1 to 256 draft files")
    try:
        with Session(args.project, args.policy, jobs=args.jobs, timeout=args.timeout) as session:
            failed = False
            for index, path in enumerate(args.requests, 1):
                result = session.check([load(location(path))])
                print(json.dumps(dict(result, input=index)), flush=True)
                if result["status"] not in ("verified", "rejected"):
                    return 2
                failed |= result["status"] == "rejected"
            return int(failed)
    except (OSError, ValueError, RecursionError, RuntimeError):
        print('{"status":"blocked"}')
        return 2
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
