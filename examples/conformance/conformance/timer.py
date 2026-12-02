from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import QApplication, QLabel, QProgressBar, QPushButton, QSlider, QVBoxLayout, QWidget

TICK_MS = 100


class Timer(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Timer")
        self.elapsed_ms = 0
        self.gauge = QProgressBar()
        self.label = QLabel("0.0s")
        self.duration = QSlider(Qt.Orientation.Horizontal)
        self.duration.setRange(1, 30)
        self.duration.setValue(10)
        self.reset_button = QPushButton("Reset")
        column = QVBoxLayout(self)
        for widget in (self.gauge, self.label, self.duration, self.reset_button):
            column.addWidget(widget)
        self.duration.valueChanged.connect(self.redraw)
        self.reset_button.clicked.connect(self.reset)
        self.clock = QTimer(self)
        self.clock.timeout.connect(self.tick)
        self.clock.start(TICK_MS)
        self.redraw()

    def limit_ms(self):
        return self.duration.value() * 1000

    def tick(self):
        if self.elapsed_ms < self.limit_ms():
            self.elapsed_ms = min(self.elapsed_ms + TICK_MS, self.limit_ms())
            self.redraw()

    def reset(self):
        self.elapsed_ms = 0
        self.redraw()

    def redraw(self, *_):
        self.elapsed_ms = min(self.elapsed_ms, self.limit_ms())
        self.gauge.setRange(0, self.limit_ms())
        self.gauge.setValue(self.elapsed_ms)
        self.label.setText(f"{self.elapsed_ms / 1000:.1f}s")


def main():
    app = QApplication([])
    window = Timer()
    window.show()
    app.exec()
