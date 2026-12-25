"""Emulator isolation: a station's emulator never runs as labhost's root.

Three forms pass (docs/lab/ISOLATION.md):

* the launcher starts it through `kh-emu-run`; for the generic emitter that is
  `--isolated` in runtime.qemu.emitArgs, for the shared MAME and VICE launchers
  `SH_EMU_ISOLATION=1` in the station.env.fixture (the registry row never reaches
  the box);
* the launcher starts a systemd-nspawn container with `--private-users`;
* the station has its own unprivileged unit or launcher, listed in OWN_UNIT.

Stations being moved are listed in registry/local.isolation-pending.txt, a
box-local file like registry/local.env. That list only shrinks: a new station is
not added, and a converted one must leave it. Without the file nothing is checked.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from .constants import REPO
from .validate_schema import fail

GUIDE = "docs/lab/ISOLATION.md"
PENDING = REPO / "registry/local.isolation-pending.txt"

# station id -> what gives its emulator an unprivileged user.
OWN_UNIT: dict[str, str] = {
    "hpm477": "streamhost/stations/hpm477/qemu-streamhost.sh starts a DynamicUser= unit",
    "nextstep": "a criu restore into its own user, jail, network and filter; its launcher refuses a process with more",
}

_RUNNER = re.compile(r"(?:^|[\s;&|(])(?:\S*/)?kh-emu-run\s(?:[^\n]*\s)?--(?=\s|$)", re.M)
# A launcher line that starts QEMU itself: by name, by path or through a *QEMU variable.
_DIRECT = re.compile(r'^(\s*nohup (?:env \S+=\S+ )?)(?=[^\s"]*qemu-system|"\$\{?\w*QEMU)', re.M)
_NSPAWN = re.compile(r"systemd-nspawn\b")
_SHARED = ("mame-native/", "vice-native/", "fsuae-native/")


def pending(path: Path = PENDING) -> set[str]:
    if not path.is_file():
        return set()
    return {line.strip() for line in path.read_text().splitlines() if line.strip() and not line.startswith("#")}


def isolated(row: dict[str, Any], repo: Path = REPO) -> bool:
    runtime = row.get("runtime") or {}
    qemu, x11 = runtime.get("qemu") or {}, runtime.get("x11") or {}
    if row["id"] in OWN_UNIT:
        return True
    if qemu.get("mode") == "generic":
        return "--isolated" in (qemu.get("emitArgs") or [])
    launcher = qemu.get("launcher") or x11.get("launcher") or ""
    if any(f"/{name}" in launcher for name in _SHARED):
        return (row.get("_fixtureEnv") or {}).get("SH_EMU_ISOLATION") == "1"
    path = repo / launcher
    if not launcher or not path.is_file():
        return False
    lines = [line for line in path.read_text().splitlines() if not line.lstrip().startswith("#")]
    text = re.sub(r"\\\n", " ", "\n".join(lines))
    return bool(_RUNNER.search(text)) or bool(_NSPAWN.search(text) and "--private-users" in text)


def isolate(row: dict[str, Any], launcher_text: str) -> str:
    """Put a freshly copied row (changed in place) and its launcher on the runner."""
    emit_args = ((row.get("runtime") or {}).get("qemu") or {}).get("emitArgs") or []
    if ((row.get("runtime") or {}).get("qemu") or {}).get("mode") == "generic" and "--isolated" not in emit_args:
        emit_args.insert(emit_args.index("--tile") + 2, "--isolated")
    return _DIRECT.sub(rf"\1kh-emu-run {row['id']} -- ", launcher_text)


def isolate_fixture(row: dict[str, Any], fixture_text: str) -> str:
    """The same for a station on a shared launcher, whose switch is an env line."""
    launcher = ((row.get("runtime") or {}).get("x11") or {}).get("launcher") or ""
    if not any(f"/{name}" in launcher for name in _SHARED) or "\nSH_EMU_ISOLATION=" in f"\n{fixture_text}":
        return fixture_text
    return (
        fixture_text.rstrip("\n")
        + "\n# The emulator runs as its own user (docs/lab/ISOLATION.md).\nSH_EMU_ISOLATION=1\n"
    )


def validate_isolation(
    rows: list[dict[str, Any]], errors: list[str], repo: Path = REPO, waiting: set[str] | None = None
) -> None:
    if waiting is None and not PENDING.is_file():
        return
    left = pending() if waiting is None else waiting
    stations = {row["id"]: row for row in rows if row.get("runtime")}
    for ident, row in stations.items():
        done = isolated(row, repo)
        if not done and ident not in left:
            fail(errors, row, f"its emulator would run as root: start it through kh-emu-run ({GUIDE})")
        if done and ident in left:
            fail(errors, row, f"it is isolated now: remove it from registry/{PENDING.name}")
    errors.extend(
        f"registry/{PENDING.name}: {ident} is not a station with an emulator" for ident in sorted(left - set(stations))
    )
