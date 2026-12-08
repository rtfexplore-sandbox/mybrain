# Requirements: decision record

The history of why the Requirements are what they are. Entries are added, never edited, newest at the bottom. What is true now is in [requirements.md](requirements.md); when the two differ, the Current State document wins.

## 2026-12-07: First requirements for `myb capture add --text`

Decided by Rob.

- **Scope.** Only `myb capture add --text` and help. `--file`, `--url`, the clipboard and the database come later. Why: keeps the first milestone small.
- **Command style.** Noun then verb, such as `myb capture add` (decided 2026-12-05). Why: many commands are coming, and grouping keeps them findable.
- **Capture folder.** Read from the environment variable `MYB_CAPTURE_DIR`, default `~/mybrain/captures`. Why: the simplest setting; tests can point it at a temporary folder. A `--folder` option and a settings file were the alternatives.
- **File name.** `YYYY-MM-DD-HHMMSS.md` from the capture time, with `-2`, `-3` for a second capture in the same second; an existing file is never overwritten. Why: names sort by time and never collide.
- **Date in the front matter.** `captured:` with local date and time to the second and the offset from UTC. Why: several captures a day stay in order, and the time is unambiguous. Date only was the alternative.
- **File layout.** Front matter, one blank line, then the text exactly as typed, in UTF-8, ending with one newline. Why: the user's text is never changed.
- **Empty text.** Refused with a message, no file, exit code 1.
- **Missing capture folder.** An error; the folder is not created. Why: a typo in the setting shouldn't quietly create a new folder.
- **Output.** Success prints the new file's full path. Errors print a plain message to standard error and exit with code 1. Wrong usage (a missing `--text`, an unknown command or option) prints the usage and what is wrong, and exits with code 2.
- **Security.** A short section in this document rather than a separate one (recommendation, not yet a project-wide decision).

## 2026-12-08: Category Theory example text

Decided by Rob.

- **Example text.** The scenario examples use definitions of terms and concepts from category theory, such as "Functor: a map between categories that preserves composition", instead of everyday notes. CAP-1 and CAP-2 were changed to match; their behaviour is unchanged. CAP-2 now shows symbols (`η`, `⇒`) and a line break instead of an accent. Why: one consistent, clearly made-up source of examples.
