"""Stories that have been opened, so they can be read again.

Kept next to the reading times in data/analytics.db, with the full text, because
changed stories aren't saved anywhere else. story_id matches the visits table.
"""

import hashlib
import json
import sqlite3
from contextlib import closing
from datetime import datetime

from . import analytics
from .pipeline import Story

_TABLE = """
CREATE TABLE IF NOT EXISTS read_stories (
    story_id  TEXT PRIMARY KEY,
    last_read TEXT NOT NULL,
    text      TEXT NOT NULL,
    category  TEXT NOT NULL,
    age       INTEGER NOT NULL,
    request   TEXT NOT NULL,
    result    TEXT NOT NULL,     -- the judge's verdict, as JSON
    created   TEXT NOT NULL DEFAULT ''   -- when the text was written
)
"""


def story_id(text: str) -> str:
    """A short id for a story: the same text always gives the same id."""
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def _connect() -> sqlite3.Connection:
    """Open the database, creating the table the first time."""
    analytics.DB_PATH.parent.mkdir(exist_ok=True)
    db = sqlite3.connect(analytics.DB_PATH)
    db.execute(_TABLE)
    # A database made before stories had a written time gets the new column.
    if "created" not in {row[1] for row in db.execute("PRAGMA table_info(read_stories)")}:
        db.execute("ALTER TABLE read_stories ADD COLUMN created TEXT NOT NULL DEFAULT ''")
    return db


def remember(story: Story) -> None:
    """Note that a story has just been opened. Opening it again moves it to the top."""
    row = (story_id(story.text), datetime.now().isoformat(), story.text, story.category,
           story.age, story.request, json.dumps(story.result), story.created)
    with closing(_connect()) as db, db:
        db.execute("INSERT OR REPLACE INTO read_stories VALUES (?, ?, ?, ?, ?, ?, ?, ?)", row)


def recent(limit: int = 10) -> list:
    """The stories opened most recently, newest first."""
    with closing(_connect()) as db:
        rows = db.execute(
            "SELECT text, category, age, request, result, created, last_read FROM read_stories "
            "ORDER BY last_read DESC LIMIT ?", (limit,)).fetchall()
    # Stories saved before the written time was recorded show when they were last read instead.
    return [Story(text, category, age, request, json.loads(result), revisions=0, from_memory=True,
                  created=created or last_read)
            for text, category, age, request, result, created, last_read in rows]
