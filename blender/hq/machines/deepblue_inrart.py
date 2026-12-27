"""Pictures for the rear and the sheet metal of the open Deep Blue. The layout of each rear follows IBM's drawings (volume 1 figure 2-16, volume 3 figures
1-7, 3-2 and 3-18); the bright metal and the form of holes, plugs and labels follow photographs of a later sister frame. Labels are blank. Sources: deepblue.sources.md, "Rear"."""

import math
import random

from art import Image

from machines import deepblue_layout as lay
from machines.ibmz14_pic import Pic

BRIGHT = ((212, 215, 216), 0.4, 0.2)
PLATE = ((198, 201, 202), 0.42, 0.2)
EDGE = ((128, 131, 132), 0.45, 0.2)
NICKEL = ((186, 182, 172), 0.38, 0.25)
SHADE = ((98, 101, 102), 0.5, 0.3)
DULL = ((158, 161, 162), 0.45, 0.2)  # sheet that lies flat under the lamps
PAPER = ((232, 232, 226), 0.55, 0.0)
FAINT = ((150, 152, 152), 0.6, 0.0)
# jacks of the switch and the nodes on them, in the order of figure 2-16
JACKS = {
    7: 1,
    8: 2,
    9: 5,
    10: 6,
    15: 16,
    16: 15,
    17: 12,
    18: 11,
    23: 8,
    24: 7,
    25: 4,
    26: 3,
    31: 9,
    32: 10,
    33: 13,
    34: 14,
}


def jack_x(j):
    """Middle of a jack from the middle of the bulkhead, as seen from behind."""
    return 49.8 + 15.91 * (j - 3) - lay.SWITCH[0] / 2


def hexagon(p, x, z, r, c="void"):
    p.poly([(x + r * math.sin(i * math.pi / 3), z + r * math.cos(i * math.pi / 3)) for i in range(6)], c)


def comb(p, x0, z0, x1, z1, pitch, keep=(), lit=True):
    """Hexagonal holes, every other row shifted by half; a bright lower edge shows the thickness of the sheet."""
    j, z = 0, z0 + pitch / 2
    while z < z1 - pitch * 0.3:
        x = x0 + pitch / 2 + (pitch / 2 if j % 2 else 0)
        while x < x1 - pitch * 0.4:
            if not any(a < x < c and b < z < d for a, b, c, d in keep):
                if lit:
                    hexagon(p, x, z - pitch * 0.045, pitch * 0.5, ((214, 216, 216), 0.3, 0.5))
                hexagon(p, x, z, pitch * 0.475, "void")
            x += pitch
        j, z = j + 1, z + pitch * 0.866


def worn(p, seed, n=60, base=BRIGHT):
    """Faint rolling streaks and scratches of plated sheet."""
    r = random.Random(seed)
    for _ in range(n):
        x, z, a = r.uniform(0, p.w), r.uniform(0, p.h), r.uniform(0.1, 0.5) * p.w
        g = r.randint(-9, 9)
        p.box(
            x - a / 2,
            z,
            x + a / 2,
            z + r.uniform(0.3, 1.2),
            (tuple(c + g for c in base[0]), base[1] + r.uniform(-0.05, 0.08), base[2]),
        )


def dshell(p, x, z, n, upright=False, posts=True):
    """D connector: bright shell, dark insert, two rows of gold pins, hexagonal posts."""
    a, b = n / 2 * 2.76 / 2 + 5, 5.8
    q = (lambda u, v: (x + v, z + u)) if upright else (lambda u, v: (x + u, z + v))
    p.poly([q(-a - 1, b + 1), q(a + 1, b + 1), q(a - 1.4, -b - 1), q(-a + 1.4, -b - 1)], EDGE)
    p.poly([q(-a, b), q(a, b), q(a - 2.4, -b), q(-a + 2.4, -b)], "bright")
    p.poly([q(-a + 1.8, b - 1.7), q(a - 1.8, b - 1.7), q(a - 3.8, -b + 1.7), q(-a + 3.8, -b + 1.7)], "ink")
    for i in range(n):
        p.disc(*q((i // 2 - (n / 2 - 1) / 2) * 2.76, 1.5 if i % 2 else -1.5), 0.6, "gold")
    if posts:
        for s in (-1, 1):
            hexagon(p, *q(s * (a + 5.5), 0), 3.4, EDGE)
            hexagon(p, *q(s * (a + 5.5), 0), 2.9, "bright")
            p.disc(*q(s * (a + 5.5), 0), 1.2, "dark")


def slotted(p, x, z, r=3.4):
    p.disc(x, z, r + 1.2, EDGE)
    p.disc(x, z, r, "bright")
    p.line([(x - r * 0.7, z - r * 0.3), (x + r * 0.7, z + r * 0.3)], "dark", r * 0.3)


def slits(p, x0, z0, w, h, n, step, along):
    for i in range(n):
        x, z = (x0 + i * step, z0) if along else (x0, z0 + i * step)
        p.box(x - 0.3, z - 0.7, x + w + 0.3, z + h, ((216, 218, 218), 0.3, 0.5), 1.8)
        p.box(x, z, x + w, z + h, "void", 1.7)


def thin_back():
    """Rear of a thin node, volume 3 figure 3-2."""
    w, h = lay.BODY[:2]
    p = Pic(w, h, 3.0, BRIGHT)
    worn(p, 3, 40)
    p.line([(0.6, 0), (0.6, h), (w - 0.6, h), (w - 0.6, 0), (0, 0.6)], EDGE, 1.2)
    p.box(9, 34, 27, 130, PLATE, 0.8, EDGE, 0.7)
    dshell(p, 18, 94, 22, True)
    slotted(p, 18, 42)
    p.text("J5", 18, 137, 7, "ink")
    slits(p, 41, 47, 22, 3.8, 16, 6.3, False)
    p.box(67, 117, 75, 128, EDGE, 0.8)
    p.box(68, 118, 74, 127, "void", 0.5)
    slits(p, 81, 112, 3.8, 16, 12, 6.4, True)
    for i in range(4):
        x = 78 + i * 21.2
        p.box(x - 0.6, 7, x + 18.6, 102, SHADE, 0.6)
        p.box(x + 0.4, 8, x + 17.6, 101, PLATE, 0.5)
        p.box(x + 0.4, 8, x + 1.4, 101, "bright")
        p.text(f"J{i + 1}", x + 9, 107, 6, "ink")
        slotted(p, x + 9, 16)
        if i < 3:
            comb(p, x + 2.4, 34, x + 16.4, 92, 4.6, lit=False)
        else:
            p.box(x + 4, 40, x + 14, 82, "ink", 1, "bright", 0.9)
    fan(p, 225, 86, 40)
    p.box(4, 5, 67, 32, SHADE, 0.6)
    p.box(5, 6, 66, 31, PLATE, 0.5)
    p.box(162, 1, 281, 37, SHADE, 0.6)
    p.box(163, 2, 280, 36, PLATE, 0.5)
    dshell(p, 36, 18, 22)
    dshell(p, 204, 22, 24)
    for x, z in ((168, 31), (275, 31), (168, 7), (275, 7), (6, 151), (150, 151), (279, 151), (34, 151)):
        p.disc(x, z, 2.3, EDGE)
        p.disc(x, z, 1.7, "bright")
    return p


def fan(p, x, z, r):
    """Wire guard before the rear fan, its blades in the dark."""
    p.box(x - r - 7, z - r - 7, x + r + 7, z + r + 7, SHADE, 15)
    p.box(x - r - 6, z - r - 6, x + r + 6, z + r + 6, PLATE, 14)
    p.disc(x, z, r, "void")

    def arc(q, a, b):
        t = [a + (b - a) * k / 6 for k in range(7)]
        return [(x + q * math.cos(v), z + q * math.sin(v)) for v in t]

    for i in range(7):
        t = i * math.tau / 7
        p.poly(arc(r * 0.94, t + 0.2, t + 0.85) + arc(r * 0.3, t + 0.5, t), ((34, 34, 37), 0.5, 0.0))
    p.disc(x, z, r * 0.32, ((42, 42, 45), 0.5, 0.0))
    for q in (0.97, 0.78, 0.59, 0.4, 0.2):
        pts = [(x + q * r * math.cos(t * math.pi / 24), z + q * r * math.sin(t * math.pi / 24)) for t in range(49)]
        p.line(pts, ((206, 208, 208), 0.26, 0.6), 1.5)
    for t in range(4):
        a = t * math.pi / 2 + math.pi / 4
        p.line([(x + r * 0.2 * math.cos(a), z + r * 0.2 * math.sin(a)), (x + r * 1.1 * math.cos(a), z + r * 1.1 * math.sin(a))], ((206, 208, 208), 0.26, 0.6), 1.7)  # fmt: skip
        slotted(p, x + r * 1.02 * math.cos(a) * 1.02, z + r * 1.02 * math.sin(a) * 1.02, 2.8)


def wide_back():
    """Rear of a wide node, figure 3-18: perforated wall, round fan plate, eight brackets."""
    w, h = lay.WIDE_BODY[:2]
    p = Pic(w, h, 2.3, BRIGHT)
    comb(p, 8, 6, w - 8, h - 6, 9.6, ((20, 6, 162, 154), (180, 14, 424, 138), (438, 56, 522, 132)))
    p.box(24, 10, 158, 150, PLATE, 1, EDGE, 1)
    comb(p, 30, 14, 152, 146, 9.6, ((66, 55, 116, 105),))
    p.disc(91, 80, 23, PLATE)
    slotted(p, 91, 80)
    p.box(184, 18, 420, 134, "dark", 0.5, "bright", 1.2)
    for i in range(3):
        p.box(188 + i * 19, 74, 204 + i * 19, 130, PLATE, 0.5, EDGE, 0.7)
        slotted(p, 196 + i * 19, 82, 3)
    p.box(186, 22, 246, 68, PLATE, 0.5, EDGE, 0.7)
    for i in range(8):
        x = 250 + i * 21
        p.box(x, 20, x + 18, 130, PLATE, 0.5, EDGE, 0.7)
        slotted(p, x + 9, 28, 3.4)
        if i:
            comb(p, x + 2, 44, x + 16, 118, 4.6, lit=False)
    p.box(442, 60, 486, 128, PLATE, 0.5, EDGE, 0.6)
    dshell(p, 464, 94, 22, True)
    p.box(490, 66, 518, 122, PLATE, 0.5, EDGE, 0.6)
    dshell(p, 504, 94, 8, True)
    for x in (12, w - 12):
        slotted(p, x, 92, 3.6)
    return p


def switch_back():
    """Bulkhead of the SP Switch, volume 1 figure 2-16: supervisor and power connector, 32 data jacks, J35, a row of hexagonal holes above."""
    w, h = lay.SWITCH
    p = Pic(w, h, 3.0, BRIGHT)
    worn(p, 9, 50)
    p.box(0, 0, w, 4, SHADE)
    p.box(0, h - 2, w, h, EDGE)
    comb(p, 7, 71, w - 14, 81.5, 9.7)
    for j in range(3, 35):
        x = 49.8 + 15.91 * (j - 3)
        for z in (17.5, 64):
            hexagon(p, x, z, 2.6, "bright")
            p.disc(x, z, 1.1, "dark")
        p.box(x - 4.7, 21, x + 4.7, 60.5, EDGE, 1.2)
        p.box(x - 4, 21.8, x + 4, 59.8, "bright", 1)
        p.box(x - 2.4, 24, x + 2.4, 57.6, "ink", 0.8)
        for i in range(26):
            for s in (-1, 1):
                p.box(x + s * 1.2 - 0.35, 25.2 + i * 1.24, x + s * 1.2 + 0.35, 25.8 + i * 1.24, "gold")
        p.text(f"J{j}", x, 9.4, 4.8, "ink")
    dshell(p, 15, 41, 25, True)
    dshell(p, 33, 41, 9, True)
    dshell(p, 570, 42, 15, True)
    for x, s in ((15, "J2"), (33, "J1"), (570, "J35")):
        p.text(s, x, 9.4 if x < 570 else 16, 4.8, "ink")
    for z in (12, h - 16):
        slotted(p, w - 8, z, 3)
    return p


SUPPLY = {n: 34 + i * 20 + (18 if i > 6 else 0) for i, n in enumerate("J7 J8 J5 J21 J22 J23 J24 J1 J2 J3 J4".split())}


def power_back():
    """Rear of the power unit, volume 3 figure 1-7."""
    w, h = lay.POWER
    dark = (134, 131, 122)
    p = Pic(w, h, 2.4, (dark, 0.34, 0.3))
    for i in range(24):  # slow change of the sheen, no streaks
        g = round(7 * math.sin(i * 0.9) * math.sin(i * 0.37 + 1))
        p.box(0, i * h / 24, w, (i + 1) * h / 24, (tuple(v + g // 3 for v in dark), 0.34 + g * 0.004, 0.3))
    c = w / 2
    p.box(22, 116, 48, 250, BRIGHT, 0.5, EDGE, 0.8)
    for i, s in enumerate(("AUX", "AUX", "MAIN", "MAIN")):
        p.box(29.5, 207 - i * 18, 43.5, 221 - i * 18, "ink", 1, EDGE, 0.8)
        p.disc(36.5, 214 - i * 18, 4.6, "dark", "grey", 1)
        p.text(s, 26, 214 - i * 18, 3.4, "ink", turn=90)
    x = c + lay.SUPPLY_LAMPS[0][0]
    p.box(x - 28, 100, x + 10, 250, BRIGHT, 0.5, EDGE, 0.8)
    for u, z in lay.SUPPLY_LAMPS:
        p.disc(c + u, z, 2.8, "void", EDGE, 0.5)
    dshell(p, c - 214, 145, 25, True)
    p.text("J9", c - 214, 116, 5, "ink")
    p.box(24, 34, 166, 97, BRIGHT, 0.8, EDGE, 0.8)
    p.box(180, 34, 264, 97, BRIGHT, 0.8, EDGE, 0.8)
    for n, x in SUPPLY.items():
        dshell(p, x, 60, 15 if n != "J5" else 9, True)
        p.text(n, x, 91, 6.4, "ink")
    dshell(p, 126, 238, 9, True)
    p.box(146, 226, 166, 250, "ink", 1, "bright", 1)
    for i in range(3):
        p.disc(388 + i * 20, 240, 5.4, "bright")
        p.disc(388 + i * 20, 240, 4, "dark")
        p.text(f"{i + 1}", 388 + i * 20, 226, 6, "ink")
    p.box(396, 30, 452, 196, BRIGHT, 1, EDGE, 1)
    p.text("AC-IN", 424, 184, 7, "ink")
    p.box(c + 226, 23, c + 242, 49, "dark", 1, "bright", 1)
    for u, z in ((252, 238), (300, 140), (366, 190), (492, 186), (492, 60), (372, 60), (300, 236), (540, 240)):
        slotted(p, u, z, 3)
    for x in (8, w - 8):
        for z in (12, h / 2, h - 12):
            slotted(p, x, z, 3.4)
    return p


def shelf():
    """Shelf behind a drawer: rows of slots for the cable ties, black toothed trim on three edges. Lower edge = the free one."""
    p = Pic(580, 82, 2.2, DULL)
    worn(p, 14, 50, DULL)
    for i in range(5):
        for j in range(4):
            x, z = 60 + i * 115, 22 + j * 14
            p.box(x - 13, z - 2, x + 13, z + 2, SHADE, 2)
            p.box(x - 12.4, z - 1.6, x + 12.4, z + 1.4, "void", 1.5)
    trim = ((24, 24, 26), 0.6, 0.0)
    p.poly([(0, 82), (0, 24), (7, 7), (24, 0), (0, 0)], trim)
    p.poly([(580, 82), (580, 24), (573, 7), (556, 0), (580, 0)], trim)
    p.box(0, 0, 580, 3.6, trim)
    p.box(0, 0, 3.6, 82, trim)
    p.box(576.4, 0, 580, 82, trim)
    p.line([(3, 26), (9, 9), (26, 3)], trim, 5)
    p.line([(577, 26), (571, 9), (554, 3)], trim, 5)
    for i in range(66):  # the teeth that hold it
        p.box(28 + i * 8, 2, 31.4 + i * 8, 7, trim)
    for i in range(6):
        for x in (2, 573):
            p.box(x, 30 + i * 8, x + 5, 33.4 + i * 8, trim)
    return p


def rail():
    """Mounting angle, four units of it: 9 mm holes at 15.9, 15.9 and 12.7 mm."""
    p = Pic(18, 177.8, 2.8, ((160, 163, 164), 0.4, 0.4))
    p.box(0, 0, 1.2, 177.8, "bright")
    for u in range(4):
        for z in (6.35, 22.2, 38.1):
            p.disc(9, u * 44.45 + z, 5, EDGE)
            p.disc(9, u * 44.45 + z, 4.3, "void")
    return p


def weave(w, h):
    """Woven metal gasket and the plated strip with its rivets."""
    p = Pic(w, h, 2.2, NICKEL)
    r = random.Random(6)
    for q in (0, h - 4):
        for i in range(int(w / 1.6)):
            g = r.randint(-28, 28)
            p.box(i * 1.6, q, i * 1.6 + 1.2, q + 4, ((134 + g, 130 + g, 118 + g), 0.5, 0.4))
    for i in range(int(w / 58)):
        p.disc(30 + i * 58, h / 2, 2.6, EDGE)
        p.disc(30 + i * 58, h / 2, 2, ((190, 160, 120), 0.35, 0.5))
    return p


def sheet():
    """Bright plated steel seen close: soft streaks, a few scratches."""
    import numpy as np

    rng = np.random.default_rng(4)
    k = 1.5
    p = Pic(285, 200, k, DULL)
    im, sh = p.done()
    a = np.asarray(im, float)
    h, w = a.shape[:2]
    n = np.zeros((h, w))
    for sx, sy, g in ((90, 2, 2.6), (30, 14, 1.8), (160, 60, 2.6)):  # width and height of the marks, strength
        q = Image.fromarray(rng.standard_normal((max(2, h // sy + 2), max(2, w // sx + 2))).astype("float32"))
        n += g * np.asarray(q.resize((w, h), Image.BICUBIC))
    out = Image.fromarray(np.clip(a + n[..., None], 0, 255).astype("uint8"))
    return Done(out, sh)


class Done:
    """A picture that is finished already."""

    def __init__(self, *both):
        self.both = both

    def done(self):
        return self.both


def bay():
    """Floor of an empty place on a shelf: raised fields with a pointed end, a strip of clips. Lower edge = the front."""
    p = Pic(300, 640, 1.2, DULL)
    worn(p, 21, 120, DULL)
    for x0, x1 in ((18, 118), (170, 276)):
        q = [(x0, 60), (x1, 60), (x1, 300), ((x0 + x1) / 2, 336), (x0, 300), (x0, 60)]
        p.poly(q[:-1], ((168, 171, 172), 0.38, 0.25))
        p.line(q, EDGE, 2)
        p.line([(a + 1.4, b - 1.4) for a, b in q], "bright", 0.9)
    p.box(128, 0, 152, 640, PLATE)
    for z in (0.0, 24.0):
        p.line([(128 + z, 0), (128 + z, 640)], EDGE, 0.9)
    for z in (90, 250, 410, 570):
        for i in range(3):
            p.box(135 + i * 4, z, 137 + i * 4, z + 9, "bright")
    for x, z in ((40, 30), (240, 30), (40, 420), (240, 420), (40, 600), (240, 600)):
        p.disc(x, z, 4, EDGE)
        p.disc(x, z, 2.6, "bright")
    return p


def warning():
    """Yellow label on the ledge: rows of print too small to read."""
    p = Pic(220, 30, 3, ((224, 204, 34), 0.45, 0.0))
    p.warn(12, 15, 15)
    for i in range(7):
        p.print_lines(26 + i * 27.4, 4, 50 + i * 27.4, 26, 7, ((92, 82, 20), 0.5, 0.0), 30 + i, 0.8)
    return p


def tag():
    """Paper tag folded round a cable; its rows of print are only grey."""
    p = Pic(38, 50, 3, PAPER)
    for i in range(8):
        p.box(8, 7 + i * 4.8, 13 + (i % 3), 8.4 + i * 4.8, FAINT)
        p.box(18, 7 + i * 4.8, 26 + (i % 2) * 2, 8.4 + i * 4.8, FAINT)
    return p


def breaker():
    """Front of the switch box on a 48 volt lead: ribbed slide on a round cap, blank label."""
    p = Pic(110, 40, 3, ((26, 26, 28), 0.5, 0.0))
    p.box(18, 3, 92, 37, ((34, 34, 37), 0.42, 0.0), 6)
    for i in range(7):
        p.box(22 + i * 3, 7, 23.6 + i * 3, 33, ((12, 12, 13), 0.6, 0.0))
    p.box(49, 7, 82, 33, PAPER, 1.5)
    p.box(10, 8, 12, 32, ((12, 12, 13), 0.6, 0.0))
    p.box(98, 8, 100, 32, ((12, 12, 13), 0.6, 0.0))
    return p


def ribs():
    """Side of a moulded hood: fine ribs, a blank strip."""
    p = Pic(46, 34, 3, ((24, 24, 26), 0.6, 0.0))
    for i in range(11):
        p.box(1, 2 + i * 3, 45, 3.2 + i * 3, ((40, 40, 43), 0.5, 0.0))
    p.box(8, 9, 38, 17, PAPER, 0.8)
    return p


def pictures():
    return {
        "r_thin": thin_back(), "r_wide": wide_back(), "r_switch": switch_back(), "r_power": power_back(), "shelf": shelf(), "rail": rail(), "weave": weave(576, 14), "sheet": sheet(),
        "bay": bay(), "warning": warning(), "tag": tag(), "breaker": breaker(), "ribs": ribs(),
    }  # fmt: skip


def thin_front(right):
    """Face of a thin node as IBM's film of the open machine shows it: the parts of figure 3-3, but the window is a sheet with round holes in shifted rows,
    and leads and boards show dimly behind it. What lies behind which hole is ESTIMATE."""
    from machines import deepblue_art as shut

    w, h = lay.THIN
    p = Pic(w, h, shut.K, shut.RACK)
    c, top, r = w / 2 + (-8 if right else 8), h - 28, random.Random(5 if right else 4)
    p.box(c - 115, 10, c + 115, h - 12, ((40, 39, 43), 0.42, 0.15), 0.5, "dark", 0.8)
    p.box(c - 115, h - 15, c + 115, h - 12, "dark")  # the window lies a little behind the cover
    lead = [
        (
            r.uniform(-90, -20),
            r.uniform(30, 120),
            r.uniform(-0.5, 0.5),
            r.choice(((40, 21, 22), (37, 31, 23), (29, 30, 33))),
        )
        for _ in range(5)
    ]

    def behind(x, z):
        for a, b, k, col in lead:
            if x < c + 6 and abs(z - b - k * (x - c - a)) < 4:
                return col
        if x < c - 40 and z < 44:
            return (33, 17, 19)
        if c + 20 < x < c + 74 and 60 < z < top - 40:
            return (16, 23, 20)
        return (9, 9, 11)

    step, j, z = 6.3, 0, 15.5
    keep = (c + 39, top - 36, c + 65, h)
    lamps = [(w / 2 + a, b) for a, b in (lay.GREEN, lay.YELLOW)]
    while z < h - 18:
        x = c - 110.5 + (step / 2 if j % 2 else 0)
        while x < c + 112:
            if not (keep[0] < x < keep[2] and z > keep[1]) and all(math.hypot(x - a, z - b) > 8 for a, b in lamps):
                g = r.uniform(0.75, 1.2)
                p.disc(x, z, 2.35, (tuple(int(v * g) for v in behind(x, z)), 0.6, 0.0))
            x += step
        j, z = j + 1, z + step * 0.866
    shut.breaker(p, c + 42, top - 32, c + 62, top)
    shut.lamp_holes(p, *lamps)
    out = w - 9 if right else 9
    for z in (32, h - 43):
        shut.screw(p, out, z, 4.4)
        for x in (c - 131, c + 131):
            if 6 < x < w - 6 and abs(x - out) > 9:
                shut.screw(p, x, z, 3)
    p.line([(1, 0), (1, h)] if right else [(w - 1, 0), (w - 1, h)], "dark", 1.2)
    return p


def without_rears(a):
    """The printed sheet of the closed machine once more, with the pictures that the open one does not use painted over and the faces of the thin nodes redrawn: the same places, a smaller file."""
    from machines import deepblue_art

    rects = deepblue_art.artwork(a)["db"]
    faces = {"thin_l": thin_front(False).done(), "thin_r": thin_front(True).done()}
    for layer, n in enumerate(("print", "shine")):
        im = Image.open(f"{a}/deepblue_{n}.png").convert("RGB")
        w, h = im.size
        for k in ("thin_back", "wide_back", "switch_back", "power_back"):
            u0, v0, u1, v1 = rects[k][0]
            im.paste(
                im.getpixel((round(u0 * w) + 30, round((1 - v0) * h) - 4)),
                (round(u0 * w), round((1 - v1) * h), round(u1 * w), round((1 - v0) * h)),
            )
        for k, pair in faces.items():
            u0, v0, u1, v1 = rects[k][0]
            box = (round(u0 * w), round((1 - v1) * h), round(u1 * w), round((1 - v0) * h))
            im.paste(pair[layer].convert("RGB").resize((box[2] - box[0], box[3] - box[1]), Image.LANCZOS), box)
        if n == "shine":
            im = im.resize((w // 2, h // 2), Image.BOX)
        im.save(f"{a}/deepblue_{n}_open.png")
