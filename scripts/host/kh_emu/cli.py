"""kh-emu-run: turn this process into a confined emulator.

usage: kh-emu-run [options] <station> -- <emulator> <arguments>

It execs in place: the pid the launcher sees is the emulator's, its cgroup and
its log are the launcher's. docs/lab/ISOLATION.md is the guide.
"""

from __future__ import annotations

import argparse
import contextlib
import ctypes
import dataclasses
import errno
import fcntl
import json
import os
import re
import resource
import shutil
import socket
import struct
import sys
import time

from . import helpers, seccomp, view
from .plan import STATIONS, Plan, PlanError, build

_libc = ctypes.CDLL(None, use_errno=True)
_CAPBSET_DROP, _NO_NEW_PRIVS, _CAP_AMBIENT, _SET_NAME = 24, 38, 47, 15
_AMBIENT_CLEAR_ALL = 4
_TUNSETIFF, _TUNSETOWNER = 0x400454CA, 0x400454CC
_TAP_FLAGS = 0x0002 | 0x1000 | 0x4000  # IFF_TAP | IFF_NO_PI | IFF_VNET_HDR, as QEMU opens it


def parse(argv: list[str]) -> tuple[argparse.Namespace, list[str]]:
    if "--" not in argv:
        argv = [*argv, "--"]
    cut = argv.index("--")
    p = argparse.ArgumentParser(prog="kh-emu-run", description="start a station's emulator confined")
    p.add_argument("station")
    p.add_argument("--dir", help="the station directory (default: where -pidfile points, else the station's own)")
    p.add_argument("--slot", type=int, help="the station's slot: its uid is 400000 + slot (default: from SH_PORT)")
    p.add_argument("--work", action="store_true", help="show <dir>/emu, the emulator's to write, as the station dir")
    p.add_argument("--ro", action="append", default=[], metavar="PATH", help="also show PATH, read-only")
    p.add_argument("--rw", action="append", default=[], metavar="FILE", help="also show FILE, given to the emulator")
    p.add_argument("--scratch", action="append", default=[], metavar="FILE", help="show a fresh private copy of FILE")
    p.add_argument("--export", action="append", default=[], metavar="NAME", help="<dir>/NAME = what it makes there")
    p.add_argument("--forward", action="append", type=int, default=[], metavar="PORT", help="serve 127.0.0.1:PORT")
    p.add_argument("--dev", action="append", default=[], metavar="NODE", help="also give this device")
    p.add_argument("--env", action="append", default=[], metavar="NAME", help="also pass this variable")
    p.add_argument("--netns", default="", metavar="NAME", help="join this named network namespace")
    p.add_argument("--reach", action="append", type=int, default=[], metavar="PORT", help="let it dial 127.0.0.1:PORT")
    p.add_argument("--pty", action="store_true", help="give it pseudo-terminals of its own")
    p.add_argument("--stdin", action="store_true", help="keep the launcher's standard input")
    p.add_argument("--explain", action="store_true", help="print what it would get and exit")
    options = p.parse_args(argv[:cut])
    if not argv[cut + 1 :]:
        p.error("no emulator after --")
    return options, argv[cut + 1 :]


def slot_of(options: argparse.Namespace, directory: str) -> int:
    if options.slot is not None:
        return options.slot
    if os.environ.get("KH_EMU_SLOT"):
        return int(os.environ["KH_EMU_SLOT"])
    with contextlib.suppress(OSError), open(os.path.join(directory, "station.env")) as f:
        for line in f:
            if match := re.match(r"SH_PORT=\"?54(\d{3})\"?\s*$", line):
                return int(match[1])
    raise PlanError(f"no slot: {directory}/station.env has no SH_PORT=54nnn and no --slot was given")


def make_plan(options: argparse.Namespace, command: list[str]) -> Plan:
    if not re.fullmatch(r"[A-Za-z0-9_-]+", options.station):
        raise PlanError(f"bad station name {options.station!r}")
    found = shutil.which(command[0])
    if not found:
        raise PlanError(f"no emulator at {command[0]}")
    binary = os.path.realpath(found)
    directory = options.dir or os.path.join(STATIONS, options.station)
    if not options.dir and "-pidfile" in command[:-1]:
        directory = os.path.dirname(os.path.abspath(command[command.index("-pidfile") + 1]))
    directory = os.path.normpath(directory)
    plan = Plan(
        station=options.station,
        directory=directory,
        slot=slot_of(options, directory),
        argv=list(command),
        program=binary,
        ro=[os.path.abspath(p) for p in options.ro],
        rw=[os.path.abspath(p) for p in options.rw],
        scratch=[os.path.abspath(p) for p in options.scratch],
        devices=list(options.dev),
        ports=list(options.forward),
        exports=list(options.export),
        work=os.path.join(directory, "emu") if options.work else "",
        netns=options.netns,
        reach=list(options.reach),
        pty=options.pty,
        stdin=options.stdin,
    )
    if "/dev/net/tun" in plan.devices and not plan.netns:
        raise PlanError("--dev /dev/net/tun is for a tap in a --netns; QEMU's taps need no option")
    if plan.netns and (not re.fullmatch(r"[A-Za-z0-9_-]+", plan.netns) or plan.reach):
        raise PlanError("--netns takes a name from `ip netns`, and not with --reach")
    with open(binary, "rb") as f:
        has_seccomp = b"libseccomp.so" in f.read()
    build(plan, os.getcwd(), dict(os.environ), options.env, has_seccomp)
    plan.inet = plan.inet or bool(plan.ports or plan.reach or plan.netns)
    return plan


def open_tap(name: str, uid: int) -> int:
    if not os.path.exists(f"/sys/class/net/{name}/tun_flags"):
        raise PlanError(f"tap {name} does not exist: the launcher brings it up first")
    fd = os.open("/dev/net/tun", os.O_RDWR | os.O_CLOEXEC)
    request = struct.pack("16sH22x", name.encode(), _TAP_FLAGS)
    for attempt in range(50):
        try:
            fcntl.ioctl(fd, _TUNSETIFF, request)
            break
        except OSError as error:  # the station's previous emulator is still going down
            if error.errno != errno.EBUSY or attempt == 49:
                raise PlanError(f"tap {name}: {error.strerror}") from None
            time.sleep(0.1)
    # A stopped station's tap is nobody else's to open.
    fcntl.ioctl(fd, _TUNSETOWNER, uid)
    return fd


def listen_unix(path: str) -> int:
    with contextlib.suppress(FileNotFoundError):
        os.unlink(path)
    sock = socket.socket(socket.AF_UNIX)
    sock.bind(path)
    sock.listen(1)
    return sock.detach()


def listen_port(port: int) -> socket.socket:
    sock = socket.socket(socket.AF_INET)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    for attempt in range(50):
        try:
            sock.bind(("127.0.0.1", port))
            break
        except OSError as error:
            if error.errno != errno.EADDRINUSE or attempt == 49:
                raise PlanError(f"127.0.0.1:{port}: {error.strerror}") from None
            time.sleep(0.1)
    sock.listen(16)
    return sock


def open_fd(kind: str, name: str, uid: int) -> int:
    if kind == "tap":
        return open_tap(name, uid)
    if kind == "unix":
        return listen_unix(name)
    return os.open(name, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_NOFOLLOW, 0o644)


def loopback_up() -> None:
    with socket.socket(socket.AF_INET) as s:
        request = bytearray(struct.pack("16sH22x", b"lo", 0))
        fcntl.ioctl(s, 0x8913, request)  # SIOCGIFFLAGS
        flags = struct.unpack_from("H", request, 16)[0]
        fcntl.ioctl(s, 0x8914, struct.pack("16sH22x", b"lo", flags | 1))  # SIOCSIFFLAGS, IFF_UP


def isolate(plan: Plan) -> None:
    flags = os.CLONE_NEWNS | os.CLONE_NEWIPC | os.CLONE_NEWUTS | os.CLONE_NEWCGROUP
    if plan.netns:
        namespace = os.open(f"/run/netns/{plan.netns}", os.O_RDONLY | os.O_CLOEXEC)
        if os.path.sameopenfile(namespace, own := os.open("/proc/1/ns/net", os.O_RDONLY | os.O_CLOEXEC)):
            raise PlanError(f"--netns {plan.netns}: that is labhost's own network")
        os.setns(namespace, os.CLONE_NEWNET)
        os.close(namespace), os.close(own)
    else:
        flags |= os.CLONE_NEWNET
    os.unshare(flags)
    socket.sethostname("museum")
    loopback_up()


def prctl(option: int, *args: int) -> None:
    values = [ctypes.c_ulong(a) for a in (*args, 0, 0, 0, 0)[:4]]
    if _libc.prctl(option, *values):
        raise OSError(ctypes.get_errno(), f"prctl {option}")


def drop(uid: int, groups: list[int], rules: seccomp.Filter) -> None:
    """Become `uid` with nothing else, and check that it is so."""
    prctl(_CAP_AMBIENT, _AMBIENT_CLEAR_ALL)
    for cap in range(64):
        if _libc.prctl(_CAPBSET_DROP, ctypes.c_ulong(cap), 0, 0, 0) and ctypes.get_errno() != errno.EINVAL:
            raise OSError(ctypes.get_errno(), f"dropping capability {cap}")
    os.setgroups(groups)
    os.setresgid(uid, uid, uid)
    os.setresuid(uid, uid, uid)
    header = struct.pack("Ii", 0x20080522, 0)  # version 3, this process
    if _libc.syscall(126, header, bytes(24)):  # capset: inheritable goes too
        raise OSError(ctypes.get_errno(), "capset")
    prctl(_NO_NEW_PRIVS, 1)
    with open("/proc/self/status") as f:
        status = dict(line.rstrip("\n").split(":\t", 1) for line in f if ":\t" in line)
    held = [k for k in ("CapInh", "CapPrm", "CapEff", "CapBnd", "CapAmb") if int(status[k], 16)]
    if held or status["Uid"].split() != [str(uid)] * 4 or status["NoNewPrivs"] != "1":
        raise RuntimeError(f"still privileged: {held} uid {status['Uid']}")
    rules.load()


def keep_only(fds: list[int]) -> None:
    for name in os.listdir("/proc/self/fd"):
        with contextlib.suppress(OSError):
            if int(name) > 2:
                os.set_inheritable(int(name), int(name) in fds)


def start_relay(
    uid: int, pid: int, rules: seccomp.Filter, listeners: list[socket.socket], later: socket.socket | None = None
) -> None:
    """A relay in the network this process is in now; `later` brings listeners of another one."""
    pidfd = os.pidfd_open(pid)
    ours = [*listeners, *([later] if later else [])]
    if helpers.detach():
        try:
            keep = {pidfd, *(s.fileno() for s in ours)}
            for name in os.listdir("/proc/self/fd"):
                if int(name) > 2 and int(name) not in keep:
                    with contextlib.suppress(OSError):
                        os.close(int(name))
            name = ctypes.create_string_buffer(b"kh-emu-relay")
            _libc.prctl(_SET_NAME, name, 0, 0, 0)
            drop(uid, [], rules)
            if later:
                listeners = [socket.socket(fileno=fd) for fd in socket.recv_fds(later, 1, 16)[1]]
            if listeners:
                helpers.relay(pidfd, listeners)
        finally:
            os._exit(0)
    os.close(pidfd)
    for each in ours:
        each.close()


def start(plan: Plan) -> None:
    pid = os.getpid()
    os.umask(0o022)
    if plan.work:
        view.give_tree(plan.work, plan.uid)
    for name in plan.exports:
        with contextlib.suppress(FileNotFoundError):
            os.unlink(os.path.join(plan.directory, name))
    if plan.pidfile:
        with contextlib.suppress(FileNotFoundError):
            os.unlink(plan.pidfile)
    rules = seccomp.Filter(
        plan.inet,
        "/dev/kvm" in plan.devices,
        os.environ.get("KH_EMU_SECCOMP") == "log",
        tap="/dev/net/tun" in plan.devices,
        pty=plan.pty,
    )
    if (plan.pidfile or plan.exports) and helpers.detach():
        try:
            helpers.attend(pid, plan.program, plan.pidfile, plan.work, plan.directory, plan.exports, plan.uid)
        finally:
            os._exit(0)
    fds = [open_fd(kind, name, plan.uid) for kind, name in plan.fds]
    listeners = [listen_port(port) for port in dict.fromkeys(plan.ports)]
    if plan.reach:
        channel, theirs = socket.socketpair()
        start_relay(plan.relay_uid, pid, rules, [], theirs)
    isolate(plan)
    if plan.reach:
        inside = [listen_port(port) for port in dict.fromkeys(plan.reach)]
        socket.send_fds(channel, [b"x"], [s.fileno() for s in inside])
        for each in (*inside, channel):
            each.close()
    built = view.View(plan)
    built.build()
    groups = sorted({os.stat(device).st_gid for device in plan.devices} - {0})
    built.enter()
    if listeners:
        start_relay(plan.relay_uid, pid, rules, listeners)
    if not plan.stdin:
        os.dup2(os.open("/dev/null", os.O_RDONLY), 0)
    keep_only(fds)
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    argv = [re.sub(r"@FD(\d+)@", lambda m: str(fds[int(m[1])]), word) for word in plan.argv]
    drop(plan.uid, groups, rules)
    os.execve(plan.program, argv, plan.env)


def main(argv: list[str]) -> int:
    options, command = parse(argv)
    try:
        plan = make_plan(options, command)
        if options.explain:
            print(json.dumps({**dataclasses.asdict(plan), "uid": plan.uid}, indent=2))
            return 0
        if os.geteuid() != 0:
            raise PlanError("must be started as root (it gives root up)")
        start(plan)
    except (PlanError, OSError, RuntimeError, ValueError) as error:
        print(f"kh-emu-run: {options.station}: {error}", file=sys.stderr, flush=True)
        return 1
    return 0
