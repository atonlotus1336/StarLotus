"""One reusable process, a trusted local policy and bounded JSON lines. No writes."""
import argparse
import json
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "change-tools"))
from contract import LIMIT, checked, digest, fixture, load, read, require, unique


class Worker:
    def __init__(self, root, rules):
        self.root = root.resolve(strict=True)
        self.rules = rules.resolve(strict=True)
        require(not self.rules.is_relative_to(self.root), "Keep rules outside project")
        raw = read(self.rules)
        self.policy = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique)
        require(type(self.policy) is dict, "Expected a policy")
        self.version = digest(raw)
        self.jobs = 0

    def repair(self, change, suggest):
        """Ask a trusted host for replacement text only, with two correction turns."""
        current = dict(change)
        field = "content" if "content" in current else "after"
        errors = []
        for turn in range(3):
            result = self.run([current])
            if result["status"] == "verified":
                return dict(result, errors=errors, corrections=turn, draft=current)
            errors.extend(result["errors"])
            if turn < 2:
                current[field] = suggest(current[field], tuple(errors))
        return dict(result, errors=errors, corrections=2)

    def run(self, attempts):
        require(type(attempts) is list and 1 <= len(attempts) <= 3, "Pass one to three drafts")
        self.jobs += 1
        errors = []
        first = attempts[0]
        for change in attempts:
            require(type(change) is dict and type(first) is dict and
                    set(change) == set(first) and
                    change.get("file") == self.policy.get("file") and
                    all(change.get(k) == first.get(k) for k in ("sha256", "before")),
                    "Only replacement text can change on retry")
            require(digest(read(self.rules)) == self.version, "Restart after policy change")
            try:
                path, old, _, report = checked(self.root, change, self.policy)
            except (ValueError, SyntaxError, OverflowError, RecursionError) as exc:
                errors.append(str(exc)[:120])
                continue
            require(read(path) == old and digest(read(self.rules)) == self.version,
                    "Inputs changed during verification")
            return dict(job=self.jobs, status="verified", selected=len(errors), id=report["id"],
                        errors=errors)
        return dict(job=self.jobs, status="rejected", errors=errors)


def serve(worker, stream, count):
    for _ in range(count):
        raw = stream.readline(LIMIT + 1)
        if not raw:
            break
        start = time.perf_counter()
        try:
            require(len(raw) <= LIMIT, "Request too large")
            result = worker.run(json.loads(raw.decode(), object_pairs_hook=unique))
        except (ValueError, OSError, TypeError, OverflowError, RecursionError) as exc:
            result = dict(status="blocked", error=type(exc).__name__)
        print(json.dumps(dict(result, elapsed_ms=round((time.perf_counter()-start)*1000, 3))),
              flush=True)
        if len(raw) > LIMIT:
            break


def self_test():
    from tempfile import TemporaryDirectory
    with TemporaryDirectory() as d:
        root = Path(d) / "project"
        root.mkdir()
        change, rules = fixture(root)
        policy = root.parent / "rules.json"
        policy.write_text(json.dumps(rules))
        worker = Worker(root, policy)
        bad = dict(change, after="pending")
        assert worker.run([bad])["status"] == "rejected"
        assert worker.run([bad, change])["selected"] == 1
        assert (root / "note.txt").read_bytes() == b"Status: draft\n"
        print("PASS")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", type=Path)
    parser.add_argument("policy", nargs="?", type=Path)
    parser.add_argument("--jobs", type=int, default=32)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
    else:
        if not (args.root and args.policy and 1 <= args.jobs <= 256):
            parser.error("Supply project, policy and a job limit of 1 to 256")
        serve(Worker(args.root, args.policy), sys.stdin.buffer, args.jobs)
