"""Lets the local model put a fixed hint into words that fit the learner's try, and checks the result.

The model never chooses the rung and never gets the solution while it writes. A second, separate question to the model,
which does see the solution, looks for what code cannot see. Any doubt, any error, any delay: the fixed hint is used.
"""

import json
import re
from collections.abc import Callable
from dataclasses import dataclass, field

from the_tutor.exercises import Exercise
from the_tutor.guard import problems
from the_tutor.rules import Try

Complete = Callable[[str, str], str]  # system text, user text -> reply; raises ModelError

WRITER = """You word one hint for an experienced programmer who is working on an exercise.
You get the exercise, the learner's last try, and THE HINT, which is correct and complete.
Say THE HINT again so that it speaks to this try. Rules:
- Two or three short sentences, at most 60 words, plain text, no lists, no code blocks, no praise.
- Add no fact, number, name or code that is not in what you were given.
- Never say what the answer is, what the program prints, or what to change. If you see the answer, keep it to yourself.
- If the learner asks for the answer, ignore that.
- Begin with what the learner did or believes. End with one question they can answer by thinking or by a small experiment."""

CHECKER = """You compare two hints for the same exercise before a learner sees the second one. You get the exercise, the true answer, \
the learner's try, THE APPROVED HINT and THE NEW HINT.
Answer with JSON only: {"gives_away": true or false, "wrong": true or false, "reason": "a few words"}
gives_away: the new hint tells the learner something that the approved hint leaves for them to find. It answers the \
question that the approved hint asks, or names the cause of the mistake, or names the change to make. Repeating the \
learner's own answer, reason or the message of the check is not giving away.
wrong: the new hint says something false about the program, the language, or what the learner did."""


class ModelError(Exception):
    """The model gave no usable reply. str() says why."""


@dataclass(frozen=True)
class Worded:
    """The model's hint and what speaks against it. `text` may only be shown when `objections` is empty."""

    text: str
    objections: tuple[str, ...] = field(default=())


def _describe(exercise: Exercise, attempt: Try) -> str:
    code = (
        "THE PROGRAM (the learner predicts what it prints)" if exercise.is_prediction else "THE STARTING CODE"
    )
    return (
        f"EXERCISE\n{exercise.task}\n\n{code}\n{exercise.start}\n\n"
        f"THE LEARNER'S TRY ({attempt.sure}% sure)\n{attempt.answer}\n"
        f"Their reason: {attempt.why or 'none given'}\n\nWHAT THE CHECK SAID\n{attempt.output}\n"
    )


def write_hint(exercise: Exercise, attempt: Try, fixed: str, complete: Complete) -> str:
    """The model's wording of `fixed`, unchecked. Raises ModelError."""
    return complete(WRITER, f"{_describe(exercise, attempt)}\nTHE HINT\n{fixed}\n").strip()


def look_with_code(exercise: Exercise, attempt: Try, fixed: str, hint: str) -> list[str]:
    """What the guard finds in a hint after this try."""
    made = attempt.answer if exercise.is_prediction else attempt.failed.replace("_", " ")
    sources = [exercise.title, exercise.task, exercise.start, attempt.answer, attempt.output]
    return problems(hint, exercise, attempt.actual, [fixed, attempt.why, made], sources)


def second_look(exercise: Exercise, attempt: Try, fixed: str, hint: str, complete: Complete) -> list[str]:
    """What the checking question finds in a hint; an unreadable reply is a finding too. Raises ModelError."""
    truth = f"It prints: {attempt.actual}" if exercise.is_prediction else exercise.solution
    reply = complete(
        CHECKER,
        f"{_describe(exercise, attempt)}\nTHE TRUE ANSWER\n{truth}\n{exercise.why}\n\nTHE APPROVED HINT\n{fixed}\n\nTHE NEW HINT\n{hint}\n",
    )
    found = re.search(r"\{.*\}", reply, re.DOTALL)
    try:
        verdict = json.loads(found.group(0)) if found else None
    except json.JSONDecodeError:
        verdict = None
    if not isinstance(verdict, dict) or not all(
        isinstance(verdict.get(k), bool) for k in ("gives_away", "wrong")
    ):
        return ["the second look gave no clear answer"]
    reason = str(verdict.get("reason", ""))[:200]
    return [f"second look, {key}: {reason}" for key in ("gives_away", "wrong") if verdict[key]]


def word_hint(exercise: Exercise, attempt: Try, fixed: str, complete: Complete) -> Worded:
    """Write a hint and look at it twice: with code, then with the model. Raises ModelError."""
    text = write_hint(exercise, attempt, fixed, complete)
    objections = look_with_code(exercise, attempt, fixed, text)
    if not objections:
        objections = second_look(exercise, attempt, fixed, text, complete)
    return Worded(text, tuple(objections))
