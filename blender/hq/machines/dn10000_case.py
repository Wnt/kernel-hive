"""Closed cabinet of the Apollo DN10000: the plastic front with its louvres, brow and control panel, the floppy flap, two lids, two side
panels, casters, and the light far version. Sources: dn10000.sources.md."""

import commodore as cbm
import geo

from machines import dn10000_dim as dim
from machines.dim8100_live import tag
from machines.dn10000_dim import DEEP, EDGE, FLAP, FOOT, FRONT, GAP, H, HALF, POST, SEAM, brow, groove, slab

PANEL = ((131.0, 63.0), (236.0, 63.0), (207.5, 21.0), (168.0, 21.0))  # control panel on the brow: x, mm up the slope
WINDOW, KEY = (165.0, 205.0, 47.0, 56.5), (178.5, 194.5, 26.0, 43.5)
MARKS = ((145.5, 55.5), (152.0, 56.0), (211.0, 57.0), (212.0, 49.0), (226.0, 56.0))


def louvres(first, last, back, foot=None):
    """Outline (y, z) of the bars between the upper edges of groove `first` and groove `last`: flat faces, under each a dark undercut."""
    out = [(back, groove(first))]
    for i in range(first, last):
        z = groove(i)
        out += (
            [(FRONT, z), (FRONT + DEEP, z - 0.5), (FRONT + DEEP, z - 3.4), (FRONT, z - GAP)]
            if i > first
            else [
                (FRONT + DEEP, z),
                (FRONT + DEEP, z - 3.4),
                (FRONT, z - GAP),
            ]
        )
    z = groove(last) if foot is None else foot
    return [*out, (FRONT, z), (back, z)]


def bars(m, ob):
    """The gaps between the bars are open to the fans behind: their floor is dark."""
    return cbm.paint(ob, m["void"], lambda f: f.normal.y < -0.9 and f.center.y > FRONT + 5) or ob


def grille(m):
    x0, x1, _z = FLAP
    spans = ((0, -HALF, x0), (0, x1, POST), (7, x0, x1))
    return [bars(m, geo.prism("grille", louvres(i, 32, SEAM, FOOT), "x", a, b, m["front"])) for i, a, b in spans]


def flap(m):
    """The flap before the floppy drive: seven bars on a plate with a lattice of ribs behind; it swings down about its lower edge."""
    x0, x1, z0 = FLAP
    x0, x1 = x0 + 1.3, x1 - 1.3
    k = m["front"]
    pts = [
        (y, z + (0.8 if z < z0 + 0.1 else -0.6 if z > groove(0) - 0.1 else 0)) for y, z in louvres(0, 7, FRONT + 16.0)
    ]
    out = [bars(m, geo.prism("flap", pts, "x", x0, x1, k))]
    b0, b1 = FRONT + 15.9, FRONT + 24.0
    w = (x1 - x0) / 3
    out += [
        slab("rib", q - 0.9, q + 0.9, b0, b1, z0 + 2, groove(0) - 2, k)
        for q in (x0 + 0.9, x0 + w, x0 + 2 * w, x1 - 0.9)
    ]
    out += [slab("rib", x0, x1, b0, b1 - 1, groove(i) - 3.6, groove(i) - 2.0, k) for i in range(0, 8)]
    # three finger holes, read from the front photos
    for x, i in ((-30.0, 0), (1.0, 0), (-30.0, 1)):
        z = groove(i) - GAP
        out.append(slab("finger", x - 3.6, x + 3.6, FRONT - 0.12, FRONT + 5, z - 7.6, z - 0.2, m["void"]))
    return tag("flap_floppy", *out)


def cuts(m, a, b, first=1.6):
    """`first`: how deep the uppermost one starts, whose end shows when the flap is down."""
    deep = [first] + [1.6] * 6
    return [
        slab("notch", a, b, FRONT + d, FRONT + 12, groove(i) - 6.6, groove(i) - 0.3, m["void"])
        for i, d in enumerate(deep)
    ]


def notches(m):
    """Dark cuts beside the flap, where its bars and those of the front leave one another."""
    return cuts(m, FLAP[0] - 8.5, FLAP[0] - 0.1)


def flap_notches(m):
    return tag("flap_floppy", *cuts(m, FLAP[1] - 9.5, FLAP[1] - 0.9, 10.6))


def crown(m):
    """Brow above the louvres and the post at their right; the corner is cut off straight, the control panel sits where the two meet."""
    k = m["front"]
    side = [(FRONT, groove(0)), (FRONT, dim.BROW_Z), (dim.BROW_Y, H), (SEAM, H), (SEAM, groove(0))]
    ob = geo.prism("crown", side, "x", -HALF, HALF, k)
    slope = (SEAM - FRONT) / (HALF - EDGE)
    off = [(EDGE - 40, FRONT - 40 * slope), (HALF + 40, SEAM + 40 * slope), (HALF + 40, FRONT - 90)]
    geo.cut(ob, [geo.prism("c", off, "z", 500, 700, None)], k)
    pocket = geo.hull("c", [brow(x, s, -4.0) for x, s in PANEL], [brow(x, s, 6.0) for x, s in PANEL], None)
    geo.cut(ob, [pocket], m["void"])
    seam = [(124.0, 69.5), (125.4, 69.5), (180.7, 8.0), (180.7, -1.0), (179.7, -1.0), (179.7, 7.8)]
    geo.cut(
        ob, [geo.hull("c", [brow(x, s, -1.4) for x, s in seam], [brow(x, s, 4.0) for x, s in seam], None)], m["void"]
    )
    geo.cut(ob, [slab("c", 179.7, 180.7, FRONT - 5, FRONT + 1.4, groove(0) - 5, dim.BROW_Z - 0.4, None)], m["void"])
    geo.bevel(ob, 0.7, 1, 28)
    post = [(POST + 0.7, FRONT), (EDGE, FRONT), (HALF, SEAM), (POST + 0.7, SEAM)]
    rest = geo.prism("post", post, "z", FOOT, groove(0), k)
    gap = slab("post_gap", POST - 0.2, POST + 0.8, FRONT + 1.4, SEAM - 1, FOOT + 1, groove(0), m["void"])
    return [ob, rest, gap]


def tile(name, box, a, b, mat, r=0.4):
    """Flat piece on the brow over (x0, x1, s0, s1), from `a` to `b` mm off its face."""
    x0, x1, s0, s1 = box
    p = [(x0, s0), (x1, s0), (x1, s1), (x0, s1)]
    return geo.hull(name, [brow(x, s, a) for x, s in p], [brow(x, s, b) for x, s in p], mat, r, 1)


def panel(m):
    """Control panel: a display for eight characters, one key, a few dark dots whose use we do not know."""
    cx = sum(x for x, _ in PANEL) / 4
    small = [(x + (1.2 if x < cx else -1.2), s + (0.8 if s < 40 else -0.8)) for x, s in PANEL]
    out = [
        geo.hull("panel", [brow(x, s, -4) for x, s in small], [brow(x, s, -1.0) for x, s in small], m["front"], 0.5, 1)
    ]
    x0, x1, s0, s1 = WINDOW
    out.append(tile("window", (x0 - 1, x1 + 1, s0 - 1, s1 + 1), -2.0, -0.7, m["void"]))
    out.append(tile("glass", WINDOW, -2.0, -0.45, m["display"], 0.2))
    # eight characters of 5 x 7 dots, all of them alight: which words it showed cannot be read in any photo
    step = (x1 - x0 - 4) / 8
    cells = [
        tile(
            "dots",
            (x0 + 2 + step * i + 0.6, x0 + 2 + step * (i + 1) - 0.6, s0 + 2.2, s1 - 2.2),
            -1.0,
            -0.3,
            m["lens_display"],
            0,
        )
        for i in range(8)
    ]
    out += tag("lamp_display", *cells)
    x0, x1, s0, s1 = KEY
    out.append(tile("key_well", (x0 - 1.3, x1 + 1.3, s0 - 1.3, s1 + 1.3), -2.0, -0.7, m["void"]))
    out += tag("button_front", tile("key", KEY, -2.0, 1.2, m["cover"], 0.8))
    out += [tile("dot", (x - 1.2, x + 1.2, s - 1.4, s + 1.4), -1.5, -0.8, m["dark"], 0.5) for x, s in MARKS]
    return out


def lid(m, side):
    """One of the two upper lids, an L of painted sheet: half of the top and the upper part of a side, with a black grip in its corner."""
    y0, y1, z0, z1 = dim.HANDLE
    pts = [(1.4, H), (HALF, H), (HALF, dim.SPLIT + 1), (HALF - 2, dim.SPLIT + 1), (HALF - 2, H - 2), (1.4, H - 2)]
    ob = geo.prism("lid", [(side * x, z) for x, z in pts], "y", SEAM + 1.6, dim.BACK, m["cover"])
    geo.cut(ob, [slab("c", side * (HALF - 9), side * (HALF + 9), y0 - 9, y1, z0 - 9, z1, None)], m["cover"])
    geo.bevel(ob, 1.0, 2, 40)
    grip = [
        slab("grip", side * (HALF - 13), side * (HALF - 12), y0, y1 + 1, z0 + 1, z1 + 1, m["black"]),
        slab("grip", side * (HALF - 12), side * (HALF - 1.0), y1, y1 + 1.4, z0 + 1, z1 + 1, m["black"]),
        slab("grip", side * (HALF - 12), side * (HALF - 1.0), y0, y1, z1, z1 + 1.4, m["black"]),
    ]
    return [ob, *grip]


def side_panel(m, side):
    return [
        slab("side", side * (HALF - 2), side * HALF, SEAM + 1.6, dim.BACK, FOOT, dim.SPLIT - 0.6, m["cover"], 0.8, 2)
    ]


def casters(m):
    out = []
    for x in (-205, 205):
        for y in (-273, 230):
            out += [
                geo.cylinder("wheel", 24.0, x + a, x + a + 15, "x", m["black"], (y, 24.0), 20, 1.6) for a in (-18, 3)
            ]
            out.append(slab("fork", x - 3, x + 3, y - 12, y + 12, 20, FOOT - 7, m["dark"], 1.0, 1))
            out.append(slab("caster_plate", x - 24, x + 24, y - 24, y + 24, FOOT - 8, FOOT - 4, m["dark"]))
    return out


def base(m):
    """Chassis pan just above the casters."""
    return [slab("pan", -HALF + 3, HALF - 3, SEAM, dim.SHEET, FOOT - 4.5, FOOT - 1, m["zinc"])]


def dark(m):
    """Closed model only: black behind every gap."""
    x0, x1, z0 = FLAP
    return [
        slab("fill_core", -249, 249, SEAM + 1, 290, FOOT, H - 3, m["void"]),
        slab("fill_flap", x0, x1, SEAM - 1, SEAM + 0.5, z0, groove(0), m["void"]),
    ]


def far(m):
    """Two draws: the front and the covers with the hood."""
    from machines import dn10000_rear as rear

    f = m["front"]
    out = [geo.prism("f", louvres(0, 32, SEAM, FOOT), "x", -HALF, POST, f)]
    side = [(FRONT, groove(0)), (FRONT, dim.BROW_Z), (dim.BROW_Y, H), (SEAM, H), (SEAM, groove(0))]
    ob = geo.prism("f", side, "x", -HALF, HALF, f)
    slope = (SEAM - FRONT) / (HALF - EDGE)
    off = [(EDGE - 40, FRONT - 40 * slope), (HALF + 40, SEAM + 40 * slope), (HALF + 40, FRONT - 90)]
    geo.cut(ob, [geo.prism("c", off, "z", 500, 700, None)], f)
    out += [ob, geo.prism("f", [(POST, FRONT), (EDGE, FRONT), (HALF, SEAM), (POST, SEAM)], "z", FOOT, groove(0), f)]
    c = m["cover"]
    out += [slab("f", -HALF, HALF, SEAM, dim.BACK, FOOT, H, c)]
    out += [geo.prism("f", rear.HOOD_SIDE, "x", rear.HOOD[1], rear.HOOD[0], c)]
    out += [
        geo.cylinder("f", 24.0, x - 18, x + 18, "x", m["black"], (y, 24.0), 8) for x in (-205, 205) for y in (-273, 230)
    ]
    return out
