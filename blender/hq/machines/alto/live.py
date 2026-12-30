"""What works on the Alto II: the four lamps and the cartridge door of its Diablo 31 disk drive (docs/lab/HQ-LIVE-PARTS.md).
Sources: sources.md, "Lamps and parts that open". The display, the keyboard, the keyset and the mouse have no lamps.

The door is the whole window with its three bars and two side plates. It hangs on a screw at each lower front corner and
falls forward; the black panel with the switch and the lamps stays where it is. Cabinet frame, see alto_cabinet.
"""

import geo

from machines.shared.ibm_live import gather, tag

LAMPS = {  # from the left; the words stand on the lip below them
    "lamp_load": {"on": "#fff0c8"},
    "lamp_ready": {"on": "#ffe02e"},
    "lamp_check": {"on": "#ff7a1e"},
    "lamp_power": {"on": "#ff2c1c"},
}
PARTS = {"door_disk": {"name": "Cartridge door", "open": {"axis": (1, 0, 0), "deg": 98.5, "time": 0.7}}}
AXLE = (0.0, -68.0, 407.0)
MOUTH = (192.0, 474.0, 524.0, 96.0)  # slot for the cartridge: half its width, foot, top, depth


def controls(parts, cabinet):
    """`cabinet` is where the cabinet's own frame stands on the desk."""
    at = tuple(a + b for a, b in zip(cabinet, AXLE, strict=True))
    return gather({"cabinet": parts}, LAMPS | PARTS, {"door_disk": at})


def cheeks(m, y):
    """Side plates of the door: they run on down beside the ends of the panel to the screw they turn on. `y` is the front."""
    side = [
        (y - 0.9, 541),
        (y - 0.9, 451),
        (y + 3.8, 451),
        (y + 3.8, 403.5),
        (y + 8, 403.5),
        (y + 12, 412),
        (y + 28, 421),
    ]
    side += [(y + 48, 421), (-4, 414), (-4, 541)]
    return [geo.prism("doorcheek", side, "x", *sorted((s * 202.5, s * 203.0)), m["alu"]) for s in (-1, 1)]


def mouth(m, *walls):
    """Open the dark slot for the cartridge in the blocks `walls` behind the door."""
    half, low, top, deep = MOUTH
    for ob in walls:
        geo.cut(ob, [geo.box("s", (2 * half, deep + 14, top - low), (0, (deep - 14) / 2, low), None, 0)], m["black"])


__all__ = ["cheeks", "controls", "mouth", "tag"]
