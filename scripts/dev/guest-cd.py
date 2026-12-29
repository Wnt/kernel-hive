#!/usr/bin/env python3
"""guest-cd.py — push files into a QEMU guest as a CD, through the CD drive it already has.

WHY. Win9x/NT guests have no scp, no tftp and (Win9x) no HTTP client a script can
drive, and the exec channel (`labctl exec`, docs/lab/retronet/EXEC-CHANNEL.md) carries
commands and stdout but no files. Writing into the qcow2 with qemu-nbd is useless on a
checkpointed station: `loadvm golden` restores the disk with RAM, and a disk changed
under a running guest is corrupted. Every x86 QEMU station that does not pass
-nodefaults already has an EMPTY ide1-cd0 (QEMU's default CD-ROM), so inserting a disc
image is a media change, not a device-set change: `loadvm golden` and the checkpoint
stay valid, and the guest sees an ordinary CD (Win95 as D:).

usage (labhost, or CT950 — it hops to labhost by itself):
  guest-cd.py insert (--station ID | --qmp SOCK) [--drive ide1-cd0] [--label L] DIR|FILE...
      builds a Joliet+RockRidge ISO of the given files/dirs (a DIR's contents land at the
      root) under /data/vms/sandbox/guest-cd/<station|sock-hash>.iso and inserts it
      --image: the one FILE is a disc image already; insert it as it is (puts back the
      disc a station's launcher names, which `eject` alone does not)
  guest-cd.py eject  (--station ID | --qmp SOCK) [--drive ide1-cd0]
  guest-cd.py status (--station ID | --qmp SOCK)
Eject before a checkpoint recapture, so the golden holds an empty drive like before.
Prints `info block` for the drive after every verb. Exit 0 = done, 1 = QMP said no.
"""

import argparse
import hashlib
import json
import os
import shlex
import socket
import struct
import subprocess
import sys
import tempfile

STATIONS = "/data/vms/streamhost/stations"
OUT = "/data/vms/sandbox/guest-cd"


def on_box() -> bool:
    return os.path.isdir(STATIONS) and os.path.exists("/usr/sbin/qm")


class QMP:
    def __init__(self, path: str):
        self.s = socket.socket(socket.AF_UNIX)
        self.s.settimeout(20)
        self.s.connect(path)
        self.f = self.s.makefile("rwb")
        self._read()  # greeting
        self.cmd("qmp_capabilities")

    def _read(self) -> dict:
        while True:
            line = self.f.readline()
            if not line:
                raise RuntimeError("QMP closed")
            msg = json.loads(line)
            if "event" not in msg:
                return msg

    def cmd(self, execute: str, **args) -> dict:
        req = {"execute": execute}
        if args:
            req["arguments"] = args
        self.f.write(json.dumps(req).encode() + b"\n")
        self.f.flush()
        return self._read()

    def hand_over(self, path: str) -> str:
        """The name of `path` for QEMU, which is given the open file: a confined one has no path to it."""
        with open(path, "rb") as f:
            rights = (socket.SOL_SOCKET, socket.SCM_RIGHTS, struct.pack("i", f.fileno()))
            self.s.sendmsg([b'{"execute":"add-fd"}\n'], [rights])
            reply = self._read()
        if "error" in reply:
            raise RuntimeError(f"add-fd: {reply['error'].get('desc')}")
        return f"/dev/fdset/{reply['return']['fdset-id']}"

    def hmp(self, line: str) -> str:
        return self.cmd("human-monitor-command", **{"command-line": line}).get("return", "")


def build(paths: list[str], label: str, iso: str) -> None:
    with tempfile.TemporaryDirectory(dir=OUT) as stage:
        for p in paths:
            if os.path.isdir(p):
                subprocess.check_call(["cp", "-r", "--", os.path.join(p, "."), stage])
            else:
                subprocess.check_call(["cp", "--", p, stage])
        subprocess.check_call(["genisoimage", "-quiet", "-J", "-r", "-V", label, "-o", iso + ".new", stage])
    os.replace(iso + ".new", iso)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("verb", choices=["insert", "eject", "status"])
    who = ap.add_mutually_exclusive_group(required=True)
    who.add_argument("--station")
    who.add_argument("--qmp")
    ap.add_argument("--drive", default="ide1-cd0")
    ap.add_argument("--label", default="KHPUSH")
    ap.add_argument("--image", action="store_true")
    ap.add_argument("paths", nargs="*")
    a = ap.parse_args()

    if not on_box():
        here = os.path.realpath(__file__)
        box_self = here if here.startswith("/data/") else "/data/kernel-hive/scripts/dev/guest-cd.py"
        argv = [box_self] + sys.argv[1:]
        return subprocess.call(["ssh", "-n", "lab", "python3 " + " ".join(shlex.quote(x) for x in argv)])

    sock = a.qmp or os.path.join(STATIONS, a.station, "qmp.sock")
    q = QMP(sock)
    if a.verb == "insert":
        if not a.paths:
            ap.error("insert needs files or directories")
        if a.image and len(a.paths) != 1:
            ap.error("--image takes one file")
        os.makedirs(OUT, exist_ok=True)
        tag = a.station or hashlib.sha1(sock.encode()).hexdigest()[:10]
        iso = a.paths[0] if a.image else os.path.join(OUT, f"{tag}.iso")
        if not a.image:
            build(a.paths, a.label, iso)
        disc = q.hand_over(iso)
        r = q.cmd("blockdev-change-medium", id=a.drive, filename=disc, format="raw", **{"read-only-mode": "read-only"})
        if "error" in r:
            # Older machines name the drive only by its -drive id (device=); retry that way.
            r = q.cmd("blockdev-change-medium", device=a.drive, filename=disc, format="raw")
        if "error" in r:
            print("guest-cd: insert failed:", r["error"].get("desc"), file=sys.stderr)
            return 1
        print(f"guest-cd: inserted {iso} ({os.path.getsize(iso)} B) into {a.drive}")
    elif a.verb == "eject":
        r = q.cmd("eject", id=a.drive, force=True)
        if "error" in r:
            r = q.cmd("eject", device=a.drive, force=True)
        if "error" in r:
            print("guest-cd: eject failed:", r["error"].get("desc"), file=sys.stderr)
            return 1
        print(f"guest-cd: ejected {a.drive}")
    for block in q.hmp("info block").split("\r\n\r\n"):
        if block.startswith(a.drive):
            print(block.strip())
    return 0


if __name__ == "__main__":
    sys.exit(main())
