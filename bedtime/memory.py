"""A log of stories that passed the judge, so a similar request can reuse one.

Similarity is plain word overlap between story ideas: no API calls and nothing to install.
The log stays on this computer (data/ is ignored by git).
"""

import json
import re
from datetime import datetime

from .config import ROOT, age_band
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


def _entries() -> list:
    """Every saved story in the log, oldest first."""
    if not LOG_PATH.exists():
        return []
    entries = []
    for line in LOG_PATH.read_text(encoding="utf-8").splitlines():
        try:
            entries.append(json.loads(line))
        except json.JSONDecodeError:
            continue  # skip a half-written line rather than fail
    return entries


def save(story: Story) -> None:
    """Add a new story to the log. Only stories that passed the judge are kept."""
    if not (story.result["passed"] and story.result["safe"]):
        return
    LOG_PATH.parent.mkdir(exist_ok=True)
    entry = {
        "saved": datetime.now().isoformat(timespec="seconds"),
        "idea": story.request,
        "age": story.age,
        "category": story.category,
        "text": story.text,
        "result": story.result,
    }
    with LOG_PATH.open("a", encoding="utf-8") as log:
        log.write(json.dumps(entry, ensure_ascii=False) + "\n")


def find_similar(idea: str, age: int):
    """Return (Story, its original idea) for the closest saved story in this age band, or None."""
    band = age_band(age)
    scored = [(similarity(idea, e["idea"]), e) for e in _entries() if age_band(e["age"]) == band]
    scored = [pair for pair in scored if pair[0] >= MIN_SIMILARITY]
    if not scored:
        return None
    # Closest first; on a tie, the most recent.
    _, e = max(scored, key=lambda pair: (pair[0], pair[1]["saved"]))
    story = Story(e["text"], e["category"], age, e["idea"], e["result"], revisions=0, from_memory=True)
    return story, e["idea"]
