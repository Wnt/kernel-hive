#!/usr/bin/env python3
"""warm-up.py SOCK [ROUNDS]: use Paint before the first visitor does.

With keep-tbs=on QEMU keeps its translated code over a reset, but a station that has just started
has none, and the first strokes in Paint come out as a few straight lines. This draws in the
checkpoint, resets it, and leaves the machine stopped as the launcher started it.
"""

import json
import math
import signal
import socket
import sys
import time

WIDTH, HEIGHT = 1280, 1024


def main():
    sock = socket.socket(socket.AF_UNIX)
    sock.settimeout(60)
    sock.connect(sys.argv[1])
    wire = sock.makefile("rw")
    wire.readline()

    def ask(command, **arguments):
        wire.write(json.dumps({"execute": command, "arguments": arguments}) + "\n")
        wire.flush()
        while True:
            answer = json.loads(wire.readline())
            if "return" in answer or "error" in answer:
                return answer

    def move(x, y):
        axes = (("x", x / WIDTH), ("y", y / HEIGHT))
        events = [{"type": "abs", "data": {"axis": a, "value": int(v * 32767)}} for a, v in axes]
        ask("input-send-event", events=events)

    def button(down):
        ask("input-send-event", events=[{"type": "btn", "data": {"button": "left", "down": down}}])

    def rounds(count):
        for _ in range(count):
            ask("cont")
            time.sleep(3)
            for stroke in range(6):
                radius = 50 + 12 * stroke
                move(350 + radius, 770)
                time.sleep(0.2)
                button(True)
                for step in range(1, 61):
                    turn = step / 60 * 2 * math.pi
                    move(350 + radius * math.cos(turn), 770 + radius * math.sin(turn))
                    time.sleep(0.03)
                button(False)
                time.sleep(0.4)
            checkpoint()

    def checkpoint():
        ask("stop")
        ask("human-monitor-command", **{"command-line": "loadvm golden"})

    # `timeout` in the launcher ends with SIGTERM: the drawing must go then too.
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(1))
    ask("qmp_capabilities")
    try:
        rounds(int(sys.argv[2]) if len(sys.argv) > 2 else 3)
    finally:
        checkpoint()
    print("warm-up: status", ask("query-status").get("return"))


main()
