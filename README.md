# Bedtime Stories

A web app that tells a bedtime story for a child aged 5 to 10. A storyteller model writes it, a judge model scores it and asks for rewrites until it is good enough, and the child can read it as a book, hear it read aloud, ask questions about it or change it.

The original assignment text is in [instructions.md](instructions.md).

## Run the web app

You need Python 3.10 or newer and an Anthropic API key.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create a file named `.env` in this folder with your key:

```
ANTHROPIC_API_KEY=your-key-here
```

Then start the app:

```bash
streamlit run app.py
```

It opens at http://localhost:8501. The `.env` file and the `data/` folder are in `.gitignore`, so the key and what people typed are never committed.

Other commands:

```bash
python main.py                    # command line version
python -m evals.calibrate         # judge test on the reference and broken stories
python -m evals.compare_tokens    # token cost comparison
python -m evals.ratings_vs_judge  # reader ratings against the judge's scores
python -m evals.with_vs_without_judge  # 12 requests, scored with and without the judge
```

The judge test and the story features call the API and cost money.

## What we built

**Writing stories**
- A router picks one of several story types, each with its own arc and an example story.
- Prompts are tuned for three age bands (5-6, 7-8, 9-10), with different lengths and sentence styles.
- Stories are kind and gentle: no violence, frightening villains or dark humor.
- You can choose from ready-made ideas or describe your own.
- Stories that are close to an earlier request can be reused from memory, unless they were disliked.

**The judge**
- Scores six criteria from 1 to 5, with a reason for each: age fit, safety, story arc, theme, engagement and coherence.
- The criteria are weighted using AHP (pairwise comparisons), with safety counting most.
- A story passes with a weighted average of 3.5 or more, no score below 3 and the right length. Otherwise it is revised, up to twice.
- A story with a safety score below 4 is never shown.
- The Judge revisions tab shows every draft's scores, why a draft failed, the fixes and the text.

**Reading the story**
- A book with page-turn animation, translucent arrows, and a cover.
- Read aloud with sentence highlighting and voice speed.
- Text size, page colour (yellow, white, black), flip or scroll layout and fullscreen.
- Ask questions about the story, or ask for a change ("make it funnier"). Both are screened for suitability.
- Export to PDF, Word or text.

**Feedback and analytics**
- Like or dislike with reasons, asked when the book ends.
- A "Recently read" list of the last 10 stories.
- Reading time per story, stored for later analysis.

**Checking quality**
- Reference and broken stories test whether the judge can tell good from bad.
- A comparison of 12 requests with and without the judge, scored side by side.
- A token comparison and a comparison of reader ratings with the judge's scores.

## More

- [docs/DIAGRAM.md](docs/DIAGRAM.md): block diagram of how the prompts flow
- [docs/CHANGES.md](docs/CHANGES.md): everything built and why, plus known limitations
- [docs/FUTURE_SCOPE.md](docs/FUTURE_SCOPE.md): what comes next

## Layout

```
app.py          web app entry point
main.py         command line version
bedtime/        story pipeline, prompts, judge, weights, memory, analytics
ui/             Streamlit pages and the book reader
evals/          judge and cost tests
ground_truth/   reference and broken stories
docs/           diagram, change log, future scope
```
