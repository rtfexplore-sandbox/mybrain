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

## 2026-12-08: Line breaks at the end, `~` and relative capture folders

Decided by Rob. The first build (PR 13, PR Order #11) found three places where the requirements were silent or pulled two ways.

- **Text that ends with a line break.** The text is kept exactly, and one newline is always added after it, so text that already ends with a line break gives a file that ends with two. Written into CAP-2. Why: the user's text is never changed (CAP-2) and every file ends with a newline (CAP-1). Adding the newline only when the text lacks one was the alternative.
- **Relative capture folder.** `myb` always prints the file's full path, even when `MYB_CAPTURE_DIR` is relative. Why: CAP-1 promises the full path, and a full path can be pasted anywhere. Refusing a relative folder was the alternative.
- **`~` in `MYB_CAPTURE_DIR`.** A leading `~` means the user's home folder. Why: the default is written `~/mybrain/captures`, and a `~` typed inside quotes reaches `myb` unexpanded. Leaving it as a folder literally named `~` was the alternative.

## 2026-12-08: Error messages for capture folders and failed writes

Decided by Rob. The hands-off build of PR Order #12 (PR 16) made these choices where the requirements left the detail open; they are now written in so later commands follow them.

- **The system's reason in CAP-6.** The message ends with the operating system's short reason, such as `Permission denied`, not Python's longer `[Errno 13] Permission denied: '...'` text. Why: plain words for the user, and the folder is already named earlier in the message. Python's full text was the alternative.
- **Full folder path in error messages.** CAP-5 and CAP-6 name the capture folder by its full path, even when `MYB_CAPTURE_DIR` is relative or starts with `~`. Why: it matches the rule that `myb` always prints full paths. Showing the folder as typed was the alternative.

## 2026-12-09: `myb --version`

Decided by Rob.

- **A version option.** `myb --version` prints `myb 0.1.0` to standard output and exits with code 0 (CAP-9). Why: it tells the user which merged version of `myb` is installed, which matters once it is installed from main on a Mac. `myb version`, a noun-then-verb command, was the alternative; `--version` is the usual form for command-line tools and is built into `argparse`.
