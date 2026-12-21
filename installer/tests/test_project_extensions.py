"""Use a private temporary home, a selected project and an unselected sibling."""
from io import BytesIO
import json
import os
from pathlib import Path
import subprocess
import sys
import zipfile

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from installer import integrate as app, parts

KEY = "project-extensions"
SCRIPT = Path("modules") / KEY / "extensions.py"


def call(*args, root=ROOT, code=0):
    result = subprocess.run([sys.executable, "-IB", str(root / SCRIPT), *args],
                            capture_output=True, text=True, timeout=15)
    assert result.returncode == code, (result.stdout, result.stderr)
    return json.loads(result.stdout)


@pytest.fixture
def pair(tmp_path, monkeypatch):
    home, a, b = (tmp_path / n for n in ("account", "album A", "album B"))
    home.mkdir()
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: home))
    monkeypatch.setattr(app.shutil, "which", lambda name: None)
    for name in ("HOME", "USERPROFILE"):
        monkeypatch.setenv(name, str(home))
    monkeypatch.setenv("STARLOTUS_PACK_SETTINGS", str(home / "prefs.json"))
    for p in (a, b):
        (p / "art").mkdir(parents=True)
        for name in ("page-01.png", "page-03.jpg", "p3.webp", "cover.png"):
            (p / "art" / name).write_bytes(b"placeholder")
        (p / "config.json").write_text("{}")
    change(a)
    return a, b


def change(project, *args):
    assert app.main(["--project", str(project), "--part", KEY, *args, "--apply", "--yes"]) == 0


def snapshot(folder):
    return {p.relative_to(folder): p.read_bytes() for p in folder.rglob("*") if p.is_file()}


def test_one_project_only(pair):
    a, b = pair
    before = snapshot(a), snapshot(b)
    assert set(before[1]) == {Path("config.json")} | {Path("art") / n for n in
        ("page-01.png", "page-03.jpg", "p3.webp", "cover.png")}
    assert call("--project", a, "--pages", "art", code=1) == {
        "status": "findings", "checked": 3, "ignored": 1,
        "issues": [{"code": "missing_pages", "count": 1, "pages": [2]},
                   {"code": "duplicate_pages", "count": 1, "pages": [3]}]}
    assert call("--project", b, "--pages", "art", code=2)["status"] == "blocked"
    assert (snapshot(a), snapshot(b)) == before
    for name in set(before[0]) - set(before[1]):
        (b / name).parent.mkdir(parents=True, exist_ok=True)
        (b / name).write_bytes(before[0][name])
    assert call("--project", b, "--json", "config.json", code=2)["status"] == "blocked"
    (a / "art" / "p3.webp").rename(a / "art" / "002.webp")
    assert call("--project", a, "--pages", "art")["checked"] == 3


def test_modes_and_removal(pair):
    a, _ = pair
    for mode in ("off", "watch"):
        change(a, "--mode", mode)
        assert call("--project", a, "--pages", "absent", code=2) == {"status": mode, "checked": 0}
    change(a, "--mode", "on")
    assert call("--project", a, "--json", "config.json")["status"] == "clear"
    prefs = Path(os.environ["STARLOTUS_PACK_SETTINGS"])
    prefs.write_text(json.dumps({"version": 1, "modes": {"all": {KEY: "off"}}}))
    assert call("--project", a, "--pages", "art", code=2)["status"] == "off"
    prefs.unlink()
    change(a, "--remove")
    assert call("--project", a, "--json", "config.json", code=2)["status"] == "blocked"


def test_selected_renpy(pair):
    a, _ = pair
    (a / "main.rpy").write_text("label start:\n    call .shop\n    call screen inventory\n"
                                "    jump expression var\n    jump ending\nlabel .shop:\n"
                                "    python:\n        raise Exception()\n        jump ignored\n")
    (a / "end.rpy").write_text("label ending:\n    return\n")
    args = ["--project", a, "--renpy", "main.rpy"]
    result = call(*args, code=1)
    assert result["issues"] == [{"code": "target_not_in_selection", "input": 1, "line": 5}]
    assert result["skipped"] == 3
    assert call(*args, "end.rpy")["labels"] == 3
    (a / "end.rpy").write_text("label start:\n    pass\n")
    assert "duplicate_label" in str(call(*args, "end.rpy", code=1))


def test_json_and_privacy(pair):
    a, _ = pair
    for value, code in [('{"private":{"x":1,"x":0}}', "duplicate_key"),
                        ('{"private":NaN}', "invalid_number"), ('{"private":', "invalid_json")]:
        (a / "data.json").write_text(value)
        result = call("--project", a, "--json", "config.json", "data.json", code=1)
        assert "private" not in str(result)
        assert result["issues"][0]["code"] == code and result["issues"][0]["input"] == 2


def test_invalid_inputs(pair):
    a, b = pair
    (a / "huge.json").write_bytes(b" " * (2 * 1024 * 1024 + 1))
    (a / ".secret.json").write_text("{}")
    for value in (b / "config.json", "../album B/config.json", "..\\album B\\config.json",
                  "C:config.json", ".secret.json", "huge.json", "art/p3.webp", "config.json:stream"):
        assert call("--project", a, "--json", value, code=2)["status"] == "blocked"
    assert call("--project", a, "--json", *(["config.json"] * 33), code=2)["status"] == "blocked"


def test_linked_inputs(pair):
    a, b = pair
    os.link(b / "config.json", a / "link.json")
    assert call("--project", a, "--json", "link.json", code=2)["status"] == "blocked"
    os.link(b / "art" / "page-01.png", a / "art" / "page-02.png")
    assert call("--project", a, "--pages", "art", code=2)["status"] == "blocked"
    if os.name != "nt":
        (a / "shortcut").symlink_to(b, target_is_directory=True)
        assert call("--project", a, "--pages", "shortcut/art", code=2)["status"] == "blocked"


def test_export_and_mismatched_copy(pair, tmp_path):
    a, _ = pair
    cat = parts.catalog()
    files = parts.assemble(ROOT, cat, parts.select(cat, [KEY]))
    root = tmp_path / "unpacked"
    with zipfile.ZipFile(BytesIO(parts.archive(files))) as z:
        z.extractall(root)
    root = root / "starlotus-parts"
    assert call("--self-test", root=root)["self_test"] == "PASS"
    assert set(call("--demo", root=root)) == {"pages", "renpy", "json"}
    assert call("--project", a, "--json", "config.json", root=root)["checked"] == 1
    (root / SCRIPT.parent / "checks.py").write_text("raise Exception()")
    assert call("--project", a, "--json", "config.json", root=root, code=2)["status"] == "blocked"
