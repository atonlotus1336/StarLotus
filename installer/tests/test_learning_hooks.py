"""Offline lesson selection, final display boundary and independent pack checks."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import zipfile

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from installer import parts
from starlotus_adapter.packs import PackControls, save_settings

PACK = "learning-hooks"
SCRIPT = "modules/learning-hooks/lessons.py"
HERE = (ROOT / SCRIPT).parent
DECK = (HERE / "example.json").read_bytes()
CONCEPTS = (HERE / "concepts.json").read_bytes()
spec = importlib.util.spec_from_file_location("lessons", ROOT / SCRIPT)
api = importlib.util.module_from_spec(spec)
spec.loader.exec_module(api)
TEXT = "The draft is ready."
FINAL = dict(kind="prose", final=True, turn=1)


@pytest.fixture(autouse=True)
def temporary_preferences(tmp_path, monkeypatch):
    monkeypatch.setenv("STARLOTUS_PACK_SETTINGS", str(tmp_path / "prefs.json"))


def test_default_rotation_skip_and_duplicates():
    first = api.extend(TEXT, **FINAL)
    second = api.extend(TEXT, **dict(FINAL, turn=2))
    assert first.startswith(TEXT + "\n\n") and "本 (book)" in first
    assert "WORD BY WORD:" in first and "水 (water)" in second
    assert api.extend(TEXT, **dict(FINAL, turn=3)) == first
    assert api.extend(first, **FINAL) is first
    assert api.extend(TEXT, suppress=True, **FINAL) is TEXT
    assert api.extend(TEXT, **FINAL) == first
    existing = TEXT + "\nWord by word: existing hook"
    assert api.extend(existing, **FINAL) is existing


def test_custom_lesson_format_and_cadence():
    data = json.loads(DECK)
    data["cards"][0]["details"][4][0] = "word by word"
    output = api.extend(TEXT, config=json.dumps(data).encode(), **FINAL)
    assert "WORD BY WORD:" in output
    data["style"] = "compact"
    compact = api.extend(TEXT, config=json.dumps(data).encode(), **FINAL)
    assert "本 (book)" in compact and "Romaji" not in compact
    replies = [api.extend(TEXT, config=CONCEPTS, kind="prose", final=True, turn=i)
               for i in range(1, 6)]
    assert "Idempotence" in replies[0] and "Cache" in replies[2]
    assert replies[0] == replies[4] and replies[1] is replies[3] is TEXT


@pytest.mark.parametrize("change", [
    {"kind": None}, {"kind": "csv"}, {"kind": "json"}, {"kind": "code"},
    {"kind": "yaml"}, {"kind": "exact"}, {"kind": "tool"}, {"kind": "stream"},
    {"kind": "approval"}, {"final": False}, {"final": 1}, {"turn": None},
    {"turn": 0}, {"turn": True}, {"suppress": 0}, {"mode": "off"},
    {"mode": "watch"}, {"mode": "bad"},
])
def test_unchanged_without_explicit_contract(change):
    assert api.extend(TEXT, **dict(FINAL, **change)) is TEXT


@pytest.mark.parametrize("payload", [
    b'{"answer": 20}\r\n', b'\xef\xbb\xbf[1,2,3]\r\n', b'"answer"', b"true", b"42",
    b"null", b"<html>", b"---\nkey: value", b"```json\n{}\n```", b"\x00raw",
    b"\xff", "", " ", {}, [1], None, 1, {"private": "payload"},
])
def test_guards_even_when_mislabelled(payload):
    assert api.extend(payload, **FINAL, mode="on") is payload


@pytest.mark.parametrize("bad", [
    b"", b"\xff", b'{"version": 1, "version": 1}', b"{}",
    DECK.replace(b'"every": 1', b'"every": 0'),
    DECK.replace(b'"every": 1', b'"every": true'),
    DECK.replace(b'"full"', b'"other"'),
    DECK.replace(b'"Reading"', b'"bad\\nlabel"'),
    DECK.replace(b'"Reading"', b'"Meaning"'),
    DECK.replace(b'"topic"', b'"command"'),
    pytest.param(b" " * 65537, id="over-64-kib"),
])
def test_bad_deck_is_non_destructive(bad):
    with pytest.raises(ValueError):
        api.parse(bad)
    assert api.extend(TEXT, config=bad, **FINAL) is TEXT


def test_controls_and_removal():
    selected = [PACK]
    assert api.MARK in PackControls("codex").final_reply(selected, TEXT, **FINAL)
    assert PackControls("codex").final_reply([], TEXT, **FINAL) is TEXT
    save_settings({"all": {PACK: "on"}, "hermes": {PACK: "off"}})
    assert PackControls("hermes").final_reply(selected, TEXT, **FINAL) is TEXT
    controls = PackControls("codex")
    assert controls.final_reply(selected, TEXT, project_mode="watch", **FINAL) is TEXT
    assert controls.watching == [PACK]
    assert controls.final_reply(selected, TEXT, project_mode="off", **FINAL) is TEXT
    assert controls.final_reply(selected, TEXT, suppress=True, **FINAL) is TEXT
    assert controls.final_reply(selected, TEXT, **dict(FINAL, kind="exact")) is TEXT
    assert controls.final_reply(selected, TEXT) is TEXT
    assert "Computing" in controls.final_reply(selected, TEXT, config=CONCEPTS, **FINAL)
    assert not controls.guidance(selected, "teach me")


def test_export_and_byte_preservation(tmp_path):
    cat = parts.catalog()
    files = parts.assemble(ROOT, cat, parts.select(cat, [PACK]))
    archive = tmp_path / "pack.zip"
    archive.write_bytes(parts.archive(files))
    with zipfile.ZipFile(archive) as z:
        z.extractall(tmp_path)
    folder = tmp_path / "starlotus-parts"
    assert PACK + " [auto]" in (folder / "STARLOTUS.md").read_text(encoding="utf8")
    cmd = [sys.executable, "-I", "-B", str(folder / SCRIPT)]
    subprocess.run(cmd + ["--self-test"], check=True, cwd=folder)
    assert json.loads(subprocess.check_output(cmd + ["--demo"], cwd=folder)) == api.demo()
    base = cmd + ["--filter", "--final", "--turn", "1"]
    payload = b"\xef\xbb\xbfkey,value\r\nk,\xff\r\n"
    for flags in ([], ["--kind", "csv"], ["--kind", "prose", "--skip"]):
        assert subprocess.check_output(base + flags, input=payload, cwd=folder) == payload
    assert subprocess.check_output(base + ["--kind", "prose"], input=TEXT.encode(),
                                   cwd=folder) == api.extend(TEXT, **FINAL).encode()
    invalid = ["--config", "missing.json"]
    assert subprocess.check_output(base + ["--kind", "prose"] + invalid, input=b"Hello",
                                   cwd=folder) == b"Hello"
    assert subprocess.run(cmd + ["--check"] + invalid, cwd=folder).returncode == 2
