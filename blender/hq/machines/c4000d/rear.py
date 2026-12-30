"""Rear of the 4000D: fan grille, I/O and card slots in their recess, upright slots, power supply opening.

Photo frame: rx = mm from the +X edge (the viewer's left from behind), dz = mm down from the top."""

import math

import geo
from machines.ultra20 import ports as up
from machines.c4000d import case
from machines.c4000d.case import B, sw, TOP, W

POCKET = 12.0  # depth of the recess that holds the shield and the slot covers
IO = (53.25, 104.0)  # middle of the I/O opening
BOARD = 35.0  # rx of the motherboard's surface
STACK = 7.6
FAN = (147.5, 81.5)  # middle of the rear fan: its screws sit at the upper ends of their slots

# ports of the Maximus VI Formula: kind, height above the board, mm down from the opening's top, caption
RING = [
    ("btn", 6.5, 11, None), ("btn", 19.5, 11, None),
    *(("usb2", 5 + STACK * i, 27, None) for i in range(4)),
    *(("usb3", 5 + STACK * i, 46, "SS") for i in range(4)),
    ("hdmi", 4.6, 66, None), ("dp", 13.4, 66, None), ("opt", 24.6, 66, None),
    ("usb3", 5.0, 87, None), ("usb3", 12.6, 87, None), ("rj", 24.2, 87, None),
    *(("jack", 6.5 + 13.0 * i, c, None) for c in (109, 123, 137) for i in range(2)),
]  # fmt: skip
SIZE = {
    "btn": (8, 8),
    "usb2": (6.2, 13.7),
    "usb3": (6.2, 13.7),
    "hdmi": (6, 15.6),
    "dp": (6.2, 17.6),
    "opt": (9.6, 9.6),
    "rj": (14.6, 13.4),
}
JACK = ("pink", "orange", "lgreen", "black", "blue", "grey")


def face_xy(h, c):
    """Port table -> the shield picture's own frame: x right as seen from behind, z up, middle at 0."""
    return BOARD + h - IO[0], 79.4 - c


def shield_ports():
    return [(*face_xy(h, c), *SIZE[k]) for k, h, c, _t in RING if k in SIZE]


def shield_jacks():
    return [face_xy(h, c) for k, h, c, _t in RING if k == "jack"]


def R(rx, dz):
    return W - rx, TOP - dz


def ring_at(kind, n):
    """Desk-free position of the n-th port of a kind."""
    k, h, c, _t = [q for q in RING if q[0] == kind][n]
    return R(BOARD + h, IO[1] - 79.4 + c)


def outline(*pts):
    return [R(*p) for p in pts][::-1]


def box_cut(rx0, dz0, rx1, dz1, r, y0, y1, seg=2):
    x0, z0 = R(rx0, dz0)
    x1, z1 = R(rx1, dz1)
    return geo.prism(
        "c", geo.rrect(abs(x1 - x0), abs(z1 - z0), r, seg, (x0 + x1) / 2, (z0 + z1) / 2), "y", y0, y1, None
    )


GS, GC = 8.33, 7.28  # triangle side and column of the rear grille
SPANS = [(5, 12)] * 2 + [(0, 17)] * 12 + [(5, 12)] * 2


def corner(cx, cz, a0, r=6, n=4):
    return [
        (cx + r * math.cos(math.radians(a0 + 90 * i / n)), cz - r * math.sin(math.radians(a0 + 90 * i / n)))
        for i in range(n + 1)
    ]


def pocket_line():
    """Recess outline: the I/O leg above, the wider slot part below; the inner corner is a soft curve."""
    pts = [*corner(77, 30, 0, 6)[::-1], (83, 176)]
    pts += [(84.5, 182.5), (89, 186.5)]
    pts += [
        *[(a, b) for a, b in ((139, 186.5), (141, 187.2), (142, 189))],
        (142, 329),
        (141, 331),
        (139, 332),
        (33, 332),
        (31, 330),
        (31, 26),
        (33, 24),
    ]
    return pts


PSU_SLOTS = ((41.8, 355.2), (182.8, 355.4), (180.4, 427.4), (41.8, 427.2))
PSU_SCREWS = ((66.0, 354.2), (184.0, 364.6), (43.6, 427.0), (183.0, 427.6))  # the four the mounted supply uses


def psu_line():
    """Opening of the power supply: stepped corners, a notch over the inlet, one beside the upper right corner, a pierced round tab below."""

    def notch(cx, cy, r, a0, a1, n=6):
        return [
            (
                cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
                cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)),
            )
            for i in range(n + 1)
        ]

    top, low = 356.6, 428.7
    return [(41.7, 360.2), (50.4, 360.2), (51.2, 359.4), (51.2, top), (63.6, top), *notch(66, 354.2, 2.4, 180, 360), (68.4, top), (177.8, top), (177.8, 360.2), (179.0, 361.6),
            (181.2, 361.6), *notch(183.4, 364.2, 2.6, -90, 90, 5), (181.4, 366.8), (181.4, 369), (183.7, 369), (183.7, 420.6), (175.0, 420.6), (171.6, 424.6), (170.2, low), (161.6, low),
            *notch(156.6, 427.2, 5.0, 17, -197, 8), (151.6, low), (50.0, low), (50.0, 424), (48.4, 421.8), (41.7, 421.8)]  # fmt: skip


def wall(m, arts):
    k = m["black"]
    out = []
    w = geo.prism("rear", [(-W + 1.2, 30), (W - 1.2, 30), (W - 1.2, 459.4), (-W + 1.2, 459.4)], "y", B - 1.2, B, k)
    gx, gz = R(91, 23.2)
    top, bot = case.zigzag(-91, -GC, gz, GS, SPANS)
    grille = [(x + W, z) for x, z in [*top, *reversed(bot)]]
    y0, y1 = B - 3, B + 1
    cuts = [geo.prism("c", outline(*pocket_line()), "y", y0, y1, None), geo.prism("c", grille, "y", y0, y1, None)]
    for rx in (94.5, 200.5):
        cuts += [box_cut(rx - 2.4, 24.5, rx + 2.4, 57, 2.3, y0, y1), box_cut(rx - 2.4, 130, rx + 2.4, 161, 2.3, y0, y1)]
    cuts += [
        box_cut(178.9, 174.5, 183.1, 192, 2, y0, y1),
        box_cut(167, 232, 181, 326, 0.6, y0, y1),
        box_cut(188, 232, 202, 326, 0.6, y0, y1),
    ]
    cuts += [box_cut(rx - 3.9, dz - 2.2, rx + 3.9, dz + 2.2, 2.15, y0, y1, 4) for rx, dz in PSU_SLOTS]
    cuts.append(box_cut(154.1, 425.1, 159.1, 430.1, 2.45, y0, y1, 4))
    cuts.append(geo.prism("c", outline(*psu_line()), "y", y0, y1, None))
    geo.cut(w, cuts)
    out.append(w)
    for y in (B - 1.1, B - 0.02):
        out += [geo.move(o, (W, 0, 0)) for o in case.columns(m, 91, GC, gz, GS, SPANS, y, 1, -1, "lat2")]
    for rx in (14.5, 213.3):  # folds beside the doors, drawn as dark lines
        out.append(
            sw(
                geo.face(
                    "fold",
                    geo.xz(outline((rx - 0.45, 14), (rx + 0.45, 14), (rx + 0.45, 436), (rx - 0.45, 436)), B + 0.04),
                    (0, 1, 0),
                    m["print"],
                ),
                m,
                arts,
                "void",
            )
        )
    # raised rims: fan slots, supply opening
    for rx in (94.5, 200.5):
        for a, b in ((24.5, 57), (130, 161)):
            x, z = R(rx, (a + b) / 2)
            q = [
                geo.xz(geo.rrect(ww, b - a + e, ww / 2 - 0.05, 3, x, z), y)
                for ww, e, y in ((8.2, 3.4, B - 0.1), (6.8, 2.0, B + 0.7), (5.0, 0.2, B + 0.5), (4.8, 0, B - 1))
            ]
            out.append(geo.loft("slot", q, k, False, False))
        for dz in (29, 134):
            out += screw(m, arts, rx, dz, 3.4)
    x, z = R(114, 391.5)
    q = [
        geo.xz(geo.rrect(ww, h, r, 3, x, z), y)
        for ww, h, r, y in ((163, 92, 5, B - 0.1), (160, 89, 4, B + 1.2), (156, 85, 3, B + 1.2), (153, 82, 2, B - 0.1))
    ]
    out.append(geo.loft("emboss", q, k, False, False))
    for rx, dz in (
        (20.5, 185.5),
        (20.5, 321),
        (20, 50),
        (77.5, 18),
        (126, 183),
        (151, 196),
        (151, 316),
        (64, 338),
        (127.5, 338),
        (201, 354),
        (201, 416),
    ):
        out += rivet(m, arts, rx, dz)
    for rx in (39.5, 188):
        out += screw(m, arts, rx, 5, 3.0)
    out += screw(m, arts, 181, 196, 3.8)
    for rx, dz in ((10.8, 36), (219, 36), (11, 407.5), (219, 407)):
        out += thumb(m, arts, rx, dz)
    out.append(
        geo.decal("label", 84, 9.2, (*_p(124, 173, B + 0.06),), (-1, 0, 0), (0, 0, 1), m["dec2"], arts["label"][0])
    )
    out += case.fan(m, arts, *R(*FAN), B - 28.5, B - 3.5, 1, "fanlbl")
    for rx0, dz0, rx1, dz1, y in (
        (86, 8, 213, 186, B - 29.2),
        (174, 170, 188, 200, B - 27),
        (31, 186, 141, 331, B - POCKET - 3),
        (165, 228, 204, 332, B - 3.4),
    ):
        out.append(
            geo.face("veil", geo.xz(outline((rx0, dz0), (rx1, dz0), (rx1, dz1), (rx0, dz1)), y), (0, 1, 0), m["veil"])
        )
    out += recess(m, arts)
    out += upright(m, arts)
    return out


def _p(rx, dz, y):
    x, z = R(rx, dz)
    return x, y, z


def screw(m, arts, rx, dz, r, y=B):
    """Black pan head with a cross."""
    x, z = R(rx, dz)
    q = [
        geo.xz([(x + d * math.cos(t), z + d * math.sin(t)) for t in up.ring(10)], y + e)
        for d, e in ((r, -0.4), (r, 0.9), (r * 0.8, 1.7), (r * 0.5, 2.0))
    ]
    out = [geo.loft("scr", q, m["black"], False, True)]
    for a in (0, 90):
        b = geo.box("x", (r * 1.0, 0.1, 0.8), (0, 0, -0.4), m["print"], 0)
        out.append(sw(geo.move(b, (x, y + 2.02, z), (0, a + 20, 0)), m, arts, "deep"))
    return out


def rivet(m, arts, rx, dz):
    x, z = R(rx, dz)
    q = [
        geo.xz([(x + d * math.cos(t), z + d * math.sin(t)) for t in up.ring(10)], B + e)
        for d, e in ((3.2, -0.2), (3.0, 0.6), (2.2, 0.9), (1.2, 0.9), (1.1, 0.2))
    ]
    return [geo.loft("riv", q, m["black"], False, True)]


def thumb(m, arts, rx, dz):
    """Captive knurled screw with its lime ring."""
    x, z = R(rx, dz)
    pts = [
        (x + (4.6 if i % 2 else 4.2) * math.cos(t), z + (4.6 if i % 2 else 4.2) * math.sin(t))
        for i, t in enumerate(up.ring(32))
    ]
    out = [
        geo.loft(
            "thumb",
            [
                geo.xz(pts, B + 2.6),
                geo.xz(pts, B + 11.4),
                geo.xz([(x + (a - x) * 0.86, z + (b - z) * 0.86) for a, b in pts], B + 12.2),
            ],
            m["black"],
        )
    ]
    out.append(sw(geo.cylinder("lring", 4.75, B + 0.2, B + 2.7, "y", m["print"], (x, z), 20), m, arts, "lime"))
    return out + screw(m, arts, rx, dz, 3.0, B + 11.6)


def recess(m, arts):
    k = m["black"]
    pts = outline(*pocket_line())
    out = [geo.loft("pocket", [geo.xz(pts, B - 0.05), geo.xz(pts, B - POCKET)], k, False, False)]
    fl = geo.prism("pfloor", up.grow(pts, 0.5), "y", B - POCKET - 1.2, B - POCKET, k)
    y0, y1 = B - POCKET - 3, B - POCKET + 2
    cuts = [box_cut(31.6, IO[1] - 78, 75.0, IO[1] + 78, 1, y0, y1)]
    cuts += [box_cut(32, 190 + 20.25 * i, 130, 204 + 20.25 * i, 0.4, y0, y1, 1) for i in range(7)]
    geo.cut(fl, cuts)
    out.append(fl)
    ob = out[0]  # towards the glass the wall is only what the feet of the covers leave of it
    bm = geo.bmesh.new()
    bm.from_mesh(ob.data)
    side = [f for f in bm.faces if abs(f.calc_center_median().x - R(142, 0)[0]) < 0.1]
    geo.bmesh.ops.delete(bm, geom=side, context="FACES")
    bm.to_mesh(ob.data)
    bm.free()
    for i in range(7):
        if i in (1, 2):  # the card's: a bare tab of the case with its screw hole
            x, z = R(141.4, slot_dz(i))
            out.append(geo.box("tab", (1.0, 10.6, 7), (x, FOOT + 0.1, z - 3.5), k, 0))
            out.append(hole(m, arts, x - 0.55, FOOT, z, 1.3))
            continue
        dz = 197 + 20.25 * i
        out.append(
            geo.decal(
                "cover", 99, 18.4, _p(81, dz, B - POCKET - 1.3), (-1, 0, 0), (0, 0, 1), m["dec2"], arts["cover"][0]
            )
        )
        out += foot(m, arts, i) + slot_screw(m, arts, i)
    return out


FOOT = B - 6.6  # middle of the feet, which lie in the recess's wall towards the glass
FX = R(142, 0)[0]


def slot_dz(i):
    """Height of a slot's screw: near the upper end of the foot."""
    return 190.4 + 20.25 * i


def hole(m, arts, x, y, z, r):
    pts = [(x, y + r * math.cos(t), z + r * math.sin(t)) for t in up.ring(8)]
    return sw(geo.face("x", pts, (-1, 0, 0), m["print"]), m, arts, "void")


def foot(m, arts, i):
    """A slot cover's end, folded to the rear: it lies flat against the case and looks towards the glass."""
    z = TOP - slot_dz(i)
    out = [geo.box("foot", (1.2, 11.6, 20.2), (FX - 0.6, FOOT - 0.4, z - 16.9), m["black"], 0.25, 1)]
    q = [(FX - 1.25, FOOT + a, z - b) for a, b in ((5.1, 5.2), (1.6, 5.2), (1.6, 7.5), (5.1, 7.5))]
    out.append(sw(geo.face("x", q, (-1, 0, 0), m["print"]), m, arts, "void"))
    return [*out, hole(m, arts, FX - 1.25, FOOT + 0.8, z - 11.6, 1.2)]


def slot_screw(m, arts, i):
    """Pan head with its flange and a cross, turned towards the glass; the tip shows in the recess."""
    z, x = TOP - slot_dz(i), FX - 1.2
    q = [
        geo.yz([(FOOT + r * math.cos(t), z + r * math.sin(t)) for t in up.ring(12)], x - e)
        for r, e in ((4.7, 0), (4.7, 0.9), (3.7, 1.2), (3.3, 2.7))
    ]
    out = [geo.loft("scr", q, m["black"], False, True)]
    out.append(geo.cylinder("scr", 1.5, x + 0.8, x + 4.6, "x", m["black"], (FOOT, z), 6))
    for a in (0.35, 0.35 + math.pi / 2):
        c, s = math.cos(a), math.sin(a)
        p = [
            (x - 2.76, FOOT + u * c - v * s, z + u * s + v * c)
            for u, v in ((-2.6, -0.5), (2.6, -0.5), (2.6, 0.5), (-2.6, 0.5))
        ]
        out.append(sw(geo.face("x", p, (-1, 0, 0), m["print"]), m, arts, "void"))
    return out


def upright(m, arts):
    """The two slots that stand on end, their bracket and its knurled screws."""
    k = m["black"]
    out = []
    for rx in (174, 195):
        out.append(
            geo.decal("vcover", 14, 96, _p(rx, 279, B - 1.6), (-1, 0, 0), (0, 0, 1), m["dec2"], arts["vcover"][0])
        )
        x, z = R(rx, 339.5)
        out.append(geo.box("vfoot", (13.4, 1.6, 9), (x, B + 0.8, z), k, 0.3, 1))
        x, z = R(rx - 1.5 if rx < 180 else rx - 5, 224)
        h = []
        for i, t in enumerate(up.ring(28)):
            r = 5.6 if i % 2 else 5.1
            h.append((x + r * math.cos(t), B + 7.4 + r * math.sin(t)))
        rings = [
            geo.xy([(x + (a - x) * f, B + 7.4 + (b - B - 7.4) * f) for a, b in h], z + e)
            for f, e in ((0.8, 0), (1, 0.7), (1, 9.2), (0.8, 10))
        ]
        out.append(geo.loft("knurl", rings, k))
        out.append(sw(geo.box("x", (6.4, 1, 0.1), (x, B + 7.4, z + 10), m["print"], 0), m, arts, "deep"))
    x, z = R(182.5, 224)
    out.append(geo.box("vplate", (45, 1.2, 19), (x, B + 0.6, z), k, 0.3, 1))
    x, z = R(186.5, 227.6)
    out.append(geo.box("shelf", (55, 15, 1.4), (x, B + 7.5, z), k, 0.4, 1))
    for rx in (161.5, 184.5, 209):
        x, z = R(rx, 333)
        out.append(geo.box("rib", (2.4, 0.9, 146 if rx > 200 else 100), (x, B + 0.4, z), k, 0.4, 1))
    return out


# --- what the builder put in ------------------------------------------------------------------------------------


def fitted(m, arts):
    """Shield and ports, graphics card bracket, power supply: all fill_ parts."""
    arts = {**arts, "usbw": arts["usb3"], "usbk": arts["usb2"]}
    y = B - POCKET - 0.9
    x, z = R(*IO)
    out = [
        geo.decal("shield", 44.4, 158.4, (x, y, z), (-1, 0, 0), (0, 0, 1), m["dec2"], arts["shield"][0]),
        sw(geo.box("shieldb", (43, 1, 155), (x, y - 5, z - 77.5), m["print"], 0), m, arts, "void"),
    ]
    n = 0
    for kind, h, c, _t in RING:
        x, z = R(BOARD + h, IO[1] - 79.4 + c)
        if kind in ("usb2", "usb3"):
            out += up.usb(m, arts, x, z, y, kind == "usb3")
        elif kind == "rj":
            face = up.chamfer(x, z, 13.4, 12.0, 0.3, 0.3)
            out += [up.shell(m, face, 0.6, y - 0.5, y + 1.6, 3.6), up.plate(m, arts, "rj", face, y - 1.9)]
        elif kind in ("hdmi", "dp"):  # standing on end, as on every tower
            w, t = (13.9, 4.4) if kind == "hdmi" else (15.9, 4.7)
            face = [(a, b) for b, a in up.chamfer(0, 0, w, t, 0.3, 1.4)]
            if kind == "dp":
                face = [(-t / 2, -w / 2), (t / 2, -w / 2), (t / 2, w / 2), (t / 2 - 2, w / 2), (-t / 2, w / 2)]
            face = [(x + a, z + b) for a, b in (face if kind == "dp" else face[::-1])]
            out.append(up.shell(m, face, 0.5, y - 0.4, y + 0.9, 3.4))
            q = arts[kind][0]
            out.append(geo.decal(kind, w - 0.4, t - 0.4, (x, y - 1.6, z), (0, 0, 1), (1, 0, 0), m["print"], q))
        elif kind == "opt":
            out.append(geo.decal("opt", 8.4, 8.4, (x, y + 0.7, z), (0, 0, 1), (1, 0, 0), m["print"], arts["opt"][0]))
            out.append(
                geo.loft(
                    "optr",
                    [
                        geo.xz(geo.rrect(d, d, 0.6, 1, x, z), y + e)
                        for d, e in ((9.6, -0.2), (9.6, 1.0), (8.3, 1.0), (8.3, 0.4))
                    ],
                    m["black"],
                    False,
                    False,
                )
            )
        elif kind == "btn":
            out.append(
                sw(
                    geo.cylinder("btn", 2.9, y - 1, y + 1.8, "y", m["print"], (x, z), 16, 0.3),
                    m,
                    arts,
                    "red" if h > 10 else "black",
                )
            )
        else:
            q = [
                geo.xz([(x + d * math.cos(t), z + d * math.sin(t)) for t in up.ring(16)], y + e)
                for d, e in ((4.3, -0.3), (4.3, 1.6), (3.9, 2.0), (2.3, 2.0), (1.8, 1.4), (1.8, -3))
            ]
            out.append(sw(geo.loft("jack", q, m["print"], False, False), m, arts, JACK[n]))
            out.append(sw(geo.face("jackw", q[-1], (0, 1, 0), m["print"]), m, arts, "deep"))
            n += 1
    out += [
        *card_bracket(m, arts),
        sw(card_foot(m["print"]), m, arts, "grey"),
        *slot_screw(m, arts, 2),
        *supply(m, arts),
    ]
    for ob in out:
        ob.name = "fill_" + ob.name
    return out


CARD = {"dp": (14, 58, 80), "hdmi": (36,), "dvi": (75,)}  # mm from the bracket's board end


def card_ports():
    return [(x, 9.5, *((14.9, 5.4) if k == "hdmi" else (16.9, 5.7))) for k in ("dp", "hdmi") for x in CARD[k]]


def card_at(kind, i):
    x, z = R(31.5 + CARD[kind][i], 208.4 + (9.5 if kind != "dvi" else 28.5))
    return x, z


def card_bracket(m, arts):
    y = B - POCKET + 0.25
    out = [geo.decal("bracket", 99, 38, _p(81, 227.4, y), (-1, 0, 0), (0, 0, 1), m["dec2"], arts["bracket"][0])]
    b = geo.box("bback", (96, 1.0, 35), (*_p(81, 227.4, y - 5)[:2], TOP - 227.4 - 17.5), m["black"], 0)
    out.append(b)
    for kind, xs in CARD.items():
        for i in range(len(xs)):
            x, z = card_at(kind, i)
            if kind == "dvi":
                out += up.dvi(m, arts, x, z, y)
                continue
            w, t = (13.9, 4.4) if kind == "hdmi" else (15.9, 4.7)
            face = (
                up.chamfer(x, z, w, t, 0.3, 1.4)
                if kind == "hdmi"
                else [
                    (x - w / 2, z - t / 2),
                    (x + w / 2, z - t / 2),
                    (x + w / 2, z + t / 2 - 0.1),
                    (x - w / 2 + 2, z + t / 2),
                    (x - w / 2, z + t / 2 - 2),
                ]
            )
            out.append(up.shell(m, face, 0.5, y - 0.4, y + 0.7, 3.4))
            out.append(up.plate(m, arts, kind, face, y - 2.4))
    return out


def card_foot(mat):
    """End of the card's double bracket, notched round the empty screw hole of the upper slot."""
    y0, y1, z0, z1 = FOOT - 5.4, FOOT + 5.4, TOP - 247.7, TOP - 210
    pts = [
        (y0, z0),
        (y1, z0),
        (y1, z1),
        (FOOT + 2.6, z1),
        (FOOT + 2.6, z1 - 4),
        (FOOT - 2.6, z1 - 4),
        (FOOT - 2.6, z1),
        (y0, z1),
    ]
    return geo.prism("foot", pts, "x", FX - 1.2, FX, mat)


# Corsair's straight picture of the RM850's end has the fan on top; here it looks down, so everything is turned by half a turn
PSU_INLET, PSU_SWITCH = (57.0, 388.2), (79.3, 392.3)


def supply(m, arts):
    y = B - 1.6
    x, z = R(113.0, 391.4)
    out = [geo.decal("psu", 149.6, 77, (x, y, z), (-1, 0, 0), (0, 0, 1), m["dec2"], arts["psu"][0])]
    out.append(sw(geo.box("psub", (150, 160, 86), (x, B - 96, 31), m["print"], 0), m, arts, "deep"))
    ix, iz = R(*PSU_INLET)
    sx, sz = R(*PSU_SWITCH)
    ear = [(11.1, 14.6), (4.4, 22.6), (1.8, 24.4), (-1.8, 24.4), (-4.4, 22.6), (-11.1, 14.6)]
    for s in (1, -1):  # the two ears of the standing inlet and their screws
        pts = [(ix + s * a, iz + s * b) for a, b in ear]
        out.append(geo.prism("ear", pts, "y", y - 0.4, y + 1.4, m["black"]))
        out += screw(m, arts, PSU_INLET[0], PSU_INLET[1] - s * 20.1, 2.3, y + 1.4)
    out += [geo.move(o, rot=(0, -90, 0), about=(ix, 0, iz)) for o in up.inlet(m, ix, iz, y - 0.4)]
    # the switch stands on its end beside it, I on top, resting on it
    out += [geo.move(o, rot=(0, -90, 0), about=(sx, 0, sz)) for o in up.mains_switch(m, arts, sx, sz, y - 0.4)]
    for rx, dz in PSU_SCREWS:
        out += screw(m, arts, rx, dz, 3.4)
    return out
