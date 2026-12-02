import time

from PyQt6.QtCore import QThread, pyqtSignal
from PyQt6.QtWidgets import QApplication, QLabel, QProgressBar, QPushButton, QVBoxLayout, QWidget


class Job(QThread):
    progress = pyqtSignal(int)
    done = pyqtSignal(str)

    def __init__(self, steps=20, delay=0.01):
        super().__init__()
        self.steps, self.delay = steps, delay
        self.cancelled = False

    def run(self):
        for step in range(1, self.steps + 1):
            if self.cancelled:
                self.done.emit("Cancelled")
                return
            time.sleep(self.delay)
            self.progress.emit(step * 100 // self.steps)
        self.done.emit("Done")


class Worker(QWidget):
    def __init__(self, steps=20, delay=0.01):
        super().__init__()
        self.setWindowTitle("Worker")
        self.steps, self.delay = steps, delay
        self.bar = QProgressBar()
        self.status = QLabel("Idle")
        self.start_button = QPushButton("Start")
        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.setEnabled(False)
        column = QVBoxLayout(self)
        for widget in (self.bar, self.status, self.start_button, self.cancel_button):
            column.addWidget(widget)
        self.start_button.clicked.connect(self.start)
        self.cancel_button.clicked.connect(self.cancel)
        self.job = None

    def start(self):
        self.job = Job(self.steps, self.delay)
        self.job.progress.connect(self.bar.setValue)
        self.job.done.connect(self.finished)
        self.start_button.setEnabled(False)
        self.cancel_button.setEnabled(True)
        self.status.setText("Working")
        self.bar.setValue(0)
        self.job.start()

    def cancel(self):
        if self.job:
            self.job.cancelled = True

    def finished(self, how):
        self.status.setText(how)
        self.start_button.setEnabled(True)
        self.cancel_button.setEnabled(False)


def main():
    app = QApplication([])
    window = Worker(steps=50, delay=0.05)
    window.show()
    app.exec()
