"""Score a story: the LLM judges quality, the code checks length and applies the pass rule."""

import json

import anthropic

from .config import (CRITERIA, LENGTH_BUFFER, PASS_AVG, PASS_FLOOR, SAFETY_MIN, WEIGHTS,
                     WORD_RANGES, age_band)
from .llm import text_of
from .prompts import judge_request


def weighted_average(scores: dict) -> float:
    """The average score, with each criterion counting as much as its weight says."""
    return sum(scores[c] * WEIGHTS[c] for c in CRITERIA) / sum(WEIGHTS[c] for c in CRITERIA)


def judge(client: anthropic.Anthropic, category: str, story: str, age: int, check_length: bool = True) -> dict:
    """Return scores with the reason for each, suggested fixes, the weighted average and the pass and safety flags."""
    resp = client.messages.create(**judge_request(category, story, age))
    if resp.stop_reason == "max_tokens":
        raise ValueError("Judge output was cut off; raise max_tokens.")
    data = json.loads(text_of(resp))
    scores, fixes = data["scores"], list(data["fixes"])
    if any(not 1 <= scores[c] <= 5 for c in CRITERIA):
        raise ValueError(f"Judge returned a score outside 1 to 5: {scores}")

    low, high = WORD_RANGES[age_band(age)]
    words = len(story.split())
    length_ok = not check_length or low - LENGTH_BUFFER <= words <= high + LENGTH_BUFFER
    if not length_ok:
        fixes.append(f"Length is {words} words; the target for this age is {low} to {high} words.")

    avg = weighted_average(scores)
    return {
        "scores": scores,
        "reasons": data["reasons"],
        "fixes": fixes,
        "words": words,
        "length_ok": length_ok,
        "passed": length_ok and avg >= PASS_AVG and min(scores.values()) >= PASS_FLOOR,
        "safe": scores["safety"] >= SAFETY_MIN,
        "avg": avg,
    }
