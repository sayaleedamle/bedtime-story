"""The "Your story" tab: write or reuse a story, show it as a book, export, ask about and change it."""

import time

import streamlit as st

from bedtime import Declined, adjust_story, create_story, get_client, memory

from . import STORY_TAB, book, questions, rating, reading_timer
from .export import FORMATS, file_name


def run(waiting: str, label: str, action, *args) -> None:
    """Run a backend call with a spinner, and record the round for the revisions tab."""
    try:
        with st.spinner(waiting):
            started = time.monotonic()
            story = action(get_client(), *args)
        st.session_state.story = story
        source = "change" if action is adjust_story else "new"
        st.session_state.origin = (source, round(time.monotonic() - started, 1))
        st.session_state.rounds.append((label, story, None))
    except Declined as declined:
        st.session_state.notice = str(declined)
        st.session_state.rounds.append((label, None, str(declined)))
    except Exception as exc:  # details go to the terminal, not the page
        print(f"{type(exc).__name__}: {exc}")
        st.session_state.notice = "Something went wrong. Please try again."


def write_new(client, idea: str, age: int, category: str | None):
    """Write a story and save it to memory."""
    story = create_story(client, idea, age, category)
    memory.save(story)
    return story


def request_story(idea: str, age: int, category: str | None = None) -> None:
    """Button callback: note what was asked for and switch to the story tab.

    A familiar idea offers the saved story; otherwise the story tab writes a new one.
    """
    for key in ("story", "match", "job"):
        st.session_state.pop(key, None)
    found = memory.find_similar(idea, age)
    if found:
        st.session_state.match = (idea, age, category, *found)
    else:
        st.session_state.job = (idea, age, category)
    st.session_state.tab = STORY_TAB


def _reuse() -> None:
    """Button callback: show the saved story."""
    idea, _, _, story, _ = st.session_state.pop("match")
    st.session_state.story = story
    st.session_state.origin = ("memory", None)
    st.session_state.rounds.append((f"From memory: {idea}", story, None))


def _decline_match() -> None:
    """Button callback: skip the saved story and write a new one."""
    idea, age, category, _, _ = st.session_state.pop("match")
    st.session_state.job = (idea, age, category)


def pending_story() -> None:
    """Write the requested story, or offer a similar saved one."""
    if "job" in st.session_state:
        idea, age, category = st.session_state.job
        run("Writing your story...", f"New story: {idea}", write_new, idea, age, category)
        # Removed only when finished, so changing tabs midway doesn't lose the request.
        st.session_state.pop("job", None)
    if "match" in st.session_state:
        saved_idea = st.session_state.match[4].replace("\n", " ")
        st.info(f"I've told a similar story before: “{saved_idea}”")
        first, second = st.columns(2)
        first.button("Read that one", on_click=_reuse, use_container_width=True)
        second.button("Write a new one", on_click=_decline_match, use_container_width=True)


def change_form() -> None:
    """Box for asking for a change to the story."""
    if "story" not in st.session_state:
        return
    with st.form("edit", clear_on_submit=True):
        change = st.text_input("Want to change anything?", max_chars=500, placeholder="Make it funnier")
        if st.form_submit_button("Change it") and change.strip():
            run("Changing the story...", f"Change: {change.strip()}",
                adjust_story, st.session_state.story, change.strip())


def export_menu(text: str) -> None:
    """One button that drops down the file formats."""
    with st.popover("⬇ Export story"):
        for label, (build, extension, mime) in FORMATS.items():
            # on_click="ignore" saves the file without reloading the page.
            st.download_button(label, build(text), file_name(text, extension), mime,
                               on_click="ignore", use_container_width=True)


def story_card(on_screen: bool) -> None:
    """Show any message, then the story with its timer, rating, export menu and questions."""
    if "notice" in st.session_state:
        st.warning(st.session_state.notice)
    if "story" in st.session_state:
        if on_screen:
            reading_timer.show()
        text = st.session_state.story.text
        st.iframe(book.book_html(text), height=book.HEIGHT)
        rating.render(st.session_state.story)
        export_menu(text)
        questions.render(st.session_state.story)


def render(on_screen: bool) -> None:
    """on_screen says whether this tab is the one being looked at."""
    if not (on_screen and "story" in st.session_state):
        reading_timer.stop()
    pending_story()
    story_area = st.container()
    change_form()
    # Filled last, so it shows the latest story above the change box.
    with story_area:
        story_card(on_screen)
    if not any(key in st.session_state for key in ("story", "match", "notice")):
        st.info("No story yet. Pick one on the “Choose a story” tab.")
