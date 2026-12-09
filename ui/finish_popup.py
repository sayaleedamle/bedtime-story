"""A popup that asks for a rating when the reader reaches the last page of the book."""

import streamlit as st

from bedtime import Story, history, memory

from . import rating

# The book lives in an iframe and can't call Python, so it posts a message to the page.
# This hidden component hears it and passes it to Python, which reruns the page.
_LISTENER = st.components.v2.component("book_events", js="""
export default function ({ setTriggerValue }) {
  const hear = (event) => {
    const message = event.data;
    if (event.origin === window.location.origin && message?.type === "book-finished"
        && typeof message.id === "string") {
      setTriggerValue("finished", message.id);
    }
  };
  window.addEventListener("message", hear);
  return () => window.removeEventListener("message", hear);
}
""")

_KEY = "book-events"


def _remember_finish() -> None:
    """Callback: note which story just reached its last page."""
    st.session_state.finished_id = st.session_state[_KEY].finished


@st.dialog("The End")
def _ask(story: Story) -> None:
    """The popup itself."""
    st.markdown("**Did you like the story?**")
    rating.controls(story, "end")
    if st.button("Done", type="primary"):
        st.rerun()  # also refreshes the buttons under the book


def watch(story: Story) -> None:
    """Listen for the end of the book, and open the popup once per story if it isn't rated yet."""
    _LISTENER(key=_KEY, on_finished_change=_remember_finish)
    story_id = history.story_id(story.text)
    if st.session_state.pop("finished_id", None) != story_id:
        return
    asked = st.session_state.setdefault("asked", set())
    if story_id not in asked and memory.rating(story) is None:
        asked.add(story_id)
        _ask(story)
