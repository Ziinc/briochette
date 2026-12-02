"""Each conformance program, driven as a user would, headless."""

import datetime

from briochette.core import Qt


def test_counter(qtbot):
    from conformance.counter import Counter

    w = Counter()
    qtbot.addWidget(w)
    for _ in range(3):
        qtbot.mouseClick(w.button, Qt.MouseButton.LeftButton)
    assert w.field.text() == "3" and w.field.isReadOnly()


def test_temperature_converts_both_ways(qtbot):
    from conformance.temperature import TemperatureConverter

    w = TemperatureConverter()
    qtbot.addWidget(w)
    qtbot.keyClicks(w.celsius, "100")
    assert w.fahrenheit.text() == "212"
    w.fahrenheit.setText("")
    qtbot.keyClicks(w.fahrenheit, "32")
    assert w.celsius.text() == "0"
    qtbot.keyClicks(w.fahrenheit, "x")  # not a number: the other side stays
    assert w.celsius.text() == "0"


def test_flight_booker_validates_and_books(qtbot):
    from conformance.flight_booker import RETURN, FlightBooker

    w = FlightBooker(today=datetime.date(2026, 3, 1))
    qtbot.addWidget(w)
    assert w.book.isEnabled() and not w.back.isEnabled()
    w.start.setText("31.02.2026")
    assert not w.book.isEnabled()
    w.start.setText("01.03.2026")
    w.kind.setCurrentText(RETURN)
    assert w.back.isEnabled() and w.book.isEnabled()
    w.back.setText("28.02.2026")
    assert not w.book.isEnabled(), "return before departure"
    w.back.setText("05.03.2026")
    qtbot.mouseClick(w.book, Qt.MouseButton.LeftButton)
    booked = [c["args"] for c in qtbot.host.calls if c["call"] == "dialog.message"][-1]
    assert booked["message"] == "You have booked a return flight from 01.03.2026 to 05.03.2026."


def test_timer_fills_and_resets(qtbot):
    from conformance.timer import Timer

    w = Timer()
    qtbot.addWidget(w)
    w.duration.setValue(1)
    qtbot.waitUntil(lambda: w.elapsed_ms >= 1000, timeout=3000)
    assert w.gauge.value() == w.gauge.maximum() == 1000 and w.label.text() == "1.0s"
    qtbot.mouseClick(w.reset_button, Qt.MouseButton.LeftButton)
    assert w.label.text().startswith("0.")
    w.clock.stop()


def test_crud_filters_creates_updates_deletes(qtbot):
    from conformance.crud import Crud

    w = Crud([("Hans", "Emil"), ("Max", "Mustermann"), ("Roman", "Tisch")])
    qtbot.addWidget(w)
    assert w.list.count() == 3 and not w.delete.isEnabled()
    qtbot.keyClicks(w.prefix, "M")
    assert [w.list.item(i).text() for i in range(w.list.count())] == ["Mustermann, Max"]
    w.prefix.setText("")
    w.list.setCurrentRow(2)
    assert (w.name.text(), w.surname.text()) == ("Roman", "Tisch")
    w.name.setText("Romy")
    qtbot.mouseClick(w.update_button, Qt.MouseButton.LeftButton)
    assert w.people[2] == ("Romy", "Tisch")
    w.list.setCurrentRow(0)
    qtbot.mouseClick(w.delete, Qt.MouseButton.LeftButton)
    assert [p[1] for p in w.people] == ["Mustermann", "Tisch"]
    w.name.setText("Ada")
    w.surname.setText("Lovelace")
    qtbot.mouseClick(w.create, Qt.MouseButton.LeftButton)
    assert w.list.count() == 3


def test_todo_adds_checks_removes(qtbot):
    from conformance.todo import Todo

    w = Todo()
    qtbot.addWidget(w)
    for title in ("milk", "bread"):
        qtbot.keyClicks(w.entry, title)
        qtbot.keyClick(w.entry, Qt.Key.Key_Return)
    assert w.left.text() == "2 left" and w.entry.text() == ""
    qtbot.mouseClick(w.tasks[0].done, Qt.MouseButton.LeftButton)
    assert w.left.text() == "1 left"
    qtbot.mouseClick(w.tasks[1].remove, Qt.MouseButton.LeftButton)
    assert len(w.tasks) == 1 and w.left.text() == "0 left"


def test_worker_reports_progress_from_its_thread(qtbot):
    from conformance.worker import Worker

    w = Worker(steps=10, delay=0.001)
    qtbot.addWidget(w)
    qtbot.mouseClick(w.start_button, Qt.MouseButton.LeftButton)
    assert not w.start_button.isEnabled()
    qtbot.waitUntil(lambda: w.status.text() == "Done", timeout=3000)
    assert w.bar.value() == 100 and w.start_button.isEnabled()


def test_text_tool_counts_saves_and_uses_the_clipboard(qtbot, tmp_path):
    from conformance.text_tool import TextTool

    w = TextTool()
    qtbot.addWidget(w)
    qtbot.keyClicks(w.editor, "one two three")
    assert w.statusBar().currentMessage() == "3 words"
    target = tmp_path / "out.txt"
    qtbot.host.answer("dialog.save", str(target))
    w.save()
    assert target.read_text() == "one two three" and w.statusBar().currentMessage() == "Saved out.txt"
    w.copy_all()
    w.paste()
    assert w.editor.toPlainText() == "one two three\none two three"
    assert [m["title"] for m in qtbot.host.menus] == ["File", "Edit"]
    w.upper()
    assert w.editor.toPlainText().startswith("ONE")
    qtbot.host.answer("dialog.open", str(target))
    w.open()
    assert w.editor.toPlainText() == "one two three"


def test_login_masks_the_password_and_accepts_the_right_one(qtbot):
    from conformance.login import Login

    w = Login({"ana": "secret"})
    results = []
    w.finished.connect(results.append)
    w.open()
    qtbot._widgets.append(w)
    window, field = qtbot._node(w.password, [0])
    assert field["a"]["type"] == "password"
    assert not w.sign_in.isEnabled()
    qtbot.keyClicks(w.user, "ana")
    qtbot.keyClicks(w.password, "nope")
    qtbot.mouseClick(w.sign_in, Qt.MouseButton.LeftButton)
    assert w.error.text() == "Wrong user or password" and w.password.text() == "" and results == []
    qtbot.keyClicks(w.password, "secret")
    qtbot.keyClick(w.password, Qt.Key.Key_Return)
    assert results == [1] and not w.isVisible()


def test_the_launcher_opens_every_program(qtbot):
    from conformance import PROGRAMS
    from conformance.launcher import Launcher

    w = Launcher()
    qtbot.addWidget(w)
    for i, name in enumerate(PROGRAMS):
        w.launch(name)
    assert len(w.open_windows) == 9
    for window in w.open_windows:
        if hasattr(window, "clock"):
            window.clock.stop()
        window.close()
