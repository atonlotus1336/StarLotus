"""Bounded, atomic proposals against the cited source. Never import model code."""
import ast
import json
import re

from holdout_select import fingerprint
from repair_assist import candidate_for
from repair_trial import unique
from repository_evidence import shown


def schema(paths):
    fields = dict(path=dict(type="string", enum=sorted(paths)), start=dict(type="integer"),
                  end=dict(type="integer"), replacement=dict(type="string"))
    item = dict(type="object", properties=fields, required=list(fields), additionalProperties=False)
    return dict(type="object", required=["edits"], additionalProperties=False,
                properties=dict(edits=dict(type="array", minItems=1, maxItems=2, items=item)))


def proposal(files, source_hash, trace, content):
    if fingerprint(files) != source_hash:
        raise ValueError("snapshot drift")
    allowed = shown(files, trace)
    reasons = []
    try:
        if not isinstance(content, str) or len(content) > 32000:
            raise ValueError
        fence = re.fullmatch(r"\s*\x60{3}(?:json)?\s*(.*?)\s*\x60{3}\s*", content, re.I | re.S)
        obj = json.loads(fence[1] if fence else content, object_pairs_hook=unique)
        if not isinstance(obj, dict) or set(obj) != {"edits"} or not isinstance(obj["edits"], list):
            raise ValueError
        status, candidate = candidate_for(files, allowed, json.dumps(obj["edits"]), reasons)
        if candidate is not None:
            for edit in obj["edits"]:
                path = edit["path"]
                def signatures(data):
                    return [(n.name, ast.dump(n.args)) for n in ast.walk(ast.parse(data))
                            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
                if signatures(files[path]) != signatures(candidate[path]):
                    return "restricted", None, "Preserve function signatures."
            return status, candidate, ""
        return status, None, " ".join(reasons) or "Use distinct paths, shown lines and existing calls."
    except (TypeError, ValueError, SyntaxError, RecursionError, OverflowError):
        return "invalid", None, "Return only an edits array inside one JSON object."


def check(files, row, evidence, reply, visible_test):
    status, patch, hint = proposal(files, row["source_hash"], evidence["trace"], reply)
    if patch is not None:
        controls = visible_test(patch)
        if not controls or controls != row["controls"]:
            status = "veto" if controls else "unscored"
            return status, None, "Parent checks changed or failed. Preserve existing behavior."
    return status, patch, hint
