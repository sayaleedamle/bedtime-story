"""The story idea cards: how they look, and one function to draw one."""

import streamlit as st

# Accent colour for each theme's cards.
ACCENTS = {
    "bedtime_adventure": "#8ea2ff",
    "animal_friend": "#6fd3a8",
    "everyday_life_lesson": "#f2b84b",
    "silly_funny": "#ff8fb1",
}

_STYLE = """
<style>
[class*="st-key-card-"] {
    background: linear-gradient(160deg, #232c52 0%, #1a2142 100%);
    border: 1px solid #323d6b; border-top: 4px solid var(--accent);
    border-radius: 18px; padding: 1.1rem 1.1rem 1rem; min-height: 17rem;
    transition: transform .15s ease, box-shadow .15s ease;
}
[class*="st-key-card-"]:hover { transform: translateY(-3px); box-shadow: 0 10px 24px rgba(0,0,0,.35); }
.story-card { text-align: center; min-height: 11.5rem; }
.story-card .icon { font-size: 2.8rem; line-height: 1.2; }
.story-card .age {
    display: inline-block; margin: .4rem 0 .5rem; padding: .1rem .7rem; border-radius: 999px;
    font-size: .75rem; font-weight: 600; letter-spacing: .03em;
    color: var(--accent); border: 1px solid var(--accent);
}
.story-card .title { font-size: 1.15rem; font-weight: 700; margin-bottom: .35rem; }
.story-card .text { font-size: .92rem; line-height: 1.45; opacity: .78; }
</style>
"""


def add_style(theme: str) -> None:
    """Load the card styles, coloured for the chosen theme."""
    st.html(_STYLE + f'<style>[class*="st-key-card-"] {{ --accent: {ACCENTS[theme]}; }}</style>')


def idea_card(key: str, icon: str, title: str, description: str, band: str, on_click, args) -> None:
    """Draw one card. Its button calls on_click(*args).

    The text comes from ui/ideas.py only, never from a user or the model.
    """
    with st.container(key=f"card-{key}"):
        st.markdown(
            f'<div class="story-card"><div class="icon">{icon}</div>'
            f'<div class="age">AGES {band.replace("-", "–")}</div>'
            f'<div class="title">{title}</div><div class="text">{description}</div></div>',
            unsafe_allow_html=True,
        )
        st.button("Tell this one", key=f"idea-{key}", on_click=on_click, args=args, use_container_width=True)
