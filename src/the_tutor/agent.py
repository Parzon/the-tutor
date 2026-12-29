"""One spoken turn, in the agent protocol of the house: a JSON request comes in, JSON lines go out.

The program ends after every turn; what is open, and an answer that still lacks how sure the learner is, lie in the
record. The rules are those of the desk. The model has no part in it, so a turn takes a fraction of a second.
"""

import json
from typing import TextIO

from the_tutor import screen, speech
from the_tutor.judge import told
from the_tutor.lesson import UNCLEAR, Lesson, Sitting
from the_tutor.record import reviews
from the_tutor.rules import RefusedError, is_exhibit
from the_tutor.schedule import due, memories

WAIT_SECONDS = 90  # how long the next words of the owner are the answer
HOW_SURE = "And how sure are you, from zero to a hundred?"
OFFER = "I can ask you a question, or tell you what is due today. Which one?"


def answer(source: TextIO, target: TextIO, lesson: Lesson) -> int:
    """Read one request, do it, write the reply. Raises RefusedError, for standard error, when it is not a request."""
    try:
        request = json.load(source)
        said, wanted = (str(request.get(key) or "").strip() for key in ("said", "request"))
    except (ValueError, AttributeError) as error:
        raise RefusedError("The request is not a JSON object.") from error
    reply: dict[str, object] = {}
    try:
        if request.get("answering") is not True:
            said = _wish(said, wanted, lesson)
        spoken, shown = turn(said, lesson)
    except RefusedError as refusal:
        spoken, shown = str(refusal), ""
    if lesson.record.open_one(lesson.place) is not None and speech.command(said) not in ("stop", "due"):
        spoken = _ends_with_a_question(spoken)
        reply["expects"] = {"for_seconds": WAIT_SECONDS}
    reply["reply"] = spoken
    if shown:
        reply["show"] = shown
    target.write(json.dumps(reply, ensure_ascii=False) + "\n")
    return 0


def _wish(said: str, wanted: str, lesson: Lesson) -> str:
    """What to act on when the words were chosen for this agent, not awaited by it.

    With no question open they can only be a wish, and the orchestrator has put it in words. With one open they may be
    its answer; only when they are not, and the orchestrator understood "quiz me" or "what is due", that counts.
    """
    if speech.command(said) is not None:
        return said
    sitting = lesson.current()
    if sitting is None:
        return wanted or said
    is_answer = told(sitting.exercise, said) is not None or speech.sureness(said)[0] is not None
    return wanted if not is_answer and speech.command(wanted) in ("begin", "due") else said


def _ends_with_a_question(spoken: str) -> str:
    """While an answer is awaited, the last words ask for it: that is when the microphone opens again."""
    return spoken if spoken.rstrip().endswith("?") else f"{spoken} What is your answer?"


def turn(said: str, lesson: Lesson) -> tuple[str, str]:
    """What to say, and what to show beside it ("" for nothing). Raises RefusedError with a sentence to be spoken."""
    wish, sitting = speech.command(said), lesson.current()
    if wish == "due":
        return whats_due(lesson), ""
    if wish == "stop":
        return "Good. We go on whenever you like.", ""
    if sitting is None:
        return _ask_next(lesson) if wish == "begin" else (OFFER, "")
    return _with_question(wish, said, sitting, lesson)


def _with_question(wish: str | None, said: str, sitting: Sitting, lesson: Lesson) -> tuple[str, str]:
    if wish == "hint":
        return _hint(lesson)
    if wish == "skip":
        lesson.skip()
        after, shown = _ask_next(lesson)
        return f"Put away. {after}", shown
    if wish == "count":
        return _count_it(sitting, lesson)
    if wish in ("begin", "repeat") or not said:
        return _question(sitting)
    return _take(said, sitting, lesson)


def _question(sitting: Sitting) -> tuple[str, str]:
    return sitting.exercise.task, f"**{sitting.exercise.title}**\n\n{sitting.exercise.task}"


def _ask_next(lesson: Lesson) -> tuple[str, str]:
    found = lesson.next()
    if found is None:
        return "That is all for today.", ""
    spoken, shown = _question(found[0])
    return f"{'New. ' if found[1].due is None else 'Again: '}{spoken}", shown


def _hint(lesson: Lesson) -> tuple[str, str]:
    after = lesson.hint()
    given = after.episode.hints[-1]
    spoken = " ".join(line for line in given.text.splitlines() if line and not line.startswith("http"))
    if after.episode.closed_at is None:
        return spoken, given.text
    return f"{spoken} {_return_day(after, lesson)}", given.text


def _take(said: str, sitting: Sitting, lesson: Lesson) -> tuple[str, str]:
    """An answer, how sure the learner is, or both at once. What is not complete yet is kept as a draft."""
    exercise, number = sitting.exercise, sitting.episode.number
    draft, counts = lesson.record.draft(number)
    if speech.does_not_know(said):
        raise RefusedError(
            "Then guess, and say that you are not sure. A guess counts, and after it I can give a hint."
        )
    sure, words = speech.sureness(said, was_asked=bool(draft))
    if words and draft and sure is not None and told(exercise, words) is None:
        words = ""  # beside an answer that waits, only the sureness was new
    if words:
        draft, counts = words, False
        lesson.record.keep_draft(number, draft, counts=counts)
    if not draft:
        return "And what is your answer?", ""
    if told(exercise, draft) is None and not counts:
        raise RefusedError(UNCLEAR)
    return (
        (HOW_SURE, "") if sure is None else _judged(lesson.attempt(draft, sure, "", as_it_is=counts), lesson)
    )


def _count_it(sitting: Sitting, lesson: Lesson) -> tuple[str, str]:
    """The learner stands by an answer that could not be told right or wrong."""
    draft, _ = lesson.record.draft(sitting.episode.number)
    if not draft:
        return "And what is your answer?", ""
    lesson.record.keep_draft(sitting.episode.number, draft, counts=True)
    return HOW_SURE, ""


def _judged(after: Sitting, lesson: Lesson) -> tuple[str, str]:
    last = after.episode.tries[-1]
    if not last.right:
        museum = " It goes to the Museum." if is_exhibit(last) else ""
        return f"No. You were {last.sure} percent sure.{museum} Do you want to try again, or a hint?", ""
    following, shown = _ask_next(lesson)
    return f"Right. {after.exercise.why} {following}", shown


def _return_day(after: Sitting, lesson: Lesson) -> str:
    known = memories(reviews(lesson.record.episodes(), lesson.zone))
    return screen.closing(after.episode, known.get(after.exercise.name), lesson.today())


def whats_due(lesson: Lesson) -> str:
    """What waits today, by voice and at the desk."""
    ready = due(memories(reviews(lesson.record.episodes(), lesson.zone)), lesson.today())
    spoken = sum(1 for name in ready if name in lesson.catalogue and lesson.catalogue[name].is_recall)
    desk = [
        e.title for e in (lesson.catalogue.get(name) for name in ready) if e is not None and not e.is_recall
    ]
    parts = []
    if spoken:
        parts.append("One spoken question is due." if spoken == 1 else f"{spoken} spoken questions are due.")
    if desk:
        parts.append(
            f"In the terminal, {len(desk)} {'exercise is' if len(desk) == 1 else 'exercises are'} due: {', '.join(desk[:3])}."
        )
    if lesson.record.open_one("desk") is not None:
        parts.append("An exercise is open in the terminal.")
    if not parts:
        parts.append("Nothing is due for review today.")
    if not spoken and lesson.current() is None and lesson.waiting() is not None:
        parts.append("I have a new question for you, if you like.")
    if spoken or lesson.current() is not None:
        parts.append("Say: quiz me.")
    return " ".join(parts)
