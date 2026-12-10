import tomllib
from pathlib import Path

import mybrain


def test_version_is_set():
    assert mybrain.__version__ == "0.1.0"


def test_cap_9_version_matches_pyproject():
    pyproject = Path(__file__).parent.parent / "pyproject.toml"
    data = tomllib.loads(pyproject.read_text(encoding="utf-8"))

    assert mybrain.__version__ == data["project"]["version"]
