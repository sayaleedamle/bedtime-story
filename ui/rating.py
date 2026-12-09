"""Like and dislike buttons for the story on screen."""

import streamlit as st

from bedtime import Story, history, memory


def _save(story: Story, key: str) -> None:
    """Button callback: record the choice. Pressing the same thumb again takes it back."""
    choice = st.session_state[key]  # 1 is thumbs up, 0 is thumbs down
    try:
        memory.save_feedback(story, None if choice is None else bool(choice))
        st.toast("Thanks for telling us!" if choice is not None else "Rating removed.")
    except Exception as exc:  # details go to the terminal, not the page
        print(f"Rating not saved: {type(exc).__name__}: {exc}")
        st.toast("I couldn't save that. Please try again.")


def render(story: Story) -> None:
    """Ask whether the story was liked, showing any earlier answer."""
    key = f"rating-{history.story_id(story.text)}"  # each story has its own buttons
    saved = memory.rating(story)
    st.caption("Did you like this story?")
    st.feedback("thumbs", key=key, default=None if saved is None else int(saved),
                on_change=_save, args=(story, key))
