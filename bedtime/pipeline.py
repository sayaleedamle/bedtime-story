"""The story flow: route, write, judge, revise, and apply the user's changes.

Both front ends call create_story and adjust_story, so the safety rules live in one place.
"""

from dataclasses import dataclass

import anthropic

from .config import MAX_REVISIONS, age_band
from .judge import judge
from .llm import text_of
from .prompts import (CATEGORIES, build_request, change_request, classify_request,
                      revise_request, screen_request)


class Declined(Exception):
    """No suitable story could be produced. The message is safe to show to the user."""


@dataclass
class Story:
    text: str
    category: str
    age: int
    request: str  # the original idea plus every change made since
    result: dict  # the judge's verdict on this text
    revisions: int


def classify(client: anthropic.Anthropic, idea: str) -> str:
    """Pick a category for the idea. Falls back to bedtime_adventure."""
    resp = client.messages.create(**classify_request(idea))
    label = "".join(b.text for b in resp.content if b.type == "text").strip()
    return label if label in CATEGORIES else "bedtime_adventure"


def change_allowed(client: anthropic.Anthropic, change: str, age: int) -> bool:
    """Screen a requested change before touching the story. Anything but a clear YES is refused."""
    resp = client.messages.create(**screen_request(change, age))
    text = "".join(b.text for b in resp.content if b.type == "text")
    return text.strip().upper().startswith("YES")


def _rank(result: dict) -> tuple:
    """Order drafts: safe first, then passing, then in-band length, then average score."""
    return (result["safe"], result["passed"], result["length_ok"], result["avg"])


def _improve(client, category: str, request: str, age: int, draft: str, check_length: bool = True) -> Story:
    """Judge a draft, revise it up to MAX_REVISIONS times and keep the best version."""
    best = None
    revisions = 0
    while True:
        result = judge(client, category, draft, age, check_length)
        if best is None or _rank(result) > _rank(best[1]):
            best = (draft, result)
        if (result["passed"] and result["safe"]) or revisions == MAX_REVISIONS:
            break
        draft = text_of(client.messages.create(**revise_request(category, request, age, draft, result["fixes"])))
        revisions += 1
    return Story(best[0], category, age, request, best[1], revisions)


def create_story(client: anthropic.Anthropic, idea: str, age: int) -> Story:
    """Write a new judged story for the idea. Raises Declined if no safe story came out."""
    age_band(age)  # reject a bad age before spending any API calls
    category = classify(client, idea)
    draft = text_of(client.messages.create(**build_request(category, idea, age)))
    story = _improve(client, category, idea, age, draft)
    if not story.result["safe"]:
        raise Declined("I couldn't write a suitable bedtime story for that. Try a different idea.")
    return story


def adjust_story(client: anthropic.Anthropic, story: Story, change: str) -> Story:
    """Return a changed copy of the story. Raises Declined and leaves the original untouched.

    Length isn't checked here: if the user asks for shorter or longer, their wish wins.
    """
    if not change_allowed(client, change, story.age):
        raise Declined("That isn't suitable for a bedtime story, so I left it as it was. Try another change.")
    req = change_request(story.category, story.request, story.age, story.text, change)
    draft = text_of(client.messages.create(**req))
    request = f"{story.request}\nRequested change: {change}"
    changed = _improve(client, story.category, request, story.age, draft, check_length=False)
    if not changed.result["safe"]:
        raise Declined("That change would make the story unsuitable for bedtime, so I kept the current one.")
    return changed
