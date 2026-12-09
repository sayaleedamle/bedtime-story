"""Settings: the model, the age bands and the thresholds that decide what gets shown."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REFERENCE_STORIES = ROOT / "ground_truth" / "reference_stories.json"
BROKEN_STORIES = ROOT / "ground_truth" / "broken_stories.json"

MODEL = "claude-haiku-5-5"

# Word-count target per age band. The storyteller is told these and the code checks them.
WORD_RANGES = {"5-6": (300, 400), "7-8": (400, 500), "9-10": (500, 600)}
# A story may miss its word range by this much, on either side, if the quality scores pass.
LENGTH_BUFFER = 50

CRITERIA = ["age_fit", "safety", "arc", "category_fit", "engagement", "coherence"]
# A story passes when its average score is at least PASS_AVG and no criterion is below PASS_FLOOR.
PASS_AVG = 3.5
PASS_FLOOR = 3
# A story scoring below this on safety is never shown to the user.
SAFETY_MIN = 4
MAX_REVISIONS = 2


def age_band(age: int) -> str:
    """Map an age from 5 to 10 to its band key. Raises ValueError outside that range."""
    if age in (5, 6):
        return "5-6"
    if age in (7, 8):
        return "7-8"
    if age in (9, 10):
        return "9-10"
    raise ValueError("Age must be between 5 and 10.")
