"""The boards of the HP 9000 Model 370 with what stands on them: interface, processor, memory (two storeys) and 98550A video board, and
the small bus board inside the rear cover. Places: inlayout.py. Heights are ESTIMATE where sources.md, "Inside", names no photo.
"""

from machines.gateway import boards as gateway_boards
from machines.hp370 import inlayout as lay
from machines.hp370 import layout as L
from machines.dc5800.units import bx, pic

FLAT = ((1, 0, 0), (0, 1, 0), (0, 0, 1))


def Kit(arts, at=(0, 0, 0), rows=FLAT):
    """The museum's board kit; the rows of `rows` say where the board's own x, y and up point."""
    turned = tuple(tuple(r[i] for r in rows) for i in range(3))
    return gateway_boards.Kit({"gwin": arts["inside"]}, (at, turned))


def cut(k, b, x, y, w, h):
    """The piece of a board's picture under a part, as corners for `quad`."""
    x0, y0, x1, y1 = b.box()
    u0, v0, u1, v1 = k.rects[b.name][0]
    return (u0 + (u1 - u0) * (x - w / 2 - x0) / (x1 - x0), v0 + (v1 - v0) * (y - h / 2 - y0) / (y1 - y0),
            u0 + (u1 - u0) * (x + w / 2 - x0) / (x1 - x0), v0 + (v1 - v0) * (y + h / 2 - y0) / (y1 - y0))  # fmt: skip


def crown(k, w, h, z0, z1, col, uv):
    """Sides of a box from z0 to z1 round the present place, and one printed face as its top."""
    p = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    n = k._add([(*q, z0) for q in p] + [(*q, z1) for q in p])
    for i in range(4):
        j = (i + 1) % 4
        k.poly([n + i, n + j, n + 4 + j, n + 4 + i], col)
    k.quad([(*q, z1) for q in p], uv)


def lidded(k, b, x, y, w, h, z0, z1, col):
    """Body whose top shows its own place on the board's picture."""
    k.at(x, y, 0)
    crown(k, w, h, z0, z1, col, cut(k, b, x, y, w, h))


def feet(k, x, y, w, half, top, out=0.9, rz=0):
    """Both rows of legs of a chip `w` long, as sloping strips."""
    n = max(4, round(w / 2.54))
    u0, v0, u1, v1 = k.rects["legs"][0]
    uv = (u0, v0, u0 + (u1 - u0) * n / 20, v1)
    a = n * 1.27
    k.at(x, y, 0, rz)
    k.quad([(-a, -half - out, 0.05), (a, -half - out, 0.05), (a, -half, top), (-a, -half, top)], uv)
    k.quad([(a, half + out, 0.05), (-a, half + out, 0.05), (-a, half, top), (a, half, top)], uv)


def fields(b, table):
    return [(*b.field(*q[:4]), *q[4:]) for q in table]


def populate(k, b):
    """Everything the layout tables hold for one board."""
    gateway_boards.sheet(k, b.name, b.edge()[::-1] if turned(b.edge()) else b.edge(), b.box())
    for kind, x, y, w, _ in b.table():
        lidded(k, b, x, y, w, 6.4, 0.6, 4.1, "packy" if kind == "pack" else "chipd")
        feet(k, x, y, w, 3.2, 2.4)
    for x, y in b.gaps():
        k.at(x, y, 0).box(2.0, 4.4, 2.2, b.caps, z=0.3, taper=0.35)
    for x, y, up, c in lay.small(b.name):
        x, y = b.put(x, y)
        k.at(x, y, 0).box(*((1.9, 6.0) if up else (6.0, 1.9)), 2.0, c, z=0.3, taper=0.3)
    for x, y, w, h, kind, t, _ in fields(b, lay.LARGE[b.name]):
        col = {
            "chip": "chipd",
            "brown": "brownc",
            "ceramic": "violet",
            "tin": "tin",
            "blue": "bluecan",
            "pot": "chipd",
        }[kind]
        lidded(k, b, x, y, w, h, 0.7, t, col)
        if kind in ("chip", "brown", "ceramic"):
            feet(k, x, y, w, h / 2, 2.4)
    for x, y, w, h, n, c in fields(b, lay.SWITCHES[b.name]):
        k.at(x, y, 0).box(w, h, 7.0, c, z=0.4)
        for i in range(n):
            q = (i - (n - 1) / 2) / n
            k.at(x + q * w * (w > h), y + q * h * (h > w), 0).box(
                1.4 if w > h else h * 0 + 4.0, 4.0 if w > h else 1.4, 1.0, "swtip", z=7.4
            )
    for x, y, ln, d, up, c in lay.CANS[b.name]:
        x, y = b.put(x, y)
        r, a = d / 2 / b.k, ln / 2 / b.k
        k.at(x, y, r + 0.3).tube([(r * 0.8, -a), (r, -a + 0.6), (r, a - 0.6), (r * 0.8, a)], c, "y" if up else "x", 10)
        for s in (-1, 1):
            e = [(s * a, 0, 0), (s * (a + 2.4), 0, 0), (s * (a + 3.0), 0, -r - 0.3)]
            k.wire([(q[1], q[0], q[2]) for q in e] if up else e, 0.4, "tin")
    for px, py in lay.POSTS[b.name]:
        x, y = b.put(px, py)
        k.at(x, y, 0).tube([(2.6, 0.1), (2.6, 7.0), (1.3, 7.0, "black")], "shell", "z", 10)
    plugs(k, b)


def turned(pts):
    """Does the outline run clockwise?"""
    return sum(a[0] * c[1] - c[0] * a[1] for a, c in zip(pts, [*pts[1:], pts[0]], strict=True)) < 0


def plugs(k, b):
    """Edge connectors: body, flanges, face with its holes, and the three rows of bent pins behind."""
    x0, _, x1, _ = b.box()
    for x, y, w, h, c, words in fields(b, lay.PLUGS[b.name]):
        s = 1 if x < (x0 + x1) / 2 else -1  # which way the board lies
        k.at(x, y, 0).box(w, h, 9.6, c, z=-1.0)
        for t in (-1, 1):
            k.at(x + s * (w / 2 + 3.0), y + t * (h / 2 - 2.4), 0).box(6.4, 4.8, 8.0, c, z=0.0)
            k.at(x + s * (w / 2 + 3.4), y + t * (h / 2 - 2.4), 8.0).tube(
                [(1.7, 0), (1.7, 0.5), (0.7, 0.5, "black")], "tin", "z", 8
            )
        name = "socket48" if h < 60 else ("socket96w" if c == "ivory" else "socket96")
        pic(k, name, (x - s * (w / 2 + 0.03), y, 3.8), (0, -s, 0), (0, 0, 1), h - 5, 7.4)
        if words:
            pic(
                k,
                words,
                (x, y, 8.64),
                (0, 1 if not b.upside else -1, 0),
                (-1 if not b.upside else 1, 0, 0),
                min(h * 0.8, 78 if c == "ivory" else 40),
                min(w - 2, 5),
            )
        u0, v0, u1, v1 = k.rects["comb"][0]
        n = min(32, int((h - 10) / 2.54))
        uv = (u0, v0, u0 + (u1 - u0) * n / 32, v1)
        a = n * 1.27
        p, q = x + s * w / 2, x + s * (w / 2 + 9.6)
        k.at()
        k.quad([(q, y - s * a, 0.1), (q, y + s * a, 0.1), (p, y + s * a, 7.0), (p, y - s * a, 7.0)], uv)
        for t in (-1, 1):  # ends of the comb, or one looks under it
            i = k._add([(q, y + t * a, 0.0), (p, y + t * a, 0.0), (p, y + t * a, 7.0)])
            k.poly([i, i + 1, i + 2], c)
            k.poly([i + 2, i + 1, i], c)


def frame(name):
    b = lay.BOARDS[name]
    x, y, z = L.SPU_AT
    return b, ((x + lay.MIDDLE, y + lay.REAR, z + lay.SLOT[name]), b.rows)


def pga(k, b, box, name, m):
    """Square ceramic processor on its pins, top face drawn at its place on the board."""
    x, y, w, h = b.field(*box)
    lidded(k, b, x, y, w, h, 2.0, 4.6, "violet")
    k.at(x, y, 0).box(w - 3, h - 3, 1.5, "chipd", z=0.4)
    lx, ly = w * 0.57, h * 0.6
    lidded(k, b, x, y + 0.6, lx, ly, 4.62, 5.3, "lid")
    return [k.make("bits_" + name, m["inside"])]


def cpu(m, arts):
    b, f = frame("cpu")
    k = Kit(arts, *f)
    populate(k, b)
    for x, y, w, h in fields(b, lay.HEADERS):  # two 40-way headers for the lead of another board
        for u, v, p, q in (
            (0, h / 2 - 0.8, w, 1.6),
            (0, -h / 2 + 0.8, w, 1.6),
            (w / 2 - 0.6, 0, 1.2, h - 3.2),
            (-w / 2 + 0.6, 0, 1.2, h - 3.2),
        ):
            k.at(x + u, y + v, 0).box(p, q, 9.0, "ink")
        pic(k, "header", (x, y, 2.0), (0, 1, 0), (-1, 0, 0), h - 3.2, w - 2.4)
        for i in range(20):
            for t in (-1, 1):
                k.at(x + 1.27 * t, y + (i - 9.5) * 2.5, 2.0).box(0.65, 0.65, 5.4, "gold")
    x, y = b.put(149, 1222)
    for i in range(8):  # row of red shunts
        k.at(x, y + (i - 3.5) * 2.3, 0).box(5.0, 1.7, 2.6, "swred", z=0.3)
    x, y = b.put(140, 772)
    k.at(x, y, 0).box(5.0, 10.0, 2.4, "ink")
    for i in range(4):
        for t in (-1, 1):
            k.at(x + 1.27 * t, y + (i - 1.5) * 2.5, 2.4).box(0.65, 0.65, 6.0, "gold")
    lever(k, b, ((1834, 110), (1846, 118), (1842, 262), (1832, 268), (1806, 160)), "leverbrown")
    lever(k, b, ((1850, 1198), (1858, 1330), (1840, 1362), (1812, 1334), (1812, 1306)), "levergreen")
    return [k.make("bits_cpu", m["inside"])]


def lever(k, b, pts, col):
    """Plastic extractor on the corner of a board."""
    pts = [b.put(*p) for p in pts]
    pts = pts if not turned(pts) else pts[::-1]
    k.at()
    n = len(pts)
    lo, hi = k._add([(x, y, -4.2) for x, y in pts]), k._add([(x, y, 2.6) for x, y in pts])
    for i in range(n):
        j = (i + 1) % n
        k.poly([lo + i, lo + j, hi + j, hi + i], col)
    k.poly([hi + i for i in range(n)], col)
    k.poly([lo + i for i in reversed(range(n))], col)


def processor(m, arts, which):
    b, f = frame("cpu")
    return pga(Kit(arts, *f), b, lay.MPU if which == "mpu" else lay.FPU, which, m)


def din(k, b, box, col, words=None):
    """Long socket standing on a board, its holes looking up."""
    x, y, w, h = b.field(*box)
    along = h > w
    k.at(x, y, 0).box(w, h, 5.0, col, z=0.1)
    a, c = (w - 1.6, h - 12) if along else (w - 12, h - 1.6)
    k.box(a, c, 5.0, col, z=5.0)
    ln, th = (c, a) if along else (a, c)
    pic(
        k,
        "socket96w" if col == "ivory" else "socket96",
        (x, y, 10.05),
        (0, 1, 0) if along else (1, 0, 0),
        (-1, 0, 0) if along else (0, 1, 0),
        ln - 1,
        th - 1.6,
    )


def ram(m, arts):
    b, f = frame("ram")
    k = Kit(arts, *f)
    populate(k, b)
    x, y, w, h = b.field(*lay.DIN_RAM)
    k.at(x, y, 0).box(w, h, 4.0, "ivory", z=0.1)
    pic(k, "socket96w", (x, y, 4.13), (1, 0, 0), (0, 1, 0), w - 14, h - 2.4)
    lever(k, b, ((66, 268), (72, 115), (108, 112), (112, 150), (76, 206)), "levergrey")
    lever(k, b, ((58, 1202), (74, 1290), (104, 1326), (98, 1370), (54, 1360)), "levergreen")
    return [k.make("bits_ram", m["inside"])]


def upper(m, arts):
    """Upper memory board, 98258B: it hangs with its parts down on the lower one."""
    b, (at, rows) = frame("ram")
    k = Kit(arts, (at[0], at[1] - lay.UPPER_AT, at[2] + lay.UPPER_Z), ((0, 1, 0), (1, 0, 0), (0, 0, -1)))
    w, d = lay.UPPER
    out = [(-d / 2, -w / 2), (d / 2, -w / 2), (d / 2, w / 2), (-d / 2, w / 2)]
    gateway_boards.sheet(k, "upper", out, (-d / 2, -w / 2, d / 2, w / 2), "ochre")
    u0, v0, u1, v1 = k.rects["upper"][0]
    from machines.hp370.inart import upper_chips

    for kind, x, y, _ in upper_chips():
        q = [((x + s * 3.2 + d / 2) / d, (y + t * 11.2 + w / 2) / w) for s, t in ((-1, -1), (1, 1))]
        uv = [u0 + (u1 - u0) * q[0][0], v0 + (v1 - v0) * q[0][1], u0 + (u1 - u0) * q[1][0], v0 + (v1 - v0) * q[1][1]]
        k.at(x, y, 0)
        crown(k, 6.4, 22.4, 0.6, 3.6, "packy" if kind == "pack" else "chipd", uv)
        feet(k, x, y, 22.4, 3.2, 2.2, 0.9, 90)
        if kind == "chip" and abs(x) > 30:
            k.at(x + 7.7, y, 0).box(2.0, 4.4, 2.2, "glassred", z=0.3, taper=0.35)
    k.at(0, 0, 0).box(9.0, 94, 7.6, "brownc", z=0.1)
    pic(k, "socket96", (0, 0, 7.73), (0, 1, 0), (-1, 0, 0), 80, 7)
    return [k.make("bits_upper", m["inside"])]


def interface(m, arts, closed):
    """System interface board: ports, the plug of its own HP-IB cable, the chip for memory and bus, the battery's holder."""
    b, f = frame("interface")
    k = Kit(arts, *f)
    populate(k, b)
    x, y, w, h = b.field(*lay.GATE)
    lidded(k, b, x, y, w, h, 2.0, 4.4, "carrier")
    lidded(k, b, x, y + 1.6, w * 0.68, h * 0.68, 4.42, 6.2, "white2")
    lidded(k, b, x, y + 1.6, w * 0.46, h * 0.46, 6.22, 6.7, "lid")
    din(k, b, lay.DIN60, "shell")
    # black hood of the HP-IB plug over its socket, and the metal clamp of the cable
    x, y, w, h = b.field(344, 165, 858, 285)
    k.at(x, y, 0).box(w, h, 15.0, "ink", z=2.4, taper=1.6)
    k.box(w - 14, 2.4, 0.8, "chipd", z=17.4)
    k.at(x + 5, y - h / 2 - 3, 0).box(66, 7, 9.0, "chipd", z=0.4)
    x, y, w, h = b.field(238, 176, 304, 270)
    k.at(x, y, 0).box(w, h, 14.0, "tin", z=1.6, taper=0.6)
    x, y, w, h = b.field(296, 205, 350, 250)
    k.at(x, y, 9).tube([(4.0, -w / 2), (4.0, w / 2)], "ink", "x", 10)
    # chips that stand across the others
    for box in (
        (333, 290, 375, 418),
        (458, 330, 493, 405),
        (577, 330, 617, 508),
        (866, 160, 903, 265),
        (318, 552, 372, 606),
    ):
        x, y, w, h = b.field(*box)
        k.at(x, y, 0).box(w, h, 3.5, "chipd", z=0.6)
        feet(k, x, y, h, w / 2, 2.4, 0.9, 90)
    for px, py, c in (
        (465, 838, "rubberblue"),
        (497, 838, "rubberblue"),
        (258, 374, "swred"),
        (640, 335, "rblue"),
        (683, 421, "amber"),
    ):
        x, y = b.put(px, py)
        k.at(x, y, 0).box(2.4, 6.4, 6.0, c, z=0.8, taper=0.5)
    # the sheet over the ports, screwed to the rear plate
    x, y, w, h = b.field(136, 178, 222, 1250)
    k.at(x, y, 0).box(w, h, 1.0, "sheet", z=19.4)
    k.at(x + w / 2 - 0.5, y, 0).box(1.0, h, 5.0, "sheet", z=14.6)
    for py in (300, 336):
        a, c = b.put(183, py)
        k.at(a, c, 20.4).tube([(1.9, 0), (1.9, 0.12)], "black", "z", 12)
    # coin cell's holder
    px, py, r = lay.COIN
    x, y = b.put(px, py)
    k.at(x, y, 0).tube([(r, 0.1), (r, 5.2), (r - 1.6, 5.2), (r - 1.6, 2.0)], "ink", "z", 28)
    k.at(x, y + r + 1, 0).box(7, 4, 6.0, "ink", z=0.1)
    return [*closed, k.make("bits_interface", m["inside"])]


def battery(m, arts):
    b, f = frame("interface")
    k = Kit(arts, *f)
    x, y = b.put(*lay.COIN[:2])
    r = lay.COIN[2] - 1.8
    k.at(x, y, 0).tube([(r, 2.1), (r, 5.6), (r - 0.5, 6.0)], "coin", "z", 28)
    k.at(x, y + 3, 0).box(3.4, r * 1.3, 0.5, "sheet", z=6.05)
    return [k.make("bits_battery", m["inside"])]


def video(m, arts, closed):
    """98550A: video memory on edge, HP's own chips in brown sockets, the converter under its black cooler."""
    b, f = frame("video")
    k = Kit(arts, *f)
    populate(k, b)
    din(k, b, lay.DIN_VIDEO, "ivory")
    for box in (lay.BIG, *lay.QUADS):
        x, y, w, h = b.field(*box)
        lidded(k, b, x, y, w, h, 0.3, 7.4, "brownc")
    for px, py in lay.zips():
        x, y = b.put(px + lay.ZIP_W / 2, py)
        w = lay.ZIP_W / b.k
        k.at(x, y, 0).box(w, 2.9, 7.8, "chipd", z=1.8)
        u0, v0, u1, v1 = k.rects["legs"][0]
        for t in (-1, 1):
            k.quad(
                [
                    (-w / 2 * t, 1.3 * t * -1, 0.0),
                    (w / 2 * t, 1.3 * t * -1, 0.0),
                    (w / 2 * t, 1.35 * t * -1, 1.9),
                    (-w / 2 * t, 1.35 * t * -1, 1.9),
                ],
                (u0, v0, u0 + (u1 - u0) * 0.65, v1),
            )
    for i, (px, py) in enumerate(lay.zips()):
        if i % 2 == 0:  # two small capacitors behind each pair
            for d in (52, 112):
                x, y = b.put(px + d + 14 * (i % 3), py + 44)
                k.at(x, y, 0).box(3.2, 1.8, 2.6, "amber", z=0.2, taper=0.3)
    for x, y, w, h in fields(b, lay.PACKS):
        k.at(x, y, 0).box(w, h, 5.2, "packy", z=0.6)
    x, y, w, h = b.field(*lay.DAC)
    lidded(k, b, x, y, w, h, 1.4, 4.0, "violet")
    x, y = b.put(*lay.COOLER[:2])
    r = lay.COOLER[2]
    k.at(x, y, 0).tube(
        [(r * 0.5, 4.0), (r * 0.5, 5.4), (r, 5.4), (r, 6.6), (r * 0.5, 6.6), (r * 0.5, 8.0), (r, 8.0), (r, 9.2)],
        "ink",
        "z",
        28,
    )
    # bracket along the rear edge
    x, y, w, h = b.field(1650, 232, 1735, 1235)
    k.at(x, y, 0).box(w, h, 1.0, "sheet", z=14.6)
    k.at(x - w / 2 + 0.5, y, 0).box(1.0, h, 3.0, "sheet", z=11.8)
    k.at(*b.put(1663, 268), 0).tube([(2.4, 0.1), (2.4, 14.6)], "tin", "z", 8)
    k.at(*b.put(1680, 1212), 0).tube([(3.0, 0.1), (3.0, 12), (1.4, 12, "black")], "tin", "z", 6)
    return [*closed, k.make("bits_video", m["inside"])]


def bus(m, arts, closed):
    """The cover of slots 2 and 3 and the bus board on its inner side, with a socket for each of the two boards."""
    x, y, z = L.SPU_AT
    b = lay.CPU
    at = (x + lay.MIDDLE - b.put(0, 597)[1], y + L.YP - 2.9, z + 60.5)
    k = Kit(arts, at, ((1, 0, 0), (0, 0, 1), (0, -1, 0)))
    gateway_boards.sheet(k, "busboard", [(-48, -30), (48, -30), (48, 30), (-48, 30)], (-52, -30, 52, 30))
    for h in (lay.SLOT["cpu"] - 60.5 + 3.8, lay.SLOT["ram"] - 60.5 + 3.8):
        bx(k, -47, 47, h - 4.8, h + 4.8, 0.05, 7.0, "amp")
        pic(k, "socket96", (0, h, 7.04), (1, 0, 0), (0, 1, 0), 81, 7.4)
        pic(k, "busname", (0, h + 4.83, 3.4), (-1, 0, 0), (0, 0, 1), 34, 4)
    return [*closed, k.make("bits_bus", m["inside"])]


__all__ = ["Kit", "battery", "bus", "cpu", "interface", "processor", "ram", "upper", "video"]
