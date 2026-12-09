"""Compare what readers said about stories with what the judge scored.

Run: python -m evals.ratings_vs_judge

If the judge is any good, liked stories should score higher than disliked ones. Stories the
judge passed but a reader disliked point at something the judge misses.
"""

import json
import sqlite3
from contextlib import closing

from bedtime import analytics, memory
from bedtime.config import CRITERIA, WORD_RANGES, age_band

# The judge score that should explain each reason. "Too long" is checked against the word count.
REASON_CRITERION = {"Too scary": "safety", "Boring": "engagement", "Hard words": "age_fit"}
FEW = 5  # fewer stories than this in a group is too few to read much into


def load() -> list:
    """Every rated story that the judge also scored, with the reader's reasons."""
    latest = {}
    for entry in memory._read(memory._feedback_path()):  # later entries replace earlier ones
        latest[entry["story_id"]] = entry
    if not latest or not analytics.DB_PATH.exists():
        return []
    with closing(sqlite3.connect(analytics.DB_PATH)) as db:
        stories = {row[0]: row[1:] for row in db.execute(
            "SELECT story_id, text, age, result FROM read_stories")}
    rows = []
    for story_id, entry in latest.items():
        if entry["rating"] is None or story_id not in stories:
            continue
        text, age, result = stories[story_id]
        rows.append({"title": entry["title"], "liked": entry["rating"] == "like",
                     "reasons": entry.get("reasons", []), "result": json.loads(result),
                     "words": len(text.split()), "age": age})
    return rows


def mean(values: list) -> float:
    """Average, or 0 for an empty list."""
    return sum(values) / len(values) if values else 0.0


def report(rows: list) -> str:
    """The comparison as text."""
    liked = [r for r in rows if r["liked"]]
    disliked = [r for r in rows if not r["liked"]]
    out = [f"Rated stories that the judge also scored: {len(rows)} ({len(liked)} liked, {len(disliked)} disliked)"]
    if min(len(liked), len(disliked)) < FEW:
        out.append(f"Fewer than {FEW} in a group, so treat the numbers below as a first look only.")

    out += ["", f"{'judge score':14} {'liked':>7} {'disliked':>9} {'gap':>6}"]
    for name in CRITERIA + ["avg"]:  # avg is the weighted average the judge used at the time
        a = mean([r["result"]["avg"] if name == "avg" else r["result"]["scores"][name] for r in liked])
        b = mean([r["result"]["avg"] if name == "avg" else r["result"]["scores"][name] for r in disliked])
        out.append(f"{name:14} {a:7.2f} {b:9.2f} {a - b:+6.2f}")

    passed = [r for r in disliked if r["result"]["passed"]]
    out += ["", f"Disliked although the judge passed them: {len(passed)} of {len(disliked)}"]
    out += [f"  - {r['title']}: {', '.join(r['reasons']) or 'no reason given'}" for r in passed]

    out += ["", "Does each reason match the judge's score for it? (a lower score than liked stories means yes)"]
    for reason in ["Too long", "Too scary", "Boring", "Hard words"]:
        group = [r for r in disliked if reason in r["reasons"]]
        if not group:
            continue
        if reason == "Too long":
            over = mean([r["words"] - WORD_RANGES[age_band(r["age"])][1] for r in group])
            out.append(f"  {reason:11} n={len(group)}: {over:+.0f} words past the top of the target range on average")
            continue
        criterion = REASON_CRITERION[reason]
        score = lambda r: r["result"]["scores"][criterion]
        out.append(f"  {reason:11} n={len(group)}: {criterion} {mean([score(r) for r in group]):.2f} "
                   f"vs {mean([score(r) for r in liked]):.2f} for liked stories")
    return "\n".join(out)


def main():
    """Print the comparison for the stories read so far."""
    rows = load()
    print(report(rows) if rows else "No rated stories with judge scores yet. Read and rate a few first.")


if __name__ == "__main__":
    main()
