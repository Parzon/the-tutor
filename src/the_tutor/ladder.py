"""What each rung of the hint ladder says, from the exercise file alone. This is the tutor without a model."""

from dataclasses import dataclass

from the_tutor.exercises import Exercise, Mistake
from the_tutor.rules import ANSWER_RUNG, Try


@dataclass(frozen=True)
class Rung:
    """`words` may be put in other words by a model; `attached` (a link, code) is always shown as it is."""

    words: str
    attached: str = ""
    may_be_reworded: bool = False


def known_mistake(exercise: Exercise, attempt: Try, plain: str) -> Mistake | None:
    """The mistake in the exercise file that this wrong try made, if it is a known one. `plain` is the answer, tidied."""
    made = plain if exercise.is_prediction else attempt.failed
    return next((mistake for mistake in exercise.mistakes if mistake.when == made), None)


def rung(exercise: Exercise, number: int, attempt: Try, mistake: Mistake | None) -> Rung:
    """The text of rung `number` (1 to 4) after `attempt`."""
    if number == 1:
        return Rung(mistake.nudge if mistake else exercise.question, may_be_reworded=True)
    if number == 2:
        return Rung(exercise.pointer, exercise.link, may_be_reworded=True)
    if number == 3:
        return Rung("A similar problem, solved:", exercise.example)
    if number != ANSWER_RUNG:
        raise ValueError(f"there is no rung {number}")
    if exercise.is_recall:
        answer = exercise.answer
    else:
        answer = f"It prints: {attempt.actual}" if exercise.is_prediction else exercise.solution
    return Rung(
        "The answer. It comes back soon, and then you do it alone.", f"{answer.strip()}\n\n{exercise.why}"
    )
