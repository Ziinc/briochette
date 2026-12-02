"""A page per native component of the gpui-kit set: its doc, then one of it
for each value of its first enum attribute (or one plain)."""

from briochette.components import gpui_kit
from briochette.widgets import QApplication, QHBoxLayout, QLabel, QVBoxLayout, QWidget

SAMPLES = {"KitTag": "Tag"}
# Attributes a component needs to show anything.
SAMPLE_ATTRS = {"keys": "secondary-k", "value": 60}


def variants(cls):
    """One instance of `cls` per value of its first enum attribute."""
    enums = [(name, values) for name, (kind, values) in cls.ATTRS.items() if kind == "enum"]
    if not enums:
        widget = cls(SAMPLES.get(cls.__name__, ""))
        for attr, value in SAMPLE_ATTRS.items():
            if attr in cls.ATTRS:
                widget._set(attr, value)
        return [widget]
    name, values = enums[0]
    made = []
    for value in values:
        widget = cls(SAMPLES.get(cls.__name__, value) if cls.CHILDREN else "")
        widget._set(name, value)
        for attr, value in SAMPLE_ATTRS.items():
            if attr in cls.ATTRS:
                widget._set(attr, value)
        made.append(widget)
    return made


class Styleguide(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Styleguide")
        column = QVBoxLayout(self)
        self.sections = {}
        for name in gpui_kit.__all__:
            cls = getattr(gpui_kit, name)
            column.addWidget(QLabel(f"{cls.TAG} — {cls.__doc__}"))
            row = QHBoxLayout()
            shown = variants(cls)
            for widget in shown:
                row.addWidget(widget)
            column.addLayout(row)
            self.sections[cls.TAG] = shown
        column.addStretch()


def main():
    app = QApplication([])
    window = Styleguide()
    window.show()
    app.exec()
