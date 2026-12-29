import subprocess
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from the_tutor.exercises import load
from the_tutor.record import Record
from the_tutor.sandbox import Ran

EXERCISES = Path(__file__).parents[1] / "exercises"
NOW = datetime(2026, 12, 29, 14, 30, tzinfo=UTC)


@pytest.fixture(scope="session")
def catalogue():
    return load([EXERCISES])


@pytest.fixture
def local_run(tmp_path):
    """Runs our own trusted code as a plain process: the tests themselves run in a sandbox that has no Docker."""

    def run(files, what):
        folder = tmp_path / "lesson"
        folder.mkdir(exist_ok=True)
        for name, text in files.items():
            (folder / name).write_text(text)
        main = {"program": "program.py", "check": "harness.py"}[what]
        done = subprocess.run(
            [sys.executable, "-I", "-B", str(folder / main)],
            capture_output=True,
            text=True,
            timeout=20,
            check=False,
        )
        return Ran(done.returncode, (done.stdout + done.stderr).strip())

    return run


class Clock:
    def __init__(self, now=NOW):
        self.now = now

    def __call__(self):
        return self.now

    def later(self, **time):
        self.now += timedelta(**time)


@pytest.fixture
def clock():
    return Clock()


@pytest.fixture
def path(tmp_path):
    return tmp_path / "data" / "tutor.sqlite3"


@pytest.fixture
def record(path):
    opened = Record(path)
    yield opened
    opened.close()
