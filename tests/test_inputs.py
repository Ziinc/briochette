"""Combo boxes, sliders, spin boxes, radio buttons, list widgets, password
fields, plain text edits, main windows and dialogs."""

from briochette.core import Qt
from briochette.widgets import (
    QComboBox,
    QDialog,
    QLabel,
    QLineEdit,
    QListWidget,
    QMainWindow,
    QPlainTextEdit,
    QPushButton,
    QRadioButton,
    QSlider,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)


def shown(qtbot, *widgets):
    w = QWidget()
    layout = QVBoxLayout(w)
    for x in widgets:
        layout.addWidget(x)
    qtbot.addWidget(w)
    return w


def click(qtbot, widget, *sub):
    """Clicks the node at `sub` inside `widget`'s node, as the host would."""
    window, node = qtbot._node(widget, list(sub))
    attrs = node["a"]
    assert "phx-click" in attrs, node
    values = {k.removeprefix("phx-value-"): v for k, v in attrs.items() if k.startswith("phx-value-")}
    qtbot._send(window, "click", attrs["phx-click"], values)


def node(qtbot, widget, *sub):
    return qtbot._node(widget, list(sub))[1]


def test_password_echo_masks_the_input(qtbot):
    edit = QLineEdit()
    edit.setEchoMode(QLineEdit.EchoMode.Password)
    shown(qtbot, edit)
    assert node(qtbot, edit, 0)["a"]["type"] == "password"
    assert edit.echoMode() == QLineEdit.EchoMode.Password
    edit.setEchoMode(QLineEdit.EchoMode.Normal)
    qtbot.wait(0)
    assert "type" not in node(qtbot, edit, 0)["a"]


def test_read_only_line_edit_is_disabled_for_typing(qtbot):
    edit = QLineEdit("fixed")
    edit.setReadOnly(True)
    shown(qtbot, edit)
    assert edit.isReadOnly() and "disabled" in node(qtbot, edit, 0)["a"]


def test_combo_box_opens_and_picks(qtbot):
    combo = QComboBox()
    combo.addItems(["one-way flight", "return flight"])
    shown(qtbot, combo)
    indexes, texts = [], []
    combo.currentIndexChanged.connect(indexes.append)
    combo.currentTextChanged.connect(texts.append)
    assert combo.currentIndex() == 0 and combo.currentText() == "one-way flight"
    assert node(qtbot, combo, 0)["c"][0] == "one-way flight"
    assert len(node(qtbot, combo)["c"]) == 1  # closed
    click(qtbot, combo, 0)
    popup = node(qtbot, combo, 1)
    assert [item["c"][0] for item in popup["c"]] == ["one-way flight", "return flight"]
    click(qtbot, combo, 1, 1)
    assert combo.currentIndex() == 1 and indexes == [1] and texts == ["return flight"]
    assert len(node(qtbot, combo)["c"]) == 1  # closed again
    combo.setCurrentText("one-way flight")
    assert combo.currentIndex() == 0 and combo.count() == 2
    assert combo.findText("return flight") == 1 and combo.itemText(1) == "return flight"
    combo.clear()
    assert combo.currentIndex() == -1 and combo.currentText() == ""


def test_slider_steps_and_drags(qtbot, qapp):
    slider = QSlider(Qt.Orientation.Horizontal)
    slider.setRange(0, 100)
    slider.setPageStep(10)
    shown(qtbot, slider)
    values = []
    slider.valueChanged.connect(values.append)
    click(qtbot, slider, 1)  # the track after the handle: a page up
    assert slider.value() == 10
    click(qtbot, slider, 0)  # before the handle: a page down
    assert slider.value() == 0
    # Dragging the handle half the track's width.
    window, handle = qtbot._node(slider, [1, 0])
    qapp._dispatch({"type": "drag", "window": window, "event": handle["a"]["phx-drag"],
                    "values": {}, "dx": slider._length / 2, "dy": 0})
    assert slider.value() == 50
    assert values == [10, 0, 50]
    slider.setValue(500)
    assert slider.value() == 100
    assert node(qtbot, slider)["a"]["aria-valuenow"] == "100"


def test_spin_box_buttons_and_typing(qtbot):
    spin = QSpinBox()
    spin.setRange(0, 5)
    shown(qtbot, spin)
    values = []
    spin.valueChanged.connect(values.append)
    click(qtbot, spin, 2)  # up
    click(qtbot, spin, 2)
    click(qtbot, spin, 1)  # down
    assert spin.value() == 1 and values == [1, 2, 1]
    window, field = qtbot._node(spin, [0, 0])
    qtbot._send(window, "change", field["a"]["phx-change"], {"value": "4"})
    assert spin.value() == 4
    qtbot._send(window, "change", field["a"]["phx-change"], {"value": "nine"})
    assert spin.value() == 4
    spin.setValue(99)
    assert spin.value() == 5


def test_radio_buttons_in_one_parent_are_exclusive(qtbot):
    a, b = QRadioButton("Celsius"), QRadioButton("Fahrenheit")
    shown(qtbot, a, b)
    a.setChecked(True)
    assert a.isChecked() and not b.isChecked()
    qtbot.mouseClick(b)
    assert b.isChecked() and not a.isChecked()
    qtbot.mouseClick(b)
    assert b.isChecked(), "clicking a checked radio leaves it checked"
    assert node(qtbot, a, 0)["a"]["role"] == "radio"


def test_list_widget_items_and_selection(qtbot):
    lst = QListWidget()
    lst.addItems(["Emil, Hans", "Mustermann, Max", "Tisch, Roman"])
    shown(qtbot, lst)
    rows = []
    lst.currentRowChanged.connect(rows.append)
    lst.setCurrentRow(1)
    assert lst.currentRow() == 1 and lst.currentItem().text() == "Mustermann, Max"
    lst.item(1).setText("Mustermann, Maria")
    assert lst.item(1).text() == "Mustermann, Maria"
    taken = lst.takeItem(0)
    assert taken.text() == "Emil, Hans" and lst.count() == 2
    lst.clear()
    assert lst.count() == 0 and lst.currentRow() == -1
    assert rows[0] == 1


def test_plain_text_edit_is_a_textarea(qtbot):
    edit = QPlainTextEdit("hello")
    shown(qtbot, edit)
    changed = []
    edit.textChanged.connect(lambda: changed.append(edit.toPlainText()))
    area = node(qtbot, edit, 0)
    assert area["t"] == "textarea" and area["a"]["value"] == "hello"
    qtbot.keyClicks(edit, " world")
    assert edit.toPlainText() == "hello world" and changed == ["hello world"]
    edit.setPlainText("x")
    edit.appendPlainText("y")
    assert edit.toPlainText() == "x\ny"


def test_main_window_has_central_widget_menu_and_status(qtbot):
    win = QMainWindow()
    win.setCentralWidget(QLabel("body"))
    win.menuBar().addMenu("&File").addAction("Quit")
    win.statusBar().showMessage("Ready")
    qtbot.addWidget(win)
    qtbot.wait(0)
    tree = qtbot.host.tree(win.winId())
    texts = [c["c"][0] for c in tree["c"] if c["t"] == "text" and c["c"]]
    assert "body" in texts and "Ready" in texts
    assert qtbot.host.menus[0]["title"] == "File"
    assert win.statusBar().currentMessage() == "Ready"


def test_dialog_accepts_and_rejects(qtbot):
    dialog = QDialog()
    ok = QPushButton("OK")
    ok.clicked.connect(dialog.accept)
    QVBoxLayout(dialog).addWidget(ok)
    results = []
    dialog.finished.connect(results.append)
    dialog.accepted.connect(lambda: results.append("accepted"))
    dialog.open()
    assert dialog.isVisible()
    qtbot.mouseClick(ok)
    assert results == ["accepted", QDialog.DialogCode.Accepted] and not dialog.isVisible()
    assert dialog.result() == QDialog.DialogCode.Accepted
    dialog.open()
    dialog.reject()
    assert dialog.result() == QDialog.DialogCode.Rejected


def test_setting_text_after_typing_bumps_the_rev_so_the_host_retakes_it(qtbot):
    # The host keeps typed text until the app renders a different value or
    # a new data-rev; clearing after typing renders "" again, so only the rev
    # tells the host to drop what was typed.
    for edit, sub, clear in [(QLineEdit(), 0, QLineEdit.clear), (QPlainTextEdit(), 0, QPlainTextEdit.clear)]:
        shown(qtbot, edit)
        qtbot.keyClicks(edit, "milk")
        before = node(qtbot, edit, sub)["a"].get("data-rev")
        clear(edit)
        qtbot.wait(0)
        after = node(qtbot, edit, sub)["a"]
        assert after["value"] == "" and after.get("data-rev") not in (None, before), type(edit)
