"""Distinguish missing maintainer inputs from broken or mismatched copies."""
import os

import pytest


def require_input(path, *, workspace=False):
    if path.exists():
        return
    message = f"Requires maintainer input {path.name}"
    if os.getenv("STARLOTUS_REQUIRE_MAINTAINER_TESTS") == "1" or (
        workspace and "STARLOTUS_SOURCE_WORKSPACE" in os.environ
    ):
        pytest.fail(message)
    pytest.skip(message)
