"""PYTEST_SHARD (tests/conftest.py) gives each test file to exactly one CI runner."""

from pathlib import Path

import pytest

from tests.conftest import pytest_ignore_collect


def test_every_test_file_runs_in_exactly_one_shard(
    monkeypatch: pytest.MonkeyPatch, pytestconfig: pytest.Config
) -> None:
    files = sorted((pytestconfig.rootpath / "tests").rglob("*.py"))
    assert files

    monkeypatch.delenv("PYTEST_SHARD", raising=False)
    assert all(pytest_ignore_collect(path, pytestconfig) is None for path in files)

    kept: list[Path] = []
    for index in range(4):
        monkeypatch.setenv("PYTEST_SHARD", f"{index}/4")
        kept += [path for path in files if pytest_ignore_collect(path, pytestconfig) is None]
    assert sorted(kept) == files
