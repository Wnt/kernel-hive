#!/usr/bin/env python3
"""kolmouse.py QMP-SOCKET VERB ...: drives the KolibriOS machine for golden-bake.sh.

move X Y | click X Y | dclick X Y (pixels of SIZE, default 1280x1024) | key a+b | sleep S | shot FILE | savevm NAME |
loadvm NAME | cont | quit
"""

import os
import sys
import time

sys.path.insert(0, os.environ.get("KH_REPO", "/data/kernel-hive") + "/scripts/lib")
from labqmp import QMPClient

W, H = map(int, os.environ.get("SIZE", "1280x1024").split("x"))
q = QMPClient(sys.argv[1])


def events(*what):
    q.execute("input-send-event", events=list(what))
    time.sleep(0.08)


def move(x, y):
    axes = (("x", int(x) * 32767 // (W - 1)), ("y", int(y) * 32767 // (H - 1)))
    events(*({"type": "abs", "data": {"axis": a, "value": v}} for a, v in axes))
    time.sleep(0.15)


def press():
    for down in (True, False):
        events({"type": "btn", "data": {"button": "left", "down": down}})


words = iter(sys.argv[2:])
for verb in words:
    if verb in ("move", "click", "dclick"):
        move(next(words), next(words))
        for _ in range(("move", "click", "dclick").index(verb)):
            press()
    elif verb == "key":
        keys = [{"type": "qcode", "data": k} for k in next(words).split("+")]
        q.execute("send-key", keys=keys, **{"hold-time": 60})
        time.sleep(0.15)
    elif verb == "sleep":
        time.sleep(float(next(words)))
    elif verb == "shot":
        q.screendump(next(words))
    elif verb == "savevm":
        q.savevm(next(words))
    elif verb == "loadvm":
        q.loadvm(next(words))
    elif verb == "cont":
        q.vm_cont()
    elif verb == "quit":
        q.execute("quit")
    else:
        sys.exit(f"unknown verb: {verb}")
