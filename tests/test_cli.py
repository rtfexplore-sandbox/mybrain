"""Command tests (calling mybrain.cli.main) and end-to-end tests (running myb)."""

import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from mybrain import cli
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


def test_cap_9_version_prints_name_and_version(capsys):
    with pytest.raises(SystemExit) as stop:
        main(["--version"])

    out, err = capsys.readouterr()
    assert stop.value.code == 0
    assert out == "myb 0.1.0\n"
    assert err == ""


def test_cap_9_version_works_without_capture_folder(tmp_path, monkeypatch, capsys):
    missing = tmp_path / "no-such-folder"
    monkeypatch.setenv("MYB_CAPTURE_DIR", str(missing))

    with pytest.raises(SystemExit) as stop:
        main(["--version"])

    out, err = capsys.readouterr()
    assert stop.value.code == 0
    assert out == "myb 0.1.0\n"
    assert err == ""
    assert not missing.exists()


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


def test_default_capture_dir_constant_names_the_default_folder():
    assert cli.DEFAULT_CAPTURE_DIR == "~/mybrain/captures"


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


@pytest.mark.parametrize("args", [["--help"], ["capture", "add", "--help"]])
def test_cap_7_help_prints_usage_to_stdout_and_nothing_to_stderr(args, capsys):
    with pytest.raises(SystemExit):
        main(args)

    out, err = capsys.readouterr()
    assert out.startswith("usage:")
    assert err == ""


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


@pytest.mark.parametrize(
    "text", ["", "   ", "\t\n"], ids=["empty", "spaces", "tab-newline"]
)
def test_cap_4_empty_text_prints_error_and_exits_1(capture_folder, capsys, text):
    exit_code = main(["capture", "add", "--text", text])

    out, err = capsys.readouterr()
    assert exit_code == 1
    assert out == ""
    assert err == "error: the text is empty, nothing was captured\n"
    assert list(capture_folder.iterdir()) == []


def test_cap_5_missing_folder_prints_error_and_exits_1(tmp_path, monkeypatch, capsys):
    folder = tmp_path / "no-such-folder"
    monkeypatch.setenv("MYB_CAPTURE_DIR", str(folder))

    exit_code = main(["capture", "add", "--text", FUNCTOR])

    out, err = capsys.readouterr()
    assert exit_code == 1
    assert out == ""
    assert err == f"error: the capture folder does not exist: {folder}\n"
    assert not folder.exists()


def test_cap_6_write_refused_prints_error_and_exits_1(
    capture_folder, monkeypatch, capsys
):
    def refuse(path, *args, **kwargs):
        raise PermissionError(13, "Permission denied", str(path))

    monkeypatch.setattr("mybrain.capture.open", refuse, raising=False)

    exit_code = main(["capture", "add", "--text", FUNCTOR])

    out, err = capsys.readouterr()
    assert exit_code == 1
    assert out == ""
    assert err == (
        f"error: could not write the capture in {capture_folder}: Permission denied\n"
    )
    assert list(capture_folder.iterdir()) == []


def test_cap_3_same_second_capture_prints_numbered_path(
    capture_folder, monkeypatch, capsys
):
    fixed = datetime(2026, 12, 7, 15, 42, 10, tzinfo=timezone(timedelta(hours=-8)))
    monkeypatch.setattr("mybrain.cli.now", lambda: fixed)
    (capture_folder / "2026-12-07-154210.md").write_text("existing\n", encoding="utf-8")

    assert main(["capture", "add", "--text", FUNCTOR]) == 0

    out, _ = capsys.readouterr()
    assert out == f"{capture_folder / '2026-12-07-154210-2.md'}\n"
    assert (capture_folder / "2026-12-07-154210.md").read_text(encoding="utf-8") == (
        "existing\n"
    )


def test_relative_capture_folder_is_taken_from_where_myb_runs(
    tmp_path, monkeypatch, capsys
):
    (tmp_path / "notes").mkdir()
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("MYB_CAPTURE_DIR", "notes")

    assert main(["capture", "add", "--text", FUNCTOR]) == 0

    out, _ = capsys.readouterr()
    path = Path(out.strip())
    assert path.is_absolute()
    assert path.parent == tmp_path / "notes"
    only_file(tmp_path / "notes")


def test_relative_missing_folder_error_names_full_path(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("MYB_CAPTURE_DIR", "notes")

    assert main(["capture", "add", "--text", FUNCTOR]) == 1

    _, err = capsys.readouterr()
    assert err == f"error: the capture folder does not exist: {tmp_path / 'notes'}\n"


def test_tilde_in_capture_folder_means_home(tmp_path, monkeypatch, capsys):
    home = tmp_path / "home"
    (home / "notes").mkdir(parents=True)
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("MYB_CAPTURE_DIR", "~/notes")

    assert main(["capture", "add", "--text", FUNCTOR]) == 0

    out, _ = capsys.readouterr()
    assert Path(out.strip()).parent == home / "notes"
    only_file(home / "notes")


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


def test_cap_9_installed_myb_prints_version(tmp_path):
    myb = Path(sys.executable).parent / "myb"

    result = run([str(myb), "--version"], tmp_path / "no-such-folder")

    assert result.returncode == 0, result.stderr
    assert result.stdout == "myb 0.1.0\n"
    assert result.stderr == ""


def test_cap_4_installed_myb_refuses_empty_text(capture_folder):
    myb = Path(sys.executable).parent / "myb"

    result = run([str(myb), "capture", "add", "--text", "   "], capture_folder)

    assert result.returncode == 1
    assert result.stdout == ""
    assert result.stderr == "error: the text is empty, nothing was captured\n"
    assert list(capture_folder.iterdir()) == []
