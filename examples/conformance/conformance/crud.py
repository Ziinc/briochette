from PyQt6.QtWidgets import (
    QApplication,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class Crud(QWidget):
    def __init__(self, people=()):
        super().__init__()
        self.setWindowTitle("CRUD")
        self.people = list(people)  # (name, surname)
        self.shown = []  # indexes into people, as listed
        self.prefix = QLineEdit()
        self.list = QListWidget()
        self.name = QLineEdit()
        self.surname = QLineEdit()
        self.create = QPushButton("Create")
        self.update_button = QPushButton("Update")
        self.delete = QPushButton("Delete")

        form = QGridLayout()
        form.addWidget(QLabel("Name:"), 0, 0)
        form.addWidget(self.name, 0, 1)
        form.addWidget(QLabel("Surname:"), 1, 0)
        form.addWidget(self.surname, 1, 1)
        buttons = QHBoxLayout()
        for button in (self.create, self.update_button, self.delete):
            buttons.addWidget(button)
        column = QVBoxLayout(self)
        filter_row = QHBoxLayout()
        filter_row.addWidget(QLabel("Filter prefix:"))
        filter_row.addWidget(self.prefix)
        column.addLayout(filter_row)
        column.addWidget(self.list)
        column.addLayout(form)
        column.addLayout(buttons)

        self.prefix.textChanged.connect(self.refill)
        self.list.currentRowChanged.connect(self.selected)
        self.create.clicked.connect(self.on_create)
        self.update_button.clicked.connect(self.on_update)
        self.delete.clicked.connect(self.on_delete)
        self.refill()

    def refill(self, *_):
        prefix = self.prefix.text().lower()
        self.shown = [i for i, (_, surname) in enumerate(self.people) if surname.lower().startswith(prefix)]
        self.list.clear()
        self.list.addItems([f"{self.people[i][1]}, {self.people[i][0]}" for i in self.shown])
        self.selected(-1)

    def selected(self, row):
        chosen = 0 <= row < len(self.shown)
        self.update_button.setEnabled(chosen)
        self.delete.setEnabled(chosen)
        if chosen:
            name, surname = self.people[self.shown[row]]
            self.name.setText(name)
            self.surname.setText(surname)

    def on_create(self):
        self.people.append((self.name.text(), self.surname.text()))
        self.refill()

    def on_update(self):
        row = self.list.currentRow()
        if 0 <= row < len(self.shown):
            self.people[self.shown[row]] = (self.name.text(), self.surname.text())
            self.refill()

    def on_delete(self):
        row = self.list.currentRow()
        if 0 <= row < len(self.shown):
            del self.people[self.shown[row]]
            self.refill()


def main():
    app = QApplication([])
    window = Crud([("Hans", "Emil"), ("Max", "Mustermann"), ("Roman", "Tisch")])
    window.show()
    app.exec()
