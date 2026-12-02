import pytest


@pytest.fixture(autouse=True)
def fresh_data(tmp_path, monkeypatch):
    """Each run starts with an empty list: the app keeps its todos in its
    data folder, which on Linux is under XDG_DATA_HOME."""
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "xdg"))
