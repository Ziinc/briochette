"""The default look: a Fusion-like palette sent as the frame's theme, and
each widget's classes drawing from it."""

from briochette.widgets import (
    QApplication,
    QCheckBox,
    QLabel,
    QLineEdit,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
    QWidget,
)
from briochette import style


def classes(node):
    return set(node["a"].get("class", "").split())


def test_every_whole_frame_carries_the_palette(qtbot):
    w = QWidget()
    QVBoxLayout(w).addWidget(QLabel("x"))
    qtbot.addWidget(w)
    frame = qtbot.host.frames(w.winId())[0]
    assert frame["theme"] == style.LIGHT
    for token in ("window", "base", "text", "button", "mid", "highlight", "highlighted-text"):
        assert token in style.LIGHT and token in style.DARK


def test_widgets_draw_with_palette_tokens(qtbot):
    w = QWidget()
    layout = QVBoxLayout(w)
    button, line, bar, check = QPushButton("Go"), QLineEdit(), QProgressBar(), QCheckBox("On")
    for x in (button, line, bar, check):
        layout.addWidget(x)
    bar.setValue(40)
    qtbot.addWidget(w)
    tree = qtbot.host.tree(w.winId())
    assert {"bg-window", "text-text"} <= classes(tree)
    button_node, line_node, bar_node, _ = tree["c"]
    assert {"bg-button", "border", "border-mid", "rounded"} <= classes(button_node)
    assert {"hover:bg-light", "disabled:opacity-50"} <= classes(button_node)
    assert line_node["c"][0]["a"]["class"] == style.INPUT  # gpui-kit draws the frame
    assert {"bg-base", "border-mid"} <= classes(bar_node)
    assert "bg-highlight" in classes(bar_node["c"][0])


def test_a_dark_appearance_switches_the_palette(qtbot, qapp):
    w = QWidget()
    QVBoxLayout(w).addWidget(QLabel("x"))
    qtbot.addWidget(w)
    qapp._dispatch({"type": "appearance", "window": w.winId(), "appearance": "dark"})
    qtbot.wait(0)
    assert qtbot.host.frames(w.winId())[-1]["theme"] == style.DARK
    qapp._dispatch({"type": "appearance", "window": w.winId(), "appearance": "light"})
    qtbot.wait(0)
    assert qtbot.host.frames(w.winId())[-1]["theme"] == style.LIGHT


def test_an_app_can_set_its_own_palette(qtbot, qapp):
    w = QWidget()
    QVBoxLayout(w).addWidget(QLabel("x"))
    qtbot.addWidget(w)
    try:
        qapp.setPalette({**style.LIGHT, "highlight": "#ff0000"})
        qtbot.wait(0)
        assert qtbot.host.frames(w.winId())[-1]["theme"]["highlight"] == "#ff0000"
    finally:
        qapp.setPalette(None)
