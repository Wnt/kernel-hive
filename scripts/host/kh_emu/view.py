"""The private file view: what exists for the emulator, built on an empty tmpfs."""

from __future__ import annotations

import contextlib
import ctypes
import os
import signal
import stat
import struct

from .plan import Plan, PlanError

_libc = ctypes.CDLL(None, use_errno=True)
RDONLY, NOSUID, NODEV, NOEXEC, IDMAP = 1, 2, 4, 8, 0x100000  # MS_* and MOUNT_ATTR_* agree on the first four
REMOUNT, BIND, PRIVATE, REC = 32, 4096, 1 << 18, 16384
_OPEN_TREE, _MOVE_MOUNT, _MOUNT_SETATTR, _PIVOT_ROOT = 428, 429, 442, 155
_AT_FDCWD, _AT_EMPTY_PATH = -100, 0x1000
MNT_DETACH = 2
STAGE = "/run/kh-emu"
TMP_SIZE = "256m"
_ETC = ("ld.so.cache", "ld.so.conf", "ld.so.conf.d", "alternatives", "fonts", "localtime", "host.conf")
_DEV = ("null", "zero", "full", "random", "urandom")


def mount(source: str, target: str, kind: str = "", flags: int = 0, data: str = "") -> None:
    if _libc.mount(source.encode(), target.encode(), kind.encode() or None, ctypes.c_ulong(flags), data.encode()):
        number = ctypes.get_errno()
        raise OSError(number, f"mount {source} on {target}: {os.strerror(number)}")


def _call(what: str, number: int, *args: object) -> int:
    result = _libc.syscall(number, *args)
    if result < 0:
        error = ctypes.get_errno()
        raise OSError(error, f"{what}: {os.strerror(error)}")
    return result


def user_map(disk_ids: tuple[int, int], uid: int) -> int:
    """A user namespace that says: on disk `disk_ids` (uid, gid), in this mount `uid`."""
    asleep, awake = os.pipe()
    child = os.fork()
    if not child:
        try:
            os.unshare(os.CLONE_NEWUSER)
            os.write(awake, b"x")
            signal.pause()
        finally:
            os._exit(1)
    os.close(awake)
    try:
        if os.read(asleep, 1) != b"x":
            raise OSError("no user namespace for the file view")
        for name, disk in zip(("uid_map", "gid_map"), disk_ids):
            with open(f"/proc/{child}/{name}", "w") as f:
                f.write(f"{disk} {uid} 1")
        return os.open(f"/proc/{child}/ns/user", os.O_RDONLY | os.O_CLOEXEC)
    finally:
        os.close(asleep)
        os.kill(child, signal.SIGKILL)
        os.waitpid(child, 0)


class View:
    def __init__(self, plan: Plan) -> None:
        self.plan, self.root = plan, STAGE
        self.maps: dict[tuple[int, int], int] = {}

    def at(self, path: str) -> str:
        return self.root + path

    def _target(self, path: str, directory: bool) -> str:
        target = self.at(path)
        if os.path.lexists(target):
            return target
        if directory:
            os.makedirs(target, exist_ok=True)
        else:
            os.makedirs(os.path.dirname(target), exist_ok=True)
            os.close(os.open(target, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644))
        return target

    def bind(self, source: str, path: str, flags: int, own: bool = False) -> None:
        """Show `source` at `path`. `own`: as the emulator's file, whoever owns it on disk.

        Nothing on disk changes owner or mode, so root's tools, backups and an
        unconfined start of the same station keep working on the same files.
        """
        info = os.stat(source)
        target = self._target(path, stat.S_ISDIR(info.st_mode))
        tree = _call(f"open {source}", _OPEN_TREE, _AT_FDCWD, source.encode(), 1 | os.O_CLOEXEC)
        try:
            namespace = 0
            if own:
                ids = (info.st_uid, info.st_gid)
                if ids not in self.maps:
                    self.maps[ids] = user_map(ids, self.plan.uid)
                namespace, flags = self.maps[ids], flags | IDMAP
            attributes = struct.pack("4Q", flags, 0, 0, namespace)
            _call(f"mount {source}", _MOUNT_SETATTR, tree, b"", _AT_EMPTY_PATH, attributes, ctypes.c_size_t(32))
            _call(f"mount {source}", _MOVE_MOUNT, tree, b"", _AT_FDCWD, target.encode(), 4)
        finally:
            os.close(tree)

    def tmpfs(self, path: str, size: str, mode: str = "1777") -> None:
        mount("tmpfs", self._target(path, True), "tmpfs", NOSUID | NODEV | NOEXEC, f"size={size},mode={mode}")

    def build(self) -> None:
        plan = self.plan
        os.makedirs(self.root, exist_ok=True)
        mount("none", "/", flags=REC | PRIVATE)
        mount("tmpfs", self.root, "tmpfs", NOSUID | NODEV, "size=4m,mode=755")
        self.system()
        entries = [(p, False) for p in plan.ro] + [(p, True) for p in plan.rw]
        if plan.work:
            entries.append((plan.directory, True))
        else:
            os.makedirs(self.at(plan.directory), exist_ok=True)
        sources = {plan.directory: plan.work} if plan.work else {}
        for index, path in enumerate(plan.scratch):
            entries.append((path, True))
            sources[path] = self.scratch_copy(index, path)
        for path, writable in sorted(entries):  # a directory before what goes inside it
            source = sources.get(path, path)
            flags = NOSUID | NODEV | (NOEXEC if writable else RDONLY)
            self.bind(source, path, flags, own=path not in sources)
        for device in plan.devices:
            self.bind(device, device, NOSUID | NOEXEC)

    def system(self) -> None:
        self.bind("/usr", "/usr", RDONLY | NOSUID | NODEV)
        mount("tmpfs", self.at("/usr/local"), "tmpfs", NOSUID | NODEV, "size=64k,mode=755")
        for name in ("bin", "sbin", "lib", "lib64"):
            if os.path.islink("/" + name):
                os.symlink(os.readlink("/" + name), self.at("/" + name))
            elif os.path.isdir("/" + name):
                self.bind("/" + name, "/" + name, RDONLY | NOSUID | NODEV)
        os.mkdir(self.at("/etc"), 0o755)
        for name in _ETC:
            if os.path.exists("/etc/" + name):
                self.bind(os.path.realpath("/etc/" + name), "/etc/" + name, RDONLY | NOSUID | NODEV | NOEXEC)
        uid, resolver = self.plan.uid, "files"
        names = f"/etc/netns/{self.plan.netns}/resolv.conf"
        if self.plan.netns and os.path.exists(names):  # the name server of the station's own network
            resolver = "files dns"
            self.bind(names, "/etc/resolv.conf", RDONLY | NOSUID | NODEV | NOEXEC)
        for name, text in {
            "passwd": f"root:x:0:0::/:/usr/sbin/nologin\nemu:x:{uid}:{uid}::/tmp:/usr/sbin/nologin\n",
            "group": f"root:x:0:\nemu:x:{uid}:\n",
            "hosts": "127.0.0.1 localhost museum\n",
            "nsswitch.conf": f"passwd: files\ngroup: files\nhosts: {resolver}\n",
        }.items():
            with open(self.at("/etc/" + name), "w") as f:
                f.write(text)
        self.tmpfs("/tmp", TMP_SIZE)
        self.tmpfs("/var/tmp", TMP_SIZE)
        self.tmpfs("/run", "1m", "755")
        os.makedirs(self.at("/dev"))
        for name in _DEV:
            self.bind("/dev/" + name, "/dev/" + name, NOSUID | NOEXEC)
        if self.plan.pty:  # an instance of its own; root's tools reach it below /proc/<pid>/root
            os.makedirs(self.at("/dev/pts"))
            mount("devpts", self.at("/dev/pts"), "devpts", NOSUID | NOEXEC, "newinstance,ptmxmode=0666,mode=0600")
            os.symlink("pts/ptmx", self.at("/dev/ptmx"))
        self.tmpfs("/dev/shm", TMP_SIZE)
        os.symlink("/proc/self/fd", self.at("/dev/fd"))
        os.makedirs(self.at("/proc"))
        mount("proc", self.at("/proc"), "proc", NOSUID | NODEV | NOEXEC, "hidepid=invisible,subset=pid")

    def scratch_copy(self, index: int, path: str) -> str:
        """A private copy of a file the emulator writes to; the next start makes a new one."""
        if not self.plan.work:
            raise PlanError("--scratch needs --work: the copy is kept there")
        directory = os.path.join(self.plan.work, ".scratch")
        with contextlib.suppress(FileExistsError):
            os.mkdir(directory, 0o755)
        target = os.path.join(directory, str(index))
        with contextlib.suppress(FileNotFoundError):
            os.unlink(target)
        with open(path, "rb") as src, open(os.open(target, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "wb") as dst:
            while chunk := src.read(1 << 20):
                dst.write(chunk)
        give(target, self.plan.uid)
        return target

    def enter(self) -> None:
        old = self.at("/.old")
        os.mkdir(old)
        _call("pivot_root", _PIVOT_ROOT, self.root.encode(), old.encode())
        os.chdir("/")
        if _libc.umount2(b"/.old", MNT_DETACH):
            raise OSError(ctypes.get_errno(), "umount of the old root")
        os.rmdir("/.old")
        mount("none", "/", flags=REMOUNT | BIND | RDONLY | NOSUID | NODEV)
        os.chdir(self.plan.directory)


def give(path: str, uid: int) -> None:
    """Hand one file to the emulator's uid: never through a link, never a shared inode."""
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    try:
        info = os.fstat(fd)
        if not (stat.S_ISREG(info.st_mode) or stat.S_ISFIFO(info.st_mode)) or info.st_nlink != 1:
            raise PlanError(f"{path}: not a plain file of its own")
        if info.st_uid != uid or info.st_gid != uid:
            os.fchown(fd, uid, uid)
        if info.st_mode & 0o600 != 0o600:
            os.fchmod(fd, stat.S_IMODE(info.st_mode) | 0o600)
    finally:
        os.close(fd)


def give_tree(directory: str, uid: int) -> None:
    """The emulator's own directory, freshly filled by the launcher."""
    for base, dirs, files in os.walk(directory):
        os.chown(base, uid, uid, follow_symlinks=False)
        for name in dirs + files:
            path = os.path.join(base, name)
            if os.path.islink(path):
                raise PlanError(f"{path}: a link in the emulator's directory; start it from an empty one")
            if name in files:
                give(path, uid)
