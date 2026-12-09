"""The "Choose a story" tab: age, ready-made ideas and a box for your own."""

import streamlit as st

from bedtime import age_band

from .cards import add_style, idea_card
from .ideas import IDEAS, THEMES
from .story_tab import request_story


# Larger text for the age slider: its label and the numbers on it.
_AGE_STYLE = """
<style>
.st-key-age [data-testid="stWidgetLabel"] p { font-size: 1.5rem; font-weight: 700; }
.st-key-age [data-testid="stSliderThumbValue"],
.st-key-age [data-testid="stSliderTickBar"] * { font-size: 1.25rem; }
</style>
"""


def theme_picker(age: int) -> None:
    """Recommended themes, each with ready-made stories for the child's age shown as cards."""
    band = age_band(age)
    st.markdown(f"#### ✨ Stories for ages {band.replace('-', '–')}")
    theme = st.segmented_control("Theme", list(THEMES), format_func=lambda key: THEMES[key][0],
                                 default=next(iter(THEMES)), label_visibility="collapsed",
                                 key="theme", width="stretch")
    if theme is None:  # clicking the selected theme again clears it
        st.caption("Choose a theme to see story ideas.")
        return
    st.caption(THEMES[theme][1])
    cards = IDEAS[band][theme]

    add_style(theme)
    for row in range(0, len(cards), 2):
        for column, number in zip(st.columns(2), (row, row + 1)):
            icon, title, idea = cards[number]
            with column:
                idea_card(f"{band}-{theme}-{number}", icon, title, idea, band,
                          on_click=request_story, args=(idea, age, theme))


def _submit_own_idea() -> None:
    """Form callback: request a story for the typed idea, or ask for one."""
    idea = st.session_state.idea.strip()
    if idea:
        request_story(idea, st.session_state.age)
    else:
        st.session_state.choose_notice = "Type a story idea first."


def own_idea_form() -> None:
    """Text box for a story idea of the user's own."""
    st.markdown("#### Or make up your own")
    with st.form("new"):
        st.text_input("What kind of story do you want to hear?", max_chars=500,
                      placeholder="A rabbit who finds a lost kite", key="idea")
        st.form_submit_button("Tell me a story", type="primary", on_click=_submit_own_idea)


def render() -> None:
    """Draw the tab: age slider, themed idea cards and the free-text box."""
    st.html(_AGE_STYLE)
    age = st.slider("Child's age", 5, 10, 7, key="age")
    theme_picker(age)
    own_idea_form()
    if "choose_notice" in st.session_state:
        st.warning(st.session_state.pop("choose_notice"))
