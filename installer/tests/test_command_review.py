"""Pass literal examples to the analyzer only."""
from pathlib import Path
import runpy
import shlex

import pytest

gate = runpy.run_path(str(Path(__file__).resolve().parents[2] / "modules/guards/dry-run-gate.py"))
policy, _ = gate["load_policy"]()


@pytest.mark.parametrize("argv", [
    ["find", "/data", "-type", "f", "-delete"],
    ["python3", "-c", "import shutil; shutil.rmtree('/data/x')"],
    ["python3.12", "-c", "from shutil import rmtree; rmtree('data')"],
    ["shred", "-u", "/data/x"],
    ["mv", "/data/x", "/tmp/gone"],
])
def test_review_destructive_forms(argv):
    assert gate["analyze_argv"](argv, policy)[3] == "ask"
    assert gate["analyze_command"](shlex.join(argv), policy)[3] in {"ask", "deny"}


@pytest.mark.parametrize("argv", [
    ["find", ".", "-print"], ["python", "-c", "print('hello')"], ["mv", "--help"]
])
def test_ordinary_arguments(argv):
    assert gate["analyze_argv"](argv, policy) is None
