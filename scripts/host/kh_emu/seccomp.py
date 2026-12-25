"""The system call filter: an allow list, applied through libseccomp.

What an emulator, its audio and its sockets use. Everything else answers ENOSYS,
so a library that probes for a newer call falls back instead of dying.

`python3 -I seccomp.py FILE` writes the filter of an emulator that captures from
its own network interface (`packet`), for `setpriv --seccomp-filter` and criu.
"""

from __future__ import annotations

import ctypes
import errno
import socket
import sys

ALLOW = """
arch_prctl brk clock_getres clock_gettime clock_nanosleep execve exit exit_group futex futex_waitv
get_robust_list getegid geteuid getgid getgroups getpgid getpgrp getpid getppid getrandom getresgid getresuid
getrlimit getsid gettid gettimeofday getuid membarrier mmap mprotect munmap nanosleep pause prlimit64
restart_syscall rseq rt_sigreturn sched_getaffinity sched_yield set_robust_list set_tid_address time
read write readv writev pread64 pwrite64 preadv pwritev preadv2 pwritev2 lseek close close_range dup dup2 dup3
io_setup io_submit io_getevents io_pgetevents io_cancel io_destroy
access chdir creat faccessat faccessat2 fallocate fchdir fcntl fgetxattr
flistxattr flock fstat fstatfs ftruncate getcwd getdents getdents64 getxattr inotify_add_watch inotify_init
inotify_init1 inotify_rm_watch lgetxattr link linkat listxattr llistxattr lstat mkdir mkdirat newfstatat open
openat openat2 readlink readlinkat rename renameat renameat2 rmdir stat statfs statx symlink symlinkat truncate
unlink unlinkat utime utimensat utimes futimesat umask chown fchown fchownat lchown
epoll_create epoll_create1 epoll_ctl epoll_pwait epoll_pwait2 epoll_wait eventfd eventfd2 poll ppoll pselect6 select
memfd_create pipe pipe2 semctl semget semop semtimedop shmat shmctl shmdt shmget msgctl msgget msgrcv msgsnd
mlock mlock2 mlockall munlock munlockall madvise mremap mincore msync mbind get_mempolicy set_mempolicy
accept accept4 bind connect getpeername getsockname getsockopt listen recvfrom recvmmsg recvmsg sendmmsg sendmsg
sendto setsockopt shutdown
fork vfork wait4 waitid getrusage kill tgkill tkill prctl pidfd_open pidfd_send_signal times setpgid setsid
rt_sigqueueinfo rt_tgsigqueueinfo rt_sigaction rt_sigpending rt_sigprocmask rt_sigsuspend rt_sigtimedwait
sigaltstack signalfd signalfd4
fdatasync fsync sync_file_range syncfs sync copy_file_range fadvise64 readahead sendfile splice tee
alarm getitimer setitimer timer_create timer_delete timer_getoverrun timer_gettime timer_settime
timerfd_create timerfd_gettime timerfd_settime seccomp
capget getcpu getpriority setpriority ioprio_get ioprio_set personality sched_get_priority_max
sched_get_priority_min sched_getattr sched_getparam sched_getscheduler sched_setaffinity sched_setattr
sched_setparam sched_setscheduler sysinfo uname
setuid setgid setreuid setregid setresuid setresgid setgroups setfsuid setfsgid setrlimit
""".split()  # noqa: SIM905

_ACT_ALLOW = 0x7FFF0000
_ACT_LOG = 0x7FFC0000
_CMP_MASKED_EQ = 7
_ATTR_NNP = 3
# CLONE_NEW{TIME,NS,CGROUP,UTS,IPC,USER,PID,NET}
_NAMESPACES = 0x00000080 | 0x00020000 | 0x02000000 | 0x04000000 | 0x08000000 | 0x10000000 | 0x20000000 | 0x40000000

# By type byte: block devices, floppy, CD-ROM, files (two), reflink, DRM (needs --dev).
_IOCTL_TYPES = (0x12, 0x02, 0x53, 0x66, 0x58, 0x94, 0x64)
# One by one: TCGETS, TIOCGWINSZ, FIONREAD, FIONBIO, FIONCLEX, FIOCLEX, and a tap's data path
# (features, offload, interface query, send buffer, header size and byte order).
_IOCTLS = (
    0x5401, 0x5413, 0x541B, 0x5421, 0x5450, 0x5451,
    0x800454CF, 0x400454D0, 0x800454D2, 0x800454D3, 0x400454D4, 0x800454D7, 0x400454D8, 0x400454DC, 0x400454DE,
)  # fmt: skip
# TUNSETIFF: without capabilities it attaches to a tap that already belongs to this uid, and makes none.
_TAP_ATTACH = (0x400454CA,)
# libpcap: interface flags, MTU, hardware address, index, ethtool and wireless name (both read-only here).
_PCAP = (0x8913, 0x8921, 0x8927, 0x8933, 0x8946, 0x8B01)
# TCSETS, TCSETSW, TCSETSF, TIOCGPTN, TIOCSPTLCK: its own pseudo-terminals.
_PTY = (0x5402, 0x5403, 0x5404, 0x80045430, 0x40045431)


def _errno_action(number: int) -> int:
    return 0x00050000 | number


class _Arg(ctypes.Structure):
    _fields_ = [("arg", ctypes.c_uint), ("op", ctypes.c_int), ("a", ctypes.c_uint64), ("b", ctypes.c_uint64)]


class Filter:
    """Built (and any problem found) before the process gives up its rights."""

    def __init__(
        self,
        inet: bool,
        kvm: bool,
        log_only: bool = False,
        tap: bool = False,
        pty: bool = False,
        packet: bool = False,
    ) -> None:
        self.lib = lib = ctypes.CDLL("libseccomp.so.2", use_errno=True)
        lib.seccomp_init.restype = ctypes.c_void_p
        lib.seccomp_init.argtypes = [ctypes.c_uint32]
        lib.seccomp_load.argtypes = [ctypes.c_void_p]
        lib.seccomp_attr_set.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_uint32]
        lib.seccomp_rule_add_array.argtypes = [
            ctypes.c_void_p, ctypes.c_uint32, ctypes.c_int, ctypes.c_uint, ctypes.POINTER(_Arg),
        ]  # fmt: skip
        self.ctx = lib.seccomp_init(_ACT_LOG if log_only else _errno_action(errno.ENOSYS))
        if not self.ctx:
            raise OSError("seccomp_init failed")
        self._check(lib.seccomp_attr_set(self.ctx, _ATTR_NNP, 1), "attr")
        for name in ALLOW:
            self._rule(_ACT_ALLOW, name)
        self._rule(_ACT_ALLOW, "clone", _Arg(0, _CMP_MASKED_EQ, _NAMESPACES, 0))
        for name, position in {"chmod": 1, "fchmod": 1, "fchmodat": 2, "fchmodat2": 2}.items():
            self._rule(_ACT_ALLOW, name, _Arg(position, _CMP_MASKED_EQ, 0o6000, 0))  # never set-id
        families = [socket.AF_UNIX, *([socket.AF_INET, socket.AF_INET6] if inet else [])]
        if packet:
            families.append(socket.AF_PACKET)
            self._rule(_ACT_ALLOW, "capset")  # setpriv and criu give rights up after the filter is on
        for name in ("socket", "socketpair"):
            for family in families:
                self._rule(_ACT_ALLOW, name, _Arg(0, _CMP_MASKED_EQ, 0xFFFFFFFF, family))
        # Device events, receive only: refused, SDL sets its joysticks up again on every poll.
        device_events = (
            _Arg(0, _CMP_MASKED_EQ, 0xFFFFFFFF, socket.AF_NETLINK),
            _Arg(2, _CMP_MASKED_EQ, 0xFFFFFFFF, 15),
        )
        self._rule(_ACT_ALLOW, "socket", *device_events)
        if kvm:
            # One ioctl per KVM exit. A call allowed without a condition costs nothing
            # (the kernel answers it from a bitmap); any condition costs each exit about 1 us.
            self._rule(_ACT_ALLOW, "ioctl")
            return
        # ioctl's request is an int: the kernel looks at the low half only.
        for kind in _IOCTL_TYPES:
            self._rule(_ACT_ALLOW, "ioctl", _Arg(1, _CMP_MASKED_EQ, 0xFF00, kind << 8))
        for request in (*_IOCTLS, *(_TAP_ATTACH if tap else ()), *(_PTY if pty else ()), *(_PCAP if packet else ())):
            self._rule(_ACT_ALLOW, "ioctl", _Arg(1, _CMP_MASKED_EQ, 0xFFFFFFFF, request))

    def _check(self, result: int, what: str) -> None:
        if result < 0:
            raise OSError(-result, f"seccomp {what}: {errno.errorcode.get(-result, result)}")

    def _rule(self, action: int, name: str, *args: _Arg) -> None:
        number = self.lib.seccomp_syscall_resolve_name(name.encode())
        if number == -1:
            raise OSError(f"seccomp: unknown system call {name}")
        array = (_Arg * len(args))(*args)
        self._check(self.lib.seccomp_rule_add_array(self.ctx, action, number, len(args), array), name)

    def load(self) -> None:
        self._check(self.lib.seccomp_load(self.ctx), "load")

    def export(self, path: str) -> None:
        """The filter as the kernel's own program, for something else to load."""
        with open(path, "wb") as f:
            self._check(self.lib.seccomp_export_bpf(ctypes.c_void_p(self.ctx), f.fileno()), "export")


if __name__ == "__main__":
    Filter(inet=True, kvm=False, packet=True).export(sys.argv[1])
