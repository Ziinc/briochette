"""All nine programs from one window, for running them in the real host."""

import importlib

from PyQt6.QtWidgets import QApplication, QPushButton, QVBoxLayout, QWidget

from conformance import PROGRAMS

WINDOWS = {
    "counter": "Counter",
    "temperature": "TemperatureConverter",
    "flight_booker": "FlightBooker",
    "timer": "Timer",
    "crud": "Crud",
    "todo": "Todo",
    "worker": "Worker",
    "text_tool": "TextTool",
    "login": "Login",
}


class Launcher(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Conformance")
        self.open_windows = []
        column = QVBoxLayout(self)
        for name in PROGRAMS:
            button = QPushButton(name.replace("_", " ").title())
            button.clicked.connect(lambda _=False, name=name: self.launch(name))
            column.addWidget(button)

    def launch(self, name):
        module = importlib.import_module(f"conformance.{name}")
        window = getattr(module, WINDOWS[name])()
        self.open_windows.append(window)
        window.show()


def main():
    app = QApplication([])
    window = Launcher()
    window.show()
    app.exec()
