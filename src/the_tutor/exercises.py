"""The exercises on disk: one folder each, read into plain values. A broken folder is a loud error, not a missing item.

An exercise is a prediction ("predict": what does this program print?) or code to change until its checks pass
("write"). Its folder holds exercise.toml and the code: program.py; or start, solution and check files. A third kind,
"recall", is a question asked and answered aloud; all of them stand in one file.

An exercise can have further forms: other numbers and names, or the question turned round, with the same right idea. A
[[form]] table says what differs, and form_2/, form_3/ hold their code. So a review cannot be answered from memory of
the last answer.
"""

import re
import tomllib
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, replace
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
    others: tuple["Exercise", ...] = ()  # the further forms, from the second on

    def form(self, number: int) -> "Exercise":
        """The exercise in its form `number`, counted from 1. Raises ExerciseError when there is none."""
        if not 1 <= number <= 1 + len(self.others):
            raise ExerciseError(f"{self.name} has no form {number}")
        return self if number == 1 else self.others[number - 2]

    @property
    def is_prediction(self) -> bool:
        """Whether the learner says what a program prints."""
        return self.kind == "predict"

    @property
    def is_recall(self) -> bool:
        """Whether it is a question for the voice, without any code."""
        return self.kind == "recall"


def swap(text: str, pairs: Iterable[tuple[str, str]]) -> str:
    """The text with each old piece replaced by its new one, in this order."""
    for old, new in pairs:
        text = text.replace(old, new)
    return text


def _read(folder: Path) -> Exercise:
    data: dict[str, Any] = tomllib.loads((folder / "exercise.toml").read_text(encoding="utf-8"))
    mistakes = tuple(
        Mistake(**{key: text.strip() for key, text in m.items()}) for m in data.pop("mistake", [])
    )
    forms = data.pop("form", [])
    language, kind = data.get("language", "python"), data["kind"]
    if kind not in KINDS:
        raise ExerciseError(f"{folder}: kind is {kind!r}, not one of {KINDS}")
    ending = {"python": "py", "rust": "rs"}[language]

    def code(stem: str) -> str:
        return (folder / f"{stem}.{ending}").read_text(encoding="utf-8")

    data = {key: value.strip() if isinstance(value, str) else value for key, value in data.items()}
    first = Exercise(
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
    return replace(
        first,
        others=tuple(_form(folder, first, number, table) for number, table in enumerate(forms, start=2)),
    )


def _form(folder: Path, first: Exercise, number: int, table: Mapping[str, Any]) -> Exercise:
    """A further form. In its [[form]] table, `say` changes words in all texts, `rename` names in all code, `when` gives
    the wrong predictions, `giveaways` adds patterns, and task, title, question, pointer and why replace the first ones.
    """
    unknown = set(table) - {
        "say",
        "rename",
        "when",
        "giveaways",
        "task",
        "title",
        "question",
        "pointer",
        "why",
    }
    if unknown:
        raise ExerciseError(f"{folder}: form {number} has unknown keys: {', '.join(sorted(unknown))}")

    def said(text: str) -> str:
        return swap(text, table.get("say", []))

    texts: dict[str, Any] = {
        key: " ".join(table[key].split()) if key in table else said(getattr(first, key))
        for key in ("task", "title", "question", "pointer", "why")
    }
    whens = table.get("when", [mistake.when for mistake in first.mistakes])
    mistakes = tuple(
        Mistake(when, said(mistake.belief), said(mistake.nudge))
        for when, mistake in zip(whens, first.mistakes, strict=True)
    )
    place = folder / f"form_{number}"
    code: dict[str, Any]
    if first.is_prediction:
        code = {"start": (place / "program.py").read_text(encoding="utf-8")}
    else:
        code = _code_of_form(place, first, table.get("rename", []))
    giveaways = (*first.giveaways, *table.get("giveaways", []))
    return replace(first, **texts, **code, mistakes=mistakes, giveaways=giveaways)


def _code_of_form(place: Path, first: Exercise, names: Iterable[tuple[str, str]]) -> dict[str, str]:
    """Start, solution and check: the first ones with other `names`, or those of the folder, where adapter.py takes the
    place of the check's import and gives the learner's function the shape of the first form. more.py adds checks.
    """
    names = list(names)
    code = {key: swap(getattr(first, key), names) for key in ("start", "solution", "check")}
    for key in ("start", "solution"):
        if (place / f"{key}.py").exists():
            code[key] = (place / f"{key}.py").read_text(encoding="utf-8")
    if (place / "adapter.py").exists():
        adapter = (place / "adapter.py").read_text(encoding="utf-8")
        code["check"] = re.sub(
            r"^from exercise import .*$", lambda _: adapter, code["check"], flags=re.MULTILINE
        )
    if (place / "more.py").exists():
        code["check"] += "\n\n" + (place / "more.py").read_text(encoding="utf-8")
    return code


def load_spoken(file: Path) -> dict[str, Exercise]:
    """The questions of one file, a table each with the turned question in `again`, in the order of the file. Raises ExerciseError when one is not whole."""
    found = {}
    try:
        tables = tomllib.loads(file.read_text(encoding="utf-8"))
        for order, (name, table) in enumerate(tables.items(), start=1):
            turned = table.pop("again", None)
            first = Exercise(
                name=name, track="spoken", kind="recall", language="speech", order=order, start="",
                **{key: text.strip() for key, text in table.items()},
            )  # fmt: skip
            others = (
                (replace(first, **{key: text.strip() for key, text in turned.items()}),) if turned else ()
            )
            for form in (first, *others):
                re.compile(form.right)
                re.compile(form.wrong)
            found[name] = replace(first, others=others)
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
