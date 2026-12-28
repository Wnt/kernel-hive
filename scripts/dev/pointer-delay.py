#!/usr/bin/env python3
"""pointer-delay.py: how long does a station's guest take to follow the pointer?

usage (on labhost, nobody at the station): pointer-delay.py <station> [--moves N]

Run it before a new checkpoint is captured and again after `labctl reset`; the numbers
must match. The pointer ends up somewhere else, so reset the station when done.

x11warp stations: moves at a visitor's pace straight to the guest's X server, each one
confirmed with QueryPointer. The median says little there. What a visitor sees as a
cursor trailing far behind is a stall: one lost packet holds every later move back.
Other stations: moves through the daemon, each timed until the picture changes. The
picture is polled, so the resolution is the poll time, which is printed.

Exit 0: at most 1 % of the moves took more than 200 ms (x11warp), or the median is below
200 ms and every move was seen (others). Exit 1: worse. Exit 2: nothing to measure.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import socket
import sys
import tempfile
import time
from pathlib import Path
from types import ModuleType

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/lib"))
from guest_wake import WakeLease, wake  # noqa: E402
from labqmp import QMPClient  # noqa: E402

STATIONS = Path("/data/vms/streamhost/stations")
STALL_MS = 200
PERIOD_S = 0.008


def tool(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), ROOT / f"scripts/dev/{name}.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def env_value(text: str, key: str) -> str:
    """The last KEY=value of a station.env, as the daemon reads it."""
    found = re.findall(rf"^{key}=(\S+)", text, re.M)
    return found[-1] if found else ""


def summary(times: list[float]) -> tuple[str, int]:
    """Milliseconds in, one line and the number of stalls out."""
    ordered = sorted(times)
    n = len(ordered)
    stalls = sum(t > STALL_MS for t in ordered)
    line = f"p50 {ordered[n // 2]:.1f} p95 {ordered[int(n * 0.95)]:.1f} max {ordered[-1]:.1f} ms"
    return f"{line}, over {STALL_MS} ms: {stalls}/{n}", stalls


def over_x(display: str, moves: int) -> bool:
    probe = tool("x11warp-probe")
    start = time.monotonic()
    while True:
        try:
            pointer = probe.XPointer(*probe.parse_display(display), timeout=5)
            break
        except (OSError, RuntimeError) as error:
            if time.monotonic() - start > 40:
                print(f"no connection to the guest's X server at {display}: {error}")
                return False
            time.sleep(0.2)
    # Two small requests in a row: Nagle would add 40 ms that no visitor has.
    pointer.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    pointer.sock.settimeout(20)
    times = []
    for i in range(moves):
        begun = time.monotonic()
        pointer.warp(100 + i * 7 % 500, 100 + i * 3 % 300)
        pointer.query()
        took = time.monotonic() - begun
        times.append(took * 1000)
        time.sleep(max(0.0, PERIOD_S - took))
    pointer.close()
    line, stalls = summary(times)
    print(f"x11warp {display}: {line}")
    return stalls * 100 <= moves


def over_daemon(station: str, holder: str, moves: int) -> bool:
    drive = tool("station-drive")
    link = socket.socket(socket.AF_UNIX)
    link.settimeout(10)
    link.connect(drive.sock_path(station, drive.DEFAULT_DIR))
    link.sendall(drive.MAGIC)
    link.sendall(json.dumps({"holder": holder, "reason": "pointer delay", "ttl": 300}).encode() + b"\n")
    reply = json.loads(drive.read_line(link))
    if not reply.get("ok"):
        print(f"the station is being driven: {reply.get('error')}")
        return False
    hand = drive.Drive(link, 40, 40)
    times, polls, missed = [], [], 0
    with tempfile.TemporaryDirectory() as scratch:
        frame = Path(scratch) / "f.ppm"

        def picture() -> bytes:
            begun = time.monotonic()
            # One connection a picture: the socket takes one client, and the daemon needs it too.
            with QMPClient(STATIONS / station / "qmp.sock") as qmp:
                qmp.screendump(frame)
            polls.append(time.monotonic() - begun)
            return frame.read_bytes()

        hand.move(150, 150)
        time.sleep(1.5)
        for i in range(moves):
            before = picture()
            begun = time.monotonic()
            hand.move(*((330, 260) if i % 2 == 0 else (150, 150)))
            while picture() == before and time.monotonic() - begun < 3:
                pass
            took = time.monotonic() - begun
            if took >= 3:
                missed += 1
            else:
                times.append(took * 1000)
            time.sleep(0.4)
    link.close()
    if not times:
        print("the picture never changed")
        return False
    print(f"daemon: {summary(times)[0]}, unseen {missed}, one picture {sorted(polls)[len(polls) // 2] * 1000:.0f} ms")
    return missed == 0 and sorted(times)[len(times) // 2] < STALL_MS


def main() -> int:
    parser = argparse.ArgumentParser(description="how long a station's guest takes to follow the pointer")
    parser.add_argument("station")
    parser.add_argument("--moves", type=int, help="default 4000 (x11warp) or 30")
    parser.add_argument("--holder", default="pointer-delay")
    args = parser.parse_args()
    env = STATIONS / args.station / "station.env"
    if not env.exists():
        print(f"no station.env for {args.station}", file=sys.stderr)
        return 2
    text = env.read_text()
    display = env_value(text, "SH_X11WARP_DISPLAY")
    with WakeLease(args.station):
        qmp = STATIONS / args.station / "qmp.sock"
        if qmp.exists():
            with QMPClient(qmp) as client:
                wake(client.execute, args.station)
        if env_value(text, "SH_INPUT_BACKEND") == "x11warp" and display:
            good = over_x(display, args.moves or 4000)
        else:
            good = over_daemon(args.station, args.holder, args.moves or 30)
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
