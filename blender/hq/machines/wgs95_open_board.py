"""Logic board and PDS card of the Workgroup Server 95 with everything on them, the 68040, its heat sink, the memory.
Places: wgs95_layout.py. The board stands on the left of the case, its parts facing the open side (+x); the card lies level
above the slots with its parts facing down. Tower's own frame (wgs95_case.py)."""

from machines import wgs95_layout as lay
from machines import wgs95_rear as rear
from machines.ibm5160_boards import Kit

BOARD = ((0, 0, 1), (1, 0, 0), (0, 1, 0))  # own x runs to the rear, own y up, own z out of the board to the open side
CARD = ((0, 1, 0), (1, 0, 0), (0, 0, -1))  # own x to the rear, own y to the open side, own z down


def on_board(arts):
    return Kit(arts["in"], (lay.X, lay.Y, lay.Z), BOARD)


def on_card(arts):
    return Kit(arts["in"], (lay.CX, lay.CY, lay.CZ), CARD)


def mid(box):
    """(u0, v0, u1, v1) -> middle and size in the board's own frame."""
    u0, v0, u1, v1 = box
    return (u0 + u1) / 2, lay.H - (v0 + v1) / 2, u1 - u0, v1 - v0


def cmid(box):
    a0, h0, a1, h1 = box
    return (a0 + a1) / 2, (h0 + h1) / 2, a1 - a0, h1 - h0


def sheet(k, pts, w, h, front, back):
    """The board itself, 1.6 mm, printed on both sides; pts run against the clock."""
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1], strict=True)) < 0:
        pts = pts[::-1]
    for z, name in ((0.0, front), (-1.6, back)):
        k.at()
        n = k._add([(x, y, z) for x, y in pts])
        u0, v0, u1, v1 = k.rects[name][0]
        uv = [(u0 + (u1 - u0) * (x / w if z == 0 else 1 - x / w), v0 + (v1 - v0) * y / h) for x, y in pts]
        idx = list(range(n, n + len(pts)))
        k.poly(idx if z == 0 else idx[::-1], uv if z == 0 else uv[::-1])
    for i, (x, y) in enumerate(pts):
        x1, y1 = pts[(i + 1) % len(pts)]
        n = k._add([(x, y, -1.6), (x1, y1, -1.6), (x1, y1, 0), (x, y, 0)])
        k.poly([n, n + 1, n + 2, n + 3], "edge")


def chips(k, table, place):
    for c in table:
        x, y, w, d = place(c[1:5])
        h, nu, nv = c[5:8]
        k.at(x, y)
        k.box(w, d, h - 0.35, "body", z=0.35, top="ic:" + c[0], taper=0.25)
        z = h * 0.45
        for n, side in ((nu, 0), (nv, 1)):  # feet: one sloping strip a side, its pins drawn
            if not n:
                continue
            ln, half = (d, w / 2) if side == 0 else (w, d / 2)
            p = min(1.27, (ln - 0.8) / max(n - 1, 1)) * n / 2
            u0, v0, u1, v1 = k.rects[f"pins{n}"][0]
            vm = (v0 + v1) / 2
            for s in (-1, 1):
                rows = ((half - 0.15, z), (half + 0.9, z * 0.8), (half + 1.7, 0.06))
                for (r0, z0), (r1, z1) in zip(rows, rows[1:], strict=False):
                    a, b = -p * s, p * s
                    q = (
                        [(s * r0, a, z0), (s * r1, a, z1), (s * r1, b, z1), (s * r0, b, z0)]
                        if side == 0
                        else [(-a, s * r0, z0), (-a, s * r1, z1), (-b, s * r1, z1), (-b, s * r0, z0)]
                    )
                    m = k._add(q)
                    k.poly([m, m + 1, m + 2, m + 3], [(u0, vm), (u0, vm), (u1, vm), (u1, vm)])


def smalls(k, table, place):
    for col, u, v, a, b, h in table:
        x, y = place(u, v)
        k.at(x, y)
        if col.startswith("crystal"):
            k.box(a, b, h, col, z=0.3, taper=0.5)
            continue
        k.box(a, b, h, col, z=0.12, taper=0.2)
        for s in (-1, 1):  # bright end caps
            if a >= b:
                k.box(0.8, b * 0.7, h * 0.7, "pin", s * a / 2, 0, 0.1)
            else:
                k.box(a * 0.9, 0.9, h * 0.9, "pin", 0, s * b / 2, 0.1)


def header(k, x, y, n, turn, latches=False):
    """Shrouded pin header, long way along own x, or along y with turn = 90."""
    w = n * 2.54 + 4.6
    k.at(x, y, 0, turn).box(w, 8.0, 1.6, "simmdark", z=0.2)
    for s in (-1, 1):
        k.box(1.2, 8.0, 7.4, "simmdark", s * (w / 2 - 0.6), 0, 1.8)
        k.box(w - 2.4, 1.1, 7.4, "simmdark", 0, s * 3.45, 1.8)
        if latches:
            k.box(8.0, 6.6, 9.4, "simmdark", s * (w / 2 + 4.2), 0, 0.2, taper=0.6)
            k.box(3.4, 5.0, 5.0, "simmdark", s * (w / 2 + 2.0), 0, 9.0, taper=0.6)
    for i in range(n):
        for s in (-1.27, 1.27):
            k.box(0.64, 0.64, 6.0, "gold", (i - (n - 1) / 2) * 2.54, s, 1.8)


def dram_sockets(k):
    for u in lay.DRAM_U:
        for v0, v1 in lay.DRAM_V:
            ln = v1 - v0
            k.at(u, lay.H - (v0 + v1) / 2, 0, 90).box(ln - 8, 7.4, 8.6, "socketgrey", z=0.3)
            k.label("socket30", ln, 7.6, z=8.94)
            for s in (-1, 1):  # end posts with their spring latches
                k.box(4.4, 7.4, 10.6, "socketgrey", s * (ln / 2 - 2.2), 0, 0.3)
                k.box(2.8, 2.6, 7.6, "socketgrey", s * (ln / 2 - 2.0), 2.2, 10.9, taper=0.3)
                k.box(3.2, 0.5, 5.0, "pin", s * (ln / 2 - 3.0), -1.6, 11.0)


def cream_sockets(k):
    for box, up in ((lay.ROM, True), *((b, False) for b in lay.VRAM)):
        x, y, w, d = mid(box)
        ln = d if up else w
        k.at(x, y, 0, 90 if up else 0).box(ln - 1, 7.0, 7.6, "cream", z=0.3)
        k.label("cream102" if up else "cream106", ln, 7.2, z=7.94)
        for s in (-1, 1):
            k.box(5.0, 7.0, 4.6, "cream", s * (ln / 2 - 2.5), 0, 7.9)
            k.box(1.8, 1.4, 8.0, "cream", s * (ln / 2 - 1.4), 2.4, 12.5, taper=0.2)
            k.box(4.4, 0.5, 3.4, "pin", s * (ln / 2 - 3.6), -1.8, 12.4)


def connectors(k):
    for b in lay.NUBUS:
        x, y, w, d = mid(b)
        k.at(x, y).box(w, d, 2.6, "nubus", z=0.2)
        k.box(w - 11.4, d - 0.8, 8.4, "nubus", z=2.8)
        k.label("nubus", w, d, z=2.86)
        u0, v0, u1, v1 = k.rects["nubus"][0]  # the raised middle shows the middle of the same picture
        f, a, c = 5.7 / w, (w - 11.4) / 2, (d - 0.8) / 2
        k.quad(
            [(-a, -c, 11.24), (a, -c, 11.24), (a, c, 11.24), (-a, c, 11.24)],
            (u0 + (u1 - u0) * f, v0 + (v1 - v0) * 0.04, u1 - (u1 - u0) * f, v1 - (v1 - v0) * 0.04),
        )
    x, y, w, d = mid(lay.PDS)
    k.at(x, y).box(w, d, 9.6, "simmdark", z=0.2)
    k.label("pds", w, d, z=9.84)
    x, y, w, d = mid(lay.CPU)
    k.at(x, y).box(w, d, 3.6, "simmdark", z=0.2)
    k.label("pga", 45.8, 45.8, z=3.84)
    x, y, *_ = mid(lay.FLOPPY)
    header(k, x, y, 10, 0, True)
    x, y, *_ = mid(lay.SCSI)
    header(k, x, y, 25, 0, True)
    x, y, *_ = mid(lay.REARSCSI)
    header(k, x, y, 25, 90)
    x, y, w, d = mid(lay.POWER)
    k.at(x, y).box(w, d, 12.6, "molex", z=0.2, top="molex12")
    k.box(7.0, 2.0, 9.0, "molex", 0, -d / 2 - 1.0, 3.0)
    x, y, w, d = mid(lay.KEYSWITCH)
    k.at(x, y).box(w, d, 4.0, "nylonwhite", z=0.2)
    k.box(w, 1.4, 11, "nylonwhite", 0, -d / 2 + 0.7, 0.2)
    for i in range(3):
        k.box(0.8, 0.8, 9.0, "pin", (i - 1) * 2.54, 0.6, 2.0)
    x, y, w, d = mid(lay.AUDIO)
    k.at(x, y).box(w, d, 8.0, "red2", z=0.2)
    for i in range(4):
        k.box(1.4, 1.6, 0.1, "black", (i - 1.5) * 2.3, 0, 8.2)
    x, y, w, d = mid(lay.SPEAKER)
    k.at(x, y).box(w, d, 6.0, "simmdark", z=0.2)
    x, y, w, d = mid(lay.LIGHT)
    k.at(x, y).box(w, d, 6.6, "simmdark", z=0.2, taper=0.6)
    k.at(x, lay.H - 6.6, 3.4).tube([(2.2, -3.0), (2.2, 0.4), (1.2, 1.6)], "crystal", "y", 10)
    for b in lay.SWITCHES:  # their plungers point to the front of the case
        x, y, w, d = mid(b)
        k.at(x, y).box(w * 0.55, d, 5.8, "simmdark", w * 0.06, 0, 0.2)
        k.box(w * 0.4, d * 0.4, 7.4, "simmdark", w * 0.24, 0, 0.2)
        k.box(3.0, 4.4, 4.0, "simmdark", -w * 0.4, 0, 1.2)
        for s in (-1, 1):
            k.box(w * 0.5, 0.9, 0.5, "gilt", -w * 0.1, s * d * 0.24, 6.1)
    x, y, w, d = mid(lay.BATTERY)  # open holder with rounded walls
    k.at(x, y).box(w, d, 3.0, "simmdark", z=0.2)
    for s in (-1, 1):
        k.box(w, 1.6, 11.0, "simmdark", 0, s * (d / 2 - 0.8), 3.2, taper=0.3)
        k.box(1.8, d - 3.2, 11.0, "simmdark", s * (w / 2 - 0.9), 0, 3.2, taper=0.3)
        k.box(0.5, 6, 8.0, "pin", s * (w / 2 - 3.6), 0, 3.4)


def cans(k):
    for b in lay.CANS:
        x, y, w, d = mid(b)
        k.at(x, y).box(w, d, 0.9, "crystal", z=0.3)
        k.box(w - 1.6, d - 1.6, 4.4, "crystal", z=1.2, taper=0.7)
    for b in lay.ORANGE:
        x, y, w, d = mid(b)
        k.at(x, y).box(w, d, 2.4, "orange", z=0.2, taper=0.2)
        ln, r = (w, d) if w > d else (d, w)
        for s in (-1, 1):
            k.at(x, y, 0, 0 if w > d else 90)
            k.quad(
                [
                    (-ln / 2 + 0.6, s * (r / 2 + 0.7) - 0.7, 0.4),
                    (ln / 2 - 0.6, s * (r / 2 + 0.7) - 0.7, 0.4),
                    (ln / 2 - 0.6, s * (r / 2 + 0.7) + 0.7, 0.4),
                    (-ln / 2 + 0.6, s * (r / 2 + 0.7) + 0.7, 0.4),
                ],
                "pins8",
            )
    for b in lay.CHOKES:  # common-mode chokes: bright wire round a dark core
        x, y, w, d = mid(b)
        k.at(x, y).box(w, d, 6.4, "tantgrey", z=0.2, taper=0.8)
        for i in range(4):
            k.box(w * 0.8, d / 9, 0.4, "capgrey", 0, (i - 1.5) * d / 5, 6.5)


def rears(k):
    """What stands on the board behind the sockets of the closed machine; the closed panel has the last word on the places."""
    end = rear.DEEP - 4.6 - lay.Y
    for kind, port, ln, w, h in lay.REAR:
        k.at(end - ln / 2, rear.PORTS[port] - lay.Z)
        if kind == "din":  # tin or white label on top of a shielded block
            k.box(ln, w, h, "din", z=0.2)
            k.box(ln * 0.6, w - 0.6, 0.2, "white" if port != "adb" else "pin", 0, 0, h + 0.2)
        elif kind == "dsub":
            k.box(ln - 3, w, h - 1.6, "simmdark", -1.5, 0, 0.2)
            k.box(3, w + 6, h, "simmdark", ln / 2 - 1.5, 0, 0.2)
            n = 13 if w > 40 else 8
            for i in range(n):
                k.box(3.4, 0.8, 0.8, "pin", -ln / 2 - 1.4, (i - (n - 1) / 2) * 2.76, 3.0)
            for s in (-1, 1):
                k.box(6, 3, h - 5, "pin", -1.5, s * (w / 2 + 1.6), 0.2)
        elif kind == "aaui":
            k.box(ln, w - 4, h, "simmdark", z=0.2)
            for i in range(7):
                k.box(5, 0.7, 0.5, "copper", 0.6, (i - 3) * 2.2, h + 0.2)
        else:
            k.box(ln, w, h, "white" if kind == "rca" else "molex", z=0.2, taper=0.3)


def main_board(m, arts):
    k = on_board(arts)
    sheet(k, [(u, lay.H - v) for u, v in lay.OUTLINE], lay.W, lay.H, "board", "board_b")
    chips(k, lay.CHIPS, mid)
    for c in lay.CHIPS:  # moulded corners of the two bumpered packages
        if c[0] in ("ti2", "ti3"):
            x, y, w, d = mid(c[1:5])
            for i in (-1, 1):
                for j in (-1, 1):
                    k.at(x + i * (w / 2 + 0.6), y + j * (d / 2 + 0.6)).tube([(1.5, 0.2), (1.5, 3.0)], "body", "z", 8)
    smalls(k, lay.SMALL, lambda u, v: (u, lay.H - v))
    dram_sockets(k)
    cream_sockets(k)
    connectors(k)
    cans(k)
    rears(k)
    return k.make("bits_logicboard", m["inside"])


def cell(m, arts):
    """Half-AA lithium cell in its holder."""
    k = on_board(arts)
    x, y, *_ = mid(lay.BATTERY)
    k.at(x - 0.6, y, 10.6).tube(
        [
            (3, -13.4, "pin"),
            (3, -12.4, "pin"),
            (6.6, -12.4),
            (7.0, -12.0),
            (7.0, 11.8, "pin"),
            (6.4, 12.4, "pin"),
            (2.6, 12.5, "pin"),
            (2.6, 13.6, "pin"),
        ],
        "red2",
        "x",
        20,
        "l_cell",
    )
    return k.make("bits_battery", m["inside"])


def memory(m, arts):
    """Twelve parity modules of 4 MB, nine chips each, in the sockets of banks A, B and C."""
    k = on_board(arts)
    for u in lay.DRAM_U[:6]:
        for v0, v1 in lay.DRAM_V:
            k.at(u, lay.H - (v0 + v1) / 2, 0, 90)
            z0, z1, t = 4.0, 29.4, 0.65
            k.box(88.9, 2 * t, z1 - z0, "darkgreen", 0, 0, z0, floor=True)
            k.quad(
                [(-44.45, -t - 0.05, z0), (44.45, -t - 0.05, z0), (44.45, -t - 0.05, z1), (-44.45, -t - 0.05, z1)],
                "dram",
            )
            for i in range(9):
                k.box(7.4, 2.4, 15.6, "body", -44.45 + 2 + 84.9 / 9 * (i + 0.5), -t - 1.2, z0 + 7.4)
    return k.make("bits_memory", m["inside"])


def processor(m, arts):
    k = on_board(arts)
    x, y, _w, _d = mid(lay.CPU)
    k.at(x, y).box(45.6, 45.8, 2.6, "ceramic", z=4.9, top="cpu")
    k.quad([(22.8, -22.9, 4.88), (-22.8, -22.9, 4.88), (-22.8, 22.9, 4.88), (22.8, 22.9, 4.88)], "cpu_b")
    for i in range(18):
        for j in range(18):
            if min(i, j, 17 - i, 17 - j) == 0 or (min(i, j, 17 - i, 17 - j) < 4 and (i + j) % 3 == 0):
                k.box(0.5, 0.5, 3.0, "gold", (i - 8.5) * 2.54, (j - 8.5) * 2.54, 1.9)
    return k.make("bits_cpu", m["inside"])


def heat_sink(m, arts):
    """Black pin-fin sink, 14 fins to the rear, with the bright spring clip that lies between them."""
    k = on_board(arts)
    x, y, w, d = mid(lay.CPU)
    k.at(x, y, 7.6).box(w, d, 2.2, "sink", floor=True)
    nx, ny = 14, 12
    for i in range(nx):
        for j in range(ny):
            k.box(2.0, 2.3, 10.2, "sink", (i - (nx - 1) / 2) * w / nx, (j - (ny - 1) / 2) * d / ny, 2.2, taper=0.12)
    for j in (2, 3, 8, 9):
        k.box(w + 1.6, 1.0, 3.0, "clip", 0, (j - (ny - 1) / 2 + 0.5) * d / ny, 9.8)
    k.box(1.0, 21, 2.4, "clip", 0, 0, 9.9)
    return k.make("bits_heatsink", m["inside"])


# --- PDS card ---------------------------------------------------------------------------------


def pds_card(m, arts):
    k = on_card(arts)
    sheet(k, list(lay.CARD_OUTLINE), lay.CW, lay.CH, "card", "card_b")
    chips(k, lay.CARD_CHIPS, cmid)
    smalls(k, lay.CARD_SMALL, lambda a, h: (a, h))
    x, y, w, d = cmid(lay.CARD_PDS)
    k.at(x, y).box(w, d, 9.0, "simmdark", z=0.8, floor=True)
    for i in range(35):
        k.box(0.7, 2.6, 0.5, "pin", (i - 17) * 2.54, d / 2 + 1.2, 0.2)
    for b in lay.CARD_SCSI:  # lying headers that open towards the edge of the card
        x, y, w, d = cmid(b)
        k.at(x, y).box(w - 6, 6, 9.4, "simmdark", 0, -d / 2 + 3, 0.2)
        for z in (0.2, 8.4):
            k.box(w - 6, d - 6, 1.2, "simmdark", 0, 3, z, floor=True)
        for s in (-1, 1):
            k.box(4.4, d, 9.4, "simmdark", s * (w / 2 - 2.2), 0, 0.2, taper=0.4)
        for i in range(25):
            for z in (3.4, 5.9):
                k.box(0.64, 8.0, 0.64, "gold", (i - 12) * 2.54, 1, z)
    a0, h0, a1, h1 = lay.CARD_DB25
    k.at((a0 + a1) / 2, (h0 + h1) / 2).box(a1 - a0, h1 - h0, 11.4, "simmdark", z=0.2)
    for n, *b in lay.CARD_SIMMS:
        x, y, w, d = cmid(b)
        k.at(x, y - d / 2 + 4).box(w, 8.0, 6.4, "simmdark", z=0.2)
        k.label("simm117", w, 8.0, z=6.66)
        for s in (-1, 1):
            k.box(4.0, 14.0, 9.0, "simmdark", s * (w / 2 - 2), 3.0, 0.2, taper=0.4)
            k.box(0.6, 8.0, 3.0, "pin", s * (w / 2 - 4.6), 5.0, 5.0)
    return k.make("bits_pdscard", m["inside"])


def cache(m, arts):
    """Tag module and the two modules of static memory: 512 KB of second-level cache."""
    k = on_card(arts)
    for n, *b in lay.CARD_SIMMS:
        x, y, _w, d = cmid(b)
        k.at(x, y - d / 2 + 4.6, 5.0, 0, 0, 32)  # the module leans over
        k.box(108, 22.0, 1.27, "darkgreen", 0, 9.6, 0, top="tag" if n == "tag" else "sram", floor=True)
        for i in range(5 if n == "tag" else 8):
            q = 104 / (5 if n == "tag" else 8)
            k.box(q * 0.76, 14.4, 2.2, "body", -52 + q * (i + 0.5), 11.0, 1.28)
    return k.make("bits_cache", m["inside"])
