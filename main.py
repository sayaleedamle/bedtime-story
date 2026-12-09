"""Command-line front end. The web version is app.py."""

from bedtime import Declined, Story, adjust_story, age_band, create_story, get_client

"""
Before submitting the assignment, describe here in a few sentences what you would have built next if you spent 2 more hours on this project:

"""


def ask_age() -> int:
    """Ask for the child's age until it is a whole number from 5 to 10."""
    while True:
        raw = input("How old is the child (5 to 10)? ").strip()
        try:
            age = int(raw)
            age_band(age)  # raises ValueError outside 5 to 10
            return age
        except ValueError:
            print("Please enter a whole number from 5 to 10.")


def show(story: Story) -> None:
    """Print the story with a one-line summary of the judge's verdict."""
    r = story.result
    scores = ", ".join(f"{k}={v}" for k, v in r["scores"].items())
    verdict = "pass" if r["passed"] else "fail"
    print(f"[revisions: {story.revisions}, judge: {verdict}, {r['words']} words, {scores}]\n")
    print(story.text)


def main():
    """Run the command-line version: ask, tell a story, then apply changes."""
    age = ask_age()
    idea = input("What kind of story do you want to hear? ")
    client = get_client()
    try:
        story = create_story(client, idea, age)
    except Declined as declined:
        print(declined)
        return
    print(f"[category: {story.category}, age band: {age_band(age)}]")
    show(story)

    # Let the user adjust the story until they press Enter on an empty line.
    while True:
        try:
            change = input("\nWant to change anything? (press Enter to finish) ").strip()
        except EOFError:
            return
        if not change:
            return
        try:
            story = adjust_story(client, story, change)
        except Declined as declined:
            print(declined)
        except (RuntimeError, ValueError):
            print("Sorry, I couldn't make that change. The story is unchanged.")
        else:
            show(story)


if __name__ == "__main__":
    main()
