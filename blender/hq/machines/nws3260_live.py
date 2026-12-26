"""What works on the Sony NEWS NWS-3260: the three lamps under the screen, the memory door with four small lamps on the board behind
it, and the dust flap of the diskette drive (docs/lab/HQ-LIVE-PARTS.md). Sources: nws3260.sources.md, "Lamps and parts that open".

The memory door is loose: it turns over about its right edge and lies on the deck, metal side up, where a photo shows it.
The drive has no eject button, so nothing works its flap but a click on it.
What only shows when a part is open is named fill_<what>: the opened machine has a real board and drive and leaves it out.
"""

import geo

from machines import nws3260_case as case
from machines import nws3260_layout as lay
from machines.dim8100_live import tag
from machines.ibm_live import gather

LIT = "#8cf01e"  # off the lit ON lamp in photos
RED = "#ff1e3c"

ABOUT = {
    "lamp_power": {"on": LIT},
    "lamp_hd": {"on": LIT},
    "lamp_net": {"on": LIT},
    **{f"lamp_board_{i}": {"on": RED} for i in range(4)},
    "door_memory": {"name": "Memory door", "open": {"axis": (0, 1, 0), "deg": 180, "time": 0.9}},
    "flap_fd0": {"name": "Diskette flap", "open": {"axis": (0, 1, 0), "deg": 78, "time": 0.25}},
}
HINGES = {"door_memory": (case.DOOR[1], 0, case.DECKZ + 0.3), "flap_fd0": (170.8, 19.4, 38.5)}


def controls(groups):
    return gather(groups, ABOUT, HINGES)


def bay(m):
    """Memory bay: dark walls round a piece of the main board with its sockets, the four modules, two switches and the lamps."""
    z, (x0, x1, y0, y1) = lay.ZB, (-151.5, -19.0, -33.8, 58.0)
    xm, ym, w, d = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    walls = geo.box("fill_bay", (w + 2, d + 2, 47.3 - z + 2), (xm, ym, z - 2), m["dark"], 0)
    geo.cut(walls, [geo.box("i", (w, d, 60), (xm, ym, z - 1), None, 0)], m["dark"])
    # its front wall ends below the front bend of the door
    geo.cut(walls, [geo.box("l", (w + 9, 6, 20), (xm, y0 - 1, 43.9), None, 0)], m["dark"])
    out = [walls, geo.box("fill_board", (w, d, 0.8), (xm, ym, z - 0.8), m["pcb"], 0)]

    def b(size, at, col):
        out.append(geo.box("fill_part", size, at, m[col], 0))

    x = lay.at(lay.SIMMX, 0)[0]
    for i, sy in enumerate(lay.SIMMY):
        y = lay.at(0, sy)[1]
        b((98, 6.0, 7.2), (x, y, z), "cream")
        for s in (-1, 1):
            b((4.4, 5.6, 5.4), (x + s * 46.8, y, z + 7.2), "cream")
            b((1.0, 3.6, 9.4), (x + s * 49.8, y, z + 3.2), "tin")
        if i >= len(lay.SIMMY) - lay.FITTED:
            b((88.9, 1.3, 22), (x, y, z + 3.4), "pcb")
            for k in range(5):
                b((14, 0.5, 5.0), (x + (k - 2) * 17.5, y - 0.9, z + 15), "dark")
        else:
            b((80, 1.2, 0.2), (x, y, z + 7.2), "tin")  # its row of contacts
    for sx, sy, sw, sd, n in (lay.SW2, lay.SW3):
        b((sw, sd, 4.0), (*lay.at(sx, sy), z), "blue")
        for k in range(n):
            b((2.6, 1.2, 0.5), (*lay.at(sx, sy + (k - (n - 1) / 2) * 2.54), z + 4), "pwhite")
    b((9, 17, 0.3), (-28.4, 14, z), "pwhite")  # the 16MB label
    for i, (lx, ly) in enumerate(lay.LEDS):
        out += tag(f"lamp_board_{i}", geo.box("fill_led", (2.4, 1.7, 1.2), (*lay.at(lx, ly), z), m["chipled"], 0))
    return out


def drive_box(m):
    """Dark box behind the slot of the diskette drive, in the frame of its fascia (looking to +X)."""
    box = geo.box("fill_drive", (36, 99, 14), (-18.1, 0, -2), m["black"], 0)
    geo.cut(box, [geo.box("s", (36, 94, 9.2), (-15.1, 0, 0.0), None, 0)], m["dark"])
    return box


__all__ = ["bay", "controls", "drive_box", "tag"]
