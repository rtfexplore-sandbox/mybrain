# Testing: current state

How MyBrain is tested, as it stands today. It covers `myb capture add --text`, as described in `input-docs/requirements.md`.

This is the Current State document. Why each choice was made: [testing-decisions.md](testing-decisions.md).

## Test first

Every piece of behaviour gets a failing test before the code that makes it pass. A PR adds its tests and its code together, and its description says what each test proves.

## Every scenario has a test

Each scenario in `input-docs/requirements.md` (CAP-1 to CAP-8) has at least one test whose name starts with the scenario's ID in lowercase, such as `test_cap_1_writes_capture_file`. Anyone can then find the tests for a scenario by searching for its ID.

## Three levels

| Level | What it checks | How |
|---|---|---|
| Unit | `capture.py` on its own: the file name, the file content, the same-second rule, empty text, folder errors | Call the functions directly, with a fixed time and pytest's `tmp_path` folder |
| Command | `myb` as a user meets it: arguments, printed output, error messages, exit codes | Call `mybrain.cli.main` with a list of arguments; set `MYB_CAPTURE_DIR` with `monkeypatch`; read output with `capsys` |
| End to end | The installed `myb` command really runs | Start `myb` as a separate process with `subprocess` for CAP-1 and CAP-4; check the exit code, the printed path and the file |

The end-to-end tests can't fix the clock, so they check the file name and the `captured:` line against a pattern rather than an exact time.

## Rules for test data and test runs

- Made-up text only, never a real capture. Every example text is a definition of a term or concept from category theory, such as "Functor: a map between categories that preserves composition" or "Morphism: an arrow from one object to another". Use non-ASCII symbols such as `η`, `∘` or `⇒` where a test needs them.
- Every test that writes a capture sets `MYB_CAPTURE_DIR` to a folder under `tmp_path`, so no test ever touches a real capture folder or the home folder.
- Tests need no network.
- CAP-6 (cannot write) is tested at the unit level by making the write fail with a `PermissionError`, because a folder's permissions are not enforced when tests run as the root user.

## Commands

All three must pass before a PR is ready:

```
uv run pytest
uv run ruff check
uv run ruff format --check
```
