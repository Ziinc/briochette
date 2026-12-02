from briochette.components import gpui_kit
from styleguide.app import Styleguide


def test_every_component_and_variant_is_shown(qtbot):
    w = Styleguide()
    qtbot.addWidget(w)
    assert set(w.sections) == {getattr(gpui_kit, n).TAG for n in gpui_kit.__all__}
    tags = w.sections["kit-tag"]
    assert [t.variant() for t in tags] == list(gpui_kit.KitTag.ATTRS["variant"][1])
    assert w.sections["kit-progress"][0].value() == 60
