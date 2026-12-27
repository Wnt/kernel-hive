"""The chess card after IBM's own film of one: table, pictures and shapes. The film shows a card of 1995; its frames were squared up with the 14 pins of
the packages and the contacts of the socketed chip as the scale. Rows and columns outside the frames are ESTIMATE. Sources: deepblue.sources.md, "Chess card".

u runs from the holder to the bracket, v from the foot with the contacts upwards, as in deepblue_inlay.py. Seen like that the film's print stands upright."""

import math
import random

from machines.ibmz14_pic import Pic

W, H, EDGE = 333.0, 122.0, 9.0
BODY, FRAME = 35.6, 38.2  # the ceramic package and the white outline round it
LID = 21.8
UPPER, LOWER = 93.2, 30.2  # the two columns of packages
SEEN = {"U2": (89.6, UPPER), "U3": (146.9, UPPER), "U8": (232.9, UPPER), "U11": (89.6, LOWER), "U12": (146.9, LOWER)}
UNSEEN = [
    (32.3, UPPER),
    (32.3, LOWER),
    (290.2, UPPER),
]  # ESTIMATE: the same steps go on; IBM's block diagram gives eight chips
SOCKET = (191.2, 51.7, 35.5)
MODULE = (185.3, 104.4, 10.0, 21.0)
CAN = (206.3, 106.0, 12.8, 20.6)
# small outline chips: middle, width, height, pins on one long side, print beside them
WIDE = [
    (180.8, 82.4, 12.8, 7.5, 10, "U6"), (195.4, 82.4, 12.8, 7.5, 10, ""), (173.5, 24.9, 7.5, 12.8, 10, "U16"), (187.2, 24.9, 7.5, 12.8, 10, ""), (200.9, 24.9, 7.5, 12.8, 10, ""), (214.5, 24.9, 7.5, 12.8, 10, "U19"),
    (228.2, 24.9, 7.5, 12.8, 10, "U20"), (241.8, 24.9, 7.5, 12.8, 10, "U21"), (244.1, 45.4, 7.5, 10.3, 8, "U14"), (259.6, 43.4, 7.5, 12.8, 10, "U15"),
]  # fmt: skip
WIDE_UNSEEN = [(255.5, 24.9, 7.5, 12.8, 10, ""), (289, 45, 7.5, 12.8, 10, ""), (303, 45, 7.5, 12.8, 10, ""), (289, 24.9, 7.5, 12.8, 10, ""), (303, 24.9, 7.5, 12.8, 10, "")]  # fmt: skip
NETS = [(219.6, 57.0, 10.4, 5.4, 8, "RN3"), (242.4, 57.6, 5.4, 10.4, 8, "RN1"), (271.6, 42.0, 5.4, 10.4, 8, "")]
# black shrouds of two pins, and gold posts, three pairs
SHROUDS = [(124.0, 107.6, "J3"), (111.6, 45.0, "J18"), (123.6, 15.0, ""), (219.2, 68.6, "")]
SHROUDS_UNSEEN = [(66.7, 107.6, ""), (54.3, 45.0, ""), (66.3, 15.0, ""), (267.0, 107.6, "")]
POSTS = [(124.2, 78.4, "J14"), (124.0, 24.6, "J19"), (209.4, 78.0, "J15")]
POSTS_UNSEEN = [(66.9, 78.4, ""), (66.7, 24.6, ""), (267.0, 78.4, "")]
ROWS = [  # resistors and capacitors: first, step, number, standing
    (174.6, 90.4, 3.05, 0, 10, True), (190.4, 94.4, 3.05, 0, 4, True), (181.6, 73.4, 0, 0, 1, False), (185.6, 73.4, 0, 0, 1, False), (197.6, 73.4, 0, 0, 1, False), (201.6, 73.4, 0, 0, 1, False),
    (227.6, 61.6, 0, 2.7, 2, False), (199.0, 117.6, 0, 0, 1, False), (268.4, 60.6, 2.9, 0, 3, True),
]  # fmt: skip


def table():
    """What the solder side shows, in the form of the other boards."""
    out = [("pga", u, v, BODY, BODY, "") for u, v in (*SEEN.values(), *UNSEEN)]
    out += [("so", u, v, a, b, "") for u, v, a, b, *_ in (*WIDE, *WIDE_UNSEEN, *NETS)]
    return [*out, ("cells", *SOCKET, SOCKET[2], "", "dark", 7)]


# --- pictures -----------------------------------------------------------------------------------------------------------------------
GREEN = ((34, 80, 42), 0.34, 0.0)
DEEP = ((24, 62, 38), 0.34, 0.0)  # copper plane under the mask
TRACE = ((74, 124, 78), 0.34, 0.0)
INK = ((222, 226, 214), 0.5, 0.0)
TIN = ((190, 191, 186), 0.32, 0.4)
GOLD = ((204, 168, 84), 0.3, 0.5)
CERAMIC = ((98, 85, 92), 0.42, 0.0)
LIDGOLD = ((206, 158, 84), 0.3, 0.45)
SOCKETS = ((74, 50, 44), 0.5, 0.0)
CHIP = ((48, 47, 49), 0.5, 0.0)
NET = ((206, 146, 74), 0.4, 0.0)


def _tracks(p):
    """The long fine tracks between the two columns, down to the socketed chip, and the bundle that turns up to the delay module."""

    def go(*pts):
        p.line([(166 + 0.955 * u, 74.1 + 0.955 * v) for u, v in pts], TRACE, 0.26)

    for x in (0, -60, -120):  # the same run past every pair of packages; at the last pair as in the film
        a = x - 62 if x > -120 else -170
        end = x == 0
        go((a, -7.4), (x - 40.6, -8.6), (x - 39.6, -7.8), (x - 8, -7.8), (x - 6, -5.6), (x - 5.4, -4), (x - 3, -0.6))
        go((x - 44, 0), (x - 38, -5), (x - 12, -5), (x - 9.4, -2.4), (x - 7, -2.2), (x - 4.6, 0.4))
        for i, (v, s) in enumerate(
            ((-9.4, 0.7), (-10.6, -0.7), (-13.6, 1.0), (-15.1, 0.6), (-16.7, 0.0), (-18.3, 0.0))
        ):
            q = [(a, v - s), (x - 58 + 9 * i, v - s), (x - 58 + 9 * i + abs(s), v), (x - 10 + 0.5 * i, v)]
            if end:
                q += (
                    [(x - 10 + 0.5 * i + (-7.4 - v) * 0.75, v + (-7.4 - v) * 0.75)]
                    if i > 1
                    else [(0.4 + i, v), (3.4 + i, v + 3)]
                )
            else:
                q += [(x, v)]
            go(*q)
        for i in range(3):
            go(
                (x - 34 + 7 * i, -26),
                (x - 32 + 7 * i, -23.8 + 0.9 * i),
                (x - 10, -23.8 + 0.9 * i),
                (x - 4, -17.8 + 0.9 * i),
            )
    for i in range(5):  # up between U3 and the chips beside it
        u = 2.8 + 1.0 * i
        go(
            (u - 2, -9.5 + 0.8 * i),
            (u, -6.6 + 0.4 * i),
            (u, 9 - 1.6 * i),
            (u + 3.6 - 0.3 * i, 12.6 - 1.4 * i),
            (8.4, 13 - 1.4 * i),
        )
        go((3.0 + 0.7 * i, 13 + 2.2 * i), (6 + 0.4 * i, 16 + 2 * i), (9, 16.4 + 1.7 * i))
    for i in range(7):  # from the legs of the module towards the oscillator
        v = 23.7 + 2.66 * i
        p.line([(190.8, 74.1 + 0.955 * v), (199, 74.1 + 0.955 * v - 0.2)], ((196, 200, 184), 0.32, 0.3), 0.5)
    for i in range(3):  # round the oscillator
        o = 1.1 * i
        p.line([(199.4, 118.4 + o), (212 + o, 118.4 + o), (214 + o, 116.6 + o), (214 + o, 113.4)], TRACE, 0.28)
    for i in range(6):  # short runs under the resistor network
        go((52 + 1.2 * i, -26 - 1.0 * i), (54 + 0.6 * i, -36 + 0.8 * i))
    go((64, -39), (64, -33), (69, -28.6))
    go((66, -39), (66, -34), (69.6, -30.6))
    for u, v0, v1 in ((73, -10, -17), (78, -3, -9), (90.6, -10, -18), (94.6, -12, -24)):
        go((u, v0), (u, v1))
    r = random.Random(8)
    for _ in range(120):
        u = r.uniform(-164, -2)
        v = r.uniform(-20, -2.6)
        a, b = 166 + 0.955 * u, 74.1 + 0.955 * v
        for k in range(r.choice((1, 1, 2, 2, 3))):
            p.disc(a + 1.3 * k, b + 0.5 * k, 0.25, ((152, 164, 148), 0.4, 0.2) if r.random() < 0.6 else DEEP)
    for _ in range(170):
        p.disc(r.uniform(5, W - 8), r.uniform(12, H - 3), 0.28, r.choice((TRACE, TIN, DEEP)))
    for _ in range(16):  # what goes on under the unseen end
        u, v, n = r.uniform(262, 318), r.uniform(14, 70), r.uniform(5, 16)
        for k in range(r.randint(2, 5)):
            p.line([(u, v + k), (u + n * 0.6, v + k), (u + n, v + k + n * 0.4)], TRACE, 0.26)


def _outline(p, u, v):
    q = FRAME / 2
    p.line([(u - q, v - q), (u + q, v - q), (u + q, v + q), (u - q, v + q), (u - q, v - q)], INK, 0.3)
    p.line([(u + q, v + q), (u + q + 0.9, v + q + 0.9)], INK, 0.3)


def _pads(p, u, v, a, b, n):
    step, out = 1.27, 1.9
    for i in range(n):
        t = (i - (n - 1) / 2) * step
        for s in (-1, 1):
            x, z = (u + t, v + s * (b / 2 + out / 2 + 0.2)) if a > b else (u + s * (a / 2 + out / 2 + 0.2), v + t)
            e, f = (0.34, out / 2) if a > b else (out / 2, 0.34)
            p.box(x - e, z - f, x + e, z + f, TIN)


def face():
    """Component side: mask, tracks, pads and the white print that can be read in the film; the first word goes on outside the frame."""
    from machines.deepblue_inart import fingers
    from machines.deepblue_inlay import TONGUE

    p = Pic(W, H, 5.0, GREEN)
    p.poly([(171, 115.2), (173.4, 118.6), (W, 118.6), (W, 72), (318, 72), (311, 66), (311, 113), (221, 113), (217.6, 116.4), (214, 119)], DEEP)  # fmt: skip
    p.box(171, 116.4, W, 119.4, DEEP)
    p.poly([(262, 71), (270, 66), (318, 66), (326, 60), (326, 14), (320, 14), (320, 56), (312, 61), (268, 61)], DEEP)
    _tracks(p)
    for u, v in (*SEEN.values(), *UNSEEN):
        _outline(p, u, v)
    for n, (u, v) in SEEN.items():
        p.text(n, u + 10.2, v + 20.6, 1.9, INK)
    p.text("ESSOR 801", 94.6, 55.0, 2.9, INK)
    for u, v, a, b, n, name in (*WIDE, *WIDE_UNSEEN, *NETS):
        _pads(p, u, v, a, b, n)
        if name.startswith("U1") or name.startswith("U2"):
            p.text(name, u - 5.4, v + b / 2 + 1.6, 1.8, INK)
            p.line([(u - 2, v + b / 2 + 0.8), (u + a / 2, v + b / 2 + 0.8)], INK, 0.25)
        elif name == "U6":
            p.text(name, u - 5.4, v - 7.2, 1.8, INK)
        elif name == "RN3":
            p.text(name, u - 7.4, v, 1.8, INK, turn=90)
        elif name:
            p.text(name, u, v + b / 2 + 1.6, 1.8, INK)
    for u, v, name in (*SHROUDS, *SHROUDS_UNSEEN):
        p.line([(u - 3.4, v + 4), (u + 3.4, v + 4), (u + 3.4, v - 4), (u + 1, v - 4)], INK, 0.3)
        if name:
            p.text(name, u + 1.4, v + 5.4, 1.8, INK)
    for u, v, name in (*POSTS, *POSTS_UNSEEN):
        p.line([(u + 2.9, v + 4), (u + 2.9, v - 4)], INK, 0.3)
        if name:
            p.text(name, u, v + 5.3, 1.8, INK)
    p.text("J20", 170.8, 117.0, 1.8, INK)
    p.text("U5", 215.4, 117.2, 1.8, INK)
    p.text("J4", 210.6, 92.0, 1.8, INK)
    p.text("R7", 231.6, 64.3, 1.7, INK)
    p.text("R8", 231.6, 61.6, 1.7, INK)
    for u, a, b in ((178, "R57", "R58"), (194, "R50", "")):
        p.text(a, u, 74.6, 1.5, INK, turn=90)
        p.text(b, u + 11, 74.6, 1.5, INK, turn=90)
    p.text("R59", 199.0, 120.4, 1.5, INK)
    p.line([(180.4, 116), (180.4, 117.2), (190.6, 117.2), (190.6, 116)], INK, 0.3)
    for u, v, up in small():
        e, f = (0.85, 1.75) if up else (1.75, 0.85)
        p.box(u - e, v - f, u + e, v + f, TIN)
    fingers(p, *TONGUE["card"])
    return p


def package():
    """Top of a chess chip: pale spot at pin 1, the stripe to the lid, the lid's print. Lines with codes and dates are only grey rows."""
    p = Pic(BODY, BODY, 9.0, CERAMIC)
    c, q = BODY / 2, LID / 2
    p.disc(c + 14.8, c + 14.6, 0.55, ((168, 158, 160), 0.5, 0.0))
    p.box(c - 0.45, c - q - 4.3, c + 0.45, c - q, LIDGOLD)
    p.box(c - q, c - q, c + q, c + q, LIDGOLD)
    r = random.Random(3)
    for _ in range(90):  # brushed plating
        x, z, g = r.uniform(c - q, c + q - 3), r.uniform(c - q, c + q), r.randint(-7, 7)
        p.box(x, z, x + r.uniform(0.6, 3), z + 0.16, (tuple(v + g for v in LIDGOLD[0]), 0.3, 0.45))
    p.line([(c - q + 0.3, c + q - 0.3), (c + q - 0.3, c + q - 0.3), (c + q - 0.3, c - q + 0.3), (c - q + 0.3, c - q + 0.3), (c - q + 0.3, c + q - 0.3)], ((238, 206, 146), 0.26, 0.5), 0.35)  # fmt: skip
    ink = ((44, 34, 24), 0.5, 0.0)
    x, z = c + 5.2, c + 5.9  # the maker's mark: a black disc with slanting stripes
    p.disc(x, z, 2.5, ink)
    for i, h in enumerate((0.8, 1.35, 1.35, 0.8)):
        a = (i - 1.5) * 0.62
        p.line(
            [(x + a - h * 0.8, z - a - h * 0.8), (x + a + h * 0.8, z - a + h * 0.8)], ((214, 172, 104), 0.3, 0.4), 0.34
        )
    p.text("VLSI", c + 5.2, c - 2.4, 3.6, ink, "EBGaramond.ttf", turn=-90)
    for x, long in ((0.6, 16.8), (-2.0, 9.4), (-4.4, 11.0)):
        e = c + 8.4
        while e > c + 8.4 - long:
            n = r.uniform(0.7, 1.3)
            p.box(c + x - 0.6, e - n, c + x + 0.6, e, ((122, 88, 46), 0.42, 0.2))
            e -= n + r.choice((0.3, 0.3, 0.3, 0.9))
    p.text("PROTO USA", c - 6.8, c + 2.6, 1.5, ink, "EBGaramond.ttf", turn=-90)
    return p


def pins():
    """Row of pins in the shade under a package."""
    p = Pic(BODY, 1.8, 9.0, ((16, 34, 20), 0.6, 0.0))
    p.box(0, 0.9, BODY, 1.8, ((9, 14, 10), 0.8, 0.0))
    for i in range(14):
        x = BODY / 2 + (i - 6.5) * 2.54
        p.box(x - 0.26, 0, x + 0.26, 1.8, ((176, 160, 116), 0.4, 0.3))
    return p


def socket():
    """The socketed chip from above: brown frame with 21 contacts a side, cut corners, blank label over the maker's word."""
    a = SOCKET[2]
    p = Pic(a, a, 8.0, SOCKETS)
    c = a / 2
    for i in range(21):
        t = c + (i - 10) * 1.27
        for s in (-1, 1):
            for e, f, col in ((0.42, 1.25, ((26, 18, 17), 0.7, 0.0)), (0.2, 1.0, ((176, 146, 124), 0.36, 0.3))):
                q = c + s * 15.6
                p.box(t - e, q - f, t + e, q + f, col)
                p.box(q - f, t - e, q + f, t + e, col)
    for s in (-1, 1):
        for t in (-1, 1):
            p.line([(c + s * 13.6, c + t * 13.6), (c + s * 16.6, c + t * 16.6)], ((22, 15, 14), 0.7, 0.0), 1.3)
    p.box(c - 14.5, c - 14.5, c + 14.5, c + 14.5, ((14, 11, 11), 0.8, 0.0), 0.8)
    p.box(c - 13.8, c - 13.8, c + 13.8, c + 13.8, CHIP, 0.5)
    grey = ((172, 172, 170), 0.5, 0.0)
    p.text("MAX", c + 1.0, c - 2.0, 3.9, grey, turn=90)
    p.text("EPM7128ELC84-10", c + 4.9, c, 2.0, grey, "FiraSansCondensed-Regular.ttf", turn=90)
    p.box(c - 10.8, c - 12.6, c - 1.6, c + 12.8, ((236, 226, 212), 0.55, 0.0), 1.4)
    return p


def module():
    """Print side of the delay module."""
    p = Pic(MODULE[2], MODULE[3], 9.0, ((25, 24, 26), 0.42, 0.0))
    grey = ((104, 104, 108), 0.5, 0.0)
    p.text("DDU47F", 6.4, 10.6, 1.7, grey, turn=-90)
    p.line([(5.4, 16.2), (7.4, 16.2), (6.4, 18.2), (5.4, 16.2)], grey, 0.25)
    for z in (1.6, 19.4):
        p.disc(1.6, z, 0.4, grey)
    return p


def can():
    p = Pic(CAN[2], CAN[3], 9.0, ((172, 172, 172), 0.32, 0.4))
    ink = ((70, 70, 74), 0.5, 0.0)
    p.print_lines(3.2, 5.6, 4.6, 14, 1, ink, 2, 1.0)
    p.text("16.000MHz", 6.2, 10.6, 1.6, ink, "FiraSansCondensed-Regular.ttf", turn=90)
    p.text("DALE", 9.0, 7.2, 1.6, ink, "FiraSansCondensed-Regular.ttf", turn=90)
    p.disc(10.6, 2.4, 0.5, ink)
    return p


def net():
    """Resistor network: gold-brown, a bar at pin 1, print too small to read."""
    p = Pic(10.4, 5.4, 9.0, NET)
    dark = ((150, 98, 44), 0.45, 0.0)
    p.box(1.0, 1.2, 1.6, 4.2, dark)
    p.print_lines(2.6, 1.2, 9.2, 4.2, 2, dark, 6, 0.5)
    return p


def pictures():
    return {"chess": face(), "c_pga": package(), "c_pins": pins(), "c_socket": socket(), "c_module": module(), "c_can": can(), "c_net": net()}  # fmt: skip


# --- shapes -------------------------------------------------------------------------------------------------------------------------
def small():
    """(u, v, standing) of the resistors and capacitors."""
    return [(u + i * a, v + i * b, up) for u, v, a, b, n, up in ROWS for i in range(n)]


def _top(s, u, v, a, b, z, name, turn=False, part=(0, 0, 1, 1)):
    """Flat face with a picture or part of one."""
    r = s.bit(name, part)
    uv = [(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])]
    n = s._add(
        [(u - a / 2, v - b / 2, z), (u + a / 2, v - b / 2, z), (u + a / 2, v + b / 2, z), (u - a / 2, v + b / 2, z)]
    )
    s.poly([n, n + 1, n + 2, n + 3], uv[1:] + uv[:1] if turn else uv)


def _legs(s, u, v, a, b, n, z=1.4, out=1.5, half=0.21, step=1.27, sides=(-1, 1), col="tin"):
    """Gull wing legs along the long sides: one slope and one foot each."""
    for i in range(n):
        t = (i - (n - 1) / 2) * step
        for q in sides:
            e = (b if a > b else a) / 2
            line = [(e, z), (e + out * 0.62, 0.16), (e + out, 0.12)]
            for (c, y), (d, w) in zip(line, line[1:]):
                pts = [(c, t - half, y), (d, t - half, w), (d, t + half, w), (c, t + half, y)]
                k = s._add([(u + g, v + q * f, h) for f, g, h in pts] if a > b else [(u + q * f, v + g, h) for f, g, h in pts])  # fmt: skip
                turn = q > 0 if a > b else q < 0
                s.poly([k + 3, k + 2, k + 1, k] if turn else [k, k + 1, k + 2, k + 3], col)


def _package(s, u, v, dot=False):
    q, z = BODY / 2, 1.8
    r = s.rects["c_pins"][0]
    ring = [(u - q, v - q), (u + q, v - q), (u + q, v + q), (u - q, v + q)]
    g = 0.7
    low = [(u - q + g, v - q + g), (u + q - g, v - q + g), (u + q - g, v + q - g), (u - q + g, v + q - g)]
    for i in range(4):
        (a, b), (c, d) = low[i], low[(i + 1) % 4]
        n = s._add([(a, b, 0), (c, d, 0), (c, d, z), (a, b, z)])
        s.poly([n, n + 1, n + 2, n + 3], [(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])])
        (a, b), (c, d) = ring[i], ring[(i + 1) % 4]
        n = s._add([(a, b, z), (c, d, z), (c, d, z + 2.1), (a, b, z + 2.1)])
        s.poly([n, n + 1, n + 2, n + 3], "purple")
    _top(s, u, v, BODY, BODY, z + 2.1, "c_pga")
    s.box(LID, LID, 0.55, "gold", u, v, z + 2.1)
    e = LID / BODY / 2
    _top(s, u, v, LID, LID, z + 2.68, "c_pga", part=(0.5 - e, 0.5 - e, 0.5 + e, 0.5 + e))
    if dot:  # a dab of red paint on one lid
        k = [(u - 9.2 + 1.3 * math.cos(i * math.tau / 12), v - 5.4 + 2.1 * math.sin(i * math.tau / 12), z + 2.74) for i in range(12)]  # fmt: skip
        n = s._add(k)
        s.poly(list(range(n, n + 12)), "red")


def _socket(s):
    u, v, a = SOCKET
    q, h, c = a / 2, 6.6, 2.2
    out = [(-q + c, -q), (q, -q), (q, q), (-q, q), (-q, -q + c)]
    lo = s._add([(u + x, v + y, 0) for x, y in out])
    hi = s._add([(u + x, v + y, h) for x, y in out])
    for i in range(5):
        j = (i + 1) % 5
        s.poly([lo + i, lo + j, hi + j, hi + i], "brown")
    r = s.rects["c_socket"][0]

    def uv(x, y):
        return (r[0] + (r[2] - r[0]) * (x + q) / a, r[1] + (r[3] - r[1]) * (y + q) / a)

    k, e, floor, chip = 14.5, 13.8, h - 1.9, h - 0.7
    square = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    rim = s._add([(u + x * k, v + y * k, h) for x, y in square])
    outer = [[out[4], out[0], out[1]], [out[1], out[2]], [out[2], out[3]], [out[3], out[4]]]
    for i in range(4):
        j = (i + 1) % 4
        side = outer[i]
        n = s._add([(u + x, v + y, h) for x, y in side])
        idx = [*range(n, n + len(side)), rim + j, rim + i]
        s.poly(idx, [uv(x, y) for x, y in side] + [uv(square[j][0] * k, square[j][1] * k), uv(square[i][0] * k, square[i][1] * k)])  # fmt: skip
    well = s._add([(u + x * k, v + y * k, floor) for x, y in square])
    for i in range(4):
        j = (i + 1) % 4
        s.poly([rim + i, rim + j, well + j, well + i], "brown")
    s.poly([well, well + 1, well + 2, well + 3], "void")
    s.box(2 * e + 1.0, 2 * e + 1.0, chip - floor, "chip", u, v, floor, None, 0.5)
    t = e / a
    _top(s, u, v, 2 * e, 2 * e, chip + 0.03, "c_socket", part=(0.5 - t, 0.5 - t, 0.5 + t, 0.5 + t))


def _shroud(s, u, v):
    """Tall black shell round two pins, slots in the side that looks to the bracket."""
    a, b, h = 5.8, 7.4, 11.0
    s.trough(u, v, a, b, h, "black2", "void", 0.9, 0.7)
    for q in (-1.4, 1.4):
        s.box(0.7, 0.7, 5.4, "gold", u, v + q, h * 0.3)
    x = u + a / 2 + 0.05
    for y0, y1, z0, z1 in ((-0.8, 0.8, 3.4, h - 0.8), (-3.0, -2.4, 4.6, h - 1.4), (2.4, 3.0, 4.6, h - 1.4)):
        s.quad([(x, v + y0, z0), (x, v + y1, z0), (x, v + y1, z1), (x, v + y0, z1)], s.spot("void"))


def _posts(s, u, v):
    s.box(5.0, 7.6, 2.4, "black2", u, v, 0)
    for i in range(3):
        for q in (-1.27, 1.27):
            s.box(0.64, 0.64, 6.4, "gold", u + q, v + (i - 1) * 2.54, 2.4, None, 0.1)


def _can(s):
    """Oscillator: metal can with round corners on its flange, standing on four short legs."""
    u, v, a, b = CAN

    def loop(a, b, r):
        out = []
        for i, (x, y) in enumerate(((1, -1), (1, 1), (-1, 1), (-1, -1))):
            for k in range(3):
                t = -math.pi / 2 + i * math.pi / 2 + k * math.pi / 4
                out.append((u + x * (a / 2 - r) + r * math.cos(t), v + y * (b / 2 - r) + r * math.sin(t)))
        return out

    rings = [(loop(a, b, 2.4), 0.9), (loop(a, b, 2.4), 1.7), (loop(a - 1.0, b - 1.0, 2.0), 1.9), (loop(a - 1.2, b - 1.2, 2.0), 5.7), (loop(a - 2.2, b - 2.2, 1.6), 6.2)]  # fmt: skip
    at = [s._add([(x, y, z) for x, y in q]) for q, z in rings]
    for lo, hi in zip(at, at[1:]):
        for i in range(12):
            j = (i + 1) % 12
            s.poly([lo + i, lo + j, hi + j, hi + i], "bright")
    r = s.rects["c_can"][0]
    s.poly([at[-1] + i for i in range(12)], [(r[0] + (r[2] - r[0]) * ((x - u) / a + 0.5), r[1] + (r[3] - r[1]) * ((y - v) / b + 0.5)) for x, y in rings[-1][0]])  # fmt: skip
    for x in (-3.8, 3.8):
        for y in (-7.6, 7.6):
            s.box(0.5, 0.5, 0.9, "tin", u + x, v + y, 0)


def _module(s):
    """Delay module: a black block as tall as it is deep, seven legs along each long side."""
    u, v, a, b = MODULE
    s.box(a, b, 6.2, "black2", u, v, 1.4)
    _top(s, u, v, a, b, 7.63, "c_module")
    for q in (-1, 1):
        for i in range(7):
            y, x = v + (i - 3) * 2.54, u + q * (a / 2 + 0.05)
            c = [(x, y - 0.25 * q, 0), (x, y + 0.25 * q, 0), (x, y + 0.25 * q, 4.4), (x, y - 0.25 * q, 4.4)]
            s.quad(c, s.spot("tin"))


def parts(s, dab):
    """Everything on the component side; `s` stands in the frame of the card. The red dab is on one of the two cards."""
    for n, (u, v) in SEEN.items():
        _package(s, u, v, dab and n == "U3")
    for u, v in UNSEEN:
        _package(s, u, v)
    _socket(s)
    _can(s)
    _module(s)
    for u, v, a, b, n, _ in (*WIDE, *WIDE_UNSEEN):
        s.box(a, b, 2.2, "chip", u, v, 0.15, "t_so" if a > b else "chip2", 0.2)
        _legs(s, u, v, a, b, n)
    for u, v, a, b, n, _ in NETS:
        s.box(a, b, 2.2, "net", u, v, 0.15, None, 0.15)
        _top(s, u, v, a - 0.3, b - 0.3, 2.38, "c_net", a < b)
        _legs(s, u, v, a, b, n)
    for u, v, _ in (*SHROUDS, *SHROUDS_UNSEEN):
        _shroud(s, u, v)
    for u, v, _ in (*POSTS, *POSTS_UNSEEN):
        _posts(s, u, v)
    s.box(2.4, 5.0, 2.4, "black2", 170.4, 112.4, 0)  # J20, two posts
    for q in (-1.27, 1.27):
        s.box(0.64, 0.64, 6.0, "gold", 170.4, 112.4 + q, 2.4, None, 0.1)
    for i, (u, v, up) in enumerate(small()):
        a, b = (1.3, 2.0) if up else (2.0, 1.3)
        s.box(a, b, 0.7, "smdr" if i % 3 else "smdc", u, v, 0.1)
    # a resistor on two leads, added by hand beside the socket
    s.wire([(171.8, 68.6, 0.4), (168.6, 67.4, 2.0), (167.0, 65.6, 2.2)], 0.24, "tin", 3)
    s.wire([(167.0, 61.8, 2.2), (167.6, 60.4, 2.0), (172.4, 56.6, 0.4)], 0.24, "tin", 3)
    s.rod(167.0, 0, 2.2, 0.95, 61.6, 65.8, "brown", "y", 6)
