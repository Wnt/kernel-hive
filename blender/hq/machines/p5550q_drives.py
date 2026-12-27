"""Units that pull out of the p5 550Q: fans, power supplies, disks, tape and DVD drives, the fillers and the operator panel. Sources and
estimates: p5550q.sources.md, "Inside"."""

import math

from machines import es40_units as eu
from machines import ibm5160_boards as ibm
from machines import p5550q_front as front
from machines import p5550q_layout as lay
from machines.p5550q_boards import frame, small, world
from machines.p5550q_boards import slab as put
from machines.p5550q_kit import COVER, MEDIA, X


def print_x(k, x, y0, y1, z0, z1, rect, s):
    """Print on a wall that looks to the left (s -1) or the right."""
    a, b = (y1, y0) if s < 0 else (y0, y1)
    k.at().quad([(x, a, z0), (x, b, z0), (x, b, z1), (x, a, z1)], rect)


def print_y(k, y, x0, x1, z0, z1, rect, s):
    """Print on a wall that looks to the front (s -1) or the rear."""
    a, b = (x0, x1) if s < 0 else (x1, x0)
    k.at().quad([(a, y, z0), (b, y, z0), (b, y, z1), (a, y, z1)], rect)


def band(k, outer, inner, z, t, col):
    """Flat ring between two outlines of as many points, t thick downwards from its face at z."""
    n = len(outer)
    of, nf = k._add([(x, y, z) for x, y in outer]), k._add([(x, y, z) for x, y in inner])
    ob, nb = k._add([(x, y, z - t) for x, y in outer]), k._add([(x, y, z - t) for x, y in inner])
    for i in range(n):
        j = (i + 1) % n
        k.poly([of + i, of + j, nf + j, nf + i], col)
        k.poly([ob + i, ob + j, of + j, of + i], col)
        k.poly([nf + i, nf + j, nb + j, nb + i], col)


def ring(r, n):
    return [(r * math.cos(2 * math.pi * (i + 0.5) / n), r * math.sin(2 * math.pi * (i + 0.5) / n)) for i in range(n)]


def boxed(w, h, n):
    """The outline of a w x h rectangle with a point on each ray of `ring`."""
    out = []
    for i in range(n):
        c, s = math.cos(2 * math.pi * (i + 0.5) / n), math.sin(2 * math.pi * (i + 0.5) / n)
        q = min(w / 2 / max(abs(c), 1e-6), h / 2 / max(abs(s), 1e-6))
        out.append((q * c, q * s))
    for u in (-w / 2, w / 2):
        for v in (-h / 2, h / 2):  # the ray nearest to each corner takes it
            i = min(range(n), key=lambda i: math.hypot(out[i][0] - u, out[i][1] - v))
            out[i] = (u, v)
    return out


def spokes(k, r0, r1, z, w, t, col, n, turn=0.0):
    for i in range(n):
        a = turn + 2 * math.pi * i / n
        c, s = math.cos(a), math.sin(a)
        k.poly_bar((r0 * c, r0 * s, z), (r1 * c, r1 * s, z), w, t, col)


def fan_guard(k, a, back):
    """Face of a fan's carrier: a plate with a round opening, moulded rings and eight spokes over it."""
    r = a * 0.93
    band(k, boxed(2 * a, 2 * a, 40), ring(r, 40), 0, 3.0, "fanblack")
    hub = 23.0 if back else 9.0
    band(k, ring(hub, 40), ring(1.0, 40), -0.6, 1.8, "fanblack")
    q = hub + 5.6
    while q < r - 3:
        band(k, ring(q + 0.8, 32), ring(q - 0.8, 32), -0.6, 1.6, "fanblack")
        q += 5.7
    spokes(k, hub - 0.5, r + 1.5, -2.2, 1.9, 1.7, "fanblack", 8, 0.2)


def fan(m, arts, name):
    """Fan in its black carrier; the terracotta latches at the left say that it may be changed while the machine runs (39J2389)."""
    y, z = lay.FANS[name]
    k, a = world(arts), lay.FAN / 2
    eu.fan(k, 0, y, z, lay.FAN - 6, 26)
    for q, rx in ((-1, 90), (1, -90)):
        k.at(0, y + q * 18, z, rx=rx)
        fan_guard(k, a, q > 0)
        for u in (-1, 1):
            for v in (-1, 1):
                k.at(u * (a - 7), y + q * 18, z + v * (a - 7), rx=rx).tube([(2.6, 0), (2.6, 0.3), (1.2, 0.1)], "p_dark", "z", 10)  # fmt: skip
    for q in (-1, 1):
        put(k, -a, a, y - 16, y + 16, z + q * (a - 0.7) - 0.7, z + q * (a - 0.7) + 0.7, "fanblack")
        put(k, -a + 24, a - 24, y - 13, y + 13, z + q * (a + 0.05) - 0.1, z + q * (a + 0.05) + 0.1, "p_dark")
    put(k, a - 1.4, a, y - 16, y + 16, z - a, z + a, "fanblack")
    for q in (-1, 1):
        put(k, a, a + 0.4, y - 8, y + 6, z + q * 38 - 7, z + q * 38 + 7, "void")
    put(k, -a, -a + 1.4, y - 16, y + 16, z - a, z + a, "fanblack")
    put(k, -a - 3.0, -a, y - 16.6, y + 16.6, z - 16, z + 16, "fanblack", 0.4)
    for q in (-1, 1):  # each latch is a frame around a dark hollow, with a finger grip towards the middle
        o, i = z + q * (a - 2), z + q * 21
        lo, hi = sorted((o, i))
        put(k, -a - 2.2, -a, y - 11, y + 11, lo, hi, "void")
        for s in (-1, 1):
            put(k, -a - 5.0, -a, *sorted((y + s * 16, y + s * 10.4)), lo, hi, "terra", 0.4)
        put(k, -a - 5.0, -a, y - 16, y + 16, *sorted((o, z + q * (a - 13))), "terra", 0.4)
        put(k, -a - 9.0, -a, y - 15, y + 15, *sorted((i, i + q * 5)), "terra", 0.8)
    for dy, c in ((-5, "greenlamp"), (4, "amberlamp")):
        k.at(-a - 2.2, y + dy, z + a - 17, ry=-90).tube([(2.4, 0), (2.4, 1.6), (1.4, 3.0)], c, "z", 10)
    put(k, a, a + 8.0, y - 8, y + 8, z - 40, z - 22, "black", 0.3)  # its plug towards the system board
    for i in range(4):
        for s in (-1, 1):
            put(k, a + 8.0, a + 12.0, y + s * 3.4 - 2.4, y + s * 3.4 + 2.4, z - 38.6 + 4.2 * i, z - 35.2 + 4.2 * i, "socket", 0.4)  # fmt: skip
    return [k.make(f"bits_fan_{name}", m["inside"])]


def supply_front(k, x0, x1, y, z0, z1):
    """End with the two fans: round openings cut into the zinc, with rings and struts left standing."""
    w, h = (x1 - x0) / 2, z1 - z0
    r = min(w, h) / 2 - 3.4
    for i in range(2):
        cx, cz = x0 + w * (i + 0.5), (z0 + z1) / 2
        eu.fan(k, cx, y + 13, cz, r * 2 + 3, 20, blades=7)
        k.at(cx, y, cz, rx=90)
        band(k, boxed(w, h, 36), ring(r, 36), 0, 1.0, "steel")
        for q, t in ((r * 0.80, 1.5), (r * 0.54, 1.5)):
            band(k, ring(q + t, 28), ring(q - t, 28), 0, 1.0, "steel")
        band(k, ring(r * 0.27, 20), ring(0.8, 20), 0, 1.0, "steel")
        for j in range(4):
            t = math.pi / 4 + j * math.pi / 2
            k.poly_bar((r * 0.25 * math.cos(t), r * 0.25 * math.sin(t), -1.0), ((r + 1) * math.cos(t), (r + 1) * math.sin(t), -1.0), 3.2, 1.04, "steel")  # fmt: skip
        for u in (-1, 1):
            for v in (-1, 1):
                k.at(cx + u * (w / 2 - 4.6), y, cz + v * (h / 2 - 4.6), rx=90).tube([(2.1, 0), (2.1, 0.5), (0.9, 0.3)], "aludark", "z", 10)  # fmt: skip


def supply(m, arts, i):
    """Zinc body of supply i behind the face that the closed model shows (photographs of FC 7889)."""
    from machines.p5550q_rear import SUPPLY

    x0, x1, z0, z1 = SUPPLY[i]
    y0, y1 = lay.SUPPLY_Y
    k = world(arts)
    put(k, x0, x0 + 1.2, y0, y1, z0, z1, "steel")
    put(k, x1 - 1.2, x1, y0, y1, z0, z1, "steel")
    put(k, x0, x1, y0, y1, z0, z0 + 1.2, "steel")
    put(k, x0, x1, y0, y1, z1 - 1.2, z1, "steel")
    put(k, x0 + 1.2, x1 - 1.2, y0 + 38, y0 + 40, z0 + 1.2, z1 - 1.2, "void")
    supply_front(k, x0, x1, y0, z0, z1)
    put(k, x0 - 0.4, x0 + 16, y0 + 1, y1, z1, z1 + 0.5, "steel")  # folded seams of its lid
    put(k, x1 - 9, x1 + 0.4, y0 + 1, y1, z1, z1 + 0.5, "steel")
    mid = (z0 + z1) / 2
    ya = (y0 + y1) / 2 + 6
    print_x(k, x0 - 0.06, ya - 76, ya + 76, mid - 23, mid + 17, "psulabel", -1)
    for a, s in ((y0 + 2, 1), (y1 - 4, -1)):
        put(
            k, x0 - 3.4, x0, *sorted((a + s * 14, a + s * 46)), mid - 23, mid + 15, "terra", 0.6
        )  # brown-red clip on its four rollers
        for q in (18, 42):
            for v in (mid - 20.4, mid + 12.4):
                k.at(x0 - 3.2, a + s * q, v, ry=-90).tube([(3.4, 0), (3.4, 2.4), (1.6, 2.6), (1.6, 3.4)], "socket", "z", 12)  # fmt: skip
        put(k, x0 - 9.0, x0 - 3.4, *sorted((a, a + s * 74)), mid - 17, mid + 9, "terra", 0.8)
        put(k, x0 - 10.6, x0 - 9.0, *sorted((a + s * 2, a + s * 7)), mid - 16, mid + 8, "terra", 0.4)
        put(k, x0 - 9.2, x0 - 8.9, *sorted((a + s * 22, a + s * 48)), mid - 11, mid + 3, "p_dark")
        put(k, x0 - 9.8, x0 - 9.0, *sorted((a + s * 26, a + s * 44)), mid - 6, mid - 1, "socket", 0.2)
    put(k, x0 - 0.3, x0, y0 + 20, y0 + 46, z1 - 13, z1 - 3, "label")
    for j, c in enumerate(("greenlamp", "greenlamp", "amberlamp")):
        k.at(x0 - 0.3, y0 + 26 + 7 * j, z1 - 10, ry=-90).tube([(1.7, 0), (1.7, 0.5), (0.8, 1.0)], c, "z", 10)
    y = lay.BOARD_Y - (592 + 57) * lay.K
    h = lay.boards()["p5sys"].mm(0, lay.SUPPLY_PLUGS[i])[1] + lay.BOARD_Z
    put(k, x1, lay.BOARD_X - 28.0, y - 50, y + 50, h - 10, h + 10, "black", 0.3)
    put(k, x1, lay.BOARD_X - 33.0, y - 26, y + 26, h - 17, h - 10, "black", 0.3)
    for q in range(10):
        put(k, lay.BOARD_X - 28.0, lay.BOARD_X - 27.4, y - 35 + 7 * q + (5 if q > 4 else 0), y - 34 + 7 * q + (5 if q > 4 else 0), h - 4, h + 5, "gold")  # fmt: skip
    for q in range(3):
        for yy in (y0 + 34, y0 + 128, y0 + 222, y1 - 26):
            k.at(x0 + 18 + 30 * q, yy, z1 + 0.02).tube([(2.6, 0), (2.6, 0.3), (1.2, 0.1)], "aludark", "z", 10)
    for yy in (y0 + 92, y0 + 250):
        k.at(x0, yy, z0 + 5, ry=-90).tube([(2.6, 0), (2.6, 0.5), (1.2, 0.3)], "tin", "z", 10)
    return [k.make(f"bits_psu{i}", m["inside"])]


def disk(m, arts, i):
    """The Ultra320 disk in its carrier, after the photos of a pSeries disk (03N5260)."""
    z, y0, y1 = front.disk_z(i), MEDIA + 8.0, -180.0
    k = world(arts)
    put(k, -53.4, 45.4, y0 + 8, y1 - 6, z - 11.0, z + 9.6, "drivemetal", 0.5)
    put(k, -50.4, 42.4, y0 + 11, y1 - 9, z + 9.6, z + 11.6, "disklid", 0.6)  # raised lid with its screws
    k.at(-4.0, (y0 + y1) / 2 + 1, z + 11.66).label("disktop", 91, 141)
    for x in (-49, -4, 41):
        for y in (y0 + 13, (y0 + y1) / 2, y1 - 11):
            if x != -4 or y != (y0 + y1) / 2:
                k.at(x + (3 if x < -9 else -3 if x > 9 else 0), y, z + 11.6).tube([(3.0, 0), (2.8, 0.7), (1.4, 0.8), (1.2, 0.3)], "tin", "z", 10)  # fmt: skip
    for x, s in ((-59.6, 1), (52.2, -1)):  # sides of the tray: a plate, folded in below, with slots along it
        put(k, *sorted((x, x + s * 1.4)), y0, y1 - 4, z - 14.0, z + 10, "zinc")
        put(k, *sorted((x, x + s * 9)), y0, y1 - 4, z - 14.0, z - 13.0, "zinc")
        put(k, *sorted((x, x + s * 9)), y1 - 14, y1 - 3, z - 13.0, z - 6.0, "zinc")
        for j in range(4):
            yy = y0 + 22 + 30 * j
            print_x(k, x - s * 0.05, yy, yy + 14, z - 6, z - 1, k.rects["dark1"][0], -s)
        k.at(x, y0 + 60, z + 4, ry=-90 * s).screw(2.2, 0, 0.5)
    k.at(-4.0, (y0 + y1) / 2 + 4, z - 13.4).box(90, 118, 1.4, "pcbg", floor=True)
    u0, v0, u1, v1 = k.rects["perf"][0]
    yb = y0 + 8
    k.at().quad([(-50, yb + 100, z - 14.05), (42, yb + 100, z - 14.05), (42, yb, z - 14.05), (-50, yb, z - 14.05)], (u0, v0, u1, v1))  # fmt: skip
    put(k, -58.0, 50.4, y0 - 4, y0 + 2, z - 13.0, z + 11.0, "p_black")
    for j in range(10):  # springs of the shield along the front
        if j not in (1, 5):
            put(k, -52 + 10.2 * j, -45 + 10.2 * j, y0 - 4.4, y0 + 4, z + 10.8, z + 12.2, "tin", 0.5)
    put(k, -50, 42, y1 - 6, y1 + 3.0, z - 9.0, z - 7.4, "edgeyellow")  # board with the contacts of its plug
    for j in range(26):
        put(k, -46 + 3.3 * j, -44.4 + 3.3 * j, y1 - 5, y1 + 2.4, z - 7.4, z - 7.2, "contact")
    put(k, -36, 28, y1 - 6, y1 + 0.0, z - 7.4, z - 3, "black")
    return [k.make(f"bits_disk{i}", m["inside"])]


def filler_back(m, arts):
    """Ribs of the black filler behind its face."""
    k = world(arts)
    y0, y1 = MEDIA + 12, MEDIA + 60
    for z0, z1 in ((20, 22), (132, 134)):
        put(k, -58, 50, y0, y1, z0, z1, "p_black")
    for x in (-58, -31, -4, 23, 48.6):
        put(k, x, x + 1.4, y0, y1 - 18, 22, 132, "p_black")
    for z in (48, 76, 104):
        put(k, -56.6, 48.6, y0, y1 - 26, z, z + 1.4, "p_black")
    return [k.make("bits_filler", m["inside"])]


def drive(k, x0, x1, z0, z1, y0, y1):
    """Metal body of a drive standing on its edge, its lid to the left: folded lid, screws, dimples along the edges."""
    put(k, x0 + 0.8, x1, y0, y1, z0, z1, "drivemetal", 0.3)
    put(k, x0, x0 + 0.8, y0 + 2, y1 - 2, z0 + 1, z1 - 1, "disklid", 0.4)
    put(k, x0, x1 - 4, y0 + 2, y1 - 2, z1, z1 + 0.5, "disklid")
    for y in (y0 + 12, (y0 + y1) / 2, y1 - 12):
        for z in (z0 + 8, z1 - 8):
            k.at(x0, y, z, ry=-90).tube([(2.6, 0), (2.4, 0.5), (1.1, 0.6), (1.0, 0.2)], "tin", "z", 10)
    for y in (y0 + 30, y1 - 40):
        k.at((x0 + x1) / 2, y, z1 + 0.5).tube([(2.0, 0), (2.0, 0.05)], "void", "z", 10)


def tape(m, arts):
    x0, x1, z0, z1, y0, y1 = X(54.0), X(95.0), 292.0, 441.0, COVER + 21.0, -152.0
    k = world(arts)
    drive(k, x0, x1, z0, z1, y0, y1)
    print_x(k, x0 - 0.06, y0 + 40, y0 + 120, z0 + 22, z1 - 24, "tapelabel", -1)
    put(k, x0 - 0.5, x0, y0 + 16, y0 + 30, z0 + 30, z1 - 30, "disklid", 0.2)  # stamped hollow of the lid
    # rear: the wide SCSI plug, the pins of the address and the power plug
    y = y1
    put(k, x0 + 10, x0 + 21, y, y + 2.6, z0 + 14, z0 + 82, "black")
    put(k, x0 + 12.4, x0 + 18.6, y + 2.6, y + 2.7, z0 + 18, z0 + 78, "void")
    for i in range(22):
        put(k, x0 + 13.4, x0 + 14.2, y + 2.0, y + 3.4, z0 + 19.4 + 2.66 * i, z0 + 20.2 + 2.66 * i, "gold")
        put(k, x0 + 16.8, x0 + 17.6, y + 2.0, y + 3.4, z0 + 19.4 + 2.66 * i, z0 + 20.2 + 2.66 * i, "gold")
    put(k, x0 + 11, x0 + 22, y, y + 2.6, z1 - 32, z1 - 10, "white")
    for i in range(4):
        k.at(x0 + 16.5, y + 2.6, z1 - 28.6 + 5.08 * i, rx=-90).tube([(1.5, 0), (1.5, 0.6)], "tin", "z", 8)
    put(k, x0 + 12, x0 + 18, y, y + 2.0, z1 - 52, z1 - 38, "black")
    for i in range(5):
        for q in (0, 2.54):
            put(k, x0 + 13.6 + q, x0 + 14.2 + q, y + 2.0, y + 6.0, z1 - 50 + 2.54 * i, z1 - 49.4 + 2.54 * i, "gold")
    for z in (z0 + 92, z0 + 97):
        put(k, x0 + 27, x0 + 34, y, y + 0.1, z, z + 2, "void")
    return [k.make("bits_tape", m["inside"])]


def dvd(m, arts):
    x0, x1, z0, z1, y0, y1 = X(104.8), X(117.5), 298.0, 427.0, COVER + 6.4, -206.0
    k = world(arts)
    drive(k, x0, x1, z0, z1, y0, y1)
    print_x(k, x0 - 0.06, y0 + 38, y0 + 106, z0 + 34, z1 - 34, "dvdlabel", -1)
    for z in (z0 + 20, z1 - 21):  # long dimples of the thin lid
        put(k, x0 - 0.4, x0, y0 + 26, y1 - 26, z, z + 1.6, "disklid", 0.2)
    put(k, x0 + 3, x1 - 2.4, y1, y1 + 3.0, z0 + 10, z0 + 62, "black")
    for i in range(25):
        put(k, x0 + 5, x1 - 5, y1 + 3.0, y1 + 3.4, z0 + 13 + 1.9 * i, z0 + 13.8 + 1.9 * i, "gold")
    return [k.make("bits_dvd", m["inside"])]


def slim(m, arts):
    k = world(arts)
    x0, x1, y0, y1 = X(123), X(137), COVER + 10, COVER + 40
    for x in (x0, x1 - 1.2):
        put(k, x, x + 1.2, y0, y1, 300, 404, "p_bay")
    for z in (300, 334, 368, 402.6):
        put(k, x0 + 1.2, x1 - 1.2, y0, y1 - 8, z, z + 1.4, "p_bay")
    return [k.make("bits_slim", m["inside"])]


def panel_back(m, arts):
    """The panel's open zinc tray with its board standing behind the face (97P4935), its box header and the plug of its cable."""
    x0, x1, z0, z1 = front.PANEL
    y = COVER + 16.0
    k = world(arts)
    b = lay.boards()["p5pan"]
    put(k, x0 + 1, x1 - 1, y, y + 3, z0 + 2, z1 - 2, "p_black")
    f = frame(
        arts, ((x0 + x1) / 2 + b.w / 2 * 0.72, y + 7, (z0 + z1) / 2 - b.h / 2), ((-1, 0, 0), (0, 0, 1), (0, 1, 0))
    )
    f.frame = f.frame @ ibm.Matrix.Diagonal((0.72, 1, 1, 1))  # as wide as IBM's face lets it be
    ibm.sheet(f, b)
    small(f, b)
    for q in (-1, 1):
        f.at(71, 20 + q * 4.4).box(46, 1.4, 8.6, "socket")
        f.at(71 + q * 22.6, 20).box(1.4, 8, 8.6, "socket")
    for i in range(12):
        for q in (-1.3, 1.3):
            f.at(71 - 17.6 + 3.2 * i, 20 + q).box(0.9, 0.7, 6.4, "gold")
    for a, h, _r in b.holes:
        f.at(a, h).screw(3.0, 0.05, 1.5)
    d = y + 44
    put(k, x0 + 1, x1 - 1, y, d, z0 + 1.0, z0 + 2.0, "zinc")
    put(k, x0 + 1, x1 - 1, y, d - 24, z1 - 2.0, z1 - 1.0, "zinc")
    for x in (x0 + 1, x1 - 2):
        put(k, x, x + 1, y, d, z0 + 2.0, z1 - 2.0, "zinc")
    put(k, x1 - 1, x1 + 1.0, y + 10, y + 24, z0 + 12, z0 + 30, "ibmblue", 0.4)
    k.at().quad([(x0 + 10, d - 4, z0 + 2.05), (x0 + 10, d - 22, z0 + 2.05), (x0 + 46, d - 22, z0 + 2.05), (x0 + 46, d - 4, z0 + 2.05)][::-1], "white1")  # fmt: skip
    return [k.make("bits_panel", m["inside"]), f.make("bits_panelboard", m["inside"])]
