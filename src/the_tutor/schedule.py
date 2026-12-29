"""When to bring an exercise back, calculated from the record with FSRS-6, and what to do next.

There is no stored schedule. It follows from the finished exercises each time, so it cannot disagree with them, and a
later version of FSRS can take over the whole history. Everything counts in days of the learner's calendar: work at
20:00 on Monday and at 19:00 on Tuesday is one day apart.
"""

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime, time

from fsrs import Card, Rating, Scheduler

NEW_PER_DAY = 4


@dataclass(frozen=True)
class Review:
    """One finished exercise: on which day, and its grade (None: put away before any try)."""

    exercise: str
    opened: date
    closed: date
    grade: int | None


@dataclass(frozen=True)
class Memory:
    """What FSRS thinks of one exercise."""

    due: date
    stability_days: float
    difficulty: float
    last: date


@dataclass(frozen=True)
class Choice:
    """The next exercise and why: `due` is the day it was due, or None for a new one."""

    exercise: str
    due: date | None


def next_form(forms: int, times_tried: int) -> int:
    """Which form of an exercise to give now, counted from 1: they take turns, so none comes twice in a row."""
    return 1 + times_tried % forms


def make_scheduler() -> Scheduler:
    """FSRS-6 with its published weights and 90% wanted recall. No steps of minutes: this is a daily habit."""
    return Scheduler(learning_steps=(), relearning_steps=(), enable_fuzzing=False)


def memories(reviews: Iterable[Review]) -> dict[str, Memory]:
    """The state of every exercise with at least one graded review. `reviews` are in the order they happened."""
    scheduler = make_scheduler()
    cards: dict[str, Card] = {}
    for review in reviews:
        if review.grade is None:
            continue
        card = cards.get(review.exercise) or Card(card_id=0)
        noon = datetime.combine(review.closed, time(12), tzinfo=UTC)
        if card.last_review is not None and noon < card.last_review:
            noon = card.last_review  # the clock was set back; time does not run backwards for a memory
        cards[review.exercise], _ = scheduler.review_card(card, Rating(review.grade), noon)
    return {name: _memory(card) for name, card in cards.items()}


def _memory(card: Card) -> Memory:
    if card.stability is None or card.difficulty is None or card.last_review is None:
        raise ValueError("a reviewed card without a memory")
    return Memory(card.due.date(), card.stability, card.difficulty, card.last_review.date())


def due(known: Mapping[str, Memory], today: date) -> list[str]:
    """What should be reviewed today, the longest overdue first."""
    return sorted(
        (name for name in known if known[name].due <= today), key=lambda name: (known[name].due, name)
    )


def choose(
    offered: Sequence[str], reviews: Sequence[Review], today: date, *, new_per_day: int = NEW_PER_DAY
) -> Choice | None:
    """The next exercise: what is due, else a new one in the order `offered`, else None.

    An exercise put away today without a try does not come back today, and comes after those never seen.
    """
    known = memories(reviews)
    put_away = {review.exercise for review in reviews if review.grade is None and review.closed == today}
    ready = [name for name in due(known, today) if name in offered and name not in put_away]
    if ready:
        return Choice(ready[0], known[ready[0]].due)
    first_seen: dict[str, date] = {}
    for review in reviews:
        first_seen.setdefault(review.exercise, review.opened)
    if sum(1 for day in first_seen.values() if day == today) >= new_per_day:
        return None
    fresh = [name for name in offered if name not in known and name not in put_away]
    fresh.sort(key=lambda name: name in first_seen)
    return Choice(fresh[0], None) if fresh else None
