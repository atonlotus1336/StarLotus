"""Owner-written grants in a host-protected database outside the project."""
import json
from pathlib import Path
import sqlite3
from contextlib import closing

FIELDS = ("harness", "runtime", "provider", "identity", "role", "lane")


def scope(offer):
    values = [offer[field] for field in FIELDS]
    if not all(isinstance(v, str) and v and v == v.strip() and "*" not in v for v in values):
        raise ValueError("Supply one exact provider scope")
    return json.dumps(values, separators=(",", ":"))


class Grants:
    """Keep the writer in the owner process. Give dispatch only the read check."""

    def __init__(self, database):
        self.uri = Path(database).resolve().as_uri()

    def decide(self, offer, *, grant, confirmed=False):
        if confirmed is not True or type(grant) is not bool or set(offer) != set(FIELDS):
            raise ValueError("An explicit owner decision for one exact scope is required")
        key = scope(offer)
        with closing(sqlite3.connect(self.uri, uri=True)) as db, db:
            db.execute("CREATE TABLE IF NOT EXISTS grants "
                       "(scope TEXT PRIMARY KEY, allowed INTEGER NOT NULL CHECK(allowed IN (0,1)))")
            db.execute("INSERT OR REPLACE INTO grants VALUES (?, ?)", (key, int(grant)))

    def allows(self, offer):
        try:
            with closing(sqlite3.connect(self.uri + "?mode=ro", uri=True)) as db:
                return db.execute("SELECT allowed FROM grants WHERE scope=?", (scope(offer),)
                                  ).fetchall() == [(1,)]
        except (sqlite3.Error, KeyError, TypeError, ValueError):
            return False
