"""Explicit opt-in registration of project search tools in a recipient-selected host file."""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import tomllib

ROOT = Path(__file__).resolve().parents[2]

HOSTS = ("codex", "claude-code", "cursor", "antigravity", "opencode", "hermes", "moa", "pi")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate keys in host configuration")
    return result


def render(host, original, command):
    text = (original or b"").decode("utf-8-sig")
    item = {"command": command[0], "args": list(command[1:])}
    if host == "pi":
        if original is not None:
            raise ValueError("choose a new Pi extension file")
        template = (ROOT / "modules/adapters/native_pi.ts").read_text(encoding="utf8")
        return template.replace("__STARLOTUS_COMMAND__", json.dumps(command)).encode()
    if host == "codex":
        if "starlotus" in tomllib.loads(text).get("mcp_servers", {}):
            raise ValueError("name already in use")
        result = text + "\n[mcp_servers.starlotus]\n" + "".join(
            f"{k} = {json.dumps(v, ensure_ascii=False)}\n" for k, v in item.items())
        if tomllib.loads(result)["mcp_servers"]["starlotus"] != item:
            raise ValueError("configuration round trip failed")
        return result.encode()
    if host in ("hermes", "moa"):
        import yaml
        # Reject ambiguous YAML and preserve comments outside the edited mapping.
        before = yaml.safe_load(text) or {}
        if not isinstance(before, dict) or not isinstance(before.get("mcp_servers", {}), dict):
            raise ValueError("expected a YAML mapping")
        if "starlotus" in before.get("mcp_servers", {}):
            raise ValueError("name already in use")
        lines = text.splitlines(keepends=True)
        if "mcp_servers" in before:
            hits = [i for i, line in enumerate(lines) if re.fullmatch(r"mcp_servers:\s*(?:#.*)?", line.strip("\r\n"))]
            if len(hits) != 1:
                raise ValueError("use one block-style mcp_servers section")
            lines.insert(hits[0]+1, "\n  starlotus: " + json.dumps(item) + "\n")
        else:
            lines.append("\nmcp_servers:\n  starlotus: " + json.dumps(item) + "\n")
        before.setdefault("mcp_servers", {})["starlotus"] = item
        result = "".join(lines)
        if yaml.safe_load(result) != before:
            raise ValueError("could not preserve YAML configuration")
        return result.encode()
    data = json.loads(text, object_pairs_hook=unique) if text.strip() else {}
    section = "mcp" if host == "opencode" else "mcpServers"
    if not isinstance(data, dict) or not isinstance(data.get(section, {}), dict):
        raise ValueError("expected object configuration")
    if host == "opencode":
        data.setdefault("$schema", "https://opencode.ai/config.json")
    entries = data.setdefault(section, {})
    if "starlotus" in entries:
        raise ValueError("name already in use")
    entries["starlotus"] = ({"type": "local", "command": list(command), "enabled": True}
                           if host == "opencode" else item)
    return (json.dumps(data, indent=2, allow_nan=False) + "\n").encode()


def regular(path):
    if path.is_symlink() or path.absolute() != path.resolve():
        raise ValueError("use a direct path without links")
    if path.exists() and (not path.is_file() or path.stat().st_nlink != 1 or path.stat().st_size > 4_000_000):
        raise ValueError("expected a small ordinary file")
    return path.read_bytes() if path.exists() else None


def write(path, content, previous):
    if regular(path) != previous:
        raise ValueError("concurrent change")
    if content is None:
        path.unlink()
        return
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as out:
        temp = Path(out.name)
        out.write(content)
        out.flush()
        os.fsync(out.fileno())
    try:
        if regular(path) != previous:
            raise ValueError("concurrent change")
        if previous is None:
            os.link(temp, path)
        else:
            os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def register(action, host, config, state, database=None, project=None, apply=False, *, installation=None):
    config, state = Path(os.path.abspath(config)), Path(os.path.abspath(state))
    if (host not in HOSTS or action not in {"attach", "probe", "detach"}
            or not config.parent.is_dir() or not state.is_dir() or state.resolve() != state
            or state == config.parent):
        raise ValueError("select a config file and a separate existing private state directory")
    if os.name != "nt" and state.stat().st_mode & 0o077:
        raise ValueError("private state must be accessible only to its owner")
    expected = {"codex": ".toml", "pi": ".ts", "hermes": ".yaml", "moa": ".yaml"}.get(host, ".json")
    if config.suffix.lower() != expected:
        raise ValueError("unexpected host file type")
    backup = state / (sha(str(config).encode()) + ".json")
    current, saved = regular(config), regular(backup)
    if current and len(current) > 2000000:
        raise ValueError("host file too large for managed rollback")
    result = dict(host=host, action=action, changed=False, host_verified=False)
    if saved is not None:
        previous = json.loads(saved)
        if previous["host"] != host or current is None or sha(current) != previous["attached"]:
            raise ValueError("host settings changed, review before detaching")
        old = base64.b64decode(previous["backup"], validate=True) if previous["existed"] else None
        if sha(old or b"") != previous["original"]:
            raise ValueError("damaged rollback copy")
        if action == "detach":
            if apply:
                write(config, old, current)
                backup.unlink()
            return dict(result, changed=apply, state="restored" if apply else "preview")
    elif action != "attach":
        raise ValueError("no managed attachment")
    if not database or not project or not re.fullmatch(r"[\w .-]{1,128}", project):
        raise ValueError("provide the approved database and project")
    if Path(database).is_symlink() or Path(database).resolve() in (config, backup):
        raise ValueError("expected a separate project index")
    sys.path[:0] = [p for p in (str(ROOT), str(ROOT / "modules/orchestration-core")) if p not in sys.path]
    from starlotus_core.stdio import ProjectTools
    server = ProjectTools(database, project)
    if installation is not None:
        # The installer checked these files against the trusted distribution.
        script = str(installation / "modules/adapters/native_server.py")
        server.command = tuple(script if part == str(ROOT / "modules/adapters/native_server.py")
                               else part for part in server.command)
        if script not in server.command:
            raise ValueError("unexpected native command")
    if saved is not None:
        if render(host, old, server.command) != current:
            raise ValueError("binding changed, detach before replacing it")
    else:
        attached = render(host, current, server.command)
    if action == "attach" and not apply:
        return dict(result, state="preview", command=list(server.command))
    names = server.discover()
    if saved is None:
        receipt = dict(host=host, attached=sha(attached), original=sha(current or b""),
                       existed=current is not None, backup=base64.b64encode(current or b"").decode())
        write(backup, json.dumps(receipt).encode(), None)
        try:
            write(config, attached, current)
        except Exception:
            if regular(config) == current:
                backup.unlink()
            raise
        result["changed"] = True
    return dict(result, state="configured", tools=names, server_probe="passed")


def arguments(parser):
    parser.add_argument("action", choices=["attach", "probe", "detach"])
    parser.add_argument("--harness", required=True, choices=HOSTS)
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--state", required=True, type=Path)
    parser.add_argument("--database", type=Path)
    parser.add_argument("--project")


def execute(args):
    if args.apply and not args.yes:
        raise ValueError("review the preview and add --yes")
    result = register(args.action, args.harness, args.config, args.state, args.database, args.project,
                      apply=args.apply and args.yes)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    arguments(parser)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--yes", action="store_true")
    execute(parser.parse_args())
