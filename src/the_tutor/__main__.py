"""Command line entry point."""

import argparse
import sys
from collections.abc import Sequence

from the_tutor import __version__


def main(argv: Sequence[str] | None = None) -> int:
    """Parse the arguments, run the command, return the exit code."""
    parser = argparse.ArgumentParser(
        prog="the_tutor",
        description="A terminal tutor that makes you try first, gives hints one step at a time and brings things back before you forget them",
    )
    parser.add_argument("--version", action="version", version=__version__)
    parser.parse_args(argv)
    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
