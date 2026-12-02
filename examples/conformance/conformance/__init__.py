"""Nine PyQt6 programs, written against PyQt6's API and run on briochette
through its import hook (``briochette.compat``). Each module is an ordinary
PyQt6 program; the tests run them headless with qtbot.

1. counter            7GUIs: a count and a button
2. temperature        7GUIs: Celsius and Fahrenheit, both ways
3. flight_booker      7GUIs: a combo box, date validation, enabled states
4. timer              7GUIs: a progress bar, a slider, QTimer
5. crud               7GUIs: a filtered list with create, update, delete
6. todo               a list of tasks with check boxes
7. worker             a QThread reporting progress through signals
8. text_tool          a main window with menus, clipboard and file dialogs
9. login              a dialog with a password field
"""

PROGRAMS = [
    "counter",
    "temperature",
    "flight_booker",
    "timer",
    "crud",
    "todo",
    "worker",
    "text_tool",
    "login",
]


def main():
    """The host's entry point: installs the import hook, then runs the
    launcher, whose modules import PyQt6."""
    from briochette import compat

    compat.install()
    import importlib
    import os

    # One program alone, for screenshots and end-to-end tests.
    name = os.environ.get("CONFORMANCE_PROGRAM", "launcher")
    importlib.import_module(f"conformance.{name}").main()
