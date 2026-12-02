"""M4: desktop builds need no Rust. The host comes with briochette (or
BRIOCHETTE_HOST), Python from python-build-standalone through uv, and the
bundle from levain-pack."""

import json
import shutil
import sys
from pathlib import Path

import pytest

from briochette import _host, build


def fake_python(root, windows=False):
    """A python-build-standalone layout, as uv installs it."""
    if windows:
        lib = root / "Lib"
        (root / "DLLs").mkdir(parents=True)
        (root / "DLLs" / "_ssl.pyd").write_text("")
        (root / "python313.dll").write_text("")
    else:
        lib = root / "lib" / "python3.13"
        (root / "lib" / "libpython3.13.so.1.0").parent.mkdir(parents=True, exist_ok=True)
        (root / "lib" / "libpython3.13.so.1.0").write_text("")
    for part in ("os.py", "json/__init__.py", "test/test_os.py", "idlelib/x.py", "lib2to3/x.py",
                 "ensurepip/x.py", "site-packages/pip/x.py", "config-3.13-x86_64-linux-gnu/libpython3.13.a",
                 "__pycache__/os.cpython-313.pyc"):
        (lib / part).parent.mkdir(parents=True, exist_ok=True)
        (lib / part).write_text("")
    return root


def test_desktop_stdlib_is_slimmed_and_laid_out_for_the_platform(tmp_path):
    root = fake_python(tmp_path / "py")
    dest = tmp_path / "python"
    build.copy_python(root, dest, windows=False)
    lib = dest / "lib" / "python3.13"
    assert (lib / "os.py").exists() and (lib / "json" / "__init__.py").exists()
    for gone in ("test", "idlelib", "lib2to3", "ensurepip", "site-packages", "config-3.13-x86_64-linux-gnu", "__pycache__"):
        assert not (lib / gone).exists(), gone
    win = build.copy_python(fake_python(tmp_path / "pyw", windows=True), tmp_path / "pythonw", windows=True)
    assert (win / "Lib" / "os.py").exists() and (win / "DLLs" / "_ssl.pyd").exists()
    assert not (win / "Lib" / "test").exists()


def test_bundle_config_carries_libpython_for_each_platform(tmp_path):
    root = fake_python(tmp_path / "py")
    linux = build.desktop_bundle_config(root, "linux")
    assert linux == {"bundle": {"linux": {"deb": {"depends": ["libpython3.13"]}}}}
    mac = build.desktop_bundle_config(root, "darwin")
    assert mac == {"bundle": {"macOS": {"frameworks": [str(root / "lib" / "libpython3.13.dylib")]}}}
    win = build.desktop_bundle_config(fake_python(tmp_path / "pyw", windows=True), "win32")
    assert win == {"bundle": {"resources": {str(tmp_path / "pyw" / "python313.dll"): "python313.dll"}}}


def test_the_host_comes_from_the_environment_or_the_package(tmp_path, monkeypatch):
    exe = tmp_path / "host"
    exe.write_text("")
    monkeypatch.setenv("BRIOCHETTE_HOST", str(exe))
    assert _host.path() == exe
    monkeypatch.delenv("BRIOCHETTE_HOST")
    packaged = tmp_path / "pkg" / ("briochette_host.exe" if sys.platform == "win32" else "briochette_host")
    packaged.parent.mkdir()
    monkeypatch.setattr(_host, "PACKAGED", packaged)
    with pytest.raises(FileNotFoundError, match="no prebuilt host"):
        _host.path()
    packaged.write_text("")
    assert _host.path() == packaged


def flags_of(ran):
    args = ran[-1][0]
    return dict(zip(args[2::2], args[3::2]))


def test_the_host_project_is_the_source_checkouts_when_not_packaged(monkeypatch):
    monkeypatch.delenv("BRIOCHETTE_HOST_PROJECT", raising=False)
    assert (_host.project() / "tauri.conf.json").is_file()


def test_desktop_build_runs_levain_pack_bundle(tmp_path, monkeypatch):
    project = tmp_path / "app"
    project.mkdir()
    (project / "pyproject.toml").write_text(
        '[project]\nname = "notes"\nversion = "1.2.0"\n\n[tool.briochette]\napp = "notes.app:main"\n'
        'identifier = "com.example.notes"\nwindow = { title = "Notes" }\n'
    )
    (project / "notes").mkdir()
    (project / "notes" / "__init__.py").write_text("")
    (project / "notes" / "app.py").write_text("def main(): pass\n")
    python = fake_python(tmp_path / "py")
    host = tmp_path / "briochette_host"
    host.write_text("")
    ran = []
    monkeypatch.setattr(build, "_run", lambda args, **kw: ran.append((list(map(str, args)), kw)))
    out = build.desktop(project, tmp_path / "out", ["appimage", "deb"], host=host, python=python,
                        levain_pack="levain-pack", platform="linux")
    assert flags_of(ran)["--project"] == str(_host.project())
    assert (out / "app" / "app.json").exists()
    assert (out / "app" / "python" / "lib" / "python3.13" / "os.py").exists()
    args, kw = ran[-1]
    assert args[:2] == ["levain-pack", "bundle"]
    flags = dict(zip(args[2::2], args[3::2]))
    assert flags["--host"] == str(host) and flags["--host-name"] == "briochette_host"
    assert flags["--name"] == "notes" and flags["--version"] == "1.2.0"
    assert flags["--identifier"] == "com.example.notes" and flags["--bundles"] == "appimage,deb"
    assert flags["--resource"] == f"{out / 'app'}/=app/"
    assert json.loads(Path(flags["--config"]).read_text())["bundle"]["linux"]["deb"]["depends"] == ["libpython3.13"]
    # linuxdeploy finds libpython for the AppImage on the library path.
    assert str(python / "lib") in kw["env"]["LD_LIBRARY_PATH"]


@pytest.mark.skipif(not shutil.which("uv"), reason="needs uv")
def test_desktop_python_is_the_standalone_install_not_the_projects_venv(tmp_path, monkeypatch):
    project = tmp_path / "app"
    project.mkdir()
    (project / ".venv").mkdir()
    (project / ".venv" / "pyvenv.cfg").write_text("home = /nowhere\n")
    monkeypatch.chdir(project)
    root = build.desktop_python()
    assert not (root / "pyvenv.cfg").exists()
    stdlib = root / "Lib" if sys.platform == "win32" else root / "lib" / f"python{build.DESKTOP_PYTHON}"
    assert (stdlib / "os.py").is_file()
