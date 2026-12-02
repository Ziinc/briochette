import json

import pytest

from briochette.core import Qt
from todo.app import Todo


@pytest.fixture
def window(qtbot, tmp_path):
    qtbot.host.paths["data"] = str(tmp_path / "data")
    window = Todo()
    qtbot.addWidget(window)
    return window


def add(qtbot, window, text):
    qtbot.keyClicks(window.input, text)
    qtbot.keyClick(window.input, Qt.Key.Key_Return)


def texts(rows):
    return [row.done.text() for row in rows]


def test_add_check_and_delete(qtbot, window):
    add(qtbot, window, "Buy milk")
    add(qtbot, window, "Feed cat")
    assert window.input.text() == ""
    assert window.left.text() == "2 of 2 left"

    qtbot.mouseClick(window.rows[0].done, Qt.MouseButton.LeftButton)
    assert window.left.text() == "1 of 2 left"

    qtbot.mouseClick(window.rows[0].delete, Qt.MouseButton.LeftButton)
    assert texts(window.rows) == ["Feed cat"]
    assert window.left.text() == "1 of 1 left"


def test_blank_todo_is_not_added(qtbot, window):
    qtbot.mouseClick(window.add, Qt.MouseButton.LeftButton)
    assert window.rows == []


def test_todos_survive_a_restart(qtbot, window):
    add(qtbot, window, "Buy milk")
    add(qtbot, window, "Feed cat")
    qtbot.mouseClick(window.rows[1].done, Qt.MouseButton.LeftButton)

    again = Todo()
    qtbot.addWidget(again)
    assert texts(again.rows) == ["Buy milk", "Feed cat"]
    assert [row.done.isChecked() for row in again.rows] == [False, True]


def test_filter_shows_active_or_done(qtbot, window):
    add(qtbot, window, "Buy milk")
    add(qtbot, window, "Feed cat")
    qtbot.mouseClick(window.rows[1].done, Qt.MouseButton.LeftButton)

    window.filter.setCurrentText("Active")
    assert texts(window.shown()) == ["Buy milk"]
    window.filter.setCurrentText("Done")
    assert texts(window.shown()) == ["Feed cat"]
    window.filter.setCurrentText("All")
    assert texts(window.shown()) == ["Buy milk", "Feed cat"]


def test_clear_completed_asks_first(qtbot, window):
    add(qtbot, window, "Buy milk")
    add(qtbot, window, "Feed cat")
    qtbot.mouseClick(window.rows[1].done, Qt.MouseButton.LeftButton)

    qtbot.host.answer("dialog.confirm", False)
    window.clear_action.trigger()
    assert texts(window.rows) == ["Buy milk", "Feed cat"]

    qtbot.host.answer("dialog.confirm", True)
    window.clear_action.trigger()
    assert texts(window.rows) == ["Buy milk"]
    assert window.statusBar().currentMessage() == "Cleared 1 done"


def test_export_and_import_json(qtbot, window, tmp_path):
    add(qtbot, window, "Buy milk")
    path = tmp_path / "todos.json"
    qtbot.host.answer("dialog.save", str(path))
    window.export_action.trigger()
    assert json.loads(path.read_text()) == [{"text": "Buy milk", "done": False}]

    path.write_text(json.dumps([{"text": "Water plants", "done": True}]))
    qtbot.host.answer("dialog.open", str(path))
    window.import_action.trigger()
    assert texts(window.rows) == ["Water plants"]
    assert window.left.text() == "0 of 1 left"


def test_menu_shortcuts(window):
    keys = {a.text(): a.shortcut().toString() for a in (window.import_action, window.export_action, window.clear_action)}
    assert keys == {"&Open…": "Ctrl+O", "&Save As…": "Ctrl+Shift+S", "Clear &Completed": "Ctrl+Shift+Backspace"}
