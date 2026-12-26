"""What one emulator gets: a pure reading of its command line, no side effects.

QEMU needs nothing from the launcher: every host resource it opens by name (tap,
listening sockets, log files) becomes an open descriptor, and every disk becomes
one entry of the private file view. The launcher text stays ordinary QEMU.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field

from . import qcow2

STATIONS = "/data/vms/streamhost/stations"
# Where media may live. Only files and directories BELOW these are ever added to
# the view because a command line names them; anything else needs --ro / --rw.
MEDIA_ROOTS = (
    "/data/vms/streamhost/assets",
    "/data/vms/streamhost/firmware",
    STATIONS,
    "/data/vms/walkin",
    "/data/vms/sandbox",
    "/data/gallery-guests",
    "/data/isos",
    "/opt",
)
UID_BASE = 400000  # emulator uid = UID_BASE + slot; the port relay's is 1024 above
RELAY_OFFSET = 1024
SLOT_MAX = 1023

QEMU_SANDBOX = "on,obsolete=deny,elevateprivileges=deny,spawn=deny,resourcecontrol=deny"
_REFUSED = {"-virtfs", "-fsdev", "-daemonize", "-runas", "-chroot", "-run-with", "-D", "-add-fd", "-vnc", "-spice"}
_ENV_OK = re.compile(r"^(SH_DBUS_UPDATE_MS|LANG|LC_[A-Z]+|TZ|PREP_TB_FREQ|(KH|MAME|VICE|SDL|QEMU)_[A-Z0-9_]+)$")
_ENV_NEVER = re.compile(r"SECRET|TOKEN|PASSW|PRIVATE|CREDENTIAL|TICKET|^KH_EMU_")


class PlanError(ValueError):
    """A command line the runner will not start."""


@dataclass
class Plan:
    station: str
    directory: str
    slot: int
    argv: list[str]  # argv[0] as the launcher wrote it: tools match command lines
    program: str = ""  # the emulator's resolved path
    ro: list[str] = field(default_factory=list)
    rw: list[str] = field(default_factory=list)
    scratch: list[str] = field(default_factory=list)
    devices: list[str] = field(default_factory=list)
    # (kind, name) in descriptor order; argv holds "@FD<n>@" where the number goes
    fds: list[tuple[str, str]] = field(default_factory=list)
    ports: list[int] = field(default_factory=list)
    env: dict[str, str] = field(default_factory=dict)
    exports: list[str] = field(default_factory=list)
    pidfile: str = ""
    work: str = ""
    netns: str = ""  # a named network namespace to join instead of an empty one
    reach: list[int] = field(default_factory=list)  # labhost loopback ports it may dial
    pty: bool = False
    stdin: bool = False
    inet: bool = False

    @property
    def uid(self) -> int:
        return UID_BASE + self.slot

    @property
    def relay_uid(self) -> int:
        return self.uid + RELAY_OFFSET

    def fd(self, kind: str, name: str) -> str:
        self.fds.append((kind, name))
        return f"@FD{len(self.fds) - 1}@"


def _split(value: str) -> list[str]:
    """QEMU's own option splitting: `,` separates, `,,` is a literal comma."""
    return [part.replace("\0", ",") for part in value.replace(",,", "\0").split(",")]


def _options(parts: list[str]) -> dict[str, str]:
    out: dict[str, str] = {}
    for part in parts:
        key, eq, val = part.partition("=")
        if not eq:  # the short forms: server, nowait, ...
            key, val = ("wait", "off") if part == "nowait" else (part, "on")
        out[key] = val
    return out


def _join(options: dict[str, str]) -> str:
    return ",".join(f"{k}={v.replace(',', ',,')}" for k, v in options.items())


class _Qemu:
    def __init__(self, plan: Plan, cwd: str) -> None:
        self.plan, self.cwd, self.out, self.count = plan, cwd, [plan.argv[0]], 0
        self.kvm = self.lit = False

    def path(self, name: str) -> str:
        return os.path.normpath(os.path.join(self.cwd, name))

    def port(self, host: str, port: str) -> None:
        if host not in {"", "127.0.0.1", "localhost"} or not port.isdigit():
            raise PlanError(f"only a fixed port on 127.0.0.1 can be served, not {host}:{port}")
        self.plan.ports.append(int(port))
        self.plan.inet = True

    def socket(self, options: dict[str, str]) -> dict[str, str]:
        """The host end of a socket chardev, as options that need no path."""
        if options.get("server") != "on":
            raise PlanError(f"chardev {options.get('id', '?')}: a confined emulator does not dial out")
        if "path" in options:
            path = self.path(options.pop("path"))
            return {**options, "fd": self.plan.fd("unix", path)}
        self.port(options.get("host", ""), options.get("port", ""))
        return options

    def stream(self, flag: str, value: str) -> list[str]:
        """-qmp / -monitor / -serial / -parallel / -gdb with a host end in it."""
        kind, _, rest = value.partition(":")
        if kind == "file":
            return [flag, f"file:{self.logfile(rest)}"]
        if kind not in {"unix", "tcp"}:
            if kind in {"pipe", "udp", "telnet", "websocket"} or value.startswith("/dev/"):
                raise PlanError(f"{flag} {value}: not available to a confined emulator")
            return [flag, value]
        head, *tail = _split(rest)
        options = _options(tail)
        if kind == "unix":
            options["path"] = head
        else:
            options["host"], _, options["port"] = head.rpartition(":")
            options["host"] = options["host"] or "127.0.0.1"
        ident = f"khemu{self.count}"
        self.count += 1
        chardev = ["-chardev", "socket," + _join({"id": ident, **self.socket(dict(options))})]
        if flag in {"-qmp", "-monitor"}:
            own = [*chardev, "-mon", f"chardev={ident},mode={'control' if flag == '-qmp' else 'readline'}"]
            return own + (self.lamps(options["path"]) if flag == "-qmp" and "path" in options else [])
        return [*chardev, flag, f"chardev:{ident}"]

    def lamps(self, qmp: str) -> list[str]:
        """A second monitor beside the first: streamhost reads the drives' lamps there
        (lamps.rs) and leaves the station's own monitor, which serves one client, free."""
        if self.lit:
            return []
        self.lit = True
        fd = self.plan.fd("unix", os.path.join(os.path.dirname(self.path(qmp)), "lamps.sock"))
        chardev = f"socket,id=khemu-lamps,server=on,wait=off,fd={fd}"
        return ["-chardev", chardev, "-mon", "chardev=khemu-lamps,mode=control"]

    def logfile(self, name: str) -> str:
        fd = self.plan.fd("log", self.path(name))
        number = len(self.plan.fds)
        self.out += ["-add-fd", f"fd={fd},set={number}"]
        return f"/dev/fdset/{number}"

    def chardev(self, value: str) -> str:
        backend, *rest = _split(value)
        options = _options(rest)
        if backend == "socket":
            return "socket," + _join(self.socket(options))
        if backend == "file":
            options["path"] = self.logfile(options["path"])
            return "file," + _join(options)
        if backend in {"pipe", "serial", "parallel", "udp", "pty", "tty", "parport"}:
            raise PlanError(f"-chardev {backend}: not available to a confined emulator")
        return value

    def disk(self, name: str, writable: bool) -> str:
        path = self.path(name)
        (self.plan.rw if writable else self.plan.ro).append(path)
        self.plan.ro += qcow2.chain(path, MEDIA_ROOTS)
        return path

    def drive(self, value: str) -> str:
        options = _options(_split(value))
        name = options.get("file", "")
        if not name:
            return value
        if re.match(r"^[A-Za-z][\w+.-]*:", name):
            raise PlanError(f"-drive file={name}: only plain files")
        readonly = options.get("readonly") == "on" or options.get("snapshot") == "on"
        options["file"] = self.disk(name, not readonly and options.get("media") != "cdrom")
        return _join(options)

    def net(self, value: str) -> str:
        parts = _split(value)
        kind = parts[0].removeprefix("type=")
        if kind == "tap":
            options = _options(parts[1:])
            ifname = options.pop("ifname", "")
            if not ifname:
                raise PlanError(f"{value}: a tap backend must name its interface")
            for key in ("script", "downscript"):
                options.pop(key, None)
            return "tap," + _join({**options, "fd": self.plan.fd("tap", ifname)})
        if kind == "user":
            self.plan.inet = True
            if "restrict=on" not in parts and not self.plan.reach:  # with --reach: that port and nothing else
                raise PlanError(f"{value}: user networking without restrict=on")
            for part in parts:
                key, _, rule = part.partition("=")
                if key == "guestfwd":
                    raise PlanError("guestfwd= starts a program or dials out; not available to a confined emulator")
                if key == "hostfwd":
                    match = re.match(r"^tcp:([^:]*):(\d+)-", rule)
                    if not match:
                        raise PlanError(f"hostfwd={rule}: only tcp:127.0.0.1:<port>-")
                    self.port(match[1], match[2])
        elif kind not in {"nic", "none", "hubport"}:
            raise PlanError(f"network backend {kind!r}: not available to a confined emulator")
        return value

    def run(self) -> None:
        args = self.plan.argv[1:]
        i = 0
        while i < len(args):
            flag = args[i]
            if flag.startswith("--"):
                flag = flag[1:]
            value = args[i + 1] if i + 1 < len(args) and not args[i + 1].startswith("-") else None
            i += 1 if value is None else 2
            if flag in _REFUSED:
                raise PlanError(f"{flag}: not available to a confined emulator")
            if value is None:
                self.kvm |= flag == "-enable-kvm"
                self.out.append(flag)
                continue
            self.option(flag, value)
        if self.kvm:
            self.plan.devices.append("/dev/kvm")
        self.plan.argv = self.out

    def option(self, flag: str, value: str) -> None:
        out: list[str]
        if flag == "-pidfile":
            self.plan.pidfile = self.path(value)
            return
        if flag in {"-qmp", "-monitor", "-serial", "-parallel", "-gdb"}:
            out = self.stream(flag, value)
        elif flag == "-chardev":
            out = [flag, self.chardev(value)]
        elif flag == "-drive":
            out = [flag, self.drive(value)]
        elif flag in {"-hda", "-hdb", "-hdc", "-hdd", "-fda", "-fdb", "-mtdblock", "-sd", "-pflash"}:
            out = [flag, self.disk(value, True)]
        elif flag == "-cdrom":
            out = [flag, self.disk(value, False)]
        elif flag in {"-netdev", "-nic", "-net"}:
            out = [flag, self.net(value)]
        elif flag == "-blockdev":
            raise PlanError("-blockdev: use -drive")
        else:
            if flag in {"-accel", "-machine", "-M"}:
                self.kvm |= bool(re.search(r"(^|[,=:])kvm\b", value))
            out = [flag, value]
        self.out += out


def named_media(argv: list[str], have: set[str], outside: str = "") -> list[str]:
    """Media the command line names and nothing provides yet; none of it inside `outside`."""
    found = []
    for word in argv:
        for piece in re.split(r"[,=;:]", word):
            if not piece.startswith("/") or piece in have:
                continue
            path = os.path.normpath(piece)
            if outside and path.startswith(outside + "/"):
                continue
            if any(path.startswith(root + "/") for root in MEDIA_ROOTS) and os.path.exists(path):
                have.add(path)
                found.append(path)
    return found


def program_dirs(binary: str) -> list[str]:
    """What an emulator outside /usr needs to see of its own installation."""
    if binary.startswith("/usr/") and not binary.startswith("/usr/local/"):
        return []
    if binary.startswith("/opt/"):
        return ["/".join(binary.split("/")[:3])]
    return [os.path.dirname(binary)] if not binary.startswith("/usr/local/") else [binary]


def build(plan: Plan, cwd: str, environ: dict[str, str], extra_env: list[str], qemu_seccomp: bool = True) -> Plan:
    """Complete `plan` in place from its argv and the launcher's environment."""
    if not 0 < plan.slot <= SLOT_MAX:
        raise PlanError(f"slot {plan.slot} is outside 1..{SLOT_MAX}")
    binary = plan.program = plan.program or plan.argv[0]
    if os.path.basename(binary).startswith("qemu-system"):
        _Qemu(plan, cwd).run()
        if qemu_seccomp and "-sandbox" not in plan.argv:
            plan.argv += ["-sandbox", QEMU_SANDBOX]
    # The station directory itself is never added for being named: it holds the
    # scripts and settings root uses. The view has its own directory there.
    have = {*plan.ro, *plan.rw, *plan.scratch, *plan.exports, plan.directory}
    plan.ro += program_dirs(binary) + named_media(plan.argv[1:], have, plan.directory if plan.work else "")
    plan.ro = [p for p in dict.fromkeys(plan.ro) if p not in plan.rw and p not in plan.scratch]
    plan.rw = list(dict.fromkeys(plan.rw))
    plan.env = {k: v for k, v in environ.items() if k in extra_env or (_ENV_OK.match(k) and not _ENV_NEVER.search(k))}
    plan.env.setdefault("HOME", "/tmp")
    plan.env["PATH"] = "/usr/bin:/bin"
    return plan
