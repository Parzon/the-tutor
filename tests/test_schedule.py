"""FSRS-6 against the values its own project publishes in py-fsrs 6.3.5, tests/test_basic.py, and our use of it."""

from datetime import UTC, date, datetime, timedelta

import pytest
from fsrs import Card, Rating, Scheduler

from the_tutor.schedule import Review, choose, due, make_scheduler, memories

MONDAY = date(2026, 12, 28)


def finished(exercise, day, grade=3):
    return Review(exercise, day, day, grade)


def test_the_published_intervals():
    scheduler, card, at = Scheduler(enable_fuzzing=False), Card(), datetime(2022, 11, 29, 12, 30, tzinfo=UTC)
    intervals = []
    for grade in (3, 3, 3, 3, 3, 3, 1, 1, 3, 3, 3, 3, 3):
        card, _ = scheduler.review_card(card, Rating(grade), at)
        intervals.append((card.due - card.last_review).days)
        at = card.due
    assert intervals == [0, 2, 11, 46, 163, 498, 0, 0, 2, 4, 7, 12, 21]


def test_the_published_memory_state():
    scheduler, card, at = Scheduler(), Card(), datetime(2022, 11, 29, 12, 30, tzinfo=UTC)
    for grade, wait in zip((1, 3, 3, 3, 3, 3), (0, 0, 1, 3, 8, 21), strict=True):
        at += timedelta(days=wait)
        card, _ = scheduler.review_card(card, Rating(grade), at)
    assert card.stability == pytest.approx(53.62691, abs=1e-4)
    assert card.difficulty == pytest.approx(6.3574867, abs=1e-4)


def by_the_formulas(reviews):
    """FSRS-6 written out from its published formulas, for reviews at least one day apart: (stability, difficulty)."""
    w = make_scheduler().parameters
    factor = 0.9 ** (-1 / w[20]) - 1

    def first_difficulty(g):
        return w[4] - 2.718281828459045 ** (w[5] * (g - 1)) + 1

    stability = difficulty = last = None
    for day, g in reviews:
        if stability is None:
            stability, difficulty = w[g - 1], min(max(first_difficulty(g), 1), 10)
        else:
            recall = (1 + factor * (day - last).days / stability) ** -w[20]
            if g == 1:
                long_term = (
                    w[11]
                    * difficulty ** -w[12]
                    * ((stability + 1) ** w[13] - 1)
                    * 2.718281828459045 ** (w[14] * (1 - recall))
                )
                stability = min(long_term, stability / 2.718281828459045 ** (w[17] * w[18]))
            else:
                bonus = {2: w[15], 3: 1, 4: w[16]}[g]
                stability *= (
                    1
                    + 2.718281828459045 ** w[8]
                    * (11 - difficulty)
                    * stability ** -w[9]
                    * (2.718281828459045 ** (w[10] * (1 - recall)) - 1)
                    * bonus
                )
            damped = difficulty - w[6] * (g - 3) * (10 - difficulty) / 9
            difficulty = min(max(w[7] * first_difficulty(4) + (1 - w[7]) * damped, 1), 10)
        last = day
    return stability, difficulty


@pytest.mark.parametrize("number", range(20))
def test_twenty_histories_against_the_formulas(number):
    grades = [1 + (number * 7 + step * step * 3 + step) % 3 for step in range(2 + number % 6)]
    days, day = [], MONDAY
    for step in range(len(grades)):
        days.append(day)
        day += timedelta(days=1 + (number + step * 5) % 17)
    history = [finished("x", day, grade) for day, grade in zip(days, grades, strict=True)]
    memory = memories(history)["x"]
    stability, difficulty = by_the_formulas(list(zip(days, grades, strict=True)))
    assert memory.stability_days == pytest.approx(stability, rel=1e-6)
    assert memory.difficulty == pytest.approx(difficulty, rel=1e-6)


def test_a_failed_exercise_comes_back_the_next_day_and_a_known_one_later_each_time():
    assert memories([finished("x", MONDAY, 1)])["x"].due == MONDAY + timedelta(days=1)
    history, waits = [], []
    day = MONDAY
    for _ in range(4):
        history.append(finished("x", day))
        due_on = memories(history)["x"].due
        waits.append((due_on - day).days)
        day = due_on
    assert waits == sorted(waits)
    assert waits[0] == 2
    assert waits[-1] > 30


def test_what_was_put_away_untried_is_no_review_and_waits_a_day():
    history = [Review("a", MONDAY, MONDAY, None)]
    assert memories(history) == {}
    assert choose(["a", "b"], history, MONDAY).exercise == "b"
    assert choose(["a"], history, MONDAY) is None
    assert choose(["a", "b"], history, MONDAY + timedelta(days=1)).exercise == "b"


def test_due_comes_before_new_and_the_longest_overdue_first():
    history = [
        finished("late", MONDAY - timedelta(days=9), 1),
        finished("later", MONDAY - timedelta(days=3), 1),
    ]
    assert due(memories(history), MONDAY) == ["late", "later"]
    choice = choose(["new", "later", "late"], history, MONDAY)
    assert (choice.exercise, choice.due) == ("late", MONDAY - timedelta(days=8))


def test_new_ones_are_limited_each_day_and_none_left_is_fine():
    names = [f"n{i}" for i in range(6)]
    history = [finished(name, MONDAY) for name in names[:4]]
    assert choose(names, history, MONDAY) is None
    assert choose(names, history, MONDAY, new_per_day=5).exercise == "n4"
    assert choose([], [], MONDAY) is None


def test_an_exercise_that_no_longer_exists_is_not_offered():
    assert choose(["b"], [finished("gone", MONDAY - timedelta(days=30), 1)], MONDAY).exercise == "b"


def test_a_clock_that_was_set_back_does_no_harm():
    memory = memories([finished("x", MONDAY), finished("x", MONDAY - timedelta(days=5))])["x"]
    assert memory.last == MONDAY
