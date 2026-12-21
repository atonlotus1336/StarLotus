"""Measure local checks in disposable folders. Never issue a production credential."""
import argparse
import json
import math
import platform
from pathlib import Path
import statistics
import sys
from tempfile import TemporaryDirectory
import threading
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from runtime import Session
from contract import LIMIT, fixture, require


def sample(folder, name, allowed="ready"):
    root = folder / name
    root.mkdir()
    draft, rules = fixture(root)
    rules["required"] = ["Status: " + allowed]
    policy = folder / (name + ".json")
    policy.write_text(json.dumps(rules), encoding="utf-8")
    return root, policy, draft


def latency(values):
    return {"median_ms": round(statistics.median(values), 3),
            "p95_ms": round(sorted(values)[math.ceil(0.95 * len(values)) - 1], 3),
            "samples_ms": [round(v, 3) for v in values]}


def timed(session, draft):
    start = time.perf_counter()
    result = session.check([draft])
    return result, (time.perf_counter() - start) * 1000


def measure(root, policy, change, count):
    cold, warm = [], []
    with Session(root, policy, jobs=1) as single, Session(root, policy, jobs=count+2) as reused:
        prime, startup = timed(reused, change)
        require(prime["status"] == "verified", "Startup failed")
        for n in range(count):
            draft = dict(change, after="pending") if n % 2 else change
            pair = (single, reused) if n % 2 else (reused, single)
            for session in pair:
                result, ms = timed(session, draft)
                expected = "rejected" if n % 2 else "verified"
                require(result["status"] == expected, "Decision mismatch")
                if not n % 2:
                    require(result["id"] == prime["id"], "Review ID mismatch")
                (cold if session is single else warm).append(ms)
        require(single.generation == count and reused.generation == 1, "Unexpected restart")
    return dict(cold=latency(cold), warm=latency(warm), startup_ms=round(startup, 3),
                decisions_matched=count, cold_starts=count, warm_starts=1,
                faster_median=statistics.median(warm) < statistics.median(cold))


def interrupt(root, policy, change, cancel):
    """Hold an incomplete line on a real worker pipe. No production inputs or hooks."""
    entered = threading.Event()
    stop = threading.Event()

    def stalled(child, request, replies):
        child.stdin.write(b"[")
        child.stdin.flush()
        entered.set()
        child.stdout.readline(8193)

    with Session(root, policy, timeout=5 if cancel else 0.4) as session:
        result = []
        def submit():
            result.append(session.check([change], cancel=stop))

        thread = threading.Thread(target=submit)
        session._exchange = stalled
        start = time.monotonic()
        try:
            thread.start()
            require(entered.wait(4), "Worker did not accept input")
            proc = session.child
            require(proc is not None and proc.poll() is None, "Worker missing")
            require(session.check([change]) == {"status": "busy"}, "Concurrent job accepted")
            if cancel:
                stop.set()
            thread.join(7)
            duration = time.monotonic() - start
            expected = "cancelled" if cancel else "timeout"
            require(result == [{"status": expected}] and proc.poll() is not None
                    and session.child is None and session.generation == 1, "Unsafe interruption")
        finally:
            stop.set()
            thread.join(7)
            del session._exchange
        session.timeout = 5
        again = session.check([change])
        require(again["status"] == "verified" and again["generation"] == 2, "Restart failed")
        return dict(status=expected, elapsed_ms=round(duration * 1000, 3), reaped=True,
                    concurrent_request="busy", next_generation=again["generation"])


def exercise(folder):
    root, policy, change = sample(folder, "one")
    other, second, _ = sample(folder, "two", "pending")
    results = {}
    with Session(root, policy, jobs=2) as a, Session(other, second) as b:
        require(a.check([change])["status"] == "verified", "Expected acceptance")
        require(b.check([change])["status"] == "rejected", "Policy crossed projects")
        require(b.check([dict(change, after="pending")])["status"] == "verified", "Wrong policy")
        results["isolation"] = "distinct decisions for the same draft"
        proc = a.child
        require(a.check([change])["job"] == 2 and proc.poll() is not None, "Job cap failed")
        require(a.check([change])["generation"] == 2, "Rotation failed")
        results["job_limit"] = "rotated after two"
        a.child.kill()
        a.child.wait(timeout=5)
        require(a.check([change])["generation"] == 3, "Crash recovery failed")
        results["restart"] = "new generation on next request"
        second.write_bytes(second.read_bytes() + b"\n")
        results["policy_change"] = b.check([change])["status"]
        (root / "note.txt").write_bytes(b"Changed\n")
        results["source_change"] = a.check([change])["status"]
        require(results["policy_change"] == results["source_change"] == "stale"
                and a.child is None and b.child is None, "Stale decision")
    root, policy, draft = sample(folder, "three")
    with Session(root, policy, idle=0.15) as c:
        require(c.check([dict(draft, after="x" * LIMIT)])["status"] == "blocked"
                and c.generation == 0, "Byte limit failed")
        require(c.check([draft])["status"] == "verified", "Expected acceptance")
        expiry = c.timer
        expiry.join(timeout=5)
        require(not expiry.is_alive() and c.child is None, "Idle worker still alive")
        require(c.check([draft])["generation"] == 2, "Idle restart failed")
        results.update(byte_limit="blocked before launch", idle="expired and restarted")
    results["cancellation"] = interrupt(root, policy, draft, True)
    results["deadline"] = interrupt(root, policy, draft, False)
    require((root / "note.txt").read_bytes() == b"Status: draft\n", "Source modified")
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--samples", type=int, default=12)
    args = parser.parse_args()
    if not 4 <= args.samples <= 100:
        parser.error("Use 4 to 100 samples per path")
    with TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        timing = measure(*sample(folder, "timing"), args.samples)
        checks = exercise(folder)
    print(json.dumps(dict(scope="disposable local text verification", system=platform.system(),
                          python=platform.python_version(), timing=timing, checks=checks,
                          production_qualified=False), indent=2))


if __name__ == "__main__":
    main()
