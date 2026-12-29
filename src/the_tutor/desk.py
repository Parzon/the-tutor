"""The learner's desk in a terminal: carries out one command and returns the text. Owns the learner's files.

A file is created once, when its exercise is opened, and never changed afterwards.
"""

import argparse
import os
import shlex
import shutil
import subprocess
import textwrap
from pathlib import Path

from the_tutor import screen
from the_tutor.lesson import Lesson, Sitting
from the_tutor.record import reviews
from the_tutor.rules import RefusedError
from the_tutor.schedule import memories

WIDTH = min(shutil.get_terminal_size().columns, 100)


def _ask(question: str) -> str:
    try:
        return input(question)
    except EOFError:
        raise RefusedError("No answer was given, so nothing was counted.") from None


def _number(text: str) -> int:
    try:
        return int(text.strip().rstrip("%"))
    except ValueError:
        raise RefusedError(f"{text!r} is not a number from 0 to 100. Nothing was counted.") from None


class Desk:
    """Turns commands into lesson steps and text. `work` is the folder of the learner's files."""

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
