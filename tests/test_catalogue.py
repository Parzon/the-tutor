"""Every exercise is checked by running it: the start fails, the solution passes, known mistakes are recognised."""

import subprocess
import sys

import pytest
from conftest import EXERCISES

from the_tutor.exercises import ExerciseError, load
from the_tutor.guard import gives_away
from the_tutor.judge import judge, plain
from the_tutor.ladder import known_mistake, rung
from the_tutor.rules import Try

ALL = load([EXERCISES])
PREDICT = [name for name, exercise in ALL.items() if exercise.is_prediction]
WRITE = [name for name, exercise in ALL.items() if not exercise.is_prediction]


def test_thirty_exercises_and_the_tracks_take_turns():
    assert len(ALL) == 30
    assert [exercise.track for exercise in ALL.values()][:4] == ["ai", "python", "ai", "python"]


@pytest.mark.parametrize("name", WRITE)
def test_the_start_fails_and_the_solution_passes(name, local_run):
    assert not judge(ALL[name], ALL[name].start, local_run).right
    verdict = judge(ALL[name], ALL[name].solution, local_run)
    assert verdict.right, verdict.output


@pytest.mark.parametrize("name", WRITE)
def test_each_known_mistake_fails_first_where_the_file_says(name, local_run):
    assert ALL[name].mistakes
    for mistake in ALL[name].mistakes:
        wrong = (EXERCISES / name / f"wrong_{mistake.when}.py").read_text()
        verdict = judge(ALL[name], wrong, local_run)
        assert (verdict.right, verdict.failed) == (False, mistake.when), verdict.output


@pytest.mark.parametrize("name", PREDICT)
def test_a_program_prints_one_line_and_known_mistakes_are_wrong(name, local_run):
    actual = judge(ALL[name], "something else", local_run).actual
    assert len(actual.splitlines()) == 1
    assert judge(ALL[name], actual, local_run).right
    assert len(ALL[name].mistakes) >= 2
    for mistake in ALL[name].mistakes:
        assert mistake.when == plain(mistake.when) != plain(actual)


@pytest.mark.parametrize("name", ALL)
def test_the_solved_example_prints_what_it_says(name):
    done = subprocess.run(
        [sys.executable, "-I", "-c", ALL[name].example],
        capture_output=True,
        text=True,
        timeout=20,
        check=False,
    )
    said = ALL[name].example.splitlines()[-1].removeprefix("# prints: ")
    assert done.stdout.strip() == said, done.stderr


@pytest.mark.parametrize("name", ALL)
def test_no_fixed_hint_before_the_last_gives_the_answer_away(name, local_run):
    exercise = ALL[name]
    actual = judge(exercise, "something else", local_run).actual if exercise.is_prediction else ""
    for mistake in (None, *exercise.mistakes):
        for number in (1, 2):
            given = rung(exercise, number, Try(1, "", 90, ""), mistake)
            text = f"{given.words} {given.attached}"
            facts = "\n".join([exercise.title, exercise.task, exercise.start, text if number == 2 else ""])
            assert gives_away(text, exercise, actual, facts) == []
        if mistake:
            made = Try(1, mistake.when, 90, "", failed=mistake.when)
            assert known_mistake(exercise, made, plain(mistake.when)) == mistake


def test_a_broken_folder_is_named(tmp_path):
    (tmp_path / "half").mkdir()
    (tmp_path / "half" / "exercise.toml").write_text('kind = "predict"\n')
    with pytest.raises(ExerciseError, match="half"):
        load([tmp_path])
    with pytest.raises(ExerciseError, match="no exercises"):
        load([tmp_path / "nowhere"])
