"""The MT-32's own case: folded top cover, chassis, sloping front panel with its controls, rear wall with its sockets.

Everything here is in the coordinates of mt32_layout.py (`UNIT`); mt32.py puts it in its place on the desk."""

import math

import geo
import ports
from machines import mt32_layout as lay

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = Vector = None

face = lay.face


def mark(m, arts, name, at, right=(1, 0, 0), up=lay.UPSLOPE):
    rect, w, h = arts["p"][name]
    return geo.decal("d_" + name.replace(" ", "_"), w, h, at, right, up, m["decal"], rect)


def slab(name, x, s, w, h, stations, mat, r=0.6, seg=2, cap0=False):
    """Block standing out of the sloping face: stations are (inset, distance out of the face)."""
    loops = [
        [Vector(face(px, s + ps, d)) for px, ps in geo.rrect(w - 2 * i, h - 2 * i, max(0.05, r - i), seg, x, 0)]
        for i, d in stations
    ]
    return geo.loft(name, loops, mat, cap0, True)


def round_out(name, x, s, stations, mat, n=48, cap0=False):
    """Turned part whose axis stands square on the sloping face: stations are (radius, distance out)."""
    ring = [(math.cos(math.tau * i / n), math.sin(math.tau * i / n)) for i in range(n)]
    return geo.loft(
        name, [[Vector(face(x + r * c, s + r * q, d)) for c, q in ring] for r, d in stations], mat, cap0, True
    )


def lathe(name, at, out, stations, mat, n=20, cap0=True, cap1=True):
    """Turned part from `at` along the unit vector `out`: stations are (radius, distance)."""
    o, w = Vector(at), Vector(out).normalized()
    a = w.cross(Vector((0, 0, 1)) if abs(w.z) < 0.9 else Vector((1, 0, 0))).normalized()
    b = w.cross(a)
    return geo.loft(
        name,
        [
            [o + w * d + (a * math.cos(math.tau * i / n) + b * math.sin(math.tau * i / n)) * r for i in range(n)]
            for r, d in stations
        ],
        mat,
        cap0,
        cap1,
    )


def cover(m):
    """Folded steel: top, two sides cut off along the slope, and a flange round the rear with mitred corners."""
    zt, t, w = lay.COVER_Z, lay.COVER_T, lay.HW
    lean = (lay.CREST[0] - lay.FOOT_EDGE[0]) / (lay.CREST[1] - lay.FOOT_EDGE[1])
    y0 = lay.CREST[0] + lay.BACK + 0.25
    side = [(lay.HD, lay.EDGE), (lay.HD, zt), (y0, zt), (y0 - lean * (zt - lay.EDGE), lay.EDGE)]
    ob = geo.prism("cover", side, "x", -w, w, m["case"], 1.1, 3)
    geo.cut(ob, [geo.box("c", (2 * (w - t), 2 * lay.HD + 100, 80), (0, -50 - t, zt - t - 80), None, 0)])
    geo.cut(ob, [geo.box("c", (2 * (w - lay.LIP), 40, 80), (0, lay.HD, zt - lay.LIP - 80), None, 0)])
    out = [ob]
    for s in (-1, 1):
        a, b = (s * (w - 0.5), lay.HD + 0.02, zt - 0.5), (s * (w - lay.LIP), lay.HD + 0.02, zt - lay.LIP)
        out.append(geo.tube("cover_mitre", [a, b], 0.16, m["dark"], 4, 1))
    return out


def chassis(m):
    """Floor and rear wall of the bottom chassis, painted black outside; four rubber feet."""
    y = lay.REAR
    floor = geo.box("floor", (2 * (lay.HW - 2), y + 95, 1), (0, (y - 95) / 2, lay.FLOOR), m["case"], 0)
    wall = geo.box("wall", (2 * (lay.HW - 2), 1, 41), (0, y - 0.5, lay.FLOOR), m["case"], 0)
    geo.cut(wall, wall_cuts())
    feet = [
        geo.box("foot", (22, 26, lay.FLOOR + 0.1), (sx * 118, sy, 0), m["black"], 0.8, 2)
        for sx in (-1, 1)
        for sy in (-62, 78)
    ]
    return [floor, wall, *feet]


def wall_cuts():
    """Openings of the rear wall, as cutters."""
    y = lay.REAR
    kx, kz, kw, kh = lay.KEY
    dx, dz, dw, dh = lay.DC
    cuts = [
        geo.box("c", (kw + 1.2, 9, kh + 1.2), (kx, y, kz - kh / 2 - 0.6), None, 0),
        geo.box("c", (dw, 9, dh), (dx, y, dz - dh / 2), None, 0),
    ]
    cuts += [geo.cylinder("c", lay.DIN_R, y - 6, y + 6, "y", None, (x, lay.DIN_Z), 32) for x in lay.DINS.values()]
    return cuts + [geo.cylinder("c", 5.6, y - 6, y + 6, "y", None, (x, lay.JACK_Z), 28) for x in lay.JACKS.values()]


def din(m, arts, x):
    """Five-pin DIN socket of the triplet, sunk in its opening, key up."""
    y, z, n = lay.REAR, lay.DIN_Z, 32
    stations = ((lay.DIN_R, -1.0), (lay.DIN_R - 0.3, -0.6), (7.3, -0.6), (7.1, -0.9), (7.1, -7), (6.1, -7), (6.1, -1.4))
    ring = [ports.circle(r, n) for r, _ in stations]
    ob = geo.loft(
        "din",
        [geo.xz(ports.at(p, x, z), y + d) for p, (_, d) in zip(ring, stations, strict=True)],
        m["black"],
        False,
        False,
    )
    rim = max(ob.data.polygons, key=lambda p: p.center.y)
    if rim.normal.y < 0:
        ob.data.flip_normals()
    rect = arts["p"]["din5"][0]
    return [ob, ports.plate("din_face", ports.circle(6.1, n), x, z, y - 1.4, m["print"], rect, (12.2, 12.2))]


def rear(m, arts):
    y = lay.REAR
    out = []
    for x in lay.DINS.values():
        out += din(m, arts, x)
    for x in lay.DIN_SCREWS:
        out += ports.screw(m, arts["p"], x, lay.DIN_Z, y, 3.0, 1.7)
    for x in lay.JACKS.values():
        s = [
            (ports.circle(5.3, 28), y - 2),
            (ports.circle(5.3, 28), y + 1.2),
            (ports.circle(4.9, 28), y + 1.6),
            (ports.circle(3.9, 28), y + 1.6),
            (ports.circle(3.4, 28), y + 1.0),
            (ports.circle(3.4, 28), y - 3),
        ]
        out.append(ports.turned("nut", s, m["steel"], x, lay.JACK_Z))
        s = [
            (ports.circle(5.9, 28), y - 4),
            (ports.circle(5.9, 28), y - 3.0),
            (ports.circle(3.4, 28), y - 3.0),
            (ports.circle(3.4, 28), y - 14),
        ]
        out.append(ports.turned("bore", s, m["black"], x, lay.JACK_Z, False, True))
    dx, dz, dw, dh = lay.DC
    body = geo.box("dcjack", (dw + 1.2, 12, dh + 1.2), (dx, y - 6.4, dz - dh / 2 - 0.6), m["black"], 0.3, 1)
    geo.cut(body, [geo.cylinder("c", 3.4, y - 10, y + 3, "y", None, (dx, dz), 24)], m["dark"])
    out += [body, geo.cylinder("dcpin", 1.05, y - 11, y - 1.6, "y", m["steel"], (dx, dz), 10, 0.4)]
    kx, kz, kw, kh = lay.KEY
    out.append(geo.box("key_well", (kw + 3, 6, kh + 3), (kx, y - 4.4, kz - kh / 2 - 1.5), m["black"], 0))
    top = {"r_POWER": (126.5, 35.2), "r_onoff": (127, 32.4), "r_DC IN 9V": (107.9, 35.2), "r_650mA": (107.9, 32.4), "r_polarity": (107.9, 29.5), "r_USE ROLAND ACB": (106, 15.2),
           "r_ADAPTOR ONLY": (106, 13.0), "r_midi": (52.6, 38.0), "r_THRU": (74.8, 16.5), "r_OUT": (52.8, 16.5), "r_IN": (30.5, 16.5), "r_output": (-63.2, 38.2),
           "r_R": (-47.3, 35.4), "r_L": (-77.4, 35.4), "r_(MONO)": (-77.4, 32.4), "r_fcc": lay.FCC[:2]}  # fmt: skip
    out += [mark(m, arts, n, (x, y + 0.08, z), (-1, 0, 0), (0, 0, 1)) for n, (x, z) in top.items()]
    return out


def key(m):
    """Mains key, latched in: the set is on."""
    x, z, w, h = lay.KEY
    return geo.box("key", (w, 18, h), (x, lay.REAR - 5.5, z - h / 2), m["gloss"], 0.7, 2)


def front(m, arts):
    """Moulded panel: the slope, a strip over the cover's edge, a hollow behind; openings for the controls."""
    w, c, e = lay.HW, lay.CREST, lay.FOOT_EDGE
    lean = (c[0] - e[0]) / (c[1] - e[1])
    back = c[0] + lay.BACK
    outer = [c, e, (e[0] + 3.4, 6.4), (back - lean * (c[1] - 6.4), 6.4), (back, c[1])]
    ob = geo.prism("front", outer, "x", -w, w, m["front"], 0.9, 3)
    a, b = face(0, 3.4, -2.4)[1:], face(0, 40.5, -2.4)[1:]
    geo.cut(ob, [geo.prism("c", [a, b, (-60, b[1] - 1), (-60, a[1])], "x", 2.6 - w, w - 2.6, None)], m["black"])
    cuts = [
        slab("c", x, lay.ROWS[row], bw + 1.3, bh + 1.3, ((0, -6), (0, 4)), None, 0.5, 2, True)
        for _, x, row, (bw, bh) in lay.BUTTONS
    ]
    geo.cut(ob, cuts, m["black"])
    geo.cut(ob, [round_out("c", *lay.KNOB, ((11.3, -1.7), (11.3, 4)), None, 48, True)], m["black"])
    out = [ob]
    put = {"part": (16.3, 7.4), "f_SOUND GROUP": (56.9, 7.4), "f_VOLUME": (83.9, 7.4), "f_SOUND": (56.9, 22.7), "f_MASTER VOLUME": (83.9, 22.9), "f_SELECT/VOLUME": (lay.KNOB[0], 7.2),
           "f_1": (1.2, 20.8), "f_2": (16.3, 20.8), "f_3": (31.4, 20.8), "f_4": (1.2, 36.1), "f_5": (16.3, 36.1), "f_RHYTHM": (31.4, 36.1), "dots": lay.KNOB}  # fmt: skip
    return out + [mark(m, arts, n, face(x, s, 0.08)) for n, (x, s) in put.items()]


def window(m, arts):
    """Smoked cover glued over the display: it goes round the panel's upper edge."""
    x0, x1, s1 = lay.WINDOW
    c = lay.CREST
    pts = [
        face(0, s1, -0.6)[1:],
        face(0, s1, 0.6)[1:],
        (c[0] - 0.35, c[1] + 0.4),
        (c[0] + lay.BACK - 1.2, c[1] + 0.4),
        (c[0] + lay.BACK - 1.2, c[1] - 0.6),
        (c[0] + 1.0, c[1] - 0.9),
    ]
    ob = geo.prism("window", pts, "x", x0, x1, m["gloss"], 0.2, 1)
    a, b, s, q = lay.LCD
    geo.cut(ob, [slab("c", (a + b) / 2, (s + q) / 2, b - a, q - s, ((0, 0.04), (0, 3)), None, 1.2, 3, True)])
    out = [ob]
    for n, x, s in (
        ("roland", -111.6, 9.9),
        ("module", -83.8, 9.45),
        ("mt32", -46.8, 9.3),
        ("f_MIDI MESSAGE", -37.5, 17.5),
    ):
        out.append(mark(m, arts, n, face(x, s, 0.68)))
    return out


def lcd(m):
    x0, x1, s0, s1 = lay.LCD
    return geo.decal(
        "lcd", x1 - x0, s1 - s0, face((x0 + x1) / 2, (s0 + s1) / 2, 0.1), (1, 0, 0), lay.UPSLOPE, m["lcd"], (0, 0, 1, 1)
    )


def led(m):
    x, s, w, h = lay.LED
    return slab("led", x, s, w, h, ((0, 0.4), (0, 0.75), (0.15, 0.85)), m["led"], 0.3)


def buttons(m):
    """{word: cap}; each goes through its opening and stands 2.2 mm out."""
    return {
        n: slab(
            "cap_" + n, x, lay.ROWS[row], w, h, ((0, -3.5), (0, 1.7), (0.15, 2.05), (0.5, 2.2)), m["key"], 0.5, 2, True
        )
        for n, x, row, (w, h) in lay.BUTTONS
    }


def knob(m):
    r, h = lay.KNOB_R, lay.KNOB_H
    ob = round_out(
        "knob",
        *lay.KNOB,
        ((r + 0.5, -1.6), (r + 0.3, 1.0), (r, h - 0.9), (r - 0.25, h - 0.3), (r - 0.9, h)),
        m["key"],
        56,
    )
    t = math.radians(lay.POINTER)
    x, s = lay.KNOB
    d, n = (math.sin(t), -math.cos(t)), (math.cos(t), math.sin(t))
    q = [
        (x + d[0] * a + n[0] * b, s + d[1] * a + n[1] * b)
        for a, b in ((4.4, -0.45), (13, -0.45), (13, 0.45), (4.4, 0.45))
    ]
    geo.cut(
        ob, [geo.loft("c", [[Vector(face(px, ps, dd)) for px, ps in q] for dd in (h - 1.0, h + 2)], None)], m["dark"]
    )
    return [ob]


def unit(m, arts):
    """Everything of the synthesizer, sorted by what comes off together when it is opened."""
    return {"cover": cover(m), "chassis": chassis(m), "rear": rear(m, arts), "key": [key(m)], "front": front(m, arts), "window": window(m, arts),
            "lcd": [lcd(m)], "led": [led(m)], "knob": knob(m), "buttons": buttons(m)}  # fmt: skip


def far(m):
    """Silhouette: cover and front panel in one block."""
    c, e = lay.CREST, lay.FOOT_EDGE
    side = [
        (lay.HD, lay.EDGE),
        (lay.HD, lay.COVER_Z),
        (c[0] + lay.BACK, lay.COVER_Z),
        (c[0] + lay.BACK, c[1]),
        c,
        e,
        (e[0] + 3.4, 6),
    ]
    out = [geo.prism("f", side, "x", -lay.HW, lay.HW, m["case"])]
    out.append(round_out("f", *lay.KNOB, ((lay.KNOB_R, -0.5), (lay.KNOB_R - 0.4, lay.KNOB_H)), m["key"], 16))
    out += [
        slab("f", x, lay.ROWS[row], w, h, ((0, -0.5), (0, 2.0)), m["key"], 0.05, 1) for _, x, row, (w, h) in lay.BUTTONS
    ]
    out += [geo.box("f", (22, 26, 6), (sx * 118, sy, 0), m["black"], 0) for sx in (-1, 1) for sy in (-62, 78)]
    return out
