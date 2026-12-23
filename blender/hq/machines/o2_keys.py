"""Granite keyboard of the O2 and Octane: NMB RT6856T, SGI 062-0002-001, US layout. Sources in o2.sources.md."""

import math

import geo
import keyboard as kb
from parts import mark
from sgi_art import TOPCUT, at101_keys

W, FRONT, BACK = 446.0, -78.0, 78.0  # the case without the shelf behind it
SLOPE, ZC = 6.5, 24.0


def layout():
    """The shared SGI layout with this keyboard's own places and legends."""
    keys = at101_keys()
    words = {
        "Print\nScreen": "Print\nScrn\nSysRq", "Pause": "Pause\nBreak", "Caps Lock": "Caps\nLock",
    }  # fmt: skip
    for k in keys:
        if k.y < 0:
            k.y = -1.64 * kb.U
        items = []
        for it in k.items:
            if it[0] == "t" and it[4] in words:
                it = (it[0], it[1], 3.1 if it[4] != "Print\nScreen" else 2.6, it[3] * (0.9 if "Print" in it[4] else 1), words[it[4]])
            items.append(it)
        k.items = items
    return keys


def top(y):
    return ZC + (y - FRONT - 13.8 - 5 * kb.U) * math.tan(math.radians(SLOPE))


def keyboard(m, arts):
    keys = layout()
    kb.assign(keys, arts["keys"])
    for k in keys:
        k.x -= 22.5 * kb.U / 2
    yc = FRONT + 13.8 + 5 * kb.U
    f, r = FRONT, BACK
    prof = [(f + 3, 2), (f + 0.6, 5), (f, 9), (f + 0.6, top(f) - 3.5), (f + 3, top(f + 3) - 0.8), (f + 8, top(f + 8))]
    prof += [(r - 14, top(r - 14)), (r - 5, top(r - 5) + 0.4), (r - 1, top(r - 5) - 1.2), (r, top(r - 5) - 4), (r, 2)]
    body = geo.loft("kbcase", [geo.yz(prof, x) for x in (-W / 2, W / 2)], m["gran"])
    geo.bevel(body, 2.2, 3, 38)
    groups = {}
    for k in keys:
        u = (k.x + k.w / 2) / kb.U + 11.25
        gx = 0 if u < 15.1 else 1 if u < 18.4 else 2
        g = (gx, 0)
        if k.y < 0:
            g = (gx, 1, 0 if u < 1.5 else 1 if u < 6.2 else 2 if u < 10.7 else 3)
        elif gx == 1:
            g = (gx, 0, 0 if k.y < 2 * kb.U else 1 if k.y < 4 * kb.U else 2)
        elif gx == 0 and k.y > 3.5 * kb.U:
            g = (0, 3) if 2.4 < u < 12.6 else (0, 2, u > 8)
        groups.setdefault(g, []).append(k)
    for g in groups.values():
        geo.cut(body, [kb.tilt_onto(kb.well(g, -8, 20, 0.6), SLOPE, yc, ZC)], m["kwell"])
    caps = kb.caps("caps", keys, {"a": m["key"], "m": m["keymod"]}, arts["keys"]["white"], TOPCUT, 9.6, 0.9, fine=True, seg=2, plain=True)
    geo.move(caps, (0, 0, -3.0))
    kb.tilt_onto(caps, SLOPE, yc, ZC)
    shelf = geo.box("kbshelf", (W - 32, 24, top(r) - 9), (0, r - 1, 2), m["gran"], 2.2, 2)
    up = (0, math.cos(math.radians(SLOPE)), math.sin(math.radians(SLOPE)))
    y = yc + 1.14 * kb.U
    plate = mark({"decal": m["sheet"]}, arts, "keyplate", 20, (20.5 * kb.U - 11.25 * kb.U, y, top(y) + 0.25), (1, 0, 0), up)
    parts = [body, caps, shelf, plate, geo.box("kseam", (W - 4, 0.5, 0.45), (0, f + 0.02, 8.6), m["kwell"], 0)]
    for x in (-1, 0, 1):
        parts.append(geo.box("kfoot", (24, 6, 2.4), (x * 180, f + 14, 0), m["blk"], 0))
        if x:
            parts.append(geo.box("kfoot", (22, 6, 2.4), (x * 165, r - 6, 0), m["blk"], 0.5, 1))
    return parts
