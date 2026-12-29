"""The rules of the tutor: when a try counts, when a hint may be given, what a finished exercise is worth.

Nothing here reads a file, a clock or a model. The record repeats the most important rules as database constraints.
"""

import ast
import re
from collections.abc import Sequence
from dataclasses import dataclass

RUNGS = ("a question", "a pointer to the source", "a similar solved example", "the answer")
ANSWER_RUNG = len(RUNGS)
CONFIDENT = 70  # a wrong try at or above this goes to the Museum
GUESS = 50  # a right first try below this was luck in part
AGAIN, HARD, GOOD = 1, 2, 3  # the grades of FSRS; its fourth, Easy, is never given


class RefusedError(Exception):
    """The tutor will not do that now. str() says why and what to do instead."""


@dataclass(frozen=True)
class Try:
    """One committed answer. `right` is None while it has not been judged yet."""

    number: int
    answer: str
    sure: int
    why: str
    right: bool | None = None
    output: str = ""  # what the learner may see of the run
    actual: str = ""  # what the program really printed; never shown before the exercise is closed
    failed: str = ""  # the check that failed first


@dataclass(frozen=True)
class Hint:
    """One rung of the ladder that was given, after which try, and who worded it ("file" or "model")."""

    rung: int
    after_try: int
    text: str
    worded_by: str


def essence(code: str, language: str) -> str:
    """The code without comments and layout, so that a changed comment is not a new try.

    Raises RefusedError for Python that does not parse: a typing slip is not a wrong answer.
    """
    if language == "python":
        try:
            return ast.dump(ast.parse(code))
        except (SyntaxError, ValueError) as error:
            where = f" in line {error.lineno}" if isinstance(error, SyntaxError) and error.lineno else ""
            raise RefusedError(
                f"This is not Python yet{where}: {error}. It does not count as a try."
            ) from error
    if language == "rust":
        return "".join(re.sub(r"//[^\n]*|/\*.*?\*/", " ", code, flags=re.DOTALL).split())
    return " ".join(code.lower().split()) if language == "speech" else " ".join(code.split())


def check_try(
    answer: str, sure: int | None, why: str, before: Sequence[Try], *, start: str, language: str
) -> None:
    """Raise RefusedError unless this is a real, new, committed try.

    `start` is the code the exercise began with, or "" for a prediction; `language` is
    "python", "rust", "text" for a written prediction (which needs a reason) or "speech".
    """
    if sure is None:
        raise RefusedError("Say how sure you are, from 0 to 100, before the answer is judged.")
    if not 0 <= sure <= 100:
        raise RefusedError(f"{sure} is not between 0 and 100.")
    if not answer.strip():
        raise RefusedError("There is no answer yet.")
    if language == "text" and not why.strip():
        raise RefusedError(
            "Say why, in one line. That line is what you will want to read when you were wrong."
        )
    this = essence(answer, language)
    if start and this == essence(start, language):
        raise RefusedError("The file is still as you got it. Change something first.")
    for earlier in before:
        if this == essence(earlier.answer, language):
            raise RefusedError(f"That is the same answer as in try {earlier.number}. Change something first.")


def next_rung(tries: Sequence[Try], hints: Sequence[Hint]) -> int:
    """The rung (1 to 4) that may be given now. Raises RefusedError when none may.

    The first rung needs a judged try; each further rung needs a new try after the one before.
    """
    if not tries:
        raise RefusedError("Try first, and say how sure you are. There is no hint before that.")
    if tries[-1].right is None:
        raise RefusedError("Your last try has not been judged yet.")
    if tries[-1].right:
        raise RefusedError("You have solved it.")
    if len(hints) == ANSWER_RUNG:
        raise RefusedError("You have seen the answer.")
    if hints and hints[-1].after_try >= tries[-1].number:
        raise RefusedError(
            f"You have had the hint for try {tries[-1].number}. Try again with it; "
            f"next comes {RUNGS[hints[-1].rung]}."
        )
    return len(hints) + 1


def grade(tries: Sequence[Try], hints: Sequence[Hint], *, is_code: bool) -> int | None:
    """What this exercise is worth to the scheduler, or None when nothing was tried.

    Only what was done without help counts. A second answer is no recall, because the first one was marked wrong;
    code that needed several runs and no hint is recall with effort.
    """
    if not tries:
        return None
    solved = tries[-1].right is True
    if not solved or hints:
        return AGAIN
    if len(tries) == 1:
        return GOOD if tries[0].sure >= GUESS else HARD
    return HARD if is_code else AGAIN


def is_exhibit(attempt: Try) -> bool:
    """Whether a try belongs in the Museum of Wrong Guesses: confident, and wrong."""
    return attempt.right is False and attempt.sure >= CONFIDENT
