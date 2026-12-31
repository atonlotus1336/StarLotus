"""Free text must reach FTS5 as literal words, including in hybrid recall."""

import sqlite3
from contextlib import closing

import pytest

from memoryweaver.store.fts import FTS5Adapter


@pytest.fixture
def index(tmp_path):
    adapter = FTS5Adapter(tmp_path / "search.db")
    with closing(sqlite3.connect(adapter.db_path)) as db, db:
        db.executemany(
            "INSERT INTO memories_fts(identity_key, text) VALUES (?, ?)",
            [("a", "SQLite parser"), ("b", "prefix"), ("c", "café 東京"),
             ("d", "OR AND NOT NEAR"), ("e", "C compiler")],
        )
    return adapter


@pytest.mark.parametrize(("question", "expected"), [
    ('How does "SQLite" work?', {"a"}),
    ("src/parser.py:42 --debug", {"a"}),
    ("other-parser", {"a"}),
    ("parser_error", {"a"}),
    ("pre*", set()),
    ("OR AND NOT NEAR", {"d"}),
    ("text:SQLite OR prefix", {"a", "b", "d"}),
    ("C++?", {"e"}),
    ("CAFÉ？ 東京", {"c"}),
    ("sqlite\x00prefix", {"a", "b"}),
    (' " ( ) * : ^ --- ___ ?', set()),
    ("", set()),
])
def test_literal_terms(index, question, expected):
    assert {hit["id"] for hit in index.query_bm25(question)} == expected


def test_limit_and_tie_order(index):
    assert [hit["id"] for hit in index.search("parser café", top_k=1)] == ["a"]


def test_real_database_errors_still_surface(index):
    with closing(sqlite3.connect(index.db_path)) as db:
        db.execute("DROP TABLE memories_fts")
    with pytest.raises(sqlite3.OperationalError, match="no such table"):
        index.search("parser?")
