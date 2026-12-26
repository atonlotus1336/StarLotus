"""Small validator SDK. Only the embedding application may register code."""
import ast
import json
import math
import re


def expect(condition, reason):
    if not condition:
        raise ValueError(reason)


class Registry:
    def __init__(self):
        self._checks = {}

    def register(self, name, check):
        expect(isinstance(name, str) and re.fullmatch(r"[a-z][a-z0-9_-]{0,39}", name)
               and name not in self._checks and callable(check), "Invalid or duplicate validator")
        self._checks[name] = check

    def validate(self, data, rules):
        expect(type(rules) is dict and 1 <= len(rules) <= 16, "Supply named checks")
        for name, options in rules.items():
            expect(name in self._checks and type(options) is dict, "Unknown or malformed check")
            expect(self._checks[name](data, options) is True, "Check failed " + name)


def syntax(data, options):
    expect(not options and len(data) <= 32768, "Check Python size and options")
    try:
        compile(data.decode("utf-8-sig"), "<proposal>", "exec", dont_inherit=True)
    except (ValueError, SyntaxError, RecursionError, OverflowError) as exc:
        raise ValueError("Invalid Python draft") from exc
    return True


def unique(pairs):
    expect(len(dict(pairs)) == len(pairs), "Duplicate JSON field")
    return dict(pairs)


def fields(data, options):
    obj = json.loads(data.decode("utf-8-sig"), object_pairs_hook=unique)
    expect(type(obj) is dict and options, "Supply required JSON fields")
    for key, spec in options.items():
        expect(key in obj, "Missing JSON field")
        value = obj[key]
        if type(spec) is list:
            expect(len(spec) == 2 and all(type(n) in (int, float) and math.isfinite(n)
                   for n in [*spec, value]) and spec[0] <= value <= spec[1],
                   "Numeric field outside limits")
        else:
            expect(type(value) is type(spec) and value == spec, "Unexpected field value")
    return True


def functions(data, options):
    """Check simple top-level public signatures without importing the proposed code."""
    syntax(data, {})
    expect(1 <= len(options) <= 64, "Supply one to 64 public functions")
    body = ast.parse(data.decode("utf-8-sig")).body
    for name, params in options.items():
        expect(name.isidentifier() and type(params) is list and
               all(type(p) is str and p.isidentifier() for p in params), "Invalid signature policy")
        matches = [node for node in body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                   and node.name == name]
        expect(len(matches) == 1 and isinstance(matches[0], ast.FunctionDef), "Missing or duplicate function")
        node = matches[0]
        args = node.args
        expect(not (node.decorator_list or args.posonlyargs or args.kwonlyargs or args.defaults
                    or args.vararg or args.kwarg) and [a.arg for a in args.args] == params,
               "Function parameters changed")
    return True


def labels(data, options):
    expect(not options, "Labels take no options")
    text = data.decode("utf-8-sig")
    defined = re.findall(r"(?m)^\s*label[ \t]+(\w+)[ \t]*:", text)
    uses = re.findall(r"(?m)^\s*(?:jump|call)[ \t]+(\w+)", text)
    expect(defined and len(set(defined)) == len(defined) and set(uses) <= set(defined),
           "Missing or repeated local label")
    return True


DEFAULT = Registry()
DEFAULT.register("python", syntax)
DEFAULT.register("functions", functions)
DEFAULT.register("fields", fields)
DEFAULT.register("labels", labels)
