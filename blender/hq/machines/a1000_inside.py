"""The two boards of the Amiga 1000 with everything on them: main board 327049-01 and the Kickstart RAM board 328106-01, which
lies on it with its chips down. Places come from a1000_layout.py; frame as in a1000_case.py."""

import math

import bits
import geo
import pipeline as pl
from machines import a1000_layout as lay
from machines.a1000_inart import STRIPS
from machines.a500_inside import Loose

ZB, TH, ZD, mm = lay.ZB, lay.TH, lay.ZD, lay.mm


def slab(name, pts, z, th, mat):
    return geo.prism(name, pts, "z", z, z + th, mat)


def printed(ob, top, under, bx, by, half=None):
    """Lay the pictures of both faces on a board; `half`: both share one picture, side by side."""
    if under not in list(ob.data.materials):
        ob.data.materials.append(under)
    n = ob.data.materials.find(under.name)
    uv = pl.layer(ob.data, "art").data
    for f in ob.data.polygons:
        side, up = abs(f.normal.z) < 0.5, f.normal.z > 0.5
        f.material_index = 0 if up or side else n
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            u, v = (c.x - bx[0]) / (bx[1] - bx[0]), (c.y - by[0]) / (by[1] - by[0])
            if side:
                u, v = 0.012, 0.6
            uv[li].uv = (u, v) if half is None else ((u + (0 if up else 1)) / 2, v)
    return ob


def board(m):
    ob = slab("bits_board", [mm(*p) for p in lay.BOARD], ZB - TH, TH, m["board"])
    geo.cut(ob, [geo.cylinder("c", r * lay.SX, 40, 60, "z", None, mm(px, py), 28) for px, py, r in lay.HOLES])
    return printed(ob, m["board"], m["solder"], lay.BX, lay.BY)


def chips(uv, rects, mat):
    """{part: [object]}; the sockets stay on the board, as one more kit."""
    kits, sock, purple = {}, bits.Kit(uv, rects), {**uv, "chip": uv["ceramic"]}
    for part, _, px, py, pins, wide, turn, socket, lines, kind in lay.CHIPS:
        x, y = mm(px, py)
        k = kits.setdefault(part, Loose(uv, rects))
        k.uv = purple if kind else uv
        k.at(x, y, ZB, turn).dip(pins, wide, f"chip{pins}" + "|".join(lines), bool(socket))
        if kind:
            k.box(13.4, 13.4, 0.5, "goldlid", 0, 0, 7.8, top="lid" + lines[1])
        if socket:
            ln = pins * 1.27 + 0.6
            sock.at(x, y, ZB, turn)
            for s in (-1, 1):  # open frame: two rails and three bridges
                sock.box(3.4, ln, 3.6, "socket", s * wide / 2, 0)
                for i in range(pins // 2):
                    sock.box(1.0, 0.9, 0.05, "pin", s * wide / 2, (i - (pins / 2 - 1) / 2) * 2.54, 3.6)
            for t in (-1, 0, 1):
                sock.box(wide - 3.2, 2.4, 2.4, "socket", 0, t * (ln / 2 - 1.2))
    return {p: [k.make("bits_" + p, mat)] for p, k in kits.items()}, sock


def lying(k, table=None):
    """Resistors, capacitors, beads: every one where the picture of the board has it."""
    for i, ((px, py), up, kind) in enumerate(table or lay.AXIAL):
        k.at(*mm(px, py), ZB, 90 * up)
        long = 15.2 if kind in "tFC" or (px, py) in lay.LONG else 12.7
        if kind == "t":
            k.box(9.4, 3.0, 3.6, "black", z=0.5, taper=0.3)
            for s in (-1, 1):
                k.wire([(s * 4.6, 0, 2.2), (s * 7.0, 0, 2.2), (s * 7.6, 0, -0.2)], 0.32)
        elif kind in "fF":
            k.axial(8.8 if kind == "F" else 5.0, 1.75, long, "bead", n=6)
        else:
            size = {"c": (4.9, 1.45), "C": (6.0, 1.55), "d": (3.0, 0.9), "n": (5.6, 1.4)}.get(kind, (5.8, 1.15))
            if (px, py) == (1672, 1171):
                size = (7.4, 1.9)
            k.axial(*size, long, strip=STRIPS[kind][i % len(STRIPS[kind])], n=6)


def cans(k):
    for i, (px, py, dia, h) in enumerate(lay.BIG):
        k.at(*mm(px, py), ZB, 40 + 70 * i % 360, 0, 6 if dia < 6 else 0).can(dia, h, "sleeve", "sleeve")
        for t in (0, 90):
            k.box(dia * 0.55 if t else 0.35, 0.35 if t else dia * 0.55, 0.05, "capgrey", z=h + 0.4)


def to92(k):
    pts = [(2.3 * math.cos(math.radians(a)), 2.3 * math.sin(math.radians(a))) for a in range(-40, 221, 20)]
    for px, py, turn in lay.TO92:
        k.at(*mm(px, py), ZB, turn)
        n, c = k._add([(*p, z) for z in (2.6, 7.2) for p in pts]), len(pts)
        for i in range(c):
            j = (i + 1) % c
            k.poly([n + i, n + j, n + c + j, n + c + i], "transistor")
        k.poly([n + c + i for i in range(c)], "transistor")
        for s in (-1, 0, 1):
            k.box(0.45, 0.45, 2.7, "pin", s * 1.27, 0.2)


def small(k):
    """Everything soldered down that has no name of its own."""
    lying(k)
    cans(k)
    to92(k)
    for px, py, ln, up in lay.PACKS:
        k.at(*mm(px, py), ZB, 90 * up).box(ln, 2.3, 6.4, "black", z=0.6)
        n = round(ln / 2.54)
        for i in range(n):
            k.box(0.5, 0.35, 0.8, "pin", (i - (n - 1) / 2) * 2.54, 0)
    for (
        px,
        py,
        n,
        up,
    ) in lay.PINS:  # tall strips; ESTIMATE: how the 20 mm between the boards divide between pins and sockets
        tall = (px, py) != lay.PINS[-1][:2]
        k.at(*mm(px, py), ZB, 90 * up).box(n * 2.54, 2.5, 11.0 if tall else 8.0, "black")
        for i in range(n):
            k.box(0.64, 0.64, 5.0, "gold", (i - (n - 1) / 2) * 2.54, 0, 11.0 if tall else 8.0)
    k.at(*mm(*lay.OSC), ZB).box(20.0, 12.8, 0.8, "goldlid", z=0.4)
    k.box(19, 11.6, 5.0, "goldlid", z=1.1, top="osc", taper=0.5)
    delay_line(k)
    x, y = mm(145, 382)  # trimming coil: pale square foot, a threaded tube
    k.at(x, y, ZB).box(10.4, 10.4, 4.0, "yellowed", z=0.4, taper=0.4)
    k.tube([(4.2, 4), (4.2, 9.5), (2.7, 9.5), (2.6, 5, "black")], "yellowed", "z", 14)
    regulator(k)
    headers(k)
    for px, py, r in lay.SMALL[:3]:  # brass pillars under the screws of the Kickstart board
        k.at(*mm(px, py), ZB).tube([(2.6, 0), (2.6, ZD - TH - ZB - 0.1)], "solder", "z", 6)


def delay_line(k):
    x, y0 = mm(293, 370)
    y1 = mm(293, 535)[1]
    prof, n = [(0.4, y1)], 8
    for i in range(4 * n + 1):
        t = i / n
        prof.append((3.0 - 0.9 * abs(math.cos(math.pi * t)) ** 3, y1 + 1.6 + (y0 - y1 - 3.2) * t / 4))
    k.at(x + 0.6, 0, ZB + 4.4).tube([*prof, (0.4, y0)], "tan", "y", 10)
    for y in (y0 - 2, y1 + 2):
        k.wire([(0, y, 0), (0.4, y, -4.6)], 0.4)


def regulator(k):
    x, y = mm(1683, 1212)
    k.at(x, y, ZB).box(19, 10.6, 1.3, "plate", z=0.1)
    k.box(11.0, 9.8, 4.2, "green9", 1.6, 0, 1.4, taper=0.4)
    k.at(*mm(1652, 1212), ZB).tube([(2.6, 1.4), (2.6, 2.4), (1.7, 3.2)], "solder", "z", 12)
    k.at(x, y, ZB)
    for s in (-1, 0, 1):
        k.wire([(6.8, s * 2.54, 2.6), (11.5, s * 2.54, 2.6), (13.0, s * 2.54, -0.2)], 0.5)


def headers(k):
    x, y = mm(730, 523)
    k.at(x, y, ZB).box(10.6, 26.8, 3.4, "yellowed")
    k.box(1.4, 26.8, 9.6, "yellowed", 4.6)
    for i in range(7):
        k.box(1.1, 1.1, 8.0, "pin", 0.5, (i - 3) * 3.96, 3.4)
    k.at(*mm(873, 528), ZB).box(5.4, 11.4, 3.0, "nylon")
    k.box(0.9, 11.4, 6.6, "nylon", 2.2)
    for i in range(4):
        k.box(0.7, 0.7, 5.6, "pin", 0, (i - 1.5) * 2.5, 3)
    k.at(*mm(*lay.FLOPPY), ZB).box(43.4, 6.2, 2.6, "socket")
    for i in range(17):
        for s in (-1, 1):
            k.box(0.64, 0.64, 6, "gold", (i - 8) * 2.54, s * 1.27, 2.6)
    k.at(*mm(*lay.LAMP), ZB).box(5.6, 9.6, 2.4, "bluejack")
    k.box(1.2, 9.6, 7.0, "bluejack", 2.2)
    for s in (-1, 1):
        k.box(0.64, 0.64, 6.4, "gold", -0.4, s * 1.27, 2.4)


def clock_can(uv, rects, m):
    """Soldered tin walls round the clock circuit, and the pierced lid that snaps over them."""
    x0, y0, x1, y1 = (*mm(lay.CAN[0], lay.CAN[3]), *mm(lay.CAN[1], lay.CAN[2]))
    w, d, cx, cy, h = x1 - x0, y1 - y0, (x0 + x1) / 2, (y0 + y1) / 2, lay.CANH
    walls = []
    for s in (-1, 1):
        walls.append(geo.box("can", (w, 0.6, h), (cx, cy + s * (d / 2 - 0.3), ZB + 0.05), m["tin"], 0))
        walls.append(geo.box("can", (0.6, d - 1.2, h), (cx + s * (w / 2 - 0.3), cy, ZB + 0.05), m["tin"], 0))
    windows = [geo.box("c", (9, 4, 5), (cx + i * 16.5, y0, ZB + 5), None, 0) for i in range(-2, 3)]
    geo.cut(walls[0], windows, m["tin"])
    k = bits.Kit(uv, rects)
    k.at(cx, cy, ZB + h + 0.05).box(w + 1.0, d + 1.0, 0.5, "plate", top="mesh")
    for s in (-1, 1):
        k.box(w + 1.0, 0.4, 3.2, "plate", 0, s * (d / 2 + 0.3), -3.2)
        k.box(0.4, d + 0.2, 3.2, "plate", s * (w / 2 + 0.3), 0, -3.2)
    k.at(cx, cy, ZB + h, 0, 0, 180).label("mesh", w - 1.4, d - 1.4, 0, 0, 0.02)
    return walls, k.make("bits_canlid", m["bits"])


def ram_board(uv, rects, m):
    """The Kickstart RAM board as it lies in the machine: chips and sockets hang from its lower face."""
    out = [(px, py) for px, py in lay.DOUT]
    ob = slab("bits_ramboard", [mm(*p) for p in out], ZD - TH, TH, m["ramboard"])
    geo.cut(
        ob,
        [geo.cylinder("c", r * lay.SX, 60, 80, "z", None, mm(px, py), 28) for px, py, r in (lay.DMID, (1284, 834, 18))],
    )
    printed(ob, m["ramboard"], m["ramboard"], lay.DX, lay.DY, True)
    k = bits.Kit(uv, rects)
    for px, py, pins, name, _ in lay.DCHIPS:
        x, y = mm(px, py)
        k.at(x, y, ZD - TH, 0, 0, 180)
        if name == "HDR":
            continue
        face = {18: "chip18NEC JAPAN|D41464C-15", 20: "chip2074LS244", 16: "chip1674F257", 14: "chip1474LS393"}[pins]
        k.dip(pins, lay.N, "chip20PAL16L8" if name[:2] in ("DA", "DP") else face)
    for px, py, n, up in lay.PINS[:-1]:  # sockets over the strips of pins of the main board
        k.at(*mm(px, py), ZD - TH, 90 * up, 0, 180).box(n * 2.54, 2.5, 8.8, "brownhdr", floor=True)
    for px, py, up in lay.DCAPS:
        k.at(*mm(px, py), ZD - TH, 90 * up, 0, 180).axial(4.9, 1.45, 12.7, strip="resc", n=6)
    for px, py in lay.DCANS:
        k.at(*mm(px, py), ZD - TH, 0, 0, 180).can(8, 11.5, "sleeve", "sleeve")
    for px, py, kind in lay.DHOLES[:-1]:
        k.at(*mm(px, py), ZD)
        if kind:
            k.tube([(2.9, 0), (2.9, 0.7), (2.0, 1.6)], "brass", "z", 14)
            k.box(3.4, 0.7, 0.06, "black", z=1.6)
        else:
            k.tube([(3.4, 0), (3.2, 0.8), (1.6, 1.3)], "nylon", "z", 16)
    return [ob, k.make("bits_ramchips", m["bits"])]


SPAN = {23: (45.0, 44.3), 25: (47.6, 47.0)}


def connector_backs(k):
    """What the rear panel hides: bodies and legs of the plugs, brackets, and the joystick ports of the right side."""
    for px, kind, n in lay.REAR:
        x = mm(px, 0)[0]
        k.at(x, 0, 0)
        if kind == "d":
            w, screws = SPAN[n]
            k.box(w - 9, 11.0, 11.6, "black", 0, 317.8, ZB + 1.0)
            k.box(w + 6, 1.6, 12.2, "plate", 0, 324.4, ZB + 0.8)
            for i in range(n // 2 + 1):
                u = (i - (n // 2) / 2) * 2.77
                k.wire([(u, 312.4, ZB + 9.4), (u, 310.4, ZB + 8.4), (u, 310.2, ZB)], 0.42, "pin")
                if i:
                    k.wire([(u - 1.4, 312.4, ZB + 5.0), (u - 1.4, 311.4, ZB + 4.4), (u - 1.4, 311.4, ZB)], 0.42, "pin")
            for s in (-1, 1):
                k.box(7.6, 13.0, 0.9, "plate", s * screws / 2, 317.2, ZB + 0.05)
                k.at(x + s * screws / 2, 316.6, ZB).tube(
                    [(2.9, 0.9), (2.9, 2.2), (1.5, 2.3, "black")], "solder", "z", 12
                )
                k.at(x, 0, 0)
        elif kind == "phono":
            k.box(9.4, 9.6, 13.4, "nylon", 0, 319.2, ZB + 0.1, taper=0.3)
            k.box(13.0, 3.6, 6.0, "plate", 0, 320.6, ZB + 0.1)
            k.box(4.0, 0.5, 9.0, "plate", 0, 314.2, ZB)
        elif kind == "din":
            k.box(19.4, 12.0, 19.0, "black", 0, 318.0, ZB + 0.1, taper=0.3)
            k.box(17, 6, 12, "black", 0, 309.4, ZB + 0.1)
            k.wire([(0, 312, ZB + 17), (0, 307, ZB + 15), (0, 305.4, ZB)], 0.9, "pin")
        else:
            k.box(13.4, 6.6, 17.0, "black", 0, 311.0, ZB + 0.1)
            for i in range(4):
                k.wire(
                    [
                        ((i - 1.5) * 1.4, 314, ZB + 17.4),
                        ((i - 1.5) * 1.4, 309, ZB + 17.4),
                        ((i - 1.5) * 1.4, 307.2, ZB + 11),
                        ((i - 1.5) * 1.4, 306.8, ZB),
                    ],
                    0.35,
                    "gold",
                )
    for py in lay.JOYS:
        k.at(0, mm(0, py)[1], 0)
        k.box(9.0, 19.0, 11.2, "black", 209.0, 0, ZB + 0.8)
        k.box(3.4, 30.4, 12.4, "plate", 215.4, 0, ZB + 0.6)
        for s in (-1, 1):
            k.box(9.6, 7.6, 1.0, "plate", 209.4, s * 12.5, ZB + 0.05)
            k.at(209.4, mm(0, py)[1] + s * 12.5, ZB).tube(
                [(2.9, 1), (2.9, 2.6), (1.5, 2.7, "black")], "solder", "z", 12
            )
            k.at(0, mm(0, py)[1], 0)


def combs(m):
    """Pierced strips screwed over the roots of both edge connectors."""
    x0, x1 = mm(240, 0)[0], mm(966, 0)[0]
    front = slab("comb", [(x0, 22.8), (x1, 22.8), (x1, 32.2), (x0, 32.2)], ZB + 2.6, 0.7, m["tin"])
    geo.cut(front, [geo.box("c", (1.4, 7, 5), (x0 + 13 + i * 11.5, 24.4, ZB), None, 0) for i in range(10)], m["tin"])
    y0, y1 = mm(0, 1066)[1], mm(0, 416)[1]
    side = slab("comb", [(203.5, y0), (212.6, y0), (212.6, y1), (203.5, y1)], ZB + 2.6, 0.7, m["tin"])
    geo.cut(side, [geo.box("c", (7, 1.4, 5), (211.2, y0 + 11 + i * 11.1, ZB), None, 0) for i in range(10)], m["tin"])
    p = [front, side]
    for x in (x0, x1 - 0.6):
        p.append(geo.box("ear", (0.7, 9.4, 2.7), (x + 0.3, 27.5, ZB + 0.05), m["tin"], 0))
    p += [geo.box("ear", (9.1, 0.7, 2.7), (208, y, ZB + 0.05), m["tin"], 0) for y in (y0 + 0.4, y1 - 0.4)]
    return p


def board_screws(k):
    """Brass screws that hold the main board on the studs of the floor."""
    for px, py, screw in lay.PADS:
        if screw:
            up = 3.3 if (px, py) in ((227, 1616), (976, 1616), (1818, 418), (1815, 1065)) else 0.05
            k.at(*mm(px, py), ZB + up).tube([(3.0, 0), (3.0, 0.8), (2.1, 1.8)], "brass", "z", 14)
            for w, d in ((3.4, 0.7), (0.7, 3.4)):
                k.box(w, d, 0.06, "black", z=1.8)
            k.at(*mm(px, py), ZB + up - 8).tube([(1.2, 0), (1.5, 1), (1.5, 8)], "brass", "z", 8)
