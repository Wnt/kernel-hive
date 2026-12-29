#!/usr/bin/env python3
"""x11warp-lag.py — does the pointer of an x11warp guest stop now and then?

Warps the pointer as fast as a visitor's mouse does and asks after each move where it
is, as the daemon does before a click. A healthy guest answers in 2 ms every time. A
stall of about 1.5 seconds is a packet that waited in the guest's network card until
slirp sent it again (the QEMU ne2000 fault of 2026-12-29, docs/lab/INPUT-DEBUGGING.md).

    x11warp-lag.py --display 127.0.0.1:391 --moves 4000

Run it against a clone. It moves the pointer, so never against a machine in the museum.
"""

from __future__ import annotations

import argparse
import importlib.util
import socket
import sys
import time
from pathlib import Path

STALL_MS = 100.0

_spec = importlib.util.spec_from_file_location("x11warp_probe", Path(__file__).resolve().with_name("x11warp-probe.py"))
assert _spec and _spec.loader
probe = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(probe)


def summary(ms: list[float]) -> str:
    s = sorted(ms)
    stalls = [round(v) for v in ms if v > STALL_MS]
    return (
        f"n={len(s)} p50={s[len(s) // 2]:.1f} p95={s[int(len(s) * 0.95)]:.1f} max={s[-1]:.1f} ms, "
        f"stalls over {STALL_MS:.0f} ms: {len(stalls)} {stalls[:12]}"
    )


def measure(display: str, hz: float, moves: int) -> list[float]:
    conn = probe.XPointer(*probe.parse_display(display))
    conn.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    took = []
    for i in range(moves):
        start = time.monotonic()
        conn.warp(100 + i * 7 % 400, 100 + i * 3 % 300)
        conn.query()
        spent = time.monotonic() - start
        took.append(spent * 1000)
        time.sleep(max(0.0, 1 / hz - spent))
    conn.close()
    return took


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--display", required=True, help="HOST:N, port 6000+N")
    ap.add_argument("--hz", type=float, default=125.0)
    ap.add_argument("--moves", type=int, default=4000)
    a = ap.parse_args()
    took = measure(a.display, a.hz, max(1, a.moves))
    print(summary(took))
    return 1 if max(took) > STALL_MS else 0


if __name__ == "__main__":
    sys.exit(main())
