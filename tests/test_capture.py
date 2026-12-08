"""Unit tests for mybrain.capture, with a fixed time and a tmp_path folder."""

from datetime import UTC, datetime, timedelta, timezone

import pytest

from mybrain.capture import CaptureError, add_capture

# 7 December 2026, 3:42:10 PM, at UTC minus 8 hours (the example in requirements.md)
CAPTURE_TIME = datetime(2026, 12, 7, 15, 42, 10, tzinfo=timezone(timedelta(hours=-8)))


def test_cap_1_writes_capture_file(tmp_path):
    text = "Functor: a map between categories that preserves composition"

    path = add_capture(text, tmp_path, CAPTURE_TIME)

    assert path == tmp_path / "2026-12-07-154210.md"
    assert path.read_bytes() == (
        b"---\n"
        b"captured: 2026-12-07T15:42:10-08:00\n"
        b"---\n"
        b"\n"
        b"Functor: a map between categories that preserves composition\n"
    )
    assert [p.name for p in tmp_path.iterdir()] == ["2026-12-07-154210.md"]


def test_cap_1_drops_fractions_of_a_second(tmp_path):
    time = CAPTURE_TIME.replace(microsecond=987654)

    path = add_capture("Morphism: an arrow from one object to another", tmp_path, time)

    assert path.name == "2026-12-07-154210.md"
    assert "captured: 2026-12-07T15:42:10-08:00\n" in path.read_text(encoding="utf-8")


def test_cap_1_utc_time_shows_zero_offset(tmp_path):
    time = datetime(2026, 12, 7, 23, 42, 10, tzinfo=UTC)

    path = add_capture("Morphism: an arrow from one object to another", tmp_path, time)

    assert path.name == "2026-12-07-234210.md"
    assert "captured: 2026-12-07T23:42:10+00:00\n" in path.read_text(encoding="utf-8")


def test_cap_2_keeps_text_exactly_as_given(tmp_path):
    text = "  Natural transformation η: F ⇒ G\none morphism η_X for each object X\t "

    path = add_capture(text, tmp_path, CAPTURE_TIME)

    content = path.read_bytes().decode("utf-8")
    assert content == (
        "---\ncaptured: 2026-12-07T15:42:10-08:00\n---\n\n" + text + "\n"
    )


def test_cap_2_keeps_windows_line_breaks(tmp_path):
    text = "Composition g ∘ f\r\nis associative"

    path = add_capture(text, tmp_path, CAPTURE_TIME)

    expected_end = "\n\nComposition g ∘ f\r\nis associative\n".encode()
    assert path.read_bytes().endswith(expected_end)


def test_cap_3_same_second_gets_numbered_name(tmp_path):
    first = tmp_path / "2026-12-07-154210.md"
    first.write_bytes(b"existing capture\n")

    path = add_capture(
        "Morphism: an arrow from one object to another", tmp_path, CAPTURE_TIME
    )

    assert path == tmp_path / "2026-12-07-154210-2.md"
    assert path.read_text(encoding="utf-8").endswith(
        "\n\nMorphism: an arrow from one object to another\n"
    )
    assert first.read_bytes() == b"existing capture\n"


def test_cap_3_third_capture_in_same_second_gets_3(tmp_path):
    add_capture("Object: a thing a category is made of", tmp_path, CAPTURE_TIME)
    add_capture("Morphism: an arrow from one object to another", tmp_path, CAPTURE_TIME)

    path = add_capture("Identity: the morphism id_X on X", tmp_path, CAPTURE_TIME)

    assert path == tmp_path / "2026-12-07-154210-3.md"
    assert sorted(p.name for p in tmp_path.iterdir()) == [
        "2026-12-07-154210-2.md",
        "2026-12-07-154210-3.md",
        "2026-12-07-154210.md",
    ]


@pytest.mark.parametrize(
    "text",
    ["", " ", "   ", "\t", "\n", "\r\n", " \t\n "],
    ids=["empty", "one-space", "spaces", "tab", "newline", "crlf", "mixed"],
)
def test_cap_4_empty_text_is_refused(tmp_path, text):
    with pytest.raises(CaptureError) as error:
        add_capture(text, tmp_path, CAPTURE_TIME)

    assert str(error.value) == "the text is empty, nothing was captured"
    assert list(tmp_path.iterdir()) == []


def test_cap_4_text_with_spaces_around_it_is_not_empty(tmp_path):
    path = add_capture("  η  ", tmp_path, CAPTURE_TIME)

    assert path.read_text(encoding="utf-8").endswith("\n\n  η  \n")


def test_cap_5_missing_folder_is_refused_and_not_created(tmp_path):
    folder = tmp_path / "no-such-folder"

    with pytest.raises(CaptureError) as error:
        add_capture(
            "Morphism: an arrow from one object to another", folder, CAPTURE_TIME
        )

    assert str(error.value) == f"the capture folder does not exist: {folder}"
    assert not folder.exists()
    assert list(tmp_path.iterdir()) == []


def test_cap_6_write_refused_by_the_system(tmp_path, monkeypatch):
    def refuse(path, *args, **kwargs):
        raise PermissionError(13, "Permission denied", str(path))

    monkeypatch.setattr("mybrain.capture.open", refuse, raising=False)

    with pytest.raises(CaptureError) as error:
        add_capture(
            "Morphism: an arrow from one object to another", tmp_path, CAPTURE_TIME
        )

    assert str(error.value) == (
        f"could not write the capture in {tmp_path}: Permission denied"
    )
    assert list(tmp_path.iterdir()) == []


def test_cap_6_failed_write_leaves_no_file(tmp_path, monkeypatch):
    real_open = open

    class FailingFile:
        def __init__(self, file):
            self.file = file

        def __enter__(self):
            return self

        def __exit__(self, *exc_info):
            self.file.close()

        def write(self, content):
            self.file.write(content[:5])
            raise PermissionError(13, "Permission denied", self.file.name)

    def open_then_fail(*args, **kwargs):
        return FailingFile(real_open(*args, **kwargs))

    monkeypatch.setattr("mybrain.capture.open", open_then_fail, raising=False)

    with pytest.raises(CaptureError) as error:
        add_capture(
            "Morphism: an arrow from one object to another", tmp_path, CAPTURE_TIME
        )

    assert str(error.value).endswith(": Permission denied")
    assert list(tmp_path.iterdir()) == []
