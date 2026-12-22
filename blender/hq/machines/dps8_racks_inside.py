"""What shows when the doors of a DPS 8/70M cabinet are open: the panels on the left door, the power column V, the air
plenum B, the card cage A and the cable space W, and from behind the wire-wrapped backpanels. Fronts only: the room
between front and rear stays empty. Zones and heights from the CPU component locator; colours from open-01 and inside-01, -05."""

import random

import geo
from machines import dps8_racks_layout as lay
from machines.dps8_racks_case import Sheet, unit
from parts import mark

try:
    from mathutils import Vector
except ImportError:
    Vector = None

BACK = (-1, 0, 0)  # reading direction of anything seen from behind
FACE = 62.0  # inner face of the boxes on the doors


def control_box(m, arts, name, top, w, h):
    """One box on the inside of the left door: its art, switches, buttons, lamps. `h` may exceed the art."""
    p = lay.PANELS[name]()
    cx = -242.0
    x0, y0, x1, _ = p["frame"]
    k = w / (x1 - x0)
    out = [geo.box("panelbox", (w + 8, FACE - 4, h + 8), (cx, (FACE + 4) / 2, top - h - 4), m["soft"], 2, 2)]
    ah = w / arts[name][1]
    r, u = Vector(BACK), Vector((0, 0, 1))
    out.append(geo.decal("sheet_" + name, w, ah, (cx, FACE + 0.3, top - ah / 2), r, u, m["print"], arts[name][0]))

    def at(x, y):
        return cx + w / 2 - (x - x0) * k, top - (y - y0) * k

    for q in p["s"]:
        x, z = at(*q)
        out.append(geo.cylinder("nut", 4.6, FACE, FACE + 2.4, "y", m["void"], (x, z), 6))
        a = [geo.xz([(x + 1.6 * c, z + 1.6 * s) for c, s in unit(5)], FACE + 2)]
        a.append(geo.xz([(x + 2.3 * c, z - 5.5 + 2.3 * s) for c, s in unit(5)], FACE + 12))
        out.append(geo.loft("lever", a, m["letter"], cap0=False))
    for q in p["k"]:
        x, z = at(*q)
        out += [geo.cylinder("collar", 11, FACE, FACE + 3, "y", m["cream"], (x, z), 18), geo.cylinder("button", 6.5, FACE + 2, FACE + 7, "y", m["void"], (x, z), 14)]
    for q in p["o"]:
        x, z = at(*q)
        out.append(geo.cylinder("lens", 3.2, FACE, FACE + 2.6, "y", m["lampred"], (x, z), 10))
    for q in p["c"]:
        x, z = at(*q)
        out += [geo.cylinder("coax", 7.5, FACE, FACE + 9, "y", m["steel"], (x, z), 12), geo.cylinder("core", 4.2, FACE + 8, FACE + 9.4, "y", m["void"], (x, z), 8)]
    return out


def door_boxes(m, arts, which):
    """(on the left door, on the right door)"""
    if which == "mmu":
        left = control_box(m, arts, "syn", 1752, 250, 257) + control_box(m, arts, "scu", 1470, 250, 471)
    else:
        left = control_box(m, arts, which, 1752, 330, 588.6)
    return left, [geo.box("doorbox", (330, 42, 350), (246, 24, 1395), m["doorbox"], 2, 2)]


# front of the power column: lower edge, upper edge, picture
COLUMN = [(1638, 1790, None), (1484, 1638, "regulator"), (1337, 1484, "regulator"), (1199, 1337, "regulator"), (1052, 1199, None), (955, 1052, "voltage"),
          (779, 955, "control"), (702, 779, None), (595, 697, "entry"), (461, 595, "breaker")]  # fmt: skip
RACKS = [(1451, 1790), (1157, 1441), (828, 1135), (538, 814), (206, 516)]


def plate(m, arts, name, x0, x1, z0, z1, y, right=(1, 0, 0)):
    return geo.decal("sheet_" + name, x1 - x0, z1 - z0, ((x0 + x1) / 2, y, (z0 + z1) / 2), right, (0, 0, 1), m["print"], arts[name][0])


def fronts(m, arts, seed, unit):
    out = []

    def bar(x0, x1, y0, y1, z0, z1, mat, n="part", r=0.0):
        out.append(geo.box(n, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), m[mat], r, 1))

    for z0, z1, name in COLUMN:
        bar(-436, -161, 92, 104, z0 + 1.5, z1 - 1.5, "zinc", r=1.0)
        if name:
            out.append(plate(m, arts, "p_" + name, -435, -162, z0 + 2.5, z1 - 2.5, 91.7))
        if name in (None, "regulator") and z0 > 1000:
            bar(-436, -424, 87, 92, z0 + 25, z1 - 25, "steel")
    bar(-318, -214, 60, 92, 1690, 1762, "soft", "timer", 2)
    bar(-306, -262, 59, 60.5, 1712, 1748, "cream", "timerface")
    # blower behind its screen
    bar(-436, -161, 80, 150, 190, 458, "void")
    out.append(plate(m, arts, "mesh", -430, -167, 197, 451, 79.6))
    for q in ((-436, -161, 190, 199), (-436, -161, 449, 458), (-436, -427, 199, 449), (-170, -161, 199, 449)):
        bar(q[0], q[1], 72, 80, q[2], q[3], "steel")
    # air plenum, mains box, conduit
    bar(-157, -66, 84, 150, 332, 1790, "cream", r=1.5)
    bar(-155, -68, 74, 150, 190, 328, "zinc", r=1.5)
    out.append(plate(m, arts, "p_warn", -153, -70, 197, 318, 73.7))
    out.append(geo.tube("conduit", [(-205, 92, 525), (-205, 66, 520), (-160, 52, 470), (-118, 60, 390), (-111, 92, 330)], 11, m["hose"], 8, 4))
    # card cage: side rails, crossbars, boards seen by their edges
    for x in (-62, 238):
        bar(x, x + 12, 88, 200, 195, 1792, "zinc")
    bar(-60, 250, 203, 205, 195, 1792, "void", "cagewall")
    rng = random.Random(seed)
    s = {n: Sheet(lambda x, y, z: Vector((x, y, z))) for n in ("edge", "board", "bluecap", "grey", "cream")}
    for z0, z1 in RACKS:
        bar(-50, 238, 96, 200, z0 - 9, z0 - 1, "zinc")
        n = int((z1 - z0 - 14) / 23)
        for half in ((-48, 91), (97, 236)):
            z = z0 + 8
            for _ in range(n):
                kind = rng.choices(("edge", "bluecap", "grey", None), (62, 9, 13, 16))[0]
                h, y = {"edge": (4, 104), "bluecap": (9, 98), "grey": (17, 92), None: (0, 0)}[kind]
                if kind:
                    a, b = half
                    s[kind].add([(a, y, z), (b, y, z), (b, y, z + h), (a, y, z + h)], (0, -1, 0))
                    t = s["board"] if kind == "edge" else s[kind]
                    c = 200 if kind == "edge" else y + 26  # a connector block on the card's front edge, the board behind it
                    t.add([(a, y, z + h), (b, y, z + h), (b, c, z + h), (a, c, z + h)], (0, 0, 1))
                    t.add([(a, y, z), (b, y, z), (b, c, z), (a, c, z)], (0, 0, -1))
                    if c < 200:
                        for up in (1, -1):
                            s["board"].add([(a, c, z + 2), (b, c, z + 2), (b, 200, z + 2), (a, 200, z + 2)], (0, 0, up))
                    if kind == "grey":
                        c = (a + b) / 2
                        s["cream"].add([(c - 22, y - 0.4, z + 4), (c + 22, y - 0.4, z + 4), (c + 22, y - 0.4, z + 13), (c - 22, y - 0.4, z + 13)], (0, -1, 0))
                z += 23
    out += [q.build("cards", m[n]) for n, q in s.items() if q.fs]
    # cable space
    bar(376, 436, 82, 150, 440, 1790, "cream", "duct", 1.5)
    name, low = ("p_scope", 1550) if unit == "mmu" else ("p_maint", 1619)
    bar(258, 346, 96, 98, low - 2, 1716, "zinc")
    out.append(plate(m, arts, name, 260, 344, low, 1714, 95.6))
    bar(262, 430, 100, 200, 190, 425, "soft", r=2)
    for z, x in ((1660, 120), (1390, 160), (1330, 60), (1060, 150), (990, 110), (760, 60), (700, 170), (470, 190)):
        d = rng.uniform(40, 130)
        out.append(geo.tube("lead", [(x, 104, z), (x + 30, 82, z - 8), (250, 76, z - d * 0.7), (312, 84, z - d), (352, 120, z - d * 0.6)], 6.5, m["cap"], 6, 3))
    return out


def rears(m, arts):
    out = []
    y = lay.D - 118

    def bar(x0, x1, y0, y1, z0, z1, mat, n="part", r=0.0):
        out.append(geo.box(n, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), m[mat], r, 1))

    bar(-60, 250, y - 14, y, 215, 1775, "board", "backpanel")
    out.append(plate(m, arts, "wrap", -46, 236, 216, 1774, y + 0.4, BACK))
    for x in (-62, 236):
        bar(x, x + 16, y - 14, y + 8, 215, 1775, "copper")
        for i in range(9):
            out.append(geo.cylinder("screw", 3.4, y + 8, y + 11, "y", m["steel"], (x + 8, 250 + 180 * i), 6))
    bar(-158, -78, y - 40, y + 4, 195, 1790, "cream", r=1.5)
    for z in (1500, 900, 380):
        out.append(plate(m, arts, "p_warn", -148, -88, z, z + 87, y + 4.4, BACK))
    bar(-436, -162, y - 60, y - 58, 460, 1790, "void")
    for i, (z0, z1, _) in enumerate(COLUMN):
        bar(-430, -170, y - 58, y - 22, z0 + 5, z1 - 5, "cap", r=1.5)
        if i in (1, 2, 3):
            bar(-262, -158, y - 22, y - 8, z0 + 45, z0 + 85, "frame", r=1.0)
            for x in (-300, -345):
                bar(x - 14, x + 14, y - 22, y - 10, z0 + 24, z1 - 24, "steel", r=1.0)
    bar(-436, -162, y - 60, y - 20, 190, 455, "void")
    out.append(plate(m, arts, "mesh", -430, -168, 197, 449, y - 19.6, BACK))
    bar(252, 436, y - 60, y - 58, 190, 1790, "void")
    for z in (1560, 1250, 940, 630):
        bar(300, 400, y - 58, y - 40, z, z + 150, "soft", r=1.5)
    return out


def fill(m, x):
    """Black stand-ins for all that is not modelled."""
    out = [geo.box("fill_core", (868, 380, 1570), (0, lay.D / 2 - 10, 185), m["void"], 0)]
    if x:
        s = 1 if x > 0 else -1
        out.append(geo.box("fill_side", (3, 560, 1580), (s * (lay.HALF - 6), lay.D / 2, 185), m["void"], 0))
    return out
