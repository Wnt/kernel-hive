#!/usr/bin/env python3
"""Make hpuxvue a print client of hpm477 (10.99.0.50, BSD LPD).

usage (on labhost):  apply.py <station-dir> [--station hpuxvue]

<station-dir> is the live /data/vms/streamhost/stations/hpuxvue or a sandbox
clone of it (same device set). Over the guest's baked serial root shell it
writes two files with a quoted heredoc -- /usr/local/bin/hpm477-pcl and
/tmp/mkmodel.sh -- then runs mkmodel.sh and recipe.lines one line at a time through
the station's own serial_shell exec client. With --station it holds a wake
lease for the whole run, so an idle-paused live guest stays running.

Needs the QEMU fork with the 2026-12-20 hppa loadvm fixes (dino post_load +
interval timer re-arm). Without them every uncached binary in a restored guest
blocks forever and nothing here completes.
"""

from __future__ import annotations

import contextlib
import os
import socket
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "lib"))
EXEC = os.path.join(REPO, "scripts", "labctl.d", "hpuxvueexec.py")


def drain(s: socket.socket, secs: float) -> bytes:
    end, buf = time.time() + secs, b""
    while time.time() < end:
        with contextlib.suppress(socket.timeout):
            buf += s.recv(4096)
    return buf


def send_file(sock_path: str, local: str, guest: str) -> None:
    """cat > guest <<'KHEOF' ... over the serial shell, then chmod 755."""
    s = socket.socket(socket.AF_UNIX)
    s.connect(sock_path)
    s.settimeout(0.3)
    try:
        drain(s, 0.3)
        s.sendall(f"cat > {guest} <<'KHEOF'\r".encode())
        drain(s, 0.5)
        with open(local, encoding="ascii") as f:
            for line in f.read().splitlines():
                s.sendall((line + "\r").encode())
                drain(s, 0.15)
        s.sendall(b"KHEOF\r")
        drain(s, 1.0)
        s.sendall(f"chmod 755 {guest}; echo KH_SENT_OK\r".encode())
        out = drain(s, 3.0).decode("latin1")
        if "KH_SENT_OK\r\n" not in out:
            raise SystemExit(f"apply: writing {guest} not confirmed: {out[-200:]!r}")
    finally:
        s.close()


def run(station_dir: str, cmd: str) -> None:
    print(f">> {cmd}", flush=True)
    r = subprocess.run([sys.executable, EXEC, station_dir, cmd, "--timeout", "300"], check=False)
    if r.returncode == 125:
        raise SystemExit("apply: serial shell wedged (rc 125) -- is the QEMU loadvm fix installed?")


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    sdir = os.path.abspath(sys.argv[1])
    station = sys.argv[sys.argv.index("--station") + 1] if "--station" in sys.argv else None
    lease: contextlib.AbstractContextManager = contextlib.nullcontext()
    if station:
        from guest_wake import WakeLease

        lease = WakeLease(station)
    with lease:
        time.sleep(2 if station else 0)
        run(sdir, "mkdir -p /usr/local/bin")
        send_file(os.path.join(sdir, "serial.sock"), os.path.join(HERE, "hpm477-pcl"), "/usr/local/bin/hpm477-pcl")
        send_file(os.path.join(sdir, "serial.sock"), os.path.join(HERE, "mkmodel.sh"), "/tmp/mkmodel.sh")
        run(sdir, "/tmp/mkmodel.sh")
        with open(os.path.join(HERE, "recipe.lines"), encoding="ascii") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    run(sdir, line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
