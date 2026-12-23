"""The console typewriter: an IBM electric typewriter that Soroban Engineering turned into a printer and keyboard for the computer.
Own frame: x across, front -Y, middle of the machine at the origin, z = 0 on the table."""

import math

import geo
import keyboard as kb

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


def build(m, arts):
    out = [sweep("shell", SHELL, m["tw"], 28, 40)]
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
    for x in (-126, 122):
        out.append(geo.box("tabhole", (25, 5, 15), (x, -45, 152), m["pd_void"], 1, 1))
        tab = geo.box("tab", (21, 12, 7), (x, -51, 157), m["pd_deck"], 1.5, 1)
        out.append(tab)
    # Soroban's base: the tray that stands out in front, light band, dark gap, feet
    out.append(geo.box("band", (2 * HW - 26, 150, 20), (0, -119, 31), m["pd_deck"], 2, 1))
    tray = [(-40, 8), (-190, 8), (-196, 15), (-196, 27), (-188, 32), (-40, 32)]
    out.append(geo.prism("tray", tray, "x", -HW + 32, HW - 32, m["tw"], 2.5, 2))
    for x in (-1, 1):
        for y in (-150, 165):
            out.append(geo.cylinder("foot", 11, 0, 14, "z", m["pd_rubber"], (x * 150, y), 12))
    return out + carriage(m)


def carriage(m):
    """Platen with its paper, end plates, knobs, paper bail and levers. The carriage stands to the right, as in the photo."""
    out = []
    cx, y, z, half = 62.0, 128.0, 224.0, 238.0
    x0, x1 = cx - half, cx + half
    out.append(geo.cylinder("platen", 21, x0, x1, "x", m["pd_rubber"], (y, z), 28))
    out.append(geo.box("rail", (2 * half, 40, 14), (cx, y + 4, 178), m["pd_steel"], 2, 1))
    out.append(geo.box("tray", (2 * half - 12, 5, 40), (cx, y + 32, 200), m["tw"], 2, 1))
    paper = []
    for i in range(15):  # up the front, round the platen, back over the paper table
        t = math.radians(-60 + 170 * i / 14)
        paper.append((y - 21.8 * math.cos(t), z + 21.8 * math.sin(t)))
    paper += [(y + 34, z + 26), (y + 60, z + 24)]
    inner = [(a + 0.0, b - 0.5) for a, b in reversed(paper)]
    sheet = geo.prism("paper", paper + inner, "x", cx - 200, cx + 196, m["pd_paper"])
    geo.shade(sheet, math.radians(60))
    out.append(sheet)
    side = [(y - 26, 172), (y - 32, 212), (y - 30, 246), (y - 18, 262), (y + 36, 264), (y + 48, 254), (y + 40, 172)]
    for x in (x0 - 7, x1):
        out.append(geo.prism("end", side, "x", x, x + 7, m["tw"], 1.6, 2))
    for s, x in ((-1, x0 - 7), (1, x1 + 7)):
        out.append(geo.cylinder("axle", 5, x, x + s * 9, "x", m["pd_steel"], (y, z), 10))
        out.append(
            geo.cylinder(
                "knob", 21, min(x + s * 8, x + s * 27), max(x + s * 8, x + s * 27), "x", m["pd_tan"], (y, z), 24, 2.2
            )
        )
        out.append(
            geo.cylinder(
                "knobcap",
                7,
                min(x + s * 26, x + s * 28.5),
                max(x + s * 26, x + s * 28.5),
                "x",
                m["pd_steel"],
                (y, z),
                14,
                0.8,
            )
        )
        out.append(
            geo.tube(
                "lever",
                [(x + s * 4, y + 20, 262), (x + s * 5, y + 8, 276), (x + s * 6, y - 8, 284)],
                1.8,
                m["pd_steel"],
                6,
                3,
            )
        )
    out.append(geo.cylinder("bail", 2.6, x0 + 4, x1 - 4, "x", m["pd_steel"], (y - 26, z + 16), 10))
    for x in (cx - 118, cx + 20, cx + 140):
        out.append(geo.cylinder("roller", 7.5, x, x + 17, "x", m["pd_rubber"], (y - 26, z + 16), 14, 1))
    # carriage return lever and release at the left
    out.append(geo.box("release", (52, 7, 6), (x0 - 30, y - 34, 197), m["pd_black"], 1.5, 1))
    out.append(geo.box("release", (44, 22, 8), (x0 - 2, y - 40, 190), m["pd_tan"], 2, 1))
    return out
