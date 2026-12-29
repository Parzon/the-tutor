import pytest

from the_tutor.guard import problems

LATE = "[2, 2, 2] [0, 1, 2]"


@pytest.fixture
def check(catalogue):
    def run(name, hint, actual="", fixed="", answer="", also_new_words=False):
        exercise = catalogue[name]
        found = problems(
            hint, exercise, actual, [fixed, answer], [exercise.title, exercise.task, exercise.start]
        )
        return [f for f in found if also_new_words or not f.startswith("says more")]

    return run


def test_a_good_hint_passes(check):
    hint = "You expect each lambda to keep a value. What does `i` stand for at the moment `f()` is called?"
    assert check("late-names", hint, LATE) == []


@pytest.mark.parametrize(
    "hint",
    [
        "It prints [2, 2, 2] [0, 1, 2]. Do you see why?",
        "The first list is [2,2,2]. What about the second?",
        "All three functions return the last value.",
        "Think again:\n```\nprint(2)\n```",
        "",
        "word " * 91,
    ],
)
def test_a_prediction_given_away_or_unusable(check, hint):
    assert check("late-names", hint, LATE)


@pytest.mark.parametrize(
    ("name", "hint"),
    [
        ("few-at-a-time", "What about a semaphore?"),
        ("few-at-a-time", "Look at `async with places`."),
        ("calm-softmax", "What if you subtract the largest score first?"),
        ("lazy-groups", "Could islice() help you here?"),
    ],
)
def test_code_given_away(check, name, hint):
    assert check(name, hint)


@pytest.mark.parametrize(
    "hint",
    [
        "The cache needs 7 GiB more. Why?",
        "Have you called `functools.partial`?",
        "Read https://example.org first. What does it say?",
    ],
)
def test_what_no_fact_contains_is_refused(check, hint):
    assert check("late-names", hint, LATE)


def test_what_the_learner_wrote_may_be_repeated(check):
    hint = "You wrote `my_total` and expected 41. Where does it change?"
    assert check("calm-softmax", hint)
    assert check("calm-softmax", hint, answer="my_total = 41") == []


def test_a_hint_may_not_say_much_that_the_fixed_one_does_not(check):
    fixed = "exp(1000) has no float. Is it the size of the scores that matters, or the distance between them?"
    close = (
        "You used exp(1000), and it has no float. Is the size of the scores what matters, or the distance?"
    )
    more = "The scores overflow. Moving all of them until the greatest becomes zero leaves every ratio untouched, right?"
    assert check("calm-softmax", close, fixed=fixed, also_new_words=True) == []
    assert "says more than the fixed hint" in check("calm-softmax", more, fixed=fixed, also_new_words=True)[0]
