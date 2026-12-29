"""What the learner did, in one SQLite file: exercises opened, tries, hints. Nothing else writes it.

Every change is one transaction, on disk before the call returns, so a kill or a power cut loses at most the line being
typed. The rules that matter most are constraints of the database too: no hint without a try, one hint per try, rungs in
order, one open exercise at the desk and one by voice. A program error or a second window cannot break them.
"""

import os
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import UTC, date, datetime, tzinfo
from pathlib import Path

from the_tutor.rules import ANSWER_RUNG, Hint, Try
from the_tutor.schedule import Review

OUTCOMES = ("solved", "shown", "skipped")
BUSY_SECONDS = 15.0
COPIES_KEPT = 7
SCHEMA_VERSION = 2
SCHEMA = """
CREATE TABLE episodes (
    number INTEGER PRIMARY KEY,
    exercise TEXT NOT NULL,
    place TEXT NOT NULL CHECK (place IN ('desk', 'voice')),
    form INTEGER NOT NULL DEFAULT 1 CHECK (form >= 1),
    opened_at TEXT NOT NULL,
    closed_at TEXT,
    outcome TEXT CHECK (outcome IN ('solved', 'shown', 'skipped')),
    grade INTEGER CHECK (grade BETWEEN 1 AND 4),
    CHECK ((closed_at IS NULL) = (outcome IS NULL))
) STRICT;
CREATE UNIQUE INDEX one_open_episode ON episodes (place) WHERE closed_at IS NULL;
CREATE TABLE tries (
    episode INTEGER NOT NULL REFERENCES episodes (number),
    number INTEGER NOT NULL,
    answer TEXT NOT NULL,
    sure INTEGER NOT NULL CHECK (sure BETWEEN 0 AND 100),
    why TEXT NOT NULL,
    at TEXT NOT NULL,
    is_right INTEGER CHECK (is_right IN (0, 1)),
    output TEXT NOT NULL DEFAULT '',
    actual TEXT NOT NULL DEFAULT '',
    failed TEXT NOT NULL DEFAULT '',
    PRIMARY KEY (episode, number)
) STRICT;
CREATE TABLE hints (
    episode INTEGER NOT NULL,
    rung INTEGER NOT NULL CHECK (rung BETWEEN 1 AND 4),
    after_try INTEGER NOT NULL,
    text TEXT NOT NULL,
    worded_by TEXT NOT NULL CHECK (worded_by IN ('file', 'model')),
    at TEXT NOT NULL,
    PRIMARY KEY (episode, rung),
    UNIQUE (episode, after_try),
    FOREIGN KEY (episode, after_try) REFERENCES tries (episode, number)
) STRICT;
CREATE TABLE drafts (
    episode INTEGER PRIMARY KEY REFERENCES episodes (number),
    answer TEXT NOT NULL,
    counts INTEGER NOT NULL CHECK (counts IN (0, 1))
) STRICT;
CREATE TRIGGER rungs_in_order BEFORE INSERT ON hints
WHEN NEW.rung <> 1 + (SELECT count(*) FROM hints WHERE episode = NEW.episode)
BEGIN SELECT RAISE(ABORT, 'a rung was skipped'); END;
"""


UPGRADES = {  # from this version to the next
    1: "ALTER TABLE episodes ADD COLUMN form INTEGER NOT NULL DEFAULT 1 CHECK (form >= 1)",
}


class RecordError(Exception):
    """The record cannot be used, or another window changed it first. str() says what to do."""


@dataclass(frozen=True)
class Episode:
    """One sitting with one exercise, from opening it until it is solved, shown or put away."""

    number: int
    exercise: str
    form: int
    opened_at: datetime
    closed_at: datetime | None
    outcome: str | None
    grade: int | None
    tries: tuple[Try, ...]
    hints: tuple[Hint, ...]


def _to_text(moment: datetime) -> str:
    if moment.tzinfo is None:
        raise ValueError(f"a time without a time zone: {moment.isoformat()}")
    return moment.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


class Record:
    """An open record. Several windows may each open their own."""

    def __init__(self, path: Path) -> None:
        """Open or create the file. Raises RecordError when it is damaged or from a newer version."""
        path.parent.mkdir(parents=True, exist_ok=True)
        self.path = path
        self._db = sqlite3.connect(path, timeout=BUSY_SECONDS, isolation_level=None)
        self._db.row_factory = sqlite3.Row
        try:
            self._prepare()
        except sqlite3.OperationalError:
            self._db.close()
            raise
        except sqlite3.DatabaseError as error:
            self._db.close()
            raise RecordError(
                f"{path} is damaged ({error}). Move it aside and put the newest file from "
                f"{path.parent / 'copies'} in its place; without one the tutor starts empty."
            ) from error

    def _prepare(self) -> None:
        self._db.execute("PRAGMA synchronous = FULL")
        self._db.execute("PRAGMA foreign_keys = ON")
        self._db.execute("PRAGMA journal_mode = WAL")
        wrong = self._db.execute("PRAGMA quick_check").fetchone()[0]
        if wrong != "ok":
            raise sqlite3.DatabaseError(wrong)
        with self._change():
            version = self._db.execute("PRAGMA user_version").fetchone()[0]
            if version == 0:
                self._create()
                version = SCHEMA_VERSION
            while version in UPGRADES:
                self._db.execute(UPGRADES[version])
                version += 1
                self._db.execute(f"PRAGMA user_version = {version}")
            if version != SCHEMA_VERSION:
                raise RecordError(f"{self.path} has version {version}; this program knows {SCHEMA_VERSION}.")

    def _create(self) -> None:
        statement = ""
        for line in SCHEMA.splitlines():
            statement += line + "\n"
            if sqlite3.complete_statement(statement):
                self._db.execute(statement)
                statement = ""
        self._db.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")

    @contextmanager
    def _change(self) -> Iterator[None]:
        """One transaction. A broken rule becomes a RecordError and nothing is changed."""
        self._db.execute("BEGIN IMMEDIATE")
        try:
            yield
        except sqlite3.IntegrityError as error:
            self._db.execute("ROLLBACK")
            raise RecordError(
                f"Not recorded ({error}). Another window may have been faster: look again."
            ) from error
        except BaseException:
            self._db.execute("ROLLBACK")
            raise
        self._db.execute("COMMIT")

    def close(self) -> None:
        """Close the file. Calling it twice is fine."""
        self._db.close()

    def open_episode(self, exercise: str, now: datetime, place: str = "desk", form: int = 1) -> Episode:
        """Begin an exercise in one of its forms. Raises RecordError when another one is still open at this place."""
        with self._change():
            done = self._db.execute(
                "INSERT INTO episodes (exercise, place, form, opened_at) VALUES (?, ?, ?, ?)",
                (exercise, place, form, _to_text(now)),
            )
        return self.episode(int(done.lastrowid or 0))

    def add_try(self, episode: int, attempt: Try, now: datetime) -> None:
        """Keep a try before it is judged, so that a kill during the run cannot lose it."""
        with self._change():
            self._check_open(episode)
            self._db.execute(
                "INSERT INTO tries (episode, number, answer, sure, why, at) VALUES (?, ?, ?, ?, ?, ?)",
                (episode, attempt.number, attempt.answer, attempt.sure, attempt.why, _to_text(now)),
            )
            self._db.execute("DELETE FROM drafts WHERE episode = ?", (episode,))

    def keep_draft(self, episode: int, answer: str, *, counts: bool) -> None:
        """Keep an answer that is no try yet. `counts` says that it shall be judged as it is, also when it is unclear."""
        with self._change():
            self._check_open(episode)
            self._db.execute(
                "INSERT INTO drafts VALUES (?, ?, ?) ON CONFLICT (episode)"
                " DO UPDATE SET answer = excluded.answer, counts = excluded.counts",
                (episode, answer, counts),
            )

    def draft(self, episode: int) -> tuple[str, bool]:
        """The kept answer and whether it counts as it is; ("", False) when there is none."""
        row = self._db.execute("SELECT * FROM drafts WHERE episode = ?", (episode,)).fetchone()
        return ("", False) if row is None else (row["answer"], bool(row["counts"]))

    def judge_try(self, episode: int, judged: Try, now: datetime, *, grade: int | None = None) -> None:
        """Keep the verdict; a right try closes the episode with `grade`. A verdict is never changed."""
        with self._change():
            self._check_open(episode)
            done = self._db.execute(
                "UPDATE tries SET is_right = ?, output = ?, actual = ?, failed = ?"
                " WHERE episode = ? AND number = ? AND is_right IS NULL",
                (judged.right, judged.output, judged.actual, judged.failed, episode, judged.number),
            )
            if done.rowcount != 1:
                raise RecordError("That try has been judged already.")
            if judged.right:
                self._close(episode, "solved", grade, now)

    def add_hint(self, episode: int, hint: Hint, now: datetime, *, grade: int | None = None) -> None:
        """Keep a hint before it is shown; the last rung closes the episode with `grade`."""
        with self._change():
            self._check_open(episode)
            self._db.execute(
                "INSERT INTO hints (episode, rung, after_try, text, worded_by, at) VALUES (?, ?, ?, ?, ?, ?)",
                (episode, hint.rung, hint.after_try, hint.text, hint.worded_by, _to_text(now)),
            )
            if hint.rung == ANSWER_RUNG:
                self._close(episode, "shown", grade, now)

    def put_away(self, episode: int, now: datetime, *, grade: int | None) -> None:
        """Close an episode that was not finished."""
        with self._change():
            self._check_open(episode)
            self._close(episode, "skipped", grade, now)

    def _check_open(self, episode: int) -> None:
        row = self._db.execute("SELECT closed_at FROM episodes WHERE number = ?", (episode,)).fetchone()
        if row is None or row["closed_at"] is not None:
            raise RecordError("That exercise is closed. Another window may have finished it: look again.")

    def _close(self, episode: int, outcome: str, grade: int | None, now: datetime) -> None:
        self._db.execute(
            "UPDATE episodes SET closed_at = ?, outcome = ?, grade = ? WHERE number = ?",
            (_to_text(now), outcome, grade, episode),
        )

    def episode(self, number: int) -> Episode:
        """One episode with its tries and hints. Raises RecordError when there is none with this number."""
        row = self._db.execute("SELECT * FROM episodes WHERE number = ?", (number,)).fetchone()
        if row is None:
            raise RecordError(f"There is no exercise number {number}.")
        return self._episode_from(row)

    def open_one(self, place: str = "desk") -> Episode | None:
        """The episode that is open now at the desk, or by voice, if any."""
        row = self._db.execute(
            "SELECT * FROM episodes WHERE closed_at IS NULL AND place = ?", (place,)
        ).fetchone()
        return None if row is None else self._episode_from(row)

    def episodes(self) -> list[Episode]:
        """All episodes, oldest first."""
        return [self._episode_from(row) for row in self._db.execute("SELECT * FROM episodes ORDER BY number")]

    def _episode_from(self, row: sqlite3.Row) -> Episode:
        tries = self._db.execute("SELECT * FROM tries WHERE episode = ? ORDER BY number", (row["number"],))
        hints = self._db.execute("SELECT * FROM hints WHERE episode = ? ORDER BY rung", (row["number"],))
        return Episode(
            number=row["number"],
            exercise=row["exercise"],
            form=row["form"],
            opened_at=datetime.fromisoformat(row["opened_at"]),
            closed_at=datetime.fromisoformat(row["closed_at"]) if row["closed_at"] else None,
            outcome=row["outcome"],
            grade=row["grade"],
            tries=tuple(
                Try(
                    t["number"], t["answer"], t["sure"], t["why"],
                    None if t["is_right"] is None else bool(t["is_right"]), t["output"], t["actual"], t["failed"],
                )
                for t in tries
            ),
            hints=tuple(Hint(h["rung"], h["after_try"], h["text"], h["worded_by"]) for h in hints),
        )  # fmt: skip

    def copy_once_a_day(self, folder: Path, today: date) -> None:
        """Keep a whole copy of the record for today, and the newest COPIES_KEPT. It appears complete or not at all."""
        target = folder / f"tutor-{today:%Y%m%d}.sqlite3"
        if target.exists():
            return
        folder.mkdir(parents=True, exist_ok=True)
        temporary = folder / f".{target.name}.{os.getpid()}.tmp"
        temporary.unlink(missing_ok=True)
        try:
            self._db.execute("VACUUM INTO ?", (str(temporary),))
            with temporary.open("rb") as handle:
                os.fsync(handle.fileno())
            temporary.replace(target)
        finally:
            temporary.unlink(missing_ok=True)
        for old in sorted(folder.glob("tutor-*.sqlite3"))[:-COPIES_KEPT]:
            old.unlink(missing_ok=True)


def reviews(episodes: list[Episode], zone: tzinfo) -> list[Review]:
    """The finished episodes as the scheduler wants them, with days in the learner's `zone`; an open one is left out."""
    return [
        Review(e.exercise, e.opened_at.astimezone(zone).date(), e.closed_at.astimezone(zone).date(), e.grade)
        for e in episodes
        if e.closed_at is not None
    ]
