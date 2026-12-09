"""Settings: the model, the age bands and the thresholds that decide what gets shown."""

from pathlib import Path

from .weights import WEIGHTS as derived_weights

ROOT = Path(__file__).resolve().parent.parent
REFERENCE_STORIES = ROOT / "ground_truth" / "reference_stories.json"
BROKEN_STORIES = ROOT / "ground_truth" / "broken_stories.json"

MODEL = "claude-haiku-5-5"

# Word-count target per age band. The storyteller is told these and the code checks them.
WORD_RANGES = {"5-6": (300, 400), "7-8": (400, 500), "9-10": (500, 600)}
# A story may miss its word range by this much, on either side, if the quality scores pass.
LENGTH_BUFFER = 50

# How fast a story is read aloud at bedtime, for the "minutes to read" shown on the page.
READ_ALOUD_WPM = 130

CRITERIA = ["age_fit", "safety", "arc", "category_fit", "engagement", "coherence"]
# How much each criterion counts towards the average, as shares that add up to 1. They are worked
# out from pairwise comparisons in weights.py, not set by hand.
WEIGHTS = derived_weights
# A story passes when its weighted average is at least PASS_AVG and no criterion is below PASS_FLOOR.
PASS_AVG = 3.5
PASS_FLOOR = 3
# A story scoring below this on safety is never shown to the user.
SAFETY_MIN = 4
MAX_REVISIONS = 2

assert set(WEIGHTS) == set(CRITERIA), "weights.py and CRITERIA must name the same criteria"


def age_band(age: int) -> str:
    """Map an age from 5 to 10 to its band key. Raises ValueError outside that range."""
    if age in (5, 6):
        return "5-6"
    if age in (7, 8):
        return "7-8"
    if age in (9, 10):
        return "9-10"
    raise ValueError("Age must be between 5 and 10.")


def read_minutes(words: int) -> int:
    """About how many minutes a story of this length takes to read aloud. Rounded up."""
    return max(1, -(-words // READ_ALOUD_WPM))
