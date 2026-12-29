"""Rear of the rx2660 after one photo squared up over a millimetre grid (SCALED), depths of the recesses from the DL380 G5 drawings.
Left as seen from behind is +x; the measured places `u` count from the middle to the right as seen from behind, so x = -u."""

import geo
import ports

from machines.dl380g9_live import tag
from machines.rx2660_art import FILM_U
from machines.rx2660_kit import (
    B,
    BACK,
    LOW,
    STEP,
    block,
    disc,
    hexagon,
    ink,
    paint,
    pic,
    pill,
    rect,
    screw,
    sheet,
    turned,
)
from machines.rx2660_live import lens

IO = (-186.0, -94.0)  # opening of the I/O cage
DEEP = 23.0  # how far the slot covers stand back
SOCK = 14.2  # height of the lower sockets
AUX, VGA, USB, CONSOLE, MPLAN, RESET, UID = 28.4, 73.6, 106.6, 140.0, 167.0, 192.6, 203.0
PSU = ((31.0, 119.0), (122.0, 209.6))
BAY = (30.0, 211.0, 27.2, 79.8)
TOP = 80.4


def U(u0, u1, z0, z1, r=0.0, seg=2):
    return rect(-u1, -u0, z0, z1, r, seg)


def box(name, u0, u1, y0, y1, z0, z1, mat, r=0.0):
    return block(name, -u1, -u0, y0, y1, z0, z1, mat, r)


def rear(m, arts, by):
    wall(m, arts, by["case"])
    corner(m, arts, by["case"])
    slots(m, arts, by["cage"])
    card(m, arts, by["case"])
    sockets(m, arts, by["ports"])
    filler(m, by["blank"])
    supply(m, arts, by["psu"])
    by["fill"].append(block("fill_rear", -LOW + 3, 80, B - 70, B - 69, 2, 84, m["dark"]))
    by["fill"].append(block("fill_rear", 80, LOW - 3, B - 70, B - 69, 2, 84, m["dark"]))


def wall(m, arts, p):
    """The plate from the network sockets to the right-hand edge, with every opening in it."""
    g = m["galvrear"]
    holes = [U(-67.0, -48.6, 8.8, 36.4), U(-39.6, -8.8, 9.0, 78.6), U(*BAY)]
    holes += [ports.at(ports.dshape(18.6, 10.0, 2.0), -u, SOCK) for u in (AUX, VGA, CONSOLE)]
    holes += [
        U(99.6, 113.6, 8.6, 25.0, 0.4),
        U(MPLAN - 7.2, MPLAN + 7.2, 8.8, 22.6, 0.3),
        disc(-RESET, 14.0, 2.4, 14),
        disc(-UID, 15.4, 3.6, 20),
    ]
    holes += [disc(-u, z, 1.4, 10) for u in (180.4, 186.0) for z in (12.0, 17.0)]
    # hexagons of the strip between card slot and label
    for i, u in enumerate((-4.6, 1.2, 7.0, 12.8)):
        for j in range(11):
            z = 13.0 + 6.2 * j + (3.1 if i % 2 else 0)
            if (u > 11 and z < 64) or (i == 0 and (abs(z - 65) < 5 or abs(z - 39) < 5)):
                continue
            holes.append(hexagon(-u, z, 5.0, 4.7))
    p.append(sheet("rearwall", U(-68.0, 213.4, 0.4, TOP), holes, B, B - 1.2, g))
    p.append(box("perfb", -7, 29.4, B - 9, B - 8, 8, 79, m["dark"]))
    for z in (65.0, 39.0):
        p += screw(m, arts, 3.4 + 0.6, z, B, 2.9, 1.7)
    p.append(pic(m, arts, "slabpower", -28.6, -15.4, 20.4, 62.0, B + 0.12, BACK))
    mid = (FILM_U[0] + FILM_U[1]) / 2
    for n, a, b in (("band1", FILM_U[0], mid), ("band2", mid, FILM_U[1])):
        p.append(pic(m, arts, n, -b, -a, 0.5, 8.4, B + 0.1, BACK))
    # walls of the supply bays
    for u in (BAY[0] - 0.6, 120.6, BAY[1] + 0.6):
        p.append(box("baywall", u - 0.5, u + 0.5, B - 90, B - 1, 27, 80, g))
    p.append(box("bayfloor", BAY[0], BAY[1], B - 90, B - 1, 26.2, 27.2, g))


def corner(m, arts, p):
    """Both rear corners: on the left the plate with the tool clipped to it, on the right the narrow flange."""
    g, k = m["galvrear"], m["black"]
    out = [(186, 0.4), (LOW, 0.4), (LOW, STEP), (221.6, STEP), (221.6, 70.4), (219.6, 72), (219.6, TOP), (186, TOP)]
    p.append(sheet("corner", out, [disc(213.4, 46, 1.3, 10), rect(214.6, 217.2, 74.4, 78.4)], B, B - 1.2, g))
    p.append(
        sheet(
            "corner",
            [
                (-LOW, 0.4),
                (-213.2, 0.4),
                (-213.2, TOP),
                (-219.6, TOP),
                (-219.6, 70),
                (-221.6, 68),
                (-221.6, STEP),
                (-LOW, STEP),
            ],
            [],
            B,
            B - 1.2,
            g,
        )
    )
    p.append(turned("pin", [(1.8, B - 1), (1.8, B + 3.4), (1.3, B + 4)], m["steel"], -217.4, 45, 10))
    # Torx key: long arm down the plate, short arm bent over its top, in a black sleeve
    path = [
        (214.0, B + 4.4, 67.0),
        (208.0, B + 4.4, 67.8),
        (203.0, B + 4.4, 65.4),
        (201.0, B + 4.4, 60.0),
        (201.0, B + 4.4, 40.0),
        (201.4, B + 4.4, 4.0),
    ]
    p.append(geo.tube("torxkey", path, 2.9, k, 10, 5))
    p.append(block("sleeve", 197.0, 205.6, B, B + 8.2, 43, 60, k, 1.6, 3))
    p.append(block("sleeve", 197.6, 205.4, B, B + 8.0, 3.0, 11, k, 1.6, 3))
    p += screw(m, arts, 200.2, 66.8, B + 7.0, 1.7, 0.8, 10)
    # foot of the I/O cage: a row of six square holes
    holes = [U(-184.0 + 12.7 * i, -174.0 + 12.7 * i, 3.0, 8.6) for i in range(6)]
    p.append(sheet("cagefoot", U(IO[0], -68, 0.4, 11.4), holes, B, B - 1.2, g))
    p.append(box("footb", IO[0], -106, B - 9, B - 8, 1.6, 11, m["dark"]))


def slots(m, arts, p):
    """The I/O cage: three slot covers set back, bars with square holes between them, the perforated sill, the numbered bracket."""
    g, dark, y = m["galvrear"], m["dark"], B - DEEP
    a, b = IO
    for z in (72.5, 49.0, 26.5):
        p.append(box("slotc", a + 5, b, y - 2, y - 1, z - 9.0, z + 9.0, g))
        p.append(box("sfold", a + 5.4, a + 6.4, y - 1, y - 0.2, z - 8.6, z + 8.6, g))
    offs = (6, 25.5, 35, 44.5, 64.5, 74)  # holes of a bar; two spring clips stand between them
    for z in (60.6, 37.6):
        hs = [U(a + 5 + q, a + 5 + q + 7.2, z - 1.4, z + 1.4) for q in offs]
        p.append(sheet("bar", U(a + 4, b, z - 3.0, z + 3.0), hs, y + 1.2, y, g))
        p.append(box("barb", a + 5, b - 0.5, y - 0.9, y - 0.8, z - 2.6, z + 2.6, dark))
        for q in (19.4, 58.4):
            p.append(pill("clip", -(a + 5 + q + 4.4), -(a + 5 + q), z - 1.0, z + 1.0, y + 1.2, 0.8, m["steel"], 3))
    # walls and roof of the recess, and the sill with its hexagons on which the brackets end
    p.append(box("cagew", a, a + 0.9, y, B - 0.4, 11.4, TOP, g))
    p.append(box("cagew", b - 0.9, b, y, B - 0.4, 11.4, TOP, g))
    p.append(box("cagew", a, b, y, B - 0.4, 81.4, 82.2, g))
    holes = []
    for i in range(12):
        for j in range(3):
            yy = y + 5.2 + 6.0 * j + (3.0 if i % 2 else 0)
            if yy < B - 3.4:
                holes.append([(px, py) for px, py in hexagon(-(a + 12 + 6.4 * i), yy, 6.0, 5.4)])
    p.append(sheet("sill", [(-b, y - 1), (-a, y - 1), (-a, B), (-b, B)], holes, 17.0, 16.0, g, "z", back=True))
    p.append(box("sillb", a + 1, b - 1, y, B - 2, 12.0, 12.4, dark))
    p.append(box("silllip", a + 6, b - 4, B - 1.2, B + 0.3, 11.4, 17.0, g, 0.3))
    # bracket with the numbers, one screw in its upper corner
    p.append(sheet("bracket", U(b, -68.6, 11.6, TOP), [], B + 0.9, B - 0.6, g))
    p.append(pic(m, arts, "slab123", 74.0, 92.0, 13.6, 65.6, B + 1.02, BACK))
    p += screw(m, arts, 87.4, 73.2, B + 0.9, 3.2, 1.9)
    p.append(ink(m, arts, "dimple", 5.6, (77.4, B + 1.0, 72.6), BACK))


def card(m, arts, p):
    """Place of the core I/O card: punched plate over the network sockets, tall blank cover beside it."""
    g, dark = m["galvrear"], m["dark"]
    holes = [
        hexagon(55.8 - 0 + 6.6 * i, 45.2 + 6.4 * j + (3.2 if i % 2 else 0), 5.0, 4.7)
        for i in range(-1, 3)
        for j in range(4)
    ]
    p.append(
        sheet(
            "lanhex",
            U(-67.2, -42.4, 39.6, 72.4),
            [h for h in holes if all(43.4 < q[0] < 66.4 and q[1] < 71.8 for q in h)],
            B + 1.0,
            B,
            g,
        )
    )
    p.append(box("lanhexb", -66.4, -43, B + 0.05, B + 0.12, 40, 72, dark))
    p.append(box("lanlip", -67.6, -42.0, B - 0.2, B + 5.0, 38.0, 39.4, g, 0.3))
    p.append(box("lanlip", -67.6, -42.0, B - 0.2, B + 2.0, 72.4, 73.4, g, 0.3))
    y = B - 4.0
    ovals = [geo.rrect(2.2, 6.0, 1.1, 2, -u, z) for u in (-37.0, -11.6) for z in (15.5, 26, 36.5, 47, 57.5, 68)]
    p.append(sheet("blankslot", U(-39.8, -8.6, 8.8, 78.8), ovals, y, y - 1, g))
    p.append(box("blankb", -39, -9, y - 6, y - 5, 9, 78, dark))
    p.append(box("blankc", -31.4, -16.6, y, y + 1.4, 17.4, 73.2, g, 0.5))
    p.append(box("blankt", -29.4, -18.6, y + 1.3, y + 3.0, 72.6, 74.4, m["steel"], 0.4))
    p.append(box("blankt", -29.4, -18.6, y + 0.4, y + 3.6, 14.4, 16.6, m["steel"], 0.4))
    p.append(box("blankt", -30.8, -17.2, y, y + 2.2, 10.0, 12.2, g, 0.4))


def rj(m, arts, u, z, y, w=12.0, h=8.2, up=True):
    """Lined RJ-45 opening: (outline, inner parts); the latch slot on the upper side when `up`."""
    s = 1 if up else -1
    x = -u
    pts = [
        (-w / 2, -h / 2),
        (w / 2, -h / 2),
        (w / 2, h / 2 - 1.6),
        (3.1, h / 2 - 1.6),
        (3.1, h / 2),
        (-3.1, h / 2),
        (-3.1, h / 2 - 1.6),
        (-w / 2, h / 2 - 1.6),
    ]
    out = [(x + a, z + s * b) for a, b in pts]
    p = [ports.plate("jhole", rect(x - w / 2, x + w / 2, z - h / 2, z + h / 2), 0, 0, y - 8.6, m["dark"])]
    p.append(
        geo.decal(
            "d_wires",
            8.4,
            5.0,
            (x, y - 5.0, z - s * (h / 2 - 1.8)),
            BACK,
            (0, -0.75, 0.66 * s),
            m["decal"],
            arts["wires"][0],
        )
    )
    return out, p


def sockets(m, arts, p):
    g, steel, dark = m["galvrear"], m["steel"], m["dark"]
    # two network sockets one over the other in one shell
    outs = []
    for z, up in ((28.6, True), (16.4, False)):
        o, inner = rj(m, arts, -57.8, z, B + 1.6, up=up)
        outs.append(o)
        p += inner
    p.append(sheet("rjshell", U(-66.8, -48.8, 9.0, 36.2, 0.3), outs, B + 1.6, B - 7.4, steel, inner=dark))
    for u in (AUX, CONSOLE, VGA):
        flange = [ports.at(ports.dshape(18.6, 10.0, 2.0), -u, SOCK)]
        p.append(
            sheet("dflange", rect(-u - 15.6, -u + 15.6, SOCK - 5.7, SOCK + 5.7, 5.4, 5), flange, B + 0.8, B, steel)
        )
        p += ports.dsub(m, arts, 9, -u, SOCK, B + 0.6, None if u != VGA else "vga", male=u != VGA)
    # USB pair
    p.append(
        sheet(
            "ushell",
            U(99.8, 113.4, 8.8, 24.8, 0.3),
            [U(100.6, 112.6, z - 2.4, z + 2.4) for z in (20.6, 12.6)],
            B + 1.2,
            B - 9,
            steel,
            inner=dark,
        )
    )
    p.append(box("ufloor", 100, 113.2, B - 9.4, B - 9, 9, 24.6, dark))
    for z in (20.6, 12.6):
        p.append(paint(box("tongue", 101.2, 112.0, B - 9, B - 0.2, z + 0.1, z + 1.7, None, 0.2), m, arts, "tongue"))
        for i in range(4):
            u = 103.0 + 2.4 * i
            p.append(paint(box("pin", u - 0.5, u + 0.5, B - 8, B - 0.8, z - 0.15, z + 0.1, None), m, arts, "gold"))
    # management network
    o, inner = rj(m, arts, MPLAN, 15.4, B + 0.8)
    p += inner
    p.append(sheet("rjshell", U(MPLAN - 7.0, MPLAN + 7.0, 9.0, 22.4, 0.3), [o], B + 0.8, B - 8, steel, inner=dark))
    for (u, z), n in zip(
        ((180.4, 17.0), (186.0, 17.0), (180.4, 12.0), (186.0, 12.0)),
        ("mp_link", "mp_active", "mp_power", "mp_beat"),
        strict=True,
    ):
        p += lens(m, arts, f"lamp_{n}", -u, z, B - 0.5, 1.35, "offdark", 10, 1)
    p.append(turned("reset", [(2.3, B - 1), (2.3, B - 0.6), (0.4, B - 2.2)], m["black"], -RESET, 14.0, 14))
    p.append(
        turned(
            "uidrim",
            [(3.5, B - 1), (3.5, B + 0.7), (3.0, B + 1.0), (2.8, B + 0.2)],
            steel,
            -UID,
            15.4,
            20,
            False,
            False,
        )
    )
    p += lens(m, arts, "lamp_uid_rear", -UID, 15.4, B + 0.5, 2.8, "led", 18, 1)
    p.append(box("sockb", 14, 212, B - 13, B - 12, 1.5, 26, dark))
    return g


def filler(m, p):
    """Plate that closes the second supply's bay, with two finger holes and the notches of its springs."""
    (u0, u1), y = PSU[0], B - 1.0
    e, lo, hi = [], 28.4, 79.0
    for u, d in ((u0, 0), (52, 0), (53, -2), (62, -2), (63, 0), (89, 0), (90, -2), (99, -2), (100, 0), (u1, 0)):
        e.append((-u, hi + d))
    for u, d in ((u1, 0), (104, 0), (103, 2), (91, 2), (90, 0), (66, 0), (65, 2), (54, 2), (53, 0), (u0, 0)):
        e.append((-u, lo + d))
    holes = [disc(-u, 52.6, 9.8, 30) for u in (53.4, 100.0)]
    p.append(sheet("psblank", e, holes, y, y - 1.4, m["steel"]))
    for u in (53.4, 100.0):
        lip = [(disc(-u, 52.6, r, 30), y + q) for r, q in ((11.0, -0.05), (10.6, 0.5), (10.1, 0.5), (9.8, -0.1))]
        p.append(ports.turned("lip", lip, m["steel"]))
    p.append(box("psback", u0 - 1, u1 + 1.5, y - 19, y - 18, 27, 80, m["dark"]))


def supply(m, arts, p):
    """Supply AD254A: punched face, inlet at the top right, black pull handle on two screwed feet, maroon release."""
    (u0, u1), y, g, k = PSU[1], B - 0.6, m["galvrear"], m["black"]
    lo, hi = 28.4, 79.2
    inlet = U(176.4, 199.6, 51.0, 72.6)
    holes = [inlet]
    for i in range(17):
        u = u0 + 5.4 + 4.9 * i
        for j in range(9):
            z = 33.6 + 5.4 * j + (2.7 if i % 2 else 0)
            foot = abs(u - 160) < 7.6 and (z > 68 or z < 41)
            if z > 76.4 or foot or (u > 168 and z > 47.6) or 164 < u < 173 or u > u1 - 3.4:
                continue
            holes.append(hexagon(-u, z, 4.7, 4.4))
    p.append(sheet("psface", U(u0, u1, lo, hi, 0.5), holes, y, y - 1.2, g))
    p.append(box("pswell", u0 + 0.6, u1 - 0.6, y - 16, y - 15, lo + 0.5, hi - 0.5, m["dark"]))
    for a, b, c, d in ((u0, u1, lo, lo + 0.9), (u0, u1, hi - 0.9, hi), (u0, u0 + 0.9, lo, hi), (u1 - 0.9, u1, lo, hi)):
        p.append(box("psbody", a, b, y - 60, y - 1.2, c, d, g))
    # inlet C14, earth below
    o = ports.at(ports.iec_outline(24.0, 16.4, 4.4), -188.0, 61.8)
    p.append(
        sheet(
            "inlet",
            U(176.6, 199.4, 51.2, 72.4, 0.8),
            [[(max(min(a, -177.6), -198.4), b) for a, b in o]],
            y + 1.8,
            y - 13,
            k,
            inner=m["dark"],
        )
    )
    p.append(box("inletb", 177, 199, y - 14, y - 13, 51.4, 72.2, k))
    for du, z in ((-6.4, 63.4), (6.4, 63.4), (0, 58.6)):
        p.append(box("blade", 188 + du - 0.9, 188 + du + 0.9, y - 13, y - 1.0, z - 2.0, z + 2.0, m["steel"], 0.4))
    # handle
    y1 = y + 25.0
    bow = [
        (y, 73.6),
        (y1 - 9, 73.6),
        (y1 - 3, 71.2),
        (y1, 66.0),
        (y1, 41.6),
        (y1 - 3, 36.4),
        (y1 - 9, 34.0),
        (y, 34.0),
        (y, 40.6),
        (y1 - 11.4, 40.6),
        (y1 - 8, 43.6),
        (y1 - 8, 64.0),
        (y1 - 11.4, 67.0),
        (y, 67.0),
    ]
    h = geo.prism("handle", bow, "x", -173.0, -165.0, k)
    geo.bevel(h, 1.2, 2, 30)
    p.append(h)
    for z in (74.6, 35.0):
        p.append(box("hfoot", 151.6, 166.0, y - 0.1, y + 1.2, z - 4.6, min(z + 4.6, 79.0), m["steel"], 0.3))
        p += screw(m, arts, -157.4, z, y + 1.2, 3.3, 3.4, 14, head="cross")
    # release: bent spring with the maroon cap, warning sign beside it
    prof = [
        (y, 77.8),
        (y + 7.5, 77.8),
        (y + 9.4, 76.0),
        (y + 9.4, 66.4),
        (y + 8.6, 66.4),
        (y + 8.6, 75.4),
        (y + 7.0, 76.8),
        (y, 76.8),
    ]
    p.append(geo.prism("spring", prof, "x", -205.6, -190.4, m["steel"]))
    cap = block("latch", -206.8, -189.2, y + 7.6, y + 27.0, 62.6, 66.8, None, 1.2, 2)
    p.append(paint(cap, m, arts, "maroon"))
    p.append(pic(m, arts, "hot", -186.0, -180.4, 73.6, 78.2, y + 0.1, BACK))


__all__ = ["AUX", "CONSOLE", "MPLAN", "PSU", "SOCK", "USB", "VGA", "rear", "tag"]
