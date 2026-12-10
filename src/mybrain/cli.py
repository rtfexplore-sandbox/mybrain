"""The myb command: reads the arguments, prints, sets the exit code."""

import argparse
import os
import sys
from datetime import datetime
from pathlib import Path

import mybrain
from mybrain.capture import CaptureError, add_capture

PROGRAM_NAME = "myb"
DEFAULT_CAPTURE_DIR = "~/mybrain/captures"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog=PROGRAM_NAME, description="MyBrain: a personal knowledge base."
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"{PROGRAM_NAME} {mybrain.__version__}",
    )
    nouns = parser.add_subparsers(dest="noun", metavar="command", required=True)

    capture = nouns.add_parser("capture", help="save notes as capture files")
    verbs = capture.add_subparsers(dest="verb", metavar="command", required=True)

    add = verbs.add_parser(
        "add", help="save text as a new capture file in the capture folder"
    )
    add.add_argument("--text", required=True, help="the text to capture")
    return parser


def capture_folder() -> Path:
    """MYB_CAPTURE_DIR, or ~/mybrain/captures when it is not set or is empty.

    A leading ~ means the home folder, and a relative folder is taken from the
    folder myb is run in, so the path is always a full path.
    """
    folder = os.environ.get("MYB_CAPTURE_DIR") or DEFAULT_CAPTURE_DIR
    return Path(folder).expanduser().absolute()


def now() -> datetime:
    """The local time, with its offset from UTC."""
    return datetime.now().astimezone()


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.noun == "capture" and args.verb == "add":
        try:
            path = add_capture(args.text, capture_folder(), now())
        except CaptureError as error:
            print(f"error: {error}", file=sys.stderr)
            return 1
        print(path)
    return 0
