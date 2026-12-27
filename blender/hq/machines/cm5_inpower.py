"""Power supplies, circuit breakers and blowers of the opened cabinet, in the cabinet's own frame. Places, sizes of the faces and the fan in
each +5 V supply: Field Service Guide, figure 11. No picture shows the units themselves: their make-up is an ESTIMATE."""

import math

from machines import cm5_power as power
from machines.cm5_inside import COLUMN

Y = power.Y
FACE = Y + 34
FIVE, TWO = (304, 512), (222, 302)  # x of the +5 V and of the +2 V supply of a pair
HIGH = 66  # half the height of a supply
DEPTH = 250


def supply(k, z, five=True, rear=False):
    """One supply; `rear` also draws the side with its terminals, which shows only on a supply that is pulled out."""
    x0, x1 = FIVE if five else TWO
    c = (x0 + x1) / 2
    z0, z1, y0 = z - HIGH, z + HIGH, FACE - DEPTH
    k.block(x0, x1, y0, FACE, z0, z1, "plate")
    k.block(x0 - 1.2, x1 + 1.2, FACE - 2, FACE, z0 - 1.2, z1 + 1.2, "zinc")
    for x in (x0 + 8, x1 - 8):
        for q in (z0 + 8, z1 - 8):
            k.screw_at((x, FACE, q), "y", 1, 3.6)
    if five:
        k.fan(c, FACE + 5, z, 116)
        k.block(x0 + 8, x0 + 22, FACE, FACE + 0.4, z - 30, z + 30, "paper")
    else:
        k.picture([(x1 - 14, FACE + 0.3, z - 44), (x0 + 14, FACE + 0.3, z - 44), (x0 + 14, FACE + 0.3, z + 10), (x1 - 14, FACE + 0.3, z + 10)], "grid", (0, 0, 0.5, 1))  # fmt: skip
        k.cord([(c - 24, FACE, z + 34), (c - 24, FACE + 24, z + 34), (c + 24, FACE + 24, z + 34), (c + 24, FACE, z + 34)], 3.4, "black", 8, 5)  # fmt: skip
    if not rear:
        return
    for s, x in ((-1, x0 - 0.4), (1, x1 + 0.4)):  # vents in the sides
        q = [(x, y0 + 30, z - 44), (x, FACE - 60, z - 44), (x, FACE - 60, z + 44), (x, y0 + 30, z + 44)]
        k.picture(q if s > 0 else q[::-1], "grid")
        for y in (y0 + 14, FACE - 30):
            k.screw_at((x, y, z + 54), "x", s, 3)
    for i, col in enumerate(("copper", "copper") if five else ("copper",)):  # bars for the output
        x = c + (i * 2 - (1 if five else 0)) * 38
        k.block(x - 13, x + 13, y0 - 34, y0, z + 8, z + 13, col)
        k.block(x - 18, x + 18, y0 - 3, y0, z - 6, z + 28, "black")
        for y in (y0 - 24, y0 - 11):
            k.screw_at((x, y, z + 13), "z", 1, 4.4)
    n = 5 if five else 4  # terminals for the mains
    k.block(c - n * 6, c + n * 6, y0 - 14, y0, z - 46, z - 24, "black")
    for i in range(n):
        x = c + (i - (n - 1) / 2) * 12
        k.screw_at((x, y0 - 14, z - 35), "y", -1, 3.6)
        k.block(x + 5.4, x + 6.6, y0 - 19, y0 - 14, z - 46, z - 24, "black")


def bay_wires(k):
    """Leads from the breakers to the supplies, in a loom between them, and from the main breaker up. ESTIMATE."""
    y = FACE - 6
    k.loom([(214, y, 1990), (214, y, 1500), (214, y, 900), (214, y, 300), (190, y + 4, 262)], ("wire_k", "wire_w", "wire_g", "wire_k"), 1.7, 3.6, (0, 1, 0), 3, (1, 2, 3))  # fmt: skip
    k.loom([(76, y, 1980), (76, y, 1300), (76, y, 700), (84, y, 300), (100, y + 2, 262)], ("wire_k", "wire_k", "wire_w"), 2.4, 5, (0, 1, 0), 3, (1, 2))  # fmt: skip
    for z in power.SUPPLIES:
        k.cord(
            [(214, y, z + 90), (217, y + 6, z + 78), (224, y + 6, z + 70), (240, y - 2, z + 68)], 1.7, "wire_k", 5, 3
        )
    for z in power.BREAKERS:
        for d, c in ((14, "wire_k"), (-14, "wire_w")):
            k.cord([(214, y, z + d + 26), (212, y + 4, z + d + 6), (200, y - 4, z + d), (190, y - 16, z + d)], 1.7, c, 5, 3)  # fmt: skip


def breaker(k, x, z, y, loose=False):
    """Two poles side by side, each with its lever; the face at depth y."""
    deep = 64 if loose else 9
    for s in (-1, 1):
        c = x + s * 19.4
        k.block(c - 18.8, c + 18.8, y - deep, y, z - 38, z + 38, "case")
        k.block(c - 11, c + 11, y, y + 3, z - 14, z + 22, "dark")
        n = k._add([(c - 7, y + 3, z + 2), (c + 7, y + 3, z + 2), (c + 7, y + 3, z + 14), (c - 7, y + 3, z + 14), (c - 6, y + 17, z + 13), (c + 6, y + 17, z + 13), (c + 6, y + 17, z + 19), (c - 6, y + 17, z + 19)])  # fmt: skip
        for q in ((1, 0, 4, 5), (2, 1, 5, 6), (3, 2, 6, 7), (0, 3, 7, 4), (5, 4, 7, 6)):
            k.poly([n + i for i in q], "white")
        k.block(c - 12, c + 12, y, y + 0.4, z - 32, z - 21, "paper")
        k.screw_at((c, y, z + 31), "y", 1, 2.6)
        if loose:
            for q, w in ((z + 27, "wire_k"), (z - 27, "wire_w")):
                k.block(c - 9, c + 9, y - deep - 9, y - deep, q - 7, q + 7, "bright")
                k.screw_at((c, y - deep - 9, q), "y", -1, 4)
                t = 1 if q > z else -1
                k.cord([(c, y - deep - 7, q + t * 7), (c, y - deep - 24, q + t * 3), (c + s * 6, y - deep - 46, q - t * 4), (c + s * 14, y - deep - 74, q + t * 5)], 2.3, w, 6, 4)  # fmt: skip


def breakers(k, gone=None):
    x0, x1, c = 88, 206, 147
    if gone is None:
        k.block(x0, x1, Y + 4, Y + 22, 470, 1990, "zinc")
    else:  # the plate has an opening for the pair that is out
        z = power.BREAKERS[gone]
        k.block(x0, x1, Y + 4, Y + 22, 470, z - 39, "zinc")
        k.block(x0, x1, Y + 4, Y + 22, z + 39, 1990, "zinc")
        for a, b in ((x0, c - 40), (c + 40, x1)):
            k.block(a, b, Y + 4, Y + 22, z - 39, z + 39, "zinc")
    for z in (484, 760, 1070, 1350, 1510, 1880, 1976):
        for x in (x0 + 7, x1 - 7):
            k.screw_at((x, Y + 22, z), "y", 1, 3.4)
    for i, z in enumerate(power.BREAKERS):
        if i != gone:
            breaker(k, c, z, Y + 31)
    k.block(76, 218, Y + 4, Y + 40, 150, 270, "black")  # main breaker
    k.block(96, 198, Y + 40, Y + 44, 186, 246, "dark")
    k.block(112, 182, Y + 44, Y + 62, 214, 232, "white")
    for x in (86, 208):
        for z in (160, 260):
            k.screw_at((x, Y + 40, z), "y", 1, 4)
    k.block(120, 174, Y + 40, Y + 40.5, 158, 176, "paper")


def back(k, supply_z, breaker_z):
    """Plate behind the units, with openings for the supply and the breakers that are out."""
    x0, x1 = power.lay.BAY[0] + 2, power.lay.BAY[1] - 1
    split, z0, z1 = 214, 66, power.lay.DOOR[3] - 32
    k.block(80, 212, Y - 132, Y - 130, breaker_z - 90, breaker_z + 90, "void")
    for a, b, p, q, z, h in ((x0, split, 147 - 40, 147 + 40, breaker_z, 39), (split, x1, FIVE[0] - 1, FIVE[1] + 1, supply_z, HIGH + 1)):  # fmt: skip
        k.block(a, b, Y - 2, Y + 4, z0, z - h, "void")
        k.block(a, b, Y - 2, Y + 4, z + h, z1, "void")
        k.block(a, p, Y - 2, Y + 4, z - h, z + h, "void")
        k.block(q, b, Y - 2, Y + 4, z - h, z + h, "void")


def wheel(k, x, y0, y1, z, r=84, n=30):
    """Blower wheel with its shaft along y: curved blades between a back plate and a rim."""
    a = [(math.cos(i * math.tau / n), math.sin(i * math.tau / n)) for i in range(n)]
    b = [(math.cos((i + 0.8) * math.tau / n), math.sin((i + 0.8) * math.tau / n)) for i in range(n)]
    for (c, s), (u, v) in zip(a, b):
        q = [(x + c * r * 0.76, y0, z + s * r * 0.76), (x + u * r, y0, z + v * r), (x + u * r, y1, z + v * r), (x + c * r * 0.76, y1, z + s * r * 0.76)]  # fmt: skip
        for t, col in ((q, "steel"), (q[::-1], "alu")):
            m = k._add(t)
            k.poly([m, m + 1, m + 2, m + 3], col)
    k.ring((x, z), y1 + 0.3, r * 0.74, r * 1.02, "alu", n)
    k.ring((x, z), y0 + 0.3, 0.5, r * 0.98, "steel", n)
    k.rod((x, 0, z), 22, y0, y0 + 46, "steel", "y", 14)
    k.rod((x, 0, z), 8, y0 + 46, y1 - 8, "bright", "y", 10)
    k.screw_at((x, y1 - 8, z), "y", 1, 5)


def blower(k, col):
    """Two centrifugal wheels with a motor between them in a sheet metal box. ESTIMATE."""
    x0, x1 = COLUMN[col][0] + 14, COLUMN[col][1] - 14
    y0, y1, z0, z1 = 470, 762, 112, 330
    c, z = (x0 + x1) / 2, (z0 + z1) / 2
    k.block(x0, x1, y0, y0 + 3, z0, z1, "zinc")
    for a, b in ((x0, x0 + 3), (x1 - 3, x1)):
        k.block(a, b, y0, y1, z0, z1, "zinc")
    k.block(x0, x1, y0, y1, z0, z0 + 3, "zinc")
    k.block(x0, x1, y0, y1, z1 - 3, z1, "zinc")
    wide = 200
    for x in (x0 + wide / 2, x1 - wide / 2):
        n, r = 32, 90
        rim, hole = [], []
        corner = math.atan2(z1 - z0, wide)
        turns = [q * math.pi / 2 + (corner if q % 2 == 0 else math.pi / 2 - corner) for q in range(4)] + [
            math.tau + corner
        ]
        for i in range(n):  # eight steps from corner to corner of the plate
            t = turns[i // 8] + (turns[i // 8 + 1] - turns[i // 8]) * (i % 8) / 8
            co, si = math.cos(t), math.sin(t)
            f = 1 / max(abs(co) / (wide / 2), abs(si) / ((z1 - z0) / 2))
            rim.append((x + f * co, y1, z + f * si))
            hole.append((x + r * co, y1, z + r * si))
        m = k._add(rim + hole + [(p, y1 - 20, q) for p, _, q in hole])
        for b in (0, 1):
            for i in range(n):
                j = (i + 1) % n
                g, h = m + b * n, m + (b + 1) * n
                k.poly([g + j, g + i, h + i, h + j], "zinc" if b == 0 else "steel")
        wheel(k, x, y1 - 150, y1 - 24, z)
        k.ring((x, z), y1 + 1.4, r - 1, r + 7, "bright", n)
        for i in range(6):
            t = (i + 0.5) * math.tau / 6
            k.screw_at((x + 97 * math.cos(t), y1 + 0.3, z + 97 * math.sin(t)), "y", 1, 2.6)
        # outlet in the top
        k.block(x - 74, x + 74, y1 - 176, y1 - 172, z1, z1 + 5, "bright")
        k.block(x - 74, x + 74, y1 - 30, y1 - 26, z1, z1 + 5, "bright")
        q = k._add([(x - 74, y1 - 172, z1 + 0.4), (x + 74, y1 - 172, z1 + 0.4), (x + 74, y1 - 30, z1 + 0.4), (x - 74, y1 - 30, z1 + 0.4)])  # fmt: skip
        k.poly([q, q + 1, q + 2, q + 3], "void")
    a, b = x0 + wide, x1 - wide
    k.block(a, b, y1 - 3, y1, z0, z1, "zinc")
    k.rod((c, 0, z - 30), 44, y1, y1 + 14, "black", "y", 20)  # end of the motor
    k.rod((c, 0, z - 30), 14, y1 + 14, y1 + 18, "steel", "y", 12)
    for i in range(8):
        t = i * math.tau / 8
        k.rod((c + 32 * math.cos(t), 0, z - 30 + 32 * math.sin(t)), 4, y1 + 14, y1 + 14.4, "void", "y", 8)
    k.rod((0, y1 + 13, z + 52), 12, c - 34, c + 24, "alu", "x", 12)  # capacitor in its clip
    k.block(c - 12, c - 4, y1, y1 + 26.6, z + 39, z + 65.4, "bright")
    k.loom([(c + 24, y1 + 12, z + 52), (c + 42, y1 + 14, z + 40), (c + 48, y1 + 10, z), (c + 40, y1 + 7, z - 24)], ("wire_k", "wire_r"), 1.8, 4, (0, 1, 0), 4)  # fmt: skip
    k.block(c - 52, c - 26, y1, y1 + 16, z + 74, z + 98, "white")
    k.loom([(c - 39, y1 + 10, z + 75), (c - 46, y1 + 14, z + 50), (c - 50, y1 + 12, z + 16), (c - 42, y1 + 7, z - 16)], ("wire_k", "wire_w", "wire_g"), 1.8, 4, (1, 0, 0), 4)  # fmt: skip
