"""The "Story" tab: ask for a story, reuse a saved one, read it aloud, download and change it."""

import streamlit as st

from bedtime import Declined, adjust_story, create_story, get_client, memory

from .export import FORMATS, file_name
from .voice import player_html


def run(waiting: str, label: str, action, *args) -> None:
    """Run a backend call with a spinner, and record the round for the revisions tab."""
    try:
        with st.spinner(waiting):
            story = action(get_client(), *args)
        st.session_state.story = story
        st.session_state.rounds.append((label, story, None))
    except Declined as declined:
        st.session_state.notice = str(declined)
        st.session_state.rounds.append((label, None, str(declined)))
    except Exception as exc:  # details go to the terminal, not the page
        print(f"{type(exc).__name__}: {exc}")
        st.session_state.notice = "Something went wrong. Please try again."


def write_new(client, idea: str, age: int):
    story = create_story(client, idea, age)
    memory.save(story)
    return story


def new_story_form() -> None:
    with st.form("new"):
        age = st.slider("Child's age", 5, 10, 7)
        idea = st.text_input("What kind of story do you want to hear?", max_chars=500,
                             placeholder="A rabbit who finds a lost kite")
        if st.form_submit_button("Tell me a story", type="primary"):
            if not idea.strip():
                st.session_state.notice = "Type a story idea first."
                return
            for key in ("story", "match"):
                st.session_state.pop(key, None)
            found = memory.find_similar(idea.strip(), age)
            if found:
                st.session_state.match = (idea.strip(), age, *found)
            else:
                run("Writing your story...", f"New story: {idea.strip()}", write_new, idea.strip(), age)


def _reuse() -> None:
    idea, _, story, _ = st.session_state.pop("match")
    st.session_state.story = story
    st.session_state.rounds.append((f"From memory: {idea}", story, None))


def _decline_match() -> None:
    idea, age, _, _ = st.session_state.pop("match")
    st.session_state.write = (idea, age)


def memory_choice() -> None:
    """Offer a similar saved story, or write a new one."""
    if "write" in st.session_state:
        idea, age = st.session_state.pop("write")
        run("Writing your story...", f"New story: {idea}", write_new, idea, age)
    if "match" in st.session_state:
        saved_idea = st.session_state.match[3].replace("\n", " ")
        st.info(f"I've told a similar story before: “{saved_idea}”")
        first, second = st.columns(2)
        first.button("Read that one", on_click=_reuse, use_container_width=True)
        second.button("Write a new one", on_click=_decline_match, use_container_width=True)


def change_form() -> None:
    if "story" not in st.session_state:
        return
    with st.form("edit", clear_on_submit=True):
        change = st.text_input("Want to change anything?", max_chars=500, placeholder="Make it funnier")
        if st.form_submit_button("Change it") and change.strip():
            run("Changing the story...", f"Change: {change.strip()}",
                adjust_story, st.session_state.story, change.strip())


def download_buttons(text: str) -> None:
    for column, (label, (build, extension, mime)) in zip(st.columns(len(FORMATS)), FORMATS.items()):
        # on_click="ignore" saves the file without reloading the page.
        column.download_button(f"⬇ {label}", build(text), file_name(text, extension), mime,
                               on_click="ignore", use_container_width=True)


def story_card() -> None:
    if "notice" in st.session_state:
        st.warning(st.session_state.notice)
    if "story" in st.session_state:
        title, _, body = st.session_state.story.text.strip().partition("\n")
        with st.container(border=True):
            st.subheader(title.strip("#* "))
            st.markdown(body)
        text = st.session_state.story.text
        st.iframe(player_html(text), height=48)
        download_buttons(text)


def render() -> None:
    new_story_form()
    memory_choice()
    story_area = st.container()
    change_form()
    # Filled last, so it shows the latest story above the change box.
    with story_area:
        story_card()
