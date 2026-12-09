"""The story idea cards: how they look, and one function to draw one."""

import streamlit as st

from bedtime import read_minutes
from bedtime.config import WORD_RANGES

# Each theme's picture colours (top, bottom) and its button colour. Together they make the set.
# Gold is kept for the active state only, so none of these is gold.
COLOURS = {
    "bedtime_adventure": ("#3d4fa8", "#1b2560", "#9aaeff"),
    "animal_friend": ("#2f8a6d", "#175244", "#7fdbb3"),
    "everyday_life_lesson": ("#b8613f", "#7a3a3a", "#f5a982"),
    "silly_funny": ("#b8478a", "#6b2a73", "#ff9cc0"),
}

_STYLE = """
<style>
[class*="st-key-card-"] {
    background: #1b2347; border: 1px solid rgba(255,255,255,.1); border-radius: 20px;
    padding: 0 1.1rem 1.1rem; overflow: hidden;
    transition: transform .15s ease, box-shadow .15s ease;
}
[class*="st-key-card-"]:hover { transform: translateY(-3px); box-shadow: 0 10px 24px rgba(0,0,0,.35); }
.story-card .art {
    margin: 0 -1.1rem .9rem; height: 7.4rem; display: grid; place-items: center; font-size: 3.6rem;
    background:
        radial-gradient(2px 2px at 18% 24%, rgba(255,255,255,.7), transparent),
        radial-gradient(1.5px 1.5px at 78% 30%, rgba(255,255,255,.55), transparent),
        radial-gradient(1.5px 1.5px at 62% 78%, rgba(255,255,255,.5), transparent),
        linear-gradient(135deg, var(--top), var(--bottom));
}
.story-card .art span { filter: drop-shadow(0 4px 6px rgba(0,0,0,.35)); }
.story-card .meta { display: flex; gap: .4rem; justify-content: center; flex-wrap: wrap; margin-bottom: .55rem; }
.story-card .meta span {
    padding: .1rem .65rem; border-radius: 999px; font-size: .78rem; font-weight: 700;
    color: #e8ebf7; background: rgba(255,255,255,.1);
}
.story-card .title { font-size: 1.2rem; font-weight: 800; text-align: center; margin-bottom: .4rem; }
/* Two lines tall, so every card's button lines up. */
.story-card .text { font-size: .97rem; line-height: 1.6; text-align: center; color: #dadef0; min-height: 3.2rem; }
[class*="st-key-card-"] button {
    background: var(--button); color: #141a33; border: 0; font-weight: 800;
}
[class*="st-key-card-"] button:hover { filter: brightness(1.1); color: #141a33; }
[class*="st-key-card-"] button p { color: #141a33; }
</style>
"""


def add_style(theme: str) -> None:
    """Load the card styles, coloured for the chosen theme."""
    top, bottom, button = COLOURS[theme]
    st.html(_STYLE + f'<style>[class*="st-key-card-"] {{ --top: {top}; --bottom: {bottom}; --button: {button}; }}</style>')


def idea_card(key: str, icon: str, title: str, description: str, band: str, on_click, args) -> None:
    """Draw one card. Its button calls on_click(*args).

    The text comes from ui/ideas.py only, never from a user or the model.
    """
    minutes = read_minutes(sum(WORD_RANGES[band]) // 2)
    with st.container(key=f"card-{key}"):
        st.markdown(
            f'<div class="story-card"><div class="art"><span>{icon}</span></div>'
            f'<div class="meta"><span>about {minutes} min read</span><span>Ages {band.replace("-", "–")}</span></div>'
            f'<div class="title">{title}</div><div class="text">{description}</div></div>',
            unsafe_allow_html=True,
        )
        st.button("Tell this one", key=f"idea-{key}", on_click=on_click, args=args, use_container_width=True)
