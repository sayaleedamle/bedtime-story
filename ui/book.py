"""The story as a book that can read itself aloud, with settings for the reader.

The page splitting is here; the book itself is ui/book.html, plain HTML that uses the browser's
built-in voice and fullscreen, so there is nothing to install and no extra API calls.
"""

import json
import re
from pathlib import Path

from bedtime import history, read_minutes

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



# The book's page, style and script. Kept in its own file so this one is only about the story.
_BOOK_FILE = Path(__file__).with_name("book.html")


def book_html(story: str) -> str:
    """HTML for the book. The story goes in as escaped data only."""
    title, pages = paginate(story)
    data = json.dumps({"title": title, "pages": pages, "id": history.story_id(story),
                       "minutes": read_minutes(len(story.split()))})
    data = data.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    # Read each time: Streamlit only reloads .py files, so a cached copy would hide edits to the page.
    return _BOOK_FILE.read_text(encoding="utf-8").replace("__BOOK__", data)
