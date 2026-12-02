from pathlib import Path

from PyQt6.QtGui import QAction, QKeySequence
from PyQt6.QtWidgets import QApplication, QFileDialog, QMainWindow, QPlainTextEdit


class TextTool(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Text Tool")
        self.path = None
        self.editor = QPlainTextEdit()
        self.setCentralWidget(self.editor)
        self.editor.textChanged.connect(self.count_words)

        file = self.menuBar().addMenu("&File")
        for text, keys, slot in (
            ("&New", "Ctrl+N", self.new),
            ("&Open…", "Ctrl+O", self.open),
            ("&Save", "Ctrl+S", self.save),
        ):
            action = QAction(text, self)
            action.setShortcut(QKeySequence(keys))
            action.triggered.connect(slot)
            file.addAction(action)
        edit = self.menuBar().addMenu("&Edit")
        edit.addAction("Copy all", self.copy_all)
        edit.addAction("Paste at end", self.paste)
        edit.addAction("Upper case", self.upper)
        self.count_words()

    def count_words(self):
        words = len(self.editor.toPlainText().split())
        self.statusBar().showMessage(f"{words} word" + ("" if words == 1 else "s"))

    def new(self):
        self.path = None
        self.editor.clear()

    def open(self):
        path, _ = QFileDialog.getOpenFileName(self, "Open", "", "Text (*.txt);;All files (*)")
        if path:
            self.path = path
            self.editor.setPlainText(Path(path).read_text())

    def save(self):
        if self.path is None:
            self.path, _ = QFileDialog.getSaveFileName(self, "Save", "untitled.txt", "Text (*.txt)")
        if self.path:
            Path(self.path).write_text(self.editor.toPlainText())
            self.statusBar().showMessage(f"Saved {Path(self.path).name}")

    def copy_all(self):
        QApplication.clipboard().setText(self.editor.toPlainText())

    def paste(self):
        self.editor.appendPlainText(QApplication.clipboard().text())

    def upper(self):
        self.editor.setPlainText(self.editor.toPlainText().upper())


def main():
    app = QApplication([])
    window = TextTool()
    window.show()
    app.exec()
