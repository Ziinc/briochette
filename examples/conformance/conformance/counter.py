from PyQt6.QtWidgets import QApplication, QHBoxLayout, QLineEdit, QPushButton, QWidget


class Counter(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Counter")
        self.count = 0
        self.field = QLineEdit("0")
        self.field.setReadOnly(True)
        self.button = QPushButton("Count")
        self.button.clicked.connect(self.increment)
        row = QHBoxLayout(self)
        row.addWidget(self.field)
        row.addWidget(self.button)

    def increment(self):
        self.count += 1
        self.field.setText(str(self.count))


def main():
    app = QApplication([])
    window = Counter()
    window.show()
    app.exec()
