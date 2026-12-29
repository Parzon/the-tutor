"""The whole program as a process, with a stand-in for Docker that runs our own code directly."""

import os
import signal
import subprocess
import sys
import time

import pytest

STAND_IN = """#!/bin/bash
# docker run ... -v FOLDER:/lesson:ro ... bash -c INNER
[ -z "$SLOW" ] || sleep "$SLOW"
for argument in "$@"; do case "$argument" in *:/lesson:ro) folder="${argument%:/lesson:ro}";; esac; inner="$argument"; done
exec bash -c "${inner//\\/lesson/$folder}"
"""


@pytest.fixture
def tutor(tmp_path):
    programs = tmp_path / "bin"
    programs.mkdir()
    (programs / "docker").write_text(STAND_IN)
    (programs / "docker").chmod(0o755)
    data = tmp_path / "data"

    def start(*arguments, typed="", day=29, slow=""):
        command = [
            sys.executable, "-m", "the_tutor", "--data", str(data), "--now", f"2026-12-{day}T18:00:00+05:30",
            "--zone", "Asia/Kolkata", *arguments,
        ]  # fmt: skip
        process = subprocess.Popen(
            command,
            env={**os.environ, "PATH": f"{programs}:{os.environ['PATH']}", "SLOW": slow},
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )  # fmt: skip
        if slow:
            return process
        out, err = process.communicate(typed, timeout=30)
        return process.returncode, out, err

    start.data = data
    return start


def test_a_sitting_with_a_confident_mistake_and_its_return(tutor):
    code, out, _ = tutor("next", "python")
    assert code == 0
    assert "in_generator" in out
    code, _, err = tutor("hint")
    assert (code, "Try first" in err) == (1, True)
    code, out, _ = tutor("try", typed="[2,2,2] [2,2,2]\nsame functions\n95\n")
    assert "goes to the Museum" in out
    assert "[0, 1, 2]" not in out
    _, out, _ = tutor("museum")
    assert "same functions" in out
    assert "covered" in out
    assert "[0, 1, 2]" not in out
    assert "Hint 1 of 4" in tutor("hint")[1]
    _, out, _ = tutor("try", "--answer", "[2,2,2] [0,1,2]", "--why", "names", "--sure", "80")
    assert "It comes back in 1 day, on 30 December." in out
    assert "It prints: [2, 2, 2] [0, 1, 2]" in tutor("museum")[1]
    assert "A review is due." in tutor("due", day=30)[1]
    assert "covered" in tutor("museum", day=30)[1]
    assert "Back for review: due today." in tutor("next", day=30)[1]
    by_heart = ("--answer", "[2,2,2] [0,1,2]", "--why", "that was it yesterday", "--sure", "60")
    assert "Wrong." in tutor("try", *by_heart, day=30)[1]  # another form: yesterday's answer does not fit
    assert (
        "It comes back in 1 day"
        in tutor("try", "--answer", "[10,20] [20,20]", "--why", "names", "--sure", "80", day=30)[1]
    )
    assert "Back for review" in tutor("next", day=31)[1]
    tutor("try", "--answer", "['z','z','z'] ['x','y','z']", "--why", "names", "--sure", "80", day=31)
    assert "Laid to rest" in tutor("museum", day=31)[1]
    assert "1 to 6 days      1 of 2" in tutor("progress", day=31)[1]


def test_killed_while_the_answer_runs(tutor):
    tutor("next", "python")
    process = tutor("try", "--answer", "[2,2,2] [2,2,2]", "--why", "x", "--sure", "95", slow="30")
    until = time.monotonic() + 10
    while "95% sure, not judged yet" not in _peek(tutor) and time.monotonic() < until:
        time.sleep(0.05)
    process.send_signal(signal.SIGKILL)
    process.wait()
    _, out, _ = tutor("show")
    assert "Try 1, 95% sure, wrong: [2,2,2][2,2,2]" in out
    assert out.count("Try 1") == 1


def _peek(tutor):
    import sqlite3

    db = sqlite3.connect(tutor.data / "tutor.sqlite3")
    rows = db.execute("SELECT sure FROM tries WHERE is_right IS NULL").fetchall()
    db.close()
    return f"{rows[0][0]}% sure, not judged yet" if rows else ""


def test_the_learners_file_is_made_once_and_never_changed(tutor):
    tutor("next", "python")
    _, out, _ = tutor("skip")
    assert "not counted" in out
    for _ in range(3):
        _, out, _ = tutor("next", "--more")
        if "Your file:" in out:
            break
        tutor("skip")
    file = next((tutor.data / "work").iterdir())
    assert file.read_text().startswith("# ")
    code, _, err = tutor("try", "--sure", "50", "--why", "")
    assert (code, "as you got it" in err) == (1, True)
    file.write_text("mine = True\n")
    tutor("show")
    tutor("try", "--sure", "50", "--why", "")
    tutor("hint")
    assert file.read_text() == "mine = True\n"


def test_a_sitting_in_one_go_survives_nonsense(tutor):
    code, out, _ = tutor(typed="hint\nnonsense\ntry\nx\ny\nvery\nhelp\n'\nprogress\n\nquit\n")
    assert code == 0
    assert "Try first" in out
    assert "not a number" in out
    assert "nothing yet" in out


def test_pretended_time_needs_its_own_folder():
    command = [sys.executable, "-m", "the_tutor", "--now", "2026-12-29T18:00:00+05:30", "due"]
    done = subprocess.run(command, capture_output=True, text=True, check=False)
    assert done.returncode == 2
    assert "--data" in done.stderr


def test_killed_at_many_moments(tutor):
    """Whatever the moment, the next start finds a whole record, tries without gaps, and a verdict for each."""
    tutor("next", "python")
    seen = 0
    for number in range(1, 16):
        process = tutor("try", "--answer", str(number), "--why", "x", "--sure", "10", slow="0.01")
        time.sleep(number * 0.02)
        process.send_signal(signal.SIGKILL)
        process.communicate()
        code, out, err = tutor("show")
        assert code == 0, err
        tries = [line for line in out.splitlines() if line.startswith("Try ")]
        assert [line.split(",")[0] for line in tries] == [f"Try {n}" for n in range(1, len(tries) + 1)]
        assert all("wrong" in line for line in tries)
        assert seen <= len(tries) <= seen + 1
        seen = len(tries)
    assert 0 < seen < 15  # some were killed before and some after the try was written down
