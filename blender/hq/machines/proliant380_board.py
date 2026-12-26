"""System board of the first ProLiant DL380 and what is plugged into it: processor, power module, memory, riser, array card, battery.
Places come from proliant380_layout.py; heights without a source are estimates (proliant380.sources.md, "Inside").
"""

import math

from machines import dl380g9_kit as kit
from machines import gateway_boards
from machines import proliant380_layout as lay
from machines.dc5800_units import bx, pic

ZB = lay.ZB
FLAT = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
TO_RIGHT = ((0, 0, 1), (1, 0, 0), (0, 1, 0))  # a to the rear, h up, parts to the right
TO_LEFT = ((0, 0, -1), (-1, 0, 0), (0, 1, 0))  # a to the front, h up, parts to the left
TO_FRONT = ((1, 0, 0), (0, 0, -1), (0, 1, 0))  # a to the right, h up, parts to the front
TO_REAR = ((-1, 0, 0), (0, 0, 1), (0, 1, 0))  # a to the left, h up, parts to the rear


def Kit(arts, at=(0, 0, 0), rows=FLAT):
    return gateway_boards.Kit({"gwin": arts["xt"]}, (at, rows))


def along(k, name, x, y0, y1, z, w):
    """Print of a slot that runs to the rear, seen from above."""
    pic(k, name, (x, (y0 + y1) / 2, z), (0, 1, 0), (-1, 0, 0), y1 - y0, w)


def chips(k):
    for px, py, a, b, t, name in lay.CHIPS:
        x, y = lay.spot(px, py)
        w, h = b / lay.K, a / lay.K
        z = 0.2
        if any((px, py) == q[:2] for q in lay.CARRIERS):
            z = 1.6
        if name == "blankchip":
            name = f"chip{round(b / 40)}{round(a / 40)}"
        if name == "rom":
            k.at(x, y, 0).box(w + 3, h + 3, 3.2, "sblack")
        k.at(x, y, 0).box(w, h, t, "chip", z=z, top=name, taper=0.3)
    for px, py, a, b in lay.CARRIERS:
        k.at(*lay.spot(px, py), 0).box(b / lay.K, a / lay.K, 1.1, "carrier", z=0.6)


def discretes(k):
    for x, y, a, b, c in lay.scatter():
        if a * b > 2:
            k.at(x, y, 0).box(a, b, 0.9 if c == "tan" else 1.2, c)
    for p in lay.TANTS:
        k.at(*lay.spot(*p), 0).box(5.6, 3.4, 2.6, "tant", z=0.1, taper=0.2)
    for p in lay.CANS:
        k.at(*lay.spot(*p), 0).can(10.0, 21.0, "violet")
    for px, py, a, b in lay.SWITCHES:
        x, y = lay.spot(px, py)
        w, h = b / lay.K, a / lay.K
        k.at(x, y, 0).box(w, h, 3.4, "sblack", z=0.2)
        n = 8 if h > w else 4
        for i in range(6):
            q = (i - 2.5) * max(w, h) / 6.4
            k.at(*((x, y + q) if h >= w else (x + q, y)), 3.6).box(1.3, 1.3, 0.5, "white")
        assert n
    x, y = lay.spot(*lay.BUZZER)
    k.at(x, y, 0).tube([(6.4, 0.2), (6.4, 6.6), (5.8, 7.2), (1.0, 7.2), (1.0, 6.0)], "sblack", "z", 20)
    x, y = lay.spot(630, 1072)  # white frame of a small socket
    for dx, dy, w, h in ((-7, 0, 1.6, 15.6), (7, 0, 1.6, 15.6), (0, 7, 12.4, 1.6), (0, -7, 12.4, 1.6)):
        k.at(x + dx, y + dy, 0).box(w, h, 4.2, "white", z=0.1)
    k.at(x, y, 0).box(8, 8, 2.4, "chip", z=0.1)


def shroud(k, px, py, long, h=9.0, wide=8.8, col="sblack"):
    """Boxed header with two rows of pins, along x."""
    x, y = lay.spot(px, py)
    w = long / lay.K
    for q in (-1, 1):
        k.at(x, y + q * (wide / 2 - 0.7), 0).box(w, 1.4, h, col, z=0.2)
        k.at(x + q * (w / 2 - 0.8), y, 0).box(1.6, wide - 2.8, h, col, z=0.2)
    k.at(x, y, 0).box(w - 3.2, wide - 2.8, 1.6, col, z=0.2)
    n = round(w / 2.54) - 2
    for i in range(n):
        for q in (-1.27, 1.27):
            k.at(x + (i - (n - 1) / 2) * 2.54, y + q, 1.8).box(0.64, 0.64, 5.4, "gilt")


def connectors(k):
    for q in lay.HEADERS:
        shroud(k, *q)
    x, y = lay.spot(*lay.SWITCH_HEADER[:2])
    k.at(x, y, 0).box(lay.SWITCH_HEADER[3] / lay.K, lay.SWITCH_HEADER[2] / lay.K, 8.6, "sblack", z=0.2)
    for i in range(6):
        for s in (-1, 1):
            k.at(x + 1.27 * s, y + (i - 2.5) * 2.6, 8.8).box(1.3, 1.3, 0.05, "dark")
    for px, py, a, b, col in lay.POWER:
        x, y = lay.spot(px, py)
        w, h = b / lay.K, a / lay.K
        k.at(x, y, 0).box(w, h, 12.6 if col == "ivory" else 8.8, col, z=0.2)
        n, m = max(2, round(w / 4.4)), 2
        for i in range(n):
            for j in range(m):
                k.at(x + (i - (n - 1) / 2) * w / n, y + (j - 0.5) * h / m, 12.8 if col == "ivory" else 9.0).box(
                    2.6, 2.6, 0.05, "ivoryd" if col == "ivory" else "dark"
                )
    for p in lay.SCSI:  # right-angle sockets that open to the server's right side
        x, y = lay.spot(*p)
        k.at().poly_bar((x - 1.5, y - 25.8, 0.2), (x - 1.5, y + 25.8, 0.2), 15, 9.6, "black")
        pic(k, "scsi", (x - 5.0, y, 9.86), (0, 1, 0), (-1, 0, 0), 48, 7.4)
        k.at(x + 7.5, y, 0).box(4.0, 54.0, 10.4, "sblack", z=0.0)
        k.at(x + 9.55, y, 2.6).box(0.1, 46, 5.0, "dark")
    x, y = lay.spot(*lay.BATTERY)
    k.at(x, y, 0).tube([(14.2, 0.2), (14.2, 2.0), (13.0, 2.0)], "sblack", "z", 24)
    for s in (-1, 1):
        k.at(x + s * 14.6, y, 0).box(6.0, 6.6, 2.4 if s < 0 else 7.0, "tin", z=0.2)


def slots(k):
    """Memory sockets, processor slots with their posts, module slots, riser slot."""
    a, b = lay.DIMM_Y
    for x in lay.DIMMS:
        bx(k, x - 3.4, x + 3.4, a - 3, b + 3, 0.2, 9.6, "slot")
        along(k, "dimmslot", x, a, b, 9.66, 6.6)
        for y, s in ((a - 3, -1), (b + 3, 1)):
            bx(k, x - 3.0, x + 3.0, min(y, y + s * 4), max(y, y + s * 4), 0.2, 15.6, "slot")
            k.at().poly_bar((x, y + s * 3.6, 9.0), (x, y + s * 10.5, 12.0), 4.4, 5.0, "ivory")
    a, b = lay.CPU_Y
    for x in lay.CPU_X:
        bx(k, x - 5.0, x + 5.0, a, b, 0.2, 13.0, "slot")
        along(k, "slot1", x, a, b, 13.06, 10)
        for y, s in ((a, -1), (b, 1)):  # posts that guide the cartridge
            y0, y1 = min(y + s, y + s * 13), max(y + s, y + s * 13)
            bx(k, x - 11.5, x + 11.5, y0, y1, 0.2, 5.0, "slot")
            for q in (-1, 1):
                bx(k, x + q * 5.2 - 1.5, x + q * 5.2 + 1.5, y0 + 2, y1 - 2, 5.0, 50.0, "slot")
            z = y + s * 10.8
            bx(k, x - 5.2, x + 5.2, min(z, z + s * 2), max(z, z + s * 2), 5.0, 54.0, "slot")
            for q in (-1, 1):
                k.at(x + q * 9.0, y + s * 7, 5.0).tube([(2.3, 0), (2.3, 1.2), (1.3, 1.7)], "pin", "z", 10)
    a, b = lay.PPM_Y
    for x in lay.PPM_X:
        bx(k, x - 4.6, x + 4.6, a, b, 0.2, 11.0, "ivory")
        for i in range(24):
            for q in (-2.4, 2.4):
                k.at(x + q, a + 5.5 + 2.78 * i, 11.0).box(1.6, 1.3, 0.05, "ivoryd")
        for y, s in ((a, -1), (b, 1)):
            y0, y1 = min(y, y + s * 7), max(y, y + s * 7)
            for q in (-1, 1):
                bx(k, x + q * 4.2 - 1.6, x + q * 4.2 + 1.6, y0, y1, 0.2, 21.0, "ivory")
            bx(k, x - 3.2, x + 3.2, y1 - 2 if s > 0 else y0, y1 if s > 0 else y0 + 2, 0.2, 17.0, "ivory")
    a, b = lay.RISER_Y
    x = lay.RISER_X
    bx(k, x - 4.7, x + 4.7, a, b, 0.2, 15.0, "brown")
    along(k, "riserslot", x, a, b, 15.06, 9.4)


def bodies(k):
    """What the rear connectors look like from inside. The closed model has their faces."""
    from machines.proliant380_rear import SHIELD, SOCKETS

    top = SHIELD - 1.0
    for n, w, z, col, deep in (
        ("vga", 31, 13, "black", 20),
        ("par", 53, 13, "black", 20),
        ("com_a", 31, 29, "black", 22),
        ("net", 16, 14.6, "tin", 22),
        ("kb", 14.5, 27, "tin", 22),
    ):
        x = SOCKETS[n][0]
        k.at(x, top - deep / 2, 0).box(w - (0 if col == "tin" else 8), deep, z, col, z=0.2)
        if col != "tin":
            for s in (-1, 1):
                k.at(x + s * (w / 2 - 2), top - 5, 0).box(4, 10, z * 0.7, "tin", z=0.2)
    x = SOCKETS["scsi"][0]
    k.at(x, top - 9, 0).box(52, 18, 9.6, "black", z=0.2)
    pic(k, "scsi", (x, top - 14, 9.9), (1, 0, 0), (0, 1, 0), 50, 8)


def board(m, arts):
    k = Kit(arts, (0, 0, ZB))
    gateway_boards.sheet(k, "board", lay.OUTLINE, lay.BOX, "pcbe")
    chips(k)
    discretes(k)
    connectors(k)
    slots(k)
    bodies(k)
    x0, y1, x1, y0 = lay.CARD
    bx(k, x0 - 3, x0 + 3, y0 - 0.6, y1 - 0.6, 0.2, 5.0, "ivory")
    for y in (y0 + 1, y1 - 2):  # arms of the socket
        bx(k, x0 + 3, x0 + 24, y - 1, y + 1, 0.2, 5.0, "ivory")
    return [k.make("bits_board", m["inside"])]


# --- what is plugged in -----------------------------------------------------------------------------------


def processor(m, arts):
    """Pentium III cartridge in slot 1: black cover on the right, plate and pins of the heat sink on the left."""
    y = sum(lay.CPU_Y) / 2
    k = Kit(arts, (lay.CPU_X[0], y, ZB), TO_LEFT)
    bx(k, -62, 62, 2.5, 60, -0.8, 0.8, "pcbg")
    for i in range(48):
        for z in (0.82, -0.88):
            k.at(-59.9 + 2.55 * i, 6.5, z).box(1.8, 7.5, 0.06, "gilt")
    bx(k, -66, 66, 14.6, 64, -6.6, -0.9, "sblack")
    bx(k, -58, 58, 19, 59, -7.2, -6.6, "black")
    for s in (-1, 1):  # latches in the posts
        bx(k, s * 67.5 - 1.5, s * 67.5 + 1.5, 34, 52, -5.4, -1.4, "sblack")
    bx(k, -65, 65, 16, 80, 1.2, 4.4, "fin")
    for i in range(21):
        a = -57 + 5.2 * i + (5.0 if i > 5 else 0) + (5.0 if i > 14 else 0)
        mid = 5 < i < 15
        for j in range(13):
            h = 18.6 + 4.7 * j
            k.at(a, h, 4.4).box(1.3, 3.2, 21.5 if not mid else 20.0, "fin", taper=0.12)
    for a in (-28.4, 23.4):
        for h in (24, 68):
            k.at(a, h, 4.4).tube([(2.6, 0), (2.6, 0.9), (0.4, 0.9)], "find", "z", 12)
    return [k.make("bits_cpu", m["inside"])]


BIG = [(-37, 33), (-30, 39.5), (-20, 38.5), (-34, 20.5), (-23.5, 19.5), (-12.5, 19.5)]
LITTLE = [(24, 38), (19, 30.5), (28.5, 30.5), (19, 21), (28.5, 21)]


def module(m, arts):
    """Processor power module 1: lying capacitors, two wound cores, a cooling tab."""
    y = sum(lay.PPM_Y) / 2
    k = Kit(arts, (lay.PPM_X[0], y, ZB + 3.4), TO_LEFT)
    w, h = (74.0, 41.0)
    for a, name, s in ((0.8, "ppm", 1), (-0.8, "ppm_b", -1)):
        k.at().quad([(-w * s / 2, 0, a), (w * s / 2, 0, a), (w * s / 2, h, a), (-w * s / 2, h, a)], name)
    for p, a, b in ((-w / 2, 0.05, h), (w / 2, 0.05, h)):
        k.at(p, h / 2, -0.8).box(a, b, 1.6, "pcbe")
    k.at(0, h, -0.8).box(w, 0.05, 1.6, "pcbe")
    f = w / 82
    for a, u in BIG:
        k.at(a * f, u, 0.8).can(8.8, 20.0, "cap", z=0.2)
    for a, u in LITTLE:
        k.at(a * f, u, 0.8).can(7.4, 14.0, "cap", z=0.2)
    core(k, -5.5 * f, 33.0, 6.8)
    core(k, 36 * f, 26.0, 5.2)
    k.at(8 * f, 18, 0.8).box(9, 13, 2.4, "chip")
    k.at(33 * f, 37, 0.8).box(9, 6.5, 12, "tin")
    return [k.make("bits_ppm", m["inside"])]


def core(k, a, u, r, n=14):
    """Wound ring core lying flat on its module."""
    k.at(a, u, 0.8)
    k.tube([(r * 0.45, 1.2), (r * 0.92, 1.2), (r * 0.92, 7.0), (r * 0.45, 7.0)], "core", "z", 18)
    for i in range(n):
        t = 2 * math.pi * i / n
        if i % 7 == 0:
            continue
        c, s = math.cos(t), math.sin(t)
        k.wire(
            [
                (c * r * 0.42, s * r * 0.42, 7.3),
                (c * r * 0.95, s * r * 0.95, 7.4),
                (c * r, s * r, 6.6),
                (c * r, s * r, 1.0),
            ],
            0.75,
            "copper",
            4,
        )


def memory(m, arts):
    """One registered 128 MB module in socket 1."""
    k = Kit(arts, (lay.FITTED, sum(lay.DIMM_Y) / 2, ZB + 3.0), TO_RIGHT)
    w, h = 133.35 / 2, 38.1
    for a, name, s in ((0.6, "dimm", 1), (-0.6, "dimm_b", -1)):
        k.at().quad([(-w * s, 0, a), (w * s, 0, a), (w * s, h, a), (-w * s, h, a)], name)
        for i in range(9):
            q = (i - 4) * 13.6 + (3 if i > 4 else -3 if i < 4 else 0)
            k.at(q, 21, 0.6 if s > 0 else -1.75).box(9.6, 21, 1.15, "chip", floor=True)
    for p in (-w, w):
        k.at(p, h / 2, -0.6).box(0.05, h, 1.2, "pcbe")
    k.at(0, h, -0.6).box(2 * w, 0.05, 1.2, "pcbe")
    return [k.make("bits_ram", m["inside"])]


def riser(m, arts):
    """Riser board with its four slots, hanging on the brace that runs from the front to the rear."""
    k = Kit(arts, (lay.RISER_X, 0, 0), TO_RIGHT)
    gateway_boards.sheet(k, "riser", lay.RISER, (326.0, 11.0, 514.0, 120.0), "pcbe")
    for i, z in enumerate(lay.SLOT_Z):
        y0, y1 = (402.0, 487.0) if i == 0 else (359.0, 487.0)
        name = "pci32" if i == 0 else "pci64"
        bx(k, y0, y1, z - 4.2, z + 4.2, 0.0, 11.0, "ivory")
        k.at((y0 + y1) / 2, z, 0).label(name, y1 - y0, 8.4, z=11.06)
    for y, z, a, b in (
        (497, 90, 9, 5),
        (505, 90, 9, 5),
        (495, 74, 9, 5),
        (505, 70, 13, 8),
        (497, 54, 5, 10),
        (506, 54, 5, 10),
        (343, 92, 11, 5),
        (343, 72, 11, 5),
    ):
        k.at(y, z, 0).box(b if a == 13 else a, a if a == 13 else b, 1.7, "chip", z=0.1)
    for y, z in ((492, 112), (353, 100), (490, 98), (424, 74), (353, 58), (344, 54), (491, 50), (493, 38), (493, 32)):
        k.at(y, z, 0).box(6.6, 4.4, 2.8, "sblack", z=0.1)
    g = m["galv"]
    out = [k.make("bits_riser", m["inside"])]
    x0, x1, y0, y1 = 75.0, 95.0, 8.0, 526.0
    out.append(kit.block("brace", x0, x1, y0, y1, 122.6, 124.0, g, 0.3))
    out.append(kit.block("brace", x0, x0 + 1.2, y0 + 24, y1 - 24, 115.0, 122.8, g))
    out.append(kit.block("brace", x0, lay.RISER_X - 1.7, 332, 508, 100.0, 101.2, g))
    out.append(kit.block("brace", x0, x0 + 1.2, 332, 508, 100.0, 116, g))
    s = Kit(arts)
    for y in (17.0, 519.6):  # captive screws
        s.at(85, y, 124.0).tube(
            [(6.4, 0), (6.4, 0.5), (5.2, 0.5), (5.2, 2.2), (4.4, 2.8), (2.0, 2.8), (2.0, 1.4)], "pin", "z", 18
        )
    return [*out, s.make("bits_riserscrews", m["inside"])]


def array_card(m, arts):
    """Memory card of the Integrated Smart Array Controller, flat over the board in its own socket."""
    x0, y1, x1, y0 = lay.CARD
    k = Kit(arts, (0, 0, ZB + 5.6))
    bx(k, x0 - 1.0, x1, y0 + 2, y1 - 3, 0, 1.1, "pcbe", top="card")
    for x, y, a, b in ((22, 13, 18, 10), (18, 51, 9, 20), (16, 31, 7, 9)):
        k.at(x0 + x, y0 + y, 1.1).box(a if b != 20 else 9, b, 1.8, "chip")
    return [k.make("bits_card", m["inside"])]


def battery(m, arts):
    k = Kit(arts, (*lay.spot(*lay.BATTERY), ZB))
    k.tube([(12.4, 2.4), (12.5, 3.0), (12.5, 4.8), (11.8, 5.4), (10.6, 5.4), (10.4, 5.6), (0.3, 5.6)], "tin", "z", 28)
    return [k.make("bits_battery", m["inside"])]
