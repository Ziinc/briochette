import sys

import pytest

from briochette import compat


@pytest.fixture(autouse=True)
def pyqt6():
    """The programs import PyQt6: the hook is on for each test, and off after
    with their modules forgotten, so other tests see no PyQt6."""
    compat.install()
    yield
    compat.uninstall()
    for name in [n for n in sys.modules if n.split(".")[0] in compat.PACKAGES or n.startswith("conformance.")]:
        del sys.modules[name]
