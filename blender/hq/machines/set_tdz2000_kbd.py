"""Intergraph's keyboard with speakers for the TDZ 2000, made by NMB as RT915CTW: 104 keys, and behind them a hump with two speakers and a
control panel. Every key is an object of its own: the hall presses them one by one.

Sizes come from two photos whose cameras were solved together from the pitch of the keys (rms 1.6 pixels of 1200). Frame while it is drawn: x from
the left edge of the left Ctrl key, y from the front edge of its row to the rear, z from the table; `keyboard` moves it to the middle at last."""

import math

import geo
import keyboard as kb
from parts import mark

from machines import set_tdz2000_art as prints
from machines import set_tdz2000_keys as table
from machines.dim8100_live import tag

U = kb.U
X0, X1 = -9.0, 449.5
SLOPE = 4.46
RISE = math.tan(math.radians(SLOPE))
KEYS_Y = (table.FN + 1) * U  # rear edge of the function keys
TOP = (6.3, 5.6)
BACK, SINK, HEIGHT, TRAVEL = 1.1, 1.8, 11.6, 3.6
SCULPT = {5: (1.0, 6), 4: (1.0, 5), 3: (0.4, 2), 2: (0.0, -1), 1: (0.3, -4), 0: (0.6, -5)}
MIDDLE = ((X0 + X1) / 2, 111.0)  # goes to the origin of the set
SIDE = [
    (141, 30),
    (142, 42),
    (145.5, 46.4),
    (160, 56),
    (182, 69),
    (205, 76),
    (222, 80),
    (226.5, 77),
    (235, 34.5),
    (234, 30),
]  # speakers: (y, z)
LOWER = [
    (141, 30),
    (142, 41.6),
    (146, 45.6),
    (160, 53),
    (182, 63.6),
    (205, 70.5),
    (222, 74.5),
    (226.8, 71.5),
    (235, 34.5),
    (234, 30),
]  # between them
LEFT, RIGHT = (0.0, 122.5), (314.7, 437.0)
GRILLE = ((148.5, 177.0), (181.0, 211.5))
POCKET = (154.0, 282.0, 152.0, 186.0)
DEPTH = 5.4  # of the pocket at its rear wall
STRIP = (155.0, 281.0, 187.0, 201.8)
GREEN = "#7be04c"


def top_z(y):
    """The upper tray: flat slope under the keys, steeper along the hump."""
    return 19.0 + RISE * y if y <= 138 else 19.0 + RISE * 138 + (y - 138) * 0.262


def on(profile, y):
    for (a, p), (b, q) in zip(profile, profile[1:], strict=False):
        if a <= y <= b:
            return p + (q - p) * (y - a) / (b - a)
    raise ValueError(y)


def keys():
    out = []
    for d in table.table():
        w, h = d["w"] * U, d["h"] * U
        row = 5 if d["y"] > 5 else int(d["y"]) + (1 if d["h"] == 2 else 0)
        dish = -0.5 if d["id"] == "Space" else 0.9
        k = kb.Key(
            d["x"] * U,
            KEYS_Y - (d["y"] + d["h"]) * U,
            w,
            h,
            prints.items(d["id"], w - TOP[0], h - TOP[1]),
            "a",
            row,
            dish,
        )
        k.id = d["id"]
        out.append(k)
    return out


def tray(m):
    """Upper half with the wells of the keys, and the wedge under it."""
    y1 = 203.0
    prof = [
        (-11, 7.2),
        (-12, 8.2),
        (-12, 17.4),
        (-10.4, 18.9),
        (-8, top_z(-8)),
        (138, top_z(138)),
        (y1 - 1.5, top_z(y1 - 1.5)),
        (y1, top_z(y1) - 1.2),
        (209, 26),
        (138, 15.2),
    ]
    ob = geo.prism("kbd_tray", prof, "x", X0, X1, m["paint"])
    geo.bevel(ob, 1.0, 2, 50)
    for cutter in wells(m):
        geo.cut(ob, [cutter], m["void"])
    under = geo.prism(
        "kbd_base",
        [(-9, 4.6), (0, 4.0), (139, 0.4), (202, 11.6), (206, 27), (138, 16), (-9, 8.5)],
        "x",
        X0 + 1.2,
        X1 - 1.2,
        m["paint"],
    )
    for o in (ob, under):
        geo.shade(o, math.radians(30))
    feet = [geo.box("kbd_foot", (18, 9, 4.2), (x, 8, 0), m["rubber"], 0.5, 1) for x in (22, 418)]
    return [
        ob,
        under,
        *feet,
        geo.prism(
            "kbd_rear", [(190, 10.5), (222, 0.4), (225, 1.6), (234, 33), (190, 33)], "x", 12, 425, m["paint"], 0.8, 1
        ),
    ]


def wells(m):
    n, p, f, g = table.NAV, table.PAD, table.FN, 0.085
    boxes = [
        (0, 0, 15, 5),
        (0, f, 1, f + 1),
        (2, f, 6, f + 1),
        (6.5, f, 10.5, f + 1),
        (11, f, 15, f + 1),
        (n, f, n + 3, f + 1),
        (n, 3, n + 3, 5),
        (p, 0, p + 4, 5),
    ]

    def plane(pts):
        ob = geo.prism("well", [(x * U, y * U - KEYS_Y) for x, y in pts], "z", -9.0, 20.0, m["void"])
        return kb.tilt_onto(ob, SLOPE, KEYS_Y, top_z(KEYS_Y))

    for a, b, c, d in boxes:
        yield plane([(a - g, b - g), (c + g, b - g), (c + g, d + g), (a - g, d + g)])
    yield plane(
        [
            (n - g, -g),
            (n + 3 + g, -g),
            (n + 3 + g, 1 + g),
            (n + 2 + g, 1 + g),
            (n + 2 + g, 2 + g),
            (n + 1 - g, 2 + g),
            (n + 1 - g, 1 + g),
            (n - g, 1 + g),
        ]
    )


def block(m, x0, x1, prof, draft0, draft1):
    """Piece of the hump; its ends lean in by `draft` mm at the top."""
    ob = geo.prism("hump", prof, "x", x0, x1, m["paint"])
    for v in ob.data.vertices:
        t = max(0.0, (v.co.z - 34) / 46)
        v.co.x += draft0 * t if v.co.x < (x0 + x1) / 2 else -draft1 * t
    geo.bevel(ob, 1.4, 2, 34)
    return ob


def hump(m):
    left, right = block(m, *LEFT, SIDE, 7.6, 3.0), block(m, *RIGHT, SIDE, 3.0, 7.0)
    mid = block(m, LEFT[1] - 3.5, RIGHT[0] + 3.5, LOWER, 0, 0)
    for ob, x in ((left, 11.0), (right, 338.0)):
        for y0, y1 in GRILLE:
            ys = [y0, *(y for y, _ in SIDE if y0 < y < y1), y1]
            line = [(y, on(SIDE, y)) for y in ys]
            prof = [(y, z - 3.4) for y, z in line] + [(y, z + 6) for y, z in line[::-1]]
            geo.cut(
                ob, [geo.prism("s", prof, "x", x + 4.35 * i, x + 4.35 * i + 2.0, None) for i in range(21)], m["grille"]
            )
    x0, x1, y0, y1 = POCKET
    a, b = (y0, on(LOWER, y0) - 0.1), (y1, on(LOWER, y1) - DEPTH)
    geo.cut(mid, [geo.prism("s", [a, b, (y1, 90), (y0, 90)], "x", x0, x1, None)], m["paint"])
    for ob in (left, right, mid):
        geo.shade(ob, math.radians(26))
    return [left, right, mid]


def floor_at(t, out=0.0):
    """Point (y, z) of the pocket's floor `t` mm from its rear wall, raised by `out`."""
    y0, y1 = POCKET[2:]
    a, b = geo.Vector((0, y0, on(LOWER, y0) - 0.1)), geo.Vector((0, y1, on(LOWER, y1) - DEPTH))
    d = (a - b).normalized()
    return b + d * t + geo.Vector((0, d.z, -d.y)) * out


def slope():
    d = floor_at(0) - floor_at(1)
    return math.degrees(math.atan2(d.z, d.y))


def quad(m, arts, name, size, at, tilt, lift=0.1):
    t = math.radians(tilt)
    up = geo.Vector((0, math.cos(t), math.sin(t)))
    n = geo.Vector((0, -math.sin(t), math.cos(t)))
    return geo.decal("print_" + name, *size, geo.Vector(at) + n * lift, (1, 0, 0), up, m["print"], arts[name][0])


def controls(m, arts):
    """The pocket with its two slide switches, volume knob, mute button and microphone, and above it the strip with three lamps."""
    x0, tilt = POCKET[0], slope()
    out = [quad(m, arts, "panel", prints.PANEL, (x0 + 64, *floor_at(17.9)[1:]), tilt)]

    def seat(ob, x, t, lift=0.0):
        return geo.move(ob, (x0 + x, *floor_at(t, lift)[1:]), (tilt, 0, 0))

    for x, knob in ((17.6, -2.4), (50.9, 2.9)):  # slots with a stepped slide
        out.append(seat(geo.box("slideslot", (11.8, 5.0, 0.3), (0, 0, 0), m["slot"], 0), x, 14.6, 0.0))
        out.append(seat(geo.box("slide", (6.4, 4.4, 1.9), (knob, 0, 0), m["knob"], 0.4, 1), x, 14.6, 0.2))
        out.append(seat(geo.box("slide", (2.2, 4.2, 4.2), (knob, 0, 0), m["knob"], 0.5, 1), x, 14.6, 0.4))
    ring = [
        [(r * math.cos(math.tau * i / 30), r * math.sin(math.tau * i / 30), z) for i in range(30)]
        for r, z in ((7.7, 0.4), (7.4, 9.0), (7.0, 9.9), (6.2, 10.3))
    ]
    knob = geo.loft("volume", ring, m["knob"])
    geo.shade(knob, math.radians(40))
    out.append(
        seat(
            geo.join(
                [
                    geo.cylinder("volumegap", 8.4, 0.05, 0.25, "z", m["slot"], (0, 0), 30),
                    knob,
                    geo.cylinder("volumemark", 0.6, 10.2, 10.45, "z", m["slot"], (-2.2, -3.6), 10),
                ],
                "volume",
            ),
            86.3,
            13.0,
        )
    )
    out.append(seat(geo.cylinder("mutegap", 5.7, 0.05, 0.25, "z", m["slot"], (0, 0), 24), 111.6, 12.0))
    out += tag("button_mute", seat(geo.cylinder("mute", 5.0, 0.0, 4.2, "z", m["knob"], (0, 0), 24, 0.8), 111.6, 12.0))
    # microphone: a small wedge-shaped dent with four holes, the sign in front of it
    out.append(seat(geo.box("micplate", (9.4, 9.0, 0.5), (0, 0, -0.1), m["paint"], 0.2, 1), 62.4, 30.0))
    out += [
        seat(geo.cylinder("michole", 0.62, 0.3, 0.5, "z", m["slot"], (x, y), 10), 62.4, 30.0)
        for x in (-1.4, 1.4)
        for y in (-2.0, 2.0)
    ]
    y = 147.6
    out.append(mark(m, arts, "mic", 6.0, (x0 + 62.4, y, on(LOWER, y) + 0.25), (1, 0, 0), (0, 1, 0.55)))
    a, b, c, d = STRIP
    za, zd = on(LOWER, c), on(LOWER, d)
    t = math.degrees(math.atan2(zd - za, d - c))
    out.append(quad(m, arts, "strip", prints.STRIP_MM, ((a + b) / 2, (c + d) / 2, on(LOWER, (c + d) / 2)), t, 0.2))
    rim = geo.box("stripgap", (b - a + 1.2, 16.6, 0.3), (0, 0, -0.18), m["seam"], 0)
    out.append(geo.move(rim, ((a + b) / 2, (c + d) / 2, on(LOWER, (c + d) / 2)), (t, 0, 0)))
    for n, x in (("lamp_power", 16.0), ("lamp_srs", 30.6), ("lamp_mute", 45.0)):
        ob = geo.box("lens", (2.2, 2.0, 0.5), (x - 63.0, 7.7 - 10.2, 0.05), m["lampoff"], 0.15, 1)
        out += tag(n, geo.move(ob, ((a + b) / 2, (c + d) / 2, on(LOWER, (c + d) / 2)), (t, 0, 0)))
    return out


def locks(m, arts):
    """Grey window over the number pad with the three lock lamps."""
    w, h = prints.WINDOW_MM
    x, y = 401.5, 120.0
    at = (x, y, top_z(y))
    out = [
        geo.move(geo.box("window", (w, h, 0.6), (0, 0, -0.15), m["slot"], 0.2, 1), at, (SLOPE, 0, 0)),
        quad(m, arts, "window", (w - 0.4, h - 0.4), at, SLOPE, 0.5),
    ]
    third = (w - 3.2) / 3
    for i, n in enumerate(("num", "caps", "scroll")):
        ob = geo.box(
            "lens", (3.6, 1.7, 0.5), (-w / 2 + 1.6 + third * i + 7.2, h / 2 - 14.6, 0.35), m["lampoff"], 0.15, 1
        )
        out += tag(f"lamp_{n}", geo.move(ob, at, (SLOPE, 0, 0)))
    return out


def sockets(m):
    """Three round housings on the right end of the hump: headphones, microphone, subwoofer."""
    out = []
    for y, z in ((157.0, 43.0), (173.0, 46.5), (189.0, 50.0)):
        out.append(geo.cylinder("jackhouse", 7.4, 424.0, 445.0, "x", m["paint"], (y, z), 24, 1.2))
        out.append(geo.box("jackhouse", (19, 14.8, 10), (434.8, y, z - 12), m["paint"], 0.6, 1))
        c = [
            [(x, y + r * math.cos(math.tau * i / 18), z + r * math.sin(math.tau * i / 18)) for i in range(18)]
            for r, x in ((3.9, 444.8), (3.9, 445.8), (3.0, 445.8), (3.0, 445.1), (2.0, 445.1), (2.0, 440))
        ]
        out.append(geo.loft("jackring", c, m["steel"], False, False))
        out.append(geo.cylinder("jackbore", 2.05, 440, 441.5, "x", m["void"], (y, z), 14))
    return out


def keyboard(m, arts):
    """(parts, {name: what the hall reads})."""
    every = keys()
    out = tray(m) + hump(m) + controls(m, arts) + locks(m, arts) + sockets(m)
    w, h = prints.LABEL_MM
    out.append(quad(m, arts, "warning", (w, h), (324.0, 51.0, top_z(51.0)), SLOPE, 0.12))
    out.append(geo.box("cordboot", (12, 14, 9), (34, 236, 8), m["cable"], 2, 2))
    made = arts["setkeys"]
    kb.assign(every, made)
    c, s = math.cos(math.radians(SLOPE)), math.sin(math.radians(SLOPE))
    about = {f"lamp_{n}": {"on": GREEN} for n in ("power", "srs", "mute", "num", "caps", "scroll")}
    about["button_mute"] = {"press": (0, 0.7, -1.6)}
    for k in every:
        wide = k.id == "Space"
        ob = kb.caps("caps", [k], {"a": m["key"]}, made["white"], TOP, HEIGHT, BACK, SCULPT, 2.0, True, 3, not wide)
        out += tag("key_" + k.id, kb.tilt_onto(ob, SLOPE, KEYS_Y, top_z(KEYS_Y) - SINK))
        about["key_" + k.id] = {"under": "keys", "press": (0.0, TRAVEL * s, -TRAVEL * c)}
    for ob in out:
        geo.move(ob, (-MIDDLE[0], -MIDDLE[1], 0))
    return out, about


CORD = (34.0 - MIDDLE[0], 243.0 - MIDDLE[1], 12.5)  # where the lead leaves


def far(m):
    p = m["paint"]
    out = [
        geo.prism(
            "f",
            [(-12, 4), (139, 0.4), (206, 12), (209, 26), (203, top_z(203)), (138, top_z(138)), (-12, 18)],
            "x",
            X0,
            X1,
            p,
        )
    ]
    out += [geo.prism("f", [SIDE[i] for i in (0, 1, 3, 4, 6, 8)], "x", a, b, p) for a, b in (LEFT, RIGHT)]
    out += [
        geo.prism("f", [LOWER[i] for i in (0, 1, 3, 4, 6, 8)], "x", LEFT[1], RIGHT[0], p),
        geo.prism("f", [(190, 10.5), (222, 0.4), (234, 33), (190, 33)], "x", 12, 425, p),
    ]
    n, q, f = table.NAV, table.PAD, table.FN
    for x, y, w, h in (
        (0, 0, 15, 5),
        (0, f, 1, 1),
        (2, f, 4, 1),
        (6.5, f, 4, 1),
        (11, f, 4, 1),
        (n, f, 3, 1),
        (n, 3, 3, 2),
        (n, 0, 3, 1),
        (n + 1, 1, 1, 1),
        (q, 0, 4, 5),
    ):
        ob = geo.box("f", (w * U - 4, h * U - 4, 11), ((x + w / 2) * U, (y + h / 2) * U - KEYS_Y, -1), p, 0)
        out.append(kb.tilt_onto(ob, SLOPE, KEYS_Y, top_z(KEYS_Y)))
    for ob in out:
        geo.move(ob, (-MIDDLE[0], -MIDDLE[1], 0))
    return out
