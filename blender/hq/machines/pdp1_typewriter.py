"""The console typewriter: an IBM electric typewriter that Soroban Engineering turned into a printer and keyboard for the computer.
Own frame: x across, front -Y, middle of the machine at the origin, z = 0 on the table."""

import math

import geo
import keyboard as kb
from machines import pdp1_live as live

HW = 203.0  # half width of the shell
TOP = (5.2, 4.6)  # how much smaller a key's top is than its pitch
# side view from the rear foot over the top to the front, (y, z)
SHELL = [
    (197, 14),
    (197, 100),
    (196, 176),
    (189, 200),
    (180, 205),
    (172, 198),
    (168, 150),
    (104, 146),
    (93, 160),
    (86, 226),
    (74, 233),
    (30, 234),
    (6, 229),
    (-12, 214),
    (-52, 146),
    (-62, 141),
    (-186, 111),
    (-196, 103),
    (-197, 52),
    (-150, 46),
    (-130, 12),
]
TILT = math.degrees(math.atan2(30, 124))
PLATEN = (62.0, 128.0, 224.0)  # its middle
ROUND = 21.8  # radius of the paper on it
LEAVES = 30.0  # degrees above the middle of the platen where the paper leaves it
BAIL = 12.0  # from there to the line typed last, which has to be seen over the paper bail and its rollers
WIDE = 216.0  # letter paper; the station's picture of it is 832 by 1088 pixels, and LONG gives it that shape
LONG = WIDE * 1088 / 832
ROWS = 28
DECK = (296.0, 121.0)  # the plate round the keys


def keys():
    """x from the middle, y from the rear edge of the deck; order is the order of the printed tops."""
    P, K = 19.05, kb.Key
    out = []
    x0 = -112.0
    top = [
        ('"', "1"),
        ("'", "2"),
        ("tilde", "3"),
        ("sub", "4"),
        ("or", "5"),
        ("and", "6"),
        ("<", "7"),
        (">", "8"),
        ("up", "9"),
        ("right", "0"),
        ("[", "("),
        ("]", ")"),
    ]
    out += [K(x0 + P * i, 14, P, P, ("2", *s), row=1) for i, s in enumerate(top)]
    out += [K(x0 + 8.3 + P * i, 34, P, P, ("L", c), row=2) for i, c in enumerate("QWERTYUIOP")] + [
        K(x0 + 8.3 + P * 10, 34, P, P, ("2", "bar", "under"), row=2)
    ]
    out += [K(x0 + 12.4 + P * i, 54, P, P, ("L", c), row=3) for i, c in enumerate("ASDFGHJKL")]
    out += [
        K(x0 + 12.4 + P * 9, 54, P, P, ("2", "+", "minus"), row=3),
        K(x0 + 12.4 + P * 10, 54, P, P, ("2", "over", "dot"), row=3),
    ]
    out += [K(x0 + 21.5 + P * i, 74, P, P, ("L", c), row=3) for i, c in enumerate("ZXCVBNM")]
    out += [
        K(x0 + 21.5 + P * (7 + i), 74, P, P, ("2", *s), row=3)
        for i, s in enumerate((("=", ","), ("times", "dot"), ("?", "/")))
    ]
    out += [
        K(-128, 0, 16, 16, ("W", "MAR", "REL"), row=1),
        K(-134, 17, 21, 23, ("W", "TAB", "KEY"), row=1),
        K(-122, 73, 21, 21, ("S", 1), row=3),
    ]
    out += [
        K(116.5, 0, 16, 16, ("W", "MAR", "SET"), row=1),
        K(117.5, 19, 16, 17, ("W", "BACK", "SPACE"), row=1),
        K(117, 37, 25, 32, ("W", "RETURN"), row=2),
        K(117, 73, 21, 21, ("S", -1), row=3),
    ]
    out.append(K(-59, 95, 121, 16, (), row=3, dish=0))
    return out


def sweep(name, pts, mat, soft, low):
    """Shell from side to side with rounded shoulders: a side view that draws in near its ends, above the height `low`."""
    n = 6
    cx, cz = 0.0, low
    steps = [(-HW + soft * (1 - math.cos(math.pi / 2 * i / n)), math.sin(math.pi / 2 * i / n)) for i in range(n + 1)]
    steps += [(-x, k) for x, k in reversed(steps)]
    loops = []
    for x, k in steps:
        d = soft * (1 - k)
        q = []
        for y, z in pts:
            f = max(0.0, min(1.0, (z - cz) / 60))
            r = math.hypot(y - cx, z - cz) or 1
            q.append(geo.Vector((x, y - (y - cx) / r * d * 0.75, z - (z - cz) / r * d * f)))
        loops.append(q)
    ob = geo.loft(name, loops, mat)
    geo.shade(ob, math.radians(42))
    return ob


def on_deck(u, v, dz=0.0):
    """Point of the sloping key deck: u across, v from its rear edge toward the typist."""
    a = math.radians(TILT)
    return (u, -64 - v * math.cos(a) - dz * math.sin(a), 141.5 - v * math.sin(a) + dz * math.cos(a))


BASKET = [(-93, 27), (-60, 36), (-34, 50), (-20, 66), (-16, 90), (16, 90), (20, 66), (34, 50), (60, 36), (93, 27), (91, 23), (-91, 23)]


def basket_opening(shell, m):
    """The flared opening in the top cover in front of the platen, narrow at the platen and wide toward the typist."""
    geo.cut(shell, [geo.prism("c", BASKET, "z", 196, 260, m["pd_void"])], m["pd_void"])
    return shell


def basket(m):
    """In the opening: the fan of type bars, the ribbon and the two posts of the card holder."""
    out = []
    for i in range(19):
        t = math.radians(-78 + 8.7 * i)
        p, q = (0.0, 84.0), (74 * math.sin(t), 84 - 52 * math.cos(t))
        ax, ay = p[0] + (q[0] - p[0]) * 0.34, p[1] + (q[1] - p[1]) * 0.34
        out.append(geo.tube("typebar", [(ax, ay, 210), ((ax + q[0]) / 2, (ay + q[1]) / 2, 207), (q[0], q[1], 203)], 1.0, m["pd_steel"], 3, 1))
    out.append(geo.box("ribbon", (30, 1.2, 6), (0, 89, 213), m["pd_red2"], 0))
    for x in (-11, 11):
        out.append(geo.box("cardpost", (5, 3, 24), (x, 86, 205), m["pd_steel"], 0.6, 1))
    return out


def build(m, arts):
    out = [basket_opening(sweep("shell", SHELL, m["tw"], 28, 40), m), *basket(m)]
    a = math.radians(TILT)
    right, up, nor = (1, 0, 0), (0, math.cos(a), math.sin(a)), (0, -math.sin(a), math.cos(a))
    del nor
    # light deck with the keys, one straight front corner cut as in the picture
    w, h = DECK
    plan = geo.rrect(w, h, 9, 4, 0, 0)
    deck = geo.prism("deck", plan, "z", 0, 2.2, m["pd_deck"], 0.7, 2)
    c = on_deck(0, h / 2, 0.2)
    geo.move(deck, c, (TILT, 0, 0))
    out.append(deck)
    ks = keys()
    kb.assign(ks, {"rects": arts["keys"]})
    caps = kb.caps(
        "keys",
        ks,
        {"a": m["print"]},
        arts["flat"]["pd_key"],
        top=TOP,
        height=9.5,
        back=0.4,
        sculpt={1: (0.8, 4), 2: (0.2, 1), 3: (0, -2)},
        r_top=3.2,
        seg=2,
        plain=True,
    )
    kb.tilt_onto(caps, TILT, on_deck(0, 5, 2.4)[1], on_deck(0, 5, 2.4)[2])
    out.append(caps)
    out.append(geo.decal("soroban", 27, 16, on_deck(-126.5, 62, 2.7), right, up, m["print"], arts["soroban"]))
    # cover seam, two cream tabs on the slope of the front
    for y0, z0, y1, z1 in ((-35.5, 175.5, 102, 175.5),):
        for s in (-1, 1):
            out.append(
                geo.box("seam", (0.6, y1 - y0 - 30, 1.1), (s * (HW - 2.4), (y0 + y1) / 2 + 12, z0), m["pd_seam"], 0)
            )
        out.append(geo.box("seam", (2 * HW - 40, 1.2, 1.1), (0, -34.2, z1), m["pd_seam"], 0))
    # RIBBON at the left, tabulator CLEAR and SET at the right: grey levers in dark slots
    for x, w in ((-124, 50), (112, 24), (137, 24)):
        out.append(geo.box("tabhole", (w + 3, 5, 24), (x, -45.5, 143), m["pd_void"], 0))
        tab = geo.prism("tab", [(-44, 163), (-50, 164), (-68, 152), (-67, 149.5), (-50, 157), (-44, 157)], "x", x - w / 2, x + w / 2, m["pd_key"], 0.7, 1)
        out.append(tab)
    # small windows beside the keys
    for x in (-178, 178):
        c = on_deck(x, 60, 0.0)
        pane = geo.box("pane", (14, 14, 4), (0, 0, -2), m["pd_seam"], 0)
        geo.move(pane, c, (TILT, 0, 0))
        out.append(pane)
    # Soroban's base: the tray that stands out in front, dark gap, feet
    out.append(geo.box("band", (2 * HW - 40, 140, 12), (0, -112, 42), m["pd_void"], 0))
    tray = [(-40, 8), (-176, 8), (-183, 15), (-187, 38), (-182, 43), (-40, 43)]
    out.append(geo.prism("tray", tray, "x", -HW + 22, HW - 22, m["tw"], 2.5, 1))
    for x in (-1, 1):
        for y in (-150, 165):
            out.append(geo.cylinder("foot", 11, 0, 14, "z", m["pd_rubber"], (x * 150, y), 12))
    return out + carriage(m, arts)


def way():
    """The paper from the typed line upwards, as ROWS + 1 even points of (y, z): on from the platen, and bending back more and more."""
    a = math.radians(LEAVES)
    _, y, z = PLATEN
    y, z, out = y - ROUND * math.cos(a), z + ROUND * math.sin(a), []
    y, z = y + BAIL * math.sin(a), z + BAIL * math.cos(a)
    for i in range(ROWS + 1):
        out.append((y, z))
        a = math.radians(LEAVES + 42 * (i / ROWS) ** 1.5)  # off the vertical
        y, z = y + LONG / ROWS * math.sin(a), z + LONG / ROWS * math.cos(a)
    return out


def sheet(m):
    """The sheet itself, from under the front of the platen up into sight."""
    _, y, z = PLATEN
    turn = [math.radians(-60 + (60 + LEAVES) * i / 9) for i in range(10)]
    pts = [(y - ROUND * math.cos(t), z + ROUND * math.sin(t)) for t in turn] + way()
    back = []
    for i, (py, pz) in enumerate(pts):
        (y0, z0), (y1, z1) = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        n = math.dist((y0, z0), (y1, z1))
        back.append((py + 0.5 * (z1 - z0) / n, pz - 0.5 * (y1 - y0) / n))
    ob = geo.prism("sheet", pts + back[::-1], "x", PLATEN[0] - WIDE / 2, PLATEN[0] + WIDE / 2, m["pd_paper"])
    geo.shade(ob, math.radians(60))
    return ob


def page(m):
    """What is typed: one surface on the front of the sheet, v = 0 (Blender) at the typed line, where the hall lays the station's own paper."""
    pts = way()

    def at(u, v):
        i = round((v + 0.5) * ROWS)
        (y0, z0), (y1, z1) = pts[max(i - 1, 0)], pts[min(i + 1, ROWS)]
        n = math.dist((y0, z0), (y1, z1))
        return geo.Vector((PLATEN[0] + WIDE * u, pts[i][0] - 0.4 * (z1 - z0) / n, pts[i][1] + 0.4 * (y1 - y0) / n))

    return geo.wrap_decal("paper", at, m["paper"], (0, 0, 1, 1), 1, ROWS)


def carriage(m, arts):
    """Platen with its paper, end plates, knobs, paper bail and levers. The carriage stands to the right, as in the photo."""
    out = []
    (cx, y, z), half = PLATEN, 238.0
    x0, x1 = cx - half, cx + half
    out.append(geo.cylinder("platen", 21, x0, x1, "x", m["pd_rubber"], (y, z), 28))
    out.append(geo.box("rail", (2 * half, 40, 14), (cx, y + 4, 178), m["pd_steel"], 2, 1))
    out.append(geo.box("tray", (2 * half - 12, 5, 40), (cx, y + 32, 200), m["tw"], 2, 1))
    out += [sheet(m), *live.mark("paper", page(m))]
    # end housings as wide as a hand, open slots on top with their levers, ribbed grey knobs
    side = [(y - 30, 176), (y - 36, 184), (y - 36, 226), (y - 30, 246), (y - 16, 260), (y + 4, 265), (y + 46, 263), (y + 56, 254), (y + 56, 196), (y + 48, 176)]
    for s, x in ((-1, x0), (1, x1)):
        a, b = sorted((x, x + s * 44))
        out.append(geo.prism("end", side, "x", a, b, m["tw"], 5, 2))
        for u in (13, 30):
            out.append(geo.box("endslot", (5, 34, 1), (x + s * u, y + 24, 263.6), m["pd_void"], 0))
            top = [(x + s * u, y + 22, 258), (x + s * u, y + 18, 272), (x + s * u, y + 12, 283)]
            out.append(geo.tube("lever", top, 2.0, m["pd_steel"], 5, 1))
        out.append(geo.box("release", (8, 6, 26), (x + s * 34, y - 25, 236), m["pd_knob"], 1.5, 1))
        e = x + s * 44
        out.append(geo.cylinder("axle", 5, *sorted((e - s, e + s * 9)), "x", m["pd_steel"], (y, z), 10))
        ring = [(y + r * math.cos(math.pi * i / 15), z + r * math.sin(math.pi * i / 15)) for i in range(30) for r in ((22.0 if i % 2 else 20.6),)]
        out.append(geo.prism("knob", ring, "x", *sorted((e + s * 8, e + s * 28)), m["pd_knob"]))
        out.append(geo.cylinder("knobcap", 17, *sorted((e + s * 27.5, e + s * 30)), "x", m["pd_knob"], (y, z), 24, 1.0))
    # black front of the carriage with its scale, right of the shell
    out.append(geo.box("front", (2 * half, 3, 30), (cx, y - 29, 186), m["pd_black"], 0.6, 1))
    out.append(geo.decal("scale", 97, 12, (HW + 47, y - 30.8, 203), (1, 0, 0), (0, 0, 1), m["print"], arts["scale"]))
    out.append(geo.cylinder("bail", 2.6, x0 + 4, x1 - 4, "x", m["pd_steel"], (y - 26, z + 16), 10))
    for x in (cx - 90, cx + 20, cx + 140):
        out.append(geo.cylinder("roller", 7.5, x, x + 17, "x", m["pd_rubber"], (y - 26, z + 16), 14, 1))
    # rack bar that stands out at the left
    out.append(geo.box("rackbar", (70, 12, 9), (x0 - 60, y + 20, 184), m["pd_steel"], 1, 1))
    return out
