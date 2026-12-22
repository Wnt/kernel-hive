"""Philips NMS 8250: case, front, drive, cartridge slots and underside. Millimetres; x = 0 the
middle, y = 0 the front edge and 330 the rear, z = 0 the underside of the case (feet to -10).
Sizes and their sources: nms8250.sources.md."""

import math

import geo
from machines import philips_cm8833 as cm

try:
    from mathutils import Vector
except ImportError:
    Vector = None

W, D, H = 380.0, 330.0, 75.0
SEAM = 24.2  # the dark line between the front and the sheet-metal cover
SHEET, PLASTIC = 1.0, 2.5
LEFT, RIGHT, UP = (-1, 0, 0), (1, 0, 0), (0, 0, 1)
STRIP = (-176.0, 175.6, 13.2, 26.4)
DRIVE = (32.6, 137.0, 29.8, 65.4)
FEET = ((155, 33), (155, 285), (-160, 33), (-160, 285))
put = cm.put


def front_y(z):
    """The face leans back a little down to the groove; the chin comes forward to its foot."""
    return 2.0 * (75 - z) / 55 if z > 20 else 2.0 - 3.4 * (20 - z) / 20


def front(m, p):
    """Front moulding with the groove, the drive opening and the control strip."""
    prof = [(SEAM - 0.5, 0.6), (0.6, 0.6)] + [(-1.0, 1.4), (-1.2, 2.6)] + [(front_y(19.6), 19.6), (front_y(20.4), 20.4)]
    prof += [(0.15, H - 2.6), (0.7, H - 0.9), (2.4, H - 0.1), (SEAM - 0.5, H)]
    rows = []
    for i, a in geo.edge_arc(2.4, 4):
        rows.append((W / 2 - a, [(y + (i if y < 12 else 0), z + (i if z < 12 else -i if z > 60 else 0)) for y, z in prof]))
    seq = [(-x, q) for x, q in rows] + [(x, q) for x, q in reversed(rows)]
    ob = geo.loft("front", [geo.yz(q, x) for x, q in seq], m["front"])
    inside = [(40, PLASTIC + 0.6), (2.0, PLASTIC + 0.6), (3.6 + PLASTIC, 20), (0.5 + PLASTIC, H - PLASTIC), (40, H - PLASTIC)]
    geo.cut(ob, [geo.prism("t", inside, "x", -W / 2 + PLASTIC, W / 2 - PLASTIC, None)], m["front"])
    x0, x1, z0, z1 = STRIP
    # groove from the strip's ends round to the sides
    for s, x in ((-1, x0), (1, x1)):
        geo.cut(ob, [geo.box("t", (abs(s * 200 - x) + 4, 6, 0.9), ((s * 200 + x) / 2 - s * 2, front_y(20) - 1.6, 19.6), None, 0)], m["front"])
        geo.cut(ob, [geo.box("t", (2.4, 9.6, 0.9), (s * (W / 2), 3.6, 19.6), None, 0)], m["front"])
    geo.cut(ob, [geo.prism("t", geo.rrect(x1 - x0, z1 - z0, (z1 - z0) / 2 - 0.05, 6, (x0 + x1) / 2, (z0 + z1) / 2), "y", -9, 40, None)], m["front"])
    geo.cut(ob, [geo.prism("t", geo.rrect(210.4, 36.6, 0.6, 1, 32.1, 47.6), "y", -9, 40, None)], m["front"])
    parts = [ob, *strip(m, p), *drive(m), blank(m)]
    y = lambda z: front_y(z) - 0.1  # noqa: E731
    lean = (0, -2.0 / 55, 1)
    for n, x, z, s in (("philips", -160.5, 62.4, 0.95), ("nms", -88.1, 62.9, 1), ("msx2", 148.2, 62.7, 1), ("specs", 153.4, 53.2, 0.94), ("shield", 173.0, 59.9, 1),
                       ("jigsaw", 170.4, 37.6, 0.96), ("newmedia", 158.2, 31.2, 0.98)):  # fmt: skip
        parts.append(put(m, p, n, (x, y(z), z), RIGHT, lean, s))
    return parts


def pill(name, x, z, w, h, stations, mat, seg=6):
    """Button with round ends: stations are (inset, y)."""
    ob = geo.loft(name, [geo.xz(geo.rrect(w - 2 * i, h - 2 * i, (h - 2 * i) / 2 - 0.05, seg, x, z), y) for i, y in stations], mat, False, True)
    geo.shade(ob, math.radians(50))
    return ob


def strip(m, p):
    """Gloss black strip: power button, lamp, reset button, both buttons in their own sunk rings."""
    x0, x1, z0, z1 = STRIP
    y, cz = 2.5, (z0 + z1) / 2
    ob = geo.prism("strip", geo.rrect(x1 - x0 - 0.1, z1 - z0 - 0.1, (z1 - z0) / 2 - 0.1, 6, (x0 + x1) / 2, cz), "y", y, y + 3, m["stripblack"])
    out = [ob]
    for x, w, h, lift in ((-161.6, 21.0, 7.6, 3.0), (162.3, 21.6, 6.6, 0.9)):
        tool = geo.prism("t", geo.rrect(w + 1.4, h + 1.6, (h + 1.6) / 2 - 0.05, 6, x, cz), "y", y - 3, y + 1.6, None)
        geo.cut(ob, [tool], m["void"])
        out.append(pill("push", x, cz, w, h, [(0, y + 2), (0, y - lift + 1.0), (0.5, y - lift + 0.3), (1.5, y - lift), (2.6, y - lift + 0.1)], m["button"]))
    out.append(pill("lamp", -145.6, cz, 3.8, 1.5, [(0, y + 1), (0, y - 0.15), (0.2, y - 0.25)], m["lampoff"], 4))
    f = y - 0.1
    for n, x, z in (("power", -134.0, cz), ("reset", 144.4, cz), ("tri_up", 162.3, cz + 5.5), ("tri_dn", 162.3, cz - 5.5)):
        out.append(put(m, p, n, (x, f, z), scale=1 if n[0] != "t" else 0.75))
    return out


def blank(m):
    """Cover of the empty second drive bay."""
    return geo.box("blank", (104.6, 2.2, 36.0), (-20.4, 5.0, 29.7), m["plate"], 0.4, 1)


def drive(m, at=(84.8, 3.6, 29.8)):
    """3.5 inch drive front round its own origin (middle of its lower front edge), as first fitted: disk slot with
    a wide thumb recess, long eject bar under it, amber lamp. The mechanism behind it is not modelled."""
    w, h = 104.0, 35.6
    f = geo.box("drivefront", (w, 5, h), (0, 2.5, 0), m["drive"], 0.5, 1)
    geo.cut(f, [geo.box("t", (96, 12, 5.0), (0, 4, 24.6), None, 0)], m["void"])
    geo.cut(f, [geo.prism("t", [(-1, 17.2), (-1, 33.0), (2.6, 33.0), (2.6, 19.4)], "x", -25, 25, None)], m["drivelip"])
    geo.cut(f, [geo.box("t", (41.6, 3.4, 6.4), (0.3, 0.6, 9.6), None, 0)], m["void"])
    p = [f]
    # broad sloping ledge under the slot at both sides, and its closed shutter
    for s in (-1, 1):
        geo.cut(f, [geo.prism("t", [(-1, 18.6), (0, 18.6), (3.9, 24.4), (3.9, 25.4), (-1, 25.4)], "x", *sorted((s * 26, s * 48)), None)], m["ledge"])
    p.append(geo.box("shutter", (95, 0.8, 5.0), (0, 4.4, 24.6), m["plate"], 0))
    p.append(geo.box("eject", (39.6, 4.4, 4.6), (0.3, 1.4, 10.5), m["drivelip"], 0.6, 2))
    p.append(geo.box("lamp", (4.8, 1.2, 2.3), (41.4, 0.5, 11.8), m["amber"], 0.3, 1))
    p.append(geo.box("fill_drive", (101, 120, 33), (0, 65, 1.2), m["plate"], 0))
    for o in p:
        geo.move(o, at)
    return p


# --- cover ---------------------------------------------------------------------


def section(g, r):
    """Front view of the bent sheet, g in from its outer face; open below."""
    x, z = W / 2 - g, H - g
    q = [(x, 0.0)]
    for i in range(6):
        a = math.pi / 2 * i / 5
        q.append((x - r + r * math.cos(a), z - r + r * math.sin(a)))
    return q + [(-a, b) for a, b in reversed(q)]


VENT_X = [s + 4.66 * i for s in (-170.6, -135.6, -100.4, -46.1, -11.2, 23.0, 77.6, 112.6, 147.5) for i in range(6)]
VENT_Y = (94.3, 119.3, 144.4, 169.4)


def cover(m, p):
    """Bent sheet of top, sides and rear flange, with the vents and the cartridge slot frame."""
    out, inn = section(0, 2.0), section(SHEET, 1.0)
    poly = out + list(reversed(inn))
    sheet = geo.prism("cover", poly, "y", SEAM + 0.5, D, m["cover"])
    tools = [geo.box("t", (1.9, 17.6, 6), (x, y + 8.8, H - 4), None, 0) for x in VENT_X for y in VENT_Y]
    geo.cut(sheet, tools, m["cover"])
    tools = [geo.box("t", (6, 17.6, 2.0), (-W / 2, y + 8.8, z - 1), None, 0) for y in (43.8, 68.5, 93.5, 118.4) for z in (62.4, 58, 53.5, 49, 44.4, 40)]
    geo.cut(sheet, tools, m["cover"])
    geo.cut(sheet, [geo.box("t", (9, 117, 55.0), (W / 2, 154, 4.4), None, 0)], m["cover"])
    parts = [sheet, *flange(m), *folds(m), *slots(m, p)]
    return parts


def flange(m):
    """Rear edges folded over the connector panel; seen from behind +x is on the left."""
    y0, y1 = D - SHEET, D
    edge = [(189.4, 0.4), (189.4, 73.0), (188, 74.4), (-188, 74.4), (-189.4, 73.0), (-189.4, 0.4)]
    inner = [(-172.6, 0.4), (-172.6, 55.4), (-178.6, 61.9), (-184.2, 69.0), (-176, 62.4), (-122.8, 62.4), (-121.8, 63.4), (-121.8, 66.0), (-122.8, 67.0),
             (-6.0, 67.0), (-6.0, 64.2), (-4.4, 62.6), (5.6, 62.6), (7.2, 64.2), (7.2, 66.6), (180, 66.6), (185.6, 69.4), (175.0, 59.0), (175.0, 0.4)]  # fmt: skip
    ob = geo.prism("flange", edge + inner, "y", y0, y1, m["cover"])
    p = [ob]
    for x, z in ((181.4, 54.6), (180.6, 7.0), (-179.8, 54.6), (-179.8, 7.0), (0.9, 67.4)):
        p += screw(m, x, z, y1)
    return p


def screw(m, x, z, y, r=3.5, mat="drivelip"):
    """Pan-head cross screw facing the rear."""
    ring = lambda q, d: cm.circle(x, z, q, y + d, 14)  # noqa: E731
    out = [geo.loft("screw", [ring(r, -0.3), ring(r, 0.8), ring(r * 0.8, 1.7), ring(r * 0.4, 2.0)], m[mat], False, True)]
    for w, h in ((r * 1.1, 0.8), (0.8, r * 1.1)):
        out.append(geo.box("cross", (w, 0.3, h), (x, y + 1.95, z - h / 2), m["void"], 0))
    return out


def folds(m):
    """Lower edges turned in under the case: whole on the left, short beside the cartridge slots."""
    a = geo.prism("fold", geo.rrect(17, 304.6, 1, 1, -W / 2 + 8.6, 177), "z", 0, SHEET, m["cover"])
    b = geo.prism("fold", [(W / 2 - 0.2, 25), (W / 2 - 16.4, 25), (W / 2 - 16.4, 76), (W / 2 - 14.4, 77), (W / 2 - 14.4, 101), (W / 2 - 9, 107), (W / 2 - 0.2, 107)],
                  "z", 0, SHEET, m["cover"])  # fmt: skip
    return [a, b]


def slots(m, p):
    """Black frame of the two cartridge slots in the right side, with their sprung dust flaps."""
    x = W / 2
    out = []
    for z0, name in ((3.6, "slot1"), (31.8, "slot2")):
        fr = geo.box("slotframe", (12, 120, 28.0), (x - 4.6, 154, z0), m["deckblack"], 1.4, 2)
        geo.cut(fr, [geo.box("t", (30, 113.6, 20.4), (x, 155.0, z0 + 3.6), None, 0)], m["deckblack"])
        out.append(fr)
        # upper and lower guide slope in to the opening
        out.append(geo.prism("guide", [(x + 0.8, z0 + 3.4), (x - 9.5, z0 + 7.8), (x - 9.5, z0 + 3.0)], "y", 98.2, 211.8, m["matt"]))
        out.append(geo.box("flap", (1.6, 113.4, 17.4), (x - 9.4, 155.0, z0 + 6.8), m["plate"], 0))
        for y in (116.5, 194.5):
            out.append(geo.box("line", (0.2, 0.5, 14.6), (x - 8.55, y, z0 + 8.6), m["void"], 0))
        out.append(put(m, p, name, (x - 8.5, 155.4, z0 + 17.0), (0, 1, 0), UP))
    return out


# --- chassis -------------------------------------------------------------------

FIELDS = ((151.5, 121.8), (151.5, 50.0), (53.5, -15.0), (153.0, -87.4))


def tray(m, prints):
    """Plated bottom sheet with its turned-up edges, perforated fields (printed), feet and screws."""
    x, y0, y1 = 188.2, 5.0, D - 2.2
    poly = [(x, 15), (x, 1.0), (-x, 1.0), (-x, 15), (-x + SHEET, 15), (-x + SHEET, 1.0 + SHEET), (x - SHEET, 1.0 + SHEET), (x - SHEET, 15)]
    ob = geo.prism("tray", poly, "y", y0, y1, m["steel"])
    geo.cut(ob, [geo.box("t", (9, 122, 20), (W / 2 - 2, 154, 2.2), None, 0)], m["steel"])  # clear of the lower cartridge slot
    p = [ob]
    for fy, fx in FIELDS:  # the perforation is printed on both faces of the thin sheet
        for z, up in ((0.92, (1, 0, 0)), (1.08 + SHEET, (-1, 0, 0))):
            p.append(put(m, prints, "pierced", (fx + 18.2, fy + 32.4, z), (0, 1, 0), up))
    for x_, y in FEET:
        dome = lambda q, z, x_=x_, y=y: geo.xy([(x_ + q * math.cos(math.pi * i / 8), y + q * math.sin(math.pi * i / 8)) for i in range(16)], z)  # noqa: E731
        p.append(geo.loft("dome", [dome(14, 0.95), dome(12.4, -0.6), dome(11.2, -0.8)], m["steel"], False, True))
        p.append(geo.loft("foot", [dome(10.4, -0.6), dome(10.0, -9.4), dome(9.4, -10.0), dome(6.6, -10.0), dome(6.2, -9.0), dome(3.0, -9.0), dome(2.8, -9.8)],
                          m["rubber"], False, True))  # fmt: skip
    for x_, y in ((126, 106), (102, 80), (83, 50), (84, 141), (103, 236), (143, 233), (108, 292), (74, 298), (50, 11), (-40, 11), (-110, 11), (-140, 74), (-134, 168),
                  (-135, 260), (-16, 297), (-108, 299)):  # fmt: skip
        ring = lambda q, z, x_=x_, y=y: geo.xy([(x_ + q * math.cos(math.pi * i / 4), y + q * math.sin(math.pi * i / 4)) for i in range(8)], z)  # noqa: E731
        p.append(geo.loft("goldscrew", [ring(2.9, 1.0), ring(2.7, -0.4), ring(1.4, -1.0)], m["gold"], False, True))
    for x_, y in ((104, 117), (64, 117), (190 - 54, 192), (190 - 80, 137), (152, 137), (190 - 82, 281), (-26, 119), (-118, 119), (-40, 261)):
        ring = lambda q, z, x_=x_, y=y: geo.xy([(x_ + q * math.cos(math.pi * i / 8), y + q * math.sin(math.pi * i / 8)) for i in range(16)], z)  # noqa: E731
        p.append(geo.loft("dimple", [ring(6.4, 0.98), ring(4.6, 0.1)], m["steel"], False, True))
    for x_, y in ((138, 9), (138, 95)):
        p.append(geo.box("clip", (13, 7, 5), (x_, y, -1.4), m["bone"], 1.2, 1))
    return p


def fills(m):
    """Dark stand-ins for what is inside; left out of the model that opens."""
    return [geo.box("fill_core", (330, 262, 54), (0, 170, 6), m["void"], 0), geo.box("fill_front", (366, 6, 62), (0, 20, 6), m["void"], 0),
            geo.box("fill_slots", (8, 116, 54), (W / 2 - 16, 154, 5), m["void"], 0)]  # fmt: skip


def far(m):
    c = m["front"]  # the bake reads the paint behind the front prints from this shell
    prof = [(24, 0.5), (0.5, 0.5), (-1.2, 2), (2, 20), (0, 73), (2, 75), (D, 75), (D, 0.5)]
    out = [geo.prism("f", prof, "x", -W / 2, W / 2, c)]
    for x, y in FEET:
        out.append(geo.cylinder("f", 10, -10, 1, "z", m["rubber"], (x, y), 8, 0))
    return out
