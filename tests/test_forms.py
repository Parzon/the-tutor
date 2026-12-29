"""Every form of an exercise asks for the same right idea. Shown by running, not by reading.

A prediction has idea.py: the idea written down as a rule that never runs the program, and each known wrong belief as
another rule. The one rule must foretell every form, and every belief must fail in every form.

For code the first form's solution and known mistakes are carried over (dress.py gives them the shape of the other form).
The idea of the first form must pass there, and every mistake must fail at the same check.
"""

import re
import runpy
import tomllib

import pytest
from conftest import EXERCISES

from the_tutor.exercises import ExerciseError, load, load_spoken, swap
from the_tutor.guard import gives_away
from the_tutor.judge import judge, told
from the_tutor.ladder import rung
from the_tutor.rules import Try, essence, plain
from the_tutor.schedule import next_form

ALL = load([EXERCISES])
SPOKEN = load_spoken(EXERCISES / "spoken.toml")
FORMS = [(name, number) for name, e in ALL.items() for number in range(1, 2 + len(e.others))]
PREDICT = [(name, number) for name, number in FORMS if ALL[name].is_prediction]
WRITE = [(name, number) for name, number in FORMS if not ALL[name].is_prediction and number > 1]


def test_every_exercise_has_other_forms():
    assert all(len(e.others) >= (2 if e.is_prediction else 1) for e in ALL.values())
    assert all(len(e.others) == 1 for e in SPOKEN.values())


@pytest.mark.parametrize(("name", "number"), PREDICT)
def test_one_idea_foretells_every_form_and_every_wrong_belief_fails(name, number, local_run):
    exercise = ALL[name].form(number)
    idea = runpy.run_path(str(EXERCISES / name / "idea.py"))
    assert len(idea["FORMS"]) == 1 + len(ALL[name].others)
    values = idea["FORMS"][number - 1]
    actual = judge(exercise, "something else", local_run).actual
    assert plain(idea["right"](**values)) == plain(actual)
    foretold = [plain(wrong(**values)) for wrong in idea["WRONG"]]
    assert foretold == [plain(mistake.when) for mistake in exercise.mistakes]
    assert plain(actual) not in foretold


@pytest.mark.parametrize("name", [name for name, number in PREDICT if number == 1])
def test_the_answer_to_one_form_is_wrong_for_the_others(name, local_run):
    exercise = ALL[name]
    forms = [exercise.form(number) for number in range(1, 2 + len(exercise.others))]
    actual = [plain(judge(form, "something else", local_run).actual) for form in forms]
    assert len(set(actual)) == len(forms)


def carried_over(name, number, stem):
    """Code of the first form in the shape of form `number`."""
    table = tomllib.loads((EXERCISES / name / "exercise.toml").read_text())["form"][number - 2]
    code = swap((EXERCISES / name / f"{stem}.py").read_text(), table.get("rename", []))
    dress = EXERCISES / name / f"form_{number}" / "dress.py"
    return code + ("\n\n" + dress.read_text() if dress.exists() else "")


@pytest.mark.parametrize(("name", "number"), WRITE)
def test_the_right_idea_carries_over_and_each_mistake_fails_at_the_same_check(name, number, local_run):
    form = ALL[name].form(number)
    assert not judge(form, form.start, local_run).right
    for code in (form.solution, carried_over(name, number, "solution")):
        verdict = judge(form, code, local_run)
        assert verdict.right, verdict.output
    for mistake in form.mistakes:
        verdict = judge(form, carried_over(name, number, f"wrong_{mistake.when}"), local_run)
        assert (verdict.right, verdict.failed) == (False, mistake.when), verdict.output


@pytest.mark.parametrize(("name", "number"), WRITE)
def test_the_solution_of_the_first_form_is_no_answer_to_the_other(name, number, local_run):
    form = ALL[name].form(number)
    assert essence(form.solution, "python") != essence(ALL[name].solution, "python")
    assert not judge(form, ALL[name].solution, local_run).right


@pytest.mark.parametrize(("name", "number"), [(name, number) for name, number in FORMS if number > 1])
def test_no_hint_of_a_form_gives_its_answer_away(name, number, local_run):
    form = ALL[name].form(number)
    actual = judge(form, "something else", local_run).actual if form.is_prediction else ""
    for mistake in (None, *form.mistakes):
        for step in (1, 2):
            given = rung(form, step, Try(1, "", 90, ""), mistake)
            text = f"{given.words} {given.attached}"
            facts = "\n".join([form.title, form.task, form.start, text if step == 2 else ""])
            assert gives_away(text, form, actual, facts) == []


TURNED = {  # name: (said and right, said and wrong)
    "name-lookup": ("The last one", "the first value"),
    "cache-contents": ("the queries", "the values"),
    "prompt-order": ("nothing at all", "all of it"),
    "retry-what": ("an idempotency key", "a timestamp"),
    "base-rate": ("probably a false alarm", "it's real"),
    "lora-merge": ("the alpha over r scaling", "to quantize"),
    "loss-shift": ("after the tenth", "after token eleven"),
    "softmax-shift": ("not at all", "the larger ones get higher"),
    "temperature-up": ("I lower it", "raise it"),
    "kappa-why": ("you'd get that by always saying good", "the sample is too small"),
    "atomic-file": ("a half written file", "the old file"),
    "utf8-cut": ("anything with emoji", "very long text"),
    "gather-order": ("No, I'd use as_completed", "yes"),
    "super-means": ("that's not a bug, it follows the resolution order", "that must be a bug"),
    "data-descriptor": ("dunder set", "dunder get"),
    "float-order": ("add it at the end", "first"),
    "speculative-quality": ("no, only slower", "yes, they do"),
    "chain-errors": ("ninety-five", "about eighty percent"),
    "semaphore-word": ("all of them", "only three"),
    "top-p-cross": ("just one", "none"),
}


def test_the_turned_questions():
    assert set(TURNED) == set(SPOKEN)
    for name, exercise in SPOKEN.items():
        form = exercise.form(2)
        assert form.task != exercise.task, name
        right, wrong = TURNED[name]
        assert (told(form, right), told(form, wrong)) == (True, False), name
        assert form.answer != exercise.answer, name
        for hint in (form.question, form.pointer):
            assert not re.search(rf"\b{re.escape(form.answer.split('.')[0])}\b", hint, re.IGNORECASE), name
        assert form.task.endswith("?"), name
        assert told(form, "bananas") is None, name


def test_the_forms_take_turns():
    assert [next_form(3, tried) for tried in range(5)] == [1, 2, 3, 1, 2]
    assert [next_form(1, tried) for tried in range(3)] == [1, 1, 1]


def test_a_form_that_does_not_exist_is_an_error():
    with pytest.raises(ExerciseError, match="has no form 9"):
        ALL["late-names"].form(9)
