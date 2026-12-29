# 2. Rust is mounted into the sandbox, Rustlings stays outside

Date: 2026-12-29

**Situation.** The sandbox image has no Rust, and a new image would be one more thing to build and keep.

**Choice.** The official `rustc` and `rust-std` archives are unpacked into a folder and mounted read-only at `/rust`. The image has a linker, which is all that is missing. Rustlings lessons are single files, so plain `rustc` judges them without cargo or network. `tools/import_rustlings.py` takes a lesson only when it fails as given and its official solution passes: 91 of 94 do. The other three pass as given: `intro1`, and two that need clippy.

**Rejected.** An image of our own; the `rustlings` program, which wants cargo, a terminal of its own, and shows hints without a try.

**Cost.** The lessons are not in this repository; another machine needs the two downloads and one command.
