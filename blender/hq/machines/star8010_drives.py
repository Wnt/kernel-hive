"""Units inside the 8010's cabinet: floppy drive, rigid disk, power supply, mains board, fans, transformer, filter.
Places: star8010_layout.py. What is seen in a photo and what is only drawn or estimated: star8010.sources.md, "Inside"."""

import math

import geo
from inside import cable
from machines import star8010_cards as kc
from machines import star8010_layout as lay
from machines import star8010_unit as unit

bar, facing, rod, hexscrew, sheet, square = kc.bar, kc.facing, kc.rod, kc.hexscrew, kc.sheet, kc.square


def ring(k, r0, r1, axis, a, b, p, q, col, n=32):
    """Tube wall: open in the middle."""
    k.at(*{"x": (0, p, q), "y": (p, 0, q), "z": (p, q, 0)}[axis])
    rows = []
    for r, d in ((r0, a), (r1, a), (r1, b), (r0, b)):
        pts = [(r * math.cos(math.tau * i / n), r * math.sin(math.tau * i / n)) for i in range(n)]
        rows.append(k._add([{"x": (d, u, v), "y": (v, d, u), "z": (u, v, d)}[axis] for u, v in pts]))
    for s, t in zip(rows, [*rows[1:], rows[0]], strict=True):
        for i in range(n):
            j = (i + 1) % n
            k.poly([s + i, s + j, t + j, t + i], col)


# --- floppy drive ---------------------------------------------------------------------


def bracket(m, uv, rects, s):
    """Side plate of the drive, its foot turned inwards (figure 4-5, items 2 and 5); slots along the foot, opening near the front."""
    x, y0, y1, z0, z1 = lay.SIDE_PLATE
    loop = [
        (y0, z0),
        (y0 + 72, z0),
        (y0 + 76, z0 + 5),
        (y0 + 104, z0 + 5),
        (y0 + 108, z0),
        (y1 - 12, z0),
        (y1, z0 + 12),
        (y1, z1),
        (y0, z1),
    ]
    a, b = sorted((s * x, s * (x - 1.6)))
    hole = square(y0 + 16, y0 + 42, z0 + 62, z0 + 118, 5)
    return [sheet("bracket", m["metal"], uv, rects, loop, [hole], a, b, "frame")]


def bracket_bits(k, s):
    x, y0, y1, z0, z1 = lay.SIDE_PLATE
    bar(k, *sorted((s * 109.5, s * (x - 1.7))), y0 + 40, y1 - 14, 472.6, 474.2, "frame")
    for y in (150, 290):
        bar(k, *sorted((s * (x - 3), s * (x - 1.7))), y - 8, y + 8, 474.2, z0 + 4, "frame")
    for y in (110, 280):
        hexscrew(k, s * 121, y, 474.2, "z")
    if s < 0:
        return
    facing(k, "r", 88, 245, 507, 579, x + 0.1, "matrix")
    bar(k, x, x + 0.9, 255, 326, 521, 545, "tinplate")
    for y in (258.5, 322.5):
        k.at(x + 0.9, y, 533).tube([(1.9, 0), (1.4, 0.9)], "alu", "x", 8)
    for y in (221, 301):  # nylon mounts the looms were tied to
        bar(k, x, x + 1.2, y - 13, y + 13, 477.5, 503, "nylon")
        for q in (482, 494):
            bar(k, x + 1.2, x + 2.6, y - 9, y + 9, q, q + 5, "nylon")


def floppy_body(k):
    """Shugart type 8 inch drive behind its bezel. The outline and the order of its units follow figure 4-5; sizes ESTIMATE."""
    x0, x1, y0, y1, z0, z1 = lay.DRIVE
    c = "cast"
    bar(k, x0, x1, y0, y1, z0, z0 + 10, c)
    for a, b in ((x0, x0 + 9), (x1 - 9, x1)):
        bar(k, a, b, y0, y0 + 205, z0 + 10, z1 - 26, c)
        bar(k, a, b, y0 + 205, y1, z0 + 10, z0 + 52, c)
    bar(k, x0 + 9, x1 - 9, y0, y0 + 14, z0 + 10, z0 + 38, c)
    bar(k, x0 + 9, x1 - 9, y0 + 6, y0 + 10, z1 - 42, z1 - 22, "matt")
    bar(k, x0 + 3, x1 - 3, y0 - 1.2, y0 + 0.1, z0, z0 + 38, "matt")  # black front face behind the joint of the bezel
    bar(k, x0 + 9, x1 - 9, y0 + 198, y0 + 206, z0 + 10, z0 + 74, c)
    for s in (-1, 1):  # screws and stiffening ribs on the outside of the casting
        for y in (y0 + 24, y0 + 96, y0 + 176):
            bar(k, *sorted((s * (x1 - 0.2), s * (x1 + 0.7))), y - 3, y + 3, z0 + 10, z1 - 30, c)
        for y, z in ((y0 + 50, z0 + 5), (y0 + 150, z0 + 5), (y0 + 260, z0 + 30)):
            k.at(s * x1, y, z).tube([(4, 0), (4, s * 0.4)], "matt", "x", 12)
    # disk guides, clamp arm over the spindle, head carriage on two rods, stepper at the rear
    for s in (-1, 1):
        bar(k, *sorted((s * 99, s * 84)), y0 + 14, y0 + 198, z0 + 46, z0 + 50, "matt")
        rod(k, 3.2, "y", y0 + 104, y0 + 198, s * 26, z0 + 44, "tinplate")
    rod(k, 19, "z", z0 + 10, z0 + 52, 0, y0 + 72, "tinplate", 28)
    rod(k, 23, "z", z0 + 58, z0 + 74, 0, y0 + 72, "matt", 28)
    bar(k, -84, 84, y0 + 46, y0 + 56, z0 + 80, z0 + 86, "tinplate")
    bar(k, -13, 13, y0 + 46, y0 + 104, z0 + 74, z0 + 80, "tinplate")
    bar(k, -36, 36, y0 + 118, y0 + 160, z0 + 36, z0 + 54, c)
    bar(k, -16, 16, y0 + 110, y0 + 168, z0 + 60, z0 + 70, "matt")
    rod(k, 4, "y", y0 + 100, y0 + 206, 0, z0 + 28, "brass")
    rod(k, 28, "y", y0 + 206, y0 + 254, 0, z0 + 40, "motor", 28)
    # drive motor at the right of the rear, standing, its cooling fan on top; the capacitor beside it
    cx, cy = x1 - 48, y1 - 52
    rod(k, 43, "z", z0 + 10, z0 + 74, cx, cy, "motor", 32)
    rod(k, 36, "z", z0 + 74, z0 + 82, cx, cy, "tinplate", 28)
    ring(k, 41, 43, "z", z0 + 82, z0 + 100, cx, cy, "tinplate")
    for i in range(10):
        a = math.tau * i / 10
        k.at(cx, cy, z0 + 84, math.degrees(a)).box(26, 1.2, 13, "alu", x=25)
    rod(k, 12, "z", z0 + 82, z0 + 97, cx, cy, "alu", 18)
    rod(k, 17, "y", y1 - 92, y1 - 14, x0 + 34, z0 + 29, "alu", 22)
    rod(k, 17.4, "y", y1 - 14, y1 - 8, x0 + 34, z0 + 29, "matt", 22)
    # control board over the left half of the rear
    a0, a1, b0, b1, zz = x0 + 4, x0 + 128, y0 + 212, y1 - 2, z0 + 66
    bar(k, a0, a1, b0, b1, zz, zz + 1.6, "green_edge")
    k.at((a0 + a1) / 2, (b0 + b1) / 2, zz + 1.65).label("floppyboard", a1 - a0, b1 - b0)
    for i in range(4):
        for j in range(4):
            k.at(a0 + 18 + 28 * i, b0 + 16 + 22 * j, zz + 1.7).box(19, 6.4, 4.4, "chip", taper=0.3)
    bar(k, a0 + 14, a0 + 80, b1 - 12, b1 - 2, zz + 1.6, zz + 11, "header")
    for q in ((a0 + 5, b0 + 5), (a1 - 5, b0 + 5), (a0 + 5, b1 - 5), (a1 - 5, b1 - 5)):
        rod(k, 3, "z", z0 + 50, zz + 3.2, *q, "tinplate", 8)


# --- rigid disk ------------------------------------------------------------------------


def disk_cover(m, uv, rects):
    """Zinc sheet box open to the left: broad side with a window, the round hole over the motor's pulley and four slots."""
    x0, x1, y0, y1, z0, z1 = lay.DISK
    cy, cz, r = lay.DISK_HOLE
    ring_ = [(cy + r * math.cos(math.tau * i / 40), cz + r * math.sin(math.tau * i / 40)) for i in range(40)]
    holes = [square(*lay.DISK_WINDOW, 5), ring_] + [
        square(y - w / 2, y + w / 2, 160, 208, 3.5) for y, w in lay.DISK_SLOTS
    ]
    side = sheet("cover", m["metal"], uv, rects, square(y0, y1, z0, z1), holes, x1 - 1.4, x1, "steel")
    rest = [
        ((x0 + 6, x1 - 1.4), (y0, y1), (z1 - 1.4, z1)),
        ((x0 + 40, x1 - 1.4), (y0, y1), (z0, z0 + 1.4)),
        ((x1 - 14, x1 - 1.4), (y1 - 1.4, y1), (z0 + 1.4, z1 - 1.4)),
    ]
    parts = [side]
    for q in rest:
        ob = unit.slab(*q, 0, m["metal"], "bits_cover")
        layer = kc.pl.layer(ob.data, "art").data
        for d in layer:
            d.uv = uv["steel"]
        parts.append(ob)
    return parts


def disk_cover_bits(k):
    x1 = lay.DISK[1]
    for y, z in lay.DISK_SCREWS:
        k.at(x1, y, z).tube([(4.4, 0), (4.4, 1), (3, 2.2)], "tinplate", "x", 12)
    y0, y1, z0, z1 = lay.LABEL
    facing(k, "r", y0, y1, z0, z1, x1 + 0.1, "disk_label")
    bar(k, x1 - 1.4, x1 + 0.2, lay.DISK[3] - 6, lay.DISK[3] + 0.4, lay.DISK[4] + 4, lay.DISK[5] - 4, "matt")


def disk_clips(m, uv, rects):
    """Yellow chromate brackets that hold the drive on the frame."""
    f = unit.FRAME
    y0, y1, z0, z1 = lay.TOP_CLIP
    a, b, c, d = lay.FOOT_CLIP
    top = sheet(
        "clip", m["metal"], uv, rects, square(y0, y1, z0, z1), [], f + 0.1, f + 1.6, "gold", "gold", (y0, y1, z0, z1)
    )
    foot = sheet("clip", m["metal"], uv, rects, square(a, b, c, d), [], f + 0.1, f + 1.6, "gold")
    return [top, foot]


def disk_clip_bits(k):
    f = unit.FRAME
    y0, y1, _, _ = lay.TOP_CLIP
    a, b, _, d = lay.FOOT_CLIP
    for y, z in ((y0 + 9, 366), (y1 - 9, 366), ((a + b) / 2, 131)):
        k.at(f + 1.6, y, z).tube([(4.6, 0), (4.6, 1.8), (3.8, 2.4)], "tinplate", "x", 6)
    bar(k, lay.DISK[1] - 6, f + 1.6, y0, y1, 348.0, 349.4, "gold")
    bar(k, lay.DISK[1] - 6, f + 1.6, a, b, d - 1.6, d, "gold")


def disk(k):
    """10 MB drive of the Shugart SA1000 kind: round casting with the spindle to the right, motor at the upper rear, belt between."""
    x0, _, y0, y1, z0, z1 = lay.DISK
    y0, y1, z0, z1 = y0 + 3, y1 - 3, z0 + 3, z1 - 3
    c = "casting"
    cy, cz, r = 172.0, 246.0, 91.0
    k.at(0, cy, cz).tube(
        [(r + 6, x0 + 20), (r + 6, x0 + 30), (r, x0 + 31), (r, x0 + 66), (r - 8, x0 + 74), (46, x0 + 76)], c, "x", 48
    )
    for i in range(8):  # ribs of the casting
        a = math.tau * (i + 0.5) / 8
        p, q = [(cy + s * math.cos(a), cz + s * math.sin(a)) for s in (34, r - 6)]
        k.at().wire([(x0 + 75, *p), (x0 + 75, *q)], 2.6, c, 4)
    bar(k, x0 + 20, x0 + 34, y0, y1 - 40, z0 + 14, z1 - 12, c)  # base plate behind it
    bar(k, x0 + 34, x0 + 62, y0 + 6, y0 + 62, z0 + 30, z1 - 14, c)  # head actuator's housing, seen in the window
    k.at(x0 + 62, y0 + 60, 252).tube([(26, 0), (26, 4), (20, 7), (8, 7)], c, "x", 28)
    k.at(x0 + 62, y0 + 12, 305).tube([(5, 0), (5, 12), (2, 12)], c, "x", 14)
    # spindle pulley, motor and its pulley, belt
    k.at(0, cy, cz).tube([(30, x0 + 76), (30, x0 + 92), (27, x0 + 93), (10, x0 + 93)], "tinplate", "x", 32)
    my, mz = 320.0, 294.0
    rod(k, 42, "x", x0 + 4, x0 + 76, my, mz - 4, "motor", 36)
    k.at(0, my, mz - 4).tube([(42, x0 + 76), (30, x0 + 82), (12, x0 + 82)], "motor", "x", 36)
    rod(k, 14.0, "x", x0 + 82, x0 + 112, my, mz, "alu", 32)
    k.at(0, my, mz)
    n = 28
    face = k._add([(x0 + 112.05, 15 * math.cos(math.tau * i / n), 15 * math.sin(math.tau * i / n)) for i in range(n)])
    u0, v0, u1, v1 = k.rects["pulley"][0]
    k.poly(
        [face + i for i in range(n)],
        [
            (
                (u0 + u1) / 2 + math.cos(math.tau * i / n) * (u1 - u0) * 0.49,
                (v0 + v1) / 2 + math.sin(math.tau * i / n) * (v1 - v0) * 0.49,
            )
            for i in range(n)
        ],
    )
    dy, dz = my - cy, mz - cz
    d = math.hypot(dy, dz)
    for s in (-1, 1):  # flat belt, both runs
        o = (-dz / d * s, dy / d * s)
        p = [(cy + o[0] * 30.4, cz + o[1] * 30.4), (my + o[0] * 14.4, mz + o[1] * 14.4)]
        b = k.at()._add([(x, *q) for q in p for x in (x0 + 84, x0 + 92)])
        k.poly([b, b + 1, b + 3, b + 2], "belt")
        k.poly([b, b + 2, b + 3, b + 1], "belt")
    # black belt guard round the motor's pulley and the lever of the spindle lock (seen through the round hole)
    bar(k, x0 + 78, x0 + 81, my - 60, my + 34, mz - 36, mz + 36, "matt")
    bar(k, x0 + 100, x0 + 103, my - 40, my - 15, mz - 4, mz + 4, "tinplate")
    bar(k, x0 + 100.5, x0 + 103.2, my - 34, my - 20, mz - 1.5, mz + 1.5, "matt")
    k.at(x0 + 103, my - 34, mz).tube([(3, 0), (3, 2)], "tinplate", "x", 8)
    k.at(x0 + 81, my - 32, mz - 12).tube([(4, 0), (4, 5), (2.4, 5), (2.4, 9)], "tinplate", "x", 8)
    # mains plug on its gold bracket behind the window, spare wires
    bar(k, x0 + 72, x0 + 74, 84, 100, 250, 296, "gold")
    bar(k, x0 + 74, x0 + 96, 62, 96, 262, 283, "nylon")
    for i, w in enumerate(("wyellow", "wgreen", "wwhite")):
        cable(
            k.at(),
            [(x0 + 94, 94, 266 + 6 * i), (x0 + 98, 103, 276 + 6 * i), (x0 + 88, 98, 306 + 3 * i), (x0 + 70, 88, 322)],
            1.5,
            w,
            5,
            4,
        )
    bar(k, x0 + 76, x0 + 76.4, 77, 92, 181, 206, "matt")
    # motor capacitor and the small motor control board below
    rod(k, 16, "y", 262, 330, x0 + 44, z0 + 22, "alu", 20)
    rod(k, 16.5, "y", 330, 337, x0 + 44, z0 + 22, "matt", 20)
    bar(k, x0 + 72, x0 + 73.6, 216, 344, z0 + 6, z0 + 62, "green_edge")
    facing(k, "r", 216, 344, z0 + 6, z0 + 62, x0 + 73.65, "supplyboard")
    for i in range(4):
        rod(k, 5 - i % 2, "x", x0 + 73.6, x0 + 88, 228 + 26 * i, z0 + 20 + 12 * (i % 3), "cap", 12)
    # control board along the left side, its connectors for the two flat cables at the front
    bar(k, x0 + 9, x0 + 10.6, y0 + 4, y1 - 12, z0 + 6, z1 - 6, "green_edge")
    facing(k, "l", y0 + 4, y1 - 12, z0 + 6, z1 - 6, x0 + 8.95, "diskboard")
    for i in range(9):
        for j in range(6):
            if (i * 5 + j * 3) % 7 != 0:
                bar(
                    k,
                    x0 + 5.0,
                    x0 + 9,
                    y0 + 48 + 25 * i,
                    y0 + 67 + 25 * i,
                    z0 + 22 + 26 * j,
                    z0 + 28.4 + 26 * j,
                    "chip",
                )
    for z, h in ((z0 + 118, 26), (z0 + 66, 32)):
        bar(k, x0 + 1.4, x0 + 9, y0 + 8, y0 + 18, z - h, z + h, "header")
    for y in (y0 + 10, y1 - 18):
        for z in (z0 + 12, z1 - 12):
            rod(k, 3, "x", x0 + 7, x0 + 20, y, z, "tinplate", 8)


# --- power supply ------------------------------------------------------------------------


def supply_plate(m, uv, rects):
    """Its right side: a yellow chromate plate with a notch for J1 and two openings for the 5 volt terminals."""
    y0, y1, z0, z1 = lay.PSU_PLATE
    _, b, c, d = lay.J1
    f = unit.FRAME
    loop = [(y0, z0), (y1, z0), (y1, z1), (y0, z1), (y0, d), (b, d), (b, c), (y0, c)]
    return [
        sheet(
            "supply",
            m["metal"],
            uv,
            rects,
            loop,
            [square(*t, 2) for t in lay.TERMINALS],
            f - 2,
            f - 0.4,
            "gold",
            "psu",
            lay.PSU_PLATE,
        )
    ]


def supply(k):
    x0, x1, y0, y1, z0, z1 = lay.PSU
    f = unit.FRAME
    t = 1.4
    x1 -= 0.6
    for q in (
        (x0, x1, y0, y0 + t, 368, z1),
        (x0, x1, y0, y0 + t, z0, 288),
        (x0, x1 - 22, y0, y0 + t, 288, 368),
        (x0, x1, y1 - t, y1, z0, z1),
        (x0, x1, y0 + t, y1 - t, z0, z0 + t),
        (x0, x0 + t, y0 + t, y1 - t, z0 + t, z1),
    ):
        bar(k, *q, "frame")
    # top is open but for the fan's plate (figure 4-4): a fan lying at the front, the two boards standing behind the side plate
    ya, yb = y0 + t, y1 - t
    bar(k, x0 + t, x1, ya, yb, z1 - 40, z1 - 38.6, "frame")
    cx, cy = x0 + 62, y0 + 62
    fan(k, cx, cy, z1 - 38, 119, 34)
    for x, n in ((x1 - 12, 0), (x0 + 24, 1)):
        bar(k, x, x + 1.6, ya + 2, yb - 2, z0 + 6, z1 - 42, "green_edge")
        for way, at in (("r", x + 1.65), ("l", x - 0.05)):
            facing(k, way, ya + 2, yb - 2, z0 + 6, z1 - 42, at, "supplyboard")
    for i, (y, z, r) in enumerate(
        ((452, 300, 17), (492, 300, 17), (532, 300, 17), (452, 360, 12), (486, 360, 12), (520, 372, 14))
    ):
        rod(k, r, "x", x0 + 26, x0 + 78 + 6 * (i % 2), y, z, "bluecap" if i < 3 else "cap", 20)
    bar(k, x0 + 30, x0 + 92, 440, 500, 410, 462, "lam")
    for i in range(6):  # heat sink across the rear
        bar(k, x0 + 100 + 9 * i, x0 + 102 + 9 * i, 512, yb - 2, 300, 470, "alu")
    bar(k, x0 + 98, x0 + 152, 508, 512, 300, 470, "alu")
    # J1 in the notch, J2 and J3 on the front wall
    b, c, d = lay.J1[1:]
    bar(k, x1 - 20, x1 + 0.4, y0 + 4, b - 1, c + 2, d - 2, "j1")
    for i in range(11):
        k.at(x1 + 0.4, y0 + 11, c + 7 + 6.2 * i).tube([(1.8, 0), (1.8, 0.3)], "matt", "x", 6)
    for x, z in lay.J23:
        bar(k, x - 9, x + 9, y0 - 6, y0, z - 9, z + 9, "nylon")
    # 5 volt terminals: a block and a hexagon bolt in each opening
    for a, b, c, d in lay.TERMINALS:
        bar(k, f - 22, f - 8, a + 2, b - 2, c + 2, d - 2, "tinplate")
        k.at(f - 8, (a + b) / 2, (c + d) / 2).tube([(6.4, 0), (6.4, 8.4), (4.4, 8.4), (4.4, 11.4)], "tinplate", "x", 6)
    ya, yb, za, zb = lay.PSU_PLATE
    for y, z in ((438, 523), (567, 523), (439, 254), (569, 253)):
        k.at(f - 0.4, y, z).tube([(5, 0), (5, 0.6), (4, 0.6), (4, 3.4), (3.2, 3.8)], "tinplate", "x", 6)


# --- small units ---------------------------------------------------------------------------


def fan(k, x, y, z, size=119.0, tall=25.0):
    """Square axial fan lying flat, blowing up."""
    h, r = size / 2, size / 2 - 4
    n = 32
    for zz, way in ((z, -1), (z + tall, 1)):  # flanges with the round opening
        sq = []
        for i in range(n):
            a = math.tau * i / n
            c, s = math.cos(a), math.sin(a)
            t = h / max(abs(c), abs(s))
            sq.append((x + c * t, y + s * t, zz))
        o = k.at()._add(sq)
        q = k._add([(x + r * math.cos(math.tau * i / n), y + r * math.sin(math.tau * i / n), zz) for i in range(n)])
        for i in range(n):
            j = (i + 1) % n
            f = [o + i, o + j, q + j, q + i]
            k.poly(f if way > 0 else f[::-1], "matt")
    a, b = z, z + tall
    lo = k._add([(x + r * math.cos(math.tau * i / n), y + r * math.sin(math.tau * i / n), a) for i in range(n)])
    hi = k._add([(x + r * math.cos(math.tau * i / n), y + r * math.sin(math.tau * i / n), b) for i in range(n)])
    for i in range(n):
        j = (i + 1) % n
        k.poly([lo + j, lo + i, hi + i, hi + j], "matt")
    for u0, u1, v0, v1 in ((-h, h, -h, -h + 1), (-h, h, h - 1, h), (-h, -h + 1, -h, h), (h - 1, h, -h, h)):
        for za, zb in ((a, a + 4), (b - 4, b)):
            bar(k, x + u0, x + u1, y + v0, y + v1, za, zb, "matt")
    k.at(x, y, 0).tube([(r + 1, a + 3), (r + 1, b - 3)], "matt", "z", 32)
    k.at(x, y, z + 2).tube([(23, 0), (23, tall - 5), (21, tall - 3.5)], "matt", "z", 24)
    k.at(x, y, z + tall - 1.4).label("hub", 34, 34)
    for i in range(7):  # pitched blades
        k.at(x, y, z + tall / 2, 360 / 7 * i, 0, 0)
        w = k._add([(21, -9, -tall * 0.3), (r - 2, -15, -tall * 0.3), (r - 2, 15, tall * 0.3), (21, 9, tall * 0.3)])
        k.poly([w, w + 1, w + 2, w + 3], "motor")
        k.poly([w + 3, w + 2, w + 1, w], "motor")
    for i in range(3):
        k.at(x, y, z + 0.4, 120 * i + 20).box(r - 20, 5, 2, "matt", x=(r + 20) / 2, floor=True)


def fans(k):
    for x, y in lay.FANS:
        fan(k, x, y, lay.FAN_Z[0])
    for i, w in enumerate(("wblack", "wblack")):
        cable(
            k.at(),
            [(-20, 122 + 124 * i, 410), (-12, 168 + 90 * i, 412), (-10, 280, 414), (-14, 314 + 4 * i, 416)],
            2,
            w,
            6,
            4,
        )
    bar(k, -24, -6, 311, 325, 410, 422, "nylon")


def fan_plate(m, uv, rects):
    """Plate over the two fans with eight-sided openings and a turned-up tab for its screw (figure 4-1, item 17)."""
    z = lay.FAN_Z[1] + 0.4
    x0, x1 = -139.0, -13.0
    ob = geo.prism("bits_fanplate", [(x0, 60), (x1, 60), (x1, 310), (x0, 310)], "z", z, z + 1.4, m["metal"])
    cuts = []
    for x, y in lay.FANS:
        a, b = 52, 24
        cuts.append(
            geo.prism(
                "c",
                [(x + p, y + q) for p, q in ((-b, -a), (b, -a), (a, -b), (a, b), (b, a), (-b, a), (-a, b), (-a, -b))],
                "z",
                z - 5,
                z + 5,
                None,
            )
        )
    geo.cut(ob, cuts)
    for d in kc.pl.layer(ob.data, "art").data:
        d.uv = uv["steel"]
    tab = unit.slab((x0 - 1.4, x0), (168, 200), (z - 12, z + 12), 0, m["metal"], "bits_tab")
    for d in kc.pl.layer(tab.data, "art").data:
        d.uv = uv["steel"]
    return [ob, tab]


def transformer(k):
    """T1, 115/230 volts: laminated core on two feet, windings, its leads tied over the top (figure 4-4, item 17). Sizes ESTIMATE."""
    x0, x1, y0, y1, z0, z1 = lay.TRANSFORMER
    a, b = x0 + 16, x1 - 16
    for i in range(10):
        q = a + (b - a) * i / 10
        c = "lam" if i % 2 else "lamdark"
        bar(k, q, q + (b - a) / 10, y0, y1, z0 + 4, z0 + 20, c)
        bar(k, q, q + (b - a) / 10, y0, y1, z1 - 16, z1, c)
        bar(k, q, q + (b - a) / 10, y0, y0 + 15, z0 + 20, z1 - 16, c)
        bar(k, q, q + (b - a) / 10, y1 - 15, y1, z0 + 20, z1 - 16, c)
    bar(k, x0 + 2, x1 - 2, y0 + 17, y1 - 17, z0 + 21, z1 - 17, "varnish")
    for way, at in (("r", x1 - 1.9), ("l", x0 + 1.9)):
        facing(k, way, y0 + 17, y1 - 17, z0 + 21, z1 - 17, at, "winding")
    for x in (a - 2, b):
        bar(k, x, x + 2, y0 - 12, y1 + 12, z0, z0 + 3, "tinplate")
        bar(k, x, x + 2, y0 - 1, y1 + 1, z0 + 3, z1 + 1, "tinplate")
    for y in (y0 - 8, y1 + 8):
        bar(k, a - 2, b + 2, y - 5, y + 5, z0, z0 + 1.6, "tinplate")
        hexscrew(k, (a + b) / 2, y, z0 + 1.6, "z")
    for i, c in enumerate(("wblack", "wwhite", "wred", "wblue", "wbrown", "wyellow")):
        o = 3.2 * i
        cable(k.at(), [(x1 - 2, y0 + 24 + o, z1 - 22), (x1 + 3, y0 + 26 + o, z1 - 4), (x1 - 16, y0 + 24 + o * 0.7, z1 + 12), (x0 + 26, y0 + 12 + o * 0.6, z1 + 9), (x0 + 6, y0 - 1 + o * 0.5, z1 - 14), (x0 + 5, y0 - 4 + o * 0.5, z0 + 38)],
              1.7, c, 5, 4)  # fmt: skip
    bar(k, x0 - 4, x0 + 13, y0 - 10, y0 + 18, z0 + 20, z0 + 38, "nylon")


def line_filter(k):
    """Corcom filter in its aluminium can, marking upside down; the motor capacitor in its clamp in front (I1)."""
    x0, x1, y0, y1, z0, z1 = lay.FILTER
    bar(k, x0, x1, y0, y1, z0, z1, "alu")
    facing(k, "r", y0, y1, z0, z1, x1 + 0.05, "corcom")
    for y in (y0 - 5, y1):
        bar(k, x0 + 20, x1 - 20, y, y + 5, z0, z0 + 1.4, "alu")
    bar(k, x0 + 38, x1 - 6, y1, y1 + 5, 138, 168, "matt")  # mains inlet towards the rear plate
    for i, c in enumerate(("wwhite", "wbrown", "wgreen")):
        cable(
            k.at(),
            [
                (x1 - 14 - 14 * i, y0, z0 + 40),
                (x1 - 12 - 14 * i, y0 - 12, z0 + 38),
                (x1 - 8 - 12 * i, y0 - 20, z0 + 22),
            ],
            1.8,
            c,
            6,
            4,
        )
    bar(k, x1 - 44, x1 + 2, y0 - 36, y0 - 18, z0 + 10, z0 + 24, "nylon")


def capacitor(k):
    x, y0, y1, z, r = lay.CAPACITOR
    k.at(x, 0, z).tube([(r - 1, y0 + 4), (r, y0 + 5), (r, y1 - 1), (r - 1.5, y1)], "alu", "y", 28)
    k.at(x, 0, z).tube(
        [(10, y0 - 22), (17, y0 - 20), (r + 0.8, y0 - 10), (r + 0.8, y0 + 7), (r, y0 + 7)], "rubber", "y", 28
    )
    ring(k, r + 0.1, r + 1.4, "y", 528, 550, x, z, "tinplate", 28)
    bar(k, x - 3, x + 9, 530, 548, z - r - 20, z - r, "tinplate")
    bar(k, x + r, x + r + 8, 531, 547, z + 4, z + 5.4, "tinplate")
    for i in (-4, 4):
        cable(
            k.at(),
            [(x + i, y0 - 21, z), (x + i, y0 - 32, z - 8), (x + i - 6, y0 - 30, z - 22), (x + i - 22, y0 - 12, z - 26)],
            1.8,
            "wwhite",
            6,
            4,
        )


# --- mains board -----------------------------------------------------------------------------


def ac_board(k):
    x, y0, y1, z0, z1 = lay.AC
    bar(k, x - 1.6, x, y0, y1, z0, z1, "green_edge")
    facing(k, "r", y0, y1, z0, z1, x + 0.05, "ac")
    for _, (y, across, down) in lay.AC_PLUGS.items():
        w, h = across * 5.8 + 3, down * 6.3 + 3
        z = lay.AC_Z
        bar(k, x, x + 14, y - w / 2, y + w / 2, z - h / 2, z + h / 2, "plug")
        for i in range(across):
            for j in range(down):
                k.at(x + 14, y + (i - (across - 1) / 2) * 5.8, z + (j - (down - 1) / 2) * 6.3).tube(
                    [(2.1, 0), (2.1, 0.15)], "matt", "x", 8
                )
    for i, y in enumerate(lay.FUSES):
        rod(k, 3.1, "z", 389, 409, x + 8, y, "wwhite" if i == 2 else "glass", 12)
        for a, b in ((383, 390), (408, 415)):
            rod(k, 3.7, "z", a, b, x + 8, y, "tinplate", 12)
            bar(k, x, x + 6, y - 3, y + 3, (a + b) / 2 - 2, (a + b) / 2 + 2, "tinplate")
    # small transformer with orange windings
    bar(k, x, x + 22, 92, 126, 381, 421, "lamdark")
    bar(k, x + 3, x + 27, 98, 124, 387, 415, "varnish")
    facing(k, "r", 98, 124, 387, 415, x + 27.05, "winding")
    for y, z in ((228, 416), (290, 402), (152, 391)):  # nylon posts of the shield
        rod(k, 3, "x", x, x + 22, y, z, "nylon", 10)
        rod(k, 4.6, "x", x + 19, x + 22, y, z, "nylon", 10)


def ac_shield(m):
    x = lay.AC[0]
    return [unit.slab((x + 17, x + 18.4), (130, 306), (377, 420), 0.4, m["clear"], "shield", 1)]


def ac_hooks(k):
    """Three tabs hang from the floppy shelf and carry the board: they stay on the frame."""
    x = lay.AC[0]
    for y in (97, 224, 302):
        bar(k, x - 4, x - 2, y - 8, y + 8, 440, 470, "frame")


def ac_screws(k):
    x = lay.AC[0]
    for y in (97, 224, 302):
        hexscrew(k, x + 0.2, y, 449, "x")
