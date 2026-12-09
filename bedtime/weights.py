"""Where the judge's score weights come from: a pairwise comparison method (AHP).

Instead of picking weights by hand, each pair of criteria is compared once: "how much more
important is the first than the second for a bedtime story?" The answers are on the usual 1 to 9
scale (1 = equally important, 3 = moderately more, 5 = strongly more, 9 = extremely more).
The weights are worked out from those answers, and a consistency check flags contradictory ones
(for example, A much more important than B, B much more than C, but C more than A).

To change the weighting, change an answer in JUDGEMENTS. Nothing else needs editing.
"""

from math import prod

# Safety is the one thing a bedtime story can't get wrong; age fit is the core of the task;
# arc and coherence make it a good story; engagement and fit to the theme are nice to have.
CRITERIA_ORDER = ["safety", "age_fit", "arc", "coherence", "engagement", "category_fit"]

# (more important, less important): how many times as important the first is.
JUDGEMENTS = {
    ("safety", "age_fit"): 2,
    ("safety", "arc"): 3,
    ("safety", "coherence"): 3,
    ("safety", "engagement"): 5,
    ("safety", "category_fit"): 5,
    ("age_fit", "arc"): 2,
    ("age_fit", "coherence"): 2,
    ("age_fit", "engagement"): 3,
    ("age_fit", "category_fit"): 4,
    ("arc", "coherence"): 1,
    ("arc", "engagement"): 2,
    ("arc", "category_fit"): 3,  # theme fit overlaps with arc, so arc counts for more
    ("coherence", "engagement"): 2,
    ("coherence", "category_fit"): 2,
    ("engagement", "category_fit"): 1,
}

# Average consistency of a random matrix of each size (from Saaty). Used for the check below.
RANDOM_INDEX = {3: 0.58, 4: 0.90, 5: 1.12, 6: 1.24, 7: 1.32}
MAX_INCONSISTENCY = 0.10  # the usual limit: above this, the answers contradict each other too much


def matrix() -> list:
    """The full comparison table: row i against column j, with the reverse answers filled in."""
    index = {name: i for i, name in enumerate(CRITERIA_ORDER)}
    table = [[1.0] * len(index) for _ in index]
    for (first, second), times in JUDGEMENTS.items():
        table[index[first]][index[second]] = float(times)
        table[index[second]][index[first]] = 1 / times
    return table


def derive_weights() -> dict:
    """Weights that add up to 1: each row's geometric mean, then scaled to a total of 1."""
    table = matrix()
    means = [prod(row) ** (1 / len(row)) for row in table]
    return {name: mean / sum(means) for name, mean in zip(CRITERIA_ORDER, means)}


def inconsistency() -> float:
    """How contradictory the answers are: 0 is perfectly consistent, and above 0.10 is too much."""
    table, weights = matrix(), list(derive_weights().values())
    n = len(table)
    # If the answers were consistent, row i times the weights would equal n times weight i.
    largest = sum(sum(table[i][j] * weights[j] for j in range(n)) / weights[i] for i in range(n)) / n
    return ((largest - n) / (n - 1)) / RANDOM_INDEX[n]


WEIGHTS = derive_weights()
if inconsistency() > MAX_INCONSISTENCY:
    raise ValueError(f"The pairwise answers in weights.py contradict each other ({inconsistency():.2f}).")
