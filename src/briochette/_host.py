"""Where the prebuilt host is: ``BRIOCHETTE_HOST``, else the one a platform
wheel of briochette carries in ``briochette/_bin``. A desktop build with it
needs no Rust."""

import os
import sys
from pathlib import Path

NAME = "briochette_host" + (".exe" if sys.platform == "win32" else "")
PACKAGED = Path(__file__).parent / "_bin" / NAME
# The host's Tauri project (tauri.conf.json, icons), which the bundler reads.
PACKAGED_PROJECT = Path(__file__).parent / "_bin" / "project"
SOURCE_PROJECT = Path(__file__).resolve().parents[2] / "host" / "briochette_host"


def path():
    if env := os.environ.get("BRIOCHETTE_HOST"):
        return Path(env)
    if PACKAGED.is_file():
        if sys.platform != "win32" and not os.access(PACKAGED, os.X_OK):
            # Some installers drop the mode a wheel's zip records.
            PACKAGED.chmod(PACKAGED.stat().st_mode | 0o111)
        return PACKAGED
    raise FileNotFoundError(
        "no prebuilt host: install a platform wheel of briochette, or build host/briochette_host "
        "and set BRIOCHETTE_HOST to it"
    )


def project():
    """The host's Tauri project: ``BRIOCHETTE_HOST_PROJECT``, the copy a
    platform wheel carries, or the source checkout's."""
    if env := os.environ.get("BRIOCHETTE_HOST_PROJECT"):
        return Path(env)
    for candidate in (PACKAGED_PROJECT, SOURCE_PROJECT):
        if (candidate / "tauri.conf.json").is_file():
            return candidate
    raise FileNotFoundError("no host project: set BRIOCHETTE_HOST_PROJECT to host/briochette_host")
