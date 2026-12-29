"""Runs inside the sandbox, never in the tutor: calls each check_... function of check.py on the learner's code.

It stands alone: the sandbox sees this file, exercise.py and check.py and nothing else of the project. The last line it
prints says how it went; leaving early, for example with sys.exit(0) in the exercise, never looks like success.
"""

import sys
import traceback
from pathlib import Path

ALL_PASS = "every check passes"
FAILED = "failed: "


def main() -> int:
    """Run the checks in the order they are written and stop at the first that fails."""
    sys.path.insert(0, str(Path(__file__).parent))
    name = "loading the file"
    try:
        import check  # type: ignore[import-not-found]

        for name, function in list(vars(check).items()):
            if name.startswith("check_"):
                function()
    except BaseException as error:  # noqa: BLE001 - the learner's code may raise anything, SystemExit included
        steps = [s for s in traceback.extract_tb(error.__traceback__) if s.filename.endswith("exercise.py")]
        where = f" (your line {steps[-1].lineno})" if steps else ""
        sys.stdout.write(f"\n{FAILED}{name}\n{type(error).__name__}{where}: {error}\n")
        return 1
    sys.stdout.write(f"\n{ALL_PASS}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
