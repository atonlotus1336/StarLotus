"""Offline lesson selection, final display boundary and independent pack checks."""
import importlib.util
import os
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

@pytest.mark.parametrize(
    "language,topic,deck_count,card_count",
    [
        ("japanese", "Japanese", 38, 3055),
        ("esperanto", "Esperanto", 10, 1000),
        ("portuguese", "Brazilian Portuguese", 10, 1000),
    ],
)
def test_downloadable_decks(language, topic, deck_count, card_count):
    relative = f"modules/learning-hooks/decks/{language}.zip"
    data = parts.catalog()
    files = parts.assemble(ROOT, data, parts.select(data, [PACK]))
    assert relative not in files and relative not in data["sha256"]
    assert not (ROOT / relative).exists()
    folder = os.environ.get("STARLOTUS_DECK_DIR")
    if not folder:
        pytest.skip("set STARLOTUS_DECK_DIR to check the optional language archives")
    with zipfile.ZipFile(Path(folder) / f"{language}.zip") as archive:
        paths = [f"{language}/{i:02d}.json" for i in range(1, deck_count + 1)]
        expected_members = set(paths) | {f"{language}/README.md"}
        if language == "japanese":
            expected_members |= {"japanese/ATTRIBUTION.md", "japanese/sources.jsonl"}
        assert len(archive.namelist()) == len(expected_members)
        assert set(archive.namelist()) == expected_members
        assert archive.testzip() is None
        all_cards = []
        for path in paths:
            raw = archive.read(path)
            deck = api.parse(raw)
            assert deck["every"] == 3
            assert all(card["topic"] == topic for card in deck["cards"])
            all_cards.extend(deck["cards"])
            assert topic in api.extend(TEXT, config=raw, **FINAL)
            assert api.extend(TEXT, config=raw, **dict(FINAL, turn=2)) is TEXT
            payload = b'{"a":1}\r\n'
            assert api.extend(payload, config=raw, **dict(FINAL, kind="json")) == payload
        assert len(all_cards) == len({card["term"] for card in all_cards}) == card_count
        if language == "japanese":
            attribution = archive.read("japanese/ATTRIBUTION.md")
            assert b"CC BY-SA 4.0" in attribution and b"CC BY 2.0 France" in attribution
            sources = [json.loads(line) for line in archive.read("japanese/sources.jsonl").splitlines()]
            assert len(sources) == card_count
            assert sum("japanese_source" in source for source in sources) == 3009
            for source, card in zip(sources, all_cards):
                assert source["jmdict_entry"].isdigit()
                labels = {label for label, _ in card["details"]}
                if "example_status" in source:
                    assert labels == {"Meaning", "Reading"}
                    continue
                assert {"Japanese", "Translation"} <= labels
                for lang in ("japanese", "english"):
                    assert source[f"{lang}_credit"].strip()
                    assert source[f"{lang}_source"].startswith("https://tatoeba.org/en/sentences/show/")
