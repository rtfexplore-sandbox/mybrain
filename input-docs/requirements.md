# Requirements: current state

What MyBrain must do, as it stands today. Each requirement is a scenario with a concrete example, so anyone can check it from outside by running the command and looking at the result.

This is the Current State document. Why each requirement is what it is: [requirements-decisions.md](requirements-decisions.md).

## What MyBrain is

MyBrain is a personal knowledge base on the command line. The command is `myb`. Commands are grouped as noun then verb, such as `myb capture add`.

## Scope of this version

Only one command: `myb capture add --text "..."`. It saves a short piece of text as a markdown capture file. `myb` also shows its help and its version number.

Out of scope for now: `--file`, `--url`, the clipboard, a database, and any command other than `capture add`, help and `--version`.

## Words used here

The terms (capture, capture file, capture folder, front matter) are defined in [glossary.md](glossary.md).

## The capture folder

The capture folder is the folder named in the environment variable `MYB_CAPTURE_DIR`. If that variable is not set or is empty, it is `~/mybrain/captures` (the folder `mybrain/captures` inside the user's home folder).

- A `~` at the start of `MYB_CAPTURE_DIR` means the user's home folder, as in the default. Example: `MYB_CAPTURE_DIR` is `~/notes` (the `~` was kept, as happens when it is typed inside quotes) and the home folder is `/home/vscode`, so the capture folder is `/home/vscode/notes`.
- A relative `MYB_CAPTURE_DIR` is taken from the folder `myb` is run in, and `myb` still prints the file's full path. Example: `MYB_CAPTURE_DIR` is `notes` and `myb` is run in `/tmp`, so the capture folder is `/tmp/notes` and `myb` prints `/tmp/notes/2026-12-07-154210.md`, not `notes/2026-12-07-154210.md`.
- Error messages name the capture folder by its full path too. Example: `MYB_CAPTURE_DIR` is `notes`, `myb` is run in `/tmp`, and `/tmp/notes` does not exist, so `myb` prints `error: the capture folder does not exist: /tmp/notes`.

## Scenarios

In every example, the capture folder is `/tmp/captures`, it exists and is empty, and the local time is 7 December 2026, 3:42:10 PM, at UTC minus 8 hours.

### CAP-1: Capture text

```
myb capture add --text "Functor: a map between categories that preserves composition"
```

- Writes a new file `/tmp/captures/2026-12-07-154210.md` with exactly this content (a blank line follows the front matter, and the file ends with one newline):

  ```
  ---
  captured: 2026-12-07T15:42:10-08:00
  ---

  Functor: a map between categories that preserves composition
  ```

- Prints the full path of the new file, `/tmp/captures/2026-12-07-154210.md`, on one line.
- Exits with code 0.

### CAP-2: The text is kept exactly as typed

```
myb capture add --text "Natural transformation η: F ⇒ G
one morphism η_X for each object X"
```

- The text below the front matter is exactly what was given, including symbols such as `η` and `⇒` and line breaks, saved as UTF-8. Nothing is trimmed or reformatted.
- `myb` then adds one newline after the text, even when the text already ends with a line break. So text that ends with a line break gives a file that ends with two.

### CAP-3: Two captures in the same second

The folder already has `2026-12-07-154210.md`, and a second capture is made at the same second.

- The new file is `2026-12-07-154210-2.md` (then `-3`, and so on).
- An existing file is never changed or overwritten.

### CAP-4: Empty text is refused

```
myb capture add --text ""
myb capture add --text "   "
```

- Text that is empty or only spaces, tabs or line breaks is refused.
- Prints `error: the text is empty, nothing was captured` to standard error.
- Writes no file. Exits with code 1.

### CAP-5: The capture folder does not exist

`MYB_CAPTURE_DIR` is `/tmp/no-such-folder`, which does not exist.

- Prints `error: the capture folder does not exist: /tmp/no-such-folder` to standard error.
- Does not create the folder. Writes no file. Exits with code 1.

### CAP-6: The capture file cannot be written

The capture folder exists, but MyBrain is not allowed to write to it.

- Prints `error: could not write the capture in /tmp/captures: ` followed by the system's short reason, to standard error. Example: `error: could not write the capture in /tmp/captures: Permission denied`. The short reason is the operating system's message alone, not Python's longer `[Errno 13] Permission denied: '...'` text.
- Writes no file. Exits with code 1.

### CAP-7: Help

```
myb --help
myb capture add --help
```

- `myb --help` prints usage that names the `capture` command, and exits with code 0.
- `myb capture add --help` prints usage that names the `--text` option, and exits with code 0.

### CAP-8: The command is used wrongly

```
myb capture add
```

- Leaving out `--text`, or giving an unknown command or option, prints a short usage message to standard error and exits with code 2.

### CAP-9: The version number

```
myb --version
```

- Prints `myb 0.1.0` (the program's name, a space, then its version number) on one line to standard output, prints nothing to standard error, and exits with code 0.
- Writes no file and does not need the capture folder: it works even when `MYB_CAPTURE_DIR` names a folder that does not exist.

## Security

- `myb capture add` reads nothing but its arguments and `MYB_CAPTURE_DIR`, writes only inside the capture folder, and uses no network.
- The repository holds made-up example text only, never a real capture. Example text is a definition of a term or concept from category theory (see `testing.md`).
