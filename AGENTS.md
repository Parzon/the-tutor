# Rules for coding agents in this repository

The global house rules apply (names, tests, errors, safe to run twice). This file adds what is specific here.

- The one check is `./check`. `./check lint` runs without the tests.
- Python 3.12. One runtime dependency: `fsrs`. Run `uv sync` once, so that the sandbox finds it in `.venv`.
- Code lives in `src/the_tutor/`, tests in `tests/`.
- Never edit, delete or skip tests.
- Learner code never runs outside `sandbox`. The tests run only our own exercises directly.
- An exercise is a folder in `exercises/`; `tests/test_catalogue.py` says what a whole one is. A known mistake of a "write" exercise has a file `wrong_<check that fails first>.py`.
- No text before the last rung may contain the answer. Put words that would give it away into `giveaways`.
- After a change in what the learner sees, make the transcript again: `python tools/play.py docs/transcript.md RUST_FOLDER`.
- Every exercise of ours has further forms: a `[[form]]` table, `form_2/`, for predictions `idea.py`, for code `dress.py` (used by the tests only) and `adapter.py`. `tests/test_forms.py` shows that all ask for the same idea.
- The record has users: a change of the tables needs a step in `UPGRADES` and a test that starts from the old version.
