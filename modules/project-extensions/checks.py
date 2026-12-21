"""Small read-only checks over already selected names and text. No project imports."""
from collections import Counter
import json
import re


def report(issues, **summary):
    return dict(status="findings" if issues else "clear", issues=issues, **summary)


def pages(names):
    """One numbered export set per folder. Never open the image data."""
    numbers = Counter()
    ignored = 0
    for name in names:
        match = re.fullmatch(r"(?:page[ _-]?|p)?([0-9]{1,4})\.(?:png|jpg|jpeg|webp)",
                             name, re.I | re.ASCII)
        if not match or not int(match[1]):
            ignored += 1
            continue
        numbers[int(match[1])] += 1
    if not numbers:
        return report([dict(code="no_numbered_pages")], checked=0, ignored=ignored)
    missing = [i for i in range(1, max(numbers)) if i not in numbers]
    duplicates = sorted(i for i, count in numbers.items() if count > 1)
    issues = []
    for code, values in (("missing_pages", missing), ("duplicate_pages", duplicates)):
        if values:
            issues.append(dict(code=code, count=len(values), pages=values[:50]))
    return report(issues, checked=sum(numbers.values()), ignored=ignored)


IDENT = r"[a-zA-Z_][a-zA-Z_0-9]*"
LABEL = re.compile(rf"label\s+(\.?{IDENT})(?:\s*\([^)]*\))?\s*:\s*(?:#.*)?$")
DIRECT = re.compile(rf"(?:jump|call)\s+((?:{IDENT})?\.{IDENT}|{IDENT})(?=\s|\(|$)")
PYTHON = re.compile(r"(?:(?:init(?:\s+-?\d+)?|early)\s+)?python\b.*:\s*(?:#.*)?$")


def renpy(scripts):
    """Check a deliberately limited subset of label, jump and call statements."""
    declared, references, issues = {}, [], []
    skipped = 0
    for index, source in enumerate(scripts, 1):
        parent = ""
        block = None
        for line, raw in enumerate(source.expandtabs(8).splitlines(), 1):
            value = raw.lstrip()
            indent = len(raw) - len(value)
            if not value or value.startswith("#"):
                continue
            if block is not None:
                if indent > block:
                    continue
                block = None
            if PYTHON.fullmatch(value):
                block = indent
                skipped += 1
                continue
            location = dict(input=index, line=line)
            match = LABEL.fullmatch(value)
            if match:
                label = match[1]
                if label.startswith("."):
                    if not parent:
                        skipped += 1
                        continue
                    label = parent + label
                else:
                    parent = label
                if label in declared:
                    issues.append(dict(code="duplicate_label", first=declared[label], **location))
                else:
                    declared[label] = location
                continue
            if not re.match(r"(jump|call|label)\b", value):
                continue
            match = DIRECT.match(value)
            if not match or match[1] in {"expression", "screen"}:
                skipped += 1
                continue
            label = match[1]
            if label.startswith("."):
                if not parent:
                    skipped += 1
                    continue
                label = parent + label
            references.append((label, location))
    for label, location in references:
        if label not in declared:
            issues.append(dict(code="target_not_in_selection", **location))
    if not declared:
        issues.append(dict(code="no_labels"))
    issues.sort(key=lambda x: (x.get("input", 0), x.get("line", 0)))
    return report(issues[:100], labels=len(declared), references=len(references),
                  skipped=skipped, total_issues=len(issues))


class InvalidJSON(ValueError):
    pass


def json_files(sources):
    def unique(pairs):
        obj = dict(pairs)
        if len(obj) != len(pairs):
            raise InvalidJSON("duplicate_key")
        return obj

    def invalid_constant(_):
        raise InvalidJSON("invalid_number")

    issues = []
    for index, source in enumerate(sources, 1):
        try:
            json.loads(source, object_pairs_hook=unique, parse_constant=invalid_constant)
        except json.JSONDecodeError as exc:
            issues.append(dict(code="invalid_json", input=index, line=exc.lineno, column=exc.colno))
        except InvalidJSON as exc:
            issues.append(dict(code=str(exc), input=index))
        except (RecursionError, ValueError):
            issues.append(dict(code="json_limit", input=index))
    return report(issues, checked=len(sources))
