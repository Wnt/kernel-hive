"""What slides out of the back of the Xerox 6085 besides the cards, and the cage it all stands in.

Power supply, rigid disk with its interface board, fan tray, cage. Frame of xdr6085_unit, places in xdr6085_layout.
Sources: xdr6085.sources.md, "Inside"."""

import math

import bits
import geo
from inside import cable, plated
from mathutils import Matrix

from machines import xdr6085_layout as lay


def sheets(m, obs):
    return plated(obs, {"zinc": m["galv"]})


def cage(m, uv, rects):
    """Zinc-plated sheet: two walls, a wall between cards and supply, floor, deck with slots, the hood on top."""
    g, x = m["galv"], lay.SIDE_X
    y0, y1, z0, z1 = lay.CAGE
    ym, dy = (y0 + y1) / 2, y1 - y0
    out = [geo.box("wall", (0.9, dy, z1 - 14), (s * x, ym, 14), g, 0) for s in (-1, 1)]
    out.append(geo.box("divider", (0.9, dy - 6, 503 - z0), (lay.WALL, ym - 2, z0), g, 0))
    out.append(geo.box("shelf", (lay.WALL + x - 1, dy - 6, 0.9), ((lay.WALL - x) / 2, ym - 2, lay.SHELF), g, 0))
    # wall between the supply's bay and the empty strip beside C5; it carries the type label's edge
    out.append(geo.box("inner", (0.9, 226, 503 - z0), (-47.3, 20 + 113, z0), g, 0))
    floor = geo.box("floor", (2 * x - 1, dy, 0.9), (0, ym, z0), g, 0)
    r = lay.FAN / 2 - 6
    geo.cut(floor, [geo.cylinder("s", r, z0 - 4, z0 + 4, "z", None, (fx, fy), 28) for fx, fy in lay.FANS], g)
    deck = geo.box("deck", (x - lay.WALL - 1, dy - 17, 0.9), ((x + lay.WALL) / 2, ym + 8, z1), g, 0)
    slots = [geo.box("s", (13, 44, 8), (cx - 2, 62 + 54 * j, z1 - 4), None, 0) for cx in lay.SLOT for j in range(4)]
    geo.cut(deck, slots, g)
    out += [floor, deck]
    # hood: the air leaves it through the fins at the rear
    for s in (-1, 1):
        out.append(geo.box("hood", (0.9, y1 - 29, 53), (s * (x - 1.6), (29 + y1) / 2, z1 + 1), g, 0))
    out.append(geo.box("hood", (2 * x - 4, 0.9, 53), (0, 29, z1 + 1), g, 0))
    out.append(geo.box("roof", (2 * x - 3, y1 - 29, 0.9), (0, (29 + y1) / 2, 524), g, 0))
    # frame in front, on which the backplane is screwed
    ya, yb = lay.BP_Y[1] + 0.1, y0 + 0.9
    fy, fd = (ya + yb) / 2, yb - ya
    for a, b, c, d in (
        (-x, -106, 45, 452),
        (106.2, x, 45, 470),
        (97, 104, 466, 503),
        (100, x, 460, 470),
        (-x, x, 45, 60),
        (-x, x, 271.5, 281),
        (-x, -12, 443, 452),
        (2, x, 494, 503),
    ):
        if a == 2:
            a = 0
        out.append(geo.box("front", (b - a, fd, d - c), ((a + b) / 2, fy, c), g, 0))
    k = bits.Kit(uv, rects)
    for cx in lay.SLOT:  # guides for the boards
        bx = cx + lay.BOARD_X + 0.8
        for z in (z0 + 0.9, z1 - 3.4):
            for s in (-1, 1):
                k.at(bx + s * 2.4, 150, z).box(1.8, 236, 3.4, "guide")
    for z in (lay.SHELF + 0.9, 500.0):
        for s in (-1, 1):
            k.at(lay.J_SUPPLY[0] + s * 2.4, 150, z).box(1.8, 200, 2.4, "guide")
    return out, k


def supply(m, uv, rects, face):
    """Closed metal case with ventilation holes; its circuit board ends in the plug for the backplane."""
    x0, x1, y0, y1, z0, z1 = lay.PSU
    g = m["galv"]
    out = [
        geo.box(
            "case", (x1 - x0, y1 - y0 - 1.5, z1 - z0 - 3.5), ((x0 + x1) / 2, (y0 + y1 - 1.5) / 2, z0 + 3.5), g, 0.8, 1
        )
    ]
    k = bits.Kit(uv, rects)
    xc, zc, n = lay.J_SUPPLY
    k.at(0, 0, 0)
    k.box(1.6, 24, 150, "pcb", x=xc, y=y0 - 1, z=zc - 72)
    k.at(xc, y0 - 1.0, zc, rx=90).box(9.4, n * 2.54 + 10, 9.0, "connbrown", taper=0.2)
    k.box(1.2, n * 2.54, 0.6, "blade", z=9.0)
    k.at(0, 0, 0)
    for x, s in ((x0 - 0.12, -1), (x1 + 0.12, 1)):  # holes in both sides, printed
        for j in range(2):
            a, b = y0 + 24 + 92 * j, y0 + 96 + 92 * j
            p = [(x, b, z0 + 28), (x, a, z0 + 28), (x, a, z0 + 196), (x, b, z0 + 196)]
            k.quad(p if s < 0 else [p[1], p[0], p[3], p[2]], "holes")
    # lip to pull it by
    k.box(44, 12, 1.4, "alu", x=(x0 + x1) / 2 - 6, y=y1 + 6, z=z0 - 1.2)
    k.box(44, 1.4, 5, "alu", x=(x0 + x1) / 2 - 6, y=y1 + 12, z=z0 - 4.8)
    return [*face, *sheets(m, out), k.make("bits_psu", m["bits"])]


def ribbon(k, path, zc, wide, rect):
    """Flat cable, z across; path in (x, y)."""
    u0, v0, u1, v1 = k.rects[rect][0]
    k.at(0, 0, 0)
    for off, turn in ((0.0, False), (0.5, True)):
        pts = []
        for i, p in enumerate(path):
            a, b = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
            d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
            pts.append((p[0] - (b[1] - a[1]) / d * off, p[1] + (b[0] - a[0]) / d * off))
        for a, b in zip(pts, pts[1:], strict=False):
            n = k._add([(*a, zc - wide / 2), (*b, zc - wide / 2), (*b, zc + wide / 2), (*a, zc + wide / 2)])
            q = [(u0, v0), (u0, v1), (u1, v1), (u1, v0)]
            k.poly([n + 3, n + 2, n + 1, n] if turn else [n, n + 1, n + 2, n + 3], q[::-1] if turn else q)


def bend(p0, p1, p2, p3, n=7):
    out = []
    for i in range(n + 1):
        t = i / n
        w = ((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t**3)
        out.append(tuple(sum(c * q[j] for c, q in zip(w, (p0, p1, p2, p3), strict=True)) for j in (0, 1)))
    return out


def disk(m, uv, rects, face):
    """Half-height drive on its side in a sheet carrier, the interface board in front of it with its two flat cables."""
    x0, x1, y0, y1, z0, z1 = lay.DISK
    g, k = m["galv"], bits.Kit(uv, rects)
    out = [
        geo.box("carrier", (0.9, 236, 209), (-53.6, 137, 66), g, 0),
        geo.box("carrier", (52, 236, 0.9), (-79.5, 137, 65.6), g, 0),
    ]
    out += [
        geo.box("carrier", (0.9, 15, 170), (-53.6, 25, 98), g, 0),
        geo.box("bracket", (24, 0.9, 12), (-65, 44.8, 100), g, 0),
        geo.box("bracket", (24, 0.9, 12), (-65, 44.8, 252), g, 0),
    ]
    k.at(0, 0, 0)
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    # casting: base and lid, with the joint between them; the board of the drive on the side that faces out
    k.box(20, y1 - y0, z1 - z0, "driveframe", x=xm + 8, y=ym, z=z0)
    k.box(12, y1 - y0 - 8, z1 - z0 - 8, "alu", x=xm - 7, y=ym, z=z0 + 4)
    k.box(1.6, y1 - y0 - 6, z1 - z0 - 4, "pcb", x=x0 + 6.5, y=ym, z=z0 + 2)
    k.box(4.0, 4, z1 - z0 - 14, "driveframe", x=x1 - 3, y=y1, z=z0 + 7)
    k.at(x0 + 5.6, ym, (z0 + z1) / 2, ry=-90)  # local x up the drive, z out to -x
    k.tube([(33, 0.0), (33, 2.4), (30, 3.4)], "alu", "z", 28)
    k.tube([(9, 3.4), (9, 4.8), (7, 5.2)], "driveframe", "z", 16)
    for a, b, c, d in (
        (-58, -70, 12, 44),
        (-40, -76, 12, 30),
        (52, -66, 16, 50),
        (56, 20, 9, 24),
        (56, 56, 9, 24),
        (-56, 10, 9, 24),
        (-56, 50, 9, 24),
        (-20, -78, 9, 20),
    ):
        k.box(c, d, 3.8, "chip", x=a, y=b, z=0.3, taper=0.3)
    for a, b in ((-60, 84), (60, 84), (30, -84), (40, -46)):
        k.box(7, 5, 5, "yellowcap", x=a, y=b, z=0.2, taper=0.6)
    k.at(x1 - 0.2, ym, (z0 + z1) / 2, ry=90).label("disklabel", 90, 44, z=0.05)
    for s in (-1, 1):  # clips to the carrier
        k.at(-56, ym + s * 60, (z0 + z1) / 2, ry=90).screw(3.2, 0.2, 1.8)
    # interface board; local x runs up, y to the rear, its parts face the open side
    xb, a0, a1, b0, b1 = lay.ADAPT
    keep = Matrix(((0, 0, -1, xb), (0, 1, 0, a0), (1, 0, 0, b0), (0, 0, 0, 1)))
    k.m = keep
    w, h = b1 - b0, a1 - a0
    k.box(w, h, 1.6, "pcb", x=w / 2, y=h / 2, z=-1.6, floor=True)
    k.label("adapter", w, h, x=w / 2, y=h / 2, z=0.03)
    k.box(101, 9.0, 9.6, "connbrown", x=85, y=4.0, z=0.3, taper=0.3)
    k.box(87, 3.0, 7.2, "tan", x=85, y=-1.2, z=1.2)
    for s in (-1, 1):
        k.box(8, 8, 3, "tin", x=85 + s * 46, y=6, z=0.2)
    for j in range(32):
        k.box(0.9, 5, 0.7, "tin", x=85 + (j - 15.5) * 2.54, y=10.6, z=1.4)
    for c, ln in ((38, 32), (88, 50)):  # headers under the flat cables
        k.box(ln, 6, 4.4, "chokeblack", x=c, y=20, z=0.1)
    # flat cables: out, round and back into the plugs on the drive's edge
    px = x0 + 6.5
    for rect, c, wide, dz, ln in (("rib20", 38, 25.4, 0, 38), ("rib34", 88, 43.2, 0, 55)):
        zc = b0 + c + dz
        ribbon(k, bend((xb - 4.6, a0 + 21), (xb - 13, a0 + 17), (px + 3, a0 - 2), (px, a0 + 14)), zc, wide, rect)
        k.at(0, 0, 0)
        k.box(8.4, 18, ln, "connbrown", x=px, y=a0 + 23, z=zc - ln / 2)
    # power lead with its white plug
    k.at(0, 0, 0)
    zt = z1 - 14
    k.box(12, 14, 22, "nylon", x=px + 2, y=a0 + 27, z=zt - 11)
    k.box(9, 5, 20, "black", x=px + 2, y=a0 + 18.5, z=zt - 10)
    for j, col in enumerate(("orange", "violet", "wyellow", "black")):
        cable(
            k,
            [
                (xb - 0.4, a0 + 15 - 1.6 * j, b0 + 119 + 5.2 * j),
                (xb - 6, a0 + 9, b0 + 120 + 5 * j),
                (px + 4, a0 + 8, zt - 6 + 4 * j),
                (px + 2, a0 + 17, zt - 6.6 + 4.4 * j),
            ],
            0.9,
            col,
            6,
            4,
        )
    cable(
        k, [(xb - 0.4, a0 + 20, b0 + 116), (xb - 5, a0 + 25, b0 + 128), (-66, a0 + 27.5, b0 + 150)], 0.8, "wgreen", 6, 4
    )
    return [*face, *sheets(m, out), k.make("bits_disk", m["bits"])]


def fan_tray(m, uv, rects):
    """Sheet tray with three axial fans that blow up into the cage; its rear lips are the handles."""
    x0, x1, y0, y1, z0, z1 = lay.TRAY
    g, k = m["galv"], bits.Kit(uv, rects)
    top = geo.box("tray", (x1 - x0, y1 - y0, 1.0), ((x0 + x1) / 2, (y0 + y1) / 2, z1 - 1), g, 0)
    r = lay.FAN / 2 - 3.5
    geo.cut(top, [geo.cylinder("s", r, z1 - 6, z1 + 6, "z", None, p, 32) for p in lay.FANS], g)
    out = [top]
    for x in (x0 + 0.5, x1 - 0.5):
        out.append(geo.box("flange", (1.0, y1 - y0, z1 - z0), (x, (y0 + y1) / 2, z0), g, 0))
        out.append(geo.box("flange", (7, y1 - y0, 0.9), (x + (3 if x < 0 else -3), (y0 + y1) / 2, z0), g, 0))
    out.append(geo.box("lip", (x1 - x0, 1.0, 13), (0, y1 - 0.5, z1 - 13), g, 0))
    out.append(geo.box("lip", (118, 7.4, 1.0), (x1 - 59, y1 + 3.2, z1 - 13), g, 0))
    out.append(geo.box("lip", (102, 3.4, 1.0), (x0 + 51, y1 + 1.2, z1 - 13), g, 0))
    h = 25.4
    for fx, fy in lay.FANS:
        ob = geo.box("fanframe", (lay.FAN, lay.FAN, h), (fx, fy, z1 - 1 - h), m["black"], 0)
        geo.cut(ob, [geo.cylinder("s", r - 0.5, z1 - 60, z1 + 10, "z", None, (fx, fy), 32)], m["black"])
        out.append(ob)
        k.at(fx, fy, z1 - 1 - h)
        k.tube([(17, 2.0), (17, 21.0), (15.6, 22.4)], "fanblack", "z", 20)
        k.label("hub", 22, 22, z=22.45)
        for i in range(4):
            k.at(fx, fy, z1 - 1 - h, rz=45 + 90 * i).box(28, 4, 2.4, "fanblack", x=30, z=0.4)
        for i in range(7):
            k.at(fx, fy, z1 - 1 - h)
            t = 2 * math.pi * i / 7
            row = []
            for j in range(4):
                rr, sweep = 16.4 + j * 8.4, 0.14 * j
                for q, z in ((-0.36, 6.0 + j * 0.8), (0.0, 13.0), (0.36, 20.0 - j * 0.6)):
                    b = t + sweep + q * (17 + 5 * j) / rr
                    row.append((rr * math.cos(b), rr * math.sin(b), z))
            n = k._add(row)
            for j in range(3):
                for e in range(2):
                    c = [n + 3 * j + e, n + 3 * j + e + 1, n + 3 * j + e + 4, n + 3 * j + e + 3]
                    k.poly(c, "fanblack")
                    k.poly(c[::-1], "fanblack")
    # plug for the backplane on its bracket, short wires to the fans
    bx, by = -88.0, y0 + 14
    out.append(geo.box("fanbracket", (24, 1.0, 26), (bx, by + 6, z1 - 27), g, 0))
    k.at(bx, by + 1, z1 - 18).box(12, 16, 9, "nylon")
    k.at(bx + 12, by + 34, z1 - 16).box(9, 16, 8, "nylon")
    k.at(0, 0, 0)
    for j, col in enumerate(("wred", "black", "wred", "black")):
        s = j * 1.9
        cable(
            k,
            [(bx - 3 + s, by + 9, z1 - 13), (bx - 2 + s, by + 18, z1 - 12), (bx + 9 + s, by + 26, z1 - 12)],
            0.8,
            col,
            5,
            4,
        )
    for (fx, fy), s in zip(lay.FANS, (0, 1, 2), strict=True):
        e = (fx - 40, fy - 40 if s < 2 else fy - 47, z1 - 10)
        for d, col in ((0, "wred"), (1.9, "black")):
            cable(
                k,
                [
                    (bx + 10 + 2 * s, by + 41, z1 - 12 - d),
                    (bx + 16 + 6 * s, by + 54, z1 - 9 - d),
                    ((bx + e[0]) / 2 + 10, by + 48 + 14 * s, z1 - 9 - d),
                    (e[0], e[1], e[2] - d),
                ],
                0.8,
                col,
                5,
                4,
            )
    return [*sheets(m, out), k.make("bits_fans", m["bits"])]
