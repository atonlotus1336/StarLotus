"""Offline API repair benchmark. No dynamic imports from search results or generated code."""
import base64
import binascii
import bisect
import calendar
import collections
import datetime
import decimal
import difflib
import functools
import hashlib
import html
import inspect
import itertools
import json
import math
import operator
from pathlib import Path, PurePath
import platform
import posixpath
import re
import shutil
import statistics
import string
import sys
import tempfile
import textwrap
import unicodedata
import urllib.parse
import zlib

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "modules/marm"), str(ROOT / "system/memoryweaver/store")]
from index import Index, build
from marm import STOP
from embeddings import lsa_batch_scores

SOURCES = (str, bytes, list, dict, set, int, float, PurePath, datetime.date, datetime.datetime,
           decimal.Decimal, collections.Counter, base64, binascii, bisect, calendar, difflib,
           functools, html, itertools, json, math, operator, posixpath, re, shutil, statistics,
           string, textwrap, unicodedata, urllib.parse, zlib)
# Task, whitelisted replacement, public example, two held-out checks.
# All functions are pure on these bounded values. Never execute arbitrary corpus entries.
CASES = [
    ("escape special characters for safe HTML display", html.escape,
     ("<", "&lt;"), ("A&B", "A&amp;B"), ('"', "&quot;")),
    ("decode character references in HTML text", html.unescape,
     ("&lt;", "<"), ("&#65;", "A"), ("&amp;", "&")),
    ("replace spaces in a URL path with percent escapes", urllib.parse.quote,
     ("a b", "a%20b"), ("é", "%C3%A9"), ("a/b?", "a/b%3F")),
    ("decode percent encoded sequences in a URL", urllib.parse.unquote,
     ("%20", " "), ("%2B", "+"), ("a+b", "a+b")),
    ("convert spaces to plus signs in a query string", urllib.parse.quote_plus,
     ("a b", "a+b"), ("a/b", "a%2Fb"), ("+", "%2B")),
    ("decode form values including plus signs and percent escapes", urllib.parse.unquote_plus,
     ("a+b", "a b"), ("%2B", "+"), ("x%20y", "x y")),
    ("remove common leading whitespace from indented lines", textwrap.dedent,
     ("  x", "x"), ("  a\n   b", "a\n b"), ("a\n  b", "a\n  b")),
    ("encode binary data with standard base64", base64.b64encode,
     (b"abc", b"YWJj"), (b"\xfb\xff", b"+/8="), (b"hi", b"aGk=")),
    ("decode a base64 encoded byte string", base64.b64decode,
     (b"YQ==", b"a"), (b"YWJj", b"abc"), (b"+/8=", b"\xfb\xff")),
    ("convert bytes to a hexadecimal representation", binascii.hexlify,
     (b"hi", b"6869"), (b"\xff", b"ff"), (b"", b"")),
    ("convert hexadecimal digits back to binary data", binascii.unhexlify,
     (b"6162", b"ab"), (b"FF", b"\xff"), (b"00", b"\x00")),
    ("return the final component of a file path", posixpath.basename,
     ("/x/y", "y"), ("abc", "abc"), ("/x/", "")),
    ("find the directory component of a pathname", posixpath.dirname,
     ("/x/y", "/x"), ("abc", ""), ("/x/", "/x")),
    ("normalize redundant separators and parent references in a pathname", posixpath.normpath,
     ("a/../b", "b"), ("x//y", "x/y"), ("./x", "x")),
    ("split a filename into root and extension", posixpath.splitext,
     ("x.py", ("x", ".py")), (".x", (".x", "")), ("a.b.c", ("a.b", ".c"))),
    ("make a literal safe inside a regular expression", re.escape,
     ("a.b", "a\\.b"), ("a*", "a\\*"), ("[", "\\[")),
    ("normalize case for caseless matching of Unicode strings", str.casefold,
     ("A", "a"), ("Straße", "strasse"), ("Σ", "σ")),
    ("remove whitespace from both ends of a string", str.strip,
     (" a ", "a"), ("\nx", "x"), ("a b\t", "a b")),
    ("split text at line boundaries without retaining newlines", str.splitlines,
     ("a\nb", ["a", "b"]), ("x\r\n", ["x"]), ("", [])),
    ("convert lowercase characters to uppercase and vice versa", str.swapcase,
     ("Ab", "aB"), ("B2", "b2"), ("xyz", "XYZ")),
    ("round down to the largest integer less than or equal to a value", math.floor,
     (1.7, 1), (-1.3, -2), (2.0, 2)),
    ("round up to the smallest integer greater than or equal to a value", math.ceil,
     (1.1, 2), (-1.3, -1), (2.0, 2)),
    ("convert an angle from radians to degrees", math.degrees,
     (math.pi, 180.0), (0.0, 0.0), (math.pi / 2, 90.0)),
    ("return the integer square root of a nonnegative number", math.isqrt,
     (5, 2), (16, 4), (0, 0)),
    ("calculate the arithmetic average of a sample", statistics.mean,
     ([1, 3], 2), ([1, 2, 9], 4), ([1, 2], 1.5)),
    ("find the middle value of sorted numeric data", statistics.median,
     ([1, 3, 9], 3), ([9, 2, 1], 2), ([2, 3], 2.5)),
    ("return the most frequent item in a sequence", statistics.mode,
     ([1, 1, 2], 1), ([3, 2, 3], 3), ([7], 7)),
    ("compute the product of all elements in an iterable", math.prod,
     ([2, 3], 6), ([], 1), ([0, 4], 0)),
    ("compute an unsigned CRC checksum for bytes", zlib.crc32,
     (b"123456789", 3421780262), (b"", 0), (b"abc", 891568578)),
    ("check whether a calendar year is a leap year", calendar.isleap,
     (2024, True), (1900, False), (2000, True)),
]


def corpus():
    docs, allowed = {}, {}
    for source in SOURCES:
        prefix = source.__name__
        for name, obj in inspect.getmembers(source, callable):
            if inspect.isclass(obj) or name.startswith("_"):
                continue
            if inspect.ismodule(source) and name not in getattr(source, "__all__", vars(source)):
                continue
            doc = inspect.getdoc(obj)
            if not doc:
                continue
            key = prefix + "." + name
            docs[key] = doc
            if any(obj is case[1] for case in CASES):
                allowed[key] = obj
    return dict(sorted(docs.items())), allowed


def passes(func, tests):
    for arg, expected in tests:
        try:
            got = func(arg)
        except (ArithmeticError, TypeError, ValueError, AttributeError):
            return False
        if type(got) is not type(expected) or got != expected:
            return False
    return True


def repair(names, allowed, example, checks):
    # Pick the first supported suggestion passing the example, then stop.
    chosen = next((k for k in names if k in allowed and passes(allowed[k], [example])), None)
    return {"top": names, "selected": chosen,
            "solved": chosen is not None and passes(allowed[chosen], checks)}


def study():
    docs, allowed = corpus()
    names = list(docs)
    texts = [k + " " + docs[k] for k in names]
    queries = [case[0] for case in CASES]
    latent = lsa_batch_scores(queries, texts)
    words = [set(re.findall(r"[^\W_]+", t.casefold())) for t in texts]
    def top(scores):
        return [key for score, key in sorted(zip(scores, names), key=lambda x: (-x[0], x[1])) if score > 0][:3]
    rows = []
    with tempfile.TemporaryDirectory() as directory:
        data = Path(directory) / "api.jsonl"
        data.write_text("".join(json.dumps(dict(id=k, kind="document", state="active",
                        project="API", source=k, text=v)) + "\n" for k, v in docs.items()), encoding="utf8")
        db = data.with_suffix(".db")
        build(db, "API", [data])
        index = Index(db, "API")
        for (query, target, example, *checks), scores in zip(CASES, latent, strict=True):
            if target not in allowed.values() or not passes(target, [example, *checks]):
                raise ValueError("unsupported API fixture: " + query)
            tokens = set(query.casefold().split())
            arms = dict(keyword=top([len(tokens & w) for w in words]),
                        filtered=top([len((tokens - STOP) & w) for w in words]),
                        bm25=[h["id"] for h in index.search(query, 3)], lsa=top(scores))
            row = {"task": query}
            for arm, hits in arms.items():
                row[arm] = repair(hits, allowed, example, checks)
                row[arm]["hit"] = any(allowed.get(k) is target for k in hits)
            rows.append(row)
    totals = {arm: {metric: sum(r[arm][metric] for r in rows) for metric in ("hit", "solved")}
              for arm in ("keyword", "filtered", "bm25", "lsa")}
    for arm in ("filtered", "bm25", "lsa"):
        totals[arm]["wins"] = sum(r[arm]["solved"] and not r["keyword"]["solved"] for r in rows)
        totals[arm]["losses"] = sum(r["keyword"]["solved"] and not r[arm]["solved"] for r in rows)
    import numpy
    return dict(python=platform.python_version(), numpy=numpy.__version__, records=len(names),
                corpus_sha256=hashlib.sha256(json.dumps(docs).encode()).hexdigest(),
                tasks=len(rows), totals=totals, rows=rows)


if __name__ == "__main__":
    print(json.dumps(study(), indent=2))
