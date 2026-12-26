"""What lights and opens on the Panasonic FS-A1GT set: the six lamps of the front window, the autofire lamp, the flap of the upper
cartridge slot with the shaft under it, and the sprung flap of the disk slot. docs/lab/HQ-LIVE-PARTS.md; sources and estimates:
fsa1gt.sources.md, "Lamps and parts that open".
"""

import geo
from commodore_live import named

RED = "#ff2f28"
LAMPS = ("power", "caps", "kana", "pause", "turbo", "fd0")  # in the window, from the left
SHAFT = (-107.3, 15.3, 151.3, 180.6, 61.9, 32.0)  # x, x, y, y, top, floor
SLIT = (93.6, 189.4, 40.4, 48.6, 201.2, 172.0)  # room behind the disk slot: y, y, z, z, mouth, end


def lenses(m, z):
    """The dark lamps over the labels, flat on the window; strip coordinates."""
    return [geo.box(f"lamp{i}", (2.1, 1.7, 0.25), (86.35 + i * 15.95, 19.55, z), m["redoff"], 0) for i in range(6)]


def shaft(m):
    """Shaft under the lid with the 50-way connector at its floor. Left out of the version that opens, which has the real one."""
    a, b, c, d, top, low = SHAFT
    ring = [(a, c), (b, c), (b, d), (a, d)]
    x, y = (a + b) / 2, 165.0
    body = geo.box("fill_plug", (76, 9.0, 11), (x, y, low), m["soft"], 0)
    geo.cut(body, [geo.box("t", (69, 2.6, 9), (x, y, low + 4), None, 0)], m["void"])
    out = [geo.loft("fill_well", [geo.xy(ring, z) for z in (top, low)], m["void"], False, True), body]
    for s in (-1, 1):
        out += [geo.box("fill_pin", (1.1, 0.8, 0.3), (x + (i - 12) * 2.54, y + s * 2.1, low + 11), m["chrome"], 0) for i in range(25)]
        out.append(geo.box("fill_rail", (3.0, 12.0, 22), (x + s * 58.6, y, low), m["soft"], 0))
    return out


def room():
    """What is cut out of the mouldings for the room behind the disk slot."""
    a, b, c, d, x0, x1 = SLIT
    return geo.box("t", (x0 + 0.6 - x1, b - a + 0.4, d - c + 0.4), ((x0 + 0.6 + x1) / 2, (a + b) / 2, c - 0.2), None, 0)


def slit(m):
    """Dark room behind the disk slot, with the edges of the drive's two guides."""
    a, b, c, d, x0, x1 = SLIT
    out = [geo.loft("fill_slit", [geo.yz([(a, c), (b, c), (b, d), (a, d)], x) for x in (x0, x1)], m["void"], False, True)]
    for y in (a + 2.2, b - 2.2):
        out.append(geo.box("fill_guide", (20, 1.6, 1.4), (x1 + 14, y, c), m["soft"], 0))
    return out


def middle(parts):
    co = [v.co for o in parts for v in o.data.vertices]
    return tuple((min(c[i] for c in co) + max(c[i] for c in co)) / 2 for i in range(3))


def controls(top, base, lid, at):
    """The placed parts of the set; `at` is where the computer stands."""

    def lamp(name):
        p = named(top, name)
        return {"of": "system", "parts": p, "at": middle(p), "on": RED}

    x, y, z = at
    eject = named(top, "eject")
    return {
        **{f"lamp_{n}": lamp(f"lamp{i}") for i, n in enumerate(LAMPS)},
        "lamp_autofire": lamp("led"),
        "flap_cartridge": {
            "of": "system",
            "parts": lid,
            "at": (x, y + 180.4, z + 65.8),
            "name": "Lid of the upper cartridge slot",
            "open": {"axis": (1, 0, 0), "deg": -92, "time": 0.4},
        },
        "flap_fd0": {
            "of": "system",
            "parts": named(base, "shutter"),
            "at": (x + 201.9, y + 141.5, z + 47.6),
            "name": "Flap of the disk drive",
            "open": {"axis": (0, 1, 0), "deg": 82, "time": 0.2},
        },
        "button_fd0": {"of": "system", "parts": eject, "at": middle(eject), "press": (-1.2, 0, 0), "name": "Eject button of the disk drive"},
    }
