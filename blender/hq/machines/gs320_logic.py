"""The two system cabinets of the AlphaServer GS320 behind their doors: four system boxes with two quad building blocks each, one from
the front and one from the rear, two blowers below them, and the hierarchical switch between the cabinets at the rear.

Places SCALED from the maker's front view (site preparation guide, figure 1-7) and rear view (QuickSpecs); see gs320.sources.md.
In cabinet 1 the boxes stand upright, in cabinet 2 upside down, so that the global ports come together at the switch."""

import math

import geo

from machines.gs320_shape import D
from machines.onyx_shape import screws, slab

BOXES = {
    "green": (-11.0, D(366.5), 1),
    "blue": (-11.0, D(951.0), 1),
    "brown": (-581.0, D(366.5), -1),
    "orange": (-581.0, D(951.0), -1),
}  # middle, 1 = upright
W, H = 271.0, 247.0  # half the size of a box's cover plate
YF, YR = -262.0, 232.0  # cover plates in front and at the rear
WIN = (107.0, 269.0, 0.5, 247.0)  # window of the riser cards in the plate: across, up
SWITCH = -296.0


def put(objs, cx, cz, face, up):
    """From the box's own frame, seen by whoever stands before that side, to the cabinet."""
    for o in objs:
        if up < 0:
            geo.move(o, (0, 0, 0), (0, 180, 0))
        if face == "rear":
            geo.move(o, (0, 0, 0), (0, 0, 180))
            geo.move(o, (cx, YR, cz))
        else:
            geo.move(o, (cx, YF, cz))
    return objs


def plate(m, arts, window):
    """Cover plate with the corner cut out for the riser cards. window: the sign of its place across and up."""
    sx, sz = window
    a, b, c, d = WIN
    pts = [(-W, -H), (W, -H), (W, c), (a, c), (a, H), (-W, H)]
    pts = [(sx * x, sz * z) for x, z in pts]
    if sx * sz < 0:
        pts = pts[::-1]
    p = [geo.prism("cover", pts, "y", -1.2, 0.0, m["zinc"])]
    # the upturned edge all round catches the light in Compaq's film
    p += [slab("cover_edge", -W, W, 0, 14, z, z + 1.2, m["zinc"]) for z in (min(-sz * H, -sz * (H - 1.2)),)]
    tabs = [(-190, H - 14, 1), (190, H - 14, 1), (-190, -H + 14, -1), (190, -H + 14, -1), (190, -20, 0)]
    for x, z, _ in tabs:
        x, z = sx * x, sz * z
        if abs(x) < 200 and not (x * sx > a - 14 and z * sz > c):
            p += [
                slab("tab", x - 11, x + 11, -3.4, -1.2, z - 22, z + 22, m["zinc"]),
                *screws(m, [(x, z)], -3.4, 4.0, 1.8, n=6, arts=arts),
            ]
    return p


def risers(m, arts, window, rear):
    """What the window shows: two riser cards with two sockets each, and the signal or power connectors beside them."""
    sx, sz = window
    a, b, c, d = WIN
    zc = (c + d) / 2
    p = [
        slab(
            "riser_wall",
            sx * (a + 1),
            sx * b,
            6,
            8,
            sz * c if sz > 0 else sz * d,
            sz * d if sz > 0 else sz * c,
            m["zinc"],
        )
    ]
    for x in (a + 23, a + 64):
        x *= sx
        z = sz * zc
        p += [slab("riser_card", x - 18, x + 18, 0, 6, z - 110, z + 110, m["zincr"])]
        for dz in (-52, 52):
            p += [
                slab("riser_socket", x - 7, x + 7, -3, 0, z + dz - 35, z + dz + 35, m["tape"]),
                slab("riser_mouth", x - 3.4, x + 3.4, -3.3, -3, z + dz - 29, z + dz + 29, m["black"]),
            ]
        p += [
            slab("riser_bar", x - 16, x + 16, -7, 0, z - 4, z + 4, m["magenta"], 2, 1),
            *screws(m, [(x, z)], -7, 3.4, 1.6, n=6),
        ]
        p.append(
            geo.decal("d_knob", 17, 17, (x, 5.8, sz * (d - 8)), (1, 0, 0), (0, 0, 1), m["decal"], arts["cross"][0])
        )
    x = sx * (a + 121)
    if not rear:
        p += [
            slab("signal", x - 9, x + 9, 2, 6, sz * zc - 43, sz * zc + 43, m["tape"]),
            slab("signal_slot", x - 4, x + 4, 1.4, 2, sz * zc - 36, sz * zc + 36, m["black"]),
        ]
        p.append(slab("caution", x - 9, x + 9, 5.6, 6, sz * zc + 58, sz * zc + 100, m["yellow"]))
    else:
        for i in range(4):
            z = sz * zc - 45 + 21 * i
            p.append(slab("power_plug", x - 9, x + 9, -16, 6, z, z + 18, m["ivory"], 1.2, 1))
        p.append(slab("power_plug", x - 14, x + 14, -10, 6, sz * zc + 52, sz * zc + 74, m["black"], 1.5, 1))
    return p


def box(m, arts, colour):
    """Fixed steel of one system box: side walls, the rails that carry it, risers on both sides."""
    cx, cz, up = BOXES[colour]
    s = m["zinc"]
    p = [slab("box_side", cx + e * W - 1, cx + e * W + 1, YF + 1, YR - 1, cz - H - 26, cz + H + 26, s) for e in (-1, 1)]
    for z in (cz + H + 9, cz - H - 39):
        for y in (YF - 1, YR - 1):
            p.append(slab("box_rail", cx - W, cx + W, y, y + 2, z, z + 30, s))
        p += screws(m, [(cx + e * 200, z + 15) for e in (-1, 0, 1)], YF - 1, 4.2, 1.6, n=6)
        p.append(
            slab("box_deck", cx - W, cx + W, YF + 2, YR - 2, z + (2 if z > cz else 26), z + (4 if z > cz else 28), s)
        )
    p += put(risers(m, arts, (1, 1), False), cx, cz, "front", up) + put(
        risers(m, arts, (-1, -1), True), cx, cz, "rear", up
    )
    side = up  # colour strip on the frame beside the risers
    z = cz + side * 124
    return [*p, slab("strip", cx + side * (W + 2), cx + side * (W + 11), YF - 3, YF - 2, z - 129, z + 129, m[colour])]


def covers(m, arts, colour, face):
    cx, cz, up = BOXES[colour]
    w = (1, 1) if face == "front" else (-1, -1)
    return put(plate(m, arts, w), cx, cz, face, up)


def blower(m, arts, x):
    """Blower drawer below a pair of boxes, seen from both sides."""
    z0, z1, w = D(1530), D(1262), 273.0
    pts = [
        (x - w, z0),
        (x + w, z0),
        (x + w, D(1304)),
        (x + w - 14, D(1304)),
        (x + w - 14, z1),
        (x - w + 14, z1),
        (x - w + 14, D(1304)),
        (x - w, D(1304)),
    ]
    p = [
        geo.prism("blower_front", pts, "y", YF - 6, YF - 4, m["zinc"]),
        slab("blower_mesh", x - w + 30, x + w - 30, YF - 7, YF - 6, D(1508), D(1318), m["meshd"]),
    ]
    p += screws(m, [(x + e * 200, D(1280)) for e in (-1, 0, 1)], YF - 6, 4.5, 2, n=6)
    p += [
        slab("blower_body", x - w + 4, x + w - 4, YF - 4, YR - 30, z0, z1 - 4, m["shade"]),
        slab("blower_rear", x - w + 34, x + w - 34, YR - 30, YR - 28, D(1510), D(1330), m["meshd"]),
    ]
    for e in (-1, 1):  # sloping brackets at the rear
        q = [(e * w, z0 - 40), (e * (w - 84), z0 - 40), (e * (w - 10), D(1262)), (e * w, D(1262))]
        r = [(e * (w - 12), z0 - 20), (e * (w - 62), z0 - 20), (e * (w - 16), D(1330)), (e * (w - 12), D(1330))]
        loop = lambda pts, y: geo.xz([(x + a, b) for a, b in pts], y)  # noqa: E731
        p.append(
            geo.loft(
                "bracket", [loop(q, YR), loop(q, YR + 2), loop(r, YR + 2), loop(r, YR)], m["zinc"], False, False, True
            )
        )
    p += [slab("blower_leg", x + e * 256 - 14, x + e * 256 + 14, YF - 8, YF + 60, 132, z0, m["zinc"]) for e in (-1, 1)]
    return [*p, slab("blower_rail", x - w, x + w, YR - 20, YR + 2, 146, 172, m["zinc"])]


def switch(m, arts):
    """Hierarchical switch: tall steel case between the two cabinets, its side covers and the air duct at its foot."""
    z0, z1, w, y0, y1 = 410.0, 1612.0, 48.0, YR + 6, YR + 192
    x, s = SWITCH, m["zinc"]
    p = [slab("switch", x - w, x + w, y0, y1, z0, z1, s, 1.5, 1)]
    for e in (-1, 1):
        for a, b in ((z0 + 70, 980), (1040, z1 - 60)):
            p.append(slab("switch_cover", x + e * w, x + e * (w + 1.6), y0 + 52, y1 - 8, a, b, m["zincr"]))
            for z in (a + 12, b - 12):
                p += [
                    geo.cylinder(
                        "switch_nut", 5, *sorted((x + e * (w + 1.6), x + e * (w + 9))), "x", m["steel"], (y, z), 10
                    )
                    for y in (y0 + 64, y1 - 20)
                ]
    p += [
        slab("switch_band", x - w - 2.4, x + w + 2.4, y0 + 50, y1 + 2, 985, 1035, s),
        slab("switch_tab", x + w - 14, x + w + 12, y1 + 2, y1 + 4, 960, 1060, s),
    ]
    p += screws(m, [(x + w + 2, 1010)], y1 + 4, 6, 7, True, 12) + screws(
        m, [(x + e * 40, z) for e in (-1, 1) for z in (440, 600, 780, 1150, 1330, 1500, 1590)], y1, 2.8, 1.2, True, 8
    )
    # duct: a flat half ring from blower to blower
    ring = [(x + 226 * math.cos(math.pi * i / 16), YR + 4 + 168 * math.sin(math.pi * i / 16)) for i in range(17)]
    return [*p, geo.prism("duct", ring, "z", 434, 512, m["black"], 0)]


def cables(m):
    """Power and signal leads that leave the boxes at the rear, and the grey hoses from the risers down the outer sides."""
    p = []
    for cx, cz, up in BOXES.values():
        s = 1 if up > 0 else -1  # towards the outer side of the row
        x, z = cx + s * 228, cz - up * 124
        edge = 316 if s > 0 else -912
        low = 700 if cz > 1000 else 300
        for i in range(4):
            zi = z - 36 + 21 * i
            p.append(
                geo.tube(
                    "lead",
                    [
                        (x, YR + 15, zi),
                        (x + s * 14, YR + 46, zi + 4),
                        (edge + s * 6 * (i % 2), YR + 70 + 9 * i, z - 60 - 14 * i),
                        (edge + s * 5 * (i % 2), YR + 46 + 9 * i, low),
                        (edge - s * 6, YR + 30 + 9 * i, 150),
                    ],
                    4.5,
                    m["cord"],
                    5,
                    2,
                )
            )
        for i, dx in enumerate((130, 171)):
            for dz in (-52, 52):
                q = cx + s * dx
                a, b = z + dz, edge - s * (10 + 12 * i)
                p += [slab("hose_plug", q - 9, q + 9, YR + 3, YR + 36, a - 32, a + 32, m["cord"])]
                p.append(
                    geo.tube(
                        "hose",
                        [
                            (q, YR + 34, a),
                            (q + s * 12, YR + 82 + 16 * i, a - 10),
                            (b, YR + 104 + 14 * i, a - 70),
                            (b, YR + 60 + 16 * i, low + dz),
                            (b - s * 8, YR + 40, 150),
                        ],
                        6.5,
                        m["hose"],
                        6,
                        2,
                    )
                )
    return p


def parts(m, arts):
    p = {f"box_{c}": box(m, arts, c) for c in BOXES}
    p |= {f"cover_{f}_{c}": covers(m, arts, c, f) for c in BOXES for f in ("front", "rear")}
    return p | {
        "blower_one": blower(m, arts, -11.0),
        "blower_two": blower(m, arts, -581.0),
        "switch": switch(m, arts),
        "logic_cables": cables(m),
    }
