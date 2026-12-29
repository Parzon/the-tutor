import sqlite3
import subprocess
import sys
from datetime import date

import pytest
from conftest import NOW

from the_tutor.record import Record, RecordError
from the_tutor.rules import Hint, Try


def test_the_database_itself_refuses_a_hint_without_a_try(record):
    number = record.open_episode("x", NOW).number
    with pytest.raises(RecordError):
        record.add_hint(number, Hint(1, 1, "psst", "file"), NOW)
    assert record.episode(number).hints == ()


def test_the_database_refuses_a_skipped_rung_and_two_hints_for_one_try(record):
    number = record.open_episode("x", NOW).number
    record.add_try(number, Try(1, "a", 50, ""), NOW)
    record.add_try(number, Try(2, "b", 50, ""), NOW)
    with pytest.raises(RecordError, match="rung was skipped"):
        record.add_hint(number, Hint(4, 1, "the answer", "file"), NOW, grade=1)
    record.add_hint(number, Hint(1, 1, "one", "file"), NOW)
    with pytest.raises(RecordError):
        record.add_hint(number, Hint(2, 1, "two", "file"), NOW)
    assert [hint.text for hint in record.episode(number).hints] == ["one"]
    assert record.episode(number).closed_at is None


def test_one_exercise_at_a_time_also_with_two_windows(record, path):
    record.open_episode("x", NOW)
    other = Record(path)
    with pytest.raises(RecordError, match="Another window"):
        other.open_episode("y", NOW)
    other.close()


def test_a_verdict_is_final_and_a_closed_exercise_stays_closed(record):
    number = record.open_episode("x", NOW).number
    record.add_try(number, Try(1, "a", 50, ""), NOW)
    record.judge_try(number, Try(1, "a", 50, "", right=True), NOW, grade=3)
    for late in (
        lambda: record.judge_try(number, Try(1, "a", 50, "", right=False), NOW),
        lambda: record.add_try(number, Try(2, "b", 50, ""), NOW),
        lambda: record.put_away(number, NOW, grade=1),
    ):
        with pytest.raises(RecordError, match="closed"):
            late()
    assert (record.episode(number).outcome, record.episode(number).grade) == ("solved", 3)


KILLED_IN_THE_MIDDLE = """
import os, signal, sys
from datetime import datetime, UTC
from pathlib import Path
from the_tutor.record import Record
from the_tutor.rules import Try
record = Record(Path(sys.argv[1]))
number = record.open_episode("x", datetime.now(UTC)).number
record.add_try(number, Try(1, "kept", 90, "why"), datetime.now(UTC))
with record._change():
    record._db.execute("UPDATE tries SET is_right = 1")
    record._close(number, "solved", 3, datetime.now(UTC))
    os.kill(os.getpid(), signal.SIGKILL)
"""


def test_a_kill_inside_a_change_leaves_all_of_what_was_before(path):
    done = subprocess.run([sys.executable, "-c", KILLED_IN_THE_MIDDLE, str(path)], check=False)
    assert done.returncode == -9
    record = Record(path)
    episode = record.open_one()
    assert [(t.answer, t.sure, t.right) for t in episode.tries] == [("kept", 90, None)]
    record.close()


def test_a_damaged_file_says_what_to_do(path):
    Record(path).close()
    path.write_bytes(b"this is no database, " * 500)
    with pytest.raises(RecordError, match="copies"):
        Record(path)


def test_a_newer_file_is_left_alone(path):
    Record(path).close()
    db = sqlite3.connect(path)
    db.execute("PRAGMA user_version = 99")
    db.close()
    with pytest.raises(RecordError, match="version 99"):
        Record(path)


def test_one_copy_a_day_and_seven_kept(record, tmp_path):
    record.open_episode("x", NOW)
    for day in range(1, 11):
        for _ in range(2):
            record.copy_once_a_day(tmp_path / "copies", date(2027, 1, day))
    names = sorted(file.name for file in (tmp_path / "copies").iterdir())
    assert names == [f"tutor-202701{day:02}.sqlite3" for day in range(4, 11)]
    copy = Record(tmp_path / "copies" / names[-1])
    assert copy.open_one().exercise == "x"
    copy.close()


FIRST_VERSION = """
CREATE TABLE episodes (
    number INTEGER PRIMARY KEY, exercise TEXT NOT NULL, place TEXT NOT NULL CHECK (place IN ('desk', 'voice')),
    opened_at TEXT NOT NULL, closed_at TEXT, outcome TEXT, grade INTEGER
) STRICT;
CREATE TABLE tries (
    episode INTEGER NOT NULL REFERENCES episodes (number), number INTEGER NOT NULL, answer TEXT NOT NULL,
    sure INTEGER NOT NULL, why TEXT NOT NULL, at TEXT NOT NULL, is_right INTEGER, output TEXT NOT NULL DEFAULT '',
    actual TEXT NOT NULL DEFAULT '', failed TEXT NOT NULL DEFAULT '', PRIMARY KEY (episode, number)
) STRICT;
CREATE TABLE hints (
    episode INTEGER NOT NULL, rung INTEGER NOT NULL, after_try INTEGER NOT NULL, text TEXT NOT NULL,
    worded_by TEXT NOT NULL, at TEXT NOT NULL, PRIMARY KEY (episode, rung)
) STRICT;
INSERT INTO episodes VALUES (1, 'x', 'desk', '2026-12-29T10:00:00Z', NULL, NULL, NULL);
INSERT INTO tries (episode, number, answer, sure, why, at, is_right) VALUES (1, 1, 'kept', 80, '', '2026-12-29T10:01:00Z', 0);
PRAGMA user_version = 1;
"""


def test_a_record_of_the_first_version_is_brought_forward_once_and_loses_nothing(path):
    path.parent.mkdir()
    db = sqlite3.connect(path)
    db.executescript(FIRST_VERSION)
    db.close()
    for _ in range(2):
        record = Record(path)
        episode = record.open_one()
        assert (episode.form, [t.answer for t in episode.tries]) == (1, ["kept"])
        record.close()
    record = Record(path)
    record.put_away(1, NOW, grade=1)
    assert record.open_episode("x", NOW, form=2).form == 2
    record.close()
