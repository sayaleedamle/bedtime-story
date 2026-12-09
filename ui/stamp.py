"""Times shown on the pages, in the viewer's local time."""

from datetime import datetime


def when(iso: str) -> str:
    """A saved time as "Today 9:12 PM", "Yesterday 9:12 PM" or "Dec 8, 9:12 PM". Empty if there is none."""
    try:
        moment = datetime.fromisoformat(iso)
    except (TypeError, ValueError):
        return ""
    clock = moment.strftime("%I:%M %p").lstrip("0")
    days = (datetime.now().date() - moment.date()).days
    if days == 0:
        return f"Today {clock}"
    if days == 1:
        return f"Yesterday {clock}"
    return f"{moment.strftime('%b')} {moment.day}, {clock}"


def now() -> str:
    """The current time, such as "Tue, Dec 9 · 9:41:07 PM"."""
    moment = datetime.now()
    return f"{moment.strftime('%a, %b')} {moment.day} · {moment.strftime('%I:%M:%S %p').lstrip('0')}"
