"""What works on the RS/6000 40P set: its lamps, the front door, and behind it the drawer of the CD-ROM drive, the flap and the
eject key of the diskette drive (docs/lab/HQ-LIVE-PARTS.md). Sources: rs6000.sources.md, "Lamps and parts that open".

The CD-ROM drive is Toshiba's slim XM-4101B. Its whole front, with jack, wheel and eject key, is the front of the drawer and
slides out between the two strips; no joint of a tray shows in any photo. The eject key travels with it, so the drawer
itself is what one clicks. Lamps cannot travel: the drive's lens stands on a light rod behind its window (ESTIMATE).
Unit frame of rs6000_front; `y` is the face of the drive.
"""

import math

import geo

from machines.ibm_live import gather, lock_lamps, tag

LIT = "#a8dc2e"  # both lamps lit in the brochure, the power lamp in a video frame
GREEN = "#7be03a"

LAMPS = {
    "lamp_power": {"on": LIT},
    "lamp_hd": {"on": LIT},
    "lamp_cd": {"on": GREEN},
    "lamp_fd0": {"on": GREEN},
    "lamp_num": {"on": GREEN},
    "lamp_caps": {"on": GREEN},
    "lamp_scroll": {"on": GREEN},
}
DOOR = "door_front"
PARTS = {
    DOOR: {"name": "Front door", "open": {"axis": (1, 0, 0), "deg": 88, "time": 0.6}},
    "tray_cd": {"name": "CD-ROM drawer", "open": {"move": (0, -130, 0), "time": 1.2}, "behind": DOOR},
    "flap_fd0": {"name": "Diskette flap", "open": {"axis": (1, 0, 0), "deg": 82, "time": 0.25}, "behind": DOOR},
    "button_fd0": {"press": (0, 1.6, 0), "behind": DOOR},
}
FACE = (44.6, 188.0, 84.2, 108.5)  # front of the CD-ROM drive: x0, x1, z0, z1
MOUTH = (47.0, 185.6, 86.4, 107.0)  # the opening behind it
WINDOW = (136.4, 140.4, 91.3, 93.2)
FLAP_Z = 107.0  # height of the axis the flap turns about


def controls(groups, unit, hinge, face35):
    """`unit` is where the case stands on the desk, `hinge` the door's, `face35` the depth of the diskette drive's front."""
    turn = {DOOR: hinge, "flap_fd0": (0, face35 + 1.9, FLAP_Z)}
    return gather(
        groups, LAMPS | PARTS, {n: tuple(a + b for a, b in zip(unit, p, strict=True)) for n, p in turn.items()}
    )


def block(name, x0, x1, y0, y1, z0, z1, mat=None, r=0.0):
    return geo.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, r, 1)


def inset(pts, d):
    """Outline drawn in by d on every side."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1], strict=True))
    s, n, out = (1 if area > 0 else -1), len(pts), []
    for i in range(n):
        (ax, az), (bx, bz), (cx, cz) = pts[i - 1], pts[i], pts[(i + 1) % n]
        u, v = geo.Vector((bx - ax, bz - az)).normalized(), geo.Vector((cx - bx, cz - bz)).normalized()
        p, q = geo.Vector((-u.y, u.x)) * s, geo.Vector((-v.y, v.x)) * s
        k = (p + q) * (d / (1 + p.dot(q)))
        out.append((bx + k.x, bz + k.y))
    return out


def flap(m, ob, shape, y):
    """Opens the diskette drive's front `ob` behind the outline `shape` and hangs the flap in it."""
    x0, x1 = min(p[0] for p in shape), max(p[0] for p in shape)
    geo.cut(ob, [block("s", x0 - 0.4, x1 + 0.4, y + 1.8, y + 27.5, 99.1, 108.7)], m["void"])
    geo.cut(ob, [geo.prism("s", shape, "y", y - 1, y + 2.4, None)])
    out = tag("flap_fd0", geo.prism("fdflap", inset(shape, 0.22), "y", y + 1.0, y + 2.0, m["drive"]))
    for a, b in ((x0 - 0.2, x0 + 3.0), (x1 - 3.0, x1 + 0.2)):  # what a diskette slides on
        out.append(block("fill_guide", a, b, y + 11, y + 27, 99.0, 99.9, m["fan"]))
    return out


def lens(m, name, control, rect, y0, y1):
    x0, x1, z0, z1 = rect
    return tag(control, block(name, x0 + 0.15, x1 - 0.15, y0, y1, z0 + 0.15, z1 - 0.15, m["lampoff"]))


def drawer(m, front, y):
    """Cuts the drive's front loose as the front of a drawer: (what moves with it, what stays)."""
    a, b, c, d = MOUTH
    window = [block("s", *WINDOW[:2], y - 1, y + 170, *WINDOW[2:])]
    geo.cut(front, window, m["void"])
    top, cy, deep = 101.8, y + 67.0, y + 154.0
    mid = (a + b) / 2
    body = block("fill_drawer", a + 0.7, b - 0.7, y + 3.4, deep, c + 0.8, top, m["plug"])
    geo.cut(body, [geo.cylinder("s", 60.8, top - 2.2, top + 3, "z", None, (mid, cy), 48)], m["plug"])
    slot = [(mid + 9 * math.cos(q), cy - 13 + 9 * math.sin(q)) for q in (math.pi * i / 8 for i in range(8, 17))]
    slot += [(mid + 9, cy + 40), (mid - 9, cy + 40)]
    geo.cut(body, [geo.prism("s", slot, "z", top - 6, top + 1, None)], m["void"])
    geo.cut(body, [block("s", *WINDOW[:2], y + 2, deep + 2, *WINDOW[2:])], m["void"])
    hub = [geo.cylinder("fill_hub", 15.5, top - 5.5, top - 1.9, "z", m["fan"], (mid, cy), 28),
           geo.cylinder("fill_hub", 7.2, top - 2, top + 0.6, "z", m["nickel"], (mid, cy), 24, 0.6),
           block("fill_laser", mid - 6.5, mid + 6.5, cy + 19, cy + 33, top - 5.5, top - 3.0, m["nickel"], 0.4),
           geo.cylinder("fill_eye", 2.6, top - 3.2, top - 2.3, "z", m["void"], (mid, cy + 26), 14)]  # fmt: skip
    sleeve = block("cdsleeve", FACE[0], FACE[1], y + 4.0, 52, FACE[2], FACE[3], m["drive"])
    geo.cut(sleeve, [block("s", a, b, y + 3, 53, c, d)], m["void"])
    well = block("fill_well", a - 1.2, b + 1.2, 51.8, y + 162, c - 1.2, d + 1.0, m["void"])
    geo.cut(well, [block("s", a, b, 50, y + 160, c, d)], m["void"])
    x0, x1, z0, z1 = WINDOW
    rod = block("fill_rod", x0 + 0.6, x1 - 0.6, y + 2.0, y + 160.5, z0 + 0.4, z1 - 0.4, m["fan"])
    return [body, *hub], [sleeve, well, rod, *lens(m, "cdlamp", "lamp_cd", WINDOW, y + 0.7, y + 2.2)]


__all__ = ["FACE", "controls", "drawer", "flap", "lens", "lock_lamps", "tag"]
