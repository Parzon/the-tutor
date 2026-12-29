import io
import json
from datetime import UTC
from pathlib import Path

import pytest
from conftest import EXERCISES

from the_tutor import agent, speech
from the_tutor.exercises import load_spoken
from the_tutor.judge import told
from the_tutor.lesson import Lesson
from the_tutor.rules import RefusedError

ANSWERS = Path(__file__).with_name("spoken_answers.json")
SPOKEN = load_spoken(EXERCISES / "spoken.toml")
SAID = {  # name: (said and right, said and wrong)
    "name-lookup": ("When it's called, not when it's defined.", "At the moment it is defined."),
    "cache-contents": ("the keys and the values", "queries and keys"),
    "prompt-order": ("At the very end", "at the beginning"),
    "retry-what": ("It has to be idempotent", "it must be atomic"),
    "base-rate": ("Most of them are good, actually", "mostly bad ones"),
    "lora-merge": ("You merge it into the weights", "quantize it"),
    "loss-shift": ("the eleventh", "token ten"),
    "softmax-shift": ("They don't change", "They get larger"),
    "temperature-up": ("flatter", "sharper"),
    "kappa-why": ("Cohen's kappa", "precision"),
    "atomic-file": ("Rename it over the old one", "copy it over"),
    "utf8-cut": ("per complete line", "per chunk"),
    "gather-order": ("in the order I passed them in", "whichever finishes first"),
    "super-means": ("the method resolution order", "depth first"),
    "data-descriptor": ("the property wins", "the instance dictionary"),
    "float-order": ("associativity", "commutativity"),
    "speculative-quality": ("only speed", "quality"),
    "chain-errors": ("about thirty-six percent", "ninety-five percent"),
    "semaphore-word": ("a semaphore", "a lock"),
    "top-p-cross": ("it is kept", "dropped"),
}


@pytest.fixture
def say(record, catalogue, clock):
    lesson = Lesson(record, {**catalogue, **SPOKEN}, run=None, now=clock, zone=UTC, place="voice")

    def turn(said):
        out = io.StringIO()
        assert agent.answer(io.StringIO(json.dumps({"request": "x", "said": said})), out, lesson) == 0
        lines = [json.loads(line) for line in out.getvalue().splitlines()]
        return lines[-1]["reply"]

    turn.lesson = lesson
    return turn


def test_every_question_tells_right_from_wrong():
    assert set(SAID) == set(SPOKEN)
    for name, (right, wrong) in SAID.items():
        assert told(SPOKEN[name], right) is True, name
        assert told(SPOKEN[name], wrong) is False, name
        assert told(SPOKEN[name], "bananas") is None, name


def test_while_an_answer_is_awaited_every_reply_ends_with_a_question(say):
    for said in ("quiz me", "hint", "bananas", "I don't know", "when made", "eighty", "hint", "repeat"):
        assert say(said).endswith("?"), said
    assert not say("stop").endswith("?")


def test_no_spoken_question_or_hint_contains_its_answer():
    for exercise in SPOKEN.values():
        for text in (exercise.question, exercise.pointer, exercise.example):
            assert exercise.answer.split(".")[0].lower() not in text.lower()


@pytest.mark.parametrize(
    ("said", "sure", "rest"),
    [
        ("When it is called, I'm eighty percent sure.", 80, "when it is called"),
        ("the end, 95% sure", 95, "the end"),
        ("sure about ninety", 90, ""),
        ("I'm not sure", 20, ""),
        ("I'm pretty sure it's flatter", 75, "i'm it's flatter"),
        ("a guess: flatter", 20, "flatter"),
        ("fifty-fifty", 50, ""),
        ("about thirty-six percent", None, "about thirty-six percent"),
        ("thirty six percent and I am a hundred percent sure", 100, "thirty six percent"),
    ],
)
def test_how_sure(said, sure, rest):
    assert speech.sureness(said) == (sure, rest)


def test_a_number_alone_counts_only_when_asked():
    assert speech.sureness("Eighty-five.", was_asked=True) == (85, "")
    assert speech.sureness("about 70 percent", was_asked=True) == (70, "")
    assert speech.sureness("85") == (None, "85")
    assert speech.sureness("140", was_asked=True)[0] is None


@pytest.mark.parametrize(
    ("said", "wish"),
    [
        ("Give me a hint, please.", "hint"),
        ("give me a hint please", "hint"),
        ("Hint!", "hint"),
        ("What is due today?", "due"),
        ("Quiz me", "begin"),
        ("Ask the tutor to quiz me", "begin"),
        ("Hey tutor, what is due today?", "due"),
        ("let's start a review", "begin"),
        ("skip this one", "skip"),
        ("say that again", "repeat"),
        ("Yes, try again.", "repeat"),
        ("a hint", "hint"),
        ("that's enough", "stop"),
        ("at the start", None),
        ("the next one", None),
    ],
)
def test_commands_are_the_whole_of_what_was_said(said, wish):
    assert speech.command(said) == wish


def test_a_spoken_review(say, clock):
    assert "new question" in say("what is due today")
    assert "When does it look up" in say("Quiz me.")
    assert "Try first" in say("give me a hint")
    assert "guess" in say("I don't know")
    assert "did not count" in say("something with bananas")
    assert say("when it is defined") == agent.HOW_SURE
    assert "No. You were 90 percent sure. It goes to the Museum." in say("ninety")
    assert "loop" in say("hint")
    assert "Try again" in say("hint")
    last = say("when it is called, I'm eighty percent sure")
    assert last.startswith("Right.")
    assert last.endswith("compute them again?")
    assert "New. Which two tensors" in last
    say("stop")
    clock.later(days=1)
    assert "One spoken question is due" in say("what's due")


def test_a_command_in_other_words_comes_through_the_request(say):
    out = io.StringIO()
    asked = {"request": "Quiz me", "said": "I feel like learning something"}
    agent.answer(io.StringIO(json.dumps(asked)), out, say.lesson)
    assert "When does it look up" in out.getvalue()


def test_a_question_that_waits_says_so(say):
    def reply(said, **more):
        out = io.StringIO()
        agent.answer(io.StringIO(json.dumps({"said": said, **more})), out, say.lesson)
        return json.loads(out.getvalue())

    assert "expects" not in reply("hello")
    assert reply("quiz me")["expects"] == {"for_seconds": agent.WAIT_SECONDS}
    assert reply("hint", answering=True)["expects"]
    assert reply("bananas", answering=True)["expects"]
    assert "expects" not in reply("what is due", answering=True)
    assert reply("when it is made, seventy percent sure", answering=True)["expects"]
    assert reply("when it is called, seventy percent sure", answering=True)["expects"]  # the next question
    assert "expects" not in reply("enough", answering=True)


def test_an_awaited_answer_is_never_taken_for_a_wish(say):
    def reply(said, request, **more):
        out = io.StringIO()
        agent.answer(io.StringIO(json.dumps({"said": said, "request": request, **more})), out, say.lesson)
        return json.loads(out.getvalue())["reply"]

    reply("quiz me", "")
    assert "did not count" in reply("the garbage collector", "Quiz me", answering=True)
    assert "When does it look up" in reply("I would like some practice", "Quiz me")
    assert reply("when it is made", "Quiz me") == agent.HOW_SURE


def test_the_voice_and_the_desk_do_not_disturb_each_other(say, record, catalogue, clock):
    say("quiz me")
    desk = Lesson(record, {**catalogue, **SPOKEN}, run=None, now=clock, zone=UTC)
    assert not desk.next()[0].exercise.is_recall
    assert say.lesson.current().exercise.is_recall


def test_the_answer_only_on_the_last_rung(say):
    say("quiz me")
    answer = SPOKEN["name-lookup"].answer
    for number, wrong in enumerate(["when defined", "when created", "when made", "when written"], start=1):
        assert "try again" in say(f"{wrong}, fifty percent sure")
        assert (answer in say("hint")) == (number == 4)
    assert say.lesson.current() is None


def test_a_draft_survives_the_end_of_the_program_and_a_better_answer_replaces_it(say, record):
    say("quiz me")
    say("when it is defined")
    assert record.draft(1) == ("when it is defined", False)
    assert say("no, when it is called") == agent.HOW_SURE
    assert say("very sure").startswith("Right.")
    assert record.draft(1) == ("", False)


def test_an_answer_nobody_thought_of_can_be_made_to_count(say):
    say("quiz me")
    assert "count it" in say("it depends on the garbage collector, eighty percent sure")
    assert say.lesson.current().episode.tries == ()
    assert say("Count it.") == agent.HOW_SURE
    assert "No. You were 80 percent sure." in say("eighty")
    assert "loop" in say("give me a hint")


@pytest.mark.parametrize("part", ["used", "fresh"])
def test_no_way_to_answer_is_judged_wrongly(part):
    """Asking again is allowed; a wrong verdict is not."""
    answers = json.loads(ANSWERS.read_text())[part]
    told_so = [
        (told(SPOKEN[name], said), bool(right)) for name, ways in answers.items() for said, right in ways
    ]
    assert [verdict for verdict, right in told_so if verdict not in (right, None)] == []
    assert sum(1 for verdict, _ in told_so if verdict is None) <= {"used": 1, "fresh": 13}[part]


def test_nonsense_is_an_error_and_silence_repeats_the_question(say):
    with pytest.raises(RefusedError):
        agent.answer(io.StringIO("no json"), io.StringIO(), say.lesson)
    with pytest.raises(RefusedError):
        agent.answer(io.StringIO("[]"), io.StringIO(), say.lesson)
    assert "due today" in say("hello")
