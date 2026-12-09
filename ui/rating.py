"""Like and dislike buttons for a story, and why a story was disliked."""

import streamlit as st

from bedtime import Story, history, memory

REASONS = ["Too long", "Too scary", "Boring", "Hard words", "Something else"]


def _save(story: Story, thumbs_key: str, why_key: str) -> None:
    """Callback: record the rating and, for a dislike, the reasons chosen so far."""
    choice = st.session_state.get(thumbs_key)  # 1 is thumbs up, 0 is thumbs down, None is taken back
    liked = None if choice is None else bool(choice)
    try:
        memory.save_feedback(story, liked, st.session_state.get(why_key) or [])
        if liked is None:
            st.toast("Rating removed.")
        else:
            st.toast("Thanks for telling us!")
    except Exception as exc:  # details go to the terminal, not the page
        print(f"Rating not saved: {type(exc).__name__}: {exc}")
        st.toast("I couldn't save that. Please try again.")


def controls(story: Story, prefix: str, follow_saved: bool = False) -> None:
    """Thumbs up and down, plus a question about what went wrong after a thumbs down.

    prefix keeps the widgets apart when the controls appear in two places at once.
    follow_saved makes the buttons start again from the saved rating whenever it changes
    elsewhere, such as in the popup. Streamlit would otherwise keep showing its old state.
    """
    story_id = history.story_id(story.text)
    saved = memory.rating(story)
    if follow_saved:
        story_id += f"-{saved}"
    thumbs, why = f"{prefix}-rating-{story_id}", f"{prefix}-why-{story_id}"
    choice = st.feedback("thumbs", key=thumbs, default=None if saved is None else int(saved),
                         on_change=_save, args=(story, thumbs, why))
    if choice == 0:
        st.pills("What didn't you like? (pick any)", REASONS, selection_mode="multi", key=why,
                 default=memory.reasons(story) or None, on_change=_save, args=(story, thumbs, why))


def render(story: Story) -> None:
    """The ratings under the book."""
    st.caption("Did you like this story?")
    controls(story, "page", follow_saved=True)
