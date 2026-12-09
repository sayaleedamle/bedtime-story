"""The "Judge revisions" tab: how each story was scored and revised."""

import streamlit as st

from bedtime.config import CRITERIA, PASS_AVG, PASS_FLOOR, SAFETY_MIN, WEIGHTS

from . import stamp

# What each criterion is called on the page. The code keeps the short names.
LABELS = {
    "age_fit": "Age-appropriate language",
    "safety": "Safety",
    "arc": "Beginning, middle and end",
    "category_fit": "Matches the theme",
    "engagement": "Keeps the child listening",
    "coherence": "Makes sense",
}
# Criteria from the most to the least important, so the biggest share is at the top.
ORDER = sorted(CRITERIA, key=lambda c: -WEIGHTS[c])
# The share of the score is shown beside each name, e.g. "Safety (38%)".
HEADER = "Category (% = weight)"
NAMES = [f"{LABELS[c]} ({WEIGHTS[c]:.0%})" for c in ORDER]


def _score(value: int) -> str:
    """A score with its mark on the right: ⚠️ when below the floor for a single criterion, otherwise ✅."""
    return f"**{value}** ⚠️" if value < PASS_FLOOR else f"{value} ✅"


def _average(value: float) -> str:
    """The average for the table, with its mark on the right."""
    return f"{value:.2f} ✅" if value >= PASS_AVG else f"**{value:.2f}** ❌"


def _result(passed: bool) -> str:
    """Pass or fail, with the mark on the right."""
    return "pass ✅" if passed else "**fail** ❌"


def _bold(reasons: list[str]) -> str:
    """The main reasons, each in bold."""
    return " ".join(f"**{r}**" for r in reasons)


def fail_reasons(result: dict) -> list[str]:
    """Why a judged draft did not pass, most important first. Empty when it passed."""
    reasons = []
    scores = result["scores"]
    if result.get("safe", True) is False:
        reasons.append(f"Safety scored {scores['safety']}, below the minimum of {SAFETY_MIN}, so it is never shown.")
    for c in ORDER:
        if scores[c] < PASS_FLOOR and c != "safety":
            reasons.append(f"{LABELS[c]} scored {scores[c]}, below the floor of {PASS_FLOOR}.")
    if result["avg"] < PASS_AVG:
        reasons.append(f"The weighted average is {result['avg']:.2f}, below {PASS_AVG}.")
    if not result.get("length_ok", True):
        reasons.append(f"The length is {result['words']} words, outside the range for this age.")
    return reasons


def render(rounds: list) -> None:
    """rounds: [(label, Story or None, message or None), ...], oldest first."""
    if not rounds:
        st.info("Ask for a story, and the judge's scores and revisions will appear here.")
        return
    st.info(
        f"**What counts as good:** each criterion is scored 1 to 5, and some count more than others. "
        f"The percentage beside each category is its weight, its share of the score (safety counts most) and comes from pairwise "
        f"comparisons of importance (AHP). A story passes when its **weighted average is "
        f"{PASS_AVG} or more**, no single score is below {PASS_FLOOR} and the length is in range. "
        f"An average below {PASS_AVG} is not considered good, so the story is revised. "
        f"A safety score below {SAFETY_MIN} is never shown."
    )
    for number, (label, story, message) in reversed(list(enumerate(rounds, 1))):
        with st.container(border=True):
            st.markdown(f"**{number}. {label}**")
            if story is None:
                st.warning(message)
            elif story.from_memory:
                st.caption(f"Written {stamp.when(story.created) or 'at an unknown time'}. Reused from memory, so nothing was judged again. These are its original scores.")
                result = story.result
                st.table({HEADER: NAMES, "score": [_score(result["scores"][c]) for c in ORDER],
                          "why": [_why_cell(result, c) for c in ORDER]})
                if not result["passed"]:
                    st.markdown("**Why it did not pass:** " + _bold(fail_reasons(result)))
            else:
                _drafts(story)


def _why_cell(result: dict, criterion: str) -> str:
    """The reason for the table, in bold when the score is below the floor."""
    text = _why(result, criterion)
    return f"**{text}**" if result["scores"][criterion] < PASS_FLOOR else text


def _why(result: dict, criterion: str) -> str:
    """The judge's reason for a score. Stories judged before reasons were added have none."""
    return result.get("reasons", {}).get(criterion, "Not recorded")


def _drafts(story) -> None:
    """Show each draft's scores, the judge's fixes and the draft text."""
    verdict = "passed" if story.result["passed"] else "did not pass"
    st.caption(f"{stamp.when(story.created) or 'Time not recorded'} · Age {story.age} · {story.category} · {len(story.drafts)} draft(s) · "
               f"showed draft {story.kept + 1}, which {verdict}")

    table = {HEADER: NAMES + [f"weighted average (good: {PASS_AVG} or more)", "words", "result"]}
    for i, (_, r) in enumerate(story.drafts):
        name = f"draft {i + 1}" + (" (shown)" if i == story.kept else "")
        table[name] = ([_score(r["scores"][c]) for c in ORDER]
                       + [_average(r["avg"]), str(r["words"]), _result(r["passed"])])
    # The reasons are for the draft that was shown; the other drafts' are in their sections below.
    table["why (shown draft)"] = [_why_cell(story.result, c) for c in ORDER] + ["", "", ""]
    st.table(table)
    for i, (_, r) in enumerate(story.drafts):
        reasons = fail_reasons(r)
        if reasons:
            st.markdown(f"**Why draft {i + 1} did not pass:** " + _bold(reasons))

    for i, (text, r) in enumerate(story.drafts):
        with st.expander(f"Draft {i + 1}: judge's reasons, fixes and text"):
            st.markdown("\n".join(f"- **{LABELS[c]}** {_score(r['scores'][c])}: {_why(r, c)}" for c in ORDER))
            st.markdown("**Fixes**")
            if r["fixes"]:
                st.markdown("\n".join(f"- {fix}" for fix in r["fixes"]))
            else:
                st.caption("No fixes suggested.")
            st.divider()
            if r["safe"]:
                st.markdown(text)
            else:
                st.caption("Text hidden: this draft did not pass the safety check.")
