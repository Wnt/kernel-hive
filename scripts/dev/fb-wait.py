#!/usr/bin/env python3
"""fb-wait.py — block until a QEMU guest's framebuffer SETTLES or CHANGES, not for a fixed sleep.

WHY. netbsd14 golden stream (2026-09-03): the installed kernel hung in the ISA
probe after `lpt0`. The agent's loop was `sleep 15; screendump; look`, then
`sleep 40; look`, then a relaunch where it MISSED the 5-second boot prompt because
the next look came too late. Every wait was a guess: too short (nothing yet,
look again) or too long (the window passed, or 40 s spent staring at a hang that
was recognisable after 5). A bring-up agent spends most of its wall-clock in
these guesses (docs/lab/ADD-NEW-OS-PLAYBOOK.md §0: pcgeos was 67 % model time).

WHAT. Polls `screendump` over QMP once a second and returns as soon as the
condition holds:

    --settle S     the framebuffer has not changed for S seconds  (exit 0)
                   -> "the guest stopped doing things": a menu is up, a hang is a
                      hang, the desktop finished painting. Sized by the guest's
                      own cadence: 3 s for a curses installer, 8 s for a kernel
                      probe (some probes legitimately pause 5 s), 15 s for X start.
    --change       the framebuffer differs from the FIRST frame taken (exit 0)
                   -> "the keystroke landed", "the boot prompt appeared".
    --timeout T    give up after T seconds                          (exit 2)

Both conditions may be given: --change --settle S returns when the screen has
changed AND then settled (the normal "type, then wait for the result" shape).
`--out PNG` writes the final frame (needs PIL, present on labhost). Prints one
line: `settled after 12.0s (last change at 4.1s)` / `changed after 0.9s` /
`timeout after 60.0s (last change at 0.0s)`. Runs ON THE BOX (unix socket):

    ssh lab 'python3 /data/vms/sandbox/<x>/repo/scripts/dev/fb-wait.py \
             --qmp /data/vms/sandbox/netbsd14/race/wdc/qmp.sock --settle 8 --timeout 90 \
             --out /data/vms/sandbox/netbsd14/race/wdc/fb.png'

Frames are compared pixel-wise; a change smaller than --tolerance pixels
(default 400 = a couple of text cells) is ignored, because a BLINKING CURSOR
otherwise counts as change every second — measured on netbsd14's kernel hang:
exact hashing reported "last change at 120.1s" on a screen that was frozen.
A paused guest never changes: this tool does NOT hold a wake lease (it must not
resume a station somebody paused); use it on rigs and clones (SH_IDLE_PAUSE_SECS=0)
or check `query-status` first.

X11 STATIONS HAVE NEITHER. `--x11 :98` grabs the root window of the station's own
Xvfb with `xwd` — the very pixels `SH_CAPTURE=x11` publishes — so a contained
host application (lisa, medley, vision, perq) waits on its framebuffer with the
same call. An X server that is not up yet is not an error either; it keeps polling.

HOST-NATIVE STATIONS HAVE NO QMP. `--shm <fb.shm>` reads the same IFB1 mapping
the daemon does (scripts/shmshot.py's reader, seqlock and all) instead of asking
QEMU for a screendump, so MAME-, VICE-, Previous-, FS-UAE- and Iris-native rigs
wait on their framebuffer the same way every QEMU guest already does. The file
not existing yet is not an error: the publisher creates it with its first frame,
so `--shm` simply keeps polling — which makes "wait until the emulator draws
anything at all" the same call as "wait until it settles".
"""

from __future__ import annotations

import argparse
import array
import json
import os
import socket
import subprocess
import sys
import tempfile
import time


class Qmp:
    def __init__(self, path: str):
        self.s = socket.socket(socket.AF_UNIX)
        self.s.settimeout(30)
        self.s.connect(path)
        self.buf = b""
        self._readline()
        self.cmd({"execute": "qmp_capabilities"})

    def _readline(self) -> dict:
        while b"\n" not in self.buf:
            chunk = self.s.recv(65536)
            if not chunk:
                raise SystemExit("fb-wait: QMP connection closed")
            self.buf += chunk
        line, self.buf = self.buf.split(b"\n", 1)
        return json.loads(line)

    def cmd(self, obj: dict) -> dict:
        self.s.sendall((json.dumps(obj) + "\r\n").encode())
        while True:
            m = self._readline()
            if "error" in m:
                raise SystemExit(f"fb-wait: {obj} -> {m['error']}")
            if "return" in m:
                return m

    def screendump(self, path: str):
        from PIL import Image  # labhost has it

        if not getattr(self, "fdpass", False):
            self.cmd({"execute": "screendump", "arguments": {"filename": path}})
            if os.path.getsize(path) > 0:
                return Image.open(path).convert("RGB")
            # An unprivileged QEMU (DynamicUser, PrivateTmp — hpm477) cannot open
            # our root-owned file, or writes into its own private /tmp: the file
            # stays empty. Hand it the open file instead (add-fd + /dev/fdset).
            self.fdpass = True
        # QEMU matches the fdset entry by access mode: it opens O_WRONLY.
        with os.fdopen(os.open(path, os.O_WRONLY | os.O_TRUNC), "wb") as f:
            self.s.sendmsg(
                [(json.dumps({"execute": "add-fd"}) + "\r\n").encode()],
                [(socket.SOL_SOCKET, socket.SCM_RIGHTS, bytes(memoryview(array.array("i", [f.fileno()]))))],
            )
            fdset = None
            while fdset is None:
                m = self._readline()
                if "error" in m:
                    raise SystemExit(f"fb-wait: add-fd -> {m['error']}")
                if "return" in m:
                    fdset = m["return"]["fdset-id"]
            try:
                self.cmd({"execute": "screendump", "arguments": {"filename": f"/dev/fdset/{fdset}"}})
            finally:
                self.cmd({"execute": "remove-fd", "arguments": {"fdset-id": fdset}})
        return Image.open(path).convert("RGB")


class Shm:
    """The IFB1 mapping a host-native station publishes — the daemon's own source."""

    def __init__(self, path: str):
        self.path = path

    def screendump(self, _tmp: str):
        from PIL import Image

        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
        import shmshot  # noqa: PLC0415  (deliberate: one reader, not a second copy)

        if not os.path.exists(self.path) or os.path.getsize(self.path) < 64:
            return None  # the publisher has not created it yet — keep polling
        w, h, stride, pixels = shmshot.read_frame(self.path)
        return Image.frombytes("RGB", (w, h), shmshot.to_rgb(w, h, stride, pixels))


class X11:
    """The X root window of a pinned Xvfb — the source SH_CAPTURE=x11 stations publish.

    lisa, medley, vision and perq run a stock host application inside a
    container against its own Xvfb; there is no QMP and no IFB1 mapping, so the
    root window IS the framebuffer. `xwd` is used rather than a python X binding
    because every station rootfs and labhost already carry x11-utils.
    """

    def __init__(self, display: str):
        self.display = display if display.startswith(":") else ":" + display

    def screendump(self, tmp: str):
        from PIL import Image

        # PIL has NO XWD reader (measured: Image.open on an xwd raises
        # UnidentifiedImageError and every poll silently returned "no frame"),
        # so ImageMagick converts the dump to a PPM PIL does read.
        r = subprocess.run(
            f"xwd -root -silent -display {self.display} | convert xwd:- ppm:{tmp}",
            shell=True,
            capture_output=True,
        )
        if r.returncode != 0 or not os.path.exists(tmp) or os.path.getsize(tmp) == 0:
            return None  # the server is not up yet (or went away) — keep polling
        return Image.open(tmp).convert("RGB")


def differs(a, b, tolerance: int) -> bool:
    """True when more than `tolerance` pixels differ (cursor blink stays below it)."""
    from PIL import ImageChops

    if a.size != b.size:
        return True
    box = ImageChops.difference(a, b).getbbox()
    if box is None:
        return False
    return (box[2] - box[0]) * (box[3] - box[1]) > tolerance


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--qmp", help="QMP unix socket of the guest")
    ap.add_argument("--shm", help="IFB1 framebuffer mapping of a host-native station")
    ap.add_argument("--x11", metavar="DISPLAY", help="X display whose ROOT window is the framebuffer (:98)")
    ap.add_argument("--settle", type=float, default=None, metavar="S", help="return once unchanged for S seconds")
    ap.add_argument("--change", action="store_true", help="return once the frame differs from the first one")
    ap.add_argument("--timeout", type=float, default=120.0, metavar="T")
    ap.add_argument("--interval", type=float, default=1.0)
    ap.add_argument(
        "--tolerance", type=int, default=400, metavar="PX", help="ignore changes within this many pixels (cursor blink)"
    )
    ap.add_argument("--out", help="write the final frame as PNG (PIL)")
    a = ap.parse_args()
    if a.settle is None and not a.change:
        ap.error("give --settle S and/or --change")
    if sum(1 for x in (a.qmp, a.shm, a.x11) if x) != 1:
        ap.error("give exactly one of --qmp, --shm and --x11")

    q = Shm(a.shm) if a.shm else (X11(a.x11) if a.x11 else Qmp(a.qmp))
    fd, ppm = tempfile.mkstemp(prefix="fb-wait-", suffix=".ppm")
    os.close(fd)
    t0 = time.monotonic()
    first = last = None
    last_change = 0.0
    changed = not a.change
    status = "timeout"
    try:
        while True:
            frame = q.screendump(ppm)
            now = time.monotonic() - t0
            if frame is None:  # --shm/--x11: nothing published yet
                if now >= a.timeout:
                    break
                time.sleep(a.interval)
                continue
            if first is None:
                first = last = frame
            elif differs(frame, last, a.tolerance):
                last, last_change = frame, now
            if a.change and not changed and differs(frame, first, a.tolerance):
                changed = True
                last_change = now
                if a.settle is None:
                    status = "changed"
                    break
            if (
                changed
                and a.settle is not None
                and now - last_change >= a.settle
                and first is not None
                and now >= a.settle
            ):
                status = "settled"
                break
            if now >= a.timeout:
                break
            time.sleep(a.interval)
        now = time.monotonic() - t0
        if a.out and last is not None:
            last.save(a.out)
    finally:
        os.unlink(ppm)
    if status == "changed":
        print(f"changed after {now:.1f}s")
        return 0
    print(f"{status} after {now:.1f}s (last change at {last_change:.1f}s)")
    return 0 if status == "settled" else 2


if __name__ == "__main__":
    sys.exit(main())
