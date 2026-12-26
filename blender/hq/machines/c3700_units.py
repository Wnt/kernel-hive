"""What fills the c3700 besides its boards: chassis sheets, power supply, disks and their cage, fans, drive bays, cables, blue plastic.
Places follow the handbook's figures 3-5 and 4-18 and the photo of an open c3700; depths across the case (x) are read from the
photo with the front panel off and are estimates where that shows nothing. Sources: c3700.sources.md, "Inside".
"""

import math

import geo

from machines import c3700_inlayout as ly
from machines import c3700_layout as lay
from machines import dl380g9_kit as kit
from machines.c3700_board import FLAT, Kit
from machines.dc5800_units import bx, pic

FRONT = 20.0
TO_FRONT = ((1, 0, 0), (0, 0, -1), (0, 1, 0))
TO_LEFT = ((0, 0, -1), (-1, 0, 0), (0, 1, 0))
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
MX, MY, MZ = (-1, 0, 0), (0, -1, 0), (0, 0, -1)


def front(k, arts):
    """Print of the front plate, in tiles that leave the openings of the bays free."""
    rects = arts["xt"]["rects"]
    u0, v0, u1, v1 = rects["front"][0]
    xs = sorted({-110.0, 110.0, *(q for b in ly.BAYS for q in b[:2])})
    zs = sorted({15.0, 441.0, *(q for b in ly.BAYS for q in b[2:])})
    for x0, x1 in zip(xs, xs[1:]):
        for z0, z1 in zip(zs, zs[1:]):
            x, z = (x0 + x1) / 2, (z0 + z1) / 2
            if any(b[0] < x < b[1] and b[2] < z < b[3] for b in ly.BAYS):
                continue
            name = f"front{x0}_{z0}"
            r = [
                u0 + (u1 - u0) * (x0 + 110) / 220,
                v0 + (v1 - v0) * (z0 - 15) / 426,
                u0 + (u1 - u0) * (x1 + 110) / 220,
                v0 + (v1 - v0) * (z1 - 15) / 426,
            ]
            rects[name] = [r, (x1 - x0) / (z1 - z0)]
            pic(k, name, (x, FRONT - 0.08, z), X, Z, x1 - x0, z1 - z0)


def chassis(m, arts):
    """Front plate with its holes, tray of the system board, edges round the open side, shelves of the bays."""
    k, g = Kit(arts), m["galv"]
    out = [kit.block("plate", -111.5, 112.4, FRONT, FRONT + 1.2, 14.4, 442.4, g)]
    geo.cut(out[0], [kit.block("c", x0, x1, FRONT - 3, FRONT + 4, z0, z1, None) for x0, x1, z0, z1 in ly.BAYS])
    front(k, arts)
    out.append(kit.block("tray", 106.0, 107.0, FRONT + 1, lay.R - 1, 14.6, 442.0, g))
    for z in (15.0, 440.6):  # lips round the open side
        out.append(kit.block("lip", -112.6, -101.0, FRONT + 1, lay.R - 1, z, z + 1.2, g))
    out.append(kit.block("lip", -112.6, -111.4, FRONT + 1, FRONT + 3.6, 16, 441, g))
    x0, x1, y0, y1, z0, z1 = ly.CAGE
    # cage of the disks: roof with its two fields of holes and the blue label, two sides, back wall with the sockets
    out += [
        kit.block("cage", x0, x0 + 1.2, y0 + 1, y1, z0, z1, g),
        kit.block("cage", x0, x1, y0 + 1, y1, z1 - 1.2, z1, g),
        kit.block("cage", 47.0, 48.0, y0 + 1, y1, z0, z1, g),
    ]
    pic(k, "cagetop", (x0 - 0.08, (y0 + y1) / 2 + 0.5, (z0 + z1) / 2), MY, Z, 149, 181)
    pic(k, "sequence", (x0 - 0.16, 47.0, 78.0), MY, Z, 48, 120)
    for y in (68.0, 132.0):  # springs and lugs of the wire bail
        bx(k, x0 - 3.4, x0, y - 5, y + 5, 180.5, 184.0, "tin")
    k.at().wire(
        [
            (x0 - 2, 132, 182),
            (x0 - 2, 124, 182),
            (x0 - 2.4, 121, 190),
            (x0 - 2.4, 118, 243),
            (x0 - 2.4, 82, 243),
            (x0 - 2.4, 78, 190),
            (x0 - 2, 76, 182),
            (x0 - 2, 68, 182),
        ],
        1.5,
        "steeld",
        6,
    )
    pic(k, "bays", (ly.CAGE[0] + 83, FRONT - 0.16, 203.0), X, Z, 92, 9)
    # board with the sockets of the two disks
    bx(k, x0 + 8, x1 - 2, y1 - 2.0, y1 - 0.4, 24, 172, "pcbg")
    for x in ly.DISK_X:
        bx(k, x + 8, x + 17, y1 - 8, y1 - 2, 60, 120, "sblack")
    bx(k, x0 - 4, x0 + 8, y1 - 14, y1 + 1, 46, 100, "sblack")
    bx(k, x0 - 4, x0 + 6, y1 - 12, y1 - 2, 108, 130, "sblack")
    # runners of the bays above
    for z in (ly.DVD[4] - 1.6, ly.MEDIA[4] - 1.6):
        bx(k, -92, 98, FRONT + 1, FRONT + 150 if z > 290 else FRONT + 132, z - 0.8, z, "sheet")
    # housing of the mains socket in the rear corner, which stays when the supply is out, and the bracket of the lower fan on it
    bx(k, lay.INLET[0] - 24, lay.INLET[0] + 24, lay.R - 20, lay.R - 1, 16.5, 53, "sheet")
    bx(k, -111, -92, lay.R - 20, lay.R - 1, 56, 58, "sheet")
    for h in (30.0, 120.0, 230.0, 330.0, 420.0):  # posts of the board
        for y in (230.0, 440.0):
            bx(k, 100.0, 106.0, y - 3, y + 3, h - 3, h + 3, "tin")
    return [*out, k.make("bits_case", m["inside"])]


def supply(m, arts):
    """Power supply: a long box with a square grid at each end, handle, two captive screws."""
    x0, x1, y0, y1, z0, z1 = ly.PSU
    k = Kit(arts)
    z = m["psu"]
    out = [kit.block("psbox", x0, x1, y0 + 10, y1, z0, z1, z, 0.5)]
    pic(k, "grid", ((x0 + x1) / 2, y0 + 9.9, (z0 + z1) / 2 + 6), X, Z, 62, 180)
    pic(k, "grid", ((x0 + x1) / 2, y1 + 0.1, 138), MX, Z, 62, 152)
    pic(k, "psulabel", (x1 + 0.08, 250, 120), Y, Z, 210, 130)
    for y in (y0 + 14, y1 - 12):
        k.at(x0, y, z0 + 8, 0, -90).tube([(5.0, 0), (5.0, 2.0), (4.4, 2.4), (1.6, 2.4), (1.6, 1.0)], "tin", "z", 14)
    k.at().wire(
        [
            (x0 - 1, 160, 44),
            (x0 - 3, 168, 44),
            (x0 - 4, 172, 50),
            (x0 - 4, 176, 78),
            (x0 - 4, 254, 78),
            (x0 - 4, 258, 50),
            (x0 - 3, 262, 44),
            (x0 - 1, 270, 44),
        ],
        2.4,
        "steeld",
        8,
    )
    for y in (160, 270):
        bx(k, x0 - 2.4, x0, y - 7, y + 7, 38, 50, "tin")
    bx(k, x0 - 0.9, x0, y0 + 11, y0 + 28, z0, z1, "sheet")
    for y in (y0 + 24, y1 - 16):  # hinge pins at the upper edge
        k.at(-108, y, z1).box(6, 14, 5, "tin")
    return [*out, k.make("bits_psu", m["inside"])]


def disk(m, arts, i):
    """18.2 GB Ultrastar on its rails: brown front with the maker's mark and a blue latch, label towards the open side."""
    x = ly.DISK_X[i]
    k = Kit(arts, (x + 28.0, 0, 0), TO_LEFT)  # a = -y, h = z, parts towards -x
    y0, y1, z0, z1 = FRONT + 3.0, 159.0, 52.0, 153.6
    bx(k, -y1, -y0, z0, z1, 0, 18, "hdd")
    pts = [
        (-y1 + 4, z0 + 4),
        (-y0 - 26, z0 + 4),
        (-y0 - 14, z0 + 16),
        (-y0 - 14, z1 - 16),
        (-y0 - 26, z1 - 4),
        (-y1 + 4, z1 - 4),
    ]
    n = len(pts)
    k.at()
    lo, hi = (
        k._add([(a, h, q) for a, h in p])
        for p, q in ((pts, 18), ([(a * 0.985 - 1.2, h + (1.5 if h < 100 else -1.5)) for a, h in pts], 24))
    )
    for a in range(n):
        b = (a + 1) % n
        k.poly([lo + a, lo + b, hi + b, hi + a], "hdd")
    k.poly([hi + a for a in range(n)], "alu")
    pic(k, "disk", (-(y1 - 46), (z0 + z1) / 2, 24.06), Y, MX, 76, 80)
    k.at(-y0 - 40, 100, 24).tube([(24, 0), (23, 0.7), (9, 0.9), (8, 1.8), (0.5, 1.8)], "alu", "z", 28)
    for a in (-y0 - 8, -y1 + 8):
        for h in (z0 + 5, z1 - 5):
            k.at(a, h, 18).tube([(2.8, 0), (2.6, 1.2), (0.4, 1.4)], "tin", "z", 10)
    for h in (z0 - 3, z1):  # rails with blue rollers
        bx(k, -y1, -y0, h, h + 3, 6, 14, "brown")
        for a in (-y0 - 20, -y1 + 20):
            bx(k, a - 4, a + 4, h - 0.6, h + 3.6, 7, 13, "wblue")
    # end plate in the bay, brown handle, blue latch
    f = Kit(arts)
    bx(f, x, x + 43, FRONT - 1.4, FRONT - 0.2, 17, 193, "sheet")
    pic(f, "bay", (x + 21.5, FRONT - 1.46, 105), X, Z, 43, 176)
    bx(f, x + 12, x + 32, FRONT - 4.2, FRONT - 1.4, 24, 104, "brown")
    pic(f, "handle", (x + 22, FRONT - 4.26, 64), X, Z, 20, 80)
    bx(f, x + 13, x + 31, FRONT - 6.0, FRONT - 1.4, 104, 113, "plast")
    bx(f, x + 8, x + 36, y1, y1 + 5, 62, 118, "sblack")
    return [k.make(f"bits_disk{i}", m["inside"]), f.make(f"bits_diskf{i}", m["inside"])]


def bay(k, box, top, w, h, m, face):
    """Sheet cage of a drive, open to the front, its perforated side to the left of the machine."""
    x0, x1, y0, y1, z0, z1 = box
    g = m["galv"]
    out = [
        kit.block("bay", x0, x0 + 1, y0, y1, z0, z1, g),
        kit.block("bay", x0, x1, y0, y1, z0, z0 + 1, g),
        kit.block("bay", x0, x1, y0, y1, z1 - 1, z1, g),
        kit.block("bay", x0, x1, y1 - 1, y1, z0, z1, g),
    ]
    pic(k, top, (x0 - 0.08, (y0 + y1) / 2, (z0 + z1) / 2), MY, Z, w, h)
    # ears with their screws
    for y, z in ((y1 - 14, z0 + 16), (y0 + 30, z1 - 10)):
        bx(k, x0 - 1.4, x0, y - 9, y + 9, z - 9, z + 9, "sheet")
        k.at(x0 - 1.4, y, z, 0, -90).tube([(4, 0), (4, 1.2), (3.2, 2.0), (0.5, 2.0)], "goldal", "z", 12)
    for y in (y0 + 50, y0 + 96):
        bx(k, x0 - 0.2, x0 - 0.12, y - 14, y + 14, z0 + 3, z0 + 7, "shade")
    return out


def dvd(m, arts):
    """DVD drive behind its beige front, in its cage."""
    k = Kit(arts)
    out = bay(k, ly.DVD, "dvdtop", 184, 47.6, m, None)
    c = lay.CD
    out.append(kit.block("cdbody", c[0] + 1, c[1] - 1, lay.FACE + 3.4, 198, c[2] + 0.6, c[3] - 0.6, m["zinc"], 0.4))
    bx(k, -40, 20, 205, 210, 312, 324, "sblack")
    bx(k, 28, 48, 205, 210, 312, 322, "white")
    return [*out, k.make("bits_dvd", m["inside"])]


def media(m, arts):
    """Cage for a diskette drive and one more device, empty, with its two perforated covers."""
    k = Kit(arts)
    out = bay(k, ly.MEDIA, "mediatop", 139, 53.5, m, None)
    x0, x1, y0, y1, z0, z1 = ly.MEDIA
    for z, h, n in ((z0 + 2, 18, 1), (z0 + 23, 26, 3)):
        bx(k, x0 + 6, x1 - 6, y0 - 2.6, y0 - 1.2, z, z + h, "sheet")
        for j in range(n):
            for i in range(15):
                k.at(x0 + 16 + 6 * i + 3 * (j % 2), y0 - 2.6, z + h / 2 + (j - (n - 1) / 2) * 7, 0, 0, 90).tube(
                    [(2.3, 0.02), (0.1, 0.02)], "dark", "z", 6
                )
    return [*out, k.make("bits_media", m["inside"])]


def fan(m, arts, x, z, name):
    """One of the two 120 mm fans that blow out through the rear plate."""
    k = Kit(arts, (x, lay.R - 4.0, z), TO_FRONT)
    k.at().fan(119, 34, 56.5, 21, 7, 0, 0.0, "fan")
    k.at().lead([(-52, -50, 30), (-56, -51, 34), (-61, -48, 37), (-65, -40, 37)], 1.4, "sleeve")
    return [k.make(name, m["inside"])]


def memory_fan(m, arts):
    """Fan of the memory in its bracket, hung on the rear of the disk cage."""
    x0, x1, y0, y1, z0, z1 = ly.FANBOX
    k = Kit(arts, ((x0 + x1) / 2 + 4, y1 - 0.0, (z0 + z1) / 2 - 8), TO_FRONT)
    k.at().fan(119, 25, 56, 20, 7, 0, 0.0, "fan")
    b = Kit(arts)
    g = m["galv"]
    out = [
        kit.block("fanplate", x0, x0 + 1.2, y0 - 12, y1, z0 + 14, z1 - 10, g),
        kit.block("fanplate", x0 - 12, x0 + 1, y0 - 13, y0 - 11.8, z0, z1, g),
    ]
    out += [kit.block("fanplate", x0 - 12, x0 + 1, y0 - 13, y0 + 5, z, z + 1.2, g) for z in (z0, z1)]
    for i, c in enumerate(("wred", "wyellow", "sblack")):
        b.at().lead(
            [
                (x0 + 2, y1 - 6, z1 - 16 + i),
                (x0 - 3, y1 + 6, z1 - 6 + 2 * i),
                (x0 + 6, y1 + 12, z1 + 8 + 2 * i),
                (x0 + 60, y1 + 6, z1 + 12 + i),
            ],
            0.8,
            c,
            5,
            5,
        )
    return [*out, k.make("bits_fanm", m["inside"]), b.make("bits_fanmb", m["inside"])]


def card_fan(m, arts):
    """Blue holder with the fan of the cards; the loudspeaker sits on its front face."""
    x0, x1, y0, y1, z0, z1 = ly.PCIFAN
    k = Kit(arts, ((x0 + x1) / 2, y0, (z0 + z1) / 2), ((-1, 0, 0), (0, 0, 1), (0, 1, 0)))
    out = []
    # round tube of the holder with its flange
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    b = m["blue"]
    out.append(kit.sheet("cfan", kit.rect(x0, x1, z0, z1, 3), [kit.disc(cx, cz, 39.0, 32)], y1 - 3.0, y1, b, back=True))
    out.append(
        kit.turned(
            "cfantube", [(41.0, y1 - 2), (41.0, y0 + 2), (39.0, y0 + 2), (39.0, y1 - 2)], b, cx, cz, 32, False, False
        )
    )
    for i in range(7):  # guides that hold the front ends of the cards
        z = 415.0 - 20.32 * i + 4
        if z0 < z < z1:
            out.append(kit.block("cfanguide", x0 + 4, x0 + 30, y1, y1 + 12, z - 1.2, z + 1.2, b))
    k.at().fan(76, 25, 36.5, 15, 7, 0, 5.0, "fan")
    k.at(0, 0, -1.0, 0, 0, 180).tube(
        [(38.0, 0), (38.0, 4.0), (35.0, 5.0), (31.0, 3.6), (12.0, -4.0), (11.0, -2.0), (0.5, 0.6)], "cone", "z", 32
    )
    ob = k.make("bits_cfan", m["inside"])
    for v in ob.data.vertices:  # the frame of this fan is hidden in the round tube
        r = math.hypot(v.co.x - cx, v.co.z - cz)
        if r > 38.8:
            v.co.x, v.co.z = cx + (v.co.x - cx) * 38.8 / r, cz + (v.co.z - cz) * 38.8 / r
    return [*out, ob]


def retainer(m, arts):
    """Blue bar that holds the edges of the cards, with its two PULL tabs."""
    b = m["blue"]
    y, x = 322.0, -34.0
    out = [kit.block("retainer", x, x + 16, y + s * 9.5 - 1, y + s * 9.5 + 1, 306, 437, b) for s in (-1, 1)]
    out.append(kit.block("retainer", x + 14, x + 16, y - 9, y + 9, 306, 437, b))
    out += [kit.block("retainer", x, x + 14, y - 9, y + 9, 307 + 20.3 * i, 308.6 + 20.3 * i, b) for i in range(7)]
    k = Kit(arts)
    for s in (-1, 1):
        out.append(
            kit.block(
                "retainer", x - 6, x - 3.6, y + (9 if s > 0 else -36), y + (36 if s > 0 else -9), 418, 437, b, 0.6
            )
        )
        pic(k, "pull", (x - 6.08, y + s * 23, 427.5), MY, Z, 25, 17)
        out.append(kit.block("retainer", x - 6, x + 2, y + s * 9.5 - 1.2, y + s * 9.5 + 1.2, 414, 437, b))
    for i in range(6):
        for s in (-1, 1):
            bx(k, x + 12, x + 26, y + s * 12 - 2.4, y + s * 12 + 2.4, 312 + 20.3 * i, 323 + 20.3 * i, "sblack")
        bx(k, x + 13.8, x + 14, y - 2.5, y + 2.5, 316 + 20.3 * i, 318 + 20.3 * i, "dark")
        bx(k, x + 13.8, x + 14, y - 1, y + 1, 314 + 20.3 * i, 320 + 20.3 * i, "dark")
    return [*out, k.make("bits_ret", m["inside"])]


def divider(m, arts):
    """Bent sheet between the cards and the processor: level from the rear, then rising to the drive cage."""
    z = ly.DIVIDER
    k = Kit(arts)
    g = m["galv"]
    line = [(452.0, z), (293.0, z), (246.0, 351.0), (197.0, 351.0)]
    out = []
    for (a, b), (c, d) in zip(line, line[1:], strict=False):
        out.append(
            kit.sheet(
                "divider",
                [(a, b), (a, b - 1.2), (c, d - 1.2), (c, d)],
                [],
                -106.0,
                84.0,
                g,
                axis="x",
                back=True,
                rim=True,
            )
        )
        out.append(
            kit.sheet("divider", [(a, b), (a, b - 11), (c, d - 11), (c, d)], [], -106.0, -105.0, g, axis="x", back=True)
        )
    bx(k, -107, -104, 318, 342, z - 13, z - 9, "plast")
    bx(k, -108, -84, 310, 338, z - 22, z - 1.2, "cream")
    return [*out, k.make("bits_div", m["inside"])]


def display(m, arts):
    """Behind the display and the power button: blue holder, green board, gold frame, plug of its cable."""
    k = Kit(arts)
    g = lay.LCD
    x0, x1 = -104.0, g[1] + 6
    out = [kit.block("holder", x0, x1, 17.0, 19.6, 366, 398, m["blue"], 0.6)]
    bx(k, g[0] - 3, g[1] + 3, 12.0, 14.0, 368, 397, "pcbg")
    bx(k, g[0] - 1, g[1] + 1, 8.0, 12.0, 371, 394, "lcdgold")
    bx(k, x0 + 3, g[0] - 6, 8.0, 16.0, 372, 392, "wblue")
    bx(k, 18, 24, 12.0, 26.0, 372, 414, "sblack")
    k.at().twist([(g[1] - 1, 15, 386), (4, 17, 390), (14, 18, 393), (20, 17, 394)], [Z, Z, Z, Z], 26, "ribbon")
    return [*out, k.make("bits_lcd", m["inside"])]


__all__ = ["FLAT"]
