"""Web front end (Streamlit). The page layout is in ui/ and the story logic in bedtime/.

Run `streamlit run app.py`
"""

import streamlit as st

from ui import revisions_tab, story_tab

st.set_page_config(page_title="Bedtime Stories", page_icon="🌙")
st.title("🌙 Bedtime Stories")
st.session_state.pop("notice", None)  # messages last for one run only
st.session_state.setdefault("rounds", [])  # shared by both tabs

stories, judging = st.tabs(["Story", "Judge revisions"])
with stories:
    story_tab.render()
# Drawn after the story tab, so it includes the round that just ran.
with judging:
    revisions_tab.render(st.session_state.rounds)
