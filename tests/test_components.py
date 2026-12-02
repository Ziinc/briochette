"""M6: widgets for levain's native component sets, generated from the
host's manifests, with .pyi stubs; a set that doesn't match the host is
refused."""

import json
from pathlib import Path

import pytest

from briochette import components
from briochette.components import gpui_kit
from briochette.widgets import QVBoxLayout, QWidget

MANIFEST = json.loads((Path(components.__file__).parent / "gpui-kit.json").read_text())


def shown(qtbot, widget):
    w = QWidget()
    QVBoxLayout(w).addWidget(widget)
    qtbot.addWidget(w)
    return qtbot.host.tree(w.winId())["c"][0]


def test_the_checked_in_module_is_what_the_manifest_generates():
    source, stub = components.generate(MANIFEST)
    folder = Path(gpui_kit.__file__).parent
    assert (folder / "gpui_kit.py").read_text() == source
    assert (folder / "gpui_kit.pyi").read_text() == stub


def test_each_component_is_a_widget_with_typed_setters(qtbot):
    tag = gpui_kit.KitTag("Beta")
    tag.setVariant("success")
    tag.setPill(True)
    node = shown(qtbot, tag)
    assert node["t"] == "kit-tag" and node["c"] == ["Beta"]
    assert node["a"]["variant"] == "success" and node["a"]["pill"] == ""
    assert tag.variant() == "success" and tag.pill() is True
    tag.setPill(False)
    qtbot.wait(0)
    assert "pill" not in qtbot.host.tree(tag.winId())["c"][0]["a"]
    with pytest.raises(ValueError, match="variant must be one of"):
        tag.setVariant("purple")


def test_number_attributes_and_childless_components(qtbot):
    bar = gpui_kit.KitProgress()
    bar.setValue(40)
    node = shown(qtbot, bar)
    assert node == {"t": "kit-progress", "a": {"value": "40"}, "c": []}
    assert bar.value() == 40


def test_the_stub_types_every_setter():
    _, stub = components.generate(MANIFEST)
    assert 'def setVariant(self, value: Literal["primary", "secondary", "danger", "success", "warning", "info"]) -> None: ...' in stub
    assert "def setValue(self, value: float) -> None: ..." in stub
    assert "class KitSpinner(Component):" in stub


def test_events_become_signals():
    manifest = {
        "version": 2, "set": "demo", "hash": "abc", "gpui": "x", "gpui_kit": "y",
        "components": [{"tag": "demo-chip", "doc": "A chip.", "children": True,
                        "attrs": [{"name": "label", "type": "string", "required": True, "doc": "Its text."}],
                        "events": ["click"]}],
    }
    source, stub = components.generate(manifest)
    namespace = {}
    exec(compile(source, "demo.py", "exec"), namespace)
    chip = namespace["DemoChip"]
    assert chip.SET == ("demo", "abc")
    assert "clicked" in vars(chip)
    assert "clicked: BoundSignal" in stub


def test_a_set_the_host_has_another_version_of_is_refused(qtbot, qapp):
    try:
        qtbot.host.components = {"gpui-kit": "0000000000000000"}
        qapp._checked_sets.clear()
        with pytest.raises(RuntimeError, match="gpui-kit"):
            gpui_kit.KitSpinner()
    finally:
        qtbot.host.components = None
        qapp._checked_sets.clear()
    gpui_kit.KitSpinner()
    assert qtbot.host.checked[-1] == {"gpui-kit": MANIFEST["hash"]}
