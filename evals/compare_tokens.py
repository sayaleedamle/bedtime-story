"""Compare input tokens: single big prompt vs dynamic per-category prompt.

Uses messages.count_tokens, so no story is generated. Categories are given
directly so the comparison does not spend classifier calls.
"""

import anthropic

from bedtime.config import MODEL
from bedtime.llm import get_client
from bedtime.prompts import (AGE_BANDS, CATEGORIES, SHARED_SYSTEM, STORIES,
                             build_request, story_text)

SAMPLES = [
    ("A bunny goes to find a carrot in the garden", "bedtime_adventure"),
    ("A little boat that gets lost at night", "bedtime_adventure"),
    ("A fox and a rabbit who become best friends", "animal_friend"),
    ("A lonely owl who needs a friend in the forest", "animal_friend"),
    ("A kid who forgets to share their snacks", "everyday_life_lesson"),
    ("A girl who wants to tell a lie about her homework", "everyday_life_lesson"),
    ("A duck who tries to hatch a chicken's eggs", "silly_funny"),
    ("A dog who thinks it can fly", "silly_funny"),
    ("A bear who wants to be a dancer", "silly_funny"),
    ("A cat who wants to learn to swim", "bedtime_adventure"),
]
# One age per sample, spread across the bands.
AGES = [5, 6, 7, 8, 9, 10, 5, 7, 9, 8]


def build_single_prompt_request(request: str) -> dict:
    """Baseline for comparison: every category arc, every age band and every example story in one prompt."""
    all_arcs = "\n".join(f"{name}: {arc}" for name, arc in CATEGORIES.items())
    all_bands = "\n".join(AGE_BANDS.values())
    all_examples = "\n\n".join(
        story_text(story) for group in STORIES.values() for story in group
    )
    system = (
        f"{SHARED_SYSTEM}\n{all_arcs}\n\n{all_bands}\n\nExample stories:\n\n{all_examples}"
    )
    return {
        "model": MODEL,
        "max_tokens": 1000,
        "system": system,
        "messages": [{"role": "user", "content": request}],
    }


def count(client: anthropic.Anthropic, req: dict) -> int:
    """Input tokens a request would use, without running it."""
    kwargs = {k: req[k] for k in ("model", "system", "messages")}
    return client.messages.count_tokens(**kwargs).input_tokens


def main():
    """Print input tokens for one large prompt against the dynamic prompts."""
    client = get_client()

    print(f"{'request':50} {'single':>8} {'dynamic':>8} {'saved':>7}")
    total_single = total_dynamic = 0
    for (request, category), age in zip(SAMPLES, AGES):
        single = count(client, build_single_prompt_request(request))
        dynamic = count(client, build_request(category, request, age))
        total_single += single
        total_dynamic += dynamic
        print(f"{request[:50]:50} {single:>8} {dynamic:>8} {single - dynamic:>7}")

    saved = total_single - total_dynamic
    pct = 100 * saved / total_single
    print(f"{'TOTAL':50} {total_single:>8} {total_dynamic:>8} {saved:>7}  ({pct:.1f}% fewer)")


if __name__ == "__main__":
    main()
