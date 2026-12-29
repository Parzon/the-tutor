import pytest

from the_tutor.rules import (
    AGAIN,
    GOOD,
    HARD,
    Hint,
    RefusedError,
    Try,
    check_try,
    grade,
    is_exhibit,
    next_rung,
    plain,
)

START = "def f():\n    pass\n"


def wrong(number, sure=50, answer=""):
    return Try(number, answer or f"a{number}", sure, "", right=False)


def right(number, sure=80):
    return Try(number, "yes", sure, "", right=True)


def given(*after):
    return [Hint(rung, number, "", "file") for rung, number in enumerate(after, start=1)]


def test_no_hint_before_a_try():
    with pytest.raises(RefusedError, match="Try first"):
        next_rung([], [])


def test_one_rung_for_each_try_and_never_the_answer_early():
    tries = []
    for number in range(1, 5):
        tries.append(wrong(number))
        hints = given(*range(1, number))
        assert next_rung(tries, hints) == number
        with pytest.raises(RefusedError, match="Try again|seen the answer"):
            next_rung(tries, given(*range(1, number + 1)))


def test_a_try_without_verdict_or_a_right_one_gets_no_hint():
    with pytest.raises(RefusedError, match="not been judged"):
        next_rung([Try(1, "x", 50, "")], [])
    with pytest.raises(RefusedError, match="solved"):
        next_rung([right(1)], [])


@pytest.mark.parametrize("sure", [None, -1, 101])
def test_sureness_comes_first(sure):
    with pytest.raises(RefusedError):
        check_try("x", sure, "because", [], start="", language="text")


@pytest.mark.parametrize(
    ("answer", "reason"),
    [
        ("", "no answer"),
        (START, "as you got it"),
        ("# a comment\ndef f():\n\n    pass", "as you got it"),
        ("def f(:", "not Python yet in line 1"),
        ("def f():\n    return 1  # other words", "same answer as in try 1"),
    ],
)
def test_what_is_not_a_try(answer, reason):
    before = [wrong(1, answer="def f(): return 1")]
    with pytest.raises(RefusedError, match=reason):
        check_try(answer, 50, "", before, start=START, language="python")


def test_another_way_to_write_the_same_number_is_no_new_try():
    with pytest.raises(RefusedError, match="same answer"):
        check_try("4", 50, "why", [wrong(1, answer="4.0")], start="", language="text")
    assert plain('["a",  1.50]') == plain("['a', 1.5]")
    assert plain("10.0 100 1.05") == "10 100 1.05"


def test_a_file_without_what_the_check_needs_is_not_judged():
    with pytest.raises(RefusedError, match="needs f"):
        check_try("def g(): return 1", 50, "", [], start=START, language="python")


def test_a_real_change_is_a_try():
    before = [wrong(1, answer="def f(): return 1")]
    check_try("def f(): return 2", 0, "", before, start=START, language="python")
    check_try("fn main() { let x = 1; }", 100, "", [], start="fn main() { x = 1; }", language="rust")


def test_a_rust_comment_is_not_a_change():
    with pytest.raises(RefusedError, match="as you got it"):
        check_try("fn main() {\n// TODO\n}", 50, "", [], start="fn main() {}", language="rust")


def test_a_prediction_needs_a_reason():
    with pytest.raises(RefusedError, match="Say why"):
        check_try("[1]", 50, "  ", [], start="", language="text")


@pytest.mark.parametrize(
    ("tries", "hints", "is_code", "expected"),
    [
        ([], [], False, None),
        ([right(1)], [], False, GOOD),
        ([right(1, sure=30)], [], False, HARD),
        ([wrong(1), right(2)], [], False, AGAIN),
        ([wrong(1), right(2)], [], True, HARD),
        ([wrong(1), right(2)], given(1), True, AGAIN),
        ([wrong(1)], [], False, AGAIN),
    ],
)
def test_only_unaided_work_counts(tries, hints, is_code, expected):
    assert grade(tries, hints, is_code=is_code) == expected


def test_the_museum_takes_confident_and_wrong():
    assert is_exhibit(wrong(1, sure=70))
    assert not is_exhibit(wrong(1, sure=69))
    assert not is_exhibit(right(1, sure=100))
    assert not is_exhibit(Try(1, "x", 100, ""))
