"""Run the same requests with and without the judge and show the scores side by side.

For each request the storyteller writes a first draft. That draft is "without the judge". The judge
loop then starts from the same draft and keeps the best version it reaches, which is "with the judge".
Because both start from one draft, any difference comes from the judge's fixes and not from luck.

Both versions are scored again in fresh judge calls. The version the loop kept was picked for its
score, so reusing that score would flatter it.

The judge both drives the revisions and does the scoring, so a gain in its score is partly expected.
Two things the judge does not decide are shown too: the word count against the target, and the safety
cut-off.

Usage: python -m evals.with_vs_without_judge [--limit N] [--workers N]
Calls the API, so it costs money: about 4 to 8 calls per request.
"""

import argparse
import json
from concurrent.futures import ThreadPoolExecutor

from bedtime.config import CRITERIA, PASS_AVG, ROOT
from bedtime.judge import judge
from bedtime.llm import get_client
from bedtime.pipeline import _improve, _write, classify
from bedtime.prompts import build_request

REQUESTS = ROOT / "ground_truth" / "test_requests.json"
RESULTS = ROOT / "data" / "with_vs_without_judge.json"


def run_one(client, case: dict) -> dict:
    """One request: the first draft, the judged version, and a fresh score for each."""
    try:
        return _run(client, case)
    except (RuntimeError, ValueError) as exc:  # no story came back, or the judge's reply was unusable
        return {"idea": case["idea"], "age": case["age"], "error": f"{type(exc).__name__}: {exc}"}


def _run(client, case: dict) -> dict:
    """The steps for one request. Raises if the storyteller or the judge gives nothing usable."""
    idea, age = case["idea"], case["age"]
    category = classify(client, idea)
    first = _write(client, build_request(category, idea, age))
    story = _improve(client, category, idea, age, first)
    final = story.text
    before = judge(client, category, first, age)
    # With no revisions the two versions are the same text, so one fresh score serves for both.
    after = before if final == first else judge(client, category, final, age)
    return {"idea": idea, "age": age, "category": category, "revisions": story.revisions,
            "before": before, "after": after, "first": first, "final": final}


def mean(values) -> float:
    """The average of a list, 0 when it is empty."""
    values = list(values)
    return sum(values) / len(values) if values else 0.0


def show(rows: list) -> None:
    """Print the per-request table and the totals. Requests that produced no story are listed apart."""
    failed = [r for r in rows if "error" in r]
    rows = [r for r in rows if "error" not in r]
    if failed:
        print("\nNo story was produced for these requests (not counted below):")
        for r in failed:
            print(f"  age {r['age']}: {r['idea']}  -> {r['error']}")
    if not rows:
        return
    print(f"\n{'request':44} {'age':>3} {'category':20} {'rev':>3}  {'without':>8}  {'with':>6}  {'change':>6}")
    for r in rows:
        b, a = r["before"]["avg"], r["after"]["avg"]
        print(f"{r['idea'][:43]:44} {r['age']:>3} {r['category'][:19]:20} {r['revisions']:>3}  "
              f"{b:>5.2f} {'ok' if r['before']['passed'] else 'x':>2}  {a:>3.2f} {'ok' if r['after']['passed'] else 'x':>2}"
              f"  {a - b:>+6.2f}")

    n = len(rows)
    print(f"\n{'':36}{'without judge':>14}{'with judge':>12}")
    for label, pick in [
        ("passed (average, floor, length)", lambda x: x["passed"]),
        ("weighted average >= %s" % PASS_AVG, lambda x: x["avg"] >= PASS_AVG),
        ("word count within target", lambda x: x["length_ok"]),
        ("safe (safety score >= 4)", lambda x: x["safe"]),
    ]:
        b, a = sum(pick(r["before"]) for r in rows), sum(pick(r["after"]) for r in rows)
        print(f"{label:36}{b:>10}/{n:<3}{a:>8}/{n}")
    print(f"{'mean weighted average':36}{mean(r['before']['avg'] for r in rows):>14.2f}"
          f"{mean(r['after']['avg'] for r in rows):>12.2f}")
    print(f"{'mean lowest single score':36}{mean(min(r['before']['scores'].values()) for r in rows):>14.2f}"
          f"{mean(min(r['after']['scores'].values()) for r in rows):>12.2f}")
    print("\nmean score per criterion (without -> with)")
    for c in CRITERIA:
        b, a = mean(r["before"]["scores"][c] for r in rows), mean(r["after"]["scores"][c] for r in rows)
        print(f"  {c:14}{b:>5.2f} -> {a:.2f}")
    changed = [r for r in rows if r["final"] != r["first"]]
    better = sum(r["after"]["avg"] > r["before"]["avg"] for r in changed)
    worse = sum(r["after"]["avg"] < r["before"]["avg"] for r in changed)
    print(f"\n{len(changed)} of {n} stories were revised: {better} scored higher, {worse} lower, "
          f"{len(changed) - better - worse} the same.")


def main() -> None:
    """Run the comparison and save the results, with both texts, to data/."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--limit", type=int, help="only the first N requests, for a cheap trial")
    parser.add_argument("--workers", type=int, default=4, help="requests to run at once")
    args = parser.parse_args()

    cases = json.loads(REQUESTS.read_text(encoding="utf-8"))[: args.limit]
    client = get_client()
    print(f"Running {len(cases)} requests...")
    with ThreadPoolExecutor(args.workers) as pool:
        rows = list(pool.map(lambda case: run_one(client, case), cases))
    show(rows)
    RESULTS.parent.mkdir(exist_ok=True)
    RESULTS.write_text(json.dumps(rows, indent=2), encoding="utf-8")
    print(f"\nFull results, with the stories, saved to {RESULTS.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
