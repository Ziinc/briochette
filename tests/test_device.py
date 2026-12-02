"""Phone features with no Qt API: briochette.device, and Android's back
button as Qt's Key_Back."""

import pytest

from briochette import device
from briochette.core import Qt
from briochette.widgets import QLabel, QVBoxLayout, QWidget


def last(qtbot, name):
    return [c["args"] for c in qtbot.host.calls if c["call"] == name][-1]


def test_share_and_haptics_are_calls(qtbot, qapp):
    device.share(text="Join me", url="https://example.com", title="Invite")
    assert last(qtbot, "share.open") == {"text": "Join me", "url": "https://example.com", "title": "Invite"}
    device.vibrate(50)
    assert last(qtbot, "haptics.vibrate") == {"duration": 50}
    device.impact("heavy")
    assert last(qtbot, "haptics.impact") == {"style": "heavy"}


def test_secrets_round_trip_through_the_host(qtbot):
    assert device.secret("token") is None
    device.set_secret("token", "s3cret")
    assert device.secret("token") == "s3cret"
    assert last(qtbot, "secret.get") == {"key": "token"}
    device.delete_secret("token")
    assert device.secret("token") is None
    device.set_secret("token", "x", service="com.example.mail")
    assert last(qtbot, "secret.set") == {"key": "token", "value": "x", "service": "com.example.mail"}


def test_biometrics_and_location(qtbot):
    qtbot.host.answer("biometric.authenticate", True)
    assert device.authenticate("Unlock your notes") is True
    assert last(qtbot, "biometric.authenticate") == {"reason": "Unlock your notes", "allow_passcode": False}
    qtbot.host.answer("location.current", {"latitude": 1.5, "longitude": 103.8, "accuracy": 5.0})
    assert device.location()["latitude"] == 1.5


def test_a_failed_call_raises(qtbot):
    qtbot.host.answer_error("share.open", "share.open: not available on desktop")
    with pytest.raises(RuntimeError, match="not available on desktop"):
        device.share(text="x")


class Back(QWidget):
    def __init__(self):
        super().__init__()
        QVBoxLayout(self).addWidget(QLabel("x"))
        self.keys = []

    def keyPressEvent(self, event):
        self.keys.append(event.key())
        event.accept()


def test_androids_back_button_is_key_back(qtbot, qapp):
    w = Back()
    qtbot.addWidget(w)
    assert last(qtbot, "back.intercept") == {"on": True}
    qapp._dispatch({"type": "back"})
    assert w.keys == [Qt.Key.Key_Back]


def test_windows_without_key_handlers_leave_back_alone(qtbot):
    before = len([c for c in qtbot.host.calls if c["call"] == "back.intercept"])
    w = QWidget()
    qtbot.addWidget(w)
    after = len([c for c in qtbot.host.calls if c["call"] == "back.intercept"])
    assert after == before
