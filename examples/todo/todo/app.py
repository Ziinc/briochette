import json
from pathlib import Path

from briochette.core import QStandardPaths
from briochette.gui import QAction, QKeySequence
from briochette.widgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

FILTERS = {"All": lambda done: True, "Active": lambda done: not done, "Done": lambda done: done}


class Row(QWidget):
    def __init__(self, text, done=False):
        super().__init__()
        self.done = QCheckBox(text)
        self.done.setChecked(done)
        self.delete = QPushButton("Delete")
        self.delete.setAccessibleName(f"Delete {text}")
        layout = QHBoxLayout(self)
        layout.setSpacing(8)
        layout.addWidget(self.done, 1)
        layout.addWidget(self.delete)

    def item(self):
        return {"text": self.done.text(), "done": self.done.isChecked()}


class Todo(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Todo")
        self.rows = []

        self.input = QLineEdit()
        self.input.setPlaceholderText("What needs doing?")
        self.input.setAccessibleName("New todo")
        self.input.returnPressed.connect(self.add_todo)
        self.add = QPushButton("Add")
        self.add.clicked.connect(self.add_todo)
        self.filter = QComboBox()
        self.filter.setAccessibleName("Show")
        self.filter.addItems(list(FILTERS))
        self.filter.currentIndexChanged.connect(self.apply_filter)
        self.left = QLabel()

        entry = QHBoxLayout()
        entry.setSpacing(8)
        entry.addWidget(self.input, 1)
        entry.addWidget(self.add)
        entry.addWidget(self.filter)
        self.list = QVBoxLayout()
        self.list.setSpacing(4)

        body = QWidget()
        layout = QVBoxLayout(body)
        layout.setSpacing(12)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.addLayout(entry)
        layout.addLayout(self.list)
        layout.addStretch()
        layout.addWidget(self.left)
        self.setCentralWidget(body)

        self.import_action = self.action("&Open…", "Ctrl+O", self.import_json)
        self.export_action = self.action("&Save As…", "Ctrl+Shift+S", self.export_json)
        self.clear_action = self.action("Clear &Completed", "Ctrl+Shift+Backspace", self.clear_completed)
        file = self.menuBar().addMenu("&File")
        file.addAction(self.import_action)
        file.addAction(self.export_action)
        self.menuBar().addMenu("&Edit").addAction(self.clear_action)

        self.load(self.read(self.store()))

    def action(self, text, keys, slot):
        action = QAction(text, self)
        action.setShortcut(QKeySequence(keys))
        action.triggered.connect(slot)
        return action

    # The list itself.

    def add_todo(self):
        text = self.input.text().strip()
        if text:
            self.append(text)
            self.input.clear()
            self.changed()

    def append(self, text, done=False):
        row = Row(text, done)
        row.done.toggled.connect(self.changed)
        row.delete.clicked.connect(lambda: self.remove(row))
        self.rows.append(row)
        self.list.addWidget(row)

    def remove(self, row):
        self.rows.remove(row)
        row.deleteLater()
        self.changed()

    def changed(self):
        left = sum(not row.done.isChecked() for row in self.rows)
        self.left.setText(f"{left} of {len(self.rows)} left")
        self.apply_filter()
        self.save()

    def shown(self):
        keep = FILTERS[self.filter.currentText()]
        return [row for row in self.rows if keep(row.done.isChecked())]

    def apply_filter(self, *_):
        shown = self.shown()
        for row in self.rows:
            row.setVisible(row in shown)

    def load(self, items):
        for row in list(self.rows):
            self.rows.remove(row)
            row.deleteLater()
        for item in items:
            self.append(item["text"], item.get("done", False))
        self.changed()

    # Menu commands.

    def clear_completed(self):
        done = [row for row in self.rows if row.done.isChecked()]
        if not done:
            return
        answer = QMessageBox.question(self, "Clear completed", f"Remove {len(done)} done?")
        if answer != QMessageBox.StandardButton.Yes:
            return
        for row in done:
            self.rows.remove(row)
            row.deleteLater()
        self.changed()
        self.statusBar().showMessage(f"Cleared {len(done)} done")

    def import_json(self):
        path, _ = QFileDialog.getOpenFileName(self, "Open todos", "", "JSON (*.json)")
        if path:
            self.load(self.read(Path(path)))
            self.statusBar().showMessage(f"Opened {Path(path).name}")

    def export_json(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save todos", "todos.json", "JSON (*.json)")
        if path:
            self.write(Path(path))
            self.statusBar().showMessage(f"Saved {Path(path).name}")

    # Storage: the list is kept in the app's data folder between runs.

    def store(self):
        folder = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppDataLocation)
        return Path(folder) / "todos.json" if folder else None

    def save(self):
        if (path := self.store()) is not None:
            self.write(path)

    def read(self, path):
        try:
            return json.loads(path.read_text()) if path else []
        except (OSError, ValueError):
            return []

    def write(self, path):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps([row.item() for row in self.rows], indent=2))


def main():
    app = QApplication([])
    window = Todo()
    window.show()
    app.exec()
