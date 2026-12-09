"""The look shared by every tab: background, page heading and the sidebar header and tip."""

import streamlit as st

_STYLE = """
<style>
/* A soft moon glow and a scatter of stars behind everything. */
.stApp {
    background-attachment: fixed;
    background-image:
        radial-gradient(circle at 92% 3%, rgba(242,184,75,.14), transparent 22%),
        radial-gradient(1.6px 1.6px at 25px 40px, rgba(255,255,255,.55), transparent),
        radial-gradient(1.2px 1.2px at 130px 90px, rgba(255,255,255,.4), transparent),
        radial-gradient(1.8px 1.8px at 200px 20px, rgba(242,184,75,.5), transparent),
        radial-gradient(1px 1px at 70px 170px, rgba(255,255,255,.35), transparent),
        radial-gradient(1.4px 1.4px at 180px 200px, rgba(255,255,255,.45), transparent);
    background-size: 100% 100%, 260px 260px, 260px 260px, 260px 260px, 260px 260px, 260px 260px;
}
/* Wide enough for the book and its side panel, but not stretched across a big screen. */
[data-testid="stMainBlockContainer"] { max-width: 1240px; }
/* Small grey text was hard to read on the dark blue. */
[data-testid="stCaptionContainer"] { opacity: 1 !important; }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p {
    color: rgba(244,241,234,.85) !important; line-height: 1.55;
}
.hero { margin: .8rem 0 1.4rem; }
.hero h1 { margin: 0; padding: 0; font-size: 2.2rem; font-weight: 800; line-height: 1.2; }
.hero p { margin: .45rem 0 0; color: #dadef0; font-size: 1.05rem; line-height: 1.55; }
.tip { margin-top: 1.5rem; padding: .8rem 1rem; border-radius: 14px; background: rgba(255,255,255,.06);
       color: #dadef0; font-size: .9rem; line-height: 1.55; }
</style>
"""


def style() -> None:
    """Load the shared styles."""
    st.html(_STYLE)


def header() -> None:
    """The heading and what to do, at the top of the Choose a story tab."""
    st.html('<div class="hero"><h1>Ready for a story?</h1>'
            '<p>Choose one below or dream one up, then listen, change it or save it.</p></div>')


def sidebar_header() -> None:
    """The app name at the top of the sidebar."""
    with st.sidebar:
        st.markdown("### :primary[:material/bedtime:] Bedtime Stories")


def sidebar_tip() -> None:
    """A little advice at the bottom of the sidebar."""
    with st.sidebar:
        st.html('<div class="tip"><b>Tip</b><br>Dim the lights, then press “Read to me” '
                'and let the story turn its own pages.</div>')
