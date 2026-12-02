"""Widgets for levain's native component sets (``gpui-kit``), generated from
the manifests a host prints (``briochette_host --manifest <set>``).

Each component is a widget whose setters set the component's attributes,
checked against the manifest's types, and whose events are signals. The
first use of a set asks the host whether it was built with the same set
(its manifest hash); a host with another version of it is refused.

Regenerate a set's module and stub after a levain update::

    briochette components --manifest gpui-kit.json --out src/briochette/components
"""

import json
import keyword

from briochette.widgets import QWidget, _app, _widgets

__all__ = ["Component", "generate", "module_name"]

# Signals for the manifest's event names.
SIGNALS = {"click": "clicked", "change": "changed", "submit": "submitted", "drag": "dragged"}


def _camel(name):
    head, *rest = name.replace("_", "-").split("-")
    return head + "".join(part[:1].upper() + part[1:] for part in rest)


def _setter(name):
    camel = _camel(name)
    return "set" + camel[:1].upper() + camel[1:]


def _getter(name):
    camel = _camel(name)
    # Not one of QWidget's own methods (size, pos, ...).
    if hasattr(QWidget, camel) or keyword.iskeyword(camel):
        return camel + "Attribute"
    return camel


def class_name(tag):
    return "".join(part[:1].upper() + part[1:] for part in tag.split("-"))


def module_name(set_name):
    return set_name.replace("-", "_")


class Component(QWidget):
    """A native component: the host draws it from its tag and attributes."""

    TAG = ""
    SET = ("", "")
    CHILDREN = False
    # name -> (type, enum values or None)
    ATTRS = {}
    EVENTS = ()

    def __init_subclass__(cls, **kw):
        super().__init_subclass__(**kw)
        cls._tag = cls.TAG

    def __init__(self, text="", parent=None):
        if isinstance(text, QWidget):
            text, parent = "", text
        _app()._check_set(*self.SET)
        super().__init__(parent)
        self._text = str(text)
        self._values = {}
        if self.EVENTS:
            _widgets[self._id] = self

    def text(self):
        return self._text

    def setText(self, text):
        self._text = str(text)
        self._refresh()

    def _set(self, name, value):
        kind, values = self.ATTRS[name]
        if value is None:
            self._values.pop(name, None)
        elif kind == "enum":
            if value not in values:
                raise ValueError(f"{name} must be one of {', '.join(values)}, not {value!r}")
            self._values[name] = value
        elif kind == "boolean":
            self._values[name] = bool(value)
        elif kind == "number":
            self._values[name] = float(value) if not isinstance(value, int) else value
        else:
            self._values[name] = str(value)
        self._attrs_changed()

    def _get(self, name):
        kind, _ = self.ATTRS[name]
        return self._values.get(name, False if kind == "boolean" else None)

    def _attrs(self):
        attrs = super()._attrs()
        for name, value in self._values.items():
            if value is False:
                continue
            if value is True:
                attrs[name] = ""
            elif isinstance(value, float):
                attrs[name] = f"{value:g}"
            else:
                attrs[name] = str(value)
        for event in self.EVENTS:
            attrs[f"phx-{event}"] = self._id
        return attrs

    def _children(self):
        return [self._text] if self.CHILDREN and self._text else []

    def _on_host(self, kind, values):
        signal = getattr(self, SIGNALS.get(kind, f"{kind}Triggered"), None)
        if signal is not None and self._enabled:
            signal.emit(values)


_PY_TYPES = {"boolean": "bool", "number": "float", "string": "str"}


def generate(manifest):
    """The Python module and the .pyi stub for a set's `manifest`."""
    set_name, digest = manifest["set"], manifest["hash"]
    head = [
        f'"""Widgets for levain\'s `{set_name}` component set (gpui {manifest.get("gpui")},',
        f'gpui-kit {manifest.get("gpui_kit")}). Generated from its manifest by',
        '``briochette.components.generate``: do not edit."""',
        "",
    ]
    events = any(c.get("events") for c in manifest["components"])
    source = head + [
        "from briochette.components import Component",
        *(["from briochette.core import pyqtSignal"] if events else []),
        "",
        f"SET = ({set_name!r}, {digest!r})",
        f"__all__ = {[class_name(c['tag']) for c in manifest['components']]!r}",
    ]
    stub = head + [
        "from typing import Literal",
        "",
        "from briochette.components import Component",
        "from briochette.core import BoundSignal",
        "",
        "SET: tuple[str, str]",
    ]
    for component in manifest["components"]:
        name = class_name(component["tag"])
        attrs = [a for a in component["attrs"] if a["name"] != "class"]
        doc = component.get("doc", "").replace('"""', "'''")
        table = {a["name"]: (a["type"], tuple(a["values"]) if a.get("values") else None) for a in attrs}
        source += [
            "",
            "",
            f"class {name}(Component):",
            f'    """{doc}"""',
            "",
            f"    TAG = {component['tag']!r}",
            "    SET = SET",
            f"    CHILDREN = {bool(component.get('children'))!r}",
            f"    ATTRS = {table!r}",
            f"    EVENTS = {tuple(component.get('events', []))!r}",
        ]
        for event in component.get("events", []):
            source.append(f"    {SIGNALS.get(event, event + 'Triggered')} = pyqtSignal(dict)")
        stub += ["", "", f"class {name}(Component):"]
        for event in component.get("events", []):
            stub.append(f"    {SIGNALS.get(event, event + 'Triggered')}: BoundSignal")
        if not attrs and not component.get("events"):
            stub.append("    ...")
        for attr in attrs:
            attr_doc = attr.get("doc", "").replace('"""', "'''")
            source += [
                "",
                f"    def {_setter(attr['name'])}(self, value):",
                f'        """{attr_doc}"""',
                f"        self._set({attr['name']!r}, value)",
                "",
                f"    def {_getter(attr['name'])}(self):",
                f"        return self._get({attr['name']!r})",
            ]
            if attr["type"] == "enum":
                py = "Literal[" + ", ".join(json.dumps(v) for v in attr["values"]) + "]"
            else:
                py = _PY_TYPES.get(attr["type"], "str")
            optional = py if attr["type"] == "boolean" else f"{py} | None"
            stub += [
                f"    def {_setter(attr['name'])}(self, value: {py}) -> None: ...",
                f"    def {_getter(attr['name'])}(self) -> {optional}: ...",
            ]
    return "\n".join(source) + "\n", "\n".join(stub) + "\n"
