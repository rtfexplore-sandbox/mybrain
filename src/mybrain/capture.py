"""Make one capture: check the text, pick the file name and write the capture file.

Knows nothing about the command line. The current time is passed in, so tests
can use a fixed time. Problems are raised as CaptureError, whose message the
command prints.
"""

from datetime import datetime
from itertools import count
from pathlib import Path

# Text made only of these is empty (CAP-4): spaces, tabs and line breaks.
BLANK = " \t\r\n"


class CaptureError(Exception):
    """A capture could not be made. The message says why, for the user."""


def add_capture(text: str, capture_folder: Path, now: datetime) -> Path:
    """Write text as a new capture file in capture_folder and return its path.

    now must carry its UTC offset. The file is opened in exclusive mode, so an
    existing file is never overwritten: a second capture in the same second
    gets -2, then -3, and so on. Raises CaptureError, and writes no file, when
    the text is empty, the folder does not exist or the file can't be written.
    """
    if not text.strip(BLANK):
        raise CaptureError("the text is empty, nothing was captured")
    if not capture_folder.exists():
        raise CaptureError(f"the capture folder does not exist: {capture_folder}")

    now = now.replace(microsecond=0)
    stem = f"{now:%Y-%m-%d-%H%M%S}"
    content = f"---\ncaptured: {now.isoformat()}\n---\n\n{text}\n"
    for number in count(1):
        suffix = "" if number == 1 else f"-{number}"
        path = capture_folder / f"{stem}{suffix}.md"
        try:
            capture_file = open(path, "x", encoding="utf-8", newline="")
        except FileExistsError:
            continue
        except OSError as error:
            raise _write_error(capture_folder, error) from error
        try:
            with capture_file:
                capture_file.write(content)
        except OSError as error:
            path.unlink(missing_ok=True)
            raise _write_error(capture_folder, error) from error
        return path


def _write_error(capture_folder: Path, error: OSError) -> CaptureError:
    reason = error.strerror or str(error)
    return CaptureError(f"could not write the capture in {capture_folder}: {reason}")
