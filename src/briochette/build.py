"""Building an app for a phone: the app staged with its Python, and the
levain host built around it with levain-pack.

On Android and iOS the app ships inside the host library (levain's
``LEVAIN_APP_ARCHIVE``). The host links the official CPython build for the
platform, pinned here by SHA-256.
"""

import dataclasses
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tomllib
import urllib.request
from dataclasses import dataclass
from pathlib import Path

import briochette

__all__ = ["Runtime", "RUNTIMES", "fetch", "stage", "archive", "android", "ios", "desktop"]

PYTHON = "3.15"


@dataclass(frozen=True)
class Runtime:
    url: str
    sha256: str


_FTP = "https://www.python.org/ftp/python/3.15.2"
RUNTIMES = {
    "android-x86_64": Runtime(
        f"{_FTP}/python-3.15.2-x86_64-linux-android.tar.gz",
        "e5b46c72295e558991bbe98415ac29bc1448aca35a8e660ddfe017e20305cbf8",
    ),
    "android-arm64": Runtime(
        f"{_FTP}/python-3.15.2-aarch64-linux-android.tar.gz",
        "cfd4f0fdaff465ba62ebf3c3df2c8c410d0802fef3f98897082460df704cfef6",
    ),
    "ios": Runtime(
        f"{_FTP}/python-3.15.2-iOS-XCframework.tar.gz",
        "0f9fc7f61ceb8278a69fc7ec6089aad81789a96fa42f31cfe6d2f5f860d20a62",
    ),
}

# Standard library parts no app needs (as the plan's slimming).
_DROP = {"test", "idlelib", "tkinter", "turtledemo", "ensurepip", "__pycache__"}
# Also left out of a desktop app's Python: tools, the build kit, Tk and pip.
_DESKTOP_DROP = _DROP | {"lib2to3", "pydoc_data", "site-packages", "config-*", "*.a", "tests", "*.pyc"}

# The Python desktop hosts are built against (PyO3 links its libpython).
DESKTOP_PYTHON = "3.13"


def _download(url, to):
    with urllib.request.urlopen(url) as response, open(to, "wb") as out:
        shutil.copyfileobj(response, out)


def fetch(runtime, cache):
    """Downloads and unpacks `runtime` into `cache` once; refuses a download
    whose SHA-256 is not the pinned one."""
    cache = Path(cache)
    root = cache / runtime.sha256
    if (root / ".complete").exists():
        return root
    cache.mkdir(parents=True, exist_ok=True)
    download = cache / Path(runtime.url).name
    _download(runtime.url, download)
    digest = hashlib.sha256(download.read_bytes()).hexdigest()
    if digest != runtime.sha256:
        download.unlink()
        raise ValueError(f"{runtime.url}: SHA-256 is {digest}, expected {runtime.sha256}")
    shutil.rmtree(root, ignore_errors=True)
    with tarfile.open(download) as tar:
        tar.extractall(root, filter="tar")
    download.unlink()
    (root / ".complete").touch()
    return root


def _config(project):
    pyproject = tomllib.loads((Path(project) / "pyproject.toml").read_text())
    config = pyproject.get("tool", {}).get("briochette")
    if not config or "app" not in config:
        raise ValueError(f'{project}/pyproject.toml has no [tool.briochette] app = "module:function"')
    return pyproject, config


# Host features an app may ask for (``features`` in ``[tool.briochette]``),
# with the Info.plist string iOS needs before it asks the user.
PHONE_FEATURES = {
    "geolocation": "NSLocationWhenInUseUsageDescription",
    "biometric": "NSFaceIDUsageDescription",
}


@dataclasses.dataclass
class PhoneOptions:
    features: list
    # For ``levain-pack init``: Android permissions or iOS Info.plist strings.
    init_args: list


def desktop_python(version=DESKTOP_PYTHON):
    """The root of python-build-standalone's `version`, installed by uv."""
    uv = shutil.which("uv")
    if uv is None:
        raise RuntimeError("briochette build needs uv on PATH")
    subprocess.run([uv, "python", "install", "--managed-python", version], check=True)
    # --system: not the project's .venv, which uv finds first.
    found = subprocess.run(
        [uv, "python", "find", "--managed-python", "--system", version], check=True, capture_output=True, text=True
    ).stdout.strip()
    exe = Path(found)
    # bin/python3.13 on Unix; python.exe at the root on Windows.
    return exe.parent if exe.parent.name.lower() != "bin" else exe.parent.parent


def copy_python(root, dest, *, windows=None):
    """Copies the standard library of the Python at `root` to `dest`, the
    app's PYTHONHOME, without what an app never uses."""
    windows = sys.platform == "win32" if windows is None else windows
    root, dest = Path(root), Path(dest)
    shutil.rmtree(dest, ignore_errors=True)
    ignore = shutil.ignore_patterns(*_DESKTOP_DROP)
    if windows:
        shutil.copytree(root / "Lib", dest / "Lib", ignore=ignore)
        if (root / "DLLs").is_dir():
            shutil.copytree(root / "DLLs", dest / "DLLs", ignore=ignore)
    else:
        stdlib = root / "lib" / f"python{DESKTOP_PYTHON}"
        shutil.copytree(stdlib, dest / "lib" / stdlib.name, ignore=ignore)
    return dest


def _relink_for_bundle(host, python, dest):
    """macOS: copies of the host and libpython that find each other through
    ``@rpath`` (the host's rpath is the .app's Frameworks), as uv's Python
    names its libpython by an absolute path."""
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    name = f"libpython{DESKTOP_PYTHON}.dylib"
    dylib, linked = dest / name, dest / Path(host).name
    shutil.copy2(Path(python) / "lib" / name, dylib)
    shutil.copy2(host, linked)
    _run(["install_name_tool", "-id", f"@rpath/{name}", dylib])
    listed = subprocess.run(["otool", "-L", str(linked)], check=True, capture_output=True, text=True).stdout
    for line in listed.splitlines()[1:]:
        path = line.strip().split(" ", 1)[0]
        if path.endswith(name) and not path.startswith("@rpath/"):
            _run(["install_name_tool", "-change", path, f"@rpath/{name}", linked])
    return linked, dylib


def desktop_bundle_config(root, platform):
    """Bundle configuration that puts libpython where the host finds it:
    beside the exe on Windows, in the app's Frameworks on macOS. A deb
    depends on the distribution's libpython; an AppImage carries the one
    found on the library path while bundling."""
    root = Path(root)
    if platform == "win32":
        dll = root / f"python{DESKTOP_PYTHON.replace('.', '')}.dll"
        return {"bundle": {"resources": {str(dll): dll.name}}}
    if platform == "darwin":
        return {"bundle": {"macOS": {"frameworks": [str(root / "lib" / f"libpython{DESKTOP_PYTHON}.dylib")]}}}
    return {"bundle": {"linux": {"deb": {"depends": [f"libpython{DESKTOP_PYTHON}"]}}}}


def desktop(project, out, bundles, *, host=None, host_project=None, python=None, levain_pack="levain-pack",
            platform=None):
    """Bundles the app at `project` for this desktop (`bundles`: deb,
    appimage, dmg, msi, nsis, ...) into `out`. Nothing is compiled: the host
    is briochette's prebuilt one (or `host`), Python is python-build-standalone
    (or `python`, its root)."""
    from briochette import _host

    platform = platform or sys.platform
    pyproject, config = _config(project)
    out = Path(out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    host = Path(host) if host else _host.path()
    python = Path(python) if python else desktop_python()

    app = stage(project, out / "app")
    copy_python(python, app / "python", windows=platform == "win32")

    name = pyproject["project"]["name"]
    bundle_config = desktop_bundle_config(python, platform)
    if platform == "darwin":
        host, dylib = _relink_for_bundle(host, python, out / "macos")
        bundle_config["bundle"]["macOS"]["frameworks"] = [str(dylib)]
    extra = out / "bundle.json"
    extra.write_text(json.dumps(bundle_config))
    project_dir = Path(host_project) if host_project else _host.project()
    env = {**os.environ}
    if platform.startswith("linux"):
        env["LD_LIBRARY_PATH"] = os.pathsep.join(filter(None, [str(python / "lib"), env.get("LD_LIBRARY_PATH")]))
    _run(
        [
            levain_pack, "bundle",
            "--project", project_dir,
            "--host", host,
            "--host-name", "briochette_host",
            "--name", name,
            "--version", pyproject["project"].get("version", "0.1.0"),
            "--identifier", config.get("identifier", f"dev.briochette.{name}"),
            "--bundles", ",".join(bundles),
            "--target-dir", out / "target",
            "--out", out / "bundle",
            "--resource", f"{out / 'app'}/=app/",
            "--config", extra,
        ],
        env=env,
    )
    return out


def phone_options(project, platform):
    """The host features and per-app permissions of the app at `project`
    for `platform` (android or ios), from ``[tool.briochette]``:
    ``features``, ``android-permissions`` and the ``ios-info`` table."""
    _, config = _config(project)
    features = list(config.get("features", []))
    for feature in features:
        if feature not in PHONE_FEATURES:
            raise ValueError(f"unknown feature `{feature}` (one of {', '.join(PHONE_FEATURES)})")
    if platform == "android":
        args = [a for p in config.get("android-permissions", []) for a in ("--android-permission", p)]
        return PhoneOptions(features, args)
    info = config.get("ios-info", {})
    for feature in features:
        key = PHONE_FEATURES[feature]
        if key not in info:
            raise ValueError(f"the `{feature}` feature needs [tool.briochette.ios-info] {key}: what iOS tells the user")
    return PhoneOptions(features, [a for key, text in info.items() for a in ("--ios-info", f"{key}={text}")])


def stage(project, dest, *, stdlib=None):
    """Lays out the app at `dest`: ``app.json``, the app and briochette in
    ``site-packages``, and with `stdlib` (a ``lib/python3.X`` directory) the
    Python it runs on in ``python/``."""
    _, config = _config(project)
    dest = Path(dest)
    shutil.rmtree(dest, ignore_errors=True)
    site = dest / "site-packages"
    site.mkdir(parents=True)
    app = {"app": config["app"], **({"window": config["window"]} if "window" in config else {})}
    (dest / "app.json").write_text(json.dumps(app))

    uv = shutil.which("uv")
    if uv is None:
        raise RuntimeError("briochette build needs uv on PATH")
    subprocess.run(
        [uv, "pip", "install", "--quiet", "--no-deps", "--target", str(site), str(Path(project).resolve())],
        check=True,
    )
    ignore = shutil.ignore_patterns(*_DROP)
    shutil.copytree(Path(briochette.__file__).parent, site / "briochette", ignore=ignore, dirs_exist_ok=True)
    if stdlib is not None:
        stdlib = Path(stdlib)
        shutil.copytree(stdlib, dest / "python" / "lib" / stdlib.name, ignore=ignore)
    for cache in list(dest.rglob("__pycache__")):
        shutil.rmtree(cache)
    return dest


def archive(app, out):
    """The app as the ``.tar.gz`` levain embeds: its contents at the root."""
    out = Path(out)
    with tarfile.open(out, "w:gz") as tar:
        for path in sorted(Path(app).iterdir()):
            tar.add(path, path.name)
    return out


def write_cargo_env(crate, env):
    """Sets `env` for every cargo build of `crate` (its ``.cargo/config.toml``):
    Xcode runs Tauri's iOS build with an environment of its own."""
    lines = ["[env]"] + [f"{key} = {json.dumps(str(value))}" for key, value in env.items()]
    path = Path(crate) / ".cargo" / "config.toml"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n")
    return path


def _run(cmd, cwd=None, env=None):
    print("+", " ".join(str(c) for c in cmd), flush=True)
    subprocess.run([str(c) for c in cmd], cwd=cwd, env=env, check=True)


def _tauri_config(project, out):
    pyproject, config = _config(project)
    name = pyproject["project"]["name"]
    window = config.get("window", {})
    # Tauri wants web assets though levain draws with GPUI: an empty page, by
    # absolute path, as the project it builds may be a generated wrapper.
    dist = Path(out).resolve() / "dist"
    dist.mkdir(parents=True, exist_ok=True)
    (dist / "index.html").write_text("<!doctype html>\n")
    path = Path(out) / "tauri.mobile.json"
    path.write_text(
        json.dumps(
            {
                "productName": window.get("title", name),
                "version": pyproject["project"].get("version", "0.1.0"),
                "identifier": config.get("identifier", f"dev.briochette.{name}"),
                "build": {"frontendDist": str(dist)},
            }
        )
    )
    return name, path


ANDROID_ABIS = {
    "x86_64": {"triple": "x86_64-linux-android", "jni": "x86_64", "tauri": "x86_64", "runtime": "android-x86_64"},
    "arm64": {"triple": "aarch64-linux-android", "jni": "arm64-v8a", "tauri": "aarch64", "runtime": "android-arm64"},
}


def android(project, abi, host, out, *, levain_pack="levain-pack", cache=None, release=False):
    """Builds an APK of the app at `project` for `abi` (x86_64 or arm64) into
    `out`. `host` is briochette's host crate. Release builds are signed with
    the keystore in ``BRIOCHETTE_ANDROID_KEYSTORE`` and its ``_PASSWORD``,
    ``_KEY_ALIAS`` and ``_KEY_PASSWORD`` variables."""
    spec = ANDROID_ABIS[abi]
    out, host = Path(out).resolve(), Path(host).resolve()
    out.mkdir(parents=True, exist_ok=True)
    cache = Path(cache or Path.home() / ".cache" / "briochette")
    python = fetch(RUNTIMES[spec["runtime"]], cache) / "prefix"
    lib = python / "lib"

    app = stage(project, out / "app", stdlib=lib / f"python{PYTHON}")
    name, config = _tauri_config(project, out)
    env = {
        **os.environ,
        "LEVAIN_APP_ARCHIVE": str(archive(app, out / "app.tar.gz")),
        "PYO3_CROSS_LIB_DIR": str(lib),
        "PYO3_CROSS_PYTHON_VERSION": PYTHON,
    }
    options = phone_options(project, "android")
    init = [levain_pack, "init", "android", "--project", host, "--config", config, *options.init_args]
    if release:
        init += ["--signing-env", "BRIOCHETTE_ANDROID"]
    _run(init, env=env)

    # The interpreter and the libraries its modules link, beside the host.
    jni = host / "gen/android/app/src/main/jniLibs" / spec["jni"]
    jni.mkdir(parents=True, exist_ok=True)
    for so in [*lib.glob(f"libpython{PYTHON}.so"), *lib.glob("lib*_python.so")]:
        shutil.copy2(so, jni / so.name)

    apk = out / f"{name}.apk"
    tauri = ["--apk", *([] if release else ["--debug"]), "--target", spec["tauri"]]
    if options.features:
        tauri += ["--features", ",".join(options.features)]
    _run([levain_pack, "build", "android", "--project", host, "--config", config, "--product", f"apk={apk}", "--", *tauri], env=env)
    return apk


IOS_TARGETS = {
    "sim": {"triple": "aarch64-apple-ios-sim", "tauri": "aarch64-sim", "slice": "ios-arm64_x86_64-simulator"},
    "device": {"triple": "aarch64-apple-ios", "tauri": "aarch64", "slice": "ios-arm64"},
}

# Runs after the app's resources are copied: CPython's own Xcode step puts the
# standard library in the bundle and each binary module in a framework.
_INSTALL_PYTHON = [
    "      - name: Install Python",
    "        basedOnDependencyAnalysis: false",
    "        script: |",
    "          set -e",
    '          source "$PROJECT_DIR/Python.xcframework/build/utils.sh"',
    "          install_python Python.xcframework",
]
_EMBED_PYTHON = ["      - framework: Python.xcframework", "        embed: true"]


def _add_to_list(block, key, items):
    """Appends `items` to the list under `key` (a target key, indented four
    spaces) in `block`, adding the key if the target has none."""
    head = f"    {key}:"
    if head not in block:
        return block + [head, *items]
    at = block.index(head) + 1
    while at < len(block) and block[at].startswith("      "):
        at += 1
    return block[:at] + items + block[at:]


def patch_project_yml(yml):
    """Embeds Python.xcframework in the app target and adds CPython's step.
    The target is the first under ``targets:`` (``targetTemplates:`` above it
    has an application type too)."""
    lines = yml.splitlines()
    if "targets:" not in lines:
        raise ValueError("project.yml has no targets")
    top = lines.index("targets:") + 1
    if top >= len(lines) or not lines[top].startswith("  ") or lines[top].startswith("   "):
        raise ValueError("project.yml has no app target")
    end = top + 1
    while end < len(lines) and (lines[end].startswith("   ") or not lines[end].strip()):
        end += 1
    block = lines[top + 1 : end]
    block = _add_to_list(block, "dependencies", _EMBED_PYTHON)
    block = _add_to_list(block, "postBuildScripts", _INSTALL_PYTHON)
    return "\n".join(lines[: top + 1] + block + lines[end:]) + "\n"


def ios(project, kind, host, out, *, levain_pack="levain-pack", cache=None):
    """Builds the app at `project` for the simulator (``sim``: an unsigned
    ``.app``) or a device (``device``: an ``.ipa``, signed as Tauri signs with
    the ``APPLE_*`` variables the user sets) into `out`."""
    spec = IOS_TARGETS[kind]
    out, host = Path(out).resolve(), Path(host).resolve()
    out.mkdir(parents=True, exist_ok=True)
    cache = Path(cache or Path.home() / ".cache" / "briochette")
    framework = fetch(RUNTIMES["ios"], cache) / "Python.xcframework"
    slice_lib = framework / spec["slice"] / "lib-arm64"

    app = stage(project, out / "app")
    name, config = _tauri_config(project, out)
    archive_path = str(archive(app, out / "app.tar.gz"))
    env = {
        **os.environ,
        # Tauri's iOS build passes on only TAURI_-prefixed variables.
        "TAURI_LEVAIN_APP_ARCHIVE": archive_path,
        "LEVAIN_APP_ARCHIVE": archive_path,
        "PYO3_CROSS_LIB_DIR": str(slice_lib),
        "PYO3_CROSS_PYTHON_VERSION": PYTHON,
    }
    options = phone_options(project, "ios")
    features = [a for f in options.features for a in ("--feature", f)]
    _run([levain_pack, "ios-crate", "--host-crate", "briochette_host", "--host-lib", "briochette_host_lib",
          "--host-path", host, "--out", out / "ios-crate", *features], env=env)
    project_dir = out / "ios-crate"
    write_cargo_env(project_dir, {k: env[k] for k in ("LEVAIN_APP_ARCHIVE", "PYO3_CROSS_LIB_DIR", "PYO3_CROSS_PYTHON_VERSION")})
    _run([levain_pack, "init", "ios", "--project", project_dir, "--config", config,
          "--ldflags", f"-F{framework / spec['slice']}", *options.init_args], env=env)
    apple = project_dir / "gen/apple"
    shutil.copytree(framework, apple / "Python.xcframework", symlinks=True, dirs_exist_ok=True)
    yml = apple / "project.yml"
    yml.write_text(patch_project_yml(yml.read_text()))
    _run(["xcodegen", "generate"], cwd=apple)

    ext, product = ("app", out / f"{name}.app") if kind == "sim" else ("ipa", out / f"{name}.ipa")
    tauri = ["--target", spec["tauri"], *(["--debug"] if kind == "sim" else [])]
    _run([levain_pack, "build", "ios", "--project", project_dir, "--config", config,
          "--product", f"{ext}={product}", "--", *tauri], env=env)
    return product
