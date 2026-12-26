"""What works on the SGI O2 set (docs/lab/HQ-LIVE-PARTS.md): the lamp beside the power button, the CD tray with its eject button
and the lock lamps of the keyboard. Sources: o2.sources.md, "Lamps and parts that open".

The blue panel over the CD-ROM drive is no door: it is snapped on the front of the tray and rides out with it. What only shows
when the tray is out is named fill_<what>: near.glb keeps it, while the case and the opened machine, which has a drive of its
own, leave it out. The drawing code marks the objects of a control with `tag`. Own frame of the machine, as in o2_case.
"""

import geo

from machines import o2_case as case
from machines.ibm_live import gather, tag

LIT = "#cdf51a"  # yellow-green, off the lit power lamp in two photos of running machines
OUT = 135.0
FACE = -97.0  # y of the drive's own front
FRONT = -108.0  # y of the tray's front, where the bracket of the blue panel begins
TRAY = (124.0, 150.0, 259.6, 272.6)  # width, length, foot and top
SPINDLE = FRONT + 71.0

LOCKS = {f"lamp_{n}": {"on": LIT} for n in ("num", "caps", "scroll")}
PARTS = {
    "lamp_power": {"on": LIT, "amber": "#ffa31a", "red": "#ff2a18"},
    **LOCKS,
    "tray_cd": {"name": "CD-ROM tray", "open": {"move": (0, -OUT, 0), "time": 1.6}},
    "button_cd": {"press": (0, 1.2, 0), "works": "tray_cd", "rides": "tray_cd"},
}


def front(x, z):
    """The inner face of the blue panel."""
    return case.front_y(x, z) + case.WALL


def tray(m):
    """What goes out with the blue panel: its bracket and the whole tray, with the hollows for discs of 12 and 8 cm."""
    w, length, z0, z1 = TRAY
    deck = geo.box("fill_tray", (w, length, z1 - z0), (0, FRONT + length / 2, z0), m["tray"], 0.5, 1)
    for r, deep in ((60.5, 1.9), (41.0, 3.0)):
        geo.cut(deck, [geo.cylinder("s", r, z1 - deep, z1 + 4, "z", None, (0, SPINDLE), 48)], m["tray"])
    bow = [(x, SPINDLE - (24.0**2 - x * x) ** 0.5) for x in (-24, -22, -17, -9, 0, 9, 17, 22, 24)]
    laser = [*bow, (24, SPINDLE + 14), (30, SPINDLE + 18), (30, SPINDLE + 100), (-30, SPINDLE + 100), (-30, SPINDLE + 18), (-24, SPINDLE + 14)]
    holes = [geo.cylinder("s", 7.5, z0 - 2, z1 + 4, "z", None, (s * 43, SPINDLE - 2), 20) for s in (-1, 1)]
    geo.cut(deck, [geo.prism("s", laser, "z", z0 - 2, z1 + 4, None), *holes], m["tray"])
    rails = [geo.box("s", (3, length + 9, 2.0), (s * (w / 2 + 0.4), FRONT + length / 2, z0 + 6.6), None, 0) for s in (-1, 1)]
    geo.cut(deck, rails, m["tray"])
    xs = [-61, -46, -30, -15, 0, 15, 30, 46, 61]
    rings = []
    for z in (z0 - 1.6, z1 - 1.4):
        rings.append([geo.Vector((x, front(x, z) - 0.4, z)) for x in xs] + [geo.Vector((x, FRONT + 0.2, z)) for x in (61, -61)])
    bracket = geo.loft("fill_bracket", rings, m["blue"])
    hole = geo.loft("fill_behind", [[geo.Vector((x, front(x, z) + d, z)) for x, z in case.oval(48, 260.8, 12, 5.4)] for d in (0.1, 0.7)], m["void"])
    return tag("tray_cd", deck, bracket, hole)


def well(m):
    """What the blue panel hides: the sides behind the gap in the skin and the front of the drive with the tray's slot."""
    line = [(x, z) for x, z in case.chaikin(case.DOOR, 1, False)]
    rings = []
    for f in (0.0, 0.3, 1.0):
        inner, outer = [], []
        for x, z in line:
            for ring, k in ((inner, 2.2), (outer, 3.4)):
                px, pz = x + k * (1 if x > 0 else -1) * min(1, abs(x) / 50), z - k * max(0.0, min(1.0, (275 - z) / 18))
                y = front(px, min(pz, 286)) + 0.1
                y += (FACE + 0.5 - y) * f
                ring.append(geo.Vector((px, y, min(pz, case.roof(px, y) - 3.2))))
        rings.append([*inner, *outer[::-1]])
    side = geo.loft("fill_well", rings, m["blk"])
    top = [(x, case.roof(x, FACE) - 3.0) for x in (71, 60, 45, 30, 15, 0, -15, -30, -45, -60, -71)]
    face = geo.prism("fill_drive", [(-71, 246), (71, 246), *top], "y", FACE, FACE + 2, m["dark"])
    body = geo.box("fill_drive", (138, 160, 34), (0, FACE + 82, 249), m["dark"], 0)
    _w, _l, z0, z1 = TRAY
    for ob in (face, body):
        geo.cut(ob, [geo.box("s", (127.4, 166, z1 - z0 + 4.4), (0, FACE + 75, z0 - 2.4), None, 0)], m["black"])
    return [side, face, body]


def controls(system, keyboard):
    return gather({"system": system, "keyboard": keyboard}, PARTS, {})
