"""What stands in the case of the Power Mac G4: power supply, drives, fan, loudspeaker, front-panel board, their plugs.
Places: g4_layout.py; sources: g4.sources.md, "Inside".
"""

import math

import geo
import ports

from machines import g4_layout as lay
from machines.g4_board import Kit, smooth

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)


def neg(v):
    return tuple(-a for a in v)


def tray(k, x0, x1, y0, y1, z0, z1, col, open_side, t=1.0):
    """Sheet-metal box without the side `open_side` ('-x', '+z' ...)."""
    walls = {
        "-x": (x0, x0 + t, y0, y1, z0, z1), "+x": (x1 - t, x1, y0, y1, z0, z1), "-y": (x0, x1, y0, y0 + t, z0, z1),
        "+y": (x0, x1, y1 - t, y1, z0, z1), "-z": (x0, x1, y0, y1, z0, z0 + t), "+z": (x0, x1, y0, y1, z1 - t, z1),
    }  # fmt: skip
    for n, w in walls.items():
        if n not in open_side:
            k.block(*w, col)


# --- power supply ------------------------------------------------------------------------------------


def power_supply(m, arts):
    x0, x1, y0, y1, z0, z1 = lay.PSU
    k = Kit(arts)
    k.block(x0, x1, y0, y1, z0, z1, "psu")
    k.pic("psu", (x1 + 0.1, 121.0, 286.0), Y, Z, 70, 86)
    # folded seams, grille towards the front, screws
    k.block(x1, x1 + 0.7, y0, y0 + 9, z0, z1, "psu")
    for z in (z0 + 0.4, z1 - 1.6):
        k.block(x1, x1 + 0.6, y0, y1, z, z + 1.2, "steelgrey")
    k.pic("emi", ((x0 + x1) / 2, y0 - 0.15, 330.0), X, Z, 70, 60)
    k.pic("emi", ((x0 + x1) / 2, 100.0, z0 - 0.12), X, neg(Y), 70, 60)
    for y, z in ((y0 + 5, z1 - 8), (y1 - 6, z1 - 8), (y1 - 6, z0 + 8)):
        k.axes((x1 + 0.6, y, z), Y, Z).pan(2.6, 1.6)
    k.block(3.6, 4.8, 47.5, 62.5, 230.2, 270, "steelgrey")  # strap that holds it on the shelf, leaves with it
    k.axes((4.8, 55, 262), Y, Z).pan(3.0, 2.0)
    # inner frames of the mains sockets, which reach through the blue wall
    k.block(-73, 2, y1, y1 + 3.0, 238, 290, "psu")
    for x in (-17.5, -53.4):  # as chamfered as the sockets in front of them
        k.axes((x, 0, 264), X, Z)
        k.slab([(a, b) for b, a in ports.iec_outline(29.4, 22.4, 6.5, 2.2)], -183.4, -y1 - 3, "chip")
    k.block(-39.6, -31.2, y1 + 3, 184.0, 254, 274, "chip")
    # fan behind the round grille
    k.axes((-40, y1 + 0.2, 328), neg(X), Z).box(80, 80, 6, "fan")
    blades(k, 7.0, 36, 7)
    # bush where the leads leave
    k.block(-30, -8, y0 - 3, y0, 252, 268, "wblack", 1.0)
    return [k.make("bits_psu", m["inside"])]


def blades(k, z, r, n, hub=15.0, label=None):
    """Fan seen from its open side: ring, hub, blades; the present frame's z is the axis."""
    k.tube([(hub, z - 5.5), (hub, z), (hub - 0.8, z + 0.6)], "fanhub", "z", 24)
    if label:
        k.label(label, hub * 1.9, hub * 1.9, z=z + 0.66)
    keep = k.m.copy()
    for i in range(n):
        k.m = keep @ _turn(360 / n * i)
        q = 0.42
        a = k._add(
            [(hub * math.cos(q * s), hub * math.sin(q * s), z - 2.6 + 2.4 * s) for s in (-1, 1)]
            + [(r * math.cos(q * s + 0.3), r * math.sin(q * s + 0.3), z - 3.0 + 2.6 * s) for s in (1, -1)]
        )
        k.poly([a, a + 1, a + 2, a + 3], "fan")
        k.poly([a + 3, a + 2, a + 1, a], "fan")
    k.m = keep


def _turn(deg):
    from mathutils import Matrix

    return Matrix.Rotation(math.radians(deg), 4, "Z")


# --- drives --------------------------------------------------------------------------------------------


def drive_cage(m, arts):
    """Carrier of the DVD-ROM drive with the empty bay for a Zip drive below it."""
    x0, x1, y0, y1, z0, z1 = lay.CAGE
    k = Kit(arts)
    rear = -16.0  # behind it the brownish shield over the plugs
    tray(k, x0, x1, y0, rear, z0, z1, "cage", ("-y", "+y"))
    tray(k, x0, x1, rear, y1, z0, z1, "emi", ("-y", "+y"))
    # rear wall of the shield: perforated above, open where the ribbon and the power plug go in
    k.block(x0, x1, y1 - 1, y1, z0 + 20, z1, "emi")
    k.pic("emi", (0, y1 + 0.1, z0 + 32.4), neg(X), Z, 150, 21)
    k.pic("emi", (0, y1 - 1.1, z0 + 32.4), X, Z, 150, 21)
    for x, w in ((-68.5, 15), (63.5, 25)):
        k.block(x - w / 2, x + w / 2, y1 - 1, y1, z0, z0 + 20, "emi")
    k.pic("drive", (x1 + 0.12, -88.0, 300.6), Y, Z, 86, 29)
    for y in (-146, -30):  # pressed tabs like an H
        for z in (296.0, 305.0):
            k.block(x1, x1 + 0.25, y - 5, y + 5, z - 0.5, z + 0.5, "shade")
        k.block(x1, x1 + 0.5, y - 4, y + 4, 297.4, 303.6, "cage")
    for z in (285, 300, 316):
        k.axes((x1, rear + 3.0, z), Y, Z).pan(1.7, 0.9)
    for s in (-1, 1):  # front lips
        k.block(s * 76 - 1.2, s * 76 + 1.2, y0 - 4, y0 + 1, z0 + 2, z1 - 2, "cage")
    # Zip bay: a trough hung below, with ears at the front
    a0, a1, b0, b1, c0, c1 = lay.ZIP
    tray(k, a0, a1, b0, b1, c0, c1, "cage", ("-y", "+y", "+z"))
    for s in (-1, 1):
        k.block(s * 63 - 10, s * 63 + 10, b0 - 1, b0, c1 - 13, c1 - 0.2, "cage")
        k.axes((s * 65, b0 - 1.05, c1 - 7), X, Z).tube([(2.6, 0), (2.6, 0.08)], "shade", "z", 12)
        k.block(s * 57.5 - 4.5, s * 57.5 + 4.5, b0, b1, c1 - 1.2, c1 - 0.2, "cage")
    for y in (-140, -70):
        k.axes((a1 + 0.05, y, 262.0), Y, Z).pan(2.6, 1.6)
        k.block(a1, a1 + 0.2, y - 6, y + 6, 268.4, 269.4, "shade")
    k.pic("emi", (0, b1 + 0.02, 262), neg(X), Z, 104, 30)
    k.pic("emi", (0, b1 - 0.02, 262), X, Z, 104, 30)
    return [k.make("bits_cage", m["inside"])]


def dvd_drive(m, arts):
    k = Kit(arts)
    x, y0, y1, z0, z1 = 73.0, -160.0, 6.0, 280.4, 321.4
    k.block(-x, x, y0, y1, z0, z1, "cage", 0.0)
    k.block(-x, x, y0 - 5.0, y0, z0 - 0.4, z1 + 0.4, "bezel")
    k.pic("bezel", (0, y0 - 5.1, (z0 + z1) / 2), X, Z, 146, 41.6)
    k.block(41.0, 63.6, y0 - 6.8, y0 - 5.0, z0 + 3.6, z0 + 9.6, "bezel", 0.4)
    k.block(-66, 66, y0 + 20, y0 + 110, z1, z1 + 0.5, "steelgrey")
    k.block(-60, 60, y0 + 12, y1 - 12, z0 - 0.5, z0, "hd")
    # rear: 40-pin connector, power inlet, jumpers, audio
    k.block(-6, 50, y1, y1 + 5, 284, 292.4, "chip")
    k.block(-60, -39, y1, y1 + 5, 284, 294, "ivory")
    k.block(-34, -20, y1, y1 + 4, 284, 291, "chip")
    k.block(54, 68, y1, y1 + 4, 284, 291, "chip")
    k.block(-24, 26, -92, -50, z1 + 0.5, z1 + 0.6, "wwhite")  # its label; no picture shows the print
    return [k.make("bits_dvd", m["inside"])]


def hard_disk(m, arts):
    """3.5 inch disk: aluminium body, black lid seam, label, board underneath. Its plugs look to the door."""
    x0, x1, y0, y1, z0, z1 = lay.DISK
    k = Kit(arts)
    k.block(x0, x1, y0, y1, z0 + 3, z1 - 4, "hd", 0.0)
    pts = [(x, y) for x, y in geo.rrect(x1 - x0 - 6, y1 - y0 - 2, 8, 4, (x0 + x1) / 2 - 2, (y0 + y1) / 2)]
    k.at().slab(pts, z1 - 4, z1, "hdblack", "hd")
    k.pic("disk", ((x0 + x1) / 2 - 8, (y0 + y1) / 2, z1 + 0.06), neg(Y), X, 88, 62)
    for x in (x0 + 8, x1 - 12):
        for y in (y0 + 7, y1 - 7):
            k.at(x, y, z1).pan(2.4, 0.9)
    k.block(x0 + 6, x1 - 3, y0 + 4, y1 - 4, z0 + 1.4, z0 + 3, "boardgreen")
    for x, y, w, d in ((-20, 70, 22, 22), (20, 100, 14, 20), (-46, 118, 12, 18), (30, 66, 10, 14)):
        k.block(x - w / 2, x + w / 2, y - d / 2, y + d / 2, z0, z0 + 1.4, "chip")
    # connectors in the end: 40 pins, jumpers, power
    k.block(x1 - 3, x1 + 1, 60, 116, z0 + 3, z0 + 12, "chip")
    k.block(x1 - 3, x1 + 1, y0 + 4, y0 + 18, z0 + 3, z0 + 13, "ivory")
    for i in range(20):
        for q in (0, 2.54):
            k.block(x1 + 1, x1 + 1.05, 63.4 + 2.54 * i, 64.0 + 2.54 * i, z0 + 6 + q, z0 + 6.6 + q, "gold")
    return [k.make("bits_disk", m["inside"])]


def carriers(m, arts):
    """Two empty carriers of the front bays: screwed to the floor, they stay with the case."""
    k = Kit(arts)
    z = lay.FLOOR_Z + 0.2
    for y0, y1 in lay.TRAYS:
        yc, w = (y0 + y1) / 2, y1 - y0
        k.at(-8, yc, z)
        k.slab(geo.rrect(134, w, 6, 3), 0, 1.0, "steelgrey")
        for a, b, h in ((124, w - 12, 1.7), (110, w - 26, 2.3)):  # the pressed field with its round boss
            k.slab(geo.rrect(a, b, 12, 4), 1.0, h, "cage")
        k.tube([(17, 2.3), (15.5, 2.9), (15, 2.9)], "steelgrey", "z", 26)
        for s in (-1, 1):
            k.block(-72, 59, yc + s * (w / 2 - 0.5) - 0.5, yc + s * (w / 2 - 0.5) + 0.5, z, z + 9, "steelgrey")
            for x in (-56, 40):
                k.block(
                    x - 7, x + 7, yc + s * (w / 2 - 4) - 3, yc + s * (w / 2 - 4) + 3, z + 1, z + 4.6, "steelgrey", 0.6
                )
        k.at(54, yc, z + 1.0).pan(3.0, 1.9)
    return [k.make("bits_carrier", m["inside"])]


def disk_carrier(k):
    """Upright sides and foot that hold the disk in the third bay and come out with it."""
    z = lay.FLOOR_Z + 0.2
    y0, y1 = lay.DISK[2] - 1.6, lay.DISK[3] + 1.6
    k.block(-79, 59, y0, y1, z, z + 1.0, "steelgrey")
    for y in (y0, y1):
        k.axes((0, y + 0.5, 0), X, Z).slab(
            [(-79, z), (59, z), (59, z + 26), (48, z + 38), (-60, z + 38), (-79, z + 24)], -0.5, 0.5, "steelgrey"
        )
        for x in (-46, 14):
            k.axes((x, y + (0.55 if y > 90 else -0.55), 58), X if y < 90 else neg(X), Z).pan(2.6, 1.4)


# --- fan, speaker, front panel ----------------------------------------------------------------------------------


def main_fan(m, arts):
    """120 mm fan on its bracket: a plate across the case with the grille pressed out of it."""
    fy, fz = lay.FAN
    b0, b1, c0, c1 = lay.BRACKET
    x = lay.FAN_X
    s = m["zinc"]
    pts = [
        (b0, c0),
        (b0 + 60, c0),
        (b0 + 64, c0 + 3),
        (b1, c0 + 3),
        (b1, c1 + 3),
        (fy - 66, c1 + 3),
        (fy - 66, c0 + 46),
        (b0, c0 + 46),
    ]
    plate = geo.prism("fanplate", pts, "x", x - 1.1, x, s)
    cut = []
    for q, (r0, r1) in enumerate(((48.6, 58.6), (37.6, 45.4), (27.0, 34.4), (14.5, 23.8))):
        for i in range(4):  # four spokes, each ring's a little further round
            g, t = 1.9 / ((r0 + r1) / 2), math.pi / 4 + 0.13 * q + math.pi / 2 * i
            t0, t1, st = t + g, t + math.pi / 2 - g, 11
            arc = [(r1, t0 + (t1 - t0) * j / st) for j in range(st + 1)] + [
                (r0, t1 - (t1 - t0) * j / st) for j in range(st + 1)
            ]
            cut.append(
                geo.prism("s", [(fy + r * math.cos(w), fz + r * math.sin(w)) for r, w in arc], "x", x - 9, x + 9, None)
            )
    for y in (-105, 124):
        cut.append(
            geo.prism(
                "s",
                [
                    (y - 5, c0 - 2),
                    (y + 5, c0 - 2),
                    (y + 5, c0 + 16),
                    (y + 2.6, c0 + 20),
                    (y - 2.6, c0 + 20),
                    (y - 5, c0 + 16),
                ],
                "x",
                x - 9,
                x + 9,
                None,
            )
        )
    geo.cut(plate, cut)
    lip = [
        geo.box("fanlip", (8, b1 - fy + 66, 1.0), (x - 4.6, (b1 + fy - 66) / 2, c1 + 2.0), s, 0),
        geo.box("fanlip", (9, 42, 1.0), (x - 5, b0 + 64, c0 + 45), s, 0),
    ]
    for o in [plate, *lip]:
        geo.move(o, (285, 70, 0))
    k = Kit(arts)
    f = x - 1.2
    # frame of the fan: a square with a round mouth
    n = 32
    ring = [(56.5 * math.cos(2 * math.pi * i / n), 56.5 * math.sin(2 * math.pi * i / n)) for i in range(n)]
    sq = [
        (max(-60, min(60, 90 * math.cos(2 * math.pi * i / n))), max(-60, min(60, 90 * math.sin(2 * math.pi * i / n))))
        for i in range(n)
    ]
    k.axes((f - 36, fy, fz), Y, Z)
    a = [k._add([(p, q, z) for p, q in o]) for o, z in ((sq, 0), (sq, 36), (ring, 36), (ring, 0))]
    for r0, r1 in zip(a, a[1:] + a[:1], strict=True):
        for i in range(n):
            j = (i + 1) % n
            k.poly([r0 + i, r0 + j, r1 + j, r1 + i], "fan")
    blades(k, 30, 55, 7, 21.0, "fanlabel")
    for i in range(4):
        k.m = k.m @ _turn(90)
        k.box(40, 4, 2.6, "fan", x=37, z=0.2)
    for sy in (-1, 1):
        for sz in (-1, 1):
            k.axes((x, fy + sy * 52.5, fz + sz * 52.5), Y, Z).pan(4.0, 2.2)
    # pressed ovals in the plate
    for y, h, zc in ((-86, 26, 122), (-68, 26, 122), (-50, 26, 122), (-32, 26, 122), (121, 80, 172), (146, 80, 172)):
        w = 11 if h < 40 else 17
        k.axes((x + 0.06, y, zc), Y, Z)
        o, i = geo.rrect(w, h, w / 2 - 0.01, 4), geo.rrect(w - 0.8, h - 0.8, w / 2 - 0.42, 4)
        p, q = k._add([(e[0], e[1], 0) for e in o]), k._add([(e[0], e[1], 0) for e in i])
        for j in range(len(o)):
            e = (j + 1) % len(o)
            k.poly([p + j, p + e, q + e, q + j], "shade")
    # thin twisted lead: out of the frame, one loop left of the grille, up to a small white plug on the bundle
    lead = [(f - 6, fy - 58, 186), (x - 3, fy - 67, 186), (x + 1, fy - 78, 193), (x + 1, fy - 92, 188), (x + 1, fy - 101, 172), (x + 1, fy - 95, 160),
            (x + 1, fy - 86, 168), (x + 1, fy - 84, 186), (x + 1, fy - 80, 198), (x + 1, fy - 77, 205)]  # fmt: skip
    path = smooth(lead, 7)
    for c, turn in (("wred", 0.0), ("wblack", math.pi)):
        k.at().wire(
            [p + geo.Vector((0.95 * math.cos(turn + i * 0.8), 0.95 * math.sin(turn + i * 0.8), 0)) for i, p in enumerate(path)],
            0.8, c, 5,
        )  # fmt: skip
    k.axes((x + 1, fy - 74.5, 212), (0, 0.94, -0.34), (0, 0.34, 0.94)).box(
        8, 15, 6, "plug", z=-3, floor=True, taper=0.3
    )
    k.box(5, 6, 6.8, "chip", y=8, z=-3.4, floor=True)
    return [plate, *lip, k.make("bits_fan", m["inside"])]


def loudspeaker(m, arts):
    """Speaker in a box of milky plastic, clipped to the front wall."""
    x0, x1, y0, y1, z0, z1 = lay.SPEAKER
    f = Kit(arts, {"thin": (0.62, 0.5), "thick": (0.9, 0.5)})
    f.rects = {}
    f.block(x0, x1, y0 + 3, y1, z0, z1, "thin", 1.6)
    f.block(x1, x1 + 3, y0 + 8, y0 + 26, 190, 200, "thick", 0.4)
    k = Kit(arts)
    k.axes((-3, y0 + 12, 195), X, Z)
    k.tube([(18.5, 9.0), (18.5, 8.0), (14, -8), (9, -9)][::-1], "steelgrey", "z", 24)
    k.axes((-3, y0 + 15, 195), neg(X), Z).tube([(10, -20), (10, -3)], "hd", "z", 20)
    k.axes((x1 + 0.1, y1 - 24, 194), Y, Z)
    n = 20
    u0, v0, u1, v1 = k.rects["regal"][0]
    c = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
    a = k._add([(9.0 * p, 9.0 * q, 0) for p, q in c])
    k.poly([a + i for i in range(n)], [(u0 + (u1 - u0) * (p + 1) / 2, v0 + (v1 - v0) * (q + 1) / 2) for p, q in c])
    return [f.make("bits_speakerbox", m["frost"]), k.make("bits_speaker", m["inside"])]


def panel_box(m, arts):
    """Sheet-metal shield over the small board behind the power button, its edge cut into spring fingers."""
    x0, x1, y0, y1, z0, z1 = lay.SHIELD
    k = Kit(arts)
    tray(k, x0, x1, y0 + 14, y1, z0, z1, "steelgrey", ("-y",))
    for i in range(5):
        z = z0 + 8 + 14.4 * i
        k.block(x1 - 1, x1, y0, y0 + 14, z, z + 7.0, "steelgrey")
        k.block(x0, x0 + 1, y0, y0 + 14, z, z + 7.0, "steelgrey")
    for a, b, c, d in ((y1 - 45, 9, 122, 40), (y1 - 16, 12, 100, 60)):
        k.axes((x1 + 0.05, a, c + d / 2), Y, Z)
        o = geo.rrect(3.4 if b == 9 else 11, 17 if b == 9 else d, 1.6 if b == 9 else 5.4, 4)
        if b == 9:
            p = k._add([(e[0], e[1], 0) for e in o])
            k.poly([p + j for j in range(len(o))], "black")
        else:
            i = geo.rrect(10.2, d - 0.8, 5.0, 4)
            p, q = k._add([(e[0], e[1], 0) for e in o]), k._add([(e[0], e[1], 0) for e in i])
            for j in range(len(o)):
                e = (j + 1) % len(o)
                k.poly([p + j, p + e, q + e, q + j], "shade")
    k.block(x0 + 5, x1 - 5, y0 + 8, y0 + 9.6, z0 + 6, z1 - 6, "boardgreen")
    for x, z, w, h in ((0, 154, 12, 12), (10, 130, 9, 16), (-24, 146, 8, 8), (-8, 123, 10, 8)):
        k.block(x - w / 2, x + w / 2, y0 + 9.6, y0 + 13, z - h / 2, z + h / 2, "chip")
    return [k.make("bits_panelbox", m["inside"])]


# --- plugs and ribbons ----------------------------------------------------------------------------------------


def power_plug(m, arts):
    y, z = lay.POWER
    k = Kit(arts)
    k.on(y, z, 9.4).box(51.8, 11.4, 16.0, "plug", floor=True, taper=0.3)
    k.box(7, 1.6, 12, "plug", y=-6.4, z=2)
    for i in range(11):  # 22 cavities: counted in the frame of this very board
        for q in (-2.4, 2.4):
            k.box(2.8, 2.8, 0.2, "shade", x=-21.0 + 4.2 * i, y=q, z=16.0)
    return [k.make("bits_powerplug", m["inside"])]


def disk_plugs(m, arts):
    """Ribbon connector for the header beside the hinge."""
    y, z = lay.IDE_DISK
    k = Kit(arts)
    k.on(y, z, 4.0).box(54.0, 6.0, 8.0, "chip", floor=True)
    k.box(53.0, 5.2, 7.0, "idegrey", z=8.0, taper=0.5)
    return [k.make("bits_diskplug", m["inside"])]


def disk_end(k):
    """Grey ribbon connector and power plug at the disk itself."""
    x = lay.DISK[1] + 1.2
    k.block(x, x + 9, 61, 115, 48.4, 56.6, "idegrey", 0.4)


MAIN = [
    [
        "#1a1a1c",
        "#e8c428",
        None,
        "#e87030",
        "#1a1a1c",
        "#c4221e",
        "#1a1a1c",
        "#c4221e",
        "#1a1a1c",
        "#e87030",
        "#e87030",
    ],
    [
        "#9a9a98",
        "#c4221e",
        "#c4221e",
        "#1a1a1c",
        "#1a1a1c",
        "#1a1a1c",
        "#1a1a1c",
        "#1c9680",
        "#1a1a1c",
        "#2c428c",
        "#705038",
    ],
]  # wires of the main plug, front row as counted in the frame of the board; one cavity is empty
PATCH = {
    "#1a1a1c": "wblack",
    "#e8c428": "wyellow",
    "#e87030": "worange",
    "#c4221e": "wred",
    "#9a9a98": "idegrey",
    "#1c9680": "wteal",
    "#2c428c": "wblue",
    "#705038": "wbrown",
}
DRIVE = ["#e8c428", "#1a1a1c", "#1a1a1c", "#c4221e"]  # 12 volts, two grounds, 5 volts
RISE, TIE = (-57.0, -34.0, 70.0), (-14.0, -14.0, 48.2)  # where the bundle meets the floor, and where it is tied


def bundle(k, path, rows, pitch, gap):
    """Wires side by side in rows along a path, the rows kept level."""
    pts = smooth(path, 4)
    for j, row in enumerate(rows):
        for i, c in enumerate(row):
            if not c:
                continue
            line = []
            for n, p in enumerate(pts):
                d = (pts[min(n + 1, len(pts) - 1)] - pts[max(n - 1, 0)]).normalized()
                w = (geo.Vector(Y) - d * d.y).normalized()
                line.append(p + w * (i - (len(row) - 1) / 2) * pitch + d.cross(w) * (j - (len(rows) - 1) / 2) * gap)
            k.at().wire(line, 0.95, PATCH[c], 5)


def disk_power(m, arts):
    """The leads of the power supply on the floor of the first two bays: the tied bundle and the branch to the disk."""
    x = lay.DISK[1] + 1.4
    k = Kit(arts)
    k.block(x, x + 8.4, 46.4, 57.6, 48.6, 57.4, "plug", 0.4)
    bundle(k, [RISE, (-55, -33, 60), (-46, -29, 50.5), (-32, -22, 48.2), TIE], MAIN, 1.7, 1.9)
    rise = [
        (RISE[0] + 4.6, RISE[1], RISE[2]),
        (-50, -32, 60),
        (-40, -30, 53.4),
        (-24, -23, 52.6),
        (-10, -17, 51),
        (6, -2, 47.4),
        (22, 17, 47.4),
        (50, 24, 50),
        (72, 31, 57),
        (81, 40, 62),
        (84.2, 49, 59),
        (x + 8.6, 52, 53.4),
    ]
    bundle(k, rise, [DRIVE], 1.9, 0)
    k.at(RISE[0] + 0.8, RISE[1], RISE[2] - 1.6).box(
        9.4, 21, 3.2, "nylon", floor=True, taper=0.3
    )  # it also hides where the loose leads begin
    for at, turn in (((-20, -16.6, 48.4), 25), ((14, 9, 47.4), 50)):  # white cable ties
        big = at[0] < 0
        k.at(*at, rz=turn)
        w, h = (21, 6.4) if big else (8.6, 2.6)
        k.box(2.6, w, h, "nylon", z=-h / 2, floor=True, taper=0.2)
        k.box(3.4, 4, 3, "nylon", y=w / 2 - 2, z=h / 2 - 0.4)
    return [k.make("bits_diskpower", m["inside"])]


def panel_plugs(m, arts):
    k = Kit(arts)
    y, z = lay.PANEL
    k.on(y, z, 4.0).box(14.6, 6.0, 9.0, "chip", floor=True)
    k.at().quad(
        [
            (lay.FACE - 13, y - 5, z),
            (lay.FACE - 13, y + 5, z),
            (lay.FACE - 34, y + 7, z + 5),
            (lay.FACE - 34, y - 3, z + 5),
        ],
        (*k.uv["wwhite"], *k.uv["wwhite"]),
    )
    k.quad(
        [
            (lay.FACE - 34, y - 3, z + 5),
            (lay.FACE - 34, y + 7, z + 5),
            (lay.FACE - 13, y + 5, z),
            (lay.FACE - 13, y - 5, z),
        ],
        (*k.uv["wwhite"], *k.uv["wwhite"]),
    )
    y, z = lay.SPEAK
    k.on(y, z, 7.3).box(12.0, 5.6, 5.4, "cream", floor=True, taper=0.3)
    return [k.make("bits_panelplug", m["inside"])]


RIB_Y = -108.0  # where the optical drive's ribbon passes the hinge
WALL_Y = -62.0  # and where it comes down the far wall


def optical_plugs(m, arts):
    """Ribbon plug at the back of the DVD-ROM drive."""
    k = Kit(arts)
    k.block(-6, 50, 12.2, 19, 284.6, 292.2, "chip", 0.3)
    k.block(-5, 49, 19, 21.4, 286, 290.6, "chip", 0.3)
    return [k.make("bits_opticalplug", m["inside"])]


def dvd_power(m, arts):
    """Four-pin power plug of the DVD-ROM drive."""
    k = Kit(arts)
    k.block(-59.6, -39.4, 11.2, 21.4, 284.6, 293.4, "plug", 0.4)
    for i in range(4):
        k.block(-57.6 + 5.08 * i - 0.2, -57.6 + 5.08 * i + 2.8, 21.4, 21.5, 287.4, 290.4, "shade")
    return [k.make("bits_dvdpower", m["inside"])]


def door_ribbon(m, arts):
    """The rest of that ribbon on the door, with its blue plug at the front edge of the board."""
    y, z = lay.IDE_OPT
    k = Kit(arts)
    x = 86.9
    k.ribbon([(84.5, RIB_Y, 70), (85.4, RIB_Y, 94), (x, RIB_Y, 150), (x, RIB_Y, 184)], 50, Y, 3)
    k.ribbon(
        [(x - 0.6, RIB_Y - 22, 188), (x - 1.0, RIB_Y - 14, 206), (x - 6, RIB_Y + 6, 214), (x - 14, y - 17, z)],
        50,
        (0, 0.05, 1),
        5,
    )
    k.on(y - 11.2, z).box(13.0, 53.0, 8.6, "ideblue", z=0.4, floor=True)
    k.box(5.0, 6.0, 1.4, "ideblue", x=1.0, z=9.0)
    for i in range(20):
        for q in (2.6, 6.4):
            k.box(0.1, 0.9, 0.9, "black", x=6.5, y=-24.1 + 2.54 * i, z=q)
    k.pic("tab", (lay.FACE - 11, y - 26, z + 4), (0, 0.95, 0.3), (0, 0.3, -0.95), 30, 19)
    k.pic("tab", (lay.FACE - 10.8, y - 26, z + 4), (0, -0.95, -0.3), (0, 0.3, -0.95), 30, 19)
    return [k.make("bits_doorribbon", m["inside"])]
