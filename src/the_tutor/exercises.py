"""The exercises on disk: one folder each, read into plain values. A broken folder is a loud error, not a missing item.

An exercise is a prediction ("predict": what does this program print?) or code to change until its checks pass
("write"). Its folder holds exercise.toml and the code: program.py; or start, solution and check files. A third kind,
"recall", is a question asked and answered aloud; all of them stand in one file.
"""

import re
import tomllib
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

KINDS = ("predict", "write", "recall")


class ExerciseError(Exception):
    """A folder is not a whole exercise. str() names the folder and what is missing."""


@dataclass(frozen=True)
class Mistake:
    """A known way to be wrong: the belief behind it, and the question that shakes it.

    `when` is the wrong prediction, or the name of the check that fails first.
    """

    when: str
    belief: str
    nudge: str


@dataclass(frozen=True)
class Exercise:
    """All there is to one exercise. `question`, `pointer` with `link`, and `example` are the first three rungs."""

    name: str
    track: str
    kind: str
    language: str
    order: int
    title: str
    task: str
    start: str
    question: str
    pointer: str
    link: str
    example: str
    why: str
    solution: str = ""
    check: str = ""
    answer: str = ""  # recall only: what is said on the last rung
    right: str = ""  # recall only: a pattern that an answer must match, and one that it must not
    wrong: str = ""
    has_tests: bool = True  # Rust only: compile with the tests, or run the program itself
    giveaways: tuple[str, ...] = ()
    mistakes: tuple[Mistake, ...] = ()

    @property
    def is_prediction(self) -> bool:
        """Whether the learner says what a program prints."""
        return self.kind == "predict"

    @property
    def is_recall(self) -> bool:
        """Whether it is a question for the voice, without any code."""
        return self.kind == "recall"


def _read(folder: Path) -> Exercise:
    data: dict[str, Any] = tomllib.loads((folder / "exercise.toml").read_text(encoding="utf-8"))
    mistakes = tuple(
        Mistake(**{key: text.strip() for key, text in m.items()}) for m in data.pop("mistake", [])
    )
    language, kind = data.get("language", "python"), data["kind"]
    if kind not in KINDS:
        raise ExerciseError(f"{folder}: kind is {kind!r}, not one of {KINDS}")
    ending = {"python": "py", "rust": "rs"}[language]

    def code(stem: str) -> str:
        return (folder / f"{stem}.{ending}").read_text(encoding="utf-8")

    data = {key: value.strip() if isinstance(value, str) else value for key, value in data.items()}
    return Exercise(
        **{
            **data,
            "name": folder.name,
            "task": " ".join(data["task"].split()),
            "language": language,
            "giveaways": tuple(data.get("giveaways", [])),
            "mistakes": mistakes,
            "example": data.get("example") or code("example"),
            "start": code("program" if kind == "predict" else "start"),
            "solution": "" if kind == "predict" else code("solution"),
            "check": code("check") if kind == "write" and language == "python" else "",
        }
    )


def load_spoken(file: Path) -> dict[str, Exercise]:
    """The questions of one file, a table each, in the order of the file. Raises ExerciseError when one is not whole."""
    found = {}
    try:
        tables = tomllib.loads(file.read_text(encoding="utf-8"))
        for order, (name, table) in enumerate(tables.items(), start=1):
            texts = {key: text.strip() for key, text in table.items()}
            for pattern in (texts["right"], texts["wrong"], texts["answer"]):
                re.compile(pattern)
            found[name] = Exercise(
                name=name, track="spoken", kind="recall", language="speech", order=order, start="", **texts
            )  # fmt: skip
    except (OSError, tomllib.TOMLDecodeError, re.error, KeyError, TypeError, AttributeError) as error:
        raise ExerciseError(f"{file}: {type(error).__name__}: {error}") from error
    return found


def load(folders: Iterable[Path]) -> dict[str, Exercise]:
    """Every exercise in these folders by name, in the order to meet them: the tracks take turns.

    Raises ExerciseError for a folder that is not a whole exercise, and when there is none at all.
    """
    found: dict[str, Exercise] = {}
    folders = list(folders)
    for place in folders:
        for toml in sorted(place.glob("*/exercise.toml")):
            try:
                exercise = _read(toml.parent)
            except (OSError, tomllib.TOMLDecodeError, KeyError, TypeError, AttributeError) as error:
                raise ExerciseError(f"{toml.parent}: {type(error).__name__}: {error}") from error
            if exercise.name in found:
                raise ExerciseError(f"two exercises are called {exercise.name}")
            found[exercise.name] = exercise
    if not found:
        raise ExerciseError(f"no exercises in {', '.join(str(folder) for folder in folders)}")
    turn: dict[str, int] = {}
    places: dict[str, tuple[int, str]] = {}
    for exercise in sorted(found.values(), key=lambda e: (e.order, e.name)):
        turn[exercise.track] = turn.get(exercise.track, 0) + 1
        places[exercise.name] = (turn[exercise.track], exercise.track)
    return {name: found[name] for name in sorted(found, key=lambda name: places[name])}
