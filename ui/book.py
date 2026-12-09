"""The story as a flip book that can read itself aloud and turn its own pages.

The page splitting is here; the book is plain HTML and the browser's built-in voice,
so there is nothing to install and no extra API calls.
"""

import json
import re

from .export import as_text

# Limits that keep a page readable without scrolling.
PAGE_WORDS = 70
PAGE_PARAGRAPHS = 4

HEIGHT = 560  # of the whole component, in pixels


def _sentences(paragraph: str) -> list:
    """Split a paragraph into sentences."""
    return [s for s in re.split(r"(?<=[.!?])\s+|(?<=[.!?][\"”’'])\s+", paragraph.strip()) if s]


def paginate(story: str) -> tuple:
    """(title, pages). A page is a list of paragraphs; a paragraph is a list of sentences.

    Paragraphs stay whole unless one is too long for a page by itself.
    """
    title, _, body = as_text(story).strip().partition("\n")
    pages, page, words = [], [], 0

    def turn():
        """Finish the current page, if it has anything on it, and start an empty one."""
        nonlocal page, words
        if page:
            pages.append(page)
        page, words = [], 0

    for text in re.split(r"\n\s*\n", body):
        sentences = _sentences(" ".join(text.split()))
        if not sentences:
            continue
        size = sum(len(s.split()) for s in sentences)
        if words + size > PAGE_WORDS or len(page) >= PAGE_PARAGRAPHS:
            turn()
        part = []
        for sentence in sentences:
            length = len(sentence.split())
            if words + length > PAGE_WORDS and (part or page):
                if part:
                    page.append(part)
                    part = []
                turn()
            part.append(sentence)
            words += length
        page.append(part)
    turn()
    return title.strip(), pages


_BOOK = """<!doctype html>
<meta charset="utf-8">
<style>
  * { box-sizing: border-box; }
  body { margin: 0; font-family: sans-serif; color: #f4f1ea;
         height: 100vh; display: flex; flex-direction: column; overflow: hidden; }
  #stage { perspective: 1600px; flex: 1; min-height: 0; }
  #page { height: 100%; position: relative; overflow-y: auto; padding: 1.6rem 2.2rem 1.2rem 2.6rem;
          border-radius: 6px 18px 18px 6px; color: #2d2a3e; transform-origin: left center;
          background: linear-gradient(90deg, #d9cfb6 0, #f6efdc 22px, #fbf6e9 100%);
          box-shadow: 0 8px 22px rgba(0,0,0,.4);
          font-family: Georgia, "Times New Roman", serif; font-size: 20px; line-height: 1.6;
          display: flex; flex-direction: column; }
  .forward { animation: forward .45s ease-out; }
  .back { animation: back .45s ease-out; }
  @keyframes forward { from { transform: rotateY(-35deg); opacity: .2; } }
  @keyframes back { from { transform: rotateY(35deg); opacity: .2; } }
  @media (prefers-reduced-motion: reduce) { .forward, .back { animation: none; } }
  p { margin: 0 0 .9rem; }
  .speaking { background: #ffe08a; border-radius: 4px; }
  .head { font-size: 13px; text-align: center; opacity: .55; margin-bottom: 1rem; font-style: italic; }
  .cover { margin: auto; text-align: center; }
  .cover .moon { font-size: 4rem; }
  .cover h1 { font-size: 2.1rem; line-height: 1.3; margin: .8rem 0; }
  .cover div:last-child { font-size: 15px; opacity: .6; }
  .end { text-align: center; margin-top: auto; opacity: .65; }
  nav { display: flex; gap: .5rem; align-items: center; margin-top: 16px; flex-wrap: wrap; }
  button { font: inherit; font-size: 14px; padding: .45rem .8rem; border: 1px solid #323d6b;
           border-radius: .7rem; background: #1f2747; color: inherit; cursor: pointer; }
  button:hover:enabled { border-color: #f2b84b; }
  button:disabled { cursor: default; opacity: .4; }
  #where { font-size: 13px; opacity: .7; min-width: 6.5rem; text-align: center; }
  #read { margin-left: auto; }
</style>
<div id="stage"><div id="page" aria-live="polite"></div></div>
<nav>
  <button id="prev">◀ Back</button><span id="where"></span><button id="next">Next ▶</button>
  <button id="read">🔊 Read to me</button><button id="stop">⏹ Stop</button>
</nav>
<script>
const book = __BOOK__;
const last = book.pages.length;  // page 0 is the cover
// Shorthand for finding an element.
const get = id => document.getElementById(id);
const page = get("page");
let current = 0, reading = false, run = 0, line = null;

// Streamlit rebuilds the book after a tab change, so the browser keeps the place.
const place = "page:" + book.title + ":" + JSON.stringify(book.pages).length;
const saved = Number(sessionStorage.getItem(place));
if (saved > 0 && saved < last) current = saved;  // a finished book reopens at the cover

// The story is model output, so it is only ever added as text, never as HTML.
function add(parent, tag, text, name) {
  const node = parent.appendChild(document.createElement(tag));
  if (text) node.textContent = text;
  if (name) node.className = name;
  return node;
}

// Show the current page, animating in the given direction.
function draw(direction) {
  page.replaceChildren();
  if (current === 0) {
    const cover = add(page, "div", "", "cover");
    add(cover, "div", "🌙", "moon");
    add(cover, "h1", book.title);
    add(cover, "div", "Press Next to begin");
  } else {
    add(page, "div", book.title, "head");
    for (const sentences of book.pages[current - 1]) {
      const paragraph = add(page, "p");
      for (const sentence of sentences) {
        add(paragraph, "span", sentence);
        paragraph.append(" ");
      }
    }
    if (current === last) add(page, "div", "✨ The End ✨", "end");
  }
  sessionStorage.setItem(place, current);
  page.scrollTop = 0;
  page.className = "";
  void page.offsetWidth;  // restarts the animation
  page.className = direction || "";
  get("where").textContent = current === 0 ? "Cover" : `Page ${current} of ${last}`;
  get("prev").disabled = current === 0;
  get("next").disabled = current === last;
}

// Turn to a page, if it exists.
function go(number) {
  if (number < 0 || number > last || number === current) return;
  const direction = number > current ? "forward" : "back";
  current = number;
  draw(direction);
  if (reading) readPage();  // carry on from the page now showing
}

// Silence the voice and clear the highlight.
function stopReading() {
  reading = false;
  run++;  // ignores callbacks from sentences already queued
  window.speechSynthesis?.cancel();
  page.querySelector(".speaking")?.classList.remove("speaking");
}

// One sentence at a time, so it can be highlighted and long text isn't cut off.
function readPage() {
  const mine = ++run;
  speechSynthesis.cancel();
  const spans = [...page.querySelectorAll("p span")];
  const texts = current === 0 ? [book.title] : spans.map(s => s.textContent);
  // Speak sentence i; after the last one, turn the page.
  const say = i => {
    if (mine !== run) return;
    spans[i - 1]?.classList.remove("speaking");
    if (i === texts.length) {
      if (current < last) go(current + 1); else reading = false;
      return;
    }
    if (spans[i]) {
      spans[i].classList.add("speaking");
      const below = spans[i].offsetTop + spans[i].offsetHeight - page.clientHeight;
      if (below > page.scrollTop) page.scrollTop = below + 20;  // for narrow screens
    }
    line = new SpeechSynthesisUtterance(texts[i]);  // kept so the browser can't discard it
    line.rate = 0.9;  // a little slower, for bedtime
    line.onend = () => say(i + 1);
    speechSynthesis.speak(line);
  };
  say(0);
}

get("prev").onclick = () => go(current - 1);
get("next").onclick = () => go(current + 1);
document.addEventListener("keydown", e => {
  if (e.key === "ArrowRight") go(current + 1);
  if (e.key === "ArrowLeft") go(current - 1);
});
let touch = null;
page.addEventListener("touchstart", e => touch = e.changedTouches[0].clientX, {passive: true});
page.addEventListener("touchend", e => {
  const moved = e.changedTouches[0].clientX - touch;
  if (Math.abs(moved) > 50) go(current + (moved < 0 ? 1 : -1));
});

if ("speechSynthesis" in window) {
  speechSynthesis.cancel();  // a new or changed story silences the old one
  get("read").onclick = () => { reading = true; readPage(); };
  get("stop").onclick = stopReading;
  window.addEventListener("pagehide", stopReading);
} else {
  get("read").disabled = get("stop").disabled = true;
  get("read").textContent = "This browser can't read aloud";
}
draw();
</script>
"""


def book_html(story: str) -> str:
    """HTML for the book. The story goes in as escaped data only."""
    title, pages = paginate(story)
    data = json.dumps({"title": title, "pages": pages})
    data = data.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    return _BOOK.replace("__BOOK__", data)
