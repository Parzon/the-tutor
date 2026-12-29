"""Kill the real program, with the real sandbox, at 400 random moments, and look after each whether anything was lost.

python tools/kill_storm.py
"""

import os
import random
import signal
import sqlite3
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).parents[1]
ROUNDS = 400


def run(data: str, command: list[str], kill_after: float | None = None) -> int:
    """One command as its own process; its exit code, or -9 when the kill came in time."""
    process = subprocess.Popen(
        [sys.executable, "-m", "the_tutor", "--data", data, *command],
        env={**os.environ, "PYTHONPATH": str(ROOT / "src")},
        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )  # fmt: skip
    if kill_after is not None:
        time.sleep(kill_after)
        process.send_signal(signal.SIGKILL)
    return process.wait(timeout=60)


def look(data: str) -> tuple[dict, set, dict, bool]:
    """Every try with its verdict, every hint, every finished exercise, and whether the file is whole."""
    db = sqlite3.connect(f"{data}/tutor.sqlite3")
    tries = {
        (e, n): (a, s, r)
        for e, n, a, s, r in db.execute("SELECT episode, number, answer, sure, is_right FROM tries")
    }
    hints = set(db.execute("SELECT episode, rung, after_try, text FROM hints"))
    ended = {
        n: rest
        for n, *rest in db.execute("SELECT number, outcome, grade FROM episodes WHERE closed_at IS NOT NULL")
    }
    whole = db.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
    db.close()
    return tries, hints, ended, whole


def main() -> int:
    """Storm, and say what was found."""
    chance, data = random.Random(7), tempfile.mkdtemp(prefix="tutor-storm-")
    run(data, ["due"])
    (tries, hints, ended, _), killed, problems = look(data), 0, []
    for number in range(ROUNDS):
        attempt = ["try", "--answer", str(chance.randint(0, 999)), "--why", "x", "--sure", "80"]
        command = chance.choice([["next", "--more"], attempt, attempt, ["hint"], ["hint"], ["skip"]])
        killed += (
            run(data, command, chance.uniform(0.05, 0.9 if command == attempt else 0.3)) == -signal.SIGKILL
        )
        now_tries, now_hints, now_ended, whole = look(data)
        for key, (answer, sure, verdict) in tries.items():
            if now_tries.get(key, ("", 0, None))[:2] != (answer, sure) or verdict not in (
                None,
                now_tries[key][2],
            ):
                problems.append(f"{number}: try {key} changed")
        if not whole or not hints <= now_hints or any(now_ended.get(n) != rest for n, rest in ended.items()):
            problems.append(f"{number}: the record, a hint or a result was lost")
        tries, hints, ended = now_tries, now_hints, now_ended
    sys.stdout.write(
        f"{killed} of {ROUNDS} commands killed; {len(tries)} tries, {len(hints)} hints, {len(ended)} finished; "
        f"problems: {problems or 'none'}; the next start ends with {run(data, ['progress'])}\n"
    )
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
