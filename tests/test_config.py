from pathlib import Path

import pytest

from mmm.config import resolve_data_dir


def test_missing_env(monkeypatch):
    monkeypatch.delenv("MMM_DATA_DIR", raising=False)
    with pytest.raises(RuntimeError, match="MMM_DATA_DIR"):
        resolve_data_dir()


@pytest.mark.parametrize("value", ["", "   "])
def test_blank_or_whitespace_env(monkeypatch, value):
    monkeypatch.setenv("MMM_DATA_DIR", value)
    with pytest.raises(RuntimeError, match="MMM_DATA_DIR"):
        resolve_data_dir()


def test_nonexistent_child_path_not_created(monkeypatch, tmp_path):
    target = tmp_path / "missing_child"
    monkeypatch.setenv("MMM_DATA_DIR", str(target))

    resolved = resolve_data_dir()

    assert resolved == target
    assert isinstance(resolved, Path)
    assert not target.exists()
