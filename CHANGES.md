# Changes from the starting code

## Starting point

The assignment provided `README.md` and a short `main.py` that sent the user's request straight to OpenAI `gpt-3.5-turbo` and printed the reply.

It is now a storytelling system with a command-line version and a web app. Stories are routed by category, written for the child's age, scored by an LLM judge and revised before they are shown.

**Model:** the project uses `claude-haiku-5-5`, as the assignment email asked, although `README.md` says not to change the OpenAI model.

## 1. Story generation

- **Model switch** from OpenAI to the Anthropic SDK. The key is read from `.env`, which Git ignores.
- **Category router** with four categories, each with its own story arc: bedtime adventure, animal friend, everyday life lesson and silly/funny.
- **Age question** (5 to 10) with three bands and a target length for each:

  | Age | Words |
  |---|---|
  | 5–6 | 300–400 |
  | 7–8 | 400–500 |
  | 9–10 | 500–600 |

- **Dynamic prompts:** each request carries only the shared rules, one category arc, one age line and one example story.
- **Story tags:** only the text inside `<story>` tags is shown, so planning notes can't reach the reader.

## 2. LLM judge and revisions

- Scores six criteria from 1 to 5: age fit, safety, arc, category fit, engagement and coherence.
- Length is checked in code, with a 50-word allowance either side.
- A story passes with an average of at least 3.5, no score below 3 and an acceptable length.
- A failing story is revised using the judge's fixes, up to two times, and the best draft is kept.
- A story scoring below 4 on safety is never shown.

## 3. Reference stories and evaluation

- **Public-domain stories were tried first** and mostly failed the judge. Some excerpts had also been cut off mid-plot.
- **Replacements:** four reference stories and four deliberately broken copies, drafted by AI, then reviewed and approved by hand.
- **Judge test** (`evals/calibrate.py`), three runs per story.
- **Token comparison** (`evals/compare_tokens.py`) against one prompt holding every arc, age band and example.

Latest results:

| Check | Result |
|---|---|
| Reference stories pass | 4 of 4, in all runs |
| Broken copies fail (missing ending, hard words, frightening, wrong category) | 4 of 4, in all runs |
| Input tokens saved by dynamic prompts, over 10 sample requests | 71.4% |

## 4. User changes and safety

- The reader can ask for changes, such as "make it funnier".
- Each requested change is screened first. An unsuitable one is refused and the story stays as it was.
- The changed story goes through the judge again.

## 5. Web app (Streamlit)

**Layout**
- Three tabs: **Choose a story**, **Your story** and **Judge revisions**. Choosing a story switches to it automatically.
- A night-time colour theme.

**Choosing**
- Themed idea cards that change with the child's age (48 ideas), each showing an age badge and description.
- A free-text box for the reader's own idea.

**Reading**
- A flip book with a cover, short pages and a page-turn animation.
- "Read to me" uses the browser's voice, highlights each sentence and turns the pages.
- A question box for asking about the story, with short answers suited to the child's age. Unrelated or unsuitable questions are declined.
- Export to PDF, Word or text from one menu.
- A box for requesting changes.

**Looking back**
- **Judge revisions** shows each draft's scores and suggested fixes.
- A side panel lists the last 10 stories read.

## 6. Memory, feedback and analytics

All of this stays on the local computer, in `data/`, which Git ignores.

| What | Where | Used for |
|---|---|---|
| Stories that passed the judge | `data/story_log.jsonl` | Offering a saved story for a similar request |
| Likes and dislikes, with the story title | `data/feedback.jsonl` | Disliked stories are not offered again |
| Time each story was open, and time taken to write it | `data/analytics.db`, table `visits` | Later analysis |
| Text of stories read | `data/analytics.db`, table `read_stories` | The "recently read" panel |

## 7. Code organisation

```
app.py            web app entry point
main.py           command-line version
bedtime/          story logic: prompts, pipeline, judge, memory, history, analytics
ui/               one module per part of the web page
evals/            judge test and token comparison
ground_truth/     reference and broken stories
```

Every function has a description.

## 8. Problems found and fixed

| Problem | Fix |
|---|---|
| The model sometimes returned no story, because thinking used up the output limit | Turned thinking off for the storyteller, router and change screen |
| A failing draft could be returned instead of a passing one | Corrected how drafts are ranked |
| An unsafe change request silently produced a rewritten story | Added a screen before any change |
| The storyteller's planning notes appeared on screen, and the judge passed the story | Keep only the text inside `<story>` tags |
| The book returned to its cover after switching tabs | The browser now remembers the page |

## Known limitations

- **The judge can miss faults.** It gave high scores to a story with planning notes at the top, so format problems need checks in code.
- **Wrong-category stories** sometimes passed the judge in earlier runs. The rubric was tightened after seeing this, and the same test story was used to check it.
- **The evaluation set is small** and AI-drafted.
- **Answers to questions** are filtered only by the answering model, with no separate judge.
- **Requested changes** can alter more of the story than asked.
- **Memory matches words, not meaning**, and saves only the first version of a story.
- **The command-line version** doesn't use memory, history, feedback or the timer.
- **Reading time** measures how long a story was open, not whether anyone was reading.
- **PDF export** drops emoji and non-Latin characters.

## Running it

```bash
pip install -r requirements.txt
# put ANTHROPIC_API_KEY=... in a .env file

streamlit run app.py              # web app
python main.py                    # command line
python -m evals.calibrate         # judge test
python -m evals.compare_tokens    # token comparison
```

## Still to do

- The block diagram the assignment requires.
- The note at the top of `main.py` on what to build with two more hours.
