"""Guest containment: no station launcher may give its guest open user networking.

QEMU's user-mode network runs inside labhost's own network namespace, and QEMU
adds one by itself when a command line names no network at all. So both the open
form and the silent form are refused here:

* every user-mode backend carries `restrict=on` (a `hostfwd=` still works);
* every QEMU command line names its network, or passes `-nodefaults`. The
  explicit spelling of QEMU's default NIC is `-net nic -net user,restrict=on`:
  same model, address and MAC, so an existing golden still loads;
* the one other form is `kh-emu-run --reach PORT` in front of the QEMU: its
  namespace is empty but for that port of labhost's loopback. That is a
  deliberate opening, so it is listed below with its reason, and its backend says
  `ipv6=off` like the opening itself. A `guestfwd=` is refused;
* QEMU's own control and console ports (`-monitor`, `-qmp`, `-serial`, `-gdb`,
  a socket chardev, `-vnc`) are unix sockets, a VNC port and a `hostfwd=` name
  127.0.0.1;
* FS-UAE opens real host sockets for its guest (bsdsocket.library, the slirp
  A2065), so its launchers start it in a network namespace.

Read from every shell script in streamhost/stations (launchers, setup and bake
scripts alike) and from the QEMU arguments in the registry rows (the generic
emitter builds launchers out of those).
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from .constants import REPO
from .validate_schema import fail

# station id -> why its guest needs an open user-mode network. Keep it empty.
OPEN_USER_NET: dict[str, str] = {}

# station id -> why its guest may dial a port of labhost's loopback, and which.
REACH: dict[str, str] = {
    "openvms": "the OpenVMS guest is an X client; it may dial its DECwindows bridge VM's X server and nothing else",
}

_USER_NET = re.compile(
    r"""(?:-netdev|-nic|-net|netdev_add)[\s="']+(?:type=)?user\b(?P<opts>[^\s\\"']*(?:"[^"\s]*"[^\s\\"']*)*)"""
)
_NET_FLAG = re.compile(r"(?:^|[\s\"'(])(?:-netdev|-nic|-net|-nodefaults)(?=[\s\"'=)]|$)")
# A control or console channel on a TCP or UDP port instead of a unix socket.
_CONTROL_PORT = re.compile(r"(?:^|\s)-(?:monitor|qmp|serial|gdb)\s+[\"']?(?:chardev:)?(?:tcp|telnet|websocket|udp):\S*")
_CHARDEV_PORT = re.compile(r"(?:^|\s)-chardev\s+[\"']?(?:socket|udp),(?=\S*\bport=)\S*")
_VNC_PORT = re.compile(r"""(?:^|\s)(?:-vnc\s+|-display\s+vnc=)(?!["']?(?:unix:|none\b|127\.0\.0\.1:|localhost:))\S+""")
_HOSTFWD = re.compile(r"hostfwd=(?:tcp|udp)?:(?!127\.0\.0\.1:)[^\s,]*")
_QMP_FLAG = re.compile(r"(?:^|\s)-qmp\s")
_VAR = re.compile(r"\$\{?([A-Za-z_][A-Za-z0-9_]*)")
_REACH = re.compile(r"\bkh-emu-run\s(?:\S+\s+)*?--reach\s")
RULE = "docs/lab/OPERATING-RULES.md §4"


def _commands(text: str) -> list[str]:
    """Shell text as logical lines: comments dropped, continuations joined."""
    kept = "\n".join(line for line in text.splitlines() if not line.lstrip().startswith("#"))
    return re.sub(r"\\\n", " ", kept).splitlines()


def open_user_nets(text: str) -> list[str]:
    """Every user-mode network in `text` that lacks restrict=on."""
    found = []
    for match in _USER_NET.finditer(text):
        options = match["opts"].replace('"', "").split(",")
        if "restrict=on" not in options:
            found.append(match[0].strip())
    return found


def _confined_net(command: str) -> bool:
    """An unrestricted backend that ends in the runner's empty namespace."""
    return bool(_REACH.search(command)) and all("ipv6=off" in m["opts"] for m in _USER_NET.finditer(command))


def argument_problems(text: str) -> list[str]:
    """What is wrong with the networks and ports named in a run of QEMU arguments."""
    open_nets = [net for line in text.splitlines() if not _confined_net(line) for net in open_user_nets(line)]
    problems = [f"open user-mode network `{net}`: add restrict=on" for net in open_nets]
    if "guestfwd=" in text:
        problems.append("guestfwd= dials out of labhost's own network: use `kh-emu-run --reach`")
    for pattern in (_CONTROL_PORT, _CHARDEV_PORT):
        problems += [f"QEMU control port `{m[0].strip()}`: use a unix socket" for m in pattern.finditer(text)]
    problems += [f"`{m[0].strip()}` is not bound to 127.0.0.1" for m in _VNC_PORT.finditer(text)]
    problems += [f"`{m[0]}` is not bound to 127.0.0.1" for m in _HOSTFWD.finditer(text)]
    return problems


def _names_network(command: str, commands: list[str]) -> bool:
    if _NET_FLAG.search(command):
        return True
    # NETDEV="-netdev ..." or ARGS=(... -nic none) spliced in by name.
    for name in set(_VAR.findall(command)):
        assigned = re.compile(rf"(?:^|\s){name}\+?=")
        if any(assigned.search(line) and _NET_FLAG.search(line) for line in commands):
            return True
    return False


def launcher_problems(text: str) -> list[str]:
    """What is wrong with the networking of one launcher script."""
    commands = _commands(text)
    problems = argument_problems("\n".join(commands))
    for command in commands:
        if _QMP_FLAG.search(command) and not _names_network(command, commands):
            problems.append(
                "a QEMU command line names no network, so QEMU adds an open default NIC: "
                "pass `-net nic -net user,restrict=on` (same device) or `-nic none`"
            )
    return problems


def fsuae_problems(text: str) -> list[str]:
    """FS-UAE command lines that would run in labhost's own network namespace."""
    caged = ("unshare --net", "ip netns exec", "kh-emu-run ")
    commands = _commands(text)
    wrappers = {line.split("=")[0].strip() for line in commands if any(cage in line for cage in caged) and "=(" in line}
    return [
        "FS-UAE runs in labhost's own network namespace: start it through `kh-emu-run`"
        for command in commands
        if "--amiga_model" in command
        and not any(cage in command for cage in caged)
        and not wrappers & set(_VAR.findall(command))
    ]


def _qemu_strings(value: Any) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        return [text for item in value.values() for text in _qemu_strings(item)]
    if isinstance(value, list):
        return [text for item in value for text in _qemu_strings(item)]
    return []


def validate_net(rows: list[dict[str, Any]], errors: list[str], stations: Path | None = None) -> None:
    root = stations or REPO / "streamhost/stations"
    for path in sorted(root.glob("*/*.sh")):
        station, text = path.parent.name, path.read_text()
        label = f"streamhost/stations/{station}/{path.name}"
        if station not in OPEN_USER_NET:
            errors.extend(f"{label}: {problem} ({RULE})" for problem in launcher_problems(text))
        if any(_REACH.search(command) for command in _commands(text)) and station not in REACH:
            errors.append(f"{label}: --reach gives a guest a port of labhost: list it in validate_net.REACH ({RULE})")
    for path in sorted(root.glob("*/x11-runtime.sh")):
        label = f"streamhost/stations/{path.parent.name}/{path.name}"
        errors.extend(f"{label}: {problem} ({RULE})" for problem in fsuae_problems(path.read_text()))
    for row in rows:
        if row["id"] in OPEN_USER_NET:
            continue
        for problem in argument_problems("\n".join(_qemu_strings((row.get("runtime") or {}).get("qemu")))):
            fail(errors, row, f"runtime.qemu: {problem} ({RULE})")
