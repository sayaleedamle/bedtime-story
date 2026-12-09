"""The side panel: the last stories read, one button each."""

import streamlit as st

from bedtime import Story, history, read_minutes

from . import STORY_TAB, stamp

HOW_MANY = 10


def _open(story: Story) -> None:
    """Button callback: show an earlier story on the story tab."""
    for key in ("match", "job"):
        st.session_state.pop(key, None)
    st.session_state.story = story
    st.session_state.origin = ("history", None)
    st.session_state.tab = STORY_TAB


def render() -> None:
    """List recent stories by title, with the one on screen highlighted."""
    with st.sidebar:
        st.subheader(":material/history: Recently read")
        try:
            stories = history.recent(HOW_MANY)
        except Exception as exc:  # a history fault must not break the page
            print(f"History not loaded: {type(exc).__name__}: {exc}")
            st.caption("History is unavailable right now.")
            return
        if not stories:
            st.caption("Stories you read will appear here.")
        current = st.session_state.get("story")
        for story in stories:
            title = story.text.strip().partition("\n")[0].strip("#* ")
            shown = current is not None and current.text == story.text
            st.button(title, key=f"history-{history.story_id(story.text)}", on_click=_open,
                      args=(story,), type="primary" if shown else "secondary",
                      help=f"Age {story.age} · about {read_minutes(len(story.text.split()))} min read", use_container_width=True)
            st.caption(stamp.when(story.created))
