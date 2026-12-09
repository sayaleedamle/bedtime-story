# Future scope

Ideas that were discussed but not built, roughly in the order I would do them.

## Voice

- **Male or female voice.** The reader uses the browser's built-in speech, which offers different voices per device. A picker in the settings panel would list the voices the browser reports, filtered by language.
- **Smoother, more natural tone.** Browser voices sound flat. A neural text-to-speech service would give a warmer bedtime tone and let the voice slow down toward the end of the story. Audio would be generated once per story and cached.

## Animation on pages

- Add a simple illustration or animated scene to each page (stars twinkling for a night scene, leaves falling for an autumn one).
- The storyteller could return a short scene description per page, and the judge could check that it is child-safe, the same way it checks the text.
- Keep the existing page-turn animation, and respect the reduced-motion setting.

## Multiple languages

- Generate the story in the child's language rather than translating it afterwards.
- Match the voice to the language.
- The judge and the safety check need to run in that language too, and the word-count ranges need adjusting, since word counts differ between languages.
- The reference stories would need a native speaker's review per language.

## Login and multiple users

Today the app has no accounts, so everyone who opens it shares one history, one set of ratings and one memory.

- **Sign-in** so each parent or family has their own account. Streamlit's built-in login (OpenID Connect) would avoid storing passwords.
- **Separate data per user:** "Recently read", memory, ratings and reading time would be stored per user instead of in shared files. The SQLite and JSONL files would gain a user id, or move to a hosted database.
- **Child profiles under one login:** age, name and favourite things, so a parent doesn't set the age each time.
- **Privacy:** only a user's own stories and ratings are shown or used for memory matching. Reading analytics are tied to an account only with consent.
- **Reader settings** (voice speed, text size, page colour) saved to the account instead of the browser.
- **Parent controls** (topics to avoid, daily limit) would sit on top of this.
- The API key stays on the server and is never shared with users.

## Mobile app

Bedtime stories are mostly read on a phone or tablet at night, so a phone app is a natural next step. The order below tests demand before the big build.

1. **Mobile-friendly web app.** Make the current app work well on a phone: swipe to turn pages (the page edges already have arrows), bigger buttons, and a layout that stacks the story, questions and changes. Add "Add to Home Screen" so it opens like an app. This is cheap and shows whether parents use it on phones at all.
2. **Backend and accounts.** Move the story pipeline, judge and memory behind an API, with the login and per-user data described above. A phone app cannot work without this, and it keeps the API key on the server.
3. **Native or cross-platform app.** Build the screens in React Native or Flutter, one codebase for iOS and Android, calling the API. A mobile app also allows:
   - better voices that keep playing with the screen locked;
   - offline reading of saved stories;
   - a bedtime reminder notification;
   - a sleep timer that fades the voice out and stops;
   - a parent lock in front of settings.

Risks to plan for:

- **Cost per story.** Each story is several model calls, which adds up with many users.
- **Safety.** A child-facing app makes the safety checks the main thing to test, and may bring child-privacy rules such as COPPA.
- **App store review.** Children's apps go through stricter review.

## Bedtime-specific qualities

These are the biggest gaps in the judge. It scores language, safety, structure and engagement, but not whether a story suits bedtime.

- **A calming ending.** The story should wind down toward sleep, not end on a cliffhanger or an exciting note. This is the most important one. It would be a seventh judge criterion with its own weight in the pairwise comparison, plus a line in the storyteller prompt.
- **A moral carried by events.** The storyteller is already told not to state the moral as a sentence. The judge does not check it, so a story that ends with "and the lesson is..." can still pass.
- **Repetition and rhythm.** Repeated phrases and a steady beat are soothing when read aloud. A check could look for them, and the reference stories could be chosen to show them.

## Targeted feedback

Today a request like "make it funnier" or "shorter" goes through the change screen, then the storyteller, then the judge loop. The prompt says to keep everything else the same where possible, but the whole story is still regenerated, so a change can alter more than was asked. This is listed as a known limitation in [CHANGES.md](CHANGES.md).

- **Patch only the relevant parts.** When the user says "make the dragon friendlier" or "shorter", revise only the parts that matter instead of regenerating the whole story. Have the model return just the changed paragraphs and splice them into the story. This shows the system handles open-ended requests well.
- **Flag large changes.** Compare the new text against the old, and warn or retry when much more changed than the request called for.
- Roughly a 1-2 hour job.

## Testing and the evaluation harness

- **Run once, so far.** `python -m evals.with_vs_without_judge` has been run a single time (results are in [CHANGES.md](CHANGES.md)). Repeat it several times to see how much the scores vary from run to run.
- **Run it every time the model calls change.** Any edit to a prompt, the judge criteria or weights, the pass thresholds or the model should be followed by a run of the harness, so a change that makes stories worse is caught before it ships. The judge test (`python -m evals.calibrate`) should be run at the same time.
- **Automate it.** Run both tests in CI on every change to the prompts or the pipeline, and keep the results from each run so scores can be compared over time. Each run costs API money, so a small trial would run on every change and the full set before a release.
- **Grow the test set** beyond 12 requests, with more tricky ones (scary, dark or off-topic requests) and a native-speaker review if other languages are added.

## Other ideas discussed

- A judge criterion for how well the story fits the request.
- A larger safety test set, and a stronger judge model for borderline cases.
- A child profile (name, favourite things) and story series with returning characters.
- Parent controls, such as topics to avoid and a daily reading limit.
- Memory that matches meaning rather than words.
- Automated tests for the pipeline and the UI.
- Prompt caching to cut cost further.
