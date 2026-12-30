"""System board of the rx2660 with what stands on it, its memory, the processor cage and the two Itanium 2 modules. Places come from
layout.py; heights and hidden sides are estimates (sources.md, "Inside")."""

from machines.gateway import boards as gateway_boards
from machines.rx2660 import layout as lay
from machines.dc5800.units import bx, pic
from machines.dl380g9.board import FACING_RIGHT, Kit
from machines.rx2660.kit import disc, rect, sheet

ZB = lay.ZB


def add(out, k):
    n = len(out.v)
    out.v += k.v
    out.f += [[n + i for i in f] for f in k.f]
    out.t += k.t


def discretes(k):
    for x, y, a, b, c in lay.small():
        if a * b > 2.4:
            k.at(x, y, 0).box(a, b, 0.9 if c == "tan" else 1.4, c)
    for x, y in lay.CANS:
        k.at(x, y, 0).box(8.4, 8.4, 1.0, "ink")
        k.tube([(4, 1.0), (4, 9.7), (3.5, 10)], "alu", "z", 12)
        k.box(7, 2.6, 0.05, "ink", y=2.2, z=10)
    for x, y in lay.BLACK:
        k.at(x, y, 0).tube([(4, 0), (4, 13.6), (3.4, 14, "steeld"), (0.3, 14)], "ink", "z", 12)
    for x, y in lay.TANTS:
        k.at(x, y, 0).box(7, 4.4, 3, "yframe", taper=0.3)
    for x, y, w, h, t, name in lay.CHIPS:
        k.at(x, y, 0)
        if name in ("sas", "pink", "ati", "nic", "bga"):
            k.box(w, h, 0.8, "pcbg", z=0.2)
            k.box(w - 1.4, h - 1.4, t - 0.8, "chip", z=1.0, top=name)
        else:
            k.box(w, h, t, "chip", z=0.2, top=name)
            for s in (-1, 1):
                k.box(w - 1, 1.6, 0.6, "pin", y=s * (h / 2 + 0.6))
                if name == "qfp":
                    k.box(1.6, h - 1, 0.6, "pin", x=s * (w / 2 + 0.6))


def connectors(k):
    for x, y in lay.DIMMS:
        k.at(x, y, 0, 90).box(136, 6, 8, "black", z=0.1, top="s:dimm")
        for s in (-1, 1):
            k.at(x, y + s * 68.6, 0).box(6.4, 5, 15, "black", z=0.1)
            k.box(4, 3.4, 9, "white", y=s * 0.4, z=15.1, taper=0.5)
    for x in lay.STRIPS:
        bx(k, x - 0.7, x + 0.7, -147, -72, 0.2, 27, "ribs")
    bx(k, lay.STRIPS[-1] - 1, lay.STRIPS[0] + 1, -110, -104, 0.2, 3, "ribs")
    x, y0, y1 = lay.RISER_SLOT
    k.at(x, (y0 + y1) / 2, 0, 90).box(y1 - y0, 8, 11, "black", z=0.1, top="s:riser")
    for x, y0, y1, _ in lay.SAS:
        k.at(x, (y0 + y1) / 2, 0, 90).box(y1 - y0, 10, 11, "black", z=0.1, top="s:sas")
    x, y0, y1 = lay.HEADER
    k.at(x, (y0 + y1) / 2, 0).box(6, y1 - y0, 9, "black", z=0.1)
    for x, y0, y1 in lay.CARD_SLOTS:
        k.at(x, (y0 + y1) / 2, 0, 90).box(y1 - y0, 7.6, 11, "black", z=0.1, top="s:card")
    for x, y in lay.LEVERS:  # blue guides of the card slot, open frames
        for d in (-4.6, 4.6):
            bx(k, x - 3, x + 3, y + d - 1.2, y + d + 1.2, 0.2, 46, "guide")
        for z0, z1 in ((0.2, 6), (22, 25), (42, 46)):
            bx(k, x - 2.8, x + 2.8, y - 3.4, y + 3.4, z0, z1, "guide")
        bx(k, x - 4, x + 4, y - 5, y + 5, 46, 49, "guide")
    x, y, w = lay.POWER
    k.at(x, y, 0).box(w, 10, 13, "black", z=0.1)
    for i in range(30):
        k.box(1.4, 1.2, 0.6, "gilt", x=(i - 14.5) * 3.0, y=-5.4, z=9)
    x, y0, y1 = lay.IDC
    bx(k, x - 4, x + 4, y0, y1, 0.1, 9.6, "black")
    bx(k, x - 2.6, x + 2.6, y0 + 3, y1 - 3, 9.6, 9.66, "dark")
    for i in range(20):
        k.at(x + 6, y0 + 4 + 2.54 * i, 0).box(0.7, 0.7, 6, "gilt")
    for x, y, w, d, h in lay.WHITE:
        k.at(x, y, 0).box(w, d, h, "white", z=0.1, taper=0.3)
        if h > 9:
            n, m = (2, max(2, round(d / 5))) if d > w else (max(2, round(w / 5)), 2)
            for i in range(n):
                for j in range(m):
                    k.box(3.0, 3.0, 0.05, "dark", x=(i - (n - 1) / 2) * 4.6, y=(j - (m - 1) / 2) * 4.6, z=h + 0.1)
    x, y = lay.RED
    k.at(x, y, 0).box(12, 5, 7, "redhead", z=0.1)


def uprights(k):
    """Small power boards on edge, with black finned heat sinks, and the one of the memory."""
    for x, y, ln in lay.VRMS:
        k.at(x, y, 0).box(1.4, ln, 30, "pcbg", x=-5)
        k.box(11, ln - 4, 3, "ink", x=1.4, z=4)
        for i in range(5):
            k.box(11, ln - 4, 2.2, "ink", x=1.4, z=8.4 + 4.0 * i, floor=True)
        k.box(4, ln - 6, 20, "ink", x=-1.6, z=7)
        k.at(x + 1.6, y, 26.65, 90).label("vrm", ln - 8, 8)
    x, y, ln = lay.SINKCARD
    k.at(x, y, 0).box(1.4, ln, 25, "pcbg")
    for i in range(3):
        k.box(7, 9, 8, "coil", x=4.4, y=(i - 1) * 13, z=8)
    k.box(9, ln, 1.2, "sheet", x=4, z=25, floor=True)


def board(m, arts):
    k = Kit(arts, (0, 0, ZB))
    gateway_boards.sheet(k, "board", lay.OUTLINE, lay.BOX, "edge")
    for f in (discretes, connectors, uprights):
        f(k)
    k.at()  # bodies of the rear sockets, on from what the closed model shows
    for u, w, d, h, c in (
        (28.4, 31, 14, 12, "black"),
        (73.6, 31, 14, 12, "vgablue"),
        (106.6, 14, 12, 15, "tin"),
        (140, 31, 14, 12, "black"),
        (167, 15, 14, 13.6, "tin"),
        (-57.8, 17, 16, 26, "tin"),
        (203, 9, 10, 12, "black"),
    ):
        y1 = 329.0 - (14 if u in (28.4, 73.6, 140) else 8.8)
        bx(k, -u - w / 2, -u + w / 2, y1 - d, y1, 0.2, h, c)
    return [k.make("bits_board", m["inside"])]


def memory(m, arts):
    out = Kit(arts)
    for x, y in lay.FITTED:
        k, w, h = Kit(arts, (x, y, ZB + 5.0), FACING_RIGHT), 133.35 / 2, 30.0
        for a, name, s in ((0.6, "dimm1", 1), (-0.6, "dimm0", -1)):
            k.at().quad([(-w * s, 0, a), (w * s, 0, a), (w * s, h, a), (-w * s, h, a)], name)
            for i in range(9):
                k.at((i - 4) * 13.2 + (3 if i > 4 else -3 if i < 4 else 0), 11.6, 0.6 if s > 0 else -1.75).box(
                    9.6, 8.4, 1.15, "chip", floor=True
                )
        for p in (-w, w):
            k.at(p, h / 2, -0.6).box(0.05, h, 1.2, "edge")
        k.at(0, h, -0.6).box(2 * w, 0.05, 1.2, "edge")
        add(out, k)
    return [out.make("bits_ram", m["inside"])]


# --- processors ---------------------------------------------------------------------------------------------


def cage(m, arts):
    """Steel guide over both sockets: plate with two windows, side walls, middle wall, latch rod on the right."""
    x0, x1, y0, y1, z0, z1 = lay.CAGE
    k, g = Kit(arts), m["galv"]
    windows = [rect(-69, -3, -66, 8, 3), rect(13, 79, -66, 8, 3)]
    holes = [disc(x + d, y, 2.7, 12) for x, _ in lay.CPUS for y in (-134, -84) for d in (-24, 24)]
    out = [sheet("cagetop", rect(x0, x1, y0, y1), windows + holes, z1, z1 - 1.0, g, "z", back=True)]
    for x in (x0, x1 - 1):
        bx(k, x, x + 1, y0, y1, z0, z1 - 1, "zinc")
    bx(k, 4.5, 5.5, y0, y1 - 8, z0, 26, "zinc")
    bx(k, x0, x1, y1 - 1, y1, 41, z1 - 1, "zinc")  # stiff bar over the rear mouths
    bx(k, x0, x1, y1 - 9, y1, z1, z1 + 1.6, "zinc")
    for x in (x0, x1):  # feet
        s = 1 if x > 0 else -1
        bx(k, *sorted((x, x + s * 5)), y0 + 20, y0 + 32, z0, z0 + 1.2, "zinc")
    for (x, _), p in zip(lay.CPUS, ("p1", "p0"), strict=True):
        pic(k, p, (x, -109, z1 + 0.05), (1, 0, 0), (0, 1, 0), 62, 8.4)
    pic(k, "cagetag", (46, -74, z1 + 0.06), (1, 0, 0), (0, 1, 0), 44, 12.4)
    k.at().wire([(88, -20, 34), (89.2, -20, 34), (89.2, -14, 31), (89.2, 0, 33), (88, 0, 33)], 0.9, "steel", 6)
    return [*out, k.make("bits_cpucage", m["inside"])]


def processor(m, arts, i):
    """Itanium 2 module: small board, copper heat sink in a nickel shroud with four cut-outs, power pod with its own sink behind."""
    x, _ = lay.CPUS[i]
    k, z = Kit(arts, (x, 0, ZB)), 14.6
    y0, y1, h, half = -141.0, -48.0, 43.4, 33.6
    k.at().box(50, 90, 1.6, "pcbg", y=-96, z=8.6, floor=True)
    k.box(44, 44, 5.8, "black", y=-95, z=0.4)  # socket half
    k.box(40, 40, 2.4, "steel", y=-95, z=6.2)
    k.box(38, 60, 4.0, "copperd", y=-95, z=10.2)
    for j in range(5):
        k.box(5, 3.6, 1.2, "chip", x=-18 + 9 * j, y=-138.4, z=10.2)
    k.box(66, y1 - y0, 3.4, "copper", y=(y0 + y1) / 2, z=z, floor=True)
    n = 25
    for j in range(n):  # fins, shorter at the corners where the screws stand
        q = (j - (n - 1) / 2) * 2.62
        a, b = (y0, y1) if abs(q) < 21 else (y0 + 15, y1 - 15)
        k.box(0.5, b - a, h - z - 4.2, "coppers" if j % 2 else "copper", x=q, y=(a + b) / 2, z=z + 3.4)
    for s in (-1, 1):
        for y in (-134, -56):
            k.at(s * 27, y, z + 3.4).tube([(3.4, 0), (3.4, 2), (2.2, 2.2, "dark"), (0.4, 2.2)], "steel", "z", 12)
    k.at()
    # shroud
    a, b = -28.0, half
    t = 0.8
    top = [
        (-half, y0 + 14),
        (-22, y0 + 14),
        (-22, y0 - 1),
        (22, y0 - 1),
        (22, y0 + 14),
        (half, y0 + 14),
        (half, a),
        (25, a),
        (25, 0),
        (-25, 0),
        (-25, a),
        (-half, a),
    ]
    top = [(p + x, q) for p, q in top]
    holes = [rect(x + s * 26 - 5.4, x + s * 26 + 5.4, -72, -50) for s in (-1, 1)]
    out = [sheet("shroud", top, holes, ZB + h + t, ZB + h, m["shroud"], "z", back=True)]
    for s in (-1, 1):
        bx(k, *sorted((s * b, s * (b - t))), y0 + 14, a, z + 1, h, "shroud")
        bx(k, *sorted((s * 25, s * (25 - t))), a, 0, z + 12, h, "shroud")
        for y in (-118, -40):
            k.at(s * b, y, z + 6, 0, 90 * s).tube([(1.8, 0), (1.8, 0.6), (1.2, 0.9)], "steel", "z", 10)
    k.at()
    pic(k, "cputag", (0, -34, h + t + 0.06), (1, 0, 0), (0, 1, 0), 44, 21)
    # power pod
    for c, z0, z1 in (("pcbg", 13, 14.6), ("podblue", 14.6, 19), ("wgreen", 19, 20.6), ("steeld", 20.6, 23)):
        bx(k, -30, 30, -44, 8, z0, z1, c)
    bx(k, -23, 23, -20, 6, 23, 27, "podsink")
    for j in range(9):
        bx(k, -23 + 5.6 * j, -21.6 + 5.6 * j, -20, 6, 27, 42, "podsink")
    # lead to the white socket behind the cage
    k.at()
    for j in range(8):
        d, c = (j % 4 - 1.5) * 1.8, "wred" if j % 3 else "wgreen"
        k.lead(
            [
                (14 + d, 7, 18 + j // 4 * 2),
                (15 + d, 11, 20 + j // 4 * 2),
                (15 + d, 13.4, 27 + j // 4 * 2),
                (12 + d, 12, 33 + j // 4 * 2),
            ],
            0.8,
            c,
            4,
            3,
        )
    bx(k, 7, 17, 8.2, 15.4, 33, 41, "white")
    return [*out, k.make("bits_cpu", m["inside"])]
