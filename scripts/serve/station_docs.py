"""What a station's daemon publishes about itself: its certificate hash and its
signaling document, read from the station's own directory.

Two processes read them: the serving process when it runs alone (tests, a
development copy), and `ops_server.py` when the plane is split in two. One
reader, so both refuse the same things: a link, a file of an unreasonable size,
and a certificate hash that is not one.
"""

from __future__ import annotations

import json
import os
import re
import stat
from pathlib import Path

_MAX_BYTES = 64 * 1024
_CERT_HASH = re.compile(r"[A-Za-z0-9+/=_-]{8,128}")


def _read(path: Path) -> str:
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC)
    with os.fdopen(fd, "rb") as fh:
        info = os.fstat(fh.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_size > _MAX_BYTES:
            raise OSError(f"not a small regular file: {path}")
        return fh.read(_MAX_BYTES).decode("utf-8")


def read(hashfile) -> dict:
    """`{"certHash": str, "signaling": dict | None}`; raises when there is no
    certificate hash yet. The signaling document is optional: a station that has
    not published one is served under its endpoint name."""
    hashfile = Path(hashfile)
    cert_hash = _read(hashfile).strip()
    if not _CERT_HASH.fullmatch(cert_hash):
        raise ValueError("no certificate hash in the station's file")
    try:
        signaling = json.loads(_read(hashfile.with_name("signaling.json")))
    except (OSError, ValueError):
        signaling = None
    return {"certHash": cert_hash, "signaling": signaling if isinstance(signaling, dict) else None}
