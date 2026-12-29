"""A scripted learner plays the real program over eight pretended days; what the terminal shows becomes the transcript.

    python tools/play.py docs/transcript.md RUST_FOLDER

Every step is its own process with the real sandbox. One of them is killed with SIGKILL while the answer runs.
"""

import json
import os
import re
import signal
import sqlite3
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).parents[1]
PROMPTS = (
    "It prints: ",
    "Because: ",
    "What did you change, and why? (may be empty) ",
    "How sure are you, 0 to 100? ",
)


class Learner:
    """Types commands on a pretended day and keeps what comes back."""

    def __init__(self, rust: Path) -> None:
        self.data = Path(tempfile.mkdtemp(prefix="tutor-play-"))
        self.rust, self.day, self.lines = rust, "2026-12-29", []

    def say(self, text: str) -> None:
        self.lines.append(f"\n{text}\n")

    def on(self, day: str, about: str) -> None:
        self.day = day
        self.lines.append(f"\n## {about}\n")

    def _start(self, command: str) -> subprocess.Popen:
        time_of_day = f"{self.day}T20:00:00+05:30"
        return subprocess.Popen(
            [sys.executable, "-m", "the_tutor", "--data", str(self.data), "--now", time_of_day, "--zone", "Asia/Kolkata",
             "--rust", str(self.rust), *command.split()],
            env={**os.environ, "PYTHONPATH": str(ROOT / "src")}, text=True,
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        )  # fmt: skip

    def next(self, which: str, title: str) -> None:
        """Open the next exercise. Stops the play when it is not the one the script goes on with."""
        self.type(f"next {which}".strip())
        if title not in self.lines[-1]:
            raise SystemExit(f"expected {title!r}, got:\n{self.lines[-1]}")

    def type(self, command: str, *typed: str) -> None:
        """One command, and what is typed at its questions."""
        out, _ = self._start(command).communicate("".join(f"{line}\n" for line in typed), timeout=120)
        answers = iter(typed)
        for prompt in PROMPTS if typed else ():
            if prompt in out:
                out = out.replace(prompt, f"{prompt}{next(answers, '')}\n", 1)
        out = out.replace(str(self.data), "~/.local/share/the-tutor").rstrip()
        self.lines.append(f"```\n$ the-tutor {command}\n{out}\n```")

    def type_and_die(self, command: str, *typed: str) -> None:
        """The same, killed as soon as the try is written down and its container runs."""
        process = self._start(command)
        process.stdin.write("".join(f"{line}\n" for line in typed))
        process.stdin.flush()
        until = time.monotonic() + 20
        while not self._has_unjudged_try() and time.monotonic() < until:
            time.sleep(0.005)
        process.send_signal(signal.SIGKILL)
        process.wait()
        shown = "\n".join(
            f"{p}{t}" for p, t in zip(("It prints: ", "Because: ", PROMPTS[3]), typed, strict=True)
        )
        judged = "judged" if not self._has_unjudged_try() else "not judged"
        self.lines.append(f"```\n$ the-tutor {command}\n{shown}\nKilled\n```")
        self.say(f"(kill -9 while the program ran; in the record the try is {judged} at this moment)")

    def _has_unjudged_try(self) -> bool:
        db = sqlite3.connect(self.data / "tutor.sqlite3")
        try:
            return db.execute("SELECT count(*) FROM tries WHERE is_right IS NULL").fetchone()[0] > 0
        finally:
            db.close()

    def write(self, about: str, source: Path) -> None:
        """The learner edits the newest file, here by taking over prepared code."""
        newest = max((self.data / "work").iterdir())
        newest.write_text(source.read_text(encoding="utf-8"), encoding="utf-8")
        code = source.read_text(encoding="utf-8").strip()
        self.say(f"The learner edits the file. {about}".rstrip())
        self.lines.append(f"```{source.suffix[1:]}\n{code}\n```")

    def speak(self, said: str) -> None:
        """One spoken turn through the agent protocol."""
        out, _ = self._start("agent").communicate(json.dumps({"request": said, "said": said}), timeout=60)
        self.lines.append(
            f"> **Learner:** {said}\n>\n> **Tutor:** {json.loads(out.splitlines()[-1])['reply']}\n"
        )


def tuesday(me: Learner, own: Path) -> None:
    """Five exercises: a confident error, a kill, code, the whole ladder, Rust."""
    me.on("2026-12-29", "Tuesday, 29 December: the first evening")
    me.next("ai", "Memory for one long conversation")
    me.type("hint")
    me.type("try", "4.0", "32 heads each keep their part", "85")
    me.type("museum")
    me.type("hint")
    me.type("hint")
    me.type("try", "4", "surely the same number", "85")
    me.type("try", "1.0", "8 heads are shared by all queries, times two for keys and values", "75")
    me.say("The second exercise. The program is killed while the answer is being judged.")
    me.next("python", "Two ways to make three functions")
    me.type_and_die("try", "[2, 2, 2] [2, 2, 2]", "it is the same function in both lines", "95")
    me.type("show")
    me.type("hint")
    me.type("try", "[2, 2, 2] [0, 1, 2]", "the generator is still at its own step when f is called", "80")
    me.say("The third exercise is code.")
    me.next("ai", "Softmax without overflow")
    me.type("try", "", "50")
    me.write("It handles large scores only.", own / "calm-softmax" / "wrong_check_very_negative_scores.py")
    me.type("try", "limited the exponent", "90")
    me.write("A second thought, without any hint.", own / "calm-softmax" / "solution.py")
    me.type("try", "only distances matter, so I take off the largest", "85")
    me.say("The fourth: this learner needs the whole ladder.")
    me.next("python", "Many jobs, few at a time")
    for number, sure, line in (
        (1, "80", "return [await job() for job in jobs]"),
        (2, "60", "return await asyncio.gather(*[job() for job in jobs])"),
        (3, "30", "return await asyncio.gather(*[job() for job in jobs[:most]])"),
        (4, "30", "return list(jobs)"),
    ):
        attempt = me.data / f"try-{number}.py"
        attempt.write_text(
            f"import asyncio\n\n\nasync def run_all(jobs, most):\n    {line}\n", encoding="utf-8"
        )
        me.write("", attempt)
        me.type("try", "", sure)
        me.type("hint")
    me.type("next")
    me.say("The four new ones of the day are done, but this learner wants one in Rust.")
    me.next("rust --more", "Rustlings: intro2")
    me.write("", me.rust / "lessons" / "rust-intro2" / "solution.rs")
    me.type("try", "the macro has another name", "95")
    me.say("On the way to the kitchen, by voice:")
    for said in ("What is due today?", "Quiz me.", "Give me a hint.", "When it is defined, and I'm ninety percent sure.",
                 "Hint!", "When it is called.", "Seventy.", "Stop."):  # fmt: skip
        me.speak(said)


def play(me: Learner) -> None:
    """The story. Right and wrong code comes from the exercise folders."""
    own = ROOT / "exercises"
    tuesday(me, own)
    me.on("2026-12-30", "Wednesday, 30 December: what was not known yet comes back")
    me.type("due")
    me.type("museum")
    me.say("The same exercise, in another form: remembering the number 1.0 does not help.")
    me.next("", "Memory for one long conversation")
    me.type("try", "0.75", "2 x 24 layers x 4 heads x 64 x 65536 x 1 byte", "95")
    me.next("", "The logarithm of a sum of exponentials")
    me.write("The idea is the same, the function is not.", own / "calm-softmax" / "form_2" / "solution.py")
    me.type("try", "take off the largest score", "95")
    me.next("", "Named jobs, few at a time")
    me.write("", own / "few-at-a-time" / "form_2" / "solution.py")
    me.type("try", "a semaphore holds the places", "90")
    me.next("", "Two ways to make two functions")
    me.type("try", "[10, 20] [10, 20]", "hm, was it the generator?", "40")
    me.type("try", "[10, 20] [20, 20]", "names are looked up at the call; the generator waits", "95")

    me.on("2027-01-05", "Tuesday, 5 January: a week later")
    me.next("", "Two ways to make three functions")
    me.type(
        "try", "['z', 'z', 'z'] ['x', 'y', 'z']", "names are looked up at the call; the generator waits", "95"
    )
    me.next("", "Rustlings: intro2")
    me.write("", me.rust / "lessons" / "rust-intro2" / "solution.rs")
    me.type("try", "println", "95")
    me.next("", "How long a conversation fits")
    me.type("try", "32768", "128 KiB for each token", "95")
    me.speak("What is due today?")
    me.type("museum")
    me.type("progress")


def main() -> int:
    """Play and write the transcript in one piece."""
    target, rust = Path(sys.argv[1]), Path(sys.argv[2]).expanduser().absolute()
    me = Learner(rust)
    play(me)
    head = (
        "# A scripted learner, eight pretended days\n\nMade by `tools/play.py` with the real program, the real sandbox and "
        "no model: every block is what the terminal showed. The learner's answers are written in the script.\n"
    )
    text = re.sub(r"\n{3,}", "\n\n", head + "\n".join(me.lines))
    target.write_text(text.rstrip() + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
