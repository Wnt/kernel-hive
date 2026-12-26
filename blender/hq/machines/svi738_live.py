"""What lights and opens on the Spectravideo SVI-738: the two lamps beside the cursor pads, the one in CAPS LOCK, the door of the
cartridge slot with the tub under it, and the sprung flap of the diskette drive. docs/lab/HQ-LIVE-PARTS.md; sources and estimates:
svi738.sources.md, "Lamps and parts that open". Places are in the machine's own frame; `controls` turns them with the machine.
"""

import geo
from commodore_live import named
from machines import svi738_layout as lay

RED = "#ff3038"
DOOR = (-45.4, 161.8, 56.6)  # middle of the hinge: lower front edge of the door
TUB = (115.0, 22.2, 57.3, 25.0)  # inner width and depth, top, floor
FLAP = (180.05, 201.0, 48.85)  # hinge of the drive's flap: its upper inner edge
ROOM = (155.1, 246.9, 42.2, 49.7, 176.1, 148.0)  # behind the diskette slot: y, y, z, z, mouth, end


def core(m):
    """Dark stand-in for the inside, with room for the tub."""
    ob = geo.box("fill_core", (340, 206, 26), (0, 160, 7), m["void"], 0)
    w, d, _, low = TUB
    geo.cut(ob, [geo.box("t", (w + 2, d + 2, 40), (DOOR[0], 171.6, low - 1.5), None, 0)], m["void"])
    return ob


def tub(m):
    """Cream tub under the door with the 50-way socket on its floor. Left out of the version that opens, which has the real frame."""
    w, d, top, low = TUB
    x, y = DOOR[0], 171.6
    shell = geo.loft("fill_tub", [geo.xy(geo.rrect(w, d, 0.6, 1, x, y), z) for z in (top, low)], m["case"], False, True)
    sx, half = lay.SLOT[0], lay.SLOT[2] * 1.27 + 4
    body = geo.box("fill_socket", (2 * half, 8.6, 10.0), (sx, y, low), m["black"], 0)
    geo.cut(body, [geo.box("t", (2 * half - 7, 3.0, 9), (sx, y, low + 3), None, 0)], m["void"])
    out = [shell, body]
    for s in (-1, 1):
        out += [geo.box("fill_pin", (1.1, 0.7, 0.3), (sx + (i - 12) * 2.54, y + s * 2.2, low + 10.0), m["zinc"], 0) for i in range(25)]
    return out


def room(m):
    """Dark room behind the diskette slot, with the edges of the drive's two guides."""
    a, b, c, d, x0, x1 = ROOM
    out = [geo.loft("fill_room", [geo.yz([(a, c), (b, c), (b, d), (a, d)], x) for x in (x0, x1)], m["void"], False, True)]
    for y in (a + 1.6, b - 1.6):
        out.append(geo.box("fill_guide", (22, 2.0, 1.6), (x1 + 14, y, c), m["drive2"], 0))
    return out


def middle(parts):
    co = [v.co for o in parts for v in o.data.vertices]
    return tuple((min(c[i] for c in co) + max(c[i] for c in co)) / 2 for i in range(3))


def controls(top, base, keys, pose):
    """The placed parts; `pose` is the leaning of the machine on its handle."""

    def lamp(of, obs, name):
        p = named(obs, name)
        return {"of": of, "parts": p, "at": middle(p), "on": RED}

    eject = named(base, "eject")
    return {
        "lamp_power": lamp("system", top, "lamppower"),
        "lamp_fd0": lamp("system", top, "lampdisk"),
        "lamp_caps": lamp("keys", keys, "caplamp"),
        "flap_cartridge": {
            "of": "system",
            "parts": named(top, "door"),
            "at": pose(DOOR),
            "name": "Door of the cartridge slot",
            "open": {"axis": (1, 0, 0), "deg": -87, "time": 0.25},
        },
        "flap_fd0": {
            "of": "system",
            "parts": named(base, "flap"),
            "at": pose(FLAP),
            "name": "Flap of the diskette drive",
            "open": {"axis": pose.turn((0, 1, 0)), "deg": 82, "time": 0.2},
        },
        "button_fd0": {"of": "system", "parts": eject, "at": middle(eject), "press": (-1.2, 0, 0), "name": "Eject button of the diskette drive"},
    }
