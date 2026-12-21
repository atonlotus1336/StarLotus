"""Monitor one approved loopback health endpoint. No daemon or service control."""
import argparse
import asyncio
from contextlib import contextmanager
import json
import os
from pathlib import Path
import re
import tempfile
import time

PATHS = ("/health", "/healthz", "/ready", "/readyz")
HISTORY = 32
SCHEMA = "starlotus.live-operations.v1"


def initial(port, path):
    return dict(schema=SCHEMA, port=port, path=path, checked=None, expires=None,
                failures=0, incident=False, events=[], status="UNKNOWN")


def tick(previous, result, now, interval=15, cap=120, threshold=2, timeout=3):
    """A failed attempt never closes an incident. Only a fresh success can."""
    failures = previous["failures"] + 1 if result != "ok" else 0
    incident = bool(failures and (previous["incident"] or failures >= threshold))
    status = "DOWN" if incident else ("RETRYING" if failures else "UP")
    delay = min(cap, interval * 2 ** min(max(0, failures - 1), 16))
    event = None
    if incident and not previous["incident"]:
        event = "ALERT"
    elif previous["incident"] and not failures:
        event = "RECOVERED"
    history = previous["events"]
    if event:
        history = (history + [dict(at=now, event=event, reason=result)])[-HISTORY:]
    return dict(previous, status=status, checked=now, reason=result,
                expires=now + delay + timeout + 2, delay=delay, failures=failures,
                incident=incident, events=history), event


async def probe(port, path, timeout):
    """Open a new connection on every attempt. Never replay a user request."""
    writer = None
    try:
        async with asyncio.timeout(timeout):
            reader, writer = await asyncio.open_connection("127.0.0.1", port, limit=8192)
            writer.write((f"GET {path} HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\n"
                          "Connection: close\r\n\r\n").encode("ascii"))
            await writer.drain()
            headers = await reader.readuntil(b"\r\n\r\n")
            match = re.fullmatch(rb"HTTP/1\.[01] ([1-5][0-9]{2})(?: [^\r\n]*)?",
                                 headers.split(b"\r\n", 1)[0])
            if not match:
                return "invalid-response"
            code = int(match[1])
            return "ok" if 200 <= code < 300 else f"http-{code}"
    except TimeoutError:
        return "timeout"
    except (asyncio.IncompleteReadError, asyncio.LimitOverrunError):
        return "invalid-response"
    except OSError:
        return "connection-error"
    finally:
        if writer is not None:
            writer.close()


def load(file):
    if file.is_symlink() or not file.is_file() or file.stat().st_size > 32768:
        raise ValueError("Expected a private monitor snapshot")
    state = json.loads(file.read_bytes())
    if (not isinstance(state, dict) or state.get("schema") != SCHEMA
            or type(state.get("incident")) is not bool
            or type(state.get("failures")) is not int or state["failures"] < 0
            or type(state.get("port")) is not int or not 1 <= state["port"] <= 65535
            or not isinstance(state.get("reason"), str)
            or (state["reason"] == "ok") != (state["failures"] == 0)
            or state["incident"] and not state["failures"]
            or state.get("path") not in PATHS or not isinstance(state.get("events"), list)
            or len(state["events"]) > HISTORY
            or not all(type(state.get(k)) is int for k in ("expires", "checked", "delay"))
            or not 1 <= state["delay"] <= 3600
            or not 0 < state["expires"] - state["checked"] <= state["delay"] + 32
            or state.get("status") != ("DOWN" if state["incident"] else
                                       "RETRYING" if state["failures"] else "UP")):
        raise ValueError("Invalid monitor state")
    return state


def view(state, now):
    if not state["checked"] <= now < state["expires"]:
        return dict(state, status="STALE")
    return state


def save(file, state):
    stream = tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=file.parent,
                                         delete=False)
    temp = Path(stream.name)
    try:
        with stream:
            json.dump(state, stream, indent=2)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp, file)
    finally:
        temp.unlink(missing_ok=True)


@contextmanager
def exclusive(file):
    # Never remove the lock path while another process could hold its inode.
    lock = file.with_name(file.name + ".lock")
    if file.is_symlink() or lock.is_symlink():
        raise ValueError("Use a private folder without links")
    with lock.open("a+b") as handle:
        handle.seek(0)
        if os.name == "nt":
            import msvcrt
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


async def watch(args):
    file = args.state
    with exclusive(file):
        state = load(file) if file.exists() else initial(args.port, args.path)
        if (state["port"], state["path"]) != (args.port, args.path):
            raise ValueError("Use a different state file for each endpoint")
        count = 0
        while True:
            result = await probe(args.port, args.path, args.timeout)
            state, event = tick(state, result, int(time.time()), args.interval, args.cap,
                                args.threshold, args.timeout)
            save(file, state)
            count += 1
            if event or count == 1:
                print(json.dumps(dict(event=event or "START", status=state["status"],
                                      at=state["checked"], reason=result, port=args.port)),
                      flush=True)
            if count == args.count:
                return 0 if state["status"] == "UP" else 1
            await asyncio.sleep(state["delay"])


def example():
    state = initial(8000, "/health")
    now = 0
    for result in ("ok", "connection-error", "timeout", "http-503", "ok"):
        state, event = tick(state, result, now, interval=5, cap=20)
        yield dict(at=now, status=state["status"], event=event,
                   next_in=state["delay"], reason=result)
        now += state["delay"]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    commands = parser.add_subparsers(dest="command")
    commands.add_parser("demo", help="Simulate an outage without network or file access")
    status = commands.add_parser("status", help="Read a snapshot without probing")
    status.add_argument("--state", type=Path, required=True)
    run = commands.add_parser("watch", help="Check a local HTTP health endpoint in foreground")
    run.add_argument("--port", type=int, required=True)
    run.add_argument("--state", type=Path, required=True)
    run.add_argument("--path", choices=PATHS, default="/health")
    for flag, default in (("interval", 15), ("timeout", 3), ("threshold", 2),
                          ("cap", 120), ("count", 0)):
        run.add_argument("--" + flag, type=int, default=default)
    args = parser.parse_args(argv)
    if args.self_test or args.command == "demo":
        rows = list(example())
        if [r["event"] for r in rows] != [None, None, "ALERT", None, "RECOVERED"]:
            raise RuntimeError("Incident transition failed")
        print("PASS" if args.self_test else json.dumps(rows, indent=2))
        return 0
    try:
        if args.command == "status":
            state = view(load(args.state), int(time.time()))
            print(json.dumps(state, indent=2))
            return 0 if state["status"] == "UP" else 1
        if args.command != "watch":
            parser.error("Choose demo, watch or status")
        if not (1 <= args.port <= 65535 and 1 <= args.interval <= args.cap <= 3600
                and 1 <= args.timeout <= 30 and 1 <= args.threshold <= 100 and args.count >= 0):
            parser.error("Check port, interval, cap, timeout, threshold and count")
        return asyncio.run(watch(args))
    except KeyboardInterrupt:
        return 130
    except (OSError, ValueError, RecursionError):
        parser.error("Check the state file, endpoint selection and writer lock")


if __name__ == "__main__":
    raise SystemExit(main())
