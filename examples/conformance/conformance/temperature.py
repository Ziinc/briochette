from PyQt6.QtWidgets import QApplication, QHBoxLayout, QLabel, QLineEdit, QWidget


def parse(text):
    try:
        return float(text)
    except ValueError:
        return None


def show(value):
    return f"{value:.1f}".rstrip("0").rstrip(".") if value != int(value) else str(int(value))


class TemperatureConverter(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("TempConv")
        self.celsius = QLineEdit()
        self.fahrenheit = QLineEdit()
        self.celsius.textEdited.connect(self.from_celsius)
        self.fahrenheit.textEdited.connect(self.from_fahrenheit)
        row = QHBoxLayout(self)
        row.addWidget(self.celsius)
        row.addWidget(QLabel("Celsius ="))
        row.addWidget(self.fahrenheit)
        row.addWidget(QLabel("Fahrenheit"))

    def from_celsius(self, text):
        if (c := parse(text)) is not None:
            self.fahrenheit.setText(show(c * 9 / 5 + 32))

    def from_fahrenheit(self, text):
        if (f := parse(text)) is not None:
            self.celsius.setText(show((f - 32) * 5 / 9))


def main():
    app = QApplication([])
    window = TemperatureConverter()
    window.show()
    app.exec()
