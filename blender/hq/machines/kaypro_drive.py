"""Tandon TM100-1A drive behind each front of the Kaypro II, and the bent cage both slide into; case frame.

Sizes: user's manual 179059-001 rev A, figures 1-1, 2-1 and 3-3. Logic board: retrocmp.de Kaypro II #4037, photograph 8.
Underside: the same machine's photograph of the drive from below. ESTIMATE: heights of the works between the chassis
and the logic board, and the parts on the servo board."""

import math

import bits
import geo
import pipeline as pl

from machines import kaypro_case as kc
from machines import kaypro_layout as lay
from machines import kaypro_leads as kl
from machines.kaypro_units import paint

XM, FRONT = 143.5, kc.PANEL - 2.5  # middle of the drives and the face of their fronts
FLOORS = (99.75, 13.75)  # bottom of drives A and B
LOGIC = 75.4  # height of the logic board over the bottom, 45 mm behind the front
W = 72.9


def cast(m, uv, z0):
    """Die-cast chassis: two walls, a deck with its openings, ribs below."""
    y = FRONT

    def wall(x0, x1):
        prof = [(y + 14.8, 0), (y + 196.8, 0), (y + 196.8, 44), (y + 70, 44), (y + 60, 58), (y + 14.8, 58)]
        ob = geo.prism("cast", [(a, z0 + b) for a, b in prof], "x", x0, x1, None)
        geo.cut(
            ob,
            [geo.cylinder("s", 1.7, x0 - 3, x1 + 3, "x", None, (y + d, z0 + 21.8), 10) for d in (47.5, 126.75)],
            None,
        )
        return ob

    out = [wall(XM - W, XM - W + 4), wall(XM + W - 4, XM + W)]
    deck = geo.box("cast", (2 * W - 8, 182.0, 3.0), (XM, y + 105.8, z0 + 12), None, 0)
    hole = [geo.cylinder("s", 13, z0 + 5, z0 + 20, "z", None, (XM, y + 80.5), 20), geo.box("s", (40, 60, 12), (XM + 2, y + 146, z0 + 6), None, 0),
            geo.box("s", (19, 13, 12), (XM - 35.5, y + 96.5, z0 + 6), None, 0), geo.cylinder("s", 9, z0 + 5, z0 + 20, "z", None, (XM - 52, y + 170), 16)]  # fmt: skip
    geo.cut(deck, hole, None)
    out.append(deck)
    for w, d, x, yy, z, h in ((137.8, 3, 0, 38, 2, 10.2), (137.8, 3, 0, 195.2, 0, 44), (3, 78, -24, 155, 4, 8.2), (3, 78, 27, 155, 4, 8.2), (44, 3, -47, 118, 5, 7.2), (40, 3, 49, 118, 5, 7.2),
                              (137.8, 3, 0, 16.6, 0, 26)):  # fmt: skip
        out.append(geo.box("cast", (w, d, h), (XM + x, y + yy, z0 + z), None, 0))
    return [paint(o, m, uv, "cast") for o in out]


def guides(m, z0):
    """Dull black guide and clamp body right behind the front: through door and slots one sees only black, as in 257618007105/04 and /11.
    The slit for the disk is closed a little way in, where a real drive is simply dark."""
    slot = 45.6  # height of the slot of the front over the bottom of the drive
    out = [
        (137.0, 0.8, slot - 2.4 - 0.4, 0, 14.5, 0.4),
        (137.0, 0.8, 34.0, 0, 14.5, slot + 2.4),
        (137.0, 1.0, 9.0, 0, 26.0, slot - 4.5),
    ]
    out += [(48, 40, 4, s * 44, 36.5, slot + dz) for s in (-1, 1) for dz in (2.6, -6.6)]
    return [geo.box("guide", (w, d, h), (XM + x, FRONT + y, z0 + z), m["black"], 0) for w, d, h, x, y, z in out]


def works(m, uv, rects, z0):
    """Everything that moves, in one mesh."""
    k = bits.Kit(uv, rects)

    def at(x, yb, z, **kw):
        return k.at(XM + x, FRONT + yb, z0 + z, **kw)

    # below the deck: flywheel with its strobe disc, belt, motor pulley, label
    at(0, 80.5, 0).tube([(30.6, 1.8), (32, 2.6), (32, 9.4), (30, 10.2), (12, 10.6), (12, 16)], "fan", "z", 40)
    n = 32
    u0, v0, u1, v1 = rects["p_strobe"][0]
    ring = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
    q = k._add([(29.0 * a, 29.0 * b, 1.7) for a, b in ring])
    k.poly(
        [q + i for i in reversed(range(n))],
        [((u0 + u1) / 2 + a * 0.453 * (u1 - u0), (v0 + v1) / 2 + b * 0.453 * (v1 - v0)) for a, b in reversed(ring)],
    )
    at(0, 80.5, 1.7, rx=180).screw(4.4, 0, 1.4)
    at(-52, 170, 3).tube(
        [(7.6, 0), (7.6, 1), (6.6, 1.6), (6.6, 6), (7.6, 6.6), (7.6, 7.6), (3, 8), (3, 14)], "steel", "z", 16
    )
    for a, b in (((-31.0, 88.4), (-58.4, 171.6)), ((23.5, 102.2), (-47.6, 174.9))):
        at(0, 0, 6)
        k.wire([(*a, 0), (*b, 0)], 0.6, "belt", 4)
    at(-41, 52, 11.9)
    k.quad([(-13.5, 6.5, 0), (13.5, 6.5, 0), (13.5, -6.5, 0), (-13.5, -6.5, 0)], "l_tandon")
    for x, yb in ((-27, 113), (31, 113), (-58, 27), (58, 27)):
        at(x, yb, 11.9, rx=180).screw(3.4, 0, 2.4)
    # above it: hub, the cone in its arm, rails and the head on its carriage, stepper, motor
    at(0, 80.5, 0).tube([(15, 15), (17.4, 20), (17.4, 34), (12, 35), (12, 37)], "black", "z", 24)
    at(0, 80.5, 0).tube([(5, 37), (13.6, 41), (14.4, 46), (8, 52), (4, 58)], "white", "z", 20)
    for s in (-1, 1):
        at(s * 17, 66, 50).box(6, 86, 7, "black", floor=True)
        at(s * 17, 112, 15).box(8, 8, 36, "castdark")
        at(s * 13, 146, 30).tube([(2.4, -34), (2.4, 34)], "steel", "y", 10)
        at(s * 66.5, 78, 42).box(5, 118, 5, "black", floor=True)  # guide for the disk
    at(0, 80.5, 57).box(40, 26, 4, "black", floor=True)
    at(0, 32, 50).box(40, 7, 7, "black", floor=True)
    at(2, 142, 25).box(36, 32, 14, "black", taper=1.0, floor=True)
    at(2, 136, 39).tube([(4.6, 0), (4.6, 1.6)], "white", "z", 14)
    at(2, 140, 47).box(18, 44, 5, "black", taper=0.8, floor=True)
    at(2, 160, 36).box(16, 6, 12, "castdark")
    for i, c in enumerate(("wred", "wyellow", "wgreen", "wwhite")):
        at(0, 0, 0)
        k.wire(
            [(-2 + i * 3, 156, 48), (-6 + i * 3, 172, 56), (-20 + i * 3, 178, 66), (-24 + i * 3, 172, LOGIC - 1)],
            0.5,
            c,
            4,
        )
    at(33, 145, 36).tube([(19.4, 0), (20, 0.8), (20, 21), (18, 22), (5, 22), (5, 24)], "black", "x", 24)
    at(29, 145, 36).box(4, 42, 21, "steel", z=-21)
    at(29, 145, 36).box(4, 42, 21, "steel")
    at(-52, 170, 0).tube([(16.4, 15), (16.4, 54), (15, 56), (4, 56)], "castdark", "z", 24)
    for x, yb in ((-66, 60), (66, 60), (-66, 184), (64, 178)):  # posts under the logic board
        at(x, yb, 15).tube([(2.6, 0), (2.6, LOGIC - 16.6)], "steel", "z", 8)
    servo(k, at)
    return k.make("bits_works", m["bits"])


def straight(k, length, r, span, strip):
    """Resistor or diode with plain leads: a drive board has 65 of them."""
    z, h = r + 0.5, span / 2
    k.wire([(-h, 0, z), (h, 0, z)], 0.3, "pin", 3)
    keep = k.m
    k.m = keep @ bits.Matrix.Translation((0, 0, z))
    k.tube([(r, -length / 2), (r, length / 2)], "resistor", "x", 6, strip)
    k.m = keep


def servo(k, at):
    """Small board on edge across the back. ESTIMATE: outline and place from the manual, parts plain."""
    at(-9, 198.4, 3).box(118, 1.6, 46, "darkgreen", floor=True)
    for x, z in ((-52, 8), (-52, 40), (40, 8), (40, 40)):
        at(x, 199.2, z, rx=-90).screw(2.4, 0, 1.4)
    at(-30, 200.4, 20).box(6, 3.4, 18, "chip", floor=True)
    at(-6, 200.8, 16).box(15, 4, 11, "transistor", floor=True)
    at(34, 199.2, 22, rx=-90).tube([(4, 0), (4, 6)], "cap", "z", 12)
    at(43, 201.4, 5).box(5.0, 4.4, 9.0, "skyblue", taper=0.8, floor=True)
    px, pz = kl.DRIVE_POWER[0][0] - XM, kl.DRIVE_POWER[0][1] - FLOORS[0]
    at(px, 201.2, pz - 6.5).box(
        23.0, 3.6, 13.0, "sheetwhite", floor=True
    )  # socket of the supply, pins towards the rear
    for i in range(4):
        at(px + (i - 1.5) * 4.6, 204.2, pz - 0.6).box(1.2, 3.0, 1.2, "pin", floor=True)
    for i in range(6):
        at(-46 + i * 5, 200.4, 38, ry=90).tube([(1.1, -3.2), (1.1, 3.2)], "resistor", "x", 6)
    at(30, 200.6, 34).box(18, 3.6, 6, "white", floor=True)


def logic(m, uv, rects, z0, first):
    """Logic board with its plugs."""
    k = bits.Kit(uv, rects)
    y0 = FRONT + 45.0
    z = z0 + LOGIC
    edge = [(-72.6, 0), (72.6, 0), (72.6, 141), (20, 141), (20, 152), (-72.6, 152)]
    u0, v0, u1, v1 = rects["p_logic"][0]
    k.at(XM, y0, z)
    for h, col in ((1.6, None), (0, "solderside")):
        n = k._add([(x, y, h) for x, y in edge])
        idx = [n + i for i in range(6)]
        if col:
            k.poly(idx[::-1], col)
            low = n
        else:
            k.poly(idx, [(u0 + (u1 - u0) * (x + 73) / 146, v0 + (v1 - v0) * y / 152) for x, y in edge])
            top = n
    for i in range(6):
        j = (i + 1) % 6
        k.poly([low + i, low + j, top + j, top + i], "boardedge")

    def at(px, py, dz=0.0, **kw):
        x, y = lay.dl(px, py)
        return k.at(XM + x, y0 + y, z + 1.6 + dz, **kw)

    for i, (px, py, pins, text) in enumerate(lay.DCHIPS):
        if text == "SOCKET" and not first:  # drive B: the terminator sits here in the last drive of the cable
            at(px, py, rz=-90).dip(14, 7.62, None)
            continue
        if text in ("SOCKET", "SHUNT"):
            at(px, py).box(pins / 2 * 2.54 + 0.6, 9.6, 3.2, "socket")
            if text == "SHUNT":
                at(px, py, 3.2).box(17, 6, 0.9, "black")
                for j in range(7):
                    at(px, py, 4.1).box(0.8, 5.4, 0.2, "pin", (j - 3) * 2.54)
            continue
        at(px, py, rz=-90).dip(pins, 7.62, f"d{i}" if text else None)  # they read from the right side to the left
    for px, py in lay.DBLUE:
        at(px, py).box(6.0, 2.6, 5.2, "skyblue", z=0.4, taper=0.7)
    for px, py in lay.DYELLOW:
        at(px, py).box(7.0, 6.0, 4.6, "capyellow", z=0.4, taper=0.8)
    for px, py, along, c in lay.DAXIAL:
        straight(at(px, py, rz=90 if along else 0), 6.2, 1.1, 10.8, f"res{c}")
    for px, py, _ in lay.DBLACK:
        at(px, py, rz=0).axial(10.0, 1.9, 15, "bead", n=8)
    for px, py in lay.DCARBON:
        at(px, py).axial(14, 2.4, 18, "carbon")
    for px, py in lay.DTO92:
        at(px, py).tube([(2.4, 1.6), (2.4, 5.2)], "transistor", "z", 10)
    for px, py in lay.DDIODES:
        straight(at(px, py, rz=90), 4.0, 0.9, 9, "diode")
    # row of plugs at the rear edge with their white wires, and the one at the front
    x0, y = lay.dl(684, 440)
    k.at(XM + x0, y0 + 134.6, z + 1.6).box(78.0, 3.0, 4.0, "plugred")
    for i, (px, py, _) in enumerate(lay.DPLUGS):
        x, _ = lay.dl(px, py)
        k.at(XM + x, y0 + 143.0, z + 2.2).box(10.6, 13.0, 4.6, "plugred", taper=0.3, floor=True)
        for j in range(3):
            a = XM + x + (j - 1) * 3
            k.at()
            k.wire(
                [
                    (a, y0 + 149, z + 4.4),
                    (a, y0 + 154.6, z + 3.4),
                    (a - 1, y0 + 157.0, z - 6),
                    (a - 2 - i, y0 + 153.6, z - 22),
                ],
                0.6,
                "wwhite" if (i + j) % 4 else ("wred", "wgreen", "wyellow")[j],
                4,
            )
    x, _ = lay.dl(240, 690)
    k.at(XM + x, y0 + 8.0, z + 1.6).box(27.0, 3.0, 4.0, "plugred")
    for i in range(10):
        k.at(XM + x + (i - 4.5) * 2.6, y0 + 2.6, z + 3.2).box(0.7, 9.0, 0.7, "gold", floor=True)
    for px, py in ((295, 293), (295, 750)):
        at(px, py).screw(2.8, 0, 1.6)
    return [k.make("bits_logic", m["bits"])]


def drive(m, uv, rects, i):
    return [*cast(m, uv, FLOORS[i]), *guides(m, FLOORS[i]), works(m, uv, rects, FLOORS[i])]


def cage(m):
    """One bent sheet over both drives, open below and behind, with feet on the floor."""
    x0, x1, y0, y1, zt = lay.CAGE
    t = 0.9
    prof = [(x0, 1.7), (x0, zt), (x1, zt), (x1, 1.7), (x1 - t, 1.7), (x1 - t, zt - t), (x0 + t, zt - t), (x0 + t, 1.7)]
    ob = geo.prism("cage", prof, "y", y0, y1, m["cage"])
    holes = [
        geo.prism("s", geo.rrect(9, 3.6, 1.7, 1, FRONT + d, z + 21.8), "x", x0 - 4, x1 + 4, None)
        for z in FLOORS
        for d in (47.5, 126.75)
    ]
    geo.cut(ob, holes, m["cage"])
    out = [ob]
    for x, s in ((x0, -1), (x1, 1)):
        out.append(geo.box("cage", (8.0, y1 - y0, t), (x + s * 3.6, (y0 + y1) / 2, 1.7), m["cage"], 0))
        for z in FLOORS:
            for d in (47.5, 126.75):
                out.append(
                    geo.cylinder(
                        "screw",
                        3.4,
                        x + s * 0.05 if s > 0 else x - 1.7,
                        x + 1.7 if s > 0 else x - 0.05,
                        "x",
                        m["steel"],
                        (FRONT + d, z + 21.8),
                        10,
                    )
                )
        for y in (-165.0, -280.0):
            out.append(geo.cylinder("screw", 3.0, 2.6, 4.4, "z", m["steel"], (x + s * 4.4, y), 10))
    for o in out:  # brushed grain runs round the bend of the sheet
        if o.name.startswith("cage"):
            uvs = pl.layer(o.data, "art").data
            for f in o.data.polygons:
                for li in f.loop_indices:
                    c = o.data.vertices[o.data.loops[li].vertex_index].co
                    uvs[li].uv = ((c.y - y0) / (y1 - y0), (c.z if abs(f.normal.x) > 0.5 else 200 + c.x) / 420)
    return out
