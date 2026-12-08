"""The myb command: reads the arguments, prints, sets the exit code."""

import argparse
import os
from datetime import datetime
from pathlib import Path

from mybrain.capture import add_capture


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="myb", description="MyBrain: a personal knowledge base."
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
    """MYB_CAPTURE_DIR, or ~/mybrain/captures when it is not set or is empty."""
    folder = os.environ.get("MYB_CAPTURE_DIR")
    if folder:
        return Path(folder)
    return Path.home() / "mybrain" / "captures"


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.noun == "capture" and args.verb == "add":
        path = add_capture(args.text, capture_folder(), datetime.now().astimezone())
        print(path)
    return 0
