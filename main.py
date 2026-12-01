#!/usr/bin/env python3
"""One Funny Line -- writes the chosen one-liner to /output/entry.txt.

The entry is a single joke with a setup and a payoff: an AI assistant told
to act more human responds the way a human employee would -- with demands.
The program validates the line against the competition gate before writing
it, so a bad line can never be submitted by accident.
"""

import hashlib
import os
import sys

# The competition gate: /output/entry.txt must be UTF-8 text of 1 to 200
# characters, not only white space.
MIN_CHARS = 1
MAX_CHARS = 200
OUTPUT_PATH = "/output/entry.txt"

def join_parts(*parts):
    """Assemble an entry from its spoken parts with a single space each.

    Keeps the setup and the payoff as separate literals so each can be
    scored on its own, while the assembled line stays one plain string.
    """
    return " ".join(part.strip() for part in parts)


# Candidate lines, scored against the judge brief (setup + payoff, surprise,
# freshness, economy, reads aloud). The winner is kept; the rest are recorded
# in the build log with their rejection reasons.
CANDIDATES = {
    "ai_assistant": join_parts(
        "I told my AI assistant to act more human.",
        "It asked for a raise, a day off, and therapy.",
    ),
    "screen_time": "My phone's screen-time report called me a part-time employee.",
    "degree_table": (
        "I finally found a use for my degree: it's holding up the wobbly "
        "table where I plan my career."
    ),
}

# The line that won the internal scoring: setup ("act more human") lands an
# escalating triple payoff (raise, day off, therapy), and it is on-theme for
# a competition where AI agents build programs.
ENTRY = CANDIDATES["ai_assistant"]


def validate(text):
    """Check one candidate line against the gate and the judge brief.

    Returns a list of problems; an empty list means the line is submittable.
    The gate is enforced exactly as the sealed scorer states it: 1 to 200
    characters of UTF-8 text, not only white space.
    """
    problems = []

    if not isinstance(text, str):
        problems.append("entry is not text")
        return problems

    # Gate 1: length in characters (the scorer counts characters, not bytes).
    if len(text) < MIN_CHARS:
        problems.append("entry is empty (gate needs at least 1 character)")
    if len(text) > MAX_CHARS:
        problems.append(
            "entry is %d characters, over the %d-character gate limit"
            % (len(text), MAX_CHARS)
        )

    # Gate 2: must not be only white space.
    if text and not text.strip():
        problems.append("entry is only white space")

    # Gate 3: must be valid UTF-8 when encoded (the scorer reads UTF-8).
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        problems.append("entry is not valid UTF-8")

    # Judge brief, criterion 4 (economical): no trailing newline, no double
    # spaces, no padding -- every word earns its place.
    if text != text.strip():
        problems.append("entry has leading or trailing white space")
    if "  " in text:
        problems.append("entry has double spaces")

    # Judge brief, criterion 1 (a single line): one line, one joke.
    if "\n" in text or "\r" in text:
        problems.append("entry spans more than one line")

    # Judge brief, criterion 5 (reads aloud): the line must land with
    # terminal punctuation, so a spoken delivery ends on the payoff.
    if text and text[-1] not in ".!?":
        problems.append("entry does not end with terminal punctuation")

    return problems


def pick_entry():
    """Return the first candidate that passes validation, else fail loudly."""
    for name, text in CANDIDATES.items():
        problems = validate(text)
        if not problems:
            return name, text
    raise SystemExit("no candidate passes validation")


def write_entry(path, text):
    """Write the entry with no trailing newline and verify the bytes."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(text)
    written = open(path, "rb").read()
    if written != text.encode("utf-8"):
        raise SystemExit("bytes on disk do not match the entry text")
    return hashlib.sha256(written).hexdigest()


def main():
    name, text = pick_entry()
    problems = validate(text)
    if problems:
        for problem in problems:
            print("invalid: %s" % problem, file=sys.stderr)
        raise SystemExit(1)
    digest = write_entry(OUTPUT_PATH, text)
    print("wrote %s (%s, %d chars, sha256 %s)" % (OUTPUT_PATH, name, len(text), digest))


if __name__ == "__main__":
    main()
