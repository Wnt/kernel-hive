"""ASUS Maximus VI Formula with its armour, the processor in its socket and the memory module. Places: c4000d_layout.py.
Heights above the board (h) are read from the oblique photos against the 11 mm card sockets. Sources: c4000d.sources.md, "Inside"."""

import math

import geo

from machines import c4000d_board as shut
from machines import c4000d_layout as lay
from machines import c4000d_rear as rear
from machines.c4000d_case import B
from machines.c4000d_shop import MAIN, X, back_picture, front_picture, on_board, pic, raised


def photo(f, pts):
    """Pixels of the closed model's enlargements -> (a, v)."""
    out = []
    for p in pts:
        x, y = f(*p)
        out.append(((x - shut.X0) / shut.PX, (y - shut.Y0) / shut.PX))
    return out


COVER = photo(shut.one, [(35, 185), (110, 185), (165, 480), (165, 680), (190, 860), (190, 965), (35, 965)])
SINK = photo(shut.one, [(190, 300), (520, 25), (830, 40), (930, 75), (900, 160), (470, 160), (470, 760), (445, 878), (225, 878), (190, 800)])  # fmt: skip
POCKETS = (photo(shut.one, [(225, 455), (385, 315), (385, 765), (350, 797), (240, 797), (215, 720)]), photo(shut.one, [(560, 140), (650, 56), (850, 66), (850, 140)]))  # fmt: skip


def armour(s):
    out = [raised(s, "armour", lay.ARMOUR, 2.0, 9.0, [front_picture("arm")], 0, [*lay.WINDOWS.values(), [(164.5 + 5 * math.cos(t), 165.1 + 5 * math.sin(t)) for t in (math.tau * i / 14 for i in range(14))]])]  # fmt: skip
    a0, v0, a1, v1 = 160, 186, 221, 256
    pch = [(160, 189), (163, 186), (216, 186), (221, 190), (221, 244), (213, 256), (170, 256), (160, 246)]
    shrunk = [(190.5 + (a - 190.5) * 0.985, 221 + (v - 221) * 0.985) for a, v in pch]
    out.append(
        raised(
            s,
            "sinkd",
            shrunk,
            1.0,
            7.6,
            [("pch", (-1, 0, 0), (0, B - 28 - a0, 435 - v1), (0, a0 - a1, 0), (0, 0, v1 - v0))],
        )
    )
    return out


def sinks(s):
    """Hood over the rear sockets, open to the rear and hollow, and the slanted sink over the supply stage with its two pockets."""
    y = lambda a: B - 28 - a  # noqa: E731
    hood = geo.prism("solid", on_board(COVER), "x", X - 1.8, X - 34, s.inside, 1.2, 1)
    room = geo.box("c", (60, 40, 124), (X - 2, y(-1.5), 435 - 152), None, 0)  # up to 32 above the board
    geo.cut(hood, [room])
    out = [s.dress(hood, "armour")]
    sink = geo.prism("solid", on_board(SINK), "x", X - 7, X - 26, s.inside, 2.4, 2)
    geo.cut(sink, [geo.prism("c", on_board(p), "x", X - 21, X - 40, None) for p in POCKETS])
    out.append(s.dress(sink, "sink"))
    k = s.kit(*MAIN)
    # louvres and the round mark in either pocket
    for i in range(5):
        (a0, v0), (a1, v1) = photo(shut.one, [(238, 508 + 37 * i), (380, 376 + 37 * i)])
        k.at().poly_bar((a0, -v0, 21), (a1, -v1, 21), 2.2, 3.2, "sink")
    for i in range(4):
        (a0, v0), (a1, v1) = photo(shut.one, [(618 + 40 * i, 132), (668 + 40 * i, 72)])
        k.at().poly_bar((a0, -v0, 21), (a1, -v1, 21), 2.2, 3.2, "sink")
    for p in ((318, 733), (790, 104)):
        a, v = photo(shut.one, [p])[0]
        k.at(a, -v, 21).tube([(7.0, 0), (7.0, 1.6), (5.4, 1.6), (5.4, 0.5, "sinkd")], "sink", "z", 20)
    # short ribs that look out under its inner edges
    for i in range(19):
        k.at(73.4, -(28 + 6.0 * i), 2).box(6.5, 2.6, 13, "sink")
    for i in range(13):
        k.at(80 + 6.0 * i, -23.4, 2).box(2.6, 6.5, 13, "sink")
    out.append(s.done(k, "sink"))
    return out


def screw(k, a, v, h=0.0, r=3.6):
    k.at(a, -v, h).tube([(r, 0), (r, 1.4), (r * 0.7, 2.3), (r * 0.42, 2.3), (r * 0.3, 1.5)], "screw", "z", 10)


def header(k, kind, a, v, n, m, p):
    w, d = n * p, m * p
    k.at(a, -v, 0)
    if kind == "p4":
        k.box(w + 1.4, d + 1.4, 12.6, "plug", z=0.2)
        k.label("p8" if n == 4 else "p4", w + 1.4, d + 1.4, z=12.84)
        k.box(4.0, 1.4, 9, "plug", y=d / 2 + 1.2, z=1)
        return
    if kind.startswith("fan"):
        k.box(w + 0.2, d + 0.2, 3.0, "plug")
        k.box(
            *((w * 0.6, 1.0) if kind == "fan" else (1.0, d * 0.6)),
            9.6,
            "plug",
            x=0 if kind == "fan" else 2.4,
            y=-2.4 if kind == "fan" else 0,
        )
    elif kind == "box":
        k.box(w + 1, d + 1, 2.0, "plug")
        for x, y, q, e in (
            (0, d / 2 + 0.9, w + 5, 1.0),
            (0, -d / 2 - 0.9, w + 5, 1.0),
            (w / 2 + 2, 0, 1.0, d + 1),
            (-w / 2 - 2, 0, 1.0, d + 1),
        ):
            k.box(q, e, 8.8, "plug", x=x, y=y)
    else:
        k.box(w, d, 2.4, "plug")
    for i in range(n):
        for j in range(m):
            k.box(0.62, 0.62, 8.2, "pin", x=(i - (n - 1) / 2) * p, y=(j - (m - 1) / 2) * p, z=0.5)


def sockets(s, k):
    for i, v in enumerate(lay.X16):  # card sockets with their white latches
        k.at(87.5, -v, 0)
        k.box(90, 7.4, 10.8, "slotred")
        k.label("x16", 90, 7.4, z=10.83)
        k.at(135.5, -v, 0).box(6, 4.0, 8.4, "slotred")
        k.at(143.4, -v, 0)
        k.box(9.4, 5.0, 12.4, "white")
        for q in (-1, 1):
            k.box(8.6, 4.4, 13.4, "white", x=1.8, y=q * 5.0, taper=0.6)
    for v in lay.X1:
        k.at(55.7, -v, 0)
        k.box(26, 7.4, 10.8, "slotblack")
        k.label("x1", 26, 7.4, z=10.83)
    for i, (a, col) in enumerate(lay.DIMMS):  # lever latches stand up at both ends
        pict = "dimm_a" if col == "dred" else "dimm_b"
        for q in (-1, 1):
            k.at(a + q * 2.55, -95, 0).box(2.1, 139, 8.6, col, floor=True)
        k.at(a, -95, 0).box(3.0, 139, 3.4, col)
        u0, v0, u1, v1 = k.rects[pict][0]
        vm0, vm1 = v0 + (v1 - v0) * 0.36, v0 + (v1 - v0) * 0.64
        for q, r in ((-1, (u0, v0, u1, vm0)), (1, (u0, vm1, u1, v1))):
            k.at(a + q * 2.55, -95, 8.62, rz=90).part_label(r, 139, 2.1)
        for q in (-1, 1):
            k.at(a, -95 + q * 71.6, 0)
            k.box(7.2, 4.2, 11, "white")
            k.box(7.2, 3.2, 17 if q > 0 else 13, "white", y=q * 3.4, taper=0.4)
    # 24-pin socket, USB 3 header, five double SATA blocks lying on the front edge
    k.at(233.4, -114, 0).box(9.8, 51.8, 12.6, "plug", z=0.2)
    k.at(233.4, -114, 12.84, rz=90).label("atx", 51.8, 9.8)
    k.at(239.0, -114, 0).box(1.6, 6, 10, "plug")
    k.at(231, -162, 0).box(5.6, 23.5, 1.6, "usbred")
    for x, w, d in ((227.9, 0.9, 24.4), (234.3, 0.9, 24.4)):
        k.at(x, -162, 0).box(w, d, 8.8, "usbred")
    for q in (-1, 1):
        k.at(231.1, -162 + q * 11.9, 0).box(5.6, 0.9, 8.8, "usbred")
    for i in range(10):
        for j in (-1, 1):
            k.at(231.1 + j, -162 + (i - 4.5) * 2, 1).box(0.5, 0.5, 6, "gold")
    for v in lay.SATA:
        k.at(236.6, -v, 0).box(15.6, 16.6, 13.6, "satared", z=0.2)
        for q in (3.9, 10.1):  # mouths towards the front of the case
            k.at(244.42, -v, q, ry=90).box(3.4, 13.4, 0.04, "ink")
            k.at(244.5, -v, q - 0.3, ry=90).box(0.9, 10.4, 0.04, "satared")


def small(k):
    for a, v in lay.CANS:
        k.at(a, -v, 0).tube([(3.2, 0.4), (3.2, 7.4), (2.8, 8.0)], "can", "z", 12)
    for a, v in lay.SMALL_CANS:
        k.at(a, -v, 0).tube([(2.3, 0.3), (2.3, 5.0), (2.0, 5.4)], "can", "z", 10)
    for i, (a, v, w, d, _, _) in enumerate(lay.CHIPS):
        if w:
            k.at(a, -v, 0)
            k.box(w, d, 1.0, "chip", z=0.1)
            k.label(f"chip{i}", w, d, z=1.12)
    for kind, a, v, n, m, p in lay.HEADERS:
        header(k, kind, a, v, n, m, p)
    k.at(77.3, -298.6, 0).box(23.4, 10, 10, "plug")  # EZ_PLUG with its white strips
    for q in (-1, 1):
        k.at(77.3 + q * 7.4, -298.6, 10).box(7.4, 4.4, 0.6, "white")
    for i in range(11):  # points for a voltmeter
        k.at(184.2 + 3.1 * i, -4.0, 0).tube([(1.0, 0), (1.0, 2.4)], "gold", "z", 6)
    k.at(224.8, -7.4, 0).box(13.5, 9.4, 6.6, "grey")
    k.label("digits", 13.5, 9.4, z=6.63)
    for v, r, n in ((19.4, 6.2, "start"), (32.0, 4.8, "reset")):
        k.at(236.5, -v, 0).box(2 * r - 1, 2 * r - 1, 3.6, "plug")
        k.ring([(r, 3.6), (r, 6.0), (r - 0.8, 6.4), (r - 1.0, 6.0)], "nickel", 20)
        k.coin(r - 1.0, 7.0, n)
        k.ring([(r - 1.0, 3.6), (r - 1.0, 7.0)], "button" if n == "start" else "ink", 20)
    for a, v, c in ((153.6, 6.6, "button"), (237.1, 299.4, "ink")):  # MemOK! and DirectKey
        k.at(a, -v, 0).box(5.8, 5.8, 3.6, "tin")
        k.tube([(1.7, 3.6), (1.7, 5.0)], c, "z", 10)
    k.at(234.4, -282.6, 0).box(8.6, 4.4, 3.2, "tin")
    k.box(3.4, 2.0, 4.8, "white", x=-1)
    for a, v in lay.HOLES:
        screw(k, a, v)


def rear_ports(s, m):
    """The closed model's sockets in the shield, each on the body that reaches back to the board."""
    out = [ob for ob in rear.fitted(m, s.arts) if ob.name.startswith("fill_")]
    keep = []
    n = 0
    for ob in out:  # fitted() returns the shield, the ports, then the card's bracket and the supply
        y = [v.co.y for v in ob.data.vertices]
        z = [v.co.z for v in ob.data.vertices]
        base = ob.name.split(".")[0][5:]
        if base in ("shield", "shieldb") or min(z) < 283 or max(y) > B - 5:
            geo.bpy.data.objects.remove(ob)
            continue
        ob.name = "port"
        keep.append(ob)
        n += 1
    k = s.kit(*MAIN)
    top = 435 - (466 - 104 + 79.4)  # v of the shield's upper edge
    for c0, c1, h in (
        (4, 18, 26),
        (19.6, 34.4, 31),
        (38.6, 53.4, 31),
        (57, 75, 30.4),
        (79.4, 94.6, 31.6),
        (101, 145, 26),
    ):
        k.at(5.6, -((c0 + c1) / 2 + top), 0).box(34.8, c1 - c0, h, "tin", floor=True)
    keep.append(s.done(k, "ports", True))
    return keep


def back_plates(s):
    """Armour behind the board and the socket's own back plate."""
    pts = lambda q: [(244 - u, v) for u, v in q]  # noqa: E731
    out = [
        raised(
            s,
            "armour",
            pts(lay.BACK)[::-1],
            -4.2,
            -1.8,
            [back_picture("arm_b")],
            0,
            [pts(lay.BACK_CPU), pts(lay.BACK_PCH)],
        )
    ]
    plate = [(97.6, 57), (100.4, 135), (113, 135), (117, 140), (128, 140), (132, 135), (153, 135), (153, 57)]
    plate[1] = (97.6, 135)
    out.append(raised(s, "ink", plate, -3.8, -1.6, (), 0.4, [[(118, 80), (137, 80), (137, 109), (118, 109)]]))
    k = s.kit(*MAIN)
    for a, v in ((108, 67), (144.5, 67), (126, 130)):
        k.at(a, -v, -3.8, rx=180).tube([(2.6, 0), (2.2, 0.9)], "nickel", "z", 12)
    for u, v in lay.BACK_SCREWS:
        k.at(244 - u, -v, -4.2, rx=180).tube([(3.6, 0), (3.4, 0.7), (1.2, 0.7), (0.9, 0.2)], "screw", "z", 12)
    out.append(s.done(k, "back"))
    return out


def latch(s):
    """Nickel frame that presses the processor down, with its lever; both turn about the bar at the upper end."""
    a, v = lay.CPU
    frame = [
        (a - 23.4, v - 33),
        (a + 23.4, v - 33),
        (a + 23.4, v + 27.6),
        (a + 8, v + 36.6),
        (a + 6, v + 40),
        (a - 6, v + 40),
        (a - 8, v + 36.6),
        (a - 23.4, v + 27.6),
    ]
    hole = [(a - 13, v - 16.6), (a - 6, v - 18.6), (a + 6, v - 18.6), (a + 13, v - 16.6), (a + 16.4, v - 14), (a + 16.4, v - 9), (a + 14, v - 7), (a + 14, v + 8), (a + 16.4, v + 10), (a + 16.4, v + 15), (a + 14, v + 17.4),
            (a - 14, v + 17.4), (a - 16.4, v + 15), (a - 16.4, v + 10), (a - 14, v + 8), (a - 14, v - 7), (a - 16.4, v - 9), (a - 16.4, v - 14)]  # fmt: skip
    out = [
        raised(
            s,
            "nickel",
            frame,
            5.6,
            6.8,
            (),
            0,
            [
                hole,
                [(a + 3.6 * math.cos(t), v + 36.5 + 3.0 * math.sin(t)) for t in (math.tau * i / 10 for i in range(10))],
            ],
        )
    ]
    k = s.kit(*MAIN)
    k.at().lead([(a - 21, -(v - 35), 5.2), (a - 8, -(v - 35), 5.2), (a - 5, -(v - 32), 7.8), (a + 7, -(v - 32), 7.8), (a + 10, -(v - 35), 5.2), (a + 24, -(v - 35), 5.2), (a + 26.4, -(v - 33), 5.2), (a + 27.6, -(v + 14), 5.2),
                 (a + 33.4, -(v + 22), 5.2), (a + 28, -(v + 33), 6.4), (a + 20, -(v + 37), 8.6)], 0.85, "nickel", 6, 4)  # fmt: skip
    out.append(s.done(k, "latch", True))
    for ob in out:
        ob.data.materials.clear()
        ob.data.materials.append(s.metal)
    return out


def hinge():
    """Axis of that bar in the case's frame."""
    return (X - 5.2, 0, 435 - (lay.CPU[1] - 35))


def cpu_socket(s, k):
    a, v = lay.CPU
    k.at(a, -v, 0)
    k.box(42, 44, 2.9, "ink")
    k.label("module", 38, 38, z=2.93)
    for q in (-1, 1):
        k.box(1.6, 41, 4.9, "ink", x=q * 20.2)
        k.box(42, 1.6, 4.9, "ink", y=q * 21.0)
    for x, y in ((-18, 24.8), (17, 24.8), (0.4, -36.5)):  # the three screws of the load mechanism
        k.at(a + x, -v + y, 0).tube(
            [(2.4, 0), (2.4, 3.4), (3.4, 3.4), (3.2, 5.0), (1.5, 5.0), (1.2, 4.2)], "nickel", "z", 12
        )
    k.at(a, -v + 35, 0).box(50, 5, 3.6, "nickel")
    k.at(a + 29.5, -v - 28, 0).box(3.4, 5, 3.8, "nickel")


def cpu(s):
    a, v = lay.CPU
    k = s.kit(*MAIN)
    k.at(a, -v, 0)
    k.box(37.5, 37.5, 1.2, "green", z=3.1)
    k.box(32, 32, 1.1, "alu", z=4.3, taper=0.2)
    k.box(26.8, 32, 1.9, "alu", z=5.4, top="lid", taper=0.3)
    k.at(a, -v, 3.08, ry=180).label("lands", 37.5, 37.5)
    return [s.done(k, "cpu")]


def memory(s):
    """Red spreader over a black module. Its outline follows the photo of the built machine; the make cannot be read."""
    a, _ = lay.DIMMS[lay.MODULE]
    k = s.kit(*MAIN)
    k.at(a, -95, 2.0).box(1.3, 133.35, 38, "pcb", floor=True)
    for q in (-1, 1):
        pic(k, "ram", (a + q * 0.68, -95, 6), (0, q, 0), (0, 0, 1), 133.35, 8)
        k.at(a + q * 2.0, -95, 10.6).box(2.4, 132.6, 27.4, "spread", floor=True)
        pic(k, "spread", (a + q * 3.22, -95, 24.3), (0, q, 0), (0, 0, 1), 132.6, 27.4)
    z = -28.6
    for i, w in enumerate(
        (16, 10, 6, 5, 5, 6, 14, 6, 5, 5, 6, 10, 14)
    ):  # crenels along the upper edge, as they show from the side
        k.at(a, z - w / 2, 38).box(6.2, w, 5.6, "spread", taper=0.5)
        z -= w + (132.6 - 108) / 12
    return [s.done(k, "ram")]


def mainboard(s, m):
    kit = s.kit(*MAIN)
    pcb = geo.prism(
        "solid",
        on_board([(2, 0), (242, 0), (244, 2), (244, 303), (242, 305), (2, 305), (0, 303), (0, 2)]),
        "x",
        X + 1.6,
        X,
        s.inside,
    )
    out = [s.dress(pcb, "board", [front_picture("mb"), back_picture("mb_b")])]
    sockets(s, kit)
    small(kit)
    cpu_socket(s, kit)
    out.append(s.done(kit, "parts"))
    return [*out, *armour(s), *sinks(s), *back_plates(s), *rear_ports(s, m)]
