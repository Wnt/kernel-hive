#!/usr/bin/env python3
"""scene.py QMP_SOCKET [SHOT.png]: from the desktop after a cold boot to the visitor's scene of proliant380.

Active Directory Users and Computers maximised, aldermoor.local open at People, columns wide enough, pointer parked at
700,560. Run it when the console has opened by itself (1024x768, usb-tablet); look at the picture before the capture.
"""

import json
import socket
import sys
import time

sock = socket.socket(socket.AF_UNIX)
sock.connect(sys.argv[1])
wire = sock.makefile("rw")
wire.readline()


def qmp(command, **arguments):
    wire.write(json.dumps({"execute": command, "arguments": arguments}) + "\n")
    wire.flush()
    while True:
        answer = json.loads(wire.readline())
        if "error" in answer:
            raise SystemExit(f"{command}: {answer['error']['desc']}")
        if "return" in answer:
            return answer["return"]


def keys(*names, wait=0.4):
    for name in names:
        qmp("send-key", keys=[{"type": "qcode", "data": k} for k in name.split("-")])
        time.sleep(wait)


def move(x, y):
    axes = {"x": x * 32767 // 1024, "y": y * 32767 // 768}
    qmp("input-send-event", events=[{"type": "abs", "data": {"axis": a, "value": v}} for a, v in axes.items()])
    time.sleep(0.1)


def button(down):
    qmp("input-send-event", events=[{"type": "btn", "data": {"button": "left", "down": down}}])
    time.sleep(0.1)


def click(x, y):
    move(x, y)
    button(True)
    button(False)


def drag(x, y, to_x):
    move(x, y)
    button(True)
    for step in range(1, 11):
        move(x + (to_x - x) * step // 10, y)
    button(False)
    time.sleep(0.5)


qmp("qmp_capabilities")
click(300, 78)  # the console's title bar
keys("alt-spc", "x", wait=1)
click(110, 113)  # the root of the tree
keys("down", "right", wait=2)
keys("down", "right", wait=2)  # the company's folder
keys("p", wait=2)  # People
keys("right", wait=2)
drag(137, 500, 330)  # the bar between the tree and the list
drag(532, 101, 590)  # the columns Type and Description
drag(740, 101, 1005)
click(95, 202)  # People has the focus again
move(700, 560)
time.sleep(1)
if len(sys.argv) > 2:
    qmp("screendump", filename=sys.argv[2], format="png")
