"""Web front end (Streamlit). The page layout is in ui/ and the story logic in bedtime/.

Run `streamlit run app.py`
"""

import streamlit as st

from ui import (CHOOSE_TAB, JUDGE_TAB, STORY_TAB, choose_tab, chrome, history_panel,
                revisions_tab, story_tab)

st.set_page_config(page_title="Bedtime Stories", page_icon="🌙", layout="wide")
chrome.style()
chrome.sidebar_header()  # first, so it sits above the list of recent stories
st.session_state.pop("notice", None)  # messages last for one run only
st.session_state.setdefault("rounds", [])  # shared by the tabs

# A key and on_change let a button switch tabs by setting st.session_state.tab.
choosing, reading, judging = st.tabs([CHOOSE_TAB, STORY_TAB, JUDGE_TAB], key="tab", on_change="rerun")
with choosing:
    choose_tab.render()
with reading:
    story_tab.render(on_screen=reading.open)
# Drawn after the story tab, so it includes the round that just ran.
with judging:
    revisions_tab.render(st.session_state.rounds)
# Also after the story tab, so a story just opened is already in the list.
history_panel.render()
chrome.sidebar_tip()
