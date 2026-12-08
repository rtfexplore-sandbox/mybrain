# Architecture: decision record

The history of why MyBrain is built the way it is. Entries are added, never edited, newest at the bottom. What is true now is in [architecture.md](architecture.md); when the two differ, the Current State document wins.

## 2026-12-07: First architecture for `myb capture add --text`

Decided by Rob.

- **Language.** Python 3.13 with uv, ruff and pytest (Python decided 2026-12-04). Why: the repository template already uses them.
- **No packages.** The standard library only; the front matter is written as plain text, with no YAML package. Why: nothing in the first command needs one, and every package is planned here, never added by a coding agent.
- **Two modules.** `cli.py` handles the command line; `capture.py` makes the capture and knows nothing about the command line. Why: the capture logic can be tested on its own, and later commands reuse the same pattern.
- **The time is passed in.** `capture.py` receives the current time instead of reading the clock. Why: tests can use a fixed time.
- **Exclusive file creation.** Files are opened with `open(path, "x")`. Why: an existing file can never be overwritten.
- **Setting from an environment variable.** No settings file yet. Why: the smallest setting that works.
- **Separate decision records.** Each Input Document has a Current State document and a separate decision record file (decided 2026-12-02; Rob confirmed separate files 2026-12-07). Why: the decision records will grow fast, and keeping them apart stops an agent from mistaking an old decision for the current state.
