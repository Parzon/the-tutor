import os
import tempfile
from pathlib import Path

from exercise import save


def folder():
    return Path(tempfile.mkdtemp())


def broken():
    yield "new "
    raise RuntimeError("the source broke off")


def check_writes_the_text():
    path = folder() / "a.txt"
    save(path, ["one ", "two"])
    assert path.read_text() == "one two"


def check_old_file_survives_an_error():
    path = folder() / "a.txt"
    path.write_text("old")
    try:
        save(path, broken())
    except RuntimeError:
        pass
    else:
        raise AssertionError("the error of `parts` did not reach the caller")
    assert path.read_text() == "old", f"the old text was lost, the file holds {path.read_text()!r}"


def check_nothing_left_behind():
    place = folder()
    (place / "a.txt").write_text("old")
    try:
        save(place / "a.txt", broken())
    except RuntimeError:
        pass
    assert os.listdir(place) == ["a.txt"], f"the folder holds {sorted(os.listdir(place))}"


def check_never_seen_half_written():
    path = folder() / "a.txt"
    path.write_text("old")
    seen = []

    def watched():
        for part in ("new ", "text"):
            yield part
            seen.append(path.read_text())

    save(path, watched())
    assert set(seen) == {"old"}, f"while writing, a reader saw {seen}"
    assert path.read_text() == "new text"


def check_it_reaches_the_disk():
    calls = []
    real = os.fsync
    os.fsync = lambda number: (calls.append(os.fstat(number).st_size), real(number))
    try:
        save(folder() / "a.txt", ["x"])
    finally:
        os.fsync = real
    assert calls, "nothing forced the new text to the disk before it took the place of the old one"
    assert calls[0] == 1, "fsync came while the text was still in Python's own buffer"
