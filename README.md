# briochette

Desktop and phone apps in Python with a PyQt6-style API, drawn by
[levain](https://github.com/Ziinc/levain) (GPUI on Tauri) instead of Qt.
The app runs in CPython embedded in levain's host; no Qt is linked.

```python
from briochette.widgets import QApplication, QLabel, QPushButton, QVBoxLayout, QWidget

class Counter(QWidget):
    def __init__(self):
        super().__init__()
        self.count = 0
        self.label = QLabel("Count: 0")
        button = QPushButton("+")
        button.clicked.connect(self.inc)
        layout = QVBoxLayout(self)
        layout.addWidget(self.label)
        layout.addWidget(button)

    def inc(self):
        self.count += 1
        self.label.setText(f"Count: {self.count}")

app = QApplication([])
Counter().show()
app.exec()
```

## Modules

| Module | Holds |
| --- | --- |
| `briochette.core` | `QObject`, signals and slots, `QTimer`, `QThread`, models, `QUrl`, `QStandardPaths`, `Qt` enums |
| `briochette.gui` | `QKeySequence`, `QShortcut`, `QAction`, `QClipboard`, `QIcon`, `QPixmap`, `QDesktopServices`, events |
| `briochette.widgets` | Widgets, layouts, `QMainWindow`, `QDialog`, `QMessageBox`, `QFileDialog`, `QSystemTrayIcon` |
| `briochette.device` | What Qt has no API for: share sheet, secrets, haptics, biometrics, location |
| `briochette.style` | The default look: Fusion-like light and dark palettes; `QApplication.setPalette` takes your own |
| `briochette.components` | Widgets for levain's native component sets, generated from their manifests |
| `briochette.compat` | `install()` makes `PyQt6.*` and `PySide6.*` imports resolve to briochette |

Existing PyQt6 programs run unchanged after `briochette.compat.install()`;
`examples/conformance` holds nine of them (the 7GUIs tasks, a todo list, a
`QThread` worker, a text tool and a login dialog).

## Native components

levain's native component sets (gpui-kit) are widgets too, generated with
`.pyi` stubs from the manifest the host prints:

```python
from briochette.components.gpui_kit import KitTag

tag = KitTag("Beta")
tag.setVariant("success")   # checked against the manifest's values
```

The first use of a set asks the host whether it was built with the same
set; a host with another version is refused. After a levain update,
regenerate with `briochette components --host-binary <host> --out
src/briochette/components`. `examples/styleguide` shows every component
and variant.

## Testing

`pytest` gets a `qtbot` fixture (pytest-qt style) on a headless host, and
`app_page`, a Playwright page on the app in the real host:

```sh
uv run pytest                                   # headless
BRIOCHETTE_HOST=host/target/debug/briochette_host xvfb-run -a uv run pytest examples/counter/e2e
```

`qtbot.host.answer("dialog.confirm", False)` plays the user for dialogs and
other platform calls.

## Building

An app's `pyproject.toml` names it:

```toml
[tool.briochette]
app = "notes.app:main"
identifier = "com.example.notes"
window = { title = "Notes", width = 480, height = 360 }
# Phones: features add permissions, so they are opt-in.
features = ["biometric", "geolocation"]
android-permissions = ["android.permission.RECORD_AUDIO"]

[tool.briochette.ios-info]
NSFaceIDUsageDescription = "Unlock your notes"
NSLocationWhenInUseUsageDescription = "Tag notes with places"
```

| Target | Command | Needs |
| --- | --- | --- |
| Desktop | `briochette build --target desktop [--bundles appimage,deb]` | uv, Node, levain-pack. The host comes prebuilt in briochette's platform wheels, Python from python-build-standalone; no Rust |
| Android | `briochette build --target android --abi arm64 --host host/briochette_host [--release]` | Rust, the Android SDK and NDK, Node |
| iOS | `briochette build --target ios --ios device --host host/briochette_host` | Rust, Xcode, xcodegen, Node |

Linux `.deb`s depend on the distribution's `libpython3.13`; AppImages,
`.app`s and Windows installers carry their own. Signing uses your own keys
from the environment (`BRIOCHETTE_ANDROID_KEYSTORE`, Tauri's `APPLE_*`);
briochette holds none.

## Repository

- `src/briochette`: the package.
- `host/`: the Rust host (`briochette_host`) and the CPython runtime
  (`briochette_cpython`) on levain.
- `examples/`: counter, todo, gallery and the conformance programs.
