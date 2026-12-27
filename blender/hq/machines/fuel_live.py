"""What works on the Silicon Graphics Fuel (docs/lab/HQ-LIVE-PARTS.md): the light bar, the front door, the CD-ROM drive behind it
and the lock lamps of the keyboard. Sources: fuel.sources.md, "Lamps and parts that open".

What only shows when the tray is out is named fill_<what>: near.glb keeps it, while the case and the opened machine, which has
a drive of its own, leave it out. The drawing code marks the objects of a control with `tag`. Own frame of the tower.
"""

import geo

from machines import fuel_front as front
from machines.ibm_live import gather, tag

LOCK = "#a6f04a"
OUT = 140.0
DOOR = "door_front"

LOCKS = {f"lamp_{n}": {"on": LOCK} for n in ("num", "caps", "scroll")}
PARTS = {
    "lamp_power": {"on": "#f1edff", "red": "#ff2a3c"},
    "lamp_cd": {"on": "#7dff5a"},
    **LOCKS,
    DOOR: {"name": "Front door", "open": {"move": (2, -3, 0), "axis": front.LEAN, "deg": 100, "time": 0.8}},
    "tray_cd": {"name": "CD-ROM tray", "open": {"move": (0, -OUT, 0), "time": 1.6}, "behind": DOOR},
    "button_cd": {"press": (0, 1.2, 0), "works": "tray_cd", "behind": DOOR},
}

FACE = 49.7  # y of the drive's face
X0, X1, _Z0, TOP = front.CD
MID = (X0 + X1) / 2
FOOT, HEAD = TOP - 20.6, TOP - 7.6  # the tray in its slot


def tray(m):
    """The tray behind its front: the hollows for discs of 12 and 8 cm, the hole of the spindle and the laser's slot."""
    w, length, y0 = 128.0, 152.0, FACE + 3.7
    spindle = y0 + 72.0
    deck = geo.box("fill_tray", (w, length, HEAD - FOOT), (MID, y0 + length / 2, FOOT), m["grey"], 0.5, 1)
    for r, deep in ((60.5, 1.9), (41.0, 3.0)):
        geo.cut(deck, [geo.cylinder("s", r, HEAD - deep, HEAD + 4, "z", None, (MID, spindle), 48)], m["grey"])
    bow = [(x, spindle - (23.0**2 - x * x) ** 0.5) for x in (-23, -21, -16, -8, 0, 8, 16, 21, 23)]
    slot = [*bow, (23, spindle + 14), (17.5, spindle + 20), (17.5, spindle + 100), (-17.5, spindle + 100), (-17.5, spindle + 20), (-23, spindle + 14)]
    geo.cut(deck, [geo.prism("s", [(MID + x, y) for x, y in slot], "z", FOOT - 2, HEAD + 4, None)], m["grey"])
    rails = [geo.box("s", (3, length + 9, 2.0), (MID + s * (w / 2 + 0.4), y0 + length / 2, FOOT + 6.4), None, 0) for s in (-1, 1)]
    geo.cut(deck, rails, m["grey"])
    return tag("tray_cd", deck)


def well(m):
    """The drive behind its face: a closed dark box round the tray."""
    body = geo.box("fill_drive", (X1 - X0 - 1, 168, 40), (MID, FACE + 8 + 84, TOP - 41), m["dark"], 0)
    geo.cut(body, [geo.box("s", (135, 320, 17.2), (MID, FACE, TOP - 21.6), None, 0)], m["void"])
    return [body]


def controls(at, system, keyboard):
    """`at`: where the tower stands on the desk."""
    hx, hy = front.HINGE
    return gather({"system": system, "keyboard": keyboard}, PARTS, {DOOR: (at[0] + hx, at[1] + hy, 410.0)})
