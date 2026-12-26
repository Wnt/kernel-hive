#!/usr/bin/env python3
"""es40-serial-bake.py — atomic checkpoint bake of a RUNNING es40 station (w2kalpha).

Runs ON THE BOX (rule 2):  ssh lab 'python3 <repo>/scripts/dev/es40-serial-bake.py w2kalpha'

WHY. The ctlsock `SAVEST` verb runs SaveState from es40's gui thread while the
CPU thread keeps executing, so the memory image is torn across the ~5 s save:
on 2026-12-20 four of five SAVEST bakes of the live w2kalpha restored to
STOP 0x19 BAD_POOL_HEADER, and the fifth restored to a desktop that hung
seconds later. Only the serial menu's option 5 stops every device thread first
(`CSystem::stop_threads`) and then exits, so nothing — CPU or disk — moves after
the save. That menu is reached with a telnet IAC BREAK on serial0, but the live
station's pumps.py owns serial0's only client socket. This tool borrows that very
socket with pidfd_getfd(2), sends IAC BREAK and `5`, and reads the menu through
the pump's own ser0-live.log. es40 opens the menu only when it was started with
ES40_SERIAL_BREAK_MENU=1: create `<station>/serial-menu`, restart the station,
drive it to the state you want, bake, then remove the file.

WHAT IT KEEPS. Option 5 writes `autosave.axp` and rewrites rom/dpr.rom and
rom/flash.rom in the launcher's emu/ dir, then es40 exits; the next launch
`rm -rf`s emu/. Every file es40 will write is hard-linked into
`<station>/bakehold/` FIRST (es40 opens them all in place: fopen "wb" truncates
the same inode), so the coherent set survives the relaunch. Copy it out, prove
the restore on a namespaced clone, then stage it (docs/guests/w2kalpha.md
"Checkpoint restore"). The station is OFF the air from the save until you
restart it.
"""

import argparse
import ctypes
import os
import re
import socket
import sys
import time

SYS_PIDFD_GETFD = 438
IAC_BREAK = b"\xff\xf3"


def read(path: str) -> str:
    with open(path) as f:
        return f.read()


def read_env(pid: int) -> list[bytes]:
    with open(f"/proc/{pid}/environ", "rb") as f:
        return f.read().split(b"\0")


def serial0_port(work: str) -> int:
    cfg = read(f"{work}/es40.cfg")
    m = re.search(r"serial0\s*=\s*serial\s*\{\s*port\s*=\s*(\d+)", cfg)
    if not m:
        sys.exit("no serial0 port in work/es40.cfg")
    return int(m.group(1))


def socket_inodes_to(port: int) -> set[str]:
    out = set()
    for line in read("/proc/net/tcp").splitlines()[1:]:
        f = line.split()
        if int(f[2].split(":")[1], 16) == port and f[3] == "01":  # ESTABLISHED
            out.add(f[9])
    return out


def borrow_fd(pid: int, port: int) -> socket.socket:
    inodes = socket_inodes_to(port)
    for fd in os.listdir(f"/proc/{pid}/fd"):
        try:
            link = os.readlink(f"/proc/{pid}/fd/{fd}")
        except OSError:
            continue
        if link.startswith("socket:[") and link[8:-1] in inodes:
            libc = ctypes.CDLL(None, use_errno=True)
            pidfd = os.pidfd_open(pid)
            mine = libc.syscall(SYS_PIDFD_GETFD, pidfd, int(fd), 0)
            os.close(pidfd)
            if mine < 0:
                sys.exit(f"pidfd_getfd failed: errno {ctypes.get_errno()}")
            return socket.socket(fileno=mine)
    sys.exit(f"pid {pid} holds no socket to serial0 port {port}")


def wait_log(log: str, offset: int, needle: bytes, timeout: float) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        with open(log, "rb") as f:
            f.seek(offset)
            if needle in f.read():
                return True
        time.sleep(0.2)
    return False


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("station")
    ap.add_argument("--stations-root", default="/data/vms/streamhost/stations")
    ap.add_argument("--assets-root", default="/data/vms/streamhost/assets")
    a = ap.parse_args()

    st = f"{a.stations_root}/{a.station}"
    # es40 runs as its own user (docs/lab/ISOLATION.md) with emu/ as its directory
    work, hold = f"{st}/emu", f"{st}/bakehold"
    es40 = int(read(f"{st}/mame.pid"))
    pump = int(read(f"{st}/pumps.pid"))
    if b"ES40_SERIAL_BREAK_MENU=1" not in read_env(es40):
        sys.exit(f"the serial menu is off: touch {st}/serial-menu, restart the station, retry")
    want = f"{a.assets_root}/{a.station}/es40"
    if os.readlink(f"/proc/{es40}/exe") != want:  # rule 5: resolve by exe
        sys.exit(f"pid {es40} is not {want}")
    if "pumps.py" not in read(f"/proc/{pump}/cmdline"):
        sys.exit(f"pid {pump} is not the station's pumps.py")

    os.makedirs(f"{hold}/rom")  # fails if a previous hold is still there
    with open(f"{work}/autosave.axp", "ab") as f:  # es40 must be able to truncate it
        owner = os.stat(work)
        os.fchown(f.fileno(), owner.st_uid, owner.st_gid)
    os.link(f"{work}/autosave.axp", f"{hold}/golden.axp")
    os.link(f"{work}/img/nt.img", f"{hold}/nt.img")
    for r in os.listdir(f"{work}/rom"):
        os.link(f"{work}/rom/{r}", f"{hold}/rom/{r}")

    s = borrow_fd(pump, serial0_port(work))
    log = f"{st}/ser0-live.log"
    off = os.path.getsize(log)
    s.send(IAC_BREAK)
    if not wait_log(log, off, b"What do you want to do?", 30):
        sys.exit("no serial menu within 30 s — nothing saved, es40 still running")
    off = os.path.getsize(log)
    s.send(b"5")
    if not wait_log(log, off, b"and exiting", 60):
        sys.exit("option 5 not acknowledged within 60 s — inspect ser0-live.log")
    t0 = time.time()
    while os.path.exists(f"/proc/{es40}") and time.time() - t0 < 300:
        time.sleep(0.2)
    if os.path.exists(f"/proc/{es40}"):
        sys.exit("es40 did not exit within 300 s after the save")
    print(f"saved and exited in {time.time() - t0:.1f}s; coherent set in {hold}/")
    print("next: copy it out, prove the restore on a clone, stage it, restart the station")
    return 0


if __name__ == "__main__":
    sys.exit(main())
