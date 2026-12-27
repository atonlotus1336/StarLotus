"""Evaluate trusted upstream Python sources in an isolated disposable checkout."""

import argparse
import json
import pickle
import sys
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("src", type=Path, help="trusted parent of the Python package")
parser.add_argument("project", choices=("packaging", "click"))
args = parser.parse_args()
if not (args.src / args.project / "__init__.py").is_file():
    parser.error("expected a source tree containing the selected package")
sys.path.insert(0, str(args.src.resolve()))
checks = {}


def check(k, f):
    try:
        checks[k] = bool(f())
    except Exception:
        checks[k] = False


if args.project == "packaging":
    from packaging.dependency_groups import CyclicDependencyGroup as Cycle
    from packaging.metadata import InvalidMetadata as Bad

    def ok(obj, proto):
        other = pickle.loads(pickle.dumps(obj, protocol=proto))
        return (
            type(other) is type(obj)
            and vars(other) == vars(obj)
            and str(other) == str(obj)
            and other.args == obj.args
        )

    for n, obj in enumerate(
        [
            Cycle("a", "b", "c"),
            Cycle("root", "web", "web"),
            Bad("name", "bad value"),
            Bad("version", "broken"),
        ]
    ):
        check("target" + str(n), lambda: all(ok(obj, p) for p in [2, 4, 5]))
    check("metadata-fields", lambda: Bad("url", "bad").field == "url")
    check("metadata-text", lambda: str(Bad("x", "bad")) == "bad")
    check(
        "cycle-fields",
        lambda: (
            vars(Cycle("root", "web", "dev"))
            == dict(requested_group="root", group="web", include_group="dev")
        ),
    )
    check(
        "cycle-message", lambda: "web includes itself" in str(Cycle("x", "web", "web"))
    )
    check("parent", lambda: isinstance(Cycle("r", "a", "b"), ValueError))
else:
    import click

    raw = "\n    top\n        item\n    last"
    clean = "top\n    item\nlast"
    for attr in ["help", "short_help", "epilog"]:
        check(
            "target-" + attr,
            lambda: getattr(click.Command("run", **{attr: raw}), attr) == clean,
        )
    check("target-opt", lambda: click.Option(["--foo"], help=raw).help == clean)
    observed = []

    class C(click.Command):
        def __init__(self, *a, **kw):
            observed.append(kw.get("help"))
            super().__init__(*a, **kw)

    class O(click.Option):
        def __init__(self, *a, **kw):
            observed.append(kw.get("help"))
            super().__init__(*a, **kw)

    @click.command(cls=C, help=raw)
    @click.option("--foo", cls=O, help=raw)
    def fn(foo):
        pass

    check("target-command-raw", lambda: observed[1] == raw)
    check("target-option-raw", lambda: observed[0] == raw)
    check("decorator", lambda: fn.help == clean and fn.params[0].help == clean)
    check("empty", lambda: click.Option(["--foo"], help="").help == "")
    check("none", lambda: click.Command("cmd").help is None)
    check("formfeed", lambda: click.Command("cmd", help="abc\fxyz").help == "abc")

    def doc():
        "sample"

    check("doc", lambda: click.command()(doc).help == "sample")
print(json.dumps(checks, sort_keys=True))
