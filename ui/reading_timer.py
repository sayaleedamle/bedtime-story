"""A clock on the story page that records how long each story stays open."""

import time
import uuid
from datetime import datetime

import streamlit as st

from bedtime import analytics, history, read_minutes

from . import stamp

# Most time one tick may add, so a sleeping computer isn't counted as reading.
MAX_GAP = 5.0


def stop() -> None:
    """End the current visit; showing a story again starts a new one."""
    st.session_state.pop("visit", None)


def _start(story, story_id: str) -> dict:
    """A new visit: the row to be saved and the time of the last tick."""
    source, write_seconds = st.session_state.get("origin", ("new", None))
    return {
        "row": {
            "visit_id": uuid.uuid4().hex,
            "session_id": st.session_state.setdefault("session_id", uuid.uuid4().hex),
            "story_id": story_id,
            "started_at": datetime.now().isoformat(timespec="seconds"),
            "seconds": 0.0,
            "source": source,
            "write_seconds": write_seconds,
            "title": story.text.strip().partition("\n")[0].strip("#* "),
            "idea": story.request,
            "age": story.age,
            "category": story.category,
            "words": len(story.text.split()),
        },
        "last_tick": time.monotonic(),
    }


@st.fragment(run_every="1s")  # reruns only this clock, not the whole page
def show() -> None:
    """Add the time since the last tick, show the total and save it."""
    story = st.session_state.get("story")
    if story is None:
        return
    story_id = history.story_id(story.text)
    visit = st.session_state.get("visit")
    if visit is None or visit["row"]["story_id"] != story_id:
        visit = st.session_state.visit = _start(story, story_id)
        try:
            history.remember(story)
        except Exception as exc:  # a logging fault must not spoil the story
            print(f"Story not added to history: {type(exc).__name__}: {exc}")

    now = time.monotonic()
    visit["row"]["seconds"] = round(visit["row"]["seconds"] + min(now - visit["last_tick"], MAX_GAP), 1)
    visit["last_tick"] = now

    minutes, seconds = divmod(int(visit["row"]["seconds"]), 60)
    written = f" · :material/edit_calendar: Written {stamp.when(story.created)}" if story.created else ""
    st.caption(f":material/timer: {minutes}:{seconds:02d} on this story · about "
               f"{read_minutes(story.text.count(' ') + 1)} min to read{written} · :material/schedule: {stamp.now()}")
    try:
        analytics.save_visit(visit["row"])
    except Exception as exc:  # a logging fault must not spoil the story
        print(f"Reading time not saved: {type(exc).__name__}: {exc}")
