"""Make one capture: pick the file name and write the capture file.

Knows nothing about the command line. The current time is passed in, so tests
can use a fixed time.
"""

from datetime import datetime
from pathlib import Path


def add_capture(text: str, capture_folder: Path, now: datetime) -> Path:
    """Write text as a new capture file in capture_folder and return its path.

    now must carry its UTC offset. The file is opened in exclusive mode, so an
    existing file is never overwritten.
    """
    now = now.replace(microsecond=0)
    path = capture_folder / f"{now:%Y-%m-%d-%H%M%S}.md"
    content = f"---\ncaptured: {now.isoformat()}\n---\n\n{text}\n"
    with open(path, "x", encoding="utf-8", newline="") as capture_file:
        capture_file.write(content)
    return path
