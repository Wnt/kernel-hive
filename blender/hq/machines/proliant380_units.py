"""What fills the first ProLiant DL380 besides its system board: cages, supply, fans, drives, backplane, cables. Places follow
Compaq's figure 1-5, whose parallel projection was solved from known points; faces of the parts follow photos of spare parts.
Sources and estimates: proliant380.sources.md, "Inside".
"""

import math

from machines import dl380g9_kit as kit
from machines import proliant380_layout as lay
from machines.dc5800_units import bx, pic
from machines.proliant380_board import TO_FRONT, Kit
from machines.proliant380_drives import PITCH
from machines.proliant380_grille import CENTRE
from machines.proliant380_rear import SLOT_Z

WALL = 1.2


def cage(m, arts):
    """Sheet metal that stays in the case."""
    g = m["galv"]
    b = lambda *q: kit.block("inner", *q, g)  # noqa: E731
    out = [b(-211.4, -79.0, 6, 211, 120.4, 121.4), b(-80.2, -79.0, 6, 221, 2.2, 120.4)]  # hot-plug drives
    out += [b(-66.6, -65.4, 8.5, 133, 2.2, 120.0), b(89.0, 90.2, 5.4, 133, 2.2, 118.0)]  # middle bays
    # bays of the supplies: wall, divider, shelf, roof
    out += [
        b(-82.2, -81.0, 303, 543.6, 2.2, 119.4),
        b(-148.9, -147.9, 317, 543.6, 20.3, 119.4),
        b(-211.4, -82.2, 303, 515, 19.0, 20.3),
        b(-211.4, -81.0, 303, 543.6, 119.4, 120.6),
    ]
    # support for the front ends of long cards
    out += [b(114, 195, 196, 197.2, 2.2, 116), b(114, 115.2, 184, 196, 2.2, 116), b(193.8, 195, 184, 196, 2.2, 116)]
    # rests of the brace
    out += [b(76, 94, 2.6, 26, 120.8, 122.2), b(76, 94, 26, 27.2, 110, 122.2), b(76, 94, 514.6, 543.8, 121.0, 122.2)]
    # slot covers from inside
    out.append(b(84.8, 211.4, 537.5, 538.3, 40.4, 118.6))
    out += [b(88.5, 191, 536.9, 537.5, z, z + 12.7) for z in SLOT_Z]
    k = Kit(arts)
    for z in lay.SLOT_Z:
        for q in (-1, 1):
            bx(k, 118, 191, 197.2, 209, z - 6.0 + q * 2.2 - 0.8, z - 6.0 + q * 2.2 + 0.8, "sblack")
    for i in range(4):  # runners of the drives
        z = 5.2 + PITCH * i
        bx(k, -211.4, -208.6, 52, 205, z, z + 2.0, "sblack")
        bx(k, -83.0, -80.2, 52, 205, z, z + 2.0, "sblack")
    # board behind the supplies with a socket for each
    bx(k, -210.6, -82.6, 303.4, 305.0, 21.0, 118.0, "pcbg")
    for x in (-205.0, -140.4):
        for q in (-1, 1):
            bx(k, x + q * 3.0 - 1.6, x + q * 3.0 + 1.6, 305.0, 315.0, 27, 112, "sblack")
    # small board of the lamps and the switch behind the front panel
    bx(k, 161, 181, 5.0, 6.6, 26, 98, "pcbg")
    bx(k, 163, 179, 6.6, 16, 82, 96, "sblack")
    bx(k, 166, 176, 6.6, 12, 28, 34, "sblack")
    for x, y in ((-20, 200), (100, 170), (30, 180)):
        k.at(x, y, 2.2).tube([(3.2, 0), (2.6, 1.0), (0.6, 1.2)], "pin", "z", 12)
    for q in lay.KEYHOLES:  # posts of the system board
        k.at(*q, 2.2).tube([(2.9, 0), (2.9, 4.2), (0.6, 4.2)], "pin", "z", 12)
    return [*out, k.make("bits_case", m["inside"])]


def supply(m, arts):
    """Body of the 275 W supply behind its closed face: box, label, slotted inner end, card edge."""
    from machines.proliant380_rear import FACE, SUPPLY

    x0, x1, z0, z1 = SUPPLY
    y0, y1 = 322.0, FACE - 1.0
    k = Kit(arts)
    out = [kit.block("psbox", x0 + 1.8, x1 - 0.8, y0, y1, z0, z1, m["zinc"], 0.6)]
    xr = x1 - 0.74
    pic(k, "supply", (xr, y0 + 74, 69.0), (0, 1, 0), (0, 0, 1), 88, 80)
    pic(k, "grille", ((x0 + x1) / 2 + 3.5, y0 - 0.06, 70.5), (1, 0, 0), (0, 0, 1), 53, 92)
    for y, z in ((y0 + 12, 110), (y0 + 118, 112), (y0 + 206, 112), (y0 + 206, 30)):
        bx(k, xr, xr + 0.1, y - 2.6, y + 2.6, z - 2.6, z + 2.6, "zincd")
    bx(k, x0 + 7.2, x0 + 8.8, y0 - 13, y0, 29, 110, "pcbg")
    for i in range(30):
        z = 31 + 2.6 * i
        if 14 < i < 17:
            continue
        for x in (x0 + 7.14, x0 + 8.80):
            bx(k, x, x + 0.06, y0 - 12.6, y0 - 4, z, z + 1.8, "gilt")
    return [*out, k.make("bits_psu", m["inside"])]


def guard(k, r, z, rings, col="pin"):
    """Wire finger guard: rings and four stays."""
    for q in rings:
        n = 32
        for j in range(2):
            arc = [math.tau * i / n for i in range(j * n // 2, (j + 1) * n // 2 + 1)]
            k.wire([(q * math.cos(t), q * math.sin(t), z) for t in arc], 0.8, col, 4)
    for i in range(4):
        t = math.pi / 4 + i * math.pi / 2
        k.wire(
            [(q * math.cos(t), q * math.sin(t), z + 0.9 * (q < r * 1.1)) for q in (rings[0], rings[-1], r * 1.22)],
            0.9,
            col,
            4,
        )


def fan_rear(m, arts):
    """92 mm fan of the processors behind the grille of the rear, its guard to the inside as on the spare part."""
    cx, cz = CENTRE
    k = Kit(arts, (cx, 542.6, cz), TO_FRONT)
    k.at().fan(92, 36, 43.5, 19, 7, 0, 0.7, "fan")
    guard(k, 45.0, 38.4, (8, 14.5, 21, 27.5, 34, 40.5))
    k.lead([(-40, -30, 36), (-47, -36, 34), (-50, -41, 28), (-52, -42, 20)], 1.8, "sleeve")
    return [k.make("bits_fan", m["inside"])]


def fan_drives(m, arts):
    """The large fan between the drive cage and the supplies, in its rounded housing (figure 1-5)."""
    k = Kit(arts)
    x0, x1 = -211.0, -66.5
    cx, cz, r = -138.0, 55.0, 47.0
    prof = [
        (250, 3.4),
        (254.5, 104),
        (257, 109),
        (263, 112.6),
        (272, 114.4),
        (300, 116.5),
        (303 - 1.0, 114),
        (302, 3.4),
    ]
    # sides and roof
    k.at()
    for x, s in ((x0, -1), (x1, 1)):
        n = k._add([(x, y, z) for y, z in prof])
        idx = [n + i for i in range(len(prof))]
        k.poly(idx[::-1] if s > 0 else idx, "fan")
        n = k._add([(x - s * 2.0, y, z) for y, z in prof])
        idx = [n + i for i in range(len(prof))]
        k.poly(idx if s > 0 else idx[::-1], "fan")
    for (a, b), (c, d) in zip(prof[1:], prof[2:], strict=False):
        if a == c:
            break
        n = k._add([(x0, a, b), (x1, a, b), (x1, c, d), (x0, c, d)])
        k.poly([n, n + 1, n + 2, n + 3], "fan")
        k.poly([n + 3, n + 2, n + 1, n], "fan")
    k.at((x0 + x1) / 2, 281, 115.6).box(96, 7, 0.6, "dark")
    # front with its round opening
    corners = [math.atan2(b - cz, a - cx) % math.tau for a in (x0, x1) for b in (3.4, 104)]
    angles = sorted([math.tau * (i + 0.5) / 44 for i in range(44)] + corners)
    n = len(angles)

    def front(z):
        return 250 + 4.5 * (z - 3.4) / 100.6

    ring, edge = [], []
    for t in angles:
        c, s = math.cos(t), math.sin(t)
        f = min(
            (x1 - cx if c > 0 else cx - x0) / max(abs(c), 1e-6), (104 - cz if s > 0 else cz - 3.4) / max(abs(s), 1e-6)
        )
        q = min(r, f - 1.0)
        ring.append((cx + q * c, front(cz + q * s), cz + q * s))
        edge.append((cx + f * c, front(cz + f * s), cz + f * s))
    k.at()
    a, b = k._add(ring), k._add(edge)
    for i in range(n):
        j = (i + 1) % n
        k.poly([a + i, b + i, b + j, a + j], "fan")
        k.poly([a + j, b + j, b + i, a + i], "fan")
    f = Kit(arts, (cx, 297.0, cz), TO_FRONT)
    f.at().fan(97, 34, 45.5, 20, 7, 0, 0, "blade")
    guard(f, 45.0, 47.4, (9, 17, 25, 33, 41))
    out = [k.make("bits_housing", m["inside"], 30), f.make("bits_drivefan", m["inside"])]
    return out


def disk(m, arts, i):
    """Behind the front of a hot-plug drive: zinc sled, disk with its round cover and label, connector at the rear."""
    k = Kit(arts, (0, 0, PITCH * i))
    bx(k, -206.4, -89.4, 47.2, 204, 8.6, 9.5, "zinc")
    for x in (-206.4, -90.3):
        bx(k, x, x + 0.9, 47.2, 204, 9.5, 29.5, "zinc")
        bx(k, x if x < -100 else x - 9.6, x + 10.5 if x < -100 else x + 0.9, 203.2, 204, 9.5, 29.5, "zinc")
    bx(k, -198.4, -96.8, 55, 200, 10.4, 25.6, "hdd")
    cx, cy = -147.6, 142.0
    # round cover over the platters, wider towards the arm at the front
    pts = [(cx + 48.6 * math.cos(t), cy + 48.6 * math.sin(t)) for t in (math.radians(q) for q in range(-34, 215, 13))]
    pts += [(cx - 44, 104), (cx - 42, 84), (cx - 36, 68), (cx + 20, 60), (cx + 40, 64), (cx + 45, 80), (cx + 45, 100)]
    n = len(pts)
    k.at()
    lo, hi = (
        k._add([(x, y, 25.6) for x, y in pts]),
        k._add([(cx + (x - cx) * 0.96, cy + (y - cy) * 0.97, 32.0) for x, y in pts]),
    )
    for a in range(n):
        b = (a + 1) % n
        k.poly([lo + a, lo + b, hi + b, hi + a], "hdd")
    k.poly([hi + a for a in range(n)], "alu")
    k.at(cx, 128, 32.06).label("disk", 62, 74)
    for x in (-194, -101):
        for y in (59, 196):
            k.at(x, y, 25.6).tube([(2.6, 0), (2.4, 1.0), (0.4, 1.2)], "pin", "z", 10)
    bx(k, -186, -109, 200, 211.4, 10.4, 18.6, "sblack")
    bx(k, -180, -115, 211.4, 211.5, 13.2, 15.8, "dark")
    for j in range(7):  # slots in the floor of the sled, seen from below
        for x in (-170, -146, -122):
            bx(k, x - 6, x + 6, 80 + 11 * j, 84 + 11 * j, 8.52, 8.6, "dark")
    return [k.make(f"bits_disk{i}", m["inside"])]


def backplane(m, arts):
    """Backplane of the four drives: ESTIMATE, only its edge shows in figure 1-5."""
    k = Kit(arts)
    bx(k, -208.4, -80.8, 222.4, 224.0, 5, 119, "pcbg")
    pic(k, "bp", (-144.6, 224.06, 62), (-1, 0, 0), (0, 0, 1), 127, 113)
    pic(k, "bp", (-144.6, 222.34, 62), (1, 0, 0), (0, 0, 1), 127, 113)
    for i in range(4):
        z = 14.5 + PITCH * i
        bx(k, -188, -107, 212.0, 222.4, z - 4.6, z + 4.6, "sblack")
        bx(k, -181, -114, 211.92, 212.0, z - 1.6, z + 1.6, "dark")
    bx(k, -176, -124, 224.0, 231, 50, 59, "sblack")
    bx(k, -112, -90, 224.0, 233, 36, 47, "ivory")
    return [k.make("bits_backplane", m["inside"])]


def cdrom(m, arts):
    """Slim CD-ROM drive on its sheet-metal tray, behind the closed model's frame and drawer front."""
    k = Kit(arts)
    g = m["galv"]
    out = [
        kit.block("cdtray", -60, 79, 6.0, 128, 105.4, 106.4, g),
        kit.block("cdtray", -60, -58.8, 6.0, 128, 106.4, 114, g),
        kit.block("cdtray", 77.8, 79, 6.0, 128, 106.4, 114, g),
    ]
    out.append(kit.block("cdbody", -56, 72.4, 6.6, 129, 108.4, 120.4, m["zinc"], 0.4))
    bx(k, -12, 46, 129, 133, 110, 118, "sblack")
    pic(k, "scsi", (17, 133.06, 114), (-1, 0, 0), (0, 0, 1), 54, 6)
    for x in (-52, 68):
        bx(k, x - 1.6, x + 1.6, 120, 123.2, 120.4, 120.6, "zincd")
    return [*out, k.make("bits_cd", m["inside"])]


def trays(m):
    """The two half-height covers sit on trays that slide out forward (figure 3-23)."""
    g = m["galv"]
    out = []
    for z in (5.8, 54.0):
        out.append(kit.block("tray", -60, 79, 7.5, 126, z, z + 1.0, g))
        out += [kit.block("tray", x, x + 1.0, 7.5, 126, z + 1.0, z + 14, g) for x in (-60, 78)]
        out.append(kit.block("tray", -59, 78, 7.5, 8.5, z + 1.0, z + 14, g))
    return out


def diskette(m, arts):
    """Diskette drive standing on its side, on its bracket (figures 3-17 to 3-19)."""
    k = Kit(arts)
    z = m["zinc"]
    out = [
        kit.block("fdbody", 119.4, 144.8, 38, 148, 14.4, 116.0, z, 0.5),
        kit.block("fdbody", 119.4, 127.9, 7.4, 38, 14.4, 116.0, z, 0.4),
    ]
    out += [
        kit.block("fdplate", 144.9, 146.1, 8, 150, 4.0, 117.4, m["galv"]),
        kit.block("fdplate", 119.4, 144.9, 40, 150, 4.0, 5.0, m["galv"]),
    ]
    bx(k, 126, 138, 148, 155, 24, 72, "sblack")
    bx(k, 126, 136, 148, 154, 84, 97, "ivory")
    bx(k, 119.3, 119.4, 62, 118, 34, 92, "zincd")
    return [*out, k.make("bits_fd", m["inside"])]


# --- cables ---------------------------------------------------------------------------------------------------


def fan_out(k, a, b, side, wide, narrow=9.0):
    """Shredded ribbon between a plug at `a` and the tie at `b`: a flat triangle of wires, painted on both faces."""
    import geo

    a, b, s = geo.Vector(a), geo.Vector(b), geo.Vector(side).normalized()
    n = 9
    for i in range(n):
        q = (i / (n - 1) - 0.5) * 2
        p0, p1 = a + s * (q * wide / 2), b + s * (q * narrow / 2)
        mid = (p0 + p1) / 2 + s * (q * wide * 0.12)
        k.at().lead([p0, mid, p1], 1.5, "ribbon", 5, 3)


def bunch(k, pts, r=5.2):
    k.at().lead(pts, r, "ribbon", 8, 5)
    for p, q in ((pts[0], pts[1]), (pts[-1], pts[-2])):  # black ties
        d = [(b - a) for a, b in zip(p, q, strict=True)]
        ln = math.sqrt(sum(v * v for v in d))
        k.at().wire([p, tuple(a + v / ln * 13 for a, v in zip(p, d, strict=True))], r + 0.9, "sleeve", 10)


def cable_scsi(m, arts):
    """Point-to-point SCSI cable from port 2 to the backplane of the drives."""
    k = Kit(arts)
    _, y = lay.spot(*lay.SCSI[0])
    bx(k, 187.6, 198.0, y - 26, y + 26, lay.ZB + 1.4, lay.ZB + 9.6, "sblack")
    fan_out(k, (195, y, 18), (197, y - 48, 32), (0, 1, 0), 44)
    bx(k, -175, -125, 231.4, 238.0, 49.6, 59.4, "sblack")
    fan_out(k, (-150, 236, 59), (-104, 240, 76), (1, 0, 0), 42)
    bunch(
        k,
        [
            (-104, 240, 76),
            (-70, 240, 74),
            (-34, 236, 50),
            (40, 231, 36),
            (150, 231, 32),
            (200, 240, 32),
            (204.5, 280, 33),
            (203, 330, 34),
            (197, y - 48, 32),
        ],
    )
    return [k.make("bits_scsi", m["inside"])]


def cable_media(m, arts):
    """Leads of the CD-ROM and the diskette drive to the headers at the front edge of the board."""
    k = Kit(arts)
    for px, py, w, at, rear, way in (
        (355, 1185, 50, (17, 133.4, 114), 54, 1),
        (310, 1440, 44, (132, 155.4, 48), 40, 0),
    ):
        x, y = lay.spot(px, py)
        bx(k, x - w / 2, x + w / 2, y - 3.0, y + 3.0, lay.ZB + 9.6, lay.ZB + 19, "sblack")
        up = (x, y - 10 - 6 * way, lay.ZB + 58)
        fan_out(k, (x, y, lay.ZB + 18), up, (1, 0, 0), w - 6)
        ax, ay, az = at
        if way:
            bx(k, ax - rear / 2, ax + rear / 2, ay, ay + 7, az - 4, az + 4, "sblack")
            end = (ax + 18, ay + 46, az - 12)
            fan_out(k, (ax, ay + 6, az), end, (1, 0, 0), rear - 8)
            bunch(k, [end, (ax + 40, ay + 72, az - 22), (x - 14, y - 24, 82), up], 4.6)
        else:
            bx(k, ax - 4, ax + 4, ay, ay + 7, az - rear / 2, az + rear / 2, "sblack")
            end = (ax + 20, ay + 26, az + 28)
            fan_out(k, (ax, ay + 6, az), end, (0, 0, 1), rear - 8)
            bunch(k, [end, (ax + 34, 214, 84), (x - 6, 228, 80), up], 4.2)
    return [k.make("bits_media", m["inside"])]


def cable_power(m, arts):
    """Wires from the board behind the supplies to the two power connectors: ESTIMATE of colours and course."""
    k = Kit(arts)
    cols = ("wred", "wblack", "worange", "wyellow", "wblack", "wred", "worange", "wblack")
    for (px, py, a, b, col), n in zip(lay.POWER[:2], (4, 10), strict=True):
        x, y = lay.spot(px, py)
        w, h = b / lay.K, a / lay.K
        bx(k, x - w / 2 + 0.6, x + w / 2 - 0.6, y - h / 2 + 0.6, y + h / 2 - 0.6, lay.ZB + 12.9, lay.ZB + 24, "ivory")
        for i in range(n):
            u = x + (i - (n - 1) / 2) * w / (n + 0.6)
            for s in (-1, 1):
                q = 0.5 * i + (0.8 if s > 0 else 0)
                k.at().lead(
                    [
                        (-78.6, 309 + 0.9 * i + 3 * s, 44 + 2.4 * i),
                        (-72, y - 1 + 2 * s, 56 + 2.2 * i + q),
                        (u - 4, y + 2.4 * s, 54 + 1.4 * i + q),
                        (u, y + 2.4 * s, lay.ZB + 23.6),
                    ],
                    1.0,
                    cols[(i + (s > 0) * 3) % 8],
                    5,
                    4,
                )
        assert col
    return [k.make("bits_power", m["inside"])]
