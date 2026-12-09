"""Talking to the Claude API."""

import os

import anthropic
from dotenv import load_dotenv

from .config import ROOT


def get_client() -> anthropic.Anthropic:
    """Create the API client, taking the key from the environment or .env."""
    # Reads the key from the environment or .env. Never hardcode it.
    load_dotenv(ROOT / ".env")
    api_key = os.getenv("ANTHROPIC_API_KEY") or os.getenv("ANTHROPIC_KEY")
    return anthropic.Anthropic(api_key=api_key)


def text_of(resp) -> str:
    """The text of a response. Raises if the model declined or returned nothing."""
    if resp.stop_reason == "refusal":
        raise RuntimeError("The model declined this request.")
    # Content can include thinking blocks, so keep only the text blocks.
    text = "".join(b.text for b in resp.content if b.type == "text")
    if not text.strip():
        raise RuntimeError(f"The model returned no text (stop_reason={resp.stop_reason}).")
    return text
