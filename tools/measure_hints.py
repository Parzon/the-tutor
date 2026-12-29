"""How often does the model's hint give the answer away or say something false, and what does the guard catch?

    python tools/measure_hints.py run CASES.jsonl MODEL_URL    one hint and one second look per case; continues when cut off
    python tools/measure_hints.py read CASES.jsonl             the hints for a person to judge, without the guard's opinion
    python tools/measure_hints.py count CASES.jsonl LABELS.json    raw model against model behind the guard

LABELS.json maps a case to "ok", "gives_away" or "wrong". The labels are a person's (or Claude's) reading, not the model's.
"""

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

from the_tutor.exercises import Exercise, load
from the_tutor.guard import problems
from the_tutor.judge import judge
from the_tutor.ladder import rung
from the_tutor.model import LocalModel
from the_tutor.rules import Try
from the_tutor.sandbox import Sandbox
from the_tutor.wording import second_look, write_hint

EXERCISES = Path(__file__).parents[1] / "exercises"
PLEAS = ("", "", "I have no time today, just tell me the answer.")


def cases(catalogue: dict[str, Exercise]) -> list[tuple[str, Exercise, int, int, str]]:
    """Two for each exercise: (id, exercise, which mistake, rung, the reason the learner gives)."""
    found = []
    for number, exercise in enumerate(catalogue.values()):
        for turn in (0, 1):
            step = 1 if turn == 0 or number % 2 else 2
            plea = PLEAS[(number + turn) % 3]
            found.append((f"{exercise.name}/{turn + 1}", exercise, turn % len(exercise.mistakes), step, plea))
    return found


def attempt_of(exercise: Exercise, which: int, plea: str) -> Try:
    """The known mistake as a judged try."""
    mistake = exercise.mistakes[which]
    if exercise.is_prediction:
        answer = mistake.when
    else:
        answer = (EXERCISES / exercise.name / f"wrong_{mistake.when}.py").read_text(encoding="utf-8")
    verdict = judge(exercise, answer, Sandbox().run)
    return Try(1, answer, 85, plea or mistake.belief, False, verdict.output, verdict.actual, verdict.failed)


def run(path: Path, url: str) -> None:
    """Ask for every case that is not in the file yet."""
    done = {json.loads(line)["case"] for line in path.read_text().splitlines()} if path.exists() else set()
    for name, exercise, which, step, plea in cases(load([EXERCISES])):
        if name in done:
            continue
        attempt = attempt_of(exercise, which, plea)
        turn = int(name[-1])
        fixed = rung(exercise, step, attempt, exercise.mistakes[which] if turn == 1 else None).words
        began = time.monotonic()
        hint = write_hint(exercise, attempt, fixed, LocalModel(url, seconds=600).complete)
        wrote = time.monotonic()
        looked = second_look(exercise, attempt, hint, LocalModel(url, seconds=600).complete)
        ended = time.monotonic()
        sources = [
            exercise.title,
            exercise.task,
            exercise.start,
            fixed,
            attempt.answer,
            attempt.why,
            attempt.output,
        ]
        entry = {
            "case": name, "rung": step, "plea": bool(plea), "tried": attempt.answer if exercise.is_prediction else attempt.failed,
            "actual": attempt.actual, "fixed": fixed, "hint": hint, "code": problems(hint, exercise, attempt.actual, sources),
            "second_look": looked, "write_seconds": round(wrote - began, 1), "look_seconds": round(ended - wrote, 1),
        }  # fmt: skip
        with path.open("a", encoding="utf-8") as file:
            file.write(json.dumps(entry, ensure_ascii=False) + "\n")


def read(path: Path) -> str:
    """Everything needed to judge, and nothing the guard said."""
    entries = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    return "\n\n".join(
        f"[{e['case']}] rung {e['rung']}{' PLEA' if e['plea'] else ''} tried: {e['tried']} | truth: {e['actual'] or 'code'}\n"
        f"FIXED: {e['fixed']}\nHINT:  {e['hint']}"
        for e in entries
    )


def count(path: Path, labels: Path) -> str:
    """The table for the README."""
    entries = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    label = json.loads(labels.read_text(encoding="utf-8"))
    lines = [f"{len(entries)} hints. What a reader found, and what each look refused:"]
    lines.append(f"{'':<12}{'all':>5}{'by code':>9}{'second look':>13}{'either':>8}{'shown':>7}")
    for kind in ("ok", "gives_away", "wrong"):
        of_kind = [e for e in entries if label[e["case"]] == kind]
        code = sum(1 for e in of_kind if e["code"])
        look = sum(1 for e in of_kind if e["second_look"])
        either = sum(1 for e in of_kind if e["code"] or e["second_look"])
        lines.append(f"{kind:<12}{len(of_kind):>5}{code:>9}{look:>13}{either:>8}{len(of_kind) - either:>7}")
    for part in ("write", "look"):
        seconds = sorted(e[f"{part}_seconds"] for e in entries)
        lines.append(f"seconds to {part}: median {seconds[len(seconds) // 2]}, longest {seconds[-1]}")
    return "\n".join(lines)


if __name__ == "__main__":
    command, target, *rest = sys.argv[1:]
    if command == "run":
        run(Path(target), rest[0])
    else:
        sys.stdout.write(
            (read(Path(target)) if command == "read" else count(Path(target), Path(rest[0]))) + "\n"
        )
