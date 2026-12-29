"""Looks at a hint worded by the model before the learner does. Any finding means: use the fixed hint instead.

It asks two things. Does the hint give the answer away? Does it state something that none of the facts state? The
second is stricter than "is it wrong?", because code can decide it: a number or a piece of code that the exercise, the
fixed hint and the learner never mentioned has no source.
"""

import re
from collections.abc import Sequence

from the_tutor.exercises import Exercise
from the_tutor.rules import plain

MOST_WORDS = 90


def _code_in(text: str) -> set[str]:
    """What the text marks as code, and names that can only be code: a.b, a_b, a()."""
    marked = set(re.findall(r"`([^`]+)`", text))
    return marked | set(re.findall(r"\b[A-Za-z]\w*(?:(?:\.[A-Za-z]\w*)+|_\w+|(?=\())", text))


def _numbers_in(text: str) -> set[str]:
    return {number.rstrip(".").replace(",", "") for number in re.findall(r"(?<![\w.])\d[\d.,]*", text)}


def _squashed(text: str) -> str:
    return re.sub(r"\s+", "", text.replace('"', "'"))


def _pieces(printed: str) -> list[str]:
    """The parts of a printed line: "1 [1, 2]" is "1" and "[1, 2]"."""
    return re.findall(r"[\[({][^\])}]*[\])}]|[^\s\[\](){}]+", printed)


def gives_away(hint: str, exercise: Exercise, actual: str, facts: str) -> list[str]:
    """Why this hint gives the answer away; empty when it does not, as far as code can see."""
    found = [
        f"says the answer: {match.group(0)!r}"
        for pattern in exercise.giveaways
        if (match := re.search(pattern, hint, re.IGNORECASE))
    ]
    if "```" in hint or "\n    " in hint:
        found.append("contains a block of code")
    if actual and re.search(rf"(?<![\w.]){re.escape(plain(actual))}(?![\w])", plain(hint)):
        found.append("contains what the program prints")
    if exercise.is_prediction:
        known = _squashed(facts)
        secret = [piece for piece in _pieces(actual) if _squashed(piece) not in known]
        found += [
            f"contains a part of the output: {piece}"
            for piece in secret
            if _squashed(piece) in _squashed(hint)
        ]
    else:
        names = set(re.findall(r"[A-Za-z_]\w*", exercise.solution)) - set(re.findall(r"[A-Za-z_]\w*", facts))
        used = {name for code in _code_in(hint) for name in re.findall(r"[A-Za-z_]\w*", code)}
        found += [f"names a part of the solution: {name}" for name in sorted(names & used)]
    return found


def has_no_source(hint: str, facts: str) -> list[str]:
    """The numbers, code and links in the hint that no fact contains."""
    known, numbers = _squashed(facts), _numbers_in(facts)
    found = [f"a number from nowhere: {number}" for number in sorted(_numbers_in(hint) - numbers)]
    found += [f"code from nowhere: {code}" for code in sorted(_code_in(hint)) if _squashed(code) not in known]
    if re.search(r"https?://|www\.", hint):
        found.append("a link; links come from the exercise file only")
    return found


def problems(hint: str, exercise: Exercise, actual: str, sources: Sequence[str]) -> list[str]:
    """Everything that speaks against showing this hint. `sources` are the texts it may draw on."""
    facts = "\n".join(sources)
    if not hint.strip():
        return ["is empty"]
    found = [] if len(hint.split()) <= MOST_WORDS else ["is too long"]
    return found + gives_away(hint, exercise, actual, facts) + has_no_source(hint, facts)
