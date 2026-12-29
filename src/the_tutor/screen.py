"""What the learner reads. Takes values, returns text; the only place that decides what may be seen when."""

import textwrap
from collections.abc import Callable, Mapping, Sequence
from datetime import date, tzinfo

from the_tutor.exercises import Exercise
from the_tutor.ladder import known_mistake
from the_tutor.lesson import Sitting
from the_tutor.record import Episode
from the_tutor.rules import ANSWER_RUNG, RUNGS, Hint, Try, is_exhibit, plain
from the_tutor.schedule import Choice, Memory

SURE_GROUPS = ((0, 49), (50, 69), (70, 89), (90, 100))
GAP_GROUPS = ((1, 6), (7, 29), (30, 100_000))


def fit(text: str, width: int) -> str:
    """Break long lines of prose between words; code, which is indented or short, stays as it is."""
    return "\n".join(
        line
        if len(line) <= width or line.startswith(" ")
        else textwrap.fill(line, width, break_long_words=False, break_on_hyphens=False)
        for line in text.splitlines()
    )


def _indented(text: str) -> str:
    return "\n".join(f"    {line}".rstrip() for line in text.splitlines())


def task(sitting: Sitting, file: str) -> str:
    """The exercise as it is given. `file` is where the learner's code lies, for code to write."""
    exercise = sitting.exercise
    parts = [f"{sitting.episode.number}. {exercise.title}", exercise.task]
    if exercise.is_prediction:
        parts += [_indented(exercise.start), "What does it print? Commit with: try"]
    else:
        parts += [f"Your file: {file}", "Open it with: edit    Run it with: try"]
    return "\n\n".join(parts)


def opened(choice: Choice, today: date) -> str:
    """Why this exercise is on the table."""
    if choice.due is None:
        return "New."
    late = (today - choice.due).days
    return "Back for review: due today." if late <= 0 else f"Back for review: due {late} {_days(late)} ago."


def _days(number: int) -> str:
    return "day" if number == 1 else "days"


def verdict(sitting: Sitting) -> str:
    """The judgement of the last try; the explanation only once it is right."""
    last = sitting.episode.tries[-1]
    if last.right:
        said = "" if sitting.exercise.is_prediction else "Every check passes."
        return "\n\n".join(part for part in (f"Right. {said}".strip(), sitting.exercise.why) if part)
    lines = [
        f"Wrong. {last.output}" if sitting.exercise.is_prediction else f"Not yet.\n{_indented(last.output)}"
    ]
    if is_exhibit(last):
        lines.append(f"You were {last.sure}% sure, so this one goes to the Museum.")
    lines.append("Try again, or ask for a hint.")
    return "\n".join(lines)


def hint(given: Hint) -> str:
    """One rung, with its place on the ladder."""
    mark = ", worded by the model" if given.worded_by == "model" else ""
    return f"Hint {given.rung} of {ANSWER_RUNG}, {RUNGS[given.rung - 1]}{mark}:\n{given.text}"


def so_far(episode: Episode) -> str:
    """The tries and hints of this sitting, in the order they came."""
    lines = []
    for attempt in episode.tries:
        state = "not judged yet" if attempt.right is None else "right" if attempt.right else "wrong"
        said = f": {plain(attempt.answer)}" if "\n" not in attempt.answer.strip() else ""
        lines.append(f"Try {attempt.number}, {attempt.sure}% sure, {state}{said}")
        lines += [hint(given) for given in episode.hints if given.after_try == attempt.number]
    return "\n".join(lines)


def closing(episode: Episode, memory: Memory | None, today: date) -> str:
    """When the exercise comes back."""
    if memory is None or episode.outcome is None:
        return "Put away. It was not counted."
    wait = (memory.due - today).days
    return f"It comes back in {wait} {_days(wait)}, on {memory.due:%d %B}."


def museum(
    episodes: Sequence[Episode],
    catalogue: Mapping[str, Exercise],
    hidden: Callable[[str], bool],
    zone: tzinfo,
) -> str:
    """Every confident wrong try. The truth beside it stays covered while `hidden(exercise)`: open now, or due."""
    exhibits = [(e, t) for e in episodes for t in e.tries if is_exhibit(t)]
    if not exhibits:
        return "The Museum is empty. A wrong try you were at least 70% sure of is put on show here."
    rooms = [f"The Museum of Wrong Guesses: {len(exhibits)} on show"]
    for episode, attempt in exhibits:
        exercise = catalogue.get(episode.exercise)
        if exercise is None:
            continue
        exercise = exercise.form(episode.form)
        rooms.append(
            f"{episode.opened_at.astimezone(zone):%d %b %Y}  {exercise.title}  ({attempt.sure}% sure)\n"
            + _indented(_exhibit(exercise, attempt, covered=hidden(exercise.name)))
            + _indented(f"\n{_since(episode, episodes)}")
        )
    return "\n\n".join(rooms)


def _exhibit(exercise: Exercise, attempt: Try, *, covered: bool) -> str:
    lines = [
        f"You said: {attempt.answer.strip()}"
        if exercise.kind != "write"
        else (f"It failed at: {attempt.failed}" if attempt.failed else "It did not pass.")
    ]
    if attempt.why:
        lines.append(f"Because: {attempt.why}")
    if covered:
        return "\n".join([*lines, "The truth is covered until you have done it again."])
    mistake = known_mistake(exercise, attempt)
    if mistake:
        lines.append(f"The belief behind it: {mistake.belief}")
    if exercise.is_prediction:
        lines.append(f"It prints: {attempt.actual}")
    elif exercise.is_recall:
        lines.append(f"The answer: {exercise.answer}")
    return "\n".join(lines)


def _since(episode: Episode, episodes: Sequence[Episode]) -> str:
    later = [e for e in episodes if e.exercise == episode.exercise and e.number > episode.number and e.tries]
    if not later:
        return "Not met again yet."
    first = later[-1].tries[0]
    return (
        "Laid to rest: right at first try when it came back."
        if first.right
        else "Still alive: wrong again when it came back."
    )


def progress(episodes: Sequence[Episode], known: Mapping[str, Memory], today: date, zone: tzinfo) -> str:
    """How well sureness fits the results, and what was still known days later without help."""
    done = [e for e in episodes if e.closed_at is not None and e.tries]
    lines = [f"{len(known)} exercises met, {sum(1 for m in known.values() if m.due <= today)} due now."]
    lines += ["", "How sure you were, and how often the first try was right:"]
    for low, high in SURE_GROUPS:
        firsts = [e.tries[0].right for e in done if low <= e.tries[0].sure <= high]
        lines.append(f"  {low:>3} to {high:>3}%   {_share(firsts)}")
    lines += ["", "Known again later, first try, no help (this is what counts as learned):"]
    gaps = _later_tests(done, zone)
    for low, high in GAP_GROUPS:
        name = f"{low} to {high} days" if high < GAP_GROUPS[-1][1] else f"{low} days or more"
        lines.append(f"  {name:<16} {_share([right for gap, right in gaps if low <= gap <= high])}")
    return "\n".join(lines)


def _later_tests(done: Sequence[Episode], zone: tzinfo) -> list[tuple[int, bool | None]]:
    """For each time an exercise came back: the days since the time before, and whether the first try was right."""
    last: dict[str, date] = {}
    found = []
    for episode in done:
        day = episode.opened_at.astimezone(zone).date()
        if episode.exercise in last:
            found.append(((day - last[episode.exercise]).days, episode.tries[0].right))
        last[episode.exercise] = day
    return found


def _share(results: Sequence[bool | None]) -> str:
    return "nothing yet" if not results else f"{sum(1 for r in results if r)} of {len(results)}"
