"""The default look: Fusion-like light and dark palettes, sent to the host as
each frame's theme tokens, and the classes each widget draws with.

A palette maps token names to colours; classes name the tokens
(``bg-button``, ``border-mid``). ``QApplication.setPalette`` replaces the
palette with an app's own dict of the same tokens.
"""

LIGHT = {
    "window": "#efefef",
    "window-text": "#000000",
    "text": "#000000",
    "base": "#ffffff",
    "alternate-base": "#f7f7f7",
    "button": "#f6f6f6",
    "button-text": "#000000",
    "light": "#ffffff",
    "mid": "#b4b4b4",
    "dark": "#9f9f9f",
    "muted": "#e3e3e3",
    "placeholder": "#7f7f7f",
    "highlight": "#308cc6",
    "highlighted-text": "#ffffff",
    "primary": "#308cc6",
}

DARK = {
    "window": "#353535",
    "window-text": "#ffffff",
    "text": "#ffffff",
    "base": "#2a2a2a",
    "alternate-base": "#424242",
    "button": "#454545",
    "button-text": "#ffffff",
    "light": "#5a5a5a",
    "mid": "#262626",
    "dark": "#1e1e1e",
    "muted": "#3c3c3c",
    "placeholder": "#9f9f9f",
    "highlight": "#2a82da",
    "highlighted-text": "#ffffff",
    "primary": "#2a82da",
}

# Qt's default layout spacing, and the margins of a window's own layout.
SPACING = 6
MARGIN = 9

# A top-level window's own classes.
WINDOW = "bg-window text-text text-sm"

# By widget class name; a subclass draws as the nearest class listed.
CLASSES = {
    "QPushButton": (
        "px-3 py-1 rounded border border-mid bg-button text-button-text cursor-pointer "
        "hover:bg-light active:bg-muted disabled:opacity-50"
    ),
    "QLineEdit": "",
    "QProgressBar": "h-4 w-full rounded border border-mid bg-base overflow-hidden",
    "QListView": "bg-base border border-mid rounded",
}

# Parts of widgets that are not their own node.
# gpui-kit's input draws its own frame; this only fills its box.
INPUT = "w-full"
PROGRESS_CHUNK = "h-full bg-highlight"
ROW = "px-2 py-1"
ROW_SELECTED = "px-2 py-1 bg-highlight text-highlighted-text"
POPUP = "absolute top-full left-0 w-full flex-col bg-base border border-mid rounded shadow-md"
SLIDER_HANDLE = "size-4 rounded-full bg-button border border-mid shadow-sm cursor-grab"


def classes_for(widget):
    """The default classes of `widget`'s class, or of its nearest listed base."""
    for cls in type(widget).__mro__:
        if cls.__name__ in CLASSES:
            return CLASSES[cls.__name__].split()
    return []


def palette(appearance):
    return DARK if appearance == "dark" else LIGHT
