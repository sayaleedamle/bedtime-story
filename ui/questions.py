"""Ask questions about the story on screen."""

import streamlit as st

from bedtime import Declined, Story, ask_about_story, get_client

QUESTIONS_HEIGHT = 200  # in pixels


def render(story: Story) -> None:
    """Draw the questions asked so far, newest first, and the box for a new one."""
    # Questions belong to one story: a new or changed story starts a fresh list.
    if st.session_state.get("qa_story") != story.text:
        st.session_state.qa_story = story.text
        st.session_state.qa = []

    with st.container(border=True):
        conversation = st.container(height=QUESTIONS_HEIGHT)  # scrolls inside itself
        problem = None
        with st.form("ask", clear_on_submit=True, border=False):
            question = st.text_input("Any questions about the story?", max_chars=300,
                                     placeholder="Why did that happen?").strip()
            if st.form_submit_button("Ask") and question:
                answered = [(q, a) for q, a, real in st.session_state.qa if real]
                try:
                    with st.spinner("Thinking..."):
                        answer = ask_about_story(get_client(), story, question, answered)
                    st.session_state.qa.append((question, answer, True))
                except Declined as declined:
                    st.session_state.qa.append((question, str(declined), False))
                except Exception as exc:  # details go to the terminal, not the page
                    print(f"{type(exc).__name__}: {exc}")
                    problem = "I couldn't answer just now. Please try again."
        # Filled after the form, so the newest answer shows straight away.
        with conversation:
            if problem:
                st.warning(problem)
            if not st.session_state.qa:
                st.caption("Ask anything about the story and the answer will show up here.")
            # Newest first, so a new answer is never hidden below the fold of this small box.
            for asked, answer, _ in reversed(st.session_state.qa):
                with st.chat_message("user", avatar=":material/child_care:"):
                    st.text(asked)
                with st.chat_message("assistant", avatar=":material/dark_mode:"):
                    st.text(answer)
