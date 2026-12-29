"""Whether an answer is right. For code only a run decides; for a spoken answer, fixed patterns. Never the model."""

import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path

from the_tutor import harness
from the_tutor.exercises import Exercise
from the_tutor.sandbox import Ran, SandboxError

MOST_LINES = 40
NOT_THIS = r"\b(?:not(?! chang)|never|rather than|instead of)\b.*?(?=[,.;]|\bbut\b|$)"
Run = Callable[[Mapping[str, str], str], Ran]


@dataclass(frozen=True)
class Verdict:
    """`output` may be shown to the learner; `actual`, what a predicted program printed, may not be yet."""

    right: bool
    output: str
    actual: str = ""
    failed: str = ""


def plain(text: str) -> str:
    """A printed line without differences that do not matter: kinds of quotes, and spaces beside signs."""
    line = " ".join(text.replace('"', "'").split())
    return re.sub(r" ?([^\w\s]) ?", r"\1", line)


def told(exercise: Exercise, answer: str) -> bool | None:
    """Whether a spoken answer is right; None when it cannot be told, because it fits neither pattern or both."""
    said = re.sub(NOT_THIS, " ", answer, flags=re.IGNORECASE)  # "when it is called, not when it is made"
    is_right = re.search(exercise.right, said, re.IGNORECASE) is not None
    is_wrong = re.search(exercise.wrong, said, re.IGNORECASE) is not None
    return None if is_right == is_wrong else is_right


def judge(exercise: Exercise, answer: str, run: Run) -> Verdict:
    """Run the exercise with this answer. Raises SandboxError when it could not run at all."""
    if exercise.is_prediction:
        ran = run({"program.py": exercise.start}, "program")
        if ran.exit_code != 0:
            raise SandboxError(f"The program of {exercise.name} itself fails: {ran.text[-300:]}")
        right = plain(answer) == plain(ran.text)
        return Verdict(right, "That is what it prints." if right else "That is not what it prints.", ran.text)
    if exercise.is_recall:
        return Verdict(bool(told(exercise, answer)), "")
    if exercise.language == "rust":
        return _judge_rust(exercise, answer, run)
    files = {
        "exercise.py": answer,
        "check.py": exercise.check,
        "harness.py": Path(harness.__file__).read_text(encoding="utf-8"),
    }
    ran = run(files, "check")
    right = ran.exit_code == 0 and ran.text.endswith(harness.ALL_PASS)
    failed = re.search(rf"^{harness.FAILED}(\w+)$", ran.text, re.MULTILINE)
    output = "\n".join(ran.text.splitlines()[-MOST_LINES:])
    if not right and harness.FAILED not in output:
        output += "\nIt ended before the checks were through."
    return Verdict(right, output.strip(), failed=failed.group(1) if failed else "")


def _judge_rust(exercise: Exercise, answer: str, run: Run) -> Verdict:
    ran = run({"exercise.rs": answer}, "rust-test" if exercise.has_tests else "rust-run")
    lines = ran.text.splitlines()
    code = re.search(r"^error\[(E\d{4})\]", ran.text, re.MULTILINE)
    if ran.exit_code == 0:
        return Verdict(
            True, "It compiles, and every test passes." if exercise.has_tests else "It compiles and runs."
        )
    # the compiler's first error matters most; of a test run the end does
    is_compiler = any(line.startswith("error") and "test failed" not in line for line in lines)
    shown = lines[:MOST_LINES] if is_compiler else lines[-MOST_LINES:]
    return Verdict(False, "\n".join(shown), failed=code.group(1) if code else "")
