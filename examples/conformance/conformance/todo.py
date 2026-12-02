from PyQt6.QtWidgets import QApplication, QCheckBox, QHBoxLayout, QLabel, QLineEdit, QPushButton, QVBoxLayout, QWidget


class Task(QWidget):
    def __init__(self, title, on_remove):
        super().__init__()
        self.done = QCheckBox(title)
        self.remove = QPushButton("Remove")
        self.remove.clicked.connect(lambda: on_remove(self))
        row = QHBoxLayout(self)
        row.addWidget(self.done, 1)
        row.addWidget(self.remove)


class Todo(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Todo")
        self.tasks = []
        self.entry = QLineEdit()
        self.entry.setPlaceholderText("What needs doing?")
        self.add_button = QPushButton("Add")
        self.left = QLabel("0 left")
        top = QHBoxLayout()
        top.addWidget(self.entry, 1)
        top.addWidget(self.add_button)
        self.column = QVBoxLayout(self)
        self.column.addLayout(top)
        self.column.addWidget(self.left)
        self.entry.returnPressed.connect(self.add)
        self.add_button.clicked.connect(self.add)

    def add(self):
        title = self.entry.text().strip()
        if not title:
            return
        task = Task(title, self.remove)
        task.done.toggled.connect(self.count)
        self.tasks.append(task)
        self.column.insertWidget(self.column.count() - 1, task)
        self.entry.clear()
        self.count()

    def remove(self, task):
        self.tasks.remove(task)
        self.column.removeWidget(task)
        task.deleteLater()
        self.count()

    def count(self, *_):
        self.left.setText(f"{sum(not t.done.isChecked() for t in self.tasks)} left")


def main():
    app = QApplication([])
    window = Todo()
    window.show()
    app.exec()
