"""Runs learner code and exercise programs in a container: no network, nothing of the host but the files it is given.

The container ends itself after its time limit, also when the tutor is killed while it runs.
"""

import os
import subprocess
import tempfile
import uuid
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

IMAGE = "nightshift-worker:2"
MOST_OUTPUT_BYTES = 20_000
GRACE_SECONDS = 20
KILLED = 137
PYTHON = "python3 -I -B"
COMMANDS = {  # what to run, seconds, memory
    "program": (f"{PYTHON} /lesson/program.py", 10, "512m"),
    "check": (f"{PYTHON} /lesson/harness.py", 10, "512m"),
    "rust-test": ("/rust/bin/rustc {rust} --test -o /tmp/x /lesson/exercise.rs && /tmp/x", 60, "2g"),
    "rust-run": ("/rust/bin/rustc {rust} -o /tmp/x /lesson/exercise.rs && /tmp/x", 60, "2g"),
}
RUSTC_FLAGS = "--edition 2024 -A warnings"


class SandboxError(Exception):
    """The container did not run, so nothing was judged. str() says why."""


@dataclass(frozen=True)
class Ran:
    """How a program ended and what it printed, cut at MOST_OUTPUT_BYTES."""

    exit_code: int
    text: str
    timed_out: bool = False


@dataclass(frozen=True)
class Sandbox:
    """Where programs run. `rust` is the folder of a Rust toolchain on the host, or None."""

    image: str = IMAGE
    rust: Path | None = None

    def run(self, files: Mapping[str, str], what: str) -> Ran:
        """Run one of COMMANDS with `files` (name to text) in the read-only folder /lesson.

        Raises SandboxError when Docker is missing, down, or has no such image.
        """
        command, seconds, memory = COMMANDS[what]
        command = command.format(rust=RUSTC_FLAGS)
        name = f"tutor-{uuid.uuid4().hex[:12]}"
        # the inner limit ends the program; `head` keeps an endless print from filling the memory of the tutor
        inner = (
            f"cd /tmp; timeout -s KILL {seconds} bash -c '{command}' 2>&1 | head -c {MOST_OUTPUT_BYTES};"
            ' code=${PIPESTATUS[0]}; echo; echo "ended $code"'
        )
        with tempfile.TemporaryDirectory(prefix="tutor-") as folder:
            for file, text in files.items():
                (Path(folder) / file).write_text(text, encoding="utf-8")
            arguments = [
                "docker", "run", "--rm", "--name", name, "--network", "none", "--read-only", "--tmpfs", "/tmp:exec",
                "--cap-drop", "ALL", "--security-opt", "no-new-privileges", "--pids-limit", "128",
                "--memory", memory, "--memory-swap", memory, "--cpus", "2",
                "--user", f"{os.getuid()}:{os.getgid()}", "-v", f"{folder}:/lesson:ro",
                *(["-v", f"{self.rust}:/rust:ro"] if self.rust else []),
                self.image, "bash", "-c", inner,
            ]  # fmt: skip
            return self._run(arguments, name, seconds)

    def _run(self, arguments: list[str], name: str, seconds: int) -> Ran:
        try:
            done = subprocess.run(
                arguments, capture_output=True, text=True, errors="replace", stdin=subprocess.DEVNULL,
                timeout=seconds + GRACE_SECONDS, check=False,
            )  # fmt: skip
        except FileNotFoundError as error:
            raise SandboxError("Docker is not installed, and learner code runs nowhere else.") from error
        except subprocess.TimeoutExpired:
            subprocess.run(["docker", "rm", "-f", name], capture_output=True, check=False, timeout=60)
            return Ran(KILLED, f"It was still running after {seconds} seconds.", timed_out=True)
        if done.returncode == KILLED:
            return Ran(KILLED, "It used more memory than the sandbox has.")
        text, _, ending = done.stdout.rstrip().rpartition("ended ")
        if done.returncode != 0 or not ending.isdigit():
            raise SandboxError(f"The sandbox did not run: {done.stderr.strip()[-300:] or 'no reason given'}")
        code = int(ending)
        if code == KILLED:
            text = f"{text.rstrip()}\nIt was stopped: over {seconds} seconds, or out of memory."
        return Ran(code, text.strip(), timed_out=code == KILLED)
