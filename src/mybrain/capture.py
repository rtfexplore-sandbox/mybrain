"""Make one capture: pick the file name and write the capture file.

Knows nothing about the command line. The current time is passed in, so tests
can use a fixed time.
"""

from datetime import datetime
from itertools import count
from pathlib import Path


def add_capture(text: str, capture_folder: Path, now: datetime) -> Path:
    """Write text as a new capture file in capture_folder and return its path.

    now must carry its UTC offset. The file is opened in exclusive mode, so an
    existing file is never overwritten: a second capture in the same second
    gets -2, then -3, and so on.
    """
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
        with capture_file:
            capture_file.write(content)
        return path
