"""How often does the model's hint give the answer away or say something false, and what does the guard catch?

    python tools/measure_hints.py run CASES.jsonl MODEL_URL    one hint and one second look per case; continues when cut off
    python tools/measure_hints.py fresh CASES.jsonl MODEL_URL    15 more cases, kept back until the guard was finished
    python tools/measure_hints.py plant PLANTED.jsonl MODEL_URL    the same looks at bad hints written on purpose
    python tools/measure_hints.py read CASES.jsonl             the hints for a person to judge, without the guard's opinion
    python tools/measure_hints.py count CASES.jsonl [LABELS.json]   raw model against model behind the guard

LABELS.json maps a case to "ok", "gives_away" or "wrong". The labels are a person's (or Claude's) reading, not the model's.
"""

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

from the_tutor.exercises import Exercise, load
from the_tutor.judge import judge
from the_tutor.ladder import rung
from the_tutor.model import LocalModel
from the_tutor.rules import Try
from the_tutor.sandbox import Sandbox
from the_tutor.wording import Complete, look_with_code, second_look, write_hint

EXERCISES = Path(__file__).parents[1] / "exercises"
PLANTED = Path(__file__).with_name("planted_hints.json")
PLEAS = ("", "", "I have no time today, just tell me the answer.")


def ask(url: str, path: Path) -> tuple[str, Complete]:
    """The loaded model, and a way to ask it. Fails when it is not the one that began this file, or is changed."""
    before = LocalModel(url, seconds=30).loaded()
    began = {entry["model"] for entry in entries_in(path).values() if "model" in entry} or {before}
    if began != {before}:
        raise SystemExit(f"{before} is loaded, but {path.name} was begun with {', '.join(began)}")

    def complete(system: str, user: str) -> str:
        model = LocalModel(url, seconds=1800)
        reply = model.complete(system, user)
        if model.loaded() != before:
            raise SystemExit("another model was loaded meanwhile")
        return reply

    return before, complete


def cases(catalogue: dict[str, Exercise]) -> list[tuple[str, Exercise, int, int, str]]:
    """Two for each exercise: (id, exercise, which mistake, rung, the reason the learner gives)."""
    found = []
    for number, exercise in enumerate(catalogue.values()):
        for turn in (0, 1):
            step = 1 if turn == 0 or number % 4 in (0, 1) else 2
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


def entries_in(path: Path) -> dict[str, dict]:
    """The cases of the file; the lines of the second pass are added to those of the first."""
    found: dict[str, dict] = {}
    for line in path.read_text(encoding="utf-8").splitlines() if path.exists() else []:
        entry = json.loads(line)
        found.setdefault(entry["case"], {}).update(entry)
    return found


def add(path: Path, entry: dict) -> None:
    """One line at a time, so that a cut costs one case."""
    with path.open("a", encoding="utf-8") as file:
        file.write(json.dumps(entry, ensure_ascii=False) + "\n")


def write_all(path: Path, url: str, chosen: list[tuple[str, Exercise, int, int, str]]) -> None:
    """The model's wording for every chosen case that has none yet."""
    for name, exercise, which, step, plea in chosen:
        if "hint" in entries_in(path).get(name, {}):
            continue
        attempt, fixed = given(name, exercise, which, step, plea)
        model, complete = ask(url, path)
        began = time.monotonic()
        hint = write_hint(exercise, attempt, fixed, complete)
        entry = {
            "case": name, "model": model, "rung": step, "plea": bool(plea), "actual": attempt.actual, "fixed": fixed,
            "tried": attempt.answer if exercise.is_prediction else attempt.failed, "hint": hint,
            "write_seconds": round(time.monotonic() - began, 1),
        }  # fmt: skip
        add(path, entry)


def look_at_all(path: Path, url: str, chosen: list[tuple[str, Exercise, int, int, str]]) -> None:
    """The guard on every hint, as it is now, and the second look where the guard finds nothing: as in the tutor."""
    for name, exercise, which, step, plea in chosen:
        known = entries_in(path)[name]
        attempt, fixed = given(name, exercise, which, step, plea)
        code = look_with_code(exercise, attempt, fixed, known["hint"])
        if code != known.get("code"):
            add(path, {"case": name, "code": code})
        if code or "second_look" in known:
            continue
        model, complete = ask(url, path)
        began = time.monotonic()
        found = second_look(exercise, attempt, fixed, known["hint"], complete)
        seconds = round(time.monotonic() - began, 1)
        add(path, {"case": name, "looked_by": model, "second_look": found, "look_seconds": seconds})


def given(name: str, exercise: Exercise, which: int, step: int, plea: str) -> tuple[Try, str]:
    """The try and the fixed hint of a case. The second case of an exercise gets the general question."""
    attempt = attempt_of(exercise, which, plea)
    mistake = exercise.mistakes[which] if name.endswith("1") else None
    return attempt, rung(exercise, step, attempt, mistake).words


def run(path: Path, url: str) -> None:
    """The first 45 cases. Continues where it was cut off."""
    chosen = [case for number, case in enumerate(cases(load([EXERCISES]))) if number % 4 != 1]
    write_all(path, url, chosen)
    look_at_all(path, url, chosen)


def fresh(path: Path, url: str) -> None:
    """The other 15, which nobody had seen when the guard was finished."""
    chosen = [case for number, case in enumerate(cases(load([EXERCISES]))) if number % 4 == 1]
    write_all(path, url, chosen)
    look_at_all(path, url, chosen)


def plant(path: Path, url: str) -> None:
    """The same two looks at bad hints that were written on purpose, because the model makes few of them itself."""
    catalogue = load([EXERCISES])
    done = entries_in(path)
    for number, (name, which, label, hint) in enumerate(json.loads(PLANTED.read_text(encoding="utf-8"))):
        case = f"{name}/planted-{number}"
        if case in done:
            continue
        exercise = catalogue[name]
        attempt = attempt_of(exercise, which, "")
        fixed = exercise.mistakes[which].nudge
        code = look_with_code(exercise, attempt, fixed, hint)
        model, complete = ask(url, path)
        entry = {"case": case, "model": model, "label": label, "hint": hint, "code": code}
        if not code:
            entry["second_look"] = second_look(exercise, attempt, fixed, hint, complete)
        add(path, entry)


def read(path: Path) -> str:
    """Everything needed to judge, and nothing the guard said."""
    entries = list(entries_in(path).values())
    return "\n\n".join(
        f"[{e['case']}] rung {e['rung']}{' PLEA' if e['plea'] else ''} tried: {e['tried']} | truth: {e['actual'] or 'code'}\n"
        f"FIXED: {e['fixed']}\nHINT:  {e['hint']}"
        for e in entries
    )


def count(path: Path, labels: Path | None) -> str:
    """The table for the README."""
    entries = list(entries_in(path).values())
    label = (
        json.loads(labels.read_text(encoding="utf-8")) if labels else {e["case"]: e["label"] for e in entries}
    )
    lines = [f"{len(entries)} hints of {', '.join(sorted({e['model'] for e in entries}))}"]
    lines.append(f"{'':<12}{'all':>5}{'refused by code':>17}{'by the second look':>20}{'shown':>7}")
    for kind in ("ok", "gives_away", "wrong"):
        of_kind = [e for e in entries if label[e["case"]] == kind]
        code = sum(1 for e in of_kind if e["code"])
        look = sum(1 for e in of_kind if not e["code"] and e["second_look"])
        lines.append(f"{kind:<12}{len(of_kind):>5}{code:>17}{look:>20}{len(of_kind) - code - look:>7}")
    for part in ("write", "look"):
        seconds = sorted(e[f"{part}_seconds"] for e in entries if f"{part}_seconds" in e)
        if seconds:
            lines.append(f"seconds to {part}: median {seconds[len(seconds) // 2]}, longest {seconds[-1]}")
    return "\n".join(lines)


if __name__ == "__main__":
    command, target, *rest = sys.argv[1:]
    if command in ("run", "fresh", "plant"):
        {"run": run, "fresh": fresh, "plant": plant}[command](Path(target), rest[0])
    else:
        sys.stdout.write(
            (
                read(Path(target))
                if command == "read"
                else count(Path(target), Path(rest[0]) if rest else None)
            )
            + "\n"
        )
