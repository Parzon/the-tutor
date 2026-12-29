"""Command line entry point.

    the-tutor                 sit down: shows what is open, due or new, then takes the commands below one by one
    the-tutor next [TRACK]    open what is due, or something new (python, ai, rust); --more goes past the daily four
    the-tutor show            the open exercise, your tries and hints
    the-tutor edit            open your file in $EDITOR
    the-tutor try             commit an answer: asks what, why and how sure, then runs it
    the-tutor hint            the next rung, once per try
    the-tutor skip            put the exercise away
    the-tutor museum          confident wrong guesses
    the-tutor progress        are you as sure as you should be, and what was still known days later
    the-tutor due             one line for a reminder
    the-tutor agent           one spoken turn: a JSON request on standard input, JSON lines on standard output

Exit codes: 0 done, 1 refused or not possible now, 2 the command line is wrong.
"""

import argparse
import contextlib
import logging
import os
import shlex
import shutil
import sqlite3
import subprocess
import sys
import textwrap
from collections.abc import Callable, Sequence
from datetime import UTC, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from the_tutor import __version__, agent, screen
from the_tutor.exercises import Exercise, ExerciseError, load, load_spoken
from the_tutor.lesson import Lesson, Sitting
from the_tutor.model import LocalModel
from the_tutor.record import Record, RecordError, reviews
from the_tutor.rules import RefusedError, Try
from the_tutor.sandbox import Sandbox, SandboxError
from the_tutor.schedule import memories
from the_tutor.wording import ModelError, Worded, word_hint

DATA = "~/.local/share/the-tutor"
OWN_EXERCISES = Path(__file__).resolve().parents[2] / "exercises"
MODEL_SECONDS = 40.0
WIDTH = min(shutil.get_terminal_size().columns, 100)
TROUBLE = (RefusedError, RecordError, SandboxError, ExerciseError, sqlite3.Error, OSError)
log = logging.getLogger(__name__)


def _commands(parser: argparse.ArgumentParser, *, required: bool) -> None:
    commands = parser.add_subparsers(dest="command", required=required)
    following = commands.add_parser("next", help="open what is due, or something new")
    following.add_argument("track", nargs="?", choices=("python", "ai", "rust"))
    following.add_argument("--more", action="store_true", help="also past the daily number of new ones")
    attempt = commands.add_parser("try", help="commit an answer and run it")
    attempt.add_argument("--answer")
    attempt.add_argument("--why")
    attempt.add_argument("--sure", type=int)
    for name, about in (
        ("show", "the open exercise"), ("edit", "open your file in $EDITOR"), ("hint", "the next rung"),
        ("skip", "put the exercise away"), ("museum", "confident wrong guesses"),
        ("progress", "sureness and later tests"), ("due", "one line for a reminder"), ("agent", "one spoken turn, JSON in and out"),
    ):  # fmt: skip
        commands.add_parser(name, help=about)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="the-tutor", description="You try first. Then it helps, one step at a time."
    )
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument(
        "--data", type=Path, default=Path(DATA), help=f"record and your files; default {DATA}"
    )
    parser.add_argument(
        "--exercises", type=Path, action="append", help="a folder of exercises; default: its own"
    )
    parser.add_argument("--rust", type=Path, help="a folder with a Rust `toolchain` and `lessons`")
    parser.add_argument("--model", help="address of a local model that may word hints, http://127.0.0.1:9931")
    parser.add_argument("--zone", type=ZoneInfo, default=ZoneInfo("UTC"), help="your time zone, for days")
    parser.add_argument(
        "--now", type=datetime.fromisoformat, help="pretend it is this time; for trials, needs --data"
    )
    _commands(parser, required=False)
    return parser


def _ask(question: str) -> str:
    try:
        return input(question)
    except EOFError:
        raise RefusedError("No answer was given, so nothing was counted.") from None


def _reword_with(url: str) -> Callable[[Exercise, Try, str], Worded]:
    def word(exercise: Exercise, attempt: Try, fixed: str) -> Worded:
        model = LocalModel(url, seconds=MODEL_SECONDS)
        if not model.is_free():
            raise ModelError("the model is down or busy")
        return word_hint(exercise, attempt, fixed, model.complete)

    return word


class Desk:
    """Turns commands into lesson steps and text. Keeps the learner's files, which it creates once and never changes."""

    def __init__(self, lesson: Lesson, work: Path) -> None:
        self.lesson = lesson
        self.work = work

    def file(self, sitting: Sitting) -> Path:
        """The learner's file for this sitting, created from the starting code when it is not there yet."""
        exercise = sitting.exercise
        sign, ending = ("//", "rs") if exercise.language == "rust" else ("#", "py")
        path = self.work / f"{sitting.episode.number:04}-{exercise.name}.{ending}"
        if not path.exists():
            self.work.mkdir(parents=True, exist_ok=True)
            header = "".join(f"{sign} {line}\n" for line in textwrap.wrap(exercise.task, WIDTH))
            temporary = path.with_suffix(".new")
            temporary.write_text(f"{header}\n{exercise.start}", encoding="utf-8")
            temporary.replace(path)
        return path

    def show(self, sitting: Sitting) -> str:
        """The task and what happened so far."""
        name = "" if sitting.exercise.is_prediction else str(self.file(sitting))
        return "\n\n".join(p for p in (screen.task(sitting, name), screen.so_far(sitting.episode)) if p)

    def closing(self, number: int) -> str:
        """When the exercise of this closed episode comes back."""
        episode = self.lesson.record.episode(number)
        known = memories(reviews(self.lesson.record.episodes(), self.lesson.zone))
        return screen.closing(
            episode, known.get(episode.exercise) if episode.grade else None, self.lesson.today()
        )

    def _needed(self) -> Sitting:
        sitting = self.lesson.current()
        if sitting is None:
            raise RefusedError("No exercise is open. Begin with: next")
        return sitting

    def next(self, arguments: argparse.Namespace) -> str:
        """Open the next exercise and show it."""
        found = self.lesson.next(track=arguments.track, more=arguments.more)
        if found is None:
            return "Nothing is due, and today's new ones are done. More anyway: next --more"
        return f"{screen.opened(found[1], self.lesson.today())}\n\n{self.show(found[0])}"

    def attempt(self, arguments: argparse.Namespace) -> str:
        """Ask for what is missing of answer, reason and sureness, then judge."""
        sitting = self._needed()
        if sitting.exercise.is_prediction:
            answer = arguments.answer or _ask("It prints: ")
            why = arguments.why or _ask("Because: ")
        else:
            answer = self.file(sitting).read_text(encoding="utf-8")
            why = (
                arguments.why
                if arguments.why is not None
                else _ask("What did you change, and why? (may be empty) ")
            )
        sure = arguments.sure if arguments.sure is not None else _number(_ask("How sure are you, 0 to 100? "))
        after = self.lesson.attempt(answer, sure, why)
        said = screen.verdict(after)
        return f"{said}\n\n{self.closing(after.episode.number)}" if after.episode.closed_at else said

    def hint(self) -> str:
        """The next rung."""
        after = self.lesson.hint()
        said = screen.hint(after.episode.hints[-1])
        return f"{said}\n\n{self.closing(after.episode.number)}" if after.episode.closed_at else said

    def edit(self) -> str:
        """Open the learner's file in their editor."""
        sitting = self._needed()
        if sitting.exercise.is_prediction:
            raise RefusedError("There is nothing to edit here. Predict what it prints: try")
        subprocess.run([*shlex.split(os.environ.get("EDITOR", "nano")), str(self.file(sitting))], check=False)
        return "Run it with: try"

    def museum(self) -> str:
        """The Museum, with the truth covered for what is open or due."""
        episodes, today = self.lesson.record.episodes(), self.lesson.today()
        known = memories(reviews(episodes, self.lesson.zone))
        still_open = {e.exercise for e in episodes if e.closed_at is None}
        return screen.museum(
            episodes, self.lesson.catalogue,
            lambda name: name in still_open or name not in known or known[name].due <= today, self.lesson.zone,
        )  # fmt: skip

    def progress(self) -> str:
        """Calibration and later tests."""
        episodes = self.lesson.record.episodes()
        known = memories(reviews(episodes, self.lesson.zone))
        return screen.progress(episodes, known, self.lesson.today(), self.lesson.zone)

    def due(self) -> str:
        """One line: is there something to do?"""
        if self.lesson.record.open_one() is not None:
            return "An exercise is open."
        choice = self.lesson.waiting()
        if choice is None:
            return "Nothing to do today."
        return "New exercises are waiting." if choice.due is None else "A review is due."

    def do(self, arguments: argparse.Namespace) -> str:
        """Carry out one command and return what to print."""
        if arguments.command == "skip":
            return self.closing(self.lesson.skip().number)
        if arguments.command == "show":
            return self.show(self._needed())
        if arguments.command in ("next", "try"):
            return {"next": self.next, "try": self.attempt}[arguments.command](arguments)
        simple = {
            "hint": self.hint,
            "edit": self.edit,
            "museum": self.museum,
            "progress": self.progress,
            "due": self.due,
        }
        return simple[arguments.command]()

    def sit(self) -> None:
        """Take commands until quit. Everything is kept as it happens, so leaving at any moment is fine."""
        with contextlib.suppress(ImportError):
            import readline  # noqa: F401 - gives input() a history and arrow keys
        parser = argparse.ArgumentParser(prog="", add_help=False)
        _commands(parser, required=True)
        line = "show" if self.lesson.record.open_one() else "next"
        while line not in ("quit", "exit", "q"):
            try:
                if line in ("help", "?"):
                    print("next, show, edit, try, hint, skip, museum, progress, quit")
                elif line:
                    print(f"\n{screen.fit(self.do(parser.parse_args(shlex.split(line))), WIDTH)}\n")
            except (*TROUBLE, ValueError) as error:
                print(f"\n{error}\n")
            except SystemExit:
                print("Commands: next, show, edit, try, hint, skip, museum, progress, quit\n")
            try:
                line = input("tutor> ").strip()
            except EOFError:
                line = "quit"


def _number(text: str) -> int:
    try:
        return int(text.strip().rstrip("%"))
    except ValueError:
        raise RefusedError(f"{text!r} is not a number from 0 to 100. Nothing was counted.") from None


def main(argv: Sequence[str] | None = None) -> int:
    """Parse the arguments, run the command, return the exit code."""
    parser = _parser()
    arguments = parser.parse_args(argv)
    if arguments.now and (arguments.data == Path(DATA) or arguments.now.tzinfo is None):
        parser.error(
            "--now needs a time zone in the time, and its own --data: it would mix real days with pretended ones"
        )
    data = arguments.data.expanduser().absolute()
    data.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(filename=data / "tutor.log", level=logging.INFO, format="%(asctime)s %(message)s")

    def objected(exercise: str, worded: Worded) -> None:
        log.info("hint for %s not shown (%s): %r", exercise, "; ".join(worded.objections), worded.text)

    try:
        folders = arguments.exercises or [OWN_EXERCISES]
        toolchain = arguments.rust.expanduser().absolute() / "toolchain" if arguments.rust else None
        if arguments.rust:
            folders = [*folders, arguments.rust.expanduser() / "lessons"]
        record = Record(data / "tutor.sqlite3")
        try:
            lesson = Lesson(
                record, {**load(folders), **load_spoken(OWN_EXERCISES / "spoken.toml")}, run=Sandbox(rust=toolchain).run, zone=arguments.zone,
                now=lambda: arguments.now or datetime.now(UTC),
                word=_reword_with(arguments.model) if arguments.model else None, objected=objected,
            )  # fmt: skip
            record.copy_once_a_day(data / "copies", lesson.today())
            if arguments.command == "agent":
                return agent.answer(sys.stdin, sys.stdout, lesson.by_voice())
            desk = Desk(lesson, data / "work")
            if arguments.command is None:
                desk.sit()
            else:
                print(screen.fit(desk.do(arguments), WIDTH))
            return 0
        finally:
            record.close()
    except TROUBLE as error:
        print(error, file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 1


if __name__ == "__main__":
    sys.exit(main())
