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
import shlex
import sqlite3
import sys
from collections.abc import Callable, Sequence
from datetime import UTC, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from the_tutor import __version__, agent, screen
from the_tutor.desk import WIDTH, Desk
from the_tutor.exercises import Exercise, ExerciseError, load, load_spoken
from the_tutor.lesson import Lesson
from the_tutor.model import LocalModel
from the_tutor.record import Record, RecordError
from the_tutor.rules import RefusedError, Try
from the_tutor.sandbox import Sandbox, SandboxError
from the_tutor.wording import ModelError, Worded, word_hint

DATA = "~/.local/share/the-tutor"
OWN_EXERCISES = Path(__file__).resolve().parents[2] / "exercises"
MODEL_SECONDS = 40.0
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


def _reword_with(url: str) -> Callable[[Exercise, Try, str], Worded]:
    def word(exercise: Exercise, attempt: Try, fixed: str) -> Worded:
        model = LocalModel(url, seconds=MODEL_SECONDS)
        if not model.is_free():
            raise ModelError("the model is down or busy")
        return word_hint(exercise, attempt, fixed, model.complete)

    return word


def sit(desk: Desk) -> None:
    """Take commands until quit. Everything is kept as it happens, so leaving at any moment is fine."""
    with contextlib.suppress(ImportError):
        import readline  # noqa: F401 - gives input() a history and arrow keys
    parser = argparse.ArgumentParser(prog="", add_help=False)
    _commands(parser, required=True)
    line = "show" if desk.lesson.record.open_one() else "next"
    while line not in ("quit", "exit", "q"):
        try:
            if line in ("help", "?"):
                print("next, show, edit, try, hint, skip, museum, progress, quit")
            elif line:
                print(f"\n{screen.fit(desk.do(parser.parse_args(shlex.split(line))), WIDTH)}\n")
        except (*TROUBLE, ValueError) as error:
            print(f"\n{error}\n")
        except SystemExit:
            print("Commands: next, show, edit, try, hint, skip, museum, progress, quit\n")
        try:
            line = input("tutor> ").strip()
        except EOFError:
            line = "quit"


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
                sit(desk)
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
