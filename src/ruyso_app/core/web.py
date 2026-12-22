"""
Data from a web address: downloaded once, then read like a file.

A loader whose path is a URL reads a **saved copy** of it (one file per
URL under :data:`DOWNLOAD_DIR`). Loaders run on every automatic run, so
fetching each time would hit the server after every edit, and fail as
soon as the machine is offline. The copy is replaced only when asked:
:func:`forget` (the Options panel's *Download again*, and Force Full Run).

HTTPS is checked against certifi's certificate list rather than the
system's: the python.org macOS build, and any frozen app, has no system
list Python can read, so every HTTPS download failed with
``CERTIFICATE_VERIFY_FAILED``.

Standard library + certifi only; nothing here may import a GUI toolkit.
"""

from __future__ import annotations

import hashlib
import os
import re
import tempfile
from pathlib import Path
from urllib.parse import urlparse

DOWNLOAD_DIR = Path.home() / ".ruyso_app" / "downloads"
TIMEOUT_S = 60


def is_url(text: object) -> bool:
    return isinstance(text, str) and text.strip().lower().startswith(("http://", "https://"))


def copy_path(url: str) -> Path:
    """Where ``url``'s saved copy lives, downloaded or not.

    Keeps the address's extension (``.csv``, ``.geojson``, ...) when it
    has one: some readers choose their format by it."""
    url = url.strip()
    suffix = Path(urlparse(url).path).suffix
    if not re.fullmatch(r"\.[A-Za-z0-9]{1,8}", suffix):
        suffix = ""
    return DOWNLOAD_DIR / (hashlib.sha256(url.encode()).hexdigest()[:20] + suffix)


def fetch(url: str) -> Path:
    """The saved copy of ``url``, downloading it first if there is none."""
    url = url.strip()
    path = copy_path(url)
    if path.exists():
        return path

    import ssl
    import urllib.request

    import certifi

    from ruyso_app import __version__

    context = ssl.create_default_context(cafile=certifi.where())
    request = urllib.request.Request(url, headers={"User-Agent": f"Ruyso/{__version__}"})
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_S, context=context) as response:
            # Written beside the copy and renamed into place: a run that is
            # stopped mid-download must not leave half a file to be reused.
            fd, tmp = tempfile.mkstemp(dir=path.parent, suffix=".part")
            with os.fdopen(fd, "wb") as out:
                while chunk := response.read(1 << 20):
                    out.write(chunk)
        os.replace(tmp, path)
    except Exception as exc:  # noqa: BLE001 - one plain sentence for the Problems panel
        if "tmp" in locals():
            Path(tmp).unlink(missing_ok=True)
        reason = getattr(exc, "reason", None) or exc
        if getattr(exc, "code", None):  # an HTTP error: the server answered "no"
            reason = f"HTTP {exc.code} {reason}"
        raise ConnectionError(
            f"Could not download from {urlparse(url).netloc or url}: {reason}"
        ) from exc
    return path


def local_path(path_or_url: str) -> str:
    """A file path unchanged; a URL as the path of its saved copy."""
    return str(fetch(path_or_url)) if is_url(path_or_url) else path_or_url


def forget(url: str) -> None:
    """Drop ``url``'s saved copy, so the next run downloads it again."""
    if is_url(url):
        copy_path(url).unlink(missing_ok=True)
