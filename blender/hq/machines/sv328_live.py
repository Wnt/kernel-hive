"""What lights and opens on the Spectravideo SV-328: the lamps of CAPS LOCK and POWER ON, and the sprung door of the cartridge slot with
the shaft under it. docs/lab/HQ-LIVE-PARTS.md; sources and estimates: sv328.sources.md, "Lamps and parts that open".
"""

import geo
from commodore_live import named

RED = "#ff1f4a"  # behind red tape: a red that leans to pink
HOLE = (63.5, 130.4, 156.4, 177.2)  # x, x, y, y: the floor of the pocket
TOP, THICK, GAP = 61.5, 1.8, 0.25
SHAFT = (60.0, 134.4, 155.4, 182.0, 59.1, 27.5)  # x, x, y, y, top, floor
SOCKET = (94.7, 168.9)


def hole(grow=0.0, z0=50.0, z1=TOP + 0.5):
    a, b, c, d = HOLE if not grow else SHAFT[:4]
    return geo.box("t", (b - a + 2 * grow, d - c + 2 * grow, z1 - z0), ((a + b) / 2, (c + d) / 2, z0), None, 0)


def door(m):
    a, b, c, d = HOLE
    return geo.box("door", (b - a - 2 * GAP, d - c - 2 * GAP, THICK), ((a + b) / 2, (c + d) / 2, TOP - THICK), m["case"], 0)


def shaft(m):
    """Cream shaft down to the board with the 30-way socket. Left out of the version that opens, which has the real one."""
    a, b, c, d, top, low = SHAFT
    ring = [(a, c), (b, c), (b, d), (a, d)]
    x, y = SOCKET
    out = [geo.loft("fill_shaft", [geo.xy(ring, z) for z in (top, low)], m["case"], False, False)]
    out.append(geo.box("fill_floor", (b - a, d - c, 0.5), ((a + b) / 2, (c + d) / 2, low - 0.5), m["void"], 0))
    body = geo.box("fill_socket", (46.6, 10.6, 11), (x, y, low), m["teal"], 0)
    geo.cut(body, [geo.box("t", (40.4, 1.9, 9), (x, y, low + 3), None, 0)], m["void"])
    out.append(body)
    for s in (-1, 1):
        out += [geo.box("fill_pin", (1.3, 1.7, 0.4), (x + (i - 7) * 2.536, y + s * 2.0, low + 10.8), m["brass"], 0) for i in range(15)]
    return out


def middle(parts):
    co = [v.co for o in parts for v in o.data.vertices]
    return tuple((min(c[i] for c in co) + max(c[i] for c in co)) / 2 for i in range(3))


def controls(top, keys, at):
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
            "at": (x + (HOLE[0] + HOLE[1]) / 2, y + HOLE[2] + GAP, z + TOP - THICK),
            "name": "Door of the cartridge slot",
            "open": {"axis": (1, 0, 0), "deg": -84, "time": 0.25},
        },
    }
