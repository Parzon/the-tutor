# Architecture

Four zoom levels (the C4 model). Stop reading when you know enough. Every diagram must be true today.

## Level 1: Context
Who uses this, and which outside systems it talks to. No technology here.

```mermaid
flowchart LR
  owner([Owner]) -->|asks for| system[The tutor]
  system -->|reads| outside[(An outside system)]
```

## Level 2: Containers
The things that run or store data separately: programs, databases, folders, web pages. Name the technology, the port
or path, and what each arrow carries.

```mermaid
flowchart LR
  owner([Owner]) -->|command line| program["the_tutor (Python)"]
  program -->|reads and writes| store[("data/ (files)")]
```

| Container | Technology | Runs as | Loses what if it dies |
|---|---|---|---|
| the_tutor | Python 3.12 | a command | nothing |

## Level 3: Components
The modules inside each container. Every module in `src/` is in this table; `./check` fails if one is missing.
Arrows point from the module that imports to the module it needs, and never back.

| Module | One job | Needs | Pure? |
|---|---|---|---|
| `__main__` | Command line: parse, call, print | | no |

## Level 4: Code
Only what a reader cannot see quickly in the code: the main data shapes, the states a thing moves through, the one
algorithm worth explaining. Often this section is three lines.

## Across all levels
- **Where state lives**, and which module is the only one that writes it.
- **What comes in from outside**, and where it is checked.
- **What happens when the power goes** at the worst moment.
