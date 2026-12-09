"""Web front end (Streamlit). Layout only: the story logic lives in the bedtime package.

Run `streamlit run app.py`
"""

import streamlit as st

from bedtime import Declined, adjust_story, create_story, get_client
from voice import player_html


def run(waiting: str, action, *args) -> None:
    """Run a backend call with a spinner. Keep the result, or set a message for the user."""
    try:
        with st.spinner(waiting):
            st.session_state.story = action(get_client(), *args)
    except Declined as declined:
        st.session_state.notice = str(declined)
    except Exception as exc:  # details go to the terminal, not the page
        print(f"{type(exc).__name__}: {exc}")
        st.session_state.notice = "Something went wrong. Please try again."


def new_story_form() -> None:
    with st.form("new"):
        age = st.slider("Child's age", 5, 10, 7)
        idea = st.text_input("What kind of story do you want to hear?", max_chars=500,
                             placeholder="A rabbit who finds a lost kite")
        if st.form_submit_button("Tell me a story", type="primary"):
            if idea.strip():
                st.session_state.pop("story", None)
                run("Writing your story...", create_story, idea.strip(), age)
            else:
                st.session_state.notice = "Type a story idea first."


def change_form() -> None:
    if "story" not in st.session_state:
        return
    with st.form("edit", clear_on_submit=True):
        change = st.text_input("Want to change anything?", max_chars=500, placeholder="Make it funnier")
        if st.form_submit_button("Change it") and change.strip():
            run("Changing the story...", adjust_story, st.session_state.story, change.strip())


def story_card() -> None:
    if "notice" in st.session_state:
        st.warning(st.session_state.notice)
    if "story" in st.session_state:
        title, _, body = st.session_state.story.text.strip().partition("\n")
        with st.container(border=True):
            st.subheader(title.strip("#* "))
            st.markdown(body)
        st.iframe(player_html(st.session_state.story.text), height=48)


st.set_page_config(page_title="Bedtime Stories", page_icon="🌙")
st.title("🌙 Bedtime Stories")
st.session_state.pop("notice", None)

new_story_form()
story_area = st.container()
change_form()
# Filled last, so it shows the latest story above the change box.
with story_area:
    story_card()
