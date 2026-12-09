"""The "Choose a story" tab: age, then ready-made ideas or a box for your own."""

import streamlit as st

from bedtime import age_band

from . import chrome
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
    st.markdown(f"#### :material/auto_awesome: Stories for ages {band.replace('-', '–')}")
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
    st.markdown("#### :material/edit: Make your own story")
    with st.form("new"):
        st.text_input("What kind of story do you want to hear?", max_chars=500,
                      placeholder="A rabbit who finds a lost kite", key="idea")
        st.form_submit_button("Tell me a story", type="primary", on_click=_submit_own_idea)


MODES = {"pick": ":material/auto_stories: Pick a story", "own": ":material/edit: Make your own"}


def _choose_mode(mode: str) -> None:
    """Button callback: switch between the ready-made stories and the text box."""
    st.session_state.choose_mode = mode


def mode_buttons() -> str:
    """Two buttons that switch what the tab shows. The one in use is highlighted. Returns its name."""
    mode = st.session_state.setdefault("choose_mode", "pick")
    for column, (name, label) in zip(st.columns(2), MODES.items()):
        column.button(label, key=f"mode-{name}", on_click=_choose_mode, args=(name,),
                      type="primary" if mode == name else "secondary", use_container_width=True)
    return mode


def render() -> None:
    """Draw the tab: the age slider, two buttons, then the ready-made stories or the text box."""
    st.html(_AGE_STYLE)
    chrome.header()
    age = st.slider("Child's age", 5, 10, 7, key="age")
    if mode_buttons() == "pick":
        theme_picker(age)
    else:
        own_idea_form()
    if "choose_notice" in st.session_state:
        st.warning(st.session_state.pop("choose_notice"))
