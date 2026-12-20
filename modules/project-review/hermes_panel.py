"""Stage a read-only Hermes dashboard plugin for one selected local queue."""
import argparse
import hashlib
import json
from pathlib import Path

NAME = "starlotus-review"
API = '''"""Read-only dashboard. No request may select a directory or approve a write."""
from pathlib import Path
import json
import re
import stat

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse
from hermes_cli.web_server import _require_token
from hermes_constants import get_hermes_home

router = APIRouter()
SCOPE = "__SCOPE__"


@router.get("/queue")
def queue(request: Request):
    _require_token(request)
    if (get_hermes_home().resolve() != (Path.home() / ".hermes").resolve()
            or request.query_params.get("profile", "default") != "default"):
        raise HTTPException(403, "Use the default profile")
    state = Path.home() / ".starlotus" / "reviews"
    folder = state / "queue" / SCOPE
    if folder.resolve() != folder.absolute():
        raise HTTPException(403, "Queue path changed")
    items = []
    for path in sorted(folder.glob("*.json")):
        key = path.stem
        if not re.fullmatch("[a-f0-9]{64}", key):
            continue
        if (state / key).exists() or path.with_suffix(".dismissed").exists():
            continue
        info = path.lstat()
        if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > 262144
                or getattr(info, "st_file_attributes", 0) & 1024):
            raise HTTPException(409, "Inspect the local queue")
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        items.append(dict(id=key, file=data["file"], before=data["before"][:1600],
                          after=data["after"][:1600]))
        if len(items) == 25:
            break
    return JSONResponse({"items": items}, headers={"Cache-Control": "no-store"})
'''


def stage(root, parent):
    root = root.resolve(strict=True)
    if not root.is_dir() or parent.resolve().is_relative_to(root):
        raise ValueError("Select an existing project and a separate staging folder")
    plugin = parent / NAME
    plugin.mkdir(mode=0o700, parents=True, exist_ok=False)
    web = plugin / "dashboard"
    dist = web / "dist"
    dist.mkdir(parents=True)
    meta = dict(name=NAME, version="1.0.0", description="View local proposals in Hermes")
    (plugin / "plugin.yaml").write_text(json.dumps(dict(meta, requires_env=[])), encoding="utf-8")
    (plugin / "__init__.py").write_text("def register(ctx):\n    pass\n", encoding="utf-8")
    manifest = dict(meta, label="StarLotus Review", icon="ClipboardCheck",
                    tab=dict(path="/" + NAME, position="end"), api="plugin_api.py", entry="dist/index.js")
    (web / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    (dist / "index.js").write_bytes(Path(__file__).with_name("panel.js").read_bytes())
    code = API.replace("__SCOPE__", hashlib.sha256(str(root).encode()).hexdigest())
    (web / "plugin_api.py").write_text(code, encoding="utf-8")
    return plugin


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("staging", type=Path)
    args = parser.parse_args()
    print(stage(args.project, args.staging))
