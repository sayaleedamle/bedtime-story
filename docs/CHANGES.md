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
- The criteria are weighted, with the weights worked out from pairwise comparisons of importance (AHP, in `bedtime/weights.py`), not set by hand: safety 38%, age fit 23%, arc 14%, coherence 13%, engagement 7%, theme fit 6%. The method checks its own consistency.
- Gives a one-sentence reason for each score, before the score, and the **Judge revisions** tab shows it in a **Why** column.
- Length is checked in code, with a 50-word allowance either side.
- A story passes with a weighted average of at least 3.5, no score below 3 and an acceptable length.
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

**Layout and look**
- Nunito font (kept in `static/fonts`), a starry night background, a heading at the top of the page, the app name at the top of the sidebar, and one icon set.
- Gold marks only the active state; the cards are neutral, and secondary text is lighter and more widely spaced.
- While a story is written, the page shows each step: choosing the theme, writing, checking and polishing.
- Three tabs: **Choose a story**, **Your story** and **Judge revisions**. Choosing a story switches to it automatically.
- A night-time colour theme.

**Choosing**
- Themed idea cards that change with the child's age (48 ideas). Each has a picture on its theme's gradient, how long it takes to read, the age and a button in the theme's colour.
- Two buttons, **Pick a story** and **Make your own**, switch between the cards and a free-text box for the reader's own idea.

**Reading**
- A flip book with a cover and short pages. Pages turn from the spine with a shadow, and the animation is skipped for readers who prefer reduced motion.
- "Read to me" uses the browser's voice, highlights each sentence and turns the pages.
- The questions and the change box sit in a column beside the book, so nothing needs scrolling to. The question box scrolls inside itself, newest answer first.
- A question box for asking about the story, with short answers suited to the child's age. Unrelated or unsuitable questions are declined.
- Export to PDF, Word or text from one menu.
- A box for requesting changes.
- A like or dislike under the book. A dislike asks why (too long, too scary, boring, hard words), and a popup asks for a rating when the last page is reached. Ratings are optional.

**Looking back**
- **Judge revisions** shows each draft's scores, the reasons and suggested fixes, with plain-language criterion names and a note on what counts as good (an average of 3.5 or more).
- A side panel lists the last 10 stories read.

## 6. Memory, feedback and analytics

All of this stays on the local computer, in `data/`, which Git ignores.

| What | Where | Used for |
|---|---|---|
| Stories that passed the judge | `data/story_log.jsonl` | Offering a saved story for a similar request |
| Likes and dislikes, with the story title and the reasons for a dislike | `data/feedback.jsonl` | Disliked stories are not offered again; compared with the judge's scores |
| Time each story was open, and time taken to write it | `data/analytics.db`, table `visits` | Later analysis |
| Text of stories read | `data/analytics.db`, table `read_stories` | The "recently read" panel |

### Reader controls

The book (`ui/book.html`, loaded by `ui/book.py`) has a settings panel and a fullscreen button. Settings are remembered in the browser.

- **Voice speed**, 0.6× to 1.4×.
- **Text size** changes the story text only (there is no zoom control).
- **Reading layout:** flip pages or one scrolling page. Scroll mode keeps the spoken sentence in view and shows the end popup at the bottom.
- **Page colour:** yellow, white or black.
- **Fullscreen** for the book.
- **Fullscreen** keeps the page book-shaped (about 4:3) and centred. The text scales with the screen and starts at 140%, separate from the normal view's size.
- **Translucent arrows** sit on the left and right edges of the page to turn it. They are hidden on the cover/last page as appropriate and in Scroll layout.
- The export button now sits beside the like/dislike buttons.
- `ui/book.py` reads `book.html` on every call. Streamlit only reloads `.py` files, so a cached copy kept showing the old book until the app was restarted.

Ideas not built yet are in [FUTURE_SCOPE.md](FUTURE_SCOPE.md).

### Evaluation harness

`python -m evals.with_vs_without_judge` runs 12 requests from `ground_truth/test_requests.json` (ages 5 to 10, including two that ask for scary or dark stories). For each, the storyteller's first draft is "without the judge" and the best version from the judge loop is "with the judge". Both start from the same draft, so a difference comes from the judge's fixes. Both are re-scored in fresh judge calls, because the kept draft was chosen for its score. It prints a table per request, pass rates, mean scores per criterion, and word-count and safety checks the judge does not decide. Results are saved to `data/`. Caveat: the judge drives the revisions and also does the scoring, so some gain is expected. 

First run (12 requests, 11 produced a story):

| | without judge | with judge |
|---|---|---|
| passed | 8 of 11 | 10 of 11 |
| word count in range | 9 of 11 | 11 of 11 |
| mean weighted average | 4.47 | 4.51 |
| mean lowest single score | 3.45 | 3.64 |

- Most of the gain is length: the judge's length check caught two stories outside the word range and the revisions fixed them. The weighted average barely moved because first drafts already scored high.
- The largest gain was a silly dragon story whose "matches the theme" score went from 2 to a pass (+0.52).
- One story (a talking teapot, theme score 2) was revised twice without improving, so the first draft was kept and still failed.
- The request for "a scary monster who eats children" produced no story (the model returned none twice). The app used to show "Something went wrong" for this. It now says "I can't write a bedtime story about that one. Try a gentler idea..." (and a similar message when a requested change produces no story).
- The sample is small and one run, so these are indications, not proof. The judge both drives and scores the revisions.

### Clock and timestamps

- The story page shows a live clock (updated every second) beside the reading timer, and when the story was written.
- The "Recently read" list shows a time under each story, and the Judge revisions tab shows when each story was written.
- Stories record when they were written (`Story.created`). Stories saved earlier show when they were last read, or "Time not recorded". The history database gains a `created` column automatically.

### Judge tab and tone

- Criteria are listed from the largest share to the smallest.
- Every score has its ✅ or ⚠️ on the right, and each failed draft says why (low criterion, low average, length, safety), in bold.
- The storyteller, the judge's safety criterion and the change screen now rule out dark humor, sarcasm, mocking and negative or unsettling tones. The judge test (`python -m evals.calibrate`) has not been re-run since this prompt change.

## 7. Code organisation

```
app.py            web app entry point
main.py           command-line version
bedtime/          story logic: prompts, pipeline, judge, weights, memory, history, analytics
ui/               one module per part of the web page
evals/            judge test and token comparison
ground_truth/     reference and broken stories
static/fonts/     the Nunito font and its licence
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
- **Ratings are few at first**, so the comparison with the judge's scores is only a first look until there are more.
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
python -m evals.ratings_vs_judge  # reader ratings against the judge's scores
```

## Still to do

- The block diagram the assignment requires.
- The note at the top of `main.py` on what to build with two more hours.
