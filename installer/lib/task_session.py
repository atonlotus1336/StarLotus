"""Single-owner guidance sessions. No listener, model calls or persistent state."""
from collections import OrderedDict
from copy import copy, deepcopy
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
import sys
from time import perf_counter_ns


class Session:
    """Use one instance per trusted client and workspace, on one thread."""

    def __init__(self):
        self._engine = None
        self._plans = OrderedDict()
        self._excerpts = OrderedDict()
        self.lookup = None

    def engine(self, factory):
        if self._engine is None:
            self._engine = factory()
        return self._engine

    def _remember(self, cache, key, build):
        if key in cache:
            cache.move_to_end(key)
            self.hits += 1
        else:
            cache[key] = build()
            if len(cache) > 16:
                cache.popitem(last=False)
        return cache[key]

    def _excerpt(self, key, extract):
        digest, first, last, words = key
        return self._remember(self._excerpts, (digest, first, last, sha256(
            json.dumps(sorted(words)).encode()).digest()), extract)

    def compose(self, engine, task, choice, options):
        self.hits = self.lookup_ns = 0

        def read(index, prompt):
            start = perf_counter_ns()
            try:
                if self.lookup is None:
                    return engine.evidence(index, prompt)
                return self.lookup(*index, prompt, excerpts=self._excerpt)
            finally:
                self.lookup_ns += perf_counter_ns() - start

        if options["index"] or options["count"] is not None or options["passages"]:
            return engine.compose(task, choice, reader=read, **options)
        key = sha256(json.dumps([task, choice, options], sort_keys=True).encode()).digest()
        return deepcopy(self._remember(self._plans, key, lambda: engine.compose(task, choice, **options)))


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Duplicate field")
    return obj


def serve(args, prepare, source, sink):
    session = Session()
    if args.code_index and sys.flags.isolated and sys.flags.no_site:
        # Sibling imports are safe only inside this dedicated isolated interpreter.
        sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "modules/marm"))
        from workspace import lookup
        session.lookup = lookup
    for _ in range(128):
        line = source.readline(65537)
        if not line:
            return
        start = perf_counter_ns()
        result = {"status": "invalid"}
        try:
            if len(line) > 65536:
                raise ValueError
            data = json.loads(line.decode(), object_pairs_hook=unique)
            if type(data) is not dict or data.keys() - {"task", "used", "level"}:
                raise ValueError
            task = data["task"]
            current = copy(args)
            current.used = data.get("used", args.used)
            current.level = data.get("level", args.level or "auto")
            if (type(task) is not str or not task.strip() or len(task.encode()) > 16384
                    or type(current.used) is not int or current.used < args.used
                    or current.level not in ("auto", "1", "2", "3", "4", "5")
                    or (args.level and current.level != args.level)):
                raise ValueError
            if task.lstrip().casefold().startswith("[no-context]"):
                result = {"status": "disabled"}
            else:
                plan = prepare(task, current, session=session)
                result = dict(status="ok", plan=plan, timing=dict(
                    hits=session.hits, lookup_ns=session.lookup_ns, plan_ns=perf_counter_ns()-start))
        except (KeyError, TypeError, ValueError, OSError, RuntimeError, sqlite3.Error, OverflowError):
            pass
        print(json.dumps(result), file=sink, flush=True)
        if len(line) > 65536:
            return
