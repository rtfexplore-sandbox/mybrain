"""Command tests (calling mybrain.cli.main) and end-to-end tests (running myb)."""

import re
import subprocess
import sys
from pathlib import Path

import pytest

from mybrain.cli import main

FUNCTOR = "Functor: a map between categories that preserves composition"
FILE_NAME = re.compile(r"\d{4}-\d{2}-\d{2}-\d{6}\.md")
CAPTURED_LINE = re.compile(
    r"captured: \d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}[+-]\d{2}:\d{2}"
)


@pytest.fixture
def capture_folder(tmp_path, monkeypatch):
    folder = tmp_path / "captures"
    folder.mkdir()
    monkeypatch.setenv("MYB_CAPTURE_DIR", str(folder))
    return folder


def only_file(folder: Path) -> Path:
    files = list(folder.iterdir())
    assert len(files) == 1
    return files[0]


# Command tests


def test_cap_1_capture_add_writes_file_and_prints_path(capture_folder, capsys):
    exit_code = main(["capture", "add", "--text", FUNCTOR])

    out, err = capsys.readouterr()
    path = only_file(capture_folder)
    assert exit_code == 0
    assert out == f"{path}\n"
    assert err == ""
    assert FILE_NAME.fullmatch(path.name)
    lines = path.read_text(encoding="utf-8").split("\n")
    assert lines[0] == "---"
    assert CAPTURED_LINE.fullmatch(lines[1])
    assert lines[2:] == ["---", "", FUNCTOR, ""]


def test_cap_2_capture_add_keeps_text_exactly(capture_folder, capsys):
    text = "Natural transformation η: F ⇒ G\none morphism η_X for each object X"

    assert main(["capture", "add", "--text", text]) == 0

    content = only_file(capture_folder).read_bytes().decode("utf-8")
    assert content.endswith("---\n\n" + text + "\n")


def test_capture_folder_comes_from_myb_capture_dir(capture_folder, capsys):
    main(["capture", "add", "--text", FUNCTOR])

    out, _ = capsys.readouterr()
    assert Path(out.strip()).parent == capture_folder


@pytest.mark.parametrize("value", [None, ""])
def test_capture_folder_defaults_to_home_mybrain_captures(
    tmp_path, monkeypatch, capsys, value
):
    home = tmp_path / "home"
    (home / "mybrain" / "captures").mkdir(parents=True)
    monkeypatch.setenv("HOME", str(home))
    if value is None:
        monkeypatch.delenv("MYB_CAPTURE_DIR", raising=False)
    else:
        monkeypatch.setenv("MYB_CAPTURE_DIR", value)

    assert main(["capture", "add", "--text", FUNCTOR]) == 0

    out, _ = capsys.readouterr()
    assert Path(out.strip()).parent == home / "mybrain" / "captures"
    only_file(home / "mybrain" / "captures")


def test_cap_7_myb_help_names_capture_command(capsys):
    with pytest.raises(SystemExit) as exit_info:
        main(["--help"])

    assert exit_info.value.code == 0
    assert "capture" in capsys.readouterr().out


def test_cap_7_capture_add_help_names_text_option(capsys):
    with pytest.raises(SystemExit) as exit_info:
        main(["capture", "add", "--help"])

    assert exit_info.value.code == 0
    assert "--text" in capsys.readouterr().out


@pytest.mark.parametrize(
    "args",
    [
        ["capture", "add"],
        ["capture", "add", "--text"],
        ["capture", "add", "--text", FUNCTOR, "--colour", "red"],
        ["capture", "remove"],
        ["capture"],
        ["note"],
        [],
    ],
    ids=[
        "no-text",
        "text-without-value",
        "unknown-option",
        "unknown-verb",
        "no-verb",
        "unknown-noun",
        "no-command",
    ],
)
def test_cap_8_wrong_use_prints_usage_and_exits_2(capture_folder, capsys, args):
    with pytest.raises(SystemExit) as exit_info:
        main(args)

    out, err = capsys.readouterr()
    assert exit_info.value.code == 2
    assert out == ""
    assert err.startswith("usage: myb")
    assert list(capture_folder.iterdir()) == []


# End-to-end tests


def run(command: list[str], capture_folder: Path) -> subprocess.CompletedProcess:
    env = {"MYB_CAPTURE_DIR": str(capture_folder), "PATH": "/usr/bin:/bin"}
    return subprocess.run(
        command, capture_output=True, text=True, encoding="utf-8", env=env
    )


def test_cap_1_installed_myb_writes_capture_file(capture_folder):
    myb = Path(sys.executable).parent / "myb"

    result = run([str(myb), "capture", "add", "--text", FUNCTOR], capture_folder)

    path = only_file(capture_folder)
    assert result.returncode == 0, result.stderr
    assert result.stdout == f"{path}\n"
    assert FILE_NAME.fullmatch(path.name)
    lines = path.read_text(encoding="utf-8").split("\n")
    assert CAPTURED_LINE.fullmatch(lines[1])
    assert lines[2:] == ["---", "", FUNCTOR, ""]


def test_cap_1_python_m_mybrain_writes_capture_file(capture_folder):
    command = [sys.executable, "-m", "mybrain", "capture", "add", "--text", FUNCTOR]

    result = run(command, capture_folder)

    path = only_file(capture_folder)
    assert result.returncode == 0, result.stderr
    assert result.stdout == f"{path}\n"
    assert path.read_text(encoding="utf-8").endswith(f"---\n\n{FUNCTOR}\n")
