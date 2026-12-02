"""Phone features Qt has no API for: the share sheet, secrets, haptics,
biometrics and location. Each is a platform call to the host, waiting for
its reply; a call that fails raises RuntimeError with the host's reason.

Secrets also work on desktop (the system keychain); the rest need a phone.
Location and biometrics need the host built with their feature: list them
in ``[tool.briochette] features``.
"""

from briochette.core import _app

__all__ = [
    "share",
    "secret",
    "set_secret",
    "delete_secret",
    "vibrate",
    "impact",
    "notify_haptic",
    "selection_haptic",
    "authenticate",
    "biometric_status",
    "location",
]


def _call(name, args=None, timeout=None):
    app = _app()
    if app is None:
        raise RuntimeError("create a QApplication first")
    return app._call_sync(name, args or {}, timeout=timeout)


def share(text=None, url=None, title=None):
    """Opens the system share sheet with `text` and/or `url`."""
    args = {k: v for k, v in (("text", text), ("url", url), ("title", title)) if v is not None}
    _call("share.open", args)


def _secret_args(key, service, **more):
    args = {"key": key, **more}
    if service is not None:
        args["service"] = service
    return args


def secret(key, service=None):
    """The secret stored under `key`, or None. `service` defaults to the
    app's identifier."""
    return _call("secret.get", _secret_args(key, service))


def set_secret(key, value, service=None):
    _call("secret.set", _secret_args(key, service, value=value))


def delete_secret(key, service=None):
    _call("secret.delete", _secret_args(key, service))


def vibrate(ms=300):
    _call("haptics.vibrate", {"duration": ms})


def impact(style="medium"):
    """A tap: light, medium, heavy, soft or rigid."""
    _call("haptics.impact", {"style": style})


def notify_haptic(kind="success"):
    """success, warning or error."""
    _call("haptics.notification", {"kind": kind})


def selection_haptic():
    _call("haptics.selection")


def biometric_status():
    """``{"available": bool, "kind": "fingerprint"|"face"|"none", "error": str|None}``."""
    return _call("biometric.status")


def authenticate(reason, allow_passcode=False):
    """Asks for Face ID, Touch ID or a fingerprint: True if the user passed."""
    return bool(_call("biometric.authenticate", {"reason": reason, "allow_passcode": allow_passcode}))


def location(high_accuracy=False):
    """``{"latitude", "longitude", "accuracy", "altitude", "speed",
    "heading", "timestamp"}``; asks the user for permission first if needed."""
    return _call("location.current", {"high_accuracy": high_accuracy})
