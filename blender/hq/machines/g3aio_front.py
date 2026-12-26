"""Front door of the Power Macintosh G3 All-in-One: speaker grilles, headphone sockets, volume rocker, power lamp, the openings of the
Zip and floppy drives, the CD-ROM drive with its tray, badge and eject button. Frame and shapes: g3aio_form.py; places: g3aio.sources.md."""

import math

import geo
import ports
from commodore_live import named
from machines import g3aio_form as f
from machines.apple_live import lamp
from machines.g3aio_case import both, caster, skin

try:
    from mathutils import Vector
except ImportError:
    Vector = None

ROW = 179.5  # height of the sockets, the rocker and the lamp
JACKS = (-102.0, 102.0)
ROCKER, LED = 0.8, (15.4, 179.5)
SLOTS = {"zip": (-55.6, 147.6), "floppy": (58.4, 147.6)}
CD = (67.5, 89.0, 114.8)  # half width, foot and top of the recess on the face
INNER = (64.5, 97.0, 114.4)  # the same at the drive
DEPTH = 15.0  # of the drive's own front behind the face
TRAY = (126.0, 99.6, 113.6)  # width, foot and top of the tray's front
OUT = 134.0
BADGE = (0.0, 75.6, 42.4, 13.4)
CLIP, BUSY = (25.8, 83.4), (40.4, 82.8)
EJECT = (52.6, 77.6)
GRILLE = (121.6, 159.0, 64.6, 187.0)


def foot(s):
    """Lower edge of the door; s = 0 in the middle, 1 at the side."""
    return 54.0 + 4.0 * s * s + 13.0 * max(0.0, (s - 0.9) / 0.1) ** 2


def face(x, z):
    return f.surface(x, z)


def shell(m):
    ref = both(f.plan(110, f.seam(110)))
    n, end = len(ref), ref[-1][0]
    rows = []

    def row(up, inward):
        out = []
        for i in range(n):
            s = abs(ref[i][0]) / end
            z = up(foot(s)) if callable(up) else up
            line = both(f.plan(z, f.seam(z)))
            (ax, ay), (bx, by) = line[max(0, i - 1)], line[min(n - 1, i + 1)]
            d = math.hypot(bx - ax, by - ay)
            x, y = line[i]
            out.append(Vector((x - (by - ay) / d * inward, y + (bx - ax) / d * inward, z)))
        return out

    r = 9.0
    rows.append(row(lambda q: q, 16.0))
    for t in (0, 25, 50, 72, 90):
        a = math.radians(t)
        rows.append(row(lambda q, a=a: q + r * (1 - math.cos(a)), r * (1 - math.sin(a))))
    for t in (0.12, 0.3, 0.5, 0.7, 0.86, 1.0):
        rows.append(row(lambda q, t=t: q + r + (f.JOINT - 0.5 - q - r) * t, 0.0))
    return skin("door", rows, m["case"], (0, -1, 0))


def lens(cx, cz, half, base, up, down, n=22, square=False):
    """Outline of a drive slot: a long lens with a swelling in the middle. Upper edge from left to right, then the lower one back."""
    ts = [math.sin(math.pi / 2 * (2 * i / n - 1)) for i in range(n + 1)]

    def h(x, bump):
        e = max(0.0, abs(x) - (half - base)) / base
        r = base * math.sqrt(max(0.0, 1 - e * e)) if not square else base
        return max(0.05, r) + (bump * math.cos(math.pi * x / 72) ** 2 if abs(x) < 36 else 0)

    a = [(cx + half * t, cz + h(half * t, up)) for t in ts]
    return a + [(cx + half * t, cz - h(half * t, down)) for t in reversed(ts)]


def slot(m, ob, name):
    cx, cz = SLOTS[name]
    outer = lens(cx, cz, 54.6, 7.0, 6.2, 6.6)
    if name == "zip":
        inner = lens(cx, cz + 3.4, 48.0, 3.5, 2.6, -2.0, square=True)
    else:
        inner = lens(cx + 1.0, cz + 3.6, 45.6, 3.2, 2.4, 2.0)
    mid = [((a + c) / 2, (b + d) / 2) for (a, b), (c, d) in zip(outer, inner, strict=True)]
    near = [(a + (c - a) * 0.05, b + (d - b) * 0.05) for (a, b), (c, d) in zip(outer, inner, strict=True)]
    geo.cut(ob, [geo.prism("c", outer, "y", -9, 40, None)], m["case"])

    def lp(pts, d):
        return [Vector((x, face(x, z) + d, z)) for x, z in pts]

    dish = geo.loft(
        "dish", [lp(outer, 0.0), lp(near, 0.7), lp(mid, 5.2), lp(inner, 7.6), lp(inner, 14.0)], m["case"], False, False
    )
    geo.shade(dish, math.radians(50))
    y1 = 72.0
    dark = geo.loft("fill_mouth", [lp(inner, 13.8), geo.xz(inner, y1)], m["void"], False, True)
    p = [dish, dark]
    if name == "zip":  # brown-black front of the Zip drive, whose own slot is as wide as the opening
        p.append(geo.box("fill_zipface", (95, 1.4, 2.0), (cx, 24, cz + 0.6), m["drive"], 0.3, 1))
        p.append(geo.box("fill_zipface", (95, 1.4, 1.4), (cx, 24, cz + 5.6), m["drive"], 0.3, 1))
    else:
        p.append(geo.box("fill_floppyface", (88, 1.2, 1.2), (cx, 26, cz + 0.8), m["steel"], 0.2, 1))
        p.append(geo.box("fill_floppyface", (88, 1.2, 1.0), (cx, 26, cz + 6.0), m["steel"], 0.2, 1))
    return p


def ring(name, mat, x, z, stations, cap=False, n=22):
    """Turned part on the curved face: (radius, depth behind the face)."""
    return geo.loft(
        name,
        [[Vector((px + x, face(px + x, pz + z) + d, pz + z)) for px, pz in ports.circle(r, n)] for r, d in stations],
        mat,
        False,
        cap,
    )


def jacks(m, ob):
    p = []
    for x in JACKS:
        geo.cut(ob, [geo.cylinder("c", 7.4, -9, 40, "y", None, (x, ROW), 22)], m["case"])
        p.append(ring("jackdish", m["case"], x, ROW, ((7.4, 0), (7.0, 0.5), (5.4, 1.7), (4.8, 1.9))))
        p.append(ring("jackrim", m["black"], x, ROW, ((4.8, 1.8), (4.6, 1.5), (3.6, 1.5), (3.2, 2.0), (3.2, 14)), True))
        p.append(ring("jackcontact", m["steel"], x, ROW, ((3.15, 5.0), (2.7, 5.4), (2.7, 9)), n=14))
    return p


def eight(w, h, waist, n=28):
    """Outline of the rocker: two rounds joined by a waist."""
    out = []
    r = w / 2
    for i in range(n):
        t = 2 * math.pi * i / n
        z = h / 2 * math.sin(t)
        e = max(0.0, abs(z) - (h / 2 - r)) / r
        half = r * math.sqrt(max(0.0, 1 - e * e)) - (r - waist / 2) * max(0.0, 1 - (z / (h * 0.27)) ** 2) ** 2
        out.append((math.copysign(max(half, 0.02), math.cos(t)) if abs(math.cos(t)) > 1e-6 else 0.0, z))
    return out


def rocker(m, ob):
    x, z = ROCKER, ROW
    pts = eight(8.4, 21.4, 6.2)

    def lp(k, d):
        return [Vector((x + a * k, face(x, z) + d, z + b * (1 - (1 - k) * 0.4))) for a, b in pts]

    geo.cut(ob, [geo.loft("c", [lp(1.0, 40), lp(1.0, -9)], None)], m["gap"])
    rim = geo.loft("rockrim", [lp(1.12, 0.0), lp(1.10, -0.35), lp(1.0, -0.1), lp(1.0, 1.6)], m["case"], False, False)
    ob2 = geo.loft("rocker", [lp(0.95, 2.0), lp(0.93, -0.4), lp(0.8, -1.3), lp(0.45, -1.6)], m["smoke"], False, True)
    geo.shade(ob2, math.radians(60))
    return [rim, ob2]


def lamp_power(m, ob):
    x, z = LED
    geo.cut(ob, [geo.cylinder("c", 2.0, -9, 40, "y", None, (x, z), 16)], m["gap"])
    y = face(x, z)
    return [
        geo.loft(
            "lamppower",
            [geo.xz(ports.circle(r, 14, x, z), y + d) for r, d in ((1.9, 2.4), (1.9, 1.1), (1.3, 0.7), (0.5, 0.55))],
            m["ledoff"],
            True,
            True,
        )
    ]


def on(m, arts, name, h, x, z, up=0.12):
    """A mark laid on the curved face."""
    rect, asp = arts[name]
    y = face(x, z)
    side, rise = Vector((1, x / f.BOW, 0)), Vector((0, (face(x, z + 2) - face(x, z - 2)) / 4, 1))
    n = side.cross(rise).normalized()
    at = Vector((x, y, z)) + n * (up if n.y < 0 else -up)
    return geo.decal("d_" + name, h * asp, h, at, side, rise, m["decal"], rect)


def cd(m, ob):
    """Sloping recess, the drive's front with its dark well, and the whole tray."""
    w, z0, z1 = CD
    iw, iz0, iz1 = INNER

    def lp(hw, a, b, r, d, flat=None):
        out = geo.rrect(2 * hw, b - a, (0.2, r, r, 0.2), 4, 0, (a + b) / 2)
        return [Vector((x, flat if flat is not None else face(x, z) + d, z)) for x, z in out]

    outer = geo.rrect(2 * w, z1 - z0, (0.2, 7.0, 7.0, 0.2), 4, 0, (z0 + z1) / 2)
    geo.cut(ob, [geo.prism("c", outer, "y", -9, 40, None)], m["case"])
    back = face(0, 105) + DEPTH
    well = geo.loft(
        "cdrecess",
        [lp(w, z0, z1, 7.0, 0), lp(w - 0.3, z0 + 0.5, z1 - 0.1, 6.8, 0.6), lp(iw, iz0, iz1, 6.0, 0, back + 0.8)],
        m["case"],
        False,
        False,
    )
    tw, t0, t1 = TRAY
    bez = geo.box("fill_bezel", (2 * iw + 6, 2.0, iz1 - iz0 + 6), (0, back + 1.6, iz0 - 3), m["case"], 0)
    geo.cut(bez, [geo.box("c", (tw + 1.2, 9, t1 - t0 + 0.9), (0, back, t0 - 0.5), None, 0)], m["gap"])
    a, b = -tw / 2 - 0.6, tw / 2 + 0.6
    loop = [(a, t0 - 0.5), (b, t0 - 0.5), (b, t1 + 0.4), (a, t1 + 0.4)]
    hole = geo.loft("fill_well", [geo.xz(loop, q) for q in (back + 2.4, back + 190)], m["void"], False, True)
    # the drive's lower lip bulges a little in the middle
    pts = [(-iw + 0.4, iz0 + 0.2), (iw - 0.4, iz0 + 0.2), (iw - 0.4, t0 - 0.9), (-iw + 0.4, t0 - 0.9)]
    lip = geo.prism("fill_lip", pts, "y", back - 0.8, back + 1.2, m["case"], 0.3, 1)
    p = [well, bez, hole, lip, *tray(m, back)]
    for q, name, r in ((CLIP, "clip", 1.0), (BUSY, "busy", 1.0)):
        geo.cut(ob, [geo.cylinder("c", r, -9, 40, "y", None, q, 12)], m["gap"])
        y = face(*q)
        if name == "busy":
            p.append(geo.cylinder("lampcd", 0.92, y + 0.5, y + 3, "y", m["ledoff"], q, 12, 0.2))
        else:
            p.append(geo.cylinder("fill_clip", 1.4, y + 6, y + 7, "y", m["void"], q, 10))
    x, z = EJECT
    geo.cut(ob, [geo.prism("c", geo.rrect(13.2, 5.6, 2.7, 5, x, z), "y", -9, 40, None)], m["gap"])
    y = face(x, z)
    p.append(
        geo.loft(
            "ejectkey",
            [
                geo.xz(geo.rrect(12.4 - s, 4.8 - s, 2.3 - s / 2, 5, x, z), y + d)
                for s, d in ((0, 3.4), (0, -0.2), (0.5, -0.7), (1.4, -0.8))
            ],
            m["smoke"],
            True,
            True,
        )
    )
    return p


def tray(m, y):
    """Whole tray with the hollows for discs of 12 and 8 cm and the window for the laser."""
    w, z0, z1 = TRAY
    cy, zt = y + 68.0, z0 + 7.6
    plate = geo.box("fill_tray", (124.6, 150, 6.4), (0, y + 77.5, z0 + 1.2), m["traygrey"], 0)
    geo.cut(plate, [geo.cylinder("c", 60.8, zt - 2.6, zt + 5, "z", None, (0, cy), 48)], m["traygrey"])
    geo.cut(plate, [geo.cylinder("c", 41.0, zt - 4.2, zt + 5, "z", None, (0, cy), 40)], m["traygrey"])
    geo.cut(plate, [geo.prism("c", geo.rrect(36, 88, 12, 4, 0, cy + 28), "z", z0 - 3, zt + 5, None)], m["void"])
    lip = geo.box("fill_traylip", (w, 4.0, z1 - z0), (0, y + 2.4, z0), m["case"], 0.7, 2)
    return [plate, lip]


def grilles(m, arts, ob):
    p, cast = [], caster(ob, (0, 1, 0))
    a, b, z0, z1 = GRILLE
    for s in (-1, 1):

        def field(u, v, s=s):
            x = s * (a + b) / 2 + u * (b - a)
            z = (z0 + z1) / 2 + v * (z1 - z0)
            x, y, z = cast((x, -60, z), 0.28)
            return (x, y if y > -50 else face(x, z), z)

        p.append(geo.wrap_decal("d_grille", field, m["decal"], arts["grille"][0], 15, 12))
    return p


def seam(m):
    """Dark strip behind the joint with the tube bezel."""
    rows = [[Vector((x * 0.984, y + 3.6, z)) for x, y in both(f.plan(z, f.seam(z) - 3))] for z in (188.0, 203.0)]
    return skin("fill_seam", rows, m["gap"], (0, -1, 0), 0)


def door(m, arts):
    ob = shell(m)
    holes = grilles(m, arts, ob)
    p = [*jacks(m, ob), *rocker(m, ob), *lamp_power(m, ob), *slot(m, ob, "zip"), *slot(m, ob, "floppy"), *cd(m, ob)]
    geo.cut(ob, [geo.cylinder("c", 0.8, -9, 40, "y", None, (86.2, 138.6), 10)], m["void"])
    geo.cut(ob, [geo.prism("c", geo.rrect(3.6, 1.0, 0.45, 2, -20.4, 156.6), "y", -9, 40, None)], m["void"])
    p += [ob, *holes, seam(m)]
    p += [on(m, arts, "f_phones", 6.4, x, ROW - 0.4) for x in (-85.8, 87.6)]
    p += [
        on(m, arts, "f_speaker", 6.2, -13.4, ROW - 0.4),
        on(m, arts, "f_zip", 5.6, -57.6, 168.6),
        on(m, arts, "f_eject", 5.4, 65.4, 77.2),
    ]
    p.append(on(m, arts, "badge", BADGE[3], BADGE[0], BADGE[1]))
    return p


def controls(body, at=(0, 0, 0)):
    """The parts stand in place already."""
    x, y, z = at
    eject = named(body, "ejectkey")
    return {
        "lamp_power": lamp("system", named(body, "lamppower"), "#b6ee3c"),
        "lamp_cd": lamp("system", named(body, "lampcd"), "#7be33c"),
        "tray_cd": {
            "of": "system",
            "parts": named(body, "fill_tray", "fill_traylip"),
            "at": (x, y + DEPTH, z + 106),
            "name": "Tray of the CD-ROM drive",
            "open": {"move": (0, -OUT, 0), "time": 1.6},
        },
        "button_cd": {
            "of": "system",
            "parts": eject,
            "at": lamp("system", eject, "")["at"],
            "press": (0, 1.4, 0),
            "name": "Eject button of the CD-ROM drive",
            "works": "tray_cd",
        },
    }
