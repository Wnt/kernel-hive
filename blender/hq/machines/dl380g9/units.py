"""Modules inside the DL380 Gen9: fan cage with six fans, air baffle, riser, disks on carriers, backplane, supply, media bay, storage
battery and cables. Millimetres in the server's own frame. Sources and estimates: sources.md, "Inside"."""

import math

from machines.dl380g9 import layout as lay
from machines.gateway import boards as gateway_boards
from machines.dc5800.units import bx, pic, slab
from machines.dl380g9.board import FACING_FRONT, FACING_REAR, FACING_RIGHT, Kit
from machines.dl380g9.kit import B, disc, F, rect, sheet

Y0, Y1 = lay.CAGE_Y
FLOOR, TOPC = 16.6, 82.0  # fan cage, above the parts at the board's front edge


# --- fans ---------------------------------------------------------------------------------------------


def fan_cage(m, arts):
    """Black cage: partitions, face with six round openings, strip with the numbers, a blue lever at each end."""
    k = Kit(arts)
    x0, x1 = -201.0, 201.0
    walls = [-198 + 66 * i for i in range(7)]
    for x in walls:
        bx(k, x - 0.8, x + 0.8, Y0, Y1, FLOOR, TOPC - 8, "black")
    for y0, y1 in ((Y0, Y0 + 5), (Y1 - 5, Y1)):
        bx(k, x0, x1, y0, y1, FLOOR, FLOOR + 1.6, "black")
    bx(k, x0, x1, Y0, Y0 + 1.6, TOPC - 4, TOPC, "steeld")
    bx(k, x0, x1, Y1 - 1.6, Y1, TOPC - 4, TOPC, "black")
    bx(k, x0, x1, Y0 - 5, Y0 - 0.2, 60, TOPC - 1, "foam")
    bx(k, x0, x1, Y1, Y1 + 7.6, TOPC - 1.6, TOPC, "black")
    pic(k, "cagestrip", (0, Y1 + 3.8, TOPC + 0.05), (1, 0, 0), (0, 1, 0), 400, 7.6)
    out = []
    for name, y, s in (("cagef", Y0 + 1.4, -1), ("cager", Y1 - 0.2, 1)):  # faces with their round mouths
        out.append(
            sheet(
                name,
                rect(x0, x1, FLOOR, TOPC - 4),
                [disc(x, 48.4, 29.4, 32) for x in lay.FANS],
                y,
                y - s * 1.2,
                m["shade"],
                "y",
                back=True,
            )
        )
    for s in (-1, 1):
        a, b = sorted((s * 201, s * 213.6))
        bx(k, a, b, Y0 + 4, Y1 - 2, 20, 74, "black")
        lo, hi = (Y0 - 14, Y1 - 14) if s < 0 else (Y0 - 24, Y1 - 6)
        k.at((a + b) / 2, (lo + hi) / 2, 75).box(b - a, hi - lo, 7.4, "hpblue", taper=0.8, floor=True)
        for i in range(5):
            bx(k, a + 2, b - 2, lo + 8 + i * 5, lo + 9.4 + i * 5, 82.2, 82.8, "hpblue")
    out.append(k.make("bits_cage", m["inside"]))
    return out


def channel(w, hx, hy, t, z0, z1, z2, col):
    """Plate with its front and rear edges folded down to a thin edge, in one skin: the shade map gets no hidden faces."""
    prof = [(-hy, z0), (-hy, z2), (hy, z2), (hy, z0), (hy - t, z1), (t - hy, z1)]
    a, b = (w._add([(x, y, z) for y, z in prof]) for x in (-hx, hx))
    for i in range(6):
        j = (i + 1) % 6
        w.poly([b + i, b + j, a + j, a + i], col)
    for q in ((0, 1, 5), (1, 2, 4, 5), (2, 3, 4)):
        w.poly([a + i for i in q], col)
        w.poly([b + i for i in reversed(q)], col)


def fans(m, arts):
    """Six Delta PFR0612XHE: black frame, red ring guard to the front, plug under the front edge."""
    out = Kit(arts)
    for i, x in enumerate(lay.FANS):
        k = Kit(arts, (x, Y0 + 7, 48.4), FACING_REAR)
        k.at().fan(60, 40, 28.6, 14, 7, 0, 4, "fan")
        for q in ((16, 0),):
            k.at().tube([(q[0], 40.6), (q[0], 44.6)], "blade", "z", 20)
        k.coin(15.6, 44.7, "fanlabel", 24)
        for a in range(8):  # guide vanes behind the wheel
            t = math.tau * a / 8
            k.wire(
                [
                    (15 * math.cos(t), 15 * math.sin(t), 42.6),
                    (24 * math.cos(t + 0.16), 24 * math.sin(t + 0.16), 42.6),
                    (29 * math.cos(t + 0.34), 29 * math.sin(t + 0.34), 42.6),
                ],
                0.9,
                "fan",
                3,
            )
        k.at(-19, -19, 43.4).wire([(0, -8, 0), (4, 0, 0.6), (9, 5, 0.4)], 0.6, "wred")
        k.at(-17.6, -20, 43.4).wire([(0, -8, 0), (4, 0, 0.6), (9, 5, 0.4)], 0.6, "wyellow")
        # red guard: ring, hub and curved bars
        k.at()
        n = 24
        for r, w in ((29.4, 1.5), (15.6, 1.0)):
            for q in range(0, n, 6):  # four arcs: a closed ring would lie over itself in the shade map
                arc = [math.tau * j / n for j in range(q, q + 7)]
                k.wire([(r * math.cos(s), r * math.sin(s), 1.6) for s in arc], w, "maroon", 3)
        k.tube([(6.4, 0.6), (6.4, 3.4)], "maroon", "z", 16)
        for a in range(8):
            t = math.tau * a / 8
            k.wire(
                [
                    (r * math.cos(t + b), r * math.sin(t + b), 1.8)
                    for r, b in ((5.6, 0), (14, 0.18), (22, 0.5), (28.8, 0.95))
                ],
                1.0,
                "maroon",
                3,
            )
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            k.at(a * 25.4, b * 25.4, 0.4).box(9, 9, 2.6, "maroon", floor=True)
        # top plate over the frame, red latch at its side
        w = Kit(arts, (x, (Y0 + Y1) / 2, 0))
        channel(w, 32.2, 26.6, 1.2, 74, 78.6, 80.4, "fan")
        w.at().label("fantop", 64, 53, z=80.45)
        lx = 33.0 if i < 5 else 26.4  # latch over the joint with the next fan, in a six-sided hollow
        half = 15.0 if i < 5 else 5.6
        w.at()
        hexa = [
            (lx - 15, -7),
            (lx - 10, -13.5),
            (lx + half * 0.67, -13.5),
            (lx + half, -7),
            (lx + half, 7),
            (lx + half * 0.67, 13.5),
            (lx - 10, 13.5),
            (lx - 15, 7),
        ]
        q = w._add([(a, b, 80.6) for a, b in hexa])
        w.poly([q + j for j in range(len(hexa))], "dark")
        w.at(lx, 0, 77).box(10.6, 15, 5.4, "maroon", taper=0.8, floor=True)
        bx(w, lx - 6.4, lx - 5.4, -8.4, 8.4, 77, 81.6, "maroond")
        # plug
        px = lay.FAN_PLUGS[i] - x
        bx(
            w,
            px - 2.4,
            px + 2.4,
            -23.2 + (Y0 - Y1) / 2 + 26.6,
            -9.4 + (Y0 - Y1) / 2 + 26.6,
            lay.ZB + 3.2,
            18.4,
            "sblack",
        )
        for q in (k, w):
            n = len(out.v)
            out.v += q.v
            out.f += [[n + j for j in f] for f in q.f]
            out.t += q.t
    return [out.make("bits_fans", m["inside"])]


# --- air baffle ---------------------------------------------------------------------------------------


def baffle(m, arts):
    """Clear plastic hood from the fans to the middle of the coolers, with the memory slots' letters on a black field."""
    c, out = m["clear"], []
    y0, y1, top = -95.0, -8.0, 78.0
    zones = ((-157, -49), (46, 146))  # over the processors: raised, reaching the coolers
    for a, b in zones:
        out.append(slab("hood", a, b, y0, y1, top, top + 1.4, c))
        for x in (a, b - 1.4):
            out.append(slab("web", x, x + 1.4, y0 + 6, y1, 44, top, c))
        out.append(slab("lipf", a + 1.4, b - 1.4, y1 - 1.4, y1, 68, top, c))
    low = 62.0
    for a, b, y2 in ((-206, -157, 16), (-49, 46, y1), (146, 206, 16)):
        out.append(slab("deck", a, b, y0, y2, low, low + 1.4, c))
        out.append(slab("front", a, b, y0, y0 + 1.4, low + 1.4, top + 1.4, c))
        if y2 > y1:
            out.append(slab("end", a, b, y2 - 1.4, y2, 47, low, c))
    for x in (-49, -2, 44.6):
        out.append(slab("fin", x, x + 1.4, y0 + 10, y1, 44, low, c))
    k = Kit(arts)
    for name, a, b, z in (
        ("let0", -205, -157, low),
        ("let1", -48, -1, low),
        ("let0", 0, 46, low),
        ("let1", 147, 205, low),
    ):
        pic(k, name, ((a + b) / 2, -78, z + 1.5), (1, 0, 0), (0, 1, 0), b - a, 19)
        pic(k, name, ((a + b) / 2, -78, z - 0.1), (-1, 0, 0), (0, 1, 0), a - b, 19)
    for name, x in (("cpu2", -103), ("cpu1", 100)):
        pic(k, name, (x, -24, top + 1.5), (1, 0, 0), (0, 1, 0), 6, 6)
        for half, r in ((9, 0.4), (3, 0.4)):  # printed frames
            y = -20.0 if half > 5 else -15.4
            k.at().wire(
                [
                    (x - half, y - half, top + 1.5),
                    (x + half, y - half, top + 1.5),
                    (x + half, y + half, top + 1.5),
                    (x - half, y + half, top + 1.5),
                    (x - half, y - half, top + 1.5),
                ],
                r,
                "white",
                3,
            )
    for x in (-199, 199):  # blue grips
        k.at(x, 5, low + 1.4).box(13, 20, 5, "hpblue", taper=1.0, floor=True)
    for x in (-103, 100):
        k.at(x, y0 + 4, top - 5).box(8, 10, 6.4, "hpblue", taper=0.6, floor=True)
    return [*out, k.make("bits_baffle", m["inside"])]


# --- riser --------------------------------------------------------------------------------------------


def riser(m, arts):
    """Riser board with three empty slots in its steel cage. The cage's rear with the slot covers is the closed model's."""
    k = Kit(arts, (lay.RISER_X, 0, 0), FACING_RIGHT)
    gateway_boards.sheet(k, "riser", lay.RISER, lay.RISER_BOX, "edgeo")
    for a, b, z in lay.RISER_SLOTS:
        k.at((a + b) / 2, z, 0).box(b - a, 7.6, 11, "sblack", z=0.1, top="s:x16" if b - a > 70 else "s:x8")
        k.at(b + 1.6, z, 0).box(3, 6, 12.6, "sblack", z=0.1)
    k.at(146, 68, 0).box(17, 19, 10, "cream", z=0.1)
    for h in (52, 42, 31):
        k.at(165, h, 0).box(7, 6, 5, "white", z=0.1)
        k.box(3.4, 3, 0.05, "ink", z=5.1)
    for a, h in ((180, 74), (181, 33)):
        k.at(a, h, 0).screw(3.6, 0, 2.2)
    k.at()
    w = Kit(arts)
    # rail over the board and across the rear, with its label
    z = 81.6
    bx(w, 78, 107, 138, 326, z, z + 1.2, "steel")
    bx(w, 107, 206, 305, 326, z, z + 1.2, "steel")
    bx(w, 78, 79.2, 138, 326, z - 7, z, "steel")
    bx(w, 78, 107, 138, 139.2, z - 7, z, "steel")
    bx(w, 78, 94, 326.6, 327.6, 20, z + 1.2, "steel")
    bx(w, 81, 93.6, 178, 184, 69, z, "steel")  # ears that carry the board
    bx(w, 81, 93.6, 300, 312, 24, z, "steel")
    pic(w, "riserstrip", (92.5, 232, z + 1.25), (0, 1, 0), (-1, 0, 0), 184, 25)
    bx(w, 80, 203, 306, 325, z + 1.2, z + 1.24, "black")
    bx(w, 52.4, 90, 325.7, 326.5, 20.8, 82, "sheet")  # inner side of the bracket with the hexagons
    pic(w, "riserwarn", (142, 313.6, z + 1.3), (1, 0, 0), (0, 1, 0), 46, 8)
    bx(w, 186, 204, 306, 325, z + 1.24, z + 1.3, "hpblue")
    bx(w, 104, 186, 321, 326, z + 1.24, z + 1.3, "hpblue")
    for y in (154, 291):  # posts with blue half-turn locks
        w.at(73.4, y, 0).tube([(4.2, 14), (4.2, 74)], "ink", "z", 12)
        w.at(73.4, y, 0).tube([(5.0, 74), (5.0, 84), (4.0, 85, "steeld"), (0.4, 85)], "steel", "z", 14)
        w.at(74.4, y, 76).box(11, 15, 6, "hpblue", taper=0.6, floor=True)
        bx(w, 76, 80, y - 8, y + 8, 72, 74, "steel")
    return [k.make("bits_riser", m["inside"]), w.make("bits_risercage", m["inside"])]


# --- disks and backplane --------------------------------------------------------------------------------


def disk(m, arts, i):
    """2.5 inch SAS disk on edge in its carrier, behind the closed model's front."""
    x = 69.8 + 16.42 * i
    k = Kit(arts)
    x0, x1, y0, y1, z0, z1 = x - 7.0, x + 7.4, F + 15.4, -224.4, 7.6, 77.4
    k.at((x0 + x1) / 2, (y0 + y1) / 2, z0).box(x1 - x0, y1 - y0, z1 - z0, "disk", floor=True)
    pic(k, "sasdisk", (x1 + 0.05, (y0 + y1) / 2, (z0 + z1) / 2), (0, 1, 0), (0, 0, 1), y1 - y0 - 1, 69)
    pic(k, "sasboard", (x0 - 0.05, (y0 + y1) / 2, (z0 + z1) / 2), (0, -1, 0), (0, 0, 1), y1 - y0 - 1, 69)
    bx(k, x0 + 0.6, x0 + 6, y1, y1 + 1.0, 22, 60, "sblack")  # its connector
    for z in (z0 - 1.6, z1):  # rails of the carrier with bright springs at the front
        bx(k, x0 + 0.8, x1 - 0.8, y0 - 3, y1 + 6, z, z + 1.6, "black")
        for q in range(4):
            bx(
                k,
                x0 + 1.4 + q * 3.2,
                x0 + 3.4 + q * 3.2,
                y0 + 1,
                y0 + 9,
                z - 0.25 if z < 40 else z + 1.6,
                z if z < 40 else z + 1.85,
                "alu",
            )
    return [k.make("bits_disk", m["inside"])]


def backplane(m, arts):
    x0, z0, x1, z1 = lay.BP
    k = Kit(arts, (0, lay.BP_Y, 0), FACING_FRONT)
    a, b = lay.BP_SLOT
    out = Kit(arts)
    # one sheet between the slots: strips above and below, webs between
    gap = [(x + 8.2 - 1.6, x + 8.2 + 1.6) for x in lay.BP_X[:7]]
    xs = [x0, *[q for g in gap for q in g], x1]
    pieces = [(x0, z0, x1, a), (x0, b, x1, z1)] + [(xs[i], a, xs[i + 1], b) for i in range(0, len(xs), 2)]
    for p in pieces:
        for z, name, s in ((0.0, "bp", 1), (-1.6, "bp_b", -1)):
            r = k.rects[name][0]

            def uv(x, h, r=r, s=s):
                f = (x - x0) / (x1 - x0) if s > 0 else (x1 - x) / (x1 - x0)
                return (r[0] + (r[2] - r[0]) * f, r[1] + (r[3] - r[1]) * (h - z0) / (z1 - z0))

            q = [(p[0], p[1]), (p[2], p[1]), (p[2], p[3]), (p[0], p[3])][::s]
            k.at()
            n = k._add([(*c, z) for c in q])
            k.poly([n, n + 1, n + 2, n + 3], [uv(*c) for c in q])
    for u0, h0, u1, h1 in ((x0, z0, x1, z1), *[(g[0], a, g[1], b) for g in gap]):
        for (p, q), (r, s) in zip(
            ((u0, h0), (u1, h0), (u1, h1), (u0, h1)), ((u1, h0), (u1, h1), (u0, h1), (u0, h0)), strict=True
        ):
            n = k._add([(p, q, -1.6), (r, s, -1.6), (r, s, 0), (p, q, 0)])
            k.poly([n, n + 1, n + 2, n + 3], "edge")
            k.poly([n + 3, n + 2, n + 1, n], "edge")
    c, d = lay.BP_SOCKET
    for x in lay.BP_X:
        k.at(x, (c + d) / 2, 0).box(4.6, d - c, 6.6, "sblack", z=0.1, taper=0.3)
        k.box(1.2, d - c - 6, 0.05, "dark", z=6.7)
    # rear: two SAS sockets, power plug, coils
    r = Kit(arts, (0, lay.BP_Y + 1.6, 0), FACING_REAR)
    for x in (74, 160):
        r.at(-x, 56, 0).box(9, 20, 14, "tin", z=0.1)
    r.at(-108, 62, 0).box(12, 14, 11, "sblack", z=0.1)
    for x, z in ((134, 40), (118, 34), (134, 66)):
        r.at(-x, z, 0).box(10, 10, 5, "coil", z=0.1, taper=0.4)
    for x, z in ((126, 40), (168, 32), (84, 34)):
        r.at(-x, z, 0).box(9, 9, 1.4, "chip", z=0.1)
    for s in (-1, 1):  # brackets by which it hangs on the cage
        bx(out, 126 + s * 62 - 4, 126 + s * 62 + 4, lay.BP_Y + 1.7, lay.BP_Y + 3, 60, 84, "steel")
        out.at(126 + s * 62, lay.BP_Y + 3, 74, rx=-90).tube([(4, 0), (4, 7), (3, 7.6)], "hpblue", "z", 14)
    return [q.make("bits_bp", m["inside"]) for q in (k, r, out)]


# --- supply, media bay, storage battery ------------------------------------------------------------------


def supply(m, arts):
    """500 W Flex Slot supply: folded case, blue label above, open grille and contact edge at the inner end."""
    y0, y1, x0, x1 = 146.0, B - 29, -209.6, -143.6
    cx = (x0 + x1) / 2
    k = Kit(arts)
    out = [slab("psbody", x0, x1, y0, y1, 5.6, 42, m["galv"])]
    pic(k, "psulabel", (cx - 2, 232, 42.06), (0, -1, 0), (1, 0, 0), 116, 51)
    pic(k, "grille", (cx, y0 - 0.06, 24), (1, 0, 0), (0, 0, 1), 65, 35.6)
    bx(k, x0, x0 + 1, y0, y1, 2.4, 5.6, "sheet")
    bx(k, x1 - 1, x1, y0, y1, 2.4, 5.6, "sheet")
    bx(k, x0, x1, y0 + 2, y1, 2.4, 3.2, "sheet")
    bx(k, x0 + 2, x1 - 2, y0 - 2, y1, 5.6 + 0.0, 5.7, "pcbg")
    bx(k, -207.6, -154.6, 135.4, y0 + 4, 5.7, 7.6, "gilt")
    bx(k, -207.6, -154.6, 141.4, y0 + 4, 7.6, 7.7, "pcbg")
    for x, y in ((-204, 300), (-150, 300), (-150, 180)):
        k.at(x, y, 41.4).screw(2.6, 0, 0.7)
    return [*out, k.make("bits_psu", m["inside"])]


def media_box(m, arts):
    """Folded steel box behind the media bay's face, open for the DVD drive above."""
    k = Kit(arts)
    x0, x1, y0, y1 = -214.0, -78.6, F + 12, -204.0
    bx(k, x0, x1, y0, y1, 4.0, 5.0, "sheet")
    bx(k, x0, x1, y0, y1, 80.6, 81.6, "sheet")
    for x in (x0, x1 - 1):
        bx(k, x, x + 1, y0, y1, 5.0, 80.6, "sheet")
    bx(k, x0 + 1, x1 - 1, y1 - 1, y1, 5.0, 63.4, "sheet")
    bx(k, x0 + 1, x1 - 1, y0 + 4, y1, 63.4, 64.4, "sheet")
    for i in range(6):
        bx(k, -190 + 15.4 * i, -180 + 15.4 * i, y1, y1 + 0.08, 24, 44, "dark")
    for x in (-206, -86):
        k.at(x, y1, 72, rx=-90).tube([(3.4, 0), (3.4, 5), (2.4, 5.6)], "steel", "z", 12)
    # sockets behind the USB and VGA openings
    for x, w in ((-187, 16), (-101, 16), (-147, 34)):
        bx(k, x - w / 2, x + w / 2, F + 11, F + 32, 48.4, 62.6, "tin")
    return [k.make("bits_media", m["inside"])]


def optical(m, arts):
    k = Kit(arts)
    x0, x1, y0, y1 = -211.4, -83.0, F + 5.3, -209.0
    bx(k, x0, x1, y0, y1, 66.0, 77.6, "disk")
    pic(k, "dvd", ((x0 + x1) / 2, (y0 + y1) / 2, 77.66), (1, 0, 0), (0, 1, 0), 108, 96)
    bx(k, -120, -96, y1, y1 + 3, 67, 72, "sblack")
    return [k.make("bits_dvd", m["inside"])]


def storage_battery(m, arts):
    """HP Smart Storage Battery in its holder, with the lead to the board's white plug."""
    k = Kit(arts)
    x0, x1, y0, y1 = -62.0, 84.0, -197.0, -176.0
    bx(k, x0, x1, y0, y1, 2.2, 19, "black")
    pic(k, "sbatt", (8, -186.5, 19.06), (-1, 0, 0), (0, -1, 0), 126, 20)
    for x in (x0 - 4, x1):
        bx(k, x, x + 4, y0 - 1.6, y1 + 1.6, 1.8, 14, "black")
    bx(k, x0 - 10, x0 - 4, y0 + 1, y1 - 1, 2.2, 22, "hpblue")
    bx(k, x0 - 24, x0 - 10, y0 + 5, y1 - 4, 2.2, 8, "hpblue")
    for i, c in enumerate(("wred", "wred", "wyellow", "wblack", "wblack", "wwhite")):
        d = i * 1.5
        k.at().lead(
            [
                (58 + d, -178 - d, 19.4),
                (30 + d, -181 + d * 0.8, 23),
                (-8 + d, -178 + d * 0.6, 22),
                (-28 + d * 0.8, -170, 14),
                (-37.6 + d, -156, 9),
            ],
            0.75,
            c,
            4,
            4,
        )
    bx(k, -39.4, -28.6, -157.4, -152.4, 4.4, 12, "white")
    return [k.make("bits_sbatt", m["inside"])]


# --- cables ---------------------------------------------------------------------------------------------


def cable_backplane(m, arts):
    """Two teal SAS cables along the right wall to the controller, and the power lead of the backplane."""
    k = Kit(arts)
    y0, z = lay.BP_Y + 1.6, 58
    for i, (x, py) in enumerate(((74, 93), (160, 113))):
        bx(k, x - 3.4, x + 3.4, y0 + 11, y0 + 27, z - 10, z + 6, "ink")
        o, lift = i * 1.3, 12.6 * i
        pts = [
            (x, y0 + 26, z - 2),
            (x + 16, -178 + 2 * i, z - 6 + i * 2),
            (190 + i * 6, -175 + 2 * i, 36 + lift),
            (211.6 + o, -158, 20 + lift),
            (212.0 + o, -90, 20 + lift),
            (212.0 + o, 30, 20 + lift),
            (209 + o, 72, 26 + lift),
            (168, 92 + 14 * i, 34),
            (118, py, 24),
            (92, py, 18.6),
        ]
        side = [
            (0, 0, 1),
            (0, 0, 1),
            (0, 0, 1),
            (0, 0, 1),
            (0, 0, 1),
            (0, 0, 1),
            (0, 0.4, 1),
            (0, 1, 0.3),
            (0, 1, 0),
            (0, 1, 0),
        ]
        k.at().twist(pts, side, 11.4, "ribbon", 5)
        bx(k, 79.8, 98, py - 7, py + 7, lay.CARD_Z + 1.4, lay.CARD_Z + 8.6, "ink")
        bx(k, 88, 104, py - 4, py + 4, lay.CARD_Z + 8.7, lay.CARD_Z + 9.4, "ink")
    for i in range(6):
        a, b = (i % 3 - 1) * 2.6, (i // 3) * 2.6
        k.at().lead(
            [
                (108 + a, y0 + 20, 60 + b),
                (107 + a, -187, 52 + b),
                (92, -174 + a, 34 + b),
                (56, -170 + a, 25 + b),
                (24 + a * 1.6, -162, 9 + b),
                (18 + a * 2, -153, 7 + b),
            ],
            1.25,
            "sleeve",
            5,
            4,
        )
    bx(k, 102.6, 113.4, y0 + 11.2, y0 + 23, 56, 68, "sblack")
    bx(k, 9.4, 26.6, -164, -152.2, 4.4, 12, "sblack")
    k.at().lead([(97, -178, 41), (84, -173, 32.5), (70, -170.8, 29)], 4.6, "tag", 8, 4)
    return [k.make("bits_cablebp", m["inside"])]


def cable_media(m, arts):
    """Front sockets and DVD drive: black leads along the left wall, then across behind the coolers."""
    k = Kit(arts)
    ends = (
        ((-186, 40), (182, 187, 9), 2.4, 0),
        ((-120, 69), (174, 60, 12), 2.0, 1),
        ((-150, 40), (-146, 75, 15), 2.0, 2),
    )
    for (x, z), (tx, ty, tz), r, i in ends:
        d = i * 4.8
        pts = [(x, -203, z), (x - 8 + d, -190, z - 6), (-200 + d * 0.6, -178, 40), (-211.4, -160, 62 + d)]
        pts += [(-212.4, -130, 64 + d), (-212.4, -20, 64 + d), (-206, 36, 62 + d)]
        if i < 2:
            pts += [(-176, 62 + d, 46), (-120, 66 + d, 40), (0, 68 + d, 38), (100, 76 + d, 38)]
            pts += (
                [(140, 108, 36), (166, 140, 34), (178, 150, 26), (tx, 172, 18)]
                if i == 0
                else [(140, 72, 34), (166, 66, 26)]
            )
        else:
            pts += [(-180, 62, 40), (-150, 70, 30), (-134, 75, 18)]
        k.at().lead([*pts, (tx, ty, tz + 1)], r, "sleeve", 6, 3)
        bx(k, x - 6, x + 6, -203.6, -192, z - 4, z + 4, "sblack")
    bx(k, 172, 192, 186.6, 197.4, 9.6, 16, "sblack")
    bx(k, 169, 179, 53, 68, 10.6, 19, "sblack")
    bx(k, -148, -130, 69.6, 80.4, 12.4, 18.6, "sblack")
    for p, q in (((-120, 66, 40), (-90, 67, 39.6)), ((60, 73.6, 38.2), (88, 75.4, 38.2))):
        k.at().wire([p, q], 3.4, "tag", 8)
    return [k.make("bits_cablemedia", m["inside"])]
