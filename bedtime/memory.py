"""A log of stories that passed the judge, so a similar request can reuse one,
and of what readers liked or disliked.

Disliked stories are not offered again.
Similarity is plain word overlap between story ideas: no API calls and nothing to install.
Both logs stay on this computer (data/ is ignored by git).
"""

import json
import re
from datetime import datetime

from .config import ROOT, age_band
from .history import story_id
from .pipeline import Story

LOG_PATH = ROOT / "data" / "story_log.jsonl"
# Share of meaningful words two ideas must have in common to count as similar.
MIN_SIMILARITY = 0.5

_FILLER = set("a an the and or of to in on at with for from who that which is are was be gets "
              "get about story tell me please some their his her its my one little".split())


def _words(idea: str) -> set:
    """The meaningful words of a story idea, for comparing ideas."""
    words = re.findall(r"[a-z]+", idea.lower())
    # Drop filler words and a plural or verb "s", so "stars" matches "star".
    return {w[:-1] if len(w) > 3 and w.endswith("s") else w for w in words if w not in _FILLER}


def similarity(first: str, second: str) -> float:
    """Share of words two ideas have in common, from 0 (none) to 1 (all)."""
    a, b = _words(first), _words(second)
    return len(a & b) / len(a | b) if a and b else 0.0


def _feedback_path():
    """The ratings file, kept beside the story log."""
    return LOG_PATH.with_name("feedback.jsonl")


def _read(path) -> list:
    """Every entry in a log file, oldest first."""
    if not path.exists():
        return []
    entries = []
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            entries.append(json.loads(line))
        except json.JSONDecodeError:
            continue  # skip a half-written line rather than fail
    return entries


def save(story: Story) -> None:
    """Add a new story to the log. Only stories that passed the judge are kept."""
    if not (story.result["passed"] and story.result["safe"]):
        return
    _append(LOG_PATH, {
        "saved": datetime.now().isoformat(timespec="seconds"),
        "created": story.created,
        "idea": story.request,
        "age": story.age,
        "category": story.category,
        "text": story.text,
        "result": story.result,
    })


def _append(path, entry: dict) -> None:
    """Add one entry to a log file."""
    path.parent.mkdir(exist_ok=True)
    with path.open("a", encoding="utf-8") as log:
        log.write(json.dumps(entry, ensure_ascii=False) + "\n")


def save_feedback(story: Story, liked: bool | None, reasons: list | tuple = ()) -> None:
    """Record a like (True), a dislike (False) or a rating taken back (None).

    reasons say what was wrong with a disliked story, such as "Too long".
    """
    _append(_feedback_path(), {
        "saved": datetime.now().isoformat(timespec="seconds"),
        "title": story.text.strip().partition("\n")[0].strip("#* "),
        "rating": {True: "like", False: "dislike", None: None}[liked],
        "reasons": list(reasons) if liked is False else [],
        "story_id": story_id(story.text),
        "idea": story.request,
        "age": story.age,
        "category": story.category,
    })


def _ratings() -> dict:
    """story_id -> latest rating. Later entries replace earlier ones."""
    return {e["story_id"]: e["rating"] for e in _read(_feedback_path())}


def reasons(story: Story) -> list:
    """Why this story was disliked, as last recorded."""
    latest = {e["story_id"]: e.get("reasons", []) for e in _read(_feedback_path())}
    return latest.get(story_id(story.text), [])


def rating(story: Story) -> bool | None:
    """Whether this story was liked (True), disliked (False) or not rated (None)."""
    return {"like": True, "dislike": False}.get(_ratings().get(story_id(story.text)))


def find_similar(idea: str, age: int):
    """Return (Story, its original idea) for the closest saved story in this age band, or None."""
    band, ratings = age_band(age), _ratings()
    scored = [(similarity(idea, e["idea"]), e) for e in _read(LOG_PATH)
              if age_band(e["age"]) == band and ratings.get(story_id(e["text"])) != "dislike"]
    scored = [pair for pair in scored if pair[0] >= MIN_SIMILARITY]
    if not scored:
        return None
    # Closest first; on a tie, the most recent.
    _, e = max(scored, key=lambda pair: (pair[0], pair[1]["saved"]))
    story = Story(e["text"], e["category"], age, e["idea"], e["result"], revisions=0, from_memory=True,
                  created=e.get("created", e["saved"]))
    return story, e["idea"]
