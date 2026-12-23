"""Inside the GT40's processor box: modules, card cage, backplane, H740 supply. Frame of gt40_display.py.

Places: gt40_layout.py. What is measured and what is an estimate: gt40.sources.md, "Inside".
"""

import bits
import geo
import inside as ins
import pipeline as pl
from machines import gt40_layout as lay
from machines.gt40_inside_art import place as parts_of

LEGS = {8: 8, 14: 14, 16: 16, 24: 24, 40: 40}
THICK = 1.6


def metals(a, materials):
    sheet = pl.material("bits", "#ffffff", 0.47, tex=f"{a}/gt40_inside.png", shine=f"{a}/gt40_shine.png")
    return {
        **materials(a),
        "boards": sheet,
        "bits": sheet,
        "zinc": pl.material("zinc", "#c4bc9b", 0.38, 0.55, tex=f"{a}/gt40_chrome.png"),
    }  # fmt: skip


def dip(k, pins, up, kind=0):
    """Low-cost chip: a moulded body and one printed strip of legs on each side."""
    s = k.m
    if not up:
        k.m = s @ bits.Matrix.Rotation(-bits.math.pi / 2, 4, "Z")
    wide = 15.24 if pins >= 24 else 7.62
    ln, b = pins / 2 * 2.54 + 0.8, wide - 1.2
    k.box(b, ln, 3.5, "chip", z=0.6, taper=0.25, top=f"dip{pins}_{kind}")
    a, e = b / 2 - 0.05, wide / 2 + 0.35
    for q in (-1, 1):
        k.quad(
            [
                (q * e, -q * ln / 2, 0.05),
                (q * e, q * ln / 2, 0.05),
                (q * a, q * ln / 2, 2.9),
                (q * a, -q * ln / 2, 2.9),
            ],
            f"legs{pins}",
        )
    k.m = s


def resistor(k, ln, up, col, fine):
    s = k.m
    if up:
        k.m = s @ bits.Matrix.Rotation(bits.math.pi / 2, 4, "Z")
    r = 1.75 if col == "tantal" else 0.95 if col == "diode" else 1.2
    if fine:
        k.m = k.m @ bits.Matrix.Translation((0, 0, r + 0.2))
        k.tube([(r, -ln / 2), (r, ln / 2)], col, "x", 6)
    else:
        k.box(ln, 2 * r, 2 * r, col, z=0.2, taper=0.35)
    k.m = s


def fit(k, q, i, fine=False):
    """One entry of a parts table, standing on the board at k.m."""
    s = k.m
    k.m = s @ bits.Matrix.Translation((q[1], q[2], 0))
    if q[0] == "d":
        dip(k, q[3], q[4], (i * 7 + i // 5) % 11 % 3 if q[3] < 24 else 0)
    elif q[0] == "r":
        resistor(k, q[3], q[4], q[5], fine)
    elif q[0] == "t":
        r, c = q[3], q[4]
        h = 4.6 if c == "small" else 7.0
        k.tube([(r, 0.4), (r, h - 0.5), (r * 0.8, h)], c, "z", 8 if c == "small" else 12)
        if c == "adjust":
            k.box(r * 1.5, 0.9, 0.05, "black", z=h)
    elif q[0] == "b":
        w, d, h, col, top = q[3:]
        k.box(w, d, h, col, z=0.3, top=top)
        if col == "pot":
            k.tube([(1.3, h + 0.3), (1.3, h + 0.9)], "brass", "z", 8)
        elif col == "switch":
            k.tube([(4.4, h + 0.3), (4.4, h + 0.9)], "wwhite", "z", 12)
            k.box(6.6, 1.0, 0.05, "black", z=h + 0.9)
        elif col == "cover":
            for x in (-1, 1):
                for y in (-1, 1):
                    k.tube([(3.4, h + 0.3), (3.4, h + 1.4), (2.4, h + 1.9)], "nylon", "z", 8)
                    k.m = s @ bits.Matrix.Translation((q[1] + x * (w / 2 - 6), q[2] + y * (d / 2 - 6), 0))
    elif q[0] == "j":  # right-angle header in its black shroud, open to the rear
        w, d, h = q[3:]
        k.box(w, 1.2, h, "black", y=-d / 2)
        k.box(w, 1.2, h, "black", y=d / 2)
        k.box(1.4, d, h, "black", x=-w / 2)
        k.box(w, d, 1.2, "black")
        for n in range(20):
            for z in (3.0, 5.6):
                k.box(7, 0.7, 0.7, "gold", x=-w / 2 + 4, y=(n - 9.5) * 2.9, z=z)
    elif q[0] == "p":
        k.box(10.5, 15.5, 1.3, "bright", y=1, z=0.1)
        k.box(10.2, 9.4, 4.4, "transistor", y=-2.4, z=0.1, taper=0.2)
        k.m = k.m @ bits.Matrix.Translation((0, 6, 0))
        k.screw(2.4, 1.4, 1.6)
    elif q[0] == "h":  # two rows of posts on a black strip
        w, d = q[3:]
        k.box(w, d, 3.0, "black", z=0.1)
        for n in range(20):
            for e in (-1, 1):
                t = (n - 9.5) / 20
                k.box(0.8, 0.8, 6.0, "gold", *((t * w, e * 2.6) if w > d else (e * 2.6, t * d)), z=3.0)
    k.m = s


def handles(k, name, w):
    """v = +DEEP/2 is the outer edge. Hex modules: a rail with four clips and a lever at each end (12-10711)."""
    y = lay.DEEP / 2
    kind = lay.BOARDS[name][1]
    if kind == "hex":
        k.box(w - 70, 3.0, 4.4, "rail", y=y + 1.5, z=-2.6, floor=True)
        k.box(w - 70, 7.0, 1.4, "rail", y=y - 2.0, z=1.8, floor=True)
        for x in (-0.245, -0.082, 0.082, 0.245):
            k.box(4.4, 6, 11.6, "clip", x=x * w, y=y + 4, z=-6.0, floor=True)
        for s in (-1, 1):  # flat levers: a bent blade that swings out and works against the cage
            k.at(s * (w / 2 - 25), y + 5.5, 0.4, s * 7)
            k.box(44, 7, 2.4, "lever", z=-1.2, floor=True)
            k.at(s * (w / 2 - 9), y + 8.0, 1.6, s * 13)
            k.box(17, 11, 2.2, "lever", z=-1.2, floor=True, taper=0.3)
            k.at(s * (w / 2 - 40), y - 1.0, 0)
            k.box(12, 9, 5.0, "clip", z=-2.6, floor=True)
        k.at()
        return
    if name == "m930":
        for x in (-0.25, 0.25):
            k.box(20, 14, 8.4, "hgrey", x=x * w, y=y + 5, z=-4.4, floor=True)
        return
    col = "magenta" if name == "m7800" else "hgreen"
    for i in range(4):
        x = (i - 1.5) * w / 4
        k.box(46, 5, 9.0, col, x=x, y=y + 1.5, z=-4.6, floor=True)
        k.box(16, 13, 7.0, col, x=x, y=y + 9, z=-3.6, floor=True, taper=0.6)


def module(m, arts, name):
    """One module in its slot, components up, contacts to the right (the backplane)."""
    slot, kind, w, *_ = lay.BOARDS[name]
    k = bits.Kit(arts["in_uv"], arts["in_rects"])
    for i, q in enumerate(parts_of(name)):
        k.at()
        fit(k, q, i, name == "a320")
    k.at()
    handles(k, name, w)
    body = k.make("bits_" + name, m["bits"])
    pcb = ins.plate(m, arts["in_boards"], name, name, -w / 2, w / 2, -lay.DEEP / 2, lay.DEEP / 2, 0.0, thick=THICK)
    for o in (body, pcb):  # u -> +y, v -> -x
        geo.move(o, (lay.CAGE_X, lay.CAGE_Y + lay.SHIFT[kind], lay.slot_z(slot)), (0, 0, 90))
    return [body, pcb]


def shield_plate(m):
    """Bare plate in the free half of slot 4, over the terminator: "memory shield" in the manual's figure."""
    y = lay.CAGE_Y + lay.SHIFT["dual"]
    return [geo.box("bits_shield", (lay.DEEP - 14, 128, 1.2), (lay.CAGE_X - 6, y, lay.slot_z(4) - 1.2), m["bits"], 0)]


# --- the box ------------------------------------------------------------------------------------------------


def cage(m, arts):
    """Frame of the top, right wall, card guides, backplane with its rail, console bracket."""
    k = bits.Kit(arts["in_uv"], arts["in_rects"])
    w, d = 432.0, 433.0
    x0, x1, y0, y1 = -189.0, 194.0, 20.0, 404.0
    for a, b, c, e in ((-w / 2, w / 2, 0, y0), (-w / 2, w / 2, y1, d), (-w / 2, x0, y0, y1), (x1, w / 2, y0, y1)):
        k.box(b - a, e - c, 1.4, "frame", (a + b) / 2, (c + e) / 2, 128.2, floor=True)
    for a, b, c, e in (
        (x0, x1, y0, y0 + 1.2),
        (x0, x1, y1 - 1.2, y1),
        (x1 - 1.2, x1, y0, y1),
    ):  # turned-down edge of the opening
        k.box(b - a, e - c, 8, "frame", (a + b) / 2, (c + e) / 2, 120.2, floor=True)
    for x in (-165.6, 165.6):  # receptacles of the four quarter-turn fasteners
        for y in (10.0, 416.0):
            k.at(x, y, 129.6)
            k.box(14, 14, 0.8, "bright")
            k.tube([(4.2, 0.8), (4.2, 0.95)], "black", "z", 10)
    k.at()
    k.box(1.4, d - 26, 124, "frame", w / 2 - 0.8, d / 2, 3.4, floor=True)
    # card guides at both ends and between the two halves of the cage
    for n in range(1, 10):
        z = lay.slot_z(n)
        for y in (14.6, 418.4):
            k.box(150, 5.2, 2.0, "guide", lay.CAGE_X - 14, y, z + 0.5, floor=True)
            k.box(150, 5.2, 2.0, "guide", lay.CAGE_X - 14, y, z - 3.9, floor=True)
    for x in (-190.0, -40.0):
        for y in (12.4, 420.6):
            k.box(9, 1.6, 117, "guide", x, y, 8.4)
    # backplane: nine slots of six blocks
    for r in range(6):
        y = 17.2 + (r + 0.5) * 66.4
        k.box(17, 65.6, 118, "block", 9.5, y, 4.0)
        for x, s, rect in ((0.9, -1, "slots"), (18.2, 1, "wrap")):
            k.quad(
                [(x, y - s * 32.8, 2.4), (x, y + s * 32.8, 2.4), (x, y + s * 32.8, 122), (x, y - s * 32.8, 122)], rect
            )
        for n in range(0, 9):  # rows of posts that stand out of the wrap side
            for zz in (0, 3.8):
                k.box(7, 58, 0.7, "wrap", 21.8, y, 112.2 - n * lay.PITCH - zz, floor=True)
    k.box(30, 390, 2.0, "bright", 16, 216, 122.6, floor=True)
    k.box(2, 390, 7, "bright", 1.8, 216, 116, floor=True)
    k.quad([(28.4, 209, 124.75), (28.4, 355, 124.75), (7.4, 355, 124.75), (7.4, 209, 124.75)], "raillabel")
    for y in (28, 86, 205, 393):
        k.at(25, y, 124.6)
        k.screw(3.0, 0, 1.6)
    k.at()
    for y in (86, 205, 326):  # straps from the rail to the floor
        k.box(2, 11, 116, "bright", 33, y, 3.4)
        k.box(8, 11, 1.4, "bright", 31, y, 119, floor=True)
    for y, n in ((372, 2), (214, 3), (48, 5)):  # push-on tabs of the supply leads
        for i in range(n):
            k.box(13, 6.4, 2.2, "wred" if i % 3 else "wblack", 31, y + (i - n / 2) * 11, 34 + 13 * (i % 3), floor=True)
    return [k.make("bits_cage", m["bits"])]


def harness(k, pts, cols, r=1.1, gap=2.3):
    for i, c in enumerate(cols):
        o = (i - (len(cols) - 1) / 2) * gap
        k.wire(
            ins.smooth(
                [(p[0], p[1] + (o if q % 2 else 0), p[2] + (o if not q % 2 else 0.4 * o)) for q, p in enumerate(pts)], 4
            ),
            r,
            c,
            5,
        )


def wall_harness(m, arts):
    """Red leads with white ties along the right wall, from the supply's rear end to the front."""
    k = bits.Kit(arts["in_uv"], arts["in_rects"])
    x = 203.0
    for i in range(4):
        z = 99 + (i // 2) * 2.6
        k.wire(
            ins.smooth(
                [(x + (i % 2) * 2.6, y, z + (3 if j % 2 else 0)) for j, y in enumerate((60, 120, 190, 260, 330, 392))],
                4,
            ),
            1.2,
            "wred",
            5,
        )
    for y in (112, 186, 262, 336):
        k.box(9, 2.6, 8.5, "nylon", x + 1.2, y, 96.5, floor=True)
    return [k.make("bits_harness", m["bits"])]


RIBBON = (-200.0, -150.0)  # x of the console's flat cable where it runs forward on the floor of the cage


def console_board(m, arts):
    """Board of the KY11-J console behind its switches: only its place is known, so it stays plain."""
    k = bits.Kit(arts["in_uv"], arts["in_rects"])
    k.box(440, 1.6, 62, "laminate", 0, -17.0, 62.0, floor=True)
    k.box(58, 7, 9, "black", sum(RIBBON) / 2, -12.6, 66.0, floor=True)
    return [k.make("bits_consoleboard", m["bits"])]


def ribbon(m, arts):
    """Flat cable of the console: folded under the lowest module, forward on the floor, up and out through the front plate.
    Its two ends at the module and at the console are seen or named; the way between them is an estimate."""
    k = bits.Kit(arts["in_uv"], arts["in_rects"])
    (a, b), y = RIBBON, lay.CAGE_Y + lay.uv("m7260", 1050, 445)[0]
    for n in range(12):  # stripes of the ribbon
        c = "ribbon" if n % 2 else "wgrey"
        t0, t1 = n / 12, (n + 1) / 12
        x0, x1 = a + (b - a) * t0, a + (b - a) * t1
        f0, f1 = y - 25 + 50 * t0, y - 25 + 50 * t1  # folded at 45 degrees
        rows = [((-219.0, f0, 6.3), (-219.0, f1, 6.3)), ((x0, f0, 6.3), (x1, f1, 6.3)), ((x0, f0, 5.6), (x1, f1, 5.6))]
        rows += [((x0, q, z), (x1, q, z)) for q, z in ((8, 5.6), (4.5, 9), (4.5, 50), (2.5, 52.6), (-2.4, 52.8))]
        idx = [k._add(r) for r in rows]
        for p, q in zip(idx, idx[1:], strict=False):
            k.poly([p, p + 1, q + 1, q], c)
    return [k.make("bits_ribbon", m["bits"])], (-219.0, y, 6.3), ((a + b) / 2, -2.4, 52.8)


def ribbon_plug(m, arts):
    """Plug of the console's flat cable on the lowest module."""
    k = bits.Kit(arts["in_uv"], arts["in_rects"])
    u, v = lay.uv("m7260", 1050, 445)
    k.box(12, 62, 4.2, "black", lay.CAGE_X - v, lay.CAGE_Y + u, lay.slot_z(9) + 2.2, floor=True)
    return [k.make("bits_ribbonplug", m["bits"])], (lay.CAGE_X - v, lay.CAGE_Y + u, lay.slot_z(9) + 4.6)


def bends(m, arts, places):
    """Round joints where a folded cable meets the piece that stays on the desk."""
    k = bits.Kit(arts["in_uv"], arts["in_rects"])
    for p, r, col in places:
        k.at(*p)
        q = [bits.math.pi * (i / 6 - 0.5) for i in range(1, 6)]
        k.tube([(r * bits.math.cos(a), r * bits.math.sin(a)) for a in q], col, "x", 10)
    return [k.make("bits_bend", m["bits"])]


def scope_plug(m, arts):
    """P3: 40-way Berg housing on the edge of the A320, cable to the rear."""
    k = bits.Kit(arts["in_uv"], arts["in_rects"])
    u, v = lay.uv("a320", 1405, 483)
    x, y, z = lay.CAGE_X - v, lay.CAGE_Y + u, lay.slot_z(1)
    k.box(60, 14, 6.8, "black", x, y + 1.0, z + 1.6, floor=True)
    return [k.make("bits_p3", m["bits"])], (x, y + 8, z + 5)


# --- H740 ------------------------------------------------------------------------------------------------------


def to3(k, x, y, z, big=True):
    s = 1.0 if big else 0.62
    k.at(x, y, z)
    k.box(26 * s, 14 * s, 1.6, "to3", taper=0.2)
    k.box(16 * s, 24 * s, 1.6, "to3", taper=0.2)
    k.tube([(10.4 * s, 1.6), (10.4 * s, 7.4 * s), (9.4 * s, 8.4 * s)], "to3", "z", 16)
    for q in (-1, 1):
        k.at(x + q * 15 * s, y, z)
        k.screw(2.4 * s, 1.2, 1.4)
    k.at()


def supply(m, arts):
    """H740: fan in front, regulator board with its finned heat sink, transformer at the rear."""
    k = bits.Kit(arts["in_uv"], arts["in_rects"])
    x0, x1, y0, y1 = lay.SX0, lay.SX1, lay.SY0, lay.SY1
    cx, z = (x0 + x1) / 2, lay.REG_Z
    k.box(x1 - x0, y1 - y0, 1.6, "frame", cx, (y0 + y1) / 2, 5.0, floor=True)
    for x in (x0 + 0.8, x1 - 0.8):
        k.box(1.6, y1 - 68, 68, "frame", x, (68 + y1) / 2, 6.4)
    # fan on the y axis: black frame, hub and five blades
    fa, fb = lay.FAN_Y
    fy = (fa + fb) / 2
    s = 119.0
    for dx, dz, w, h in ((-1, 0, 4, s), (1, 0, 4, s), (0, 0, s, 4), (0, 1, s, 4)):
        k.box(w, fb - fa, h, "rubber", cx + dx * (s / 2 - 2), fy, 6.6 + (dz * (s - 4)), floor=True)
    for sx in (-1, 1):
        for sz in (0, 1):
            k.box(20, fb - fa, 20, "rubber", cx + sx * (s / 2 - 10), fy, 6.6 + sz * (s - 20), floor=True)
    k.at(cx, fa + 6, 6.6 + s / 2)
    k.tube([(20, 0), (20, fb - fa - 12)], "rubber", "y", 16)
    for i in range(5):
        k.at(cx, fy, 6.6 + s / 2, 0, i * 72)
        n = k._add([(-9, -10, 19), (11, 9, 19), (17, 10, 53), (-15, -11, 53)])
        k.poly([n, n + 1, n + 2, n + 3], "small")
        k.poly([n + 3, n + 2, n + 1, n], "small")
    # regulator board and what stands on it; the pixels are those of the assembly drawing, front at the left
    ya, yb = lay.REG_Y
    k.at()

    def at(px, py):
        return x0 + 2 + (py - 200) * 125 / 380, ya + (px - 611) * (yb - ya) / 769

    hx, hy0, hy1 = cx, at(655, 0)[1], at(1030, 0)[1]
    k.box(118, hy1 - hy0, 5, "sinkblack", hx, (hy0 + hy1) / 2, z + 5)
    n = 17
    for i in range(n):  # fins along the middle of the sink, the transistors at its sides
        k.box(2.0, hy1 - hy0, 17, "sinkblack", hx + (i - (n - 1) / 2) * 3.7, (hy0 + hy1) / 2, z + 10, taper=0.5)
    for px, row in ((740, 0), (820, 0), (938, 0), (713, 1), (803, 1), (933, 1)):
        x = x0 + 18 if row == 0 else x1 - 18
        if px == 713:  # bridge rectifier: a square block
            k.box(22, 22, 9, "to3", x, at(px, 0)[1], z + 10, taper=0.4)
        else:
            to3(k, x, at(px, 0)[1], z + 10)
    k.at(x0 + 18, at(676, 0)[1], z + 10)
    k.tube([(7.5, 0), (7.5, 6), (6.5, 6.8)], "bright", "z", 14)
    for py in (220, 288, 495, 567):  # C3, C6, C13, C10
        x, y = at(1110, py)
        k.at(x, y)
        k.box(9.0, 24, 14, "capgreen", z=z + 0.4, taper=0.6)
        k.box(9.3, 5, 14.3, "nylon", z=z + 0.4, y=-7)
    for px, py in ((1060, 330), (1060, 455)):  # chokes
        x, y = at(px, py)
        k.at(x, y, z)
        k.tube([(4, 0.3), (12, 0.3), (12, 11), (4, 11)], "kraft", "z", 14)
    for px, py, w, h in ((1183, 250, 7, 16), (1183, 540, 7, 16), (1240, 260, 16, 7), (1250, 520, 7, 16)):
        x, y = at(px, py)
        k.at(x, y)
        k.box(w, h, 7, "wwhite", z=z + 0.6)
    x, y = at(1183, 337)
    k.at(x, y, z)
    k.tube([(5.5, 0.4), (5.5, 7.4), (4.6, 8)], "can", "z", 14)
    for i in range(22):
        px, py = 1150 + (i * 53) % 205, 214 + (i * 97) % 350
        x, y = at(px, py)
        k.at(x, y, z)
        resistor(k, 9.5 if i % 3 else 6.4, i % 2, ("res", "res2", "diode", "tantal")[i % 4], True)
    for py in (318, 357, 430, 470):  # screws of the big capacitors under the board
        k.at(*at(1323, py), z)
        k.screw(4.2, 0.2, 3.0)
    for py in (260, 330, 440, 520):
        x, y = at(1340, py)
        k.at(x, y - 24)
        k.tube([(16, 24), (17, 25), (17, 78), (16, 79)], "wblue", "z", 16)
    k.at()
    k.box(96, 13, 22, "phenol", cx, ya - 7, z - 14, floor=True)  # fuse holders at the front edge
    for q in (-1, 1):
        k.at(cx + q * 24, ya - 8, z + 12)
        k.tube([(3.4, -15), (3.4, -10), (3.0, -10), (3.0, 10), (3.4, 10), (3.4, 15)], "wwhite", "x", 10)
    k.at()
    # transformer: dark core, winding wrapped in paper
    ty = (yb + 14 + y1) / 2
    k.box(112, 62, 58, "core", cx, ty, 8)
    n = 12
    prof = [
        (bits.math.cos(bits.math.pi * i / n) * 45, 66 + bits.math.sin(bits.math.pi * i / n) * 18) for i in range(n + 1)
    ]
    for (a, za), (b, zb) in zip(prof, prof[1:], strict=False):
        k.quad(
            [(cx + a, ty - 20, za), (cx + b, ty - 20, zb), (cx + b, ty + 20, zb), (cx + a, ty + 20, za)][::-1],
            "kraftwind",
        )
    for s, rev in ((-20, 1), (20, -1)):
        i = k._add([(cx + a, ty + s, zz) for a, zz in prof])
        k.poly(list(range(i, i + n + 1))[::rev][::-1], "kraft")
    ob = k.make("bits_supply", m["bits"])
    pcb = ins.plate(m, arts["in_boards"], "reg", "reg", x0 + 2, x1 - 2, ya, yb, z)
    return [ob, pcb]
