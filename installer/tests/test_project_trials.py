"""No model calls. Verify every arm, replay patches and reject damaged receipts."""
import copy
from importlib import metadata
import json
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "modules/benchmarks"))
import projects
import project_cases as cases


@pytest.fixture(scope="module")
def sources():
    for name, (version, _) in cases.PACKAGES.items():
        try:
            installed = metadata.version(name)
        except metadata.PackageNotFoundError:
            installed = None
        if installed != version:
            pytest.skip(f"install {name}=={version} for exact package replay")
    return cases.validate_fixtures()


def test_every_pair_and_arm_has_identical_edit_scope(tmp_path):
    for package in cases.PACKAGES:
        index = projects.make_index(tmp_path, package)
        for case in cases.CASES:
            if case.package != package:
                continue
            assert case.first[0] != case.second[0]
            for style in ("slots", "questions"):
                contexts = [projects.prompt(case, a, index, style) for a in projects.ARMS]
                assert len({m[1]["content"].split("Project notes:")[0] for _, m, _ in contexts}) == 1
                assert len({json.dumps(schema) for _, _, schema in contexts}) == 1
                assert [len(ids) for ids, _, _ in contexts] == [0, 2, 2, 2, len(cases.NOTES[package])]
    order = list(projects.schedule())
    assert len(order) == len({(case.key, seed, arm) for case, seed, arm in order}) == 40


def test_replay(sources, monkeypatch):
    def offline(*args, **kwargs):
        raise AssertionError("unexpected network request")
    monkeypatch.setattr(projects, "local", offline)
    totals = projects.replay(projects.HERE / "project_runs.json")
    assert len(totals) == 4
    for group in totals.values():
        assert set(group) == set(projects.ARMS)
        assert all(row["attempts"] == 8 for row in group.values())


def test_literal_boundary(sources, tmp_path):
    case = cases.CASES[0]
    assert cases.answer(case, {"first": [], "second": "a"}) is None
    assert cases.answer(case, {"first": "x"*17, "second": "a"}) is None
    assert cases.answer(case, {"first": "x", "second": "a", "path": "other.py"}) is None
    assert cases.answer(cases.CASES[-1], {"first": 0, "second": "\n"}) is None
    # Quotes cannot terminate a literal. A wrong but well-typed proposal must fail the API tests.
    status, checks = projects.grade(case, sources[case.package], {"first": '");exit()#', "second": "a"})
    assert status == "failed" and len(checks) == 6


def test_refuse_tampering(sources, tmp_path):
    indexes = {name: projects.make_index(tmp_path, name) for name in cases.PACKAGES}
    original = json.loads((projects.HERE / "project_runs.json").read_bytes())[0]
    for change in ({"selected": [999]}, {"arm": "auto"}, {"input_tokens": -1},
                   {"prompt": "made up"}, {"checks": [True]}, {"seed": 50}):
        data = copy.deepcopy(original)
        data["rows"][0].update(change)
        with pytest.raises(ValueError):
            projects.verify(data, indexes, sources)
    with pytest.raises(ValueError):
        projects.verify(dict(original, rows=[]), indexes, sources)
