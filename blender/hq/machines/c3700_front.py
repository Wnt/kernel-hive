"""Front of the hp workstation c3700: the bowed plastic panel with its blinds, foot, name plate, drive frame and key lock, and behind
it the unit with the power button and the display. The panel is one part and swings off to the left; the display unit and the
DVD drive stay on the chassis, as in the photo with the panel off. Places: c3700_layout.
"""

import math

import geo

from machines import c3700_layout as lay
from machines import dl380g9_kit as kit
from machines.c3700_kit import bend, blind, bowed, film, steps, strip
from machines.c3700_layout import FACE, HALF, bow, seam
from machines.dim8100_live import tag

RIGHT, UP, BACK = (1, 0, 0), (0, 0, 1), (0, 1, 0)
SOFT = 9.0  # height of that curve


def hole(at, r=0.0, seg=2):
    return kit.rect(*at, r, seg)


def slope(x, z):
    """Depth of the control panel: it leans back, and below the display it runs out into the face in a soft curve."""
    t = z - lay.CONTROL[2]
    return bow(x) + lay.LEAN * (t * t / (2 * SOFT) if t < SOFT else t - SOFT / 2)


def shell(m, arts):
    """The large moulding with the openings, its flat sides and its top."""
    k = m["bezel"]
    x = HALF - 2.0
    outer = kit.rect(-x, x, lay.FOOT_TOP + 0.6, lay.TOP - 1.6)
    holes = [hole(lay.NAME, 2.0, 3), *(hole(q) for q in lay.LOUVERS), hole(lay.CONTROL), hole(lay.DRIVES)]
    out = [bowed("bezel", outer, holes, k, 2.5, rim=False)]
    out += [blind("lip", q, k) for q in lay.LOUVERS]
    n = 24
    xs = [-x + 2 * x * i / n for i in range(n + 1)]
    ends = [-HALF, -HALF + 0.35, -HALF + 1.0]
    z = lay.TOP

    def crown(q):
        y, e = bow(q), max(0.0, abs(q) - x) / 2.0
        y += 2.0 * (1 - math.sqrt(max(0.0, 1 - e * e)))
        s = 1 - math.sqrt(max(0.0, 1 - e * e))
        return [
            (y, z - 1.6),
            (y + 0.45, z - 0.5 - s),
            (y + 1.7, z - 1.2 * s),
            (seam(q), z - 1.2 * s),
            (seam(q), z - 2.5),
            (y + 3.4, z - 2.5),
        ]

    every = sorted({*xs, *ends, *(-q for q in ends)})
    out.append(geo.loft("crown", [[geo.Vector((q, a, b)) for a, b in crown(q)] for q in every], k))
    geo.shade(out[-1], math.radians(40))
    for s in (-1, 1):
        out += side(m, s, lay.FOOT_TOP + 0.6, lay.TOP - 1.4)
    return out


def side(m, s, z0, z1):
    """Rounded corner and flat side of the panel, right (s = 1) or left."""
    a, b = HALF - 2.0, HALF
    pts = [
        (a, bow(a)),
        (a + 1.0, bow(a) + 0.32),
        (a + 1.7, bow(a) + 1.05),
        (b, 2.0),
        (b, 21.8),
        (b - 2.5, 21.8),
        (b - 2.5, 2.4),
        (a, bow(a) + 2.5),
    ]
    holes = []
    ob = geo.prism("bezelside", [(s * x, y) for x, y in pts], "z", z0, z1, m["bezel"])
    geo.shade(ob, math.radians(40))
    out = [ob]
    if s > 0:
        for z in lay.LATCHES:
            if not z0 < z < z1:
                continue
            holes.append(geo.cylinder("c", 8.9, b - 4, b + 3, "x", None, (lay.LATCH_Y, z), 24))
            out.append(latch(m, z))
        if holes:
            geo.cut(ob, holes, m["bezel"])
    return out


def latch(m, z):
    """Blue release button with its hollow for the thumb."""
    rings = []
    for r, x in ((8.4, -2.2), (8.4, 0.5), (7.9, 1.0), (6.2, 1.0), (5.4, 0.6), (3.0, 0.1), (0.4, 0.0)):
        rings.append(
            [
                geo.Vector((HALF + x, lay.LATCH_Y + r * math.cos(t), z + r * 1.0 * math.sin(t)))
                for t in (2 * math.pi * i / 20 for i in range(20))
            ]
        )
    ob = geo.loft("latch", rings, m["blue"], False, True)
    geo.shade(ob, math.radians(40))
    return ob


def foot(m):
    """Separate lower moulding: its cut-out shows the blue foot of the case, whose lower edge is an arch."""
    k, x = m["bezel"], HALF - 2.0
    z0, z1, i = 2.7, lay.FOOT_TOP, lay.IN
    outer = [(-x, z0), (-i, z0), (-i, lay.FOOT_CUT), (i, lay.FOOT_CUT), (i, z0), (x, z0), (x, z1), (-x, z1)]
    out = [bowed("foot", outer, [], k, 2.5)]
    for s in (-1, 1):
        out += side(m, s, z0, z1)
    out.append(bowed("fill_seam", kit.rect(-HALF + 3, HALF - 3, z1 - 3, z1 + 4), [], m["dark"], 1.0, 2.6, rim=False))
    return out


def arch(m):
    """Blue front foot under the case, set back behind the cut-out."""
    n, x = 20, HALF - 4.0
    low = [(-x + 2 * x * i / n, 15.0 * (1 - (abs(-1 + 2 * i / n)) ** 2.0) + 0.2) for i in range(n + 1)]
    ob = kit.sheet("arch", [*low, (x, 24.0), (-x, 24.0)], [], 5.0, 8.0, m["blue"], back=True)
    return [bend(ob, lambda q, z: 6.0 * (1 - (abs(q) / x) ** 2), 12)]


def plate(m, arts):
    """Name plate in its groove with the maker's mark, and the line of text below the drives."""
    a, b, c, d = lay.NAME
    g = 0.55
    out = [bowed("nameplate", kit.rect(a + g, b - g, c + g, d - g, 1.7, 3), [], m["bezel"], 1.8, 0.25)]
    out.append(bowed("groove", kit.rect(a - 2, b + 2, c - 2, d + 2), [], m["dark"], 0.5, 2.0, rim=False))
    z = (c + d) / 2
    out.append(film(m, arts, "tile", -7.8, 7.8, z - 4.7, z + 4.7, lambda x, q: bow(x) + 0.25, 4, 0.25))
    out.append(film(m, arts, "name", -24.0, 23.6, 253.2, 259.2, lambda x, q: bow(x), 6, 0.2))
    return out


def frame(m, arts):
    """Blue frame of the drives with the blank cover, the key lock and its two blinds: parts of the front panel."""
    b, y = m["blue"], FACE
    kx, kz, kr = lay.KEY
    out = [
        kit.sheet("pillar", kit.rect(*lay.PILLAR, 0.4, 1), [], y, y + 9, b),
        kit.sheet("lockface", kit.rect(*lay.LOCK, 0.4, 1), [kit.disc(kx, kz, kr, 28)], y, y + 9, b),
        kit.sheet("strip", kit.rect(*lay.STRIP, 0.4, 1), [], y - 0.4, y + 9, b),
        kit.sheet("blank", kit.rect(*lay.BLANK, 0.8, 2), [], y - 0.5, y + 9, m["cdblank"]),
        kit.sheet("vent", kit.rect(*lay.VENT, 0.4, 1), [kit.rect(*q) for q in lay.VENTS], y, y + 9, b),
    ]
    out += [blind("ventlip", q, b, lambda x: y, 0.42, 6, 2.2) for q in lay.VENTS]
    x0, x1, z0, z1 = lay.VENT
    out.append(kit.block("fill_ventback", x0 + 3, x1 - 3, y + 6, y + 6.6, z0 + 3, z1 - 3, m["dark"]))
    # round lock: rim, hollow, core with its ring slot
    y1 = y - 0.2
    out.append(
        kit.turned(
            "lockrim",
            [(kr, y + 5), (kr, y1), (kr - 0.7, y1 - 0.5), (kr - 1.2, y1), (kr - 1.2, y + 2.6)],
            m["steel"],
            kx,
            kz,
            28,
            False,
            False,
        )
    )
    out.append(
        kit.turned(
            "lockcore",
            [
                (6.1, y + 3.4),
                (6.1, y1 + 0.8),
                (5.8, y1 + 0.4),
                (4.3, y1 + 0.4),
                (4.3, y + 3.2),
                (3.2, y + 3.2),
                (3.2, y1 + 0.5),
                (0.3, y1 + 0.5),
            ],
            m["steel"],
            kx,
            kz,
            28,
        )
    )
    out.append(kit.turned("lockgap", [(kr - 0.9, y + 2.8), (0.5, y + 2.8)], m["dark"], kx, kz, 20))
    for dx, dz in ((0, 4.6), (4.6, 0)):
        out.append(
            kit.block(
                "locknotch", kx + dx - 0.7, kx + dx + 0.7, y1 + 0.3, y1 + 0.42, kz + dz - 0.7, kz + dz + 0.7, m["dark"]
            )
        )
    return out


def control(m, arts):
    """Leaning field with its two openings: a part of the front panel."""
    x0, x1, z0, z1 = lay.CONTROL
    k = m["bezel"]
    top = z1 - 6.4
    b, g = lay.BUTTON, lay.LCD
    holes = [
        kit.rect(b[0] - 0.9, b[1] + 0.9, b[2] - 0.9, b[3] + 1.6),
        kit.rect(g[0] - 0.7, g[1] + 0.7, g[2] - 0.7, g[3] + 0.7),
    ]
    ob = kit.sheet("control", kit.rect(x0, x1, z0, top), holes, 0, 6.0, k, rim=False)
    steps(ob, [z0 + SOFT * i / 4 for i in range(1, 5)])
    out = [bend(ob, slope)]
    n = 10
    rows = [
        [
            geo.Vector((x0 + (x1 - x0) * i / n, slope(x0 + (x1 - x0) * i / n, top) + d, top + h))
            for d, h in ((0, 0), (0.9, 1.1), (3.0, 1.7), (9.0, 1.9))
        ]
        for i in range(n + 1)
    ]
    out.append(strip("controltop", rows, k, (0, -0.3, 1)))
    return out


def lean(obs, y):
    """Lay parts drawn on an upright plane at y = 0 into the plane of the display."""
    z = lay.CONTROL[2]
    for ob in obs:
        geo.move(ob, (0, y, 0), (-math.degrees(math.atan(lay.LEAN)), 0, 0), (0, 0, z))
    return obs


def unit(m, arts):
    """Power button and display with their holder: they stay on the chassis."""
    b, g, s = lay.BUTTON, lay.LCD, lay.GLASS
    w = m["white"]
    cap = kit.rect(*b, 0.7, 2)
    button = geo.loft(
        "button",
        [
            geo.xz(cap, 5.0),
            geo.xz(cap, 0.7),
            geo.xz(kit.rect(b[0] + 0.5, b[1] - 0.5, b[2] + 0.5, b[3] - 0.5, 0.6, 2), 0.1),
        ],
        w,
        False,
        True,
    )
    print_ = kit.pic(m, arts, "power", (b[0] + b[1]) / 2 - 2.4, (b[0] + b[1]) / 2 + 2.4, 379.6, 384.4, 0.0, mat="decal")
    out = tag("button_power", button, print_)
    out.append(
        kit.sheet(
            "lcdframe",
            kit.rect(*g, 0.8, 2),
            [kit.rect(s[0] - 0.6, s[1] + 0.6, s[2] - 0.6, s[3] + 0.6, 0.8, 2)],
            0.6,
            6,
            m["lilac"],
            inner=m["rimblue"],
        )
    )
    lens = geo.decal(
        "lcd",
        s[1] - s[0] + 1.2,
        s[3] - s[2] + 1.2,
        ((s[0] + s[1]) / 2, 2.6, (s[2] + s[3]) / 2),
        RIGHT,
        UP,
        m["print"],
        arts["lcd"][0],
    )
    out += tag("lamp_display", lens)
    out.append(kit.block("fill_holder", b[0] - 3, g[1] + 3, 6.0, 7.0, 370.5, 395.0, m["dark"]))
    return lean(out, -3.4 - lay.LEAN * SOFT / 2)


def dark(m):
    """Black behind the openings of the shut machine."""
    b = [
        ("upper", -HALF + 5, HALF - 5, 16.0, 356.0, 441.0),
        ("lower", -HALF + 5, HALF - 5, 14.0, 34.4, 262.0),
        ("drives", -lay.IN - 1.5, lay.IN + 1.5, 13.4, 262.0, 352.0),
    ]
    return [
        kit.block(f"fill_{n}", x0, x1, y, y + 0.6, z0, z1, m["dark"]) for n, x0, x1, y, z0, z1 in b if n != "drives"
    ] + drives_back(m)


def drives_back(m):
    """Black walls of the drive opening round the blue frame, open where the DVD drive stands."""
    x0, x1, z0, z1 = lay.DRIVES
    c = lay.CD
    return [
        kit.sheet(
            "fill_drives",
            kit.rect(x0 - 6, x1 + 6, z0 - 3, z1 + 3),
            [kit.rect(c[0] - 0.6, c[1] + 0.6, c[2] - 0.6, c[3] + 0.6)],
            FACE + 5,
            FACE + 6,
            m["dark"],
        )
    ]


def shelf(m):
    """Return edges of the drive opening, above and below the blue frame."""
    x0, x1, z0, z1 = lay.DRIVES
    out, n = [], 10
    for z in (z0, z1):  # shelf from the bowed edge back to the frame
        rows = [
            [geo.Vector((x0 + (x1 - x0) * i / n, y, z)) for y in (bow(x0 + (x1 - x0) * i / n) + 2.4, FACE + 5.5)]
            for i in range(n + 1)
        ]
        out.append(strip("shelf", rows, m["dark"], (0, 0, 1 if z == z0 else -1)))
    return out


def panel(m, arts):
    return shell(m, arts) + foot(m) + plate(m, arts) + frame(m, arts) + control(m, arts) + shelf(m)
