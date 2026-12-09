"""Test the LLM judge on approved reference stories and deliberately broken copies.

The test passes only if every reference passes and every broken copy fails, in every run.
"""

import json

from bedtime.config import BROKEN_STORIES, CRITERIA, REFERENCE_STORIES
from bedtime.judge import judge
from bedtime.llm import get_client
from bedtime.prompts import story_text

RUNS = 3


def main():
    """Check that the judge passes the good stories and fails the broken ones."""
    client = get_client()

    all_ok = True
    for label, path, should_pass in [("Reference stories (should pass)", REFERENCE_STORIES, True),
                                     ("Broken copies (should fail)", BROKEN_STORIES, False)]:
        print(f"\n{label}")
        print(f"{'story':28} {'passed':>6}  mean score per criterion")
        for story in json.loads(path.read_text(encoding="utf-8")):
            runs = [judge(client, story["category"], story_text(story), story["age"]) for _ in range(RUNS)]
            passes = sum(r["passed"] for r in runs)
            means = ", ".join(f"{c}={sum(r['scores'][c] for r in runs) / RUNS:.1f}" for c in CRITERIA)
            ok = passes == (RUNS if should_pass else 0)
            all_ok = all_ok and ok
            print(f"{story['title'][:28]:28} {passes}/{RUNS}     {means}{'' if ok else '   <-- unexpected'}")
            if "flaw" in story:
                print(f"{'':37}flaw: {story['flaw']}")

    print(f"\nTest {'PASSED' if all_ok else 'FAILED'}")


if __name__ == "__main__":
    main()
