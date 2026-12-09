"""Reading times, kept in a local SQLite file so they can be analysed later.

One row is one visit: a story staying open on screen until the reader leaves it.
The file stays on this computer (data/ is ignored by git).
"""

import sqlite3
from contextlib import closing

from .config import ROOT

DB_PATH = ROOT / "data" / "analytics.db"

_TABLE = """
CREATE TABLE IF NOT EXISTS visits (
    visit_id      TEXT PRIMARY KEY,
    session_id    TEXT NOT NULL,     -- one browser session
    story_id      TEXT NOT NULL,     -- same story text, same id
    started_at    TEXT NOT NULL,     -- local time
    seconds       REAL NOT NULL,     -- time the story was open
    source        TEXT NOT NULL,     -- new, change, memory or history
    write_seconds REAL,              -- time to write it; empty for memory
    title         TEXT NOT NULL,
    idea          TEXT NOT NULL,     -- what was originally asked for
    age           INTEGER NOT NULL,
    category      TEXT NOT NULL,
    words         INTEGER NOT NULL
)
"""


def save_visit(visit: dict) -> None:
    """Insert a visit, or update its reading time if it is already saved."""
    DB_PATH.parent.mkdir(exist_ok=True)
    columns = ", ".join(visit)
    values = ", ".join(f":{name}" for name in visit)
    with closing(sqlite3.connect(DB_PATH)) as db, db:
        db.execute(_TABLE)
        db.execute(
            f"INSERT INTO visits ({columns}) VALUES ({values}) "
            "ON CONFLICT(visit_id) DO UPDATE SET seconds = excluded.seconds",
            visit,
        )
