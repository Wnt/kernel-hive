"""What fills the Sun Fire V120 besides its boards: disk cages, power supply, fans, duct, drives, card reader, cables. Places come from
inlayout.py; shapes follow the photos of the open server. Sources and estimates: sources.md, "Inside".
"""

import math

import geo

from machines.dl380g9 import kit
from machines.gateway import boards as gateway_boards
from machines.v120 import inlayout as lay
from machines.dc5800.units import bx, pic
from machines.v120.board import Kit, top
from machines.v120.layout import F, H, R, tx, ty, W

TO_FRONT = ((1, 0, 0), (0, 0, -1), (0, 1, 0))  # a to the right, h up, parts to the front
TO_REAR = ((-1, 0, 0), (0, 0, 1), (0, 1, 0))


def window(x, s, y, h, dy):
    """Opening in the top of a disk cage: 36 mm wide, square inner end, and a round lobe `dy` off the middle of the outer end."""
    a, b, c, r = 4.5, 40.5, 2.0, 9.6
    pts = [(a, -h / 2 + c), (a + c, -h / 2), (b - c, -h / 2), (b, -h / 2 + c)]
    pts += [(b - 6.3 + r * math.cos(t), dy + r * math.sin(t)) for t in (math.radians(d) for d in range(-48, 49, 16))]
    pts += [(b, h / 2 - c)] if dy + 7.2 < h / 2 - c else []  # the rear lobe runs into the corner
    pts += [(b - c, h / 2), (a + c, h / 2), (a, h / 2 - c)]
    pts = [(x + s * u, y + v) for u, v in pts]
    return pts if s > 0 else pts[::-1]


def cage(m, arts, old):
    """Sheet metal that stays in the case. `old` is the closed model's sheet work: it gets the openings that only show inside."""
    g = m["galv"]
    for o in old:
        n = o.name.split(".")[0]
        if n == "front":
            a, b, c, d = lay.HOLDER
            geo.cut(o, [kit.block("c", a + 1, b - 1, F - 3, F + 5, c + 1, d - 2, None)], g)
        if n == "recess":
            geo.cut(o, [kit.block("c", -186.0, -117.0, 455, 470, 6.8, 17.4, None)], g)
    out = []
    y0, y1 = lay.CAGE_Y
    for x0, x1 in lay.CAGES:
        q = (x1 - x0) / 2
        x = x0 + q
        holes = [window(x, s, y, h, dy) for s in (-1, 1) for y, h, dy in ((y0 + 34, 24, 0), (y1 - 21, 21, 3.0))]
        out.append(kit.sheet("cagetop", kit.rect(x0, x1, y0, y1), holes, 40.6, 39.6, g, axis="z", back=True))
    for a, b in ((-22.5, -21.6), (89.9, 92.3), (205.2, 206.2)):
        out.append(kit.block("cageside", a, b, y0, y1, 1.6, 39.6, g))
    x0, x1, y0, y1, z = lay.MEDIA
    holes = [kit.disc(tx(268), ty(705), 5.4, 16), kit.disc(tx(268), ty(800), 5.0, 16), geo.rrect(3.4, 32, 1.6, 4, tx(248), ty(728))]
    out.append(kit.sheet("mediatop", kit.rect(x0, x1, y0, y1), holes, z, z - 0.8, g, axis="z", back=True))
    out.append(kit.block("mediaside", x1 - 0.9, x1, y0, y1, 1.6, z - 0.8, g))
    k = Kit(arts)
    for x, y in lay.SCREWS:
        k.at(x, y, 1.6).tube([(2.7, 0), (2.7, 3.3), (0.6, 3.3)], "zinc", "z", 10)
    for x0, x1 in lay.CAGES:  # spring clips over the rear edge of each cage
        for s in (-1, 1):
            x = (x0 + x1) / 2 + s * 22
            bx(k, x - 8, x + 8, lay.CAGE_Y[1] - 9, lay.CAGE_Y[1] + 1.4, 40.6, 41.2, "nickel")
            for i in (-1, 0, 1):
                bx(k, x + 5.2 * i - 1.9, x + 5.2 * i + 1.9, lay.CAGE_Y[1] + 1.0, lay.CAGE_Y[1] + 1.8, 33, 41.2, "nickel")
    for x, y in ((-150, 160), (-60, 160), (-45, 60), (150, 300), (120, 400), (170, 400)):
        k.at(x, y, 1.6).tube([(3.1, 0), (2.6, 0.8), (0.8, 0.9)], "zinc", "z", 10)
    # holder of the configuration card, in front of the sheet, and two light guides beside it
    a, b, c, d = lay.HOLDER
    z = lay.SCC[4]
    bx(k, a, b, F - 3.2, F + 0.2, c, z - 1.0, "purple")
    bx(k, a, b, F - 3.2, F + 0.2, z + 1.0, d, "purple")
    for u, v in ((a, lay.SCC[0] - 0.8), (lay.SCC[1] + 0.8, b)):
        bx(k, u, v, F - 3.2, F + 0.2, z - 1.0, z + 1.0, "purple")
    for x, col in ((-205.4, "leaf"), (-193.2, "amber")):
        k.at(x, F + 0.4, 32.0, rx=90).tube([(1.7, 0), (1.7, 1.0), (1.0, 1.5)], col, "z", 10)
    return [*out, k.make("bits_case", m["inside"])]


def bundle(k, a, b, cols, r=0.85, rise=16.0, spread=2.1):
    """Loose wires from the row at a to the row at b, over an arch."""
    n = len(cols)
    k.at()
    for i, c in enumerate(cols):
        t = i - (n - 1) / 2
        p, q = (a[0] + t * spread * 0.55, a[1], a[2] + (i % 3) * 1.6), (b[0] + t * spread, b[1] + (i % 2) * 4.2 - 2.1, b[2])
        lift = q[2] + rise * (0.55 + 0.07 * (i % 4))
        k.lead([p, (p[0] - 3, p[1] - 9, p[2] + 2), ((p[0] + q[0]) / 2 + 8, min(p[1], q[1]) - 14 - (i % 3), (p[2] + lift) / 2), (q[0] + 3, q[1] - 7, lift - 3), (q[0], q[1], lift - 6), q], r, c, 4, 4)


def supply(m, arts):
    """Delta's 130 W supply: steel box, labels, wires with the plug, fan 4 at its front end."""
    x0, x1, y0, y1, z0, z1 = lay.SUPPLY
    out = [kit.block("psubox", x0, x1, y0, y1, z0, z1, m["zinc"], 0.5)]
    k = Kit(arts)
    xm = (x0 + x1) / 2
    # labels are read from the rear
    pic(k, "psu", (xm + 0.6, y0 + 62, z1 + 0.08), (-1, 0, 0), (0, -1, 0), 92, 63.7)
    pic(k, "danger", (xm - 1.0, y0 + 117.5, z1 + 0.08), (-1, 0, 0), (0, -1, 0), 88, 46.9)
    for x, y in ((x1 - 7, y0 + 14), (x1 - 6, y0 + 154), (x0 + 30, y0 + 6), (x1 - 5, y0 + 34)):
        k.at(x, y, z1).screw(2.8, 0, 0.9)
    a, b, c, d = lay.FAN4
    k2 = Kit(arts, ((a + b) / 2, d + 0.1, 21.4), TO_FRONT)
    k2.at().fan(38.4, d - c, 17.6, 8.2, 7, 0, 0.2, "fan")
    x, y, w, h = lay.field(*lay.POWER)
    z = lay.ZB + 11.4
    bx(k, x - w / 2 + 0.6, x + w / 2 - 0.6, y - h / 2 + 0.6, y + h / 2 - 0.6, z, z + 6.0, "white")
    cols = ("worange", "worange", "wred", "ink", "wred", "ink", "wred", "ink", "wyellow", "wred", "ink", "worange", "wblue", "wred", "ink", "wyellow")
    bundle(k, (x0 + 14, y0 + 0.5, 30), (x, y, z + 6.0), cols, 0.9, 12.0, w / 17.5)
    k.at(x0 + 14, y0 - 1.2, 31.5).box(19, 2.4, 9, "tie", z=-4.5, floor=True)
    return [*out, k.make("bits_psu", m["inside"]), k2.make("bits_fan4", m["inside"])]


def rear_fans(m, arts):
    """Two 40 mm fans in their sheet bracket, with plugs."""
    x0, x1, y0, y1 = lay.REAR_FANS
    g = m["galv"]
    out = [kit.block("fanplate", x0, x1, y1 - 0.9, y1, 34.0, 41.2, g), kit.block("fanplate", x0, x1, y0, y1 - 0.9, 40.3, 41.2, g)]
    for x in (x0, (x0 + x1) / 2 - 0.5, x1 - 1):
        out.append(kit.block("fanplate", x, x + 1, y0, y1 - 0.9, 8.6, 40.3, g))
    k = Kit(arts)
    for i in range(3):
        x = x0 + 16 + 28 * i
        for j in range(3):
            bx(k, x + 5 * j - 7, x + 5 * j - 3, y1 - 6, y1 + 0.5, 41.2, 41.7, "nickel")
    kits = []
    for i, (px, py, w, h) in enumerate(lay.FAN_PLUGS):
        x = x0 + 22.4 + 43.4 * i
        q = Kit(arts, (x, y1 - 1.2, 20.6), TO_FRONT)
        q.at().fan(39.4, 20, 18.4, 9.6, 7, 0, 0.2, "fan")
        kits.append(q.make("bits_fan", m["inside"]))
        u, v, a, b = lay.field(px, py, w, h)
        z = lay.ZB + 6.4
        bx(k, u - a / 2 + 0.5, u + a / 2 - 0.5, v - b / 2 + 0.5, v + b / 2 - 0.5, z, z + 6.4, "white")
        k.at()
        for j, c in enumerate(("wred", "wblue", "ink")):
            s = -1 if i == 0 else 1
            k.lead([(x + s * 17.0, y0 + 5, 36 - j), (x + s * 19.0, y0 - 2.5, 34 - j * 1.4), ((u + x + s * 19) / 2, (v + y0) / 2 - 2, 31 - j), (u + (j - 1) * 1.8, v, z + 12), (u + (j - 1) * 1.8, v, z + 6.2)], 0.75, c, 4, 4)
    return [*out, *kits, k.make("bits_rear", m["inside"])]


def wall(k, side, col, z0, z1, t=1.6):
    """One wall of the duct through lay.WALLS, `t` thick outwards."""
    s = -1 if side == 0 else 1
    q = [(w[side], w[2]) for w in lay.WALLS]
    for (xa, ya), (xb, yb) in zip(q, q[1:], strict=False):
        n = k.at()._add([(x + s * d, y, z) for z in (z0, z1) for x, y in ((xa, ya), (xb, yb)) for d in (0, t)])
        f = [(0, 2, 6, 4), (1, 5, 7, 3), (4, 6, 7, 5), (0, 1, 3, 2)]
        for g in f:
            k.poly([n + i for i in (g if s < 0 else g[::-1])], col)
    for (x, y), turn in ((q[0], 1), (q[-1], -1)):
        n = k._add([(x, y, z0), (x + s * t, y, z0), (x + s * t, y, z1), (x, y, z1)])
        k.poly([n + i for i in ((0, 1, 2, 3) if s * turn > 0 else (3, 2, 1, 0))], col)


def duct(m, arts):
    """Violet plastic duct that leads the air of fan 3 to the processor, with the sliding card rail on its left wall."""
    k = Kit(arts)
    z0 = lay.ZB + 8.2
    wall(k, 1, "purple", z0, 39.6)
    wall(k, 0, "purple", z0, 39.6)
    # floor of the duct
    for (a, b, y), (c, d, y2) in zip(lay.WALLS[:-2], lay.WALLS[1:-1], strict=True):
        for z, flip in ((z0 + 0.9, 0), (z0, 1)):
            n = k.at()._add([(a - 1.4, y, z), (b + 1.4, y, z), (d + 1.4, y2, z), (c - 1.4, y2, z)])
            idx = [n, n + 1, n + 2, n + 3]
            k.poly(idx[::-1] if flip else idx, "purpled")
    a, b, y = lay.WALLS[0]
    bx(k, a - 1.4, b + 1.4, y - 0.8, y, z0, z0 + 0.9, "purpled")
    # seat of the fan: a frame with a round opening
    fx0, fx1, fy0, fy1 = lay.FAN3
    seat = kit.sheet("fanseat", kit.rect(fx0, fx1, z0 + 0.9, 39.4), [kit.disc((fx0 + fx1) / 2, 27.6, 11.4, 28)], fy0 - 1.4, fy0 - 3.0, m["violet"], back=True)
    for x, y in ((-42, 120), (-50, 196)):  # its two screws
        k.at(x, y, z0 + 0.9).screw(3.2, 0, 2.2)
    x0, x1 = lay.RAIL
    y0, y1 = ty(560), ty(287)
    bx(k, x0 - 1.0, x1, y0, y1, 18.0, 20.6, "purple")
    bx(k, x1 - 1.8, x1 - 0.2, y0, y1, 20.6, 31.0, "purple")
    for i in range(22):
        k.at(x0 + 3.4, y0 + 8 + 6.3 * i, 20.6).tube([(1.1, 0), (1.1, 0.7)], "purpled", "z", 8)
    bx(k, x0 - 4.6, x0 + 1.4, ty(415), ty(367), 20.7, 22.4, "purpled")
    return [seat, k.make("bits_duct", m["inside"])]


def fan3(m, arts):
    x0, x1, y0, y1 = lay.FAN3
    z0 = lay.ZB + 9.4
    q = Kit(arts, ((x0 + x1) / 2, y1, z0 + 12.4), TO_FRONT)
    q.at().fan(24.6, y1 - y0, 11.4, 5.6, 7, 0, 0.2, "fan")
    k = Kit(arts)
    bx(k, x0 + 0.6, (x0 + x1) / 2 - 12.4, y0, y1, z0, z0 + 24.6, "fan")
    bx(k, (x0 + x1) / 2 + 12.4, x1 - 0.6, y0, y1, z0, z0 + 24.6, "fan")
    x, y = lay.FAN3_PLUG
    k.at()
    for j, c in enumerate(("wred", "wblue", "ink")):
        k.lead([(x1 - 6, y1 + 0.2, 24 - 2 * j), (x1 - 4 - j, y1 + 26, 20), (x + 6 - j, y - 26, 18 + j), (x + 1.8 * (j - 1), y - 6, 23), (x + 1.8 * (j - 1), y, 21.6)], 0.75, c, 4, 5)
    bx(k, x - 4.6, x + 4.6, y - 2.6, y + 2.6, lay.ZB + 9.2, 21.6, "white")
    return [q.make("bits_fan3", m["inside"]), k.make("bits_lead3", m["inside"])]


def optical(m, arts):
    """Body of the slim drive behind its front: steel box with a cut corner, connector at the rear."""
    x0, x1, y0, y1, z0, z1 = lay.DRIVE
    plan = [(x0, y0), (x1, y0), (x1, y1), (x0 + 28, y1), (x0 + 28, y1 - 14), (x0, y1 - 38)]
    # the cut corner is at the rear on the side of the case wall
    body = geo.prism("cdbody", plan, "z", z0, z1, m["steel"])
    k = Kit(arts)
    bx(k, x1 - 46, x1 - 8, y1, y1 + 3.0, z0 + 3, z0 + 9, "slot")
    k.at((x0 + x1) / 2, (y0 + y1) / 2, z1).tube([(17, 0.05), (16, 0.35), (0.6, 0.4)], "tin", "z", 28)
    return [body, k.make("bits_cd", m["inside"])]


def disk(m, arts):
    """36 GB Seagate drive on Sun's bracket: cover, board side, 80-way plug, the latch with its sprung lever."""
    x0, x1, y0, y1, z0, z1 = lay.DISK
    out = [geo.prism("diskbody", geo.rrect(x1 - x0, y1 - y0, 4, 3, (x0 + x1) / 2, (y0 + y1) / 2), "z", z0 + 8.0, z1 - 1.6, m["steel"], 0.4)]
    k = Kit(arts)
    bx(k, x0 + 1.4, x1 - 1.4, y0 + 1, y1 - 1, z0 + 2.0, z0 + 8.0, "plastic")
    bx(k, x0 + 6, x1 - 6, y0 + 6, y1 - 8, z0 + 0.6, z0 + 2.0, "leaf")
    pts = geo.rrect(x1 - x0 - 8, y1 - y0 - 9, 26, 6, (x0 + x1) / 2, (y0 + y1) / 2)
    n = k.at()._add([(x, y, z1 - z) for z in (1.6, 0.0) for x, y in pts])
    q = len(pts)
    for i in range(q):
        k.poly([n + i, n + (i + 1) % q, n + q + (i + 1) % q, n + q + i], "hdd")
    k.poly([n + q + i for i in range(q)], "hdd")
    top(k, "disk", (x0 + x1) / 2 + 2, y0 + 58, z1 + 0.07, 62, 101)
    for x, y in ((x0 + 5, y1 - 5), (x1 - 5, y1 - 5), (x0 + 4, y0 + 5), (x1 - 4, y0 + 5), (x0 + 3.6, 98), (x1 - 3.6, 98)):
        k.at(x, y, z1 - 1.6).screw(2.4, 0, 0.8)
    bx(k, 5, 60, y1 - 1, y1 + 0.9, z0 + 1.0, z0 + 7.6, "slot")
    # front: latch housing, lever, white label without its text
    bx(k, x0 - 2, x1 + 2, y0 - 9, y0 - 0.6, z0 - 0.6, z0 + 22, "purple")
    bx(k, x0 + 4, x1 - 28, y0 - 10.4, y0 - 9, z0 + 1.0, z0 + 20, "nickel")
    bx(k, x0 + 14, x1 - 34, y0 - 10.8, y0 - 10.4, z0 + 7, z0 + 16, "white")
    k.at(x1 - 13, y0 - 9.0, z0 + 11, rx=90).tube([(8.0, 0), (8.0, 0.9), (6.8, 1.2), (6.0, 0.3)], "purpled", "z", 20)
    return [*out, k.make("bits_disk", m["inside"])]


def grille(m, arts, i):
    x0, x1 = ((-19.6, 87.2), (94.8, 202.6))[i]
    k = Kit(arts)
    y = F - 2.8
    bx(k, x0, x1, y, y + 1.0, 5.4, 38.4, "nickel")
    pic(k, "grille", ((x0 + x1) / 2, y - 0.05, 21.9), (1, 0, 0), (0, 0, 1), x1 - x0, 33.0)
    for j in range(8):  # spring fingers above and below
        x = x0 + 8 + (x1 - x0 - 16) * j / 7
        bx(k, x - 2.4, x + 2.4, y + 1.0, y + 2.8, 37.6, 38.4, "nickel")
        bx(k, x - 2.4, x + 2.4, y + 1.0, y + 2.8, 5.4, 6.2, "nickel")
    return [k.make("bits_grille", m["inside"])]


def scc(m, arts):
    """The configuration card, its front edge in the holder of the front, and the tie-wrap that keeps it there."""
    x0, x1, y0, y1, z = lay.SCC
    k = Kit(arts, (0, 0, z))
    bx(k, x0, x1, y0, y1, -0.4, 0.4, "card")
    top(k, "scc", (x0 + x1) / 2, (y0 + y1) / 2, 0.45, x1 - x0, y1 - y0)
    return [k.make("bits_scc", m["inside"])]


def reader(m, arts):
    """Board of the card reader with its black socket and the two lamps."""
    x0, x1, y0, y1, z = lay.READER
    k = Kit(arts, (0, 0, z))
    gateway_boards.sheet(k, "reader", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], (x0, y0, x1, y1), "leaf")
    a, b, c, d = tx(103), tx(213), ty(750), ty(680)
    e = lay.SCC[4] - z
    bx(k, a, b, c, d, e + 0.9, e + 5.2, "plastic")
    for u, v, y2, y3 in ((a, lay.SCC[0] - 0.6, c, d), (lay.SCC[1] + 0.6, b, c, d), (lay.SCC[0] - 0.6, lay.SCC[1] + 0.6, lay.SCC[3] + 0.5, d)):
        bx(k, u, v, y2, y3, 0.1, e + 0.9, "plastic")
    for i in range(8):
        for j in range(2):
            bx(k, a + 12 + 3.2 * i, a + 13.4 + 3.2 * i, c + 12 + 11 * j, c + 20 + 11 * j, e + 5.2, e + 5.25, "ink")
    for u, v in ((85, 694), (214, 657), (85, 771), (214, 776)):
        k.at(tx(u), ty(v), 0).screw(3.2, 0, 2.0)
    x = tx(91)
    for i in range(5):
        for j in (0, 3.0):
            k.at().wire([(x + (i - 2) * 2.54, y1 - 8, 0.2), (x + (i - 2) * 2.54, y1 - 8, 3.0 + j), (x + (i - 2) * 2.54, y1 + 3.0, 3.0 + j)], 0.4, "gilt", 4)
    for px, col in ((-203.4, "leaf"), (-193.2, "amber")):
        k.at(px, y0 + 3, 0).box(4.0, 5.0, 5.0, col, z=0.1)
    return [k.make("bits_reader", m["inside"])]


def reader_cable(m, arts):
    """Narrow ribbon from the card reader to the system board."""
    k = Kit(arts)
    x, y, w, _ = lay.field(*lay.CARD_PLUG)
    a, y1, z = tx(91), lay.READER[3], lay.READER[4] + 4.6
    bx(k, a - 8.4, a + 8.4, y1 - 3.5, y1 + 6, z - 4.0, z + 4.0, "plastic")
    bx(k, x - 9, x + 9, y - 2.2, y + 2.2, lay.ZB + 1.8, lay.ZB + 11, "plastic")
    k.at()
    k.ribbon([(a, y1 + 5.6, z), (a + 1, y1 + 14, z + 4), (x + 2, y1 + 32, 36), (x + 1, y - 12, 34), (x, y - 1, 26), (x, y, lay.ZB + 10.8)], 12.7, (1, 0, 0), 5)
    return [k.make("bits_ribbon", m["inside"])]


def paddle(m, arts):
    """Paddleboard between the slim drive and the wide ribbon cable, with that cable."""
    x0, x1, y, z0, z1 = lay.PADDLE
    k = Kit(arts)
    bx(k, x0, x1, y, y + 1.6, z0, z1, "leaf")
    xd = lay.DRIVE[1] - 27
    bx(k, xd - 20, min(xd + 20, x1), y - 3.6, y, 7.6, 14.2, "slot")
    x, yp, w, _ = lay.field(*lay.CD_PLUG)
    c = -146.0
    bx(k, c - 29, c + 29, y + 1.6, y + 8.0, 25.5, 34.5, "plastic")
    bx(k, c - 28, c + 28, y + 8.0, y + 15.0, 26.2, 33.8, "plastic")
    for i in range(22):
        bx(k, c - 27 + 2.54 * i, c - 26.4 + 2.54 * i, y - 1.2, y, 27.4, 32.4, "tin")
    z = lay.ZB
    bx(k, x - 28, x + 28, yp - 2.2, yp + 2.2, z + 1.8, z + 9.4, "plastic")
    k.at()
    k.ribbon([(c, y + 14.6, 30), (c, y + 20, 31.5), ((c + x) / 2, yp - 14, 30), (x, yp - 3, 23), (x, yp, z + 9.2)], 54.0, (1, 0, 0), 5)
    # violet clamp that holds it to the floor
    a = x0 + 2
    bx(k, a, a + 22, y + 2.4, y + 5.0, 1.7, 22, "purple")
    bx(k, a + 3, a + 19, y + 5.0, y + 17.0, 1.7, 4.2, "purple")
    k.at(a + 11, y + 11.5, 4.2).screw(3.2, 0, 2.0)
    return [k.make("bits_paddle", m["inside"])]


def support(m, arts):
    """Violet block that keeps the edge of the board down in front of the power supply."""
    x0, x1, y0, y1 = lay.SUPPORT
    k = Kit(arts)
    bx(k, x0, x1, y0 + 0.4, y1, 1.8, 9.0, "purple")
    bx(k, x0 + 3, x1 - 3, y0 - 5.0, y0 + 3, 7.4, 9.0, "purple")
    k.at((x0 + x1) / 2, (y0 + y1) / 2 + 0.6, 9.0).tube([(5.4, 0), (5.0, 4.6), (3.4, 4.6)], "purpled", "z", 16)
    k.at((x0 + x1) / 2, (y0 + y1) / 2 + 0.6, 13.4).screw(3.2, 0, 1.8)
    return [k.make("bits_support", m["inside"])]


def lid_inside(m, arts):
    """Under the lid: plain grey sheet with Sun's service label, read with the rear edge up."""
    k = Kit(arts)
    z = H - 1.06
    k.at()
    e = W - 1.1
    n = k._add([(-e, F + 0.3, z), (e, F + 0.3, z), (e, R - 0.2, z), (-e, R - 0.2, z)])
    k.poly([n + 3, n + 2, n + 1, n], "sheet")
    pic(k, "service", (-14.0 + 20.0, 236.0, z - 0.08), (-1, 0, 0), (0, 1, 0), 366, 322)
    return [k.make("bits_lid", m["inside"])]


__all__ = ["TO_REAR"]
