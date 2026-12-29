"""Replay a reader update and rollback without restarting either MCP connection."""
from contextlib import ExitStack
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "modules/marm"))
from index import build


def rpc(proc, method, params, key=1):
    message = dict(jsonrpc="2.0", method=method, params=params)
    if key is not None:
        message["id"] = key
    proc.stdin.write(json.dumps(message).encode() + b"\n")
    proc.stdin.flush()
    if key is not None:
        reply = json.loads(proc.stdout.readline())
        assert reply["id"] == key
        return reply["result"]


def test_two_open_readers(tmp_path):
    root = tmp_path.resolve() / "kit"
    files = ["modules/adapters/native_server.py", "modules/worker-transport/worker_port/mcp.py"]
    files += ["modules/marm/" + n + ".py" for n in ("index", "marm", "activity", "catalog", "context")]
    for name in files:
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, root / name)
    manifest = root / "managed-files.json"

    def publish():
        hashes = {name: hashlib.sha256((root / name).read_bytes()).hexdigest() for name in files}
        manifest.write_text(json.dumps(dict(install_root=str(root), files=files, sha256=hashes)),
                            encoding="utf8")

    publish()
    reader = root / "modules/marm/index.py"
    original = reader.read_bytes()
    db = tmp_path / "guide.db"
    source = ROOT / "docs/UPDATE-AND-REMOVE.md"
    build(db, "Guide", [source])
    cmd = [sys.executable, "-IB", root / files[0], "--database", db, "--project", "Guide", "--assist"]
    with ExitStack() as stack:
        clients = []
        for _ in range(2):
            proc = stack.enter_context(subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE))
            stack.callback(proc.stdin.close)
            clients.append(proc)
            rpc(proc, "initialize", dict(protocolVersion="2025-06-18", capabilities={},
                                         clientInfo=dict(name="test", version="1")))
            rpc(proc, "notifications/initialized", {}, None)

        def check(expected):
            for client in clients:
                for tool in ("star_search", "star_context"):
                    reply = rpc(client, "tools/call", dict(name=tool, arguments=dict(query="undo installation")))
                    if expected is None:
                        assert reply["isError"]
                        continue
                    assert not reply["isError"]
                    result = json.loads(reply["content"][0]["text"])
                    hits = result if tool == "star_search" else result["evidence"]
                    assert [hit["excerpt"] for hit in hits] == expected

        text = source.read_bytes().decode().strip()
        check([text])
        # A valid Python edit must not run until its matching manifest is present.
        reader.write_bytes(original + b"\nIndex.ranked = lambda *a, **kw: []\n")
        check(None)
        publish()
        check([])
        manifest.unlink()
        check(None)
        reader.write_bytes(original)
        publish()
        check([text])
        wrong = tmp_path / "other.db"
        build(wrong, "Other", [source])
        wrong.replace(db)
        check(None)
        assert all(client.poll() is None for client in clients)
