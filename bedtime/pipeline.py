"""The story flow: route, write, judge, revise, apply changes and answer questions.

The front ends call in here, so the safety rules live in one place.
"""

import json
import re
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime

import anthropic

from .config import MAX_REVISIONS, age_band
from .judge import judge
from .llm import text_of
from .prompts import (CATEGORIES, answer_request, build_request, change_request,
                      classify_request, revise_request, screen_request)


# Called with a short message each time the work moves to a new step, so the page can show it.
Progress = Callable[[str], None] | None


def _say(progress: Progress, message: str) -> None:
    """Tell the caller what is happening now, if it asked to be told."""
    if progress:
        progress(message)


# Shown when the model gives no story at all, for example for an idea that is not suitable for children.
NO_STORY = "I can't write a bedtime story about that one. Try a gentler idea, like a friendly animal or a cosy adventure."
NO_CHANGE = "I couldn't make that change to the story, so I kept the current one. Try asking in a different way."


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
    drafts: list = field(default_factory=list)  # every (text, result) the judge saw
    kept: int = 0  # index in drafts of the one shown
    from_memory: bool = False
    created: str = ""  # when this text was written, as an ISO time; empty for stories saved before this was recorded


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


def extract_story(reply: str) -> str:
    """The text inside the last <story> tags. Anything outside, such as planning notes, is dropped."""
    found = re.findall(r"<story>((?:(?!<story>).)*?)</story>", reply, re.S)
    if not found or not found[-1].strip():
        raise RuntimeError("The reply had no complete story in it.")
    return found[-1].strip()


def _write(client: anthropic.Anthropic, req: dict) -> str:
    """Ask the storyteller, trying once more if the reply has no tagged story."""
    try:
        return extract_story(text_of(client.messages.create(**req)))
    except RuntimeError:
        return extract_story(text_of(client.messages.create(**req)))


def _rank(result: dict) -> tuple:
    """Order drafts: safe first, then passing, then in-band length, then average score."""
    return (result["safe"], result["passed"], result["length_ok"], result["avg"])


def _improve(client, category: str, request: str, age: int, draft: str, check_length: bool = True,
             progress: Progress = None) -> Story:
    """Judge a draft, revise it up to MAX_REVISIONS times and keep the best version."""
    drafts, kept = [], 0
    revisions = 0
    while True:
        _say(progress, "Checking the story…" if revisions == 0 else "Checking the new version…")
        result = judge(client, category, draft, age, check_length)
        drafts.append((draft, result))
        if _rank(result) > _rank(drafts[kept][1]):
            kept = len(drafts) - 1
        if (result["passed"] and result["safe"]) or revisions == MAX_REVISIONS:
            break
        _say(progress, "Polishing the story…")
        draft = _write(client, revise_request(category, request, age, draft, result["fixes"]))
        revisions += 1
    text, result = drafts[kept]
    created = datetime.now().isoformat(timespec="seconds")
    return Story(text, category, age, request, result, revisions, drafts, kept, created=created)


def create_story(client: anthropic.Anthropic, idea: str, age: int, category: str | None = None,
                 progress: Progress = None) -> Story:
    """Write a new judged story for the idea. Raises Declined if no safe story came out.

    Pass a category when the user already picked one; otherwise the router chooses.
    """
    age_band(age)  # reject a bad age before spending any API calls
    if category not in CATEGORIES:
        _say(progress, "Choosing the right kind of story…")
        category = classify(client, idea)
    _say(progress, "Writing the story…")
    try:
        draft = _write(client, build_request(category, idea, age))
        story = _improve(client, category, idea, age, draft, progress=progress)
    except RuntimeError as exc:
        # The model gave no story: it declined, or never produced one. Say so plainly, not "something went wrong".
        print(f"No story written: {exc}")
        raise Declined(NO_STORY) from exc
    if not story.result["safe"]:
        raise Declined("I couldn't write a suitable bedtime story for that. Try a different idea.")
    return story


def adjust_story(client: anthropic.Anthropic, story: Story, change: str, progress: Progress = None) -> Story:
    """Return a changed copy of the story. Raises Declined and leaves the original untouched.

    Length isn't checked here: if the user asks for shorter or longer, their wish wins.
    """
    _say(progress, "Checking your change…")
    if not change_allowed(client, change, story.age):
        raise Declined("That isn't suitable for a bedtime story, so I left it as it was. Try another change.")
    req = change_request(story.category, story.request, story.age, story.text, change)
    _say(progress, "Rewriting the story…")
    try:
        draft = _write(client, req)
        request = f"{story.request}\nRequested change: {change}"
        changed = _improve(client, story.category, request, story.age, draft, check_length=False, progress=progress)
    except RuntimeError as exc:
        print(f"No changed story written: {exc}")
        raise Declined(NO_CHANGE) from exc
    if not changed.result["safe"]:
        raise Declined("That change would make the story unsuitable for bedtime, so I kept the current one.")
    return changed


def ask_about_story(client: anthropic.Anthropic, story: Story, question: str, history: list) -> str:
    """A short answer about the story. Raises Declined for questions that don't belong at bedtime."""
    req = answer_request(story.text, story.age, question, history)
    reply = json.loads(text_of(client.messages.create(**req)))
    if not reply["suitable"] or not reply["answer"].strip():
        # A fixed line, so nothing the model wrote about an unsuitable question is shown.
        raise Declined("I can only chat about this story. Ask me something about it, or ask a grown-up!")
    return reply["answer"].strip()
