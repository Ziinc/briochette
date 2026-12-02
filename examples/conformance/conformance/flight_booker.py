import datetime

from PyQt6.QtWidgets import QApplication, QComboBox, QLineEdit, QMessageBox, QPushButton, QVBoxLayout, QWidget

ONE_WAY, RETURN = "one-way flight", "return flight"


def parse(text):
    try:
        return datetime.datetime.strptime(text, "%d.%m.%Y").date()
    except ValueError:
        return None


class FlightBooker(QWidget):
    def __init__(self, today=None):
        super().__init__()
        self.setWindowTitle("Book Flight")
        start = (today or datetime.date.today()).strftime("%d.%m.%Y")
        self.kind = QComboBox()
        self.kind.addItems([ONE_WAY, RETURN])
        self.start = QLineEdit(start)
        self.back = QLineEdit(start)
        self.book = QPushButton("Book")
        column = QVBoxLayout(self)
        for widget in (self.kind, self.start, self.back, self.book):
            column.addWidget(widget)
        self.kind.currentIndexChanged.connect(self.update)
        self.start.textChanged.connect(self.update)
        self.back.textChanged.connect(self.update)
        self.book.clicked.connect(self.confirm)
        self.update()

    def update(self, *_):
        returning = self.kind.currentText() == RETURN
        self.back.setEnabled(returning)
        start, back = parse(self.start.text()), parse(self.back.text())
        valid = start is not None and (not returning or (back is not None and back >= start))
        self.book.setEnabled(valid)

    def message(self):
        if self.kind.currentText() == ONE_WAY:
            return f"You have booked a one-way flight on {self.start.text()}."
        return f"You have booked a return flight from {self.start.text()} to {self.back.text()}."

    def confirm(self):
        QMessageBox.information(self, "Booked", self.message())


def main():
    app = QApplication([])
    window = FlightBooker()
    window.show()
    app.exec()
