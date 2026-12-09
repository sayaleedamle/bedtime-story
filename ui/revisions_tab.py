"""The "Judge revisions" tab: how each story was scored and revised."""

import streamlit as st

from bedtime.config import CRITERIA


def render(rounds: list) -> None:
    """rounds: [(label, Story or None, message or None), ...], oldest first."""
    if not rounds:
        st.info("Ask for a story, and the judge's scores and revisions will appear here.")
        return
    for number, (label, story, message) in reversed(list(enumerate(rounds, 1))):
        with st.container(border=True):
            st.markdown(f"**{number}. {label}**")
            if story is None:
                st.warning(message)
            elif story.from_memory:
                st.caption("Reused from memory, so nothing was judged again. These are its original scores.")
                st.table({"criterion": CRITERIA, "score": [story.result["scores"][c] for c in CRITERIA]})
            else:
                _drafts(story)


def _drafts(story) -> None:
    """Show each draft's scores, the judge's fixes and the draft text."""
    verdict = "passed" if story.result["passed"] else "did not pass"
    st.caption(f"Age {story.age} · {story.category} · {len(story.drafts)} draft(s) · "
               f"showed draft {story.kept + 1}, which {verdict}")

    table = {"": CRITERIA + ["average", "words", "result"]}
    for i, (_, r) in enumerate(story.drafts):
        name = f"draft {i + 1}" + (" (shown)" if i == story.kept else "")
        table[name] = ([str(r["scores"][c]) for c in CRITERIA]
                       + [f"{r['avg']:.2f}", str(r["words"]), "✅ pass" if r["passed"] else "❌ fail"])
    st.table(table)

    for i, (text, r) in enumerate(story.drafts):
        with st.expander(f"Draft {i + 1}: judge's fixes and text"):
            if r["fixes"]:
                st.markdown("\n".join(f"- {fix}" for fix in r["fixes"]))
            else:
                st.caption("No fixes suggested.")
            st.divider()
            if r["safe"]:
                st.markdown(text)
            else:
                st.caption("Text hidden: this draft did not pass the safety check.")
