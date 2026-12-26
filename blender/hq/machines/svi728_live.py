"""What lights and opens on the Spectravideo SVI-728: the lamps of CAPS LOCK and POWER ON, and the sprung door of the cartridge slot with
the tub under it. docs/lab/HQ-LIVE-PARTS.md; sources and estimates: svi728.sources.md, "Lamps and parts that open".
"""

import geo
from commodore_live import named

RED = "#ff3a30"
HOLE = (-66.0, 42.0, 168.8, 187.7)  # x, x, y, y: the floor of the sunk field
THICK, GAP, FALL = 1.8, 0.25, 2.4  # of the door; its rear edge lies FALL lower than the front one
TUB = (-69.0, 45.0, 167.8, 195.0, 61.8, 30.0)  # x, x, y, y, top, floor
SOCKET = (-7.5, 180.5)  # right of the middle


def hole():
    a, b, c, d = HOLE
    return geo.box("t", (b - a, d - c, 14), ((a + b) / 2, (c + d) / 2, 58), None, 0)


def door(m, low):
    """The plate that is the floor of the sunk field: `low` is the height of its front edge."""
    a, b, c, d = HOLE
    y0, y1 = c + GAP, d - GAP
    z = lambda y: low - 0.02 - FALL * (y - c) / (d - c)  # noqa: E731
    sec = [(y0, z(y0) - THICK), (y1, z(y1) - THICK), (y1, z(y1)), (y0, z(y0))]
    return geo.prism("door", sec, "x", a + GAP, b - GAP, m["case"])


def tub(m):
    """Cream housing with the 50-way socket on its floor. Left out of the version that opens, which has the real one."""
    a, b, c, d, top, low = TUB
    ring = geo.rrect(b - a, d - c, 1.0, 2, (a + b) / 2, (c + d) / 2)
    out = [geo.loft("fill_tub", [geo.xy(ring, z) for z in (top, low)], m["case"], False, True)]
    x, y = SOCKET
    frame = geo.box("fill_socket", (74, 11.4, 11), (x, y, low), m["case"], 0.5, 1)
    geo.cut(frame, [geo.box("t", (68, 7.4, 12), (x, y, low + 2), None, 0)], m["void"])
    out.append(frame)
    for s in (-1, 1):
        out += [geo.box("fill_pin", (1.0, 1.0, 0.4), (x + (i - 12) * 2.54, y + s * 2.2, low + 9.4), m["gold"], 0) for i in range(25)]
        out.append(geo.box("fill_bar", (66, 1.7, 7.4), (x, y + s * 2.7, low + 2), m["black"], 0))
    return out


def middle(parts):
    co = [v.co for o in parts for v in o.data.vertices]
    return tuple((min(c[i] for c in co) + max(c[i] for c in co)) / 2 for i in range(3))


def controls(top, keys, at, low):
    """The placed parts; `at` is where the computer stands."""

    def lamp(name):
        p = named(keys, name)
        return {"of": "keys", "parts": p, "at": middle(p), "on": RED}

    x, y, z = at
    return {
        "lamp_power": lamp("lamppower"),
        "lamp_caps": lamp("lampcaps"),
        "flap_cartridge": {
            "of": "system",
            "parts": named(top, "door"),
            "at": (x + (HOLE[0] + HOLE[1]) / 2, y + HOLE[2] + GAP, z + low - THICK),
            "name": "Door of the cartridge slot",
            "open": {"axis": (1, 0, 0), "deg": -84, "time": 0.25},
        },
    }
