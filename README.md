# The Tutor

A terminal tutor that makes you try first, gives hints one step at a time, and brings things back before you forget them.

**Status:** version 0.2, played through by a scripted learner. No person has learned with it yet.

## What it does

You commit to an answer and say how sure you are. Only then does the tutor help, and only one step for each new try.

```
$ the-tutor hint
Try first, and say how sure you are. There is no hint before that.

$ the-tutor try
It prints: 4.0
Because: 32 heads each keep their part
How sure are you, 0 to 100? 85
Wrong. That is not what it prints.
You were 85% sure, so this one goes to the Museum.
Try again, or ask for a hint.

$ the-tutor hint
Hint 1 of 4, a question:
Your number fits a model in which every query head has its own partner. What
does this configuration share?
```

A week later the Museum of Wrong Guesses shows what became of it:

```
29 Dec 2026  Memory for one long conversation  (85% sure)
    You said: 4.0
    Because: 32 heads each keep their part
    The belief behind it: The cache grows with the number of query heads.
    It prints: 1.0
    Laid to rest: right at first try when it came back.
```

The whole play, eight pretended days with a kill in the middle: [docs/transcript.md](docs/transcript.md).

**In it:** 30 exercises on Python and AI engineering, each judged by a run and with one or two further forms, so that a review cannot be answered from memory of the last answer; 91 exercises from Rustlings (imported, see below); 20 spoken questions, each also turned round.

**The rules,** enforced by code, never by a prompt; the database refuses a hint without a try and a rung out of order once more:
1. No hint before a try with a stated sureness. The same answer in other words is no new try.
2. Four rungs, one for each new try: a question, a pointer to the source, a similar solved example, the answer.
3. The tutor never writes into your file.
4. Only work without a hint counts as remembered. That decides when FSRS-6 brings the exercise back.

## Run it

Needs Docker, [uv](https://docs.astral.sh/uv/), and an image named `nightshift-worker:2` with Python 3.12, bash and gcc.

```bash
cd the-tutor && uv sync && ./check
.venv/bin/the-tutor --zone Asia/Kolkata        # sit down: next, edit, try, hint, skip, museum, progress, quit
```

With Rust: unpack the official `rustc` and `rust-std` archives into `RUST/toolchain`, then

```bash
.venv/bin/python tools/import_rustlings.py path/to/rustlings-6.5.0 RUST
.venv/bin/the-tutor --rust RUST next rust
```

By voice, in the agent protocol of the house (a suggested registry entry is in [docs/agent.toml](docs/agent.toml)):

```
$ echo '{"request": "", "said": "When it is defined, and I am ninety percent sure."}' | the-tutor agent
{"reply": "No. You were 90 percent sure. It goes to the Museum. Do you want to try again, or a hint?", "expects": {"for_seconds": 90}}
```

Your record and your files lie in `~/.local/share/the-tutor`, with a daily copy of the record in `copies/`.

## The model

The tutor needs no model. With `--model http://127.0.0.1:9931` a local one may put the first two hints in words that fit your try. It is off by default, for a measured reason: of 60 hints by Glimmer, 37 gave something away and 1 was wrong, although it was told not to and never saw the solution.

A guard stands in front of it: code first, then a second question to the model. It refused 37 of these 38, and all of 16 bad hints written on purpose. The price is that 8 of the 22 good ones were refused too. Whenever it refuses, or the model is busy or slow, you get the fixed hint. What passes says little more than the fixed hint does. Details and data: [decision 4](docs/decisions/0004-the-model-only-rewords.md).

## How it is built

Python 3.12, SQLite, one dependency. See [docs/architecture.md](docs/architecture.md) and [docs/decisions/](docs/decisions/).

## What was measured

On the home server, 29 December 2026:

| What | Result |
|---|---|
| FSRS-6 | The library gives the intervals and the memory state published in its own tests, and agrees with the formulas written out again on 20 invented histories |
| Killed with SIGKILL at a random moment, real sandbox (`tools/kill_storm.py`) | 930 kills in 1,600 commands: no try, hint or result lost, the record whole after each |
| Rustlings 6.5.0 without network | 91 of 94 fail as given and pass when solved; the other three have nothing to fix for plain rustc |
| One spoken turn, without speech | 0.08 to 0.10 s; 0.27 to 0.44 s with the server at a load of 57 on 24 threads |
| 80 answers spoken and heard again by machine (`tools/hear_answers.py`) | 79 understood, with the sureness; one machine voice, clean sound. The one that failed ("dunderset") is mended since |
| 40 other ways to answer, tried once as text | 27 judged as meant, 13 asked for again, none judged wrongly |

## Limits

- It has been tested with a script, not with a learner. Whether it teaches is open; `the-tutor progress` shows what was still known 1, 7 and 30 days later, and that is the test.
- Exercises have two forms (code, spoken) or three (predictions) that take turns. After that the first comes again. Rustlings exercises have one form only.
- Your code can cheat the checks if you want it to. The sandbox protects the server, not your honour.
- Spoken answers are judged by fixed words. Some good answers are asked for a second time.
- The hints of the model were read by Claude, not by a person, and with one model only.
- Rustlings exercises have general first hints, not hints for each known mistake.

## Licences

MIT for this repository. [fsrs](https://github.com/open-spaced-repetition/py-fsrs) 6.3.5: MIT. Used but not included: [Rustlings](https://github.com/rust-lang/rustlings) MIT, rustc MIT or Apache-2.0.
