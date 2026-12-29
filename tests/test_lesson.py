from datetime import UTC
from zoneinfo import ZoneInfo

import pytest
from conftest import EXERCISES

from the_tutor.lesson import Lesson
from the_tutor.rules import RefusedError
from the_tutor.sandbox import SandboxError
from the_tutor.wording import ModelError, Worded


@pytest.fixture
def make(record, catalogue, local_run, clock):
    def lesson(only=None, **changes):
        chosen = {only: catalogue[only]} if only else catalogue
        return Lesson(record, chosen, **{"run": local_run, "now": clock, "zone": UTC, **changes})

    return lesson


def mistake(name, check):
    return (EXERCISES / name / f"wrong_{check}.py").read_text()


def test_the_whole_ladder_ends_with_the_answer_and_a_return_tomorrow(make, clock):
    lesson = make("late-names")
    lesson.next()
    with pytest.raises(RefusedError, match="Try first"):
        lesson.hint()
    for number, answer in enumerate(["[2,2,2] [2,2,2]", "1", "2", "3"], start=1):
        assert lesson.attempt(answer, 90, "because").episode.tries[-1].right is False
        after = lesson.hint()
        assert after.episode.hints[-1].rung == number
        shown = after.episode.hints[-1].text
        assert ("[2, 2, 2] [0, 1, 2]" in shown) == (number == 4)
        if number < 4:
            with pytest.raises(RefusedError, match="Try again"):
                lesson.hint()
    assert (after.episode.outcome, after.episode.grade) == ("shown", 1)
    assert lesson.next(more=True) is None
    clock.later(days=1)
    assert lesson.next()[1].due == clock.now.date()


def test_the_first_hint_answers_the_mistake_that_was_made(make):
    lesson = make("few-at-a-time")
    lesson.next()
    lesson.attempt(mistake("few-at-a-time", "check_they_do_run_together"), 60, "")
    assert "which line is your function standing on" in lesson.hint().episode.hints[0].text


def test_code_solved_after_two_runs_without_help(make, catalogue):
    lesson = make("calm-softmax")
    lesson.next()
    lesson.attempt(mistake("calm-softmax", "check_very_negative_scores"), 80, "")
    after = lesson.attempt(catalogue["calm-softmax"].solution, 80, "")
    assert (after.episode.outcome, after.episode.grade) == ("solved", 2)
    assert lesson.current() is None


def test_a_kill_during_the_run_loses_nothing_and_judges_once(make, local_run):
    def dies(files, what):
        raise KeyboardInterrupt

    lesson = make("late-names", run=dies)
    lesson.next()
    with pytest.raises(KeyboardInterrupt):
        lesson.attempt("[2,2,2] [2,2,2]", 95, "same code")
    again = make("late-names")
    sitting = again.current()
    assert [(t.answer, t.sure, t.right) for t in sitting.episode.tries] == [("[2,2,2] [2,2,2]", 95, False)]
    assert again.current() == sitting


def test_a_sandbox_that_is_down_is_not_a_wrong_answer(make):
    def down(files, what):
        raise SandboxError("Docker is down")

    make("late-names").next()
    with pytest.raises(SandboxError):
        make("late-names", run=down).attempt("x", 100, "because")
    with pytest.raises(SandboxError):
        make("late-names", run=down).hint()
    assert make("late-names").current().episode.tries[0].right is False


def test_the_model_only_rewords_and_only_what_it_may(make):
    asked = []

    def word(exercise, attempt, fixed):
        asked.append(fixed)
        return Worded(f"other words {len(asked)}")

    lesson = make("late-names", word=word)
    lesson.next()
    for answer in "1234":
        lesson.attempt(answer, 10, "a guess")
        after = lesson.hint()
    assert [hint.worded_by for hint in after.episode.hints] == ["model", "model", "file", "file"]
    assert after.episode.hints[1].text.endswith("programming.html")
    assert len(asked) == 2


def test_an_objection_or_a_silent_model_means_the_fixed_hint(make, catalogue):
    heard = []

    def bad(exercise, attempt, fixed):
        return Worded("It prints 2", ("says the answer",))

    def silent(exercise, attempt, fixed):
        raise ModelError("down")

    lesson = make("late-names", word=bad, objected=lambda name, worded: heard.append(name))
    lesson.next()
    lesson.attempt("1", 10, "a guess")
    assert lesson.hint().episode.hints[0].text == catalogue["late-names"].question
    assert heard == ["late-names"]
    lesson = make("late-names", word=silent)
    lesson.attempt("2", 10, "a guess")
    assert lesson.hint().episode.hints[1].worded_by == "file"


def test_one_open_exercise_and_putting_it_away(make, clock):
    lesson = make()
    first, _ = lesson.next()
    with pytest.raises(RefusedError, match="open"):
        lesson.next()
    lesson.skip()
    second, _ = lesson.next()
    assert second.exercise.name != first.exercise.name
    with pytest.raises(RefusedError, match="No exercise is open"):
        lesson.skip()
        lesson.skip()


def test_a_track_can_be_chosen_for_new_ones(make):
    assert make().next(track="python")[0].exercise.track == "python"


def test_the_day_is_the_learners_day(make, clock):
    assert make(zone=ZoneInfo("Asia/Kolkata")).today().day == 29
    clock.later(hours=5)
    assert make(zone=ZoneInfo("Asia/Kolkata")).today().day == 30
    assert make().today().day == 29


def test_an_exercise_whose_folder_is_gone_can_still_be_put_away(make, record, clock):
    record.open_episode("gone", clock())
    with pytest.raises(RefusedError, match="skip"):
        make().current()
    assert make().skip().outcome == "skipped"


def test_a_review_comes_in_another_form_and_the_museum_remembers_which(make, clock, catalogue):
    lesson = make("late-names")
    programs = []
    for answer in ("[2,2,2] [0,1,2]", "[10,20] [20,20]", "['z','z','z'] ['x','y','z']"):
        sitting, _ = lesson.next(more=True)
        programs.append(sitting.exercise.start)
        assert lesson.attempt("[2,2,2] [2,2,2]", 90, "from memory").episode.tries[0].right is False
        assert lesson.attempt(answer, 90, "thought through").episode.outcome == "solved"
        clock.later(days=30)
    assert len(set(programs)) == 3
    assert lesson.next()[0].exercise == catalogue["late-names"]


def test_an_exercise_put_away_untried_comes_back_in_the_same_form(make, clock):
    lesson = make("late-names")
    lesson.next()
    lesson.skip()
    clock.later(days=1)
    assert lesson.next()[0].episode.form == 1
