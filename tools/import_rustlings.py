"""Turn a copy of Rustlings (MIT, https://github.com/rust-lang/rustlings) into exercises for the tutor.

    python tools/import_rustlings.py RUSTLINGS_FOLDER RUST_FOLDER

RUST_FOLDER holds `toolchain` (the unpacked rustc and rust-std archives) and gets `lessons`. Each exercise is run first:
it is taken only when it fails as given and its official solution passes, with plain rustc and without network. The
texts of the ladder come from Rustlings, the Rust book and `rustc --explain`; nothing is invented here.
"""

import json
import re
import subprocess
import sys
import tomllib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

from the_tutor.sandbox import Sandbox

BOOK = "https://doc.rust-lang.org/book/"
MOST_EXPLAINED_LINES = 60
FIRST_QUESTION = (
    "Read only the first thing the compiler or the test says. Which line does it point to, and what did it expect to "
    "find there? Say it in your own words before you change anything."
)
QUESTIONS = {
    "E0382": "Who owns the value on the line the compiler marks, and on which line did it change hands?",
    "E0499": "How many mutable borrows of this value are alive at the marked line, and where does each end?",
    "E0502": "Which borrow is still in use at the marked line, and what does the other one want to do?",
    "E0505": "Who still borrows the value at the moment it is moved away?",
    "E0384": "What does Rust assume about a name unless you say otherwise?",
    "E0596": "Which permission does the marked line need, and where is it given or withheld?",
    "E0308": "Which type does the marked place expect, which one does it get, and which of the two is wrong?",
    "E0277": "Which ability does the marked operation ask of this type? Who could give it?",
    "E0425": "Where would the compiler have to find this name, and is it there?",
    "E0106": "The result borrows from something. From which argument, and how should a caller know?",
    "E0597": "Which value lives shorter than the reference to it?",
    "E0004": "Which case can happen and is not spoken about?",
    "E0433": "In which module does this name live, and is that module in reach here?",
    "E0603": "Who may see this item, and who is asking?",
    "E0599": "On which type is the method called, and where would it have to be defined?",
}


def explain(toolchain: Path, code: str) -> str:
    """The compiler's own explanation, with a wrong and a right example."""
    done = subprocess.run(
        [str(toolchain / "bin" / "rustc"), "--explain", code],
        capture_output=True,
        text=True,
        check=False,
        timeout=30,
    )
    return "\n".join(done.stdout.splitlines()[:MOST_EXPLAINED_LINES]) if done.returncode == 0 else ""


def as_toml(values: dict[str, object]) -> str:
    """Strings, numbers and booleans as TOML; JSON writes them the same way."""
    return "".join(f"{key} = {json.dumps(value)}\n" for key, value in values.items())


def main() -> int:
    """Import everything that can be judged here; say what was left out."""
    source, rust = (Path(argument).expanduser().absolute() for argument in sys.argv[1:])
    sandbox = Sandbox(rust=rust / "toolchain")
    info = tomllib.loads((source / "rustlings-macros" / "info.toml").read_text(encoding="utf-8"))
    taken, left_out = 0, []
    for order, item in enumerate(info["exercises"], start=1):
        name, place = item["name"], f"{item.get('dir', '')}/{item['name']}.rs"
        start = (source / "exercises" / place).read_text(encoding="utf-8")
        solution = (source / "solutions" / place).read_text(encoding="utf-8")
        what = "rust-test" if item.get("test", True) else "rust-run"
        before, after = (sandbox.run({"exercise.rs": code}, what) for code in (start, solution))
        if before.exit_code == 0 or after.exit_code != 0:
            left_out.append(
                f"{name} ({'passes as given' if before.exit_code == 0 else 'its solution fails here'})"
            )
            continue
        error = re.search(r"^error\[(E\d{4})\]", before.text, re.MULTILINE)
        code = error.group(1) if error else ""
        readme = (source / "exercises" / item["dir"] / "README.md").read_text(encoding="utf-8")
        link = next(iter(re.findall(r"\((https://doc\.rust-lang\.org/[^)]+)\)", readme)), BOOK)
        solved = f"{explain(rust / 'toolchain', code)}\n\n" if code else ""
        folder = rust / "lessons" / f"rust-{name.replace('_', '-')}"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "start.rs").write_text(start, encoding="utf-8")
        (folder / "solution.rs").write_text(solution, encoding="utf-8")
        toml = {
            "track": "rust", "kind": "write", "language": "rust", "order": order,
            "title": f"Rustlings: {name}",
            "task": f"Make it {'compile and pass its tests' if what == 'rust-test' else 'compile and run'}."
            " What to change is said in the file.",
            "question": QUESTIONS.get(code, FIRST_QUESTION),
            "pointer": "This chapter of the Rust book treats it.", "link": link,
            "example": f"{solved}Rustlings itself says:\n{item['hint'].strip()}",
            "why": f"Read on: {link}", "has_tests": what == "rust-test",
        }  # fmt: skip
        (folder / "exercise.toml").write_text(
            as_toml(toml), encoding="utf-8"
        )  # last: without it there is no exercise
        taken += 1
    sys.stdout.write(f"{taken} exercises taken. Left out: {', '.join(left_out) or 'none'}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
