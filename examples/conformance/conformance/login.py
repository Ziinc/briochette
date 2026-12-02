from PyQt6.QtWidgets import QApplication, QDialog, QFormLayout, QLabel, QLineEdit, QPushButton, QVBoxLayout

USERS = {"ana": "correct horse"}


class Login(QDialog):
    def __init__(self, users=USERS):
        super().__init__()
        self.setWindowTitle("Sign in")
        self.users = users
        self.user = QLineEdit()
        self.password = QLineEdit()
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.error = QLabel("")
        self.sign_in = QPushButton("Sign in")
        self.sign_in.setEnabled(False)
        form = QFormLayout()
        form.addRow("User", self.user)
        form.addRow("Password", self.password)
        column = QVBoxLayout(self)
        column.addLayout(form)
        column.addWidget(self.error)
        column.addWidget(self.sign_in)
        self.user.textChanged.connect(self.check)
        self.password.textChanged.connect(self.check)
        self.password.returnPressed.connect(self.attempt)
        self.sign_in.clicked.connect(self.attempt)

    def check(self, *_):
        self.sign_in.setEnabled(bool(self.user.text() and self.password.text()))

    def attempt(self):
        if self.users.get(self.user.text()) == self.password.text():
            self.accept()
        else:
            self.error.setText("Wrong user or password")
            self.password.clear()


def main():
    app = QApplication([])
    dialog = Login()
    dialog.finished.connect(lambda result: app.exit(0 if result else 1))
    dialog.open()
    app.exec()
