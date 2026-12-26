"""What works on the Sun SPARCstation 5 set: its lamps, the CD tray and the diskette flap (docs/lab/HQ-LIVE-PARTS.md).
Sources: ss5.sources.md, "Lamps and parts that open". Both drives look out of the machine's right side, so the drawer comes out in +x.

The CD-ROM drive is Toshiba's slim XM-4101B, as in rs6000_live.py: its whole front, with jack, wheel and eject key, is the front
of the drawer and slides out between two strips. The drawer itself is what one clicks. Its lamp cannot travel: the lens stands
on a light rod behind its window (ESTIMATE). The drive is drawn looking to -y, x counted from the machine's front, then turned.
"""

import math

import geo
import ports as pt
import sun
from parts import mark

GREEN = "#5fe03c"
LAMPS = {
    "lamp_power": {"on": "#b4f02a"},
    "lamp_cd": {"on": GREEN},
    "lamp_monitor": {"on": GREEN},
    "lamp_caps": {"on": GREEN},
    "lamp_num": {"on": GREEN},
    "lamp_scroll": {"on": GREEN},
    "lamp_compose": {"on": GREEN},
}
PARTS = {
    "tray_cd": {"name": "CD-ROM drawer", "open": {"move": (130, 0, 0), "time": 1.2}},
    "flap_fd0": {"name": "Diskette flap", "open": {"axis": (0, 1, 0), "deg": 78, "time": 0.25}},
}
FACE = sun.W / 2 - 1.4  # of both drive bezels, in the unit's own frame
FLAP = (FACE - 6.4, -sun.D / 2 + 93.1, 21.2)  # hinge
STRIPS = (17.8, 166.6)  # outer ends of the two fixed strips
FRONT = (22.4, 162.0, 35.6, 61.2)  # the drawer's front between them: x0, x1, z0, z1
MOUTH = (24.8, 159.6, 37.8, 59.4)  # the opening behind it
WINDOW = (108.7, 112.5, 43.0, 44.8)
KEYS = {"Caps Lock": "caps", "Num\nLock": "num", "Scroll\nLock": "scroll", "Com-\npose": "compose"}


def block(name, x0, x1, y0, y1, z0, z1, mat=None, r=0.0):
    return geo.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, r, 1)


def turned(parts, f):
    return [geo.move(ob, (FACE, f, 0), (0, 0, 90)) or ob for ob in parts]


def cd_front(m, arts, f):
    """Face of the drawer with all that rides on it, the two strips, the frame of the opening and the lamp."""
    c, d = m["cream"], m["dark"]
    x0, x1, z0, z1 = FRONT
    face = block("cdface", x0, x1, 0, 3.4, z0, z1, c, 0.5)
    geo.cut(face, [block("s", *WINDOW[:2], -1, 5, *WINDOW[2:]), block("s", 65.6, 80.9, -1, 5, 41.7, 46.9),
                   geo.cylinder("s", 0.8, -1, 2.6, "y", None, (148.0, 51.7), 10), geo.cylinder("s", 3.0, -1, 2.6, "y", None, (51.6, 44.3), 18)], d)  # fmt: skip
    geo.cut(face, [block("s", 127.2, 141.9, -1, 2, 41.4, 45.7)], d)
    ring = [
        geo.xz(pt.at(pt.circle(r, 18), 51.6, 44.3), y) for r, y in ((2.95, 0.4), (2.95, -0.3), (1.9, -0.3), (1.8, 2.4))
    ]
    wheel = geo.cylinder("wheel", 8.6, 42.7, 45.9, "z", m["wheel"], (73.3, 7.9), 40)
    teeth = [73.3 + 8.6 * math.sin(a) for a in (-0.75, -0.55, -0.35, -0.15, 0.05, 0.25, 0.45, 0.65)]
    geo.cut(
        wheel,
        [
            block("s", x - 0.12, x + 0.12, -2, 0.2 + 8.1 * (1 - math.cos(math.asin((x - 73.3) / 8.6))), 42, 47)
            for x in teeth
        ],
        d,
    )
    moving = [face, block("cdeject", 127.5, 141.6, -0.7, 1.9, 41.7, 45.4, c, 0.4), wheel,
              geo.loft("cdjack", ring, m["strip"], False, False)]  # fmt: skip
    for name, h, x, z in (("i_phones2", 4.9, 44.1, 44.5), ("i_wedge", 2.1, 73.0, 48.4)):
        moving.append(mark(m, arts, name, h, (x, -0.05, z)))
    for ob in moving:
        ob.name = "live_tray_cd"
    sleeve = block("cdsleeve", x0, x1, 4.0, 12, z0, z1, c)
    geo.cut(sleeve, [block("s", *MOUTH[:2], 3, 14, *MOUTH[2:])], d)
    still = [
        sleeve,
        block("cdstrip", STRIPS[0], x0 - 0.5, 0, 12, z0 - 0.2, z1, c, 0.5),
        block("cdstrip", x1 + 0.5, STRIPS[1], 0, 12, z0 - 0.2, z1, c, 0.5),
    ]
    a, b, u, v = WINDOW
    still.append(block("live_lamp_cd", a + 0.15, b - 0.15, 0.7, 2.2, u + 0.15, v - 0.15, m["led"]))
    return turned([*moving, *still], f)


def fakes(m, f):
    """What the shut machine has behind the two fronts: the drawer's body and a dark box for each drive."""
    a, b, c, d = MOUTH
    mid, cy, top, deep, dark, tray = (a + b) / 2, 67.0, 53.4, 154.0, m["dark"], m["trayin"]
    body = block("live_tray_cd", a + 0.7, b - 0.7, 3.4, deep, c + 0.6, top, tray)
    geo.cut(body, [geo.cylinder("s", 60.8, top - 2.2, top + 3, "z", None, (mid, cy), 48)], tray)
    slot = [(mid + 9 * math.cos(q), cy - 13 + 9 * math.sin(q)) for q in (math.pi * i / 8 for i in range(8, 17))]
    slot += [(mid + 9, cy + 40), (mid - 9, cy + 40)]
    geo.cut(body, [geo.prism("s", slot, "z", top - 6, top + 1, None)], dark)
    geo.cut(body, [block("s", *WINDOW[:2], 2, deep + 2, *WINDOW[2:])], dark)
    geo.cut(body, [geo.cylinder("s", 9.2, 41.4, 47.2, "z", None, (73.3, 7.9), 24)], dark)  # the wheel's room
    hub = [geo.cylinder("live_tray_cd", 15.5, top - 5.5, top - 1.9, "z", m["wheel"], (mid, cy), 28),
           geo.cylinder("live_tray_cd", 7.2, top - 2, top + 0.6, "z", m["strip"], (mid, cy), 24, 0.6),
           block("live_tray_cd", mid - 6.5, mid + 6.5, cy + 19, cy + 33, top - 5.5, top - 3.0, m["strip"], 0.4),
           geo.cylinder("live_tray_cd", 2.6, top - 3.2, top - 2.3, "z", dark, (mid, cy + 26), 14)]  # fmt: skip
    well = block("fill_well", a - 1.2, b + 1.2, 11.8, 162, c - 1.2, d + 1.2, dark)
    geo.cut(well, [block("s", a, b, 10, 160, c, d)], dark)
    x0, x1, z0, z1 = WINDOW
    rod = block("fill_rod", x0 + 0.6, x1 - 0.6, 2.0, 160.5, z0 + 0.4, z1 - 0.4, m["wheel"])
    low = block("fill_well", 45.5, 141.0, 7.9, 109, 6.5, 24.0, dark)
    geo.cut(low, [block("s", 47.0, 139.5, 6, 107, 8, 22.5)], dark)
    joint = block("fill_joint", *STRIPS, 6, 12.5, 32.5, 36.5, dark)  # the dark line between the two drives
    return turned([body, *hub, well, rod, low, joint], f)


def pocket(ob, f, mat):
    """Room for `fakes` in the solid body `ob`."""
    geo.cut(ob, turned([block("c", 20, 164.5, 3, 164, 35.4, 62.2)], f), mat)
    geo.cut(ob, turned([block("c", 44, 142.5, 3, 111, 5.4, 25)], f), mat)


def key_lamps(caps, keys, mat):
    """A lens on the printed lamp mark of each lock key. `caps` still lies flat."""
    out = []
    for k in keys:
        text = next((i[4] for i in k.items if i[4] in KEYS), None) if k.items else None
        if text is None:
            continue
        _, x, y, size, _ = next(i for i in k.items if i[0] == "dot")
        px = k.x + sun.TOPCUT[0] / 2 + x + size / 2
        py = -(k.y + sun.TOPCUT[1] / 2 + y + size / 2) + 0.8
        hit, at, _, _ = caps.ray_cast((px, py, 40), (0, 0, -1))
        if not hit:
            raise ValueError(f"no key under the lamp of {text!r}")
        out.append(
            geo.cylinder(f"live_lamp_{KEYS[text]}", size / 2 + 0.1, at.z - 0.3, at.z + 0.14, "z", mat, (px, py), 12)
        )
    return out
