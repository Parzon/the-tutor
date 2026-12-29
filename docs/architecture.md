# Architecture

Four zoom levels (the C4 model). Stop reading when you know enough. Every diagram must be true today.

## Level 1: Context
One learner, strong in Python, wants depth in Python, AI engineering and Rust. The tutor makes the learner commit to an answer first, helps in small steps, and brings things back when they are about to be forgotten.

```mermaid
flowchart LR
  learner([Learner])
  orchestrator[Voice orchestrator]
  tutor[The Tutor]
  model[Local language model]
  docker[Docker]

  learner -->|"tries, asks for hints, in a terminal"| tutor
  learner -->|speaks| orchestrator
  orchestrator -->|"one spoken turn, as JSON"| tutor
  tutor -->|"runs learner code, without network"| docker
  tutor -.->|"may put a hint in other words"| model
```

What it is not: it is no chat, and no model decides anything in it. Without the model everything works; without Docker spoken questions work and code is not judged.

## Level 2: Containers

```mermaid
flowchart LR
  desk["the-tutor (command line, ends after each command or on quit)"]
  agent["the-tutor agent (one spoken turn, then ends)"]
  record[("tutor.sqlite3")]
  copies[("copies/: one a day, 7 kept")]
  work[("work/: the learner's files")]
  sandbox["sandbox container, one for each run"]
  own[("exercises/: 30 exercises, 20 spoken questions")]
  rust[("Rust folder: toolchain, 91 Rustlings lessons")]
  model["model server, 127.0.0.1:9931"]

  desk & agent -->|read and write| record
  desk & agent -->|once a day| copies
  desk -->|creates once, reads| work
  desk -->|"files in, output out"| sandbox
  sandbox -->|"read only"| rust
  desk & agent -->|read| own
  desk -->|read| rust
  desk -.->|HTTP| model
```

| Container | Technology | Runs as | Lost if it is killed |
|---|---|---|---|
| Command line | Python 3.12, `fsrs` | A command | The line being typed |
| Agent | The same program | A command, about 0.1 s for a turn | Nothing |
| Record | SQLite, WAL, flushed at every change | A file | Nothing |
| Learner's files | Text | Files, one for each time an exercise is opened | Nothing; they are never changed or deleted |
| Sandbox | Docker, image `nightshift-worker:2` | A container without network, rights or writable disk | It ends itself: 10 s for Python, 60 s for Rust |
| Rust folder | rustc 1.101.0, Rustlings 6.5.0 | Files outside this repository | Made again by `tools/import_rustlings.py` |

No part runs all the time, and nothing polls the model.

## Level 3: Components

```mermaid
flowchart TB
  main["__main__"] --> agent & desk & sandbox & model
  desk --> screen
  agent --> speech & screen
  screen --> lesson
  lesson --> record & judge & ladder & wording
  record --> schedule & rules
  judge --> sandbox & harness & exercises & rules
  model --> wording
  wording --> guard
  guard & ladder --> exercises & rules
```

An arrow that follows from two others is left out.

| Module | One job | Pure? |
|---|---|---|
| `rules` | When a try counts, when a hint may be given, what an exercise was worth, what enters the Museum | yes |
| `schedule` | When an exercise comes back (FSRS-6) and which one is next, from the record | yes |
| `exercises` | Exercises and spoken questions on disk as plain values | reads files |
| `ladder` | What each rung says, from the exercise file alone | yes |
| `guard` | Does a worded hint give the answer away, say what no fact says, or say more than the fixed one? | yes |
| `wording` | The two questions to the model: word this hint; look at it again | takes a `complete` function |
| `model` | One question over HTTP, no retry, only when a session is free | no |
| `harness` | Runs inside the sandbox: the checks of an exercise on the learner's code | no |
| `sandbox` | One program in a container, with limits | no |
| `judge` | Right or wrong: by a run, or by fixed patterns for a spoken answer | takes a `run` function |
| `record` | The only writer of the database | no |
| `lesson` | The steps: open, try, hint, put away. For the desk or the voice | clock, sandbox and model are passed in |
| `speech` | Commands, sureness and numbers in what was said | yes |
| `agent` | One spoken turn in the agent protocol | takes two streams |
| `screen` | What the learner reads, and what stays covered | yes |
| `desk` | One command at the terminal, as text; the learner's files | no |
| `__main__` | Command line: reads the arguments, puts the parts together | no |

`tools/` holds three programs that are not part of the tutor: `play.py` (the transcript), `measure_hints.py` (the model's hints) and `import_rustlings.py`.

## Level 4: Code

**One sitting with one exercise**
```mermaid
stateDiagram-v2
  [*] --> open: next
  open --> tried: a try with its sureness is written down
  tried --> solved: the run says right
  tried --> wrong: the run says wrong
  wrong --> tried: another answer
  wrong --> hinted: hint, one rung
  hinted --> tried: another answer
  hinted --> shown: that was rung 4, the answer
  open --> skipped
  wrong --> skipped
  hinted --> skipped
  solved --> [*]
  shown --> [*]
  skipped --> [*]
```
From `hinted` there is no way to the next hint except through a new try. A try must differ from the start and from every earlier try; a changed comment, other spaces, or 4 for 4.0 are no difference.

**The rules are written twice.** `rules` refuses politely. The database refuses in any case, whatever the program does:

| Rule | Constraint |
|---|---|
| No hint without a try | `hints (episode, after_try)` is a foreign key to `tries` |
| One hint for one try | `UNIQUE (episode, after_try)` |
| Rungs in order, so never the answer first | trigger `rungs_in_order` |
| One open exercise at the desk, one by voice | a unique index on open episodes |
| Sureness before the verdict | `sure NOT NULL`, written before the run |

**Forms.** An exercise has two or three forms with the same right idea: other numbers and names, or the question turned round. They take turns, counted by how often it was tried, so the last answer does not fit the next time. Which form was given is stored with each sitting. That two forms ask for the same idea is shown by running, in `tests/test_forms.py`:

| Kind | What must hold for every form |
|---|---|
| Prediction | One rule in `idea.py`, which never runs the program, foretells the output; each known wrong belief, also written as a rule, fails |
| Code | The first form's solution, carried over by `dress.py`, passes; each of its known mistakes fails at the same check |
| Spoken | Sample answers, one right and one wrong; that the idea is the same was only read |

**What it is worth.** Only work without help counts as remembered:

| How it went | Grade for FSRS |
|---|---|
| First try right, at least 50% sure | Good |
| First try right, less sure | Hard |
| Code right after several runs, no hint | Hard |
| Any hint; a second prediction; the answer shown; put away after a wrong try | Again |

**A hint from the model** passes four gates, and at each of them the fixed hint takes over: a session is free; the reply comes within 40 seconds; `guard` finds nothing; a second question to the model, which compares the new hint with the fixed one and knows the answer, finds nothing.

## Across all levels
- **Where state lives.** Tries, hints and results in the record. The schedule is stored nowhere: it is calculated from the record each time.
- **When it is killed.** A try is on disk before it runs; the next start judges it. A hint is on disk before it is shown; `show` repeats it. Results and the end of an exercise are one transaction.
- **What comes in from outside.** The learner's code runs only in the sandbox; the tutor itself only parses it. What the model says is shown after the gates, as text. What was heard is matched against fixed patterns.
- **A newer record version** is made from an older one at opening, in one transaction. Version 2 added the form.
- **Days** are the learner's calendar days (`--zone`), so that Monday 20:00 to Tuesday 19:00 is one day.
