"""Main unit of the NWS-3260: base tray, upper housing with deck and riser, floppy, vents, rear panel.
Machine frame: front -Y, desk z 0; the 415 mm of the maker run from y -207.5 to +207.5."""

import math

import geo
import ports

W, H = 348.0, 96.0
FRONT, BACK = -207.5, 207.5
RISER, DECK, DECKZ = 42.0, -36.4, 50.0
SEAM, RIM = 32.0, 24.0
T = 2.5
NOTCH = (-118.0, 12.0, 103.0)  # x0, x1 and rear end of the recess for the hinge block
DOOR = (-158.0, -24.0, -30.5, 34.0)
REAR = (-146.0, 46.0, 7.0, 37.0)  # opening for the steel connector panel
SLOT = (60.0, 157.0, 9.0, 37.0)  # opening of the expansion slot
PORTZ = 22.0
PORTX = {"aui": -115.0, "scsi": -55.0, "par": -10.0, "ser": 29.0}  # from the front; seen from behind the order is mirrored
INLET = (-72.0, 68.0)
FACE = 214.2  # rearmost point of the rear wall and of the swelling above it
SWELL = 334.0  # its width; only the profile is in a photo
PLATE = 208.0  # outer face of the connector panel
VENTY = [123.5 + 5.3 * i for i in range(13)]


def tub(name, place, outer, inner, mat):
    """Hollow moulding, open on one side: outer and inner are [(loop, depth), ...] that meet at the open edge."""
    return geo.loft(name, [place(p, d) for p, d in [*inner, *outer]], mat, True, True)


def profile(pts, seg=5):
    """Corners (y, z, r) of a square-cornered outline, rounded by true arcs."""
    out = []
    for i, p in enumerate(pts):
        if not p[2]:
            out.append(p[:2])
            continue
        ua, ub = ((q[0] - p[0], q[1] - p[1]) for q in (pts[i - 1], pts[(i + 1) % len(pts)]))
        ua, ub = ((v[0] / math.hypot(*v), v[1] / math.hypot(*v)) for v in (ua, ub))
        for k in range(seg + 1):
            t = math.pi / 2 * k / seg
            u, v = 1 - math.sin(t), 1 - math.cos(t)
            out.append((p[0] + p[2] * (ua[0] * u + ub[0] * v), p[1] + p[2] * (ua[1] * u + ub[1] * v)))
    return out


def housing(m):
    """Deck and riser in one moulding, extruded sideways, with an inset cavity."""
    s, t = m["shell"], T
    pts = [(DECK, SEAM, 0), (BACK, SEAM, 0), (BACK, H, 6), (RISER, H, 8), (RISER, DECKZ, 3), (DECK, DECKZ, 3)]
    ob = geo.prism("top", profile(pts), "x", -W / 2, W / 2, s)
    geo.bevel(ob, 2.4, 3, 40)
    ins = [(DECK + t, SEAM - 9, 0), (BACK - t, SEAM - 9, 0), (BACK - t, H - t, 4), (RISER + t, H - t, 6), (RISER + t, DECKZ - t, 3), (DECK + t, DECKZ - t, 2)]
    cav = geo.prism("cav", profile(ins), "x", -W / 2 + t, W / 2 - t, None)
    x0, x1, y1 = NOTCH
    xm = (x0 + x1) / 2
    geo.cut(cav, [geo.box("n", (x1 - x0 + 2 * t, y1 + t - 30, 80), (xm, (y1 + t + 30) / 2, DECKZ - 1 - t), None, 0)])
    geo.cut(ob, [cav])
    geo.cut(ob, [geo.box("n", (x1 - x0, y1 - RISER + 6, 60), (xm, (y1 + RISER - 6) / 2, DECKZ - 0.01), None, 0)])
    dx0, dx1, dy0, dy1 = DOOR
    geo.cut(ob, [geo.box("d", (dx1 - dx0, dy1 - dy0, 8), ((dx0 + dx1) / 2, (dy0 + dy1) / 2, DECKZ - 5), None, 0)])
    # right side: 21 slots in two halves, opening of the drive
    geo.cut(ob, [geo.box("s", (8, 1.8, 4.8), (W / 2 - 1, 108.8 + i * 3.62, z), None, 0) for i in range(21) for z in (36.4, 42.1)], s)
    geo.cut(ob, [geo.box("f", (10, 100, 40), (W / 2, 19.4, 6), None, 0)])
    # left side: slanted louvre, continued over the top edge; round hole
    xa, xb = -W / 2 - 3, -W / 2 + 5
    cs = []
    for y in VENTY:
        a, b = ([(xa, y + d - 1.25, z), (xa, y + d + 1.25, z), (xb, y + d + 1.25, z), (xb, y + d - 1.25, z)] for d, z in ((11, 50), (0, 80)))
        cs.append(geo.hull("s", a, b, None))
    geo.cut(ob, cs, s)
    geo.cut(ob, [geo.box("s", (41, 2.5, 20), (-W / 2 + 17.5, y, 79.9), None, 0) for y in VENTY], s)
    geo.cut(ob, [geo.cylinder("r", 4.0, xa, xb, "x", None, (90, 40), 20)], s)
    for a, b, _z, z1 in (REAR, SLOT):
        geo.cut(ob, [geo.box("r", (b - a, 12, z1 - 20), ((a + b) / 2, BACK, 20), None, 0)])
    geo.cut(ob, [geo.box("i", (29.6, 12, 22.2), (INLET[0], BACK, INLET[1] - 11.1), None, 0)])
    return ob


def swelling(m):
    """Curved surface that grows out of the housing's rear wall and meets the tray's rear wall."""
    pts = [(206, 74), (BACK, 73.2), (208.3, 70), (209.5, 66), (211.1, 60.5), (212.2, 53), (213.2, 45), (FACE, 38.2), (209.0, 41.5), (206, 41.5)]
    ob = geo.prism("swell", pts, "x", -SWELL / 2, SWELL / 2, m["shell"])
    for q in (-1, 1):  # its ends run out in a slope
        x = q * SWELL / 2
        geo.cut(ob, [geo.hull("e", [(x - q * 7, 216, 30), (x - q * 0.2, 207.4, 30), (x + q * 2, 207.4, 30), (x + q * 2, 216, 30)], [(x - q * 7, 216, 80), (x - q * 0.2, 207.4, 80), (x + q * 2, 207.4, 80), (x + q * 2, 216, 80)], None)])
    geo.cut(ob, [geo.prism("i", geo.rrect(34, 27, 2.5, 4, *INLET), "y", 200, 220, None)], m["shell"])
    return ob


def door(m):
    """Lid of the memory bay in the deck, with its finger groove."""
    x0, x1, y0, y1 = DOOR
    g = 0.35
    ob = geo.box("memdoor", (x1 - x0 - 2 * g, y1 - y0 - 2 * g, 2.4), ((x0 + x1) / 2, (y0 + y1) / 2, DECKZ - 2.45), m["shell"], 0.25, 1)
    geo.cut(ob, [geo.box("g", (18, 2.0, 3), (-89, 28.6, DECKZ - 1.2), None, 0.6, 1)], m["shell"])
    return [ob]


def base(m, arts):
    """Tray on the desk, the rim that carries the housing, feet, reset button, underside prints."""
    s = m["shell"]
    y0, y1, w = -79.0, 205.0, 337.0
    cy, d = (y0 + y1) / 2, y1 - y0

    def r(i, rad=4):
        return geo.rrect(w - 2 * i, d - 2 * i, rad, 4, 0, cy)

    tray = tub("tray", geo.xy, [(r(0), RIM), (r(0), 3.2), (r(0.6), 1.8), (r(2), 1.2)], [(r(T, 2), 3.6), (r(T, 2), RIM)], s)
    # the part in front of the deck is closed; the keyboard unit lies over it
    lip = geo.box("traytop", (w - 1, 44, 2.4), (0, y0 + 22.4, RIM - 2.45), s, 0.4, 1)

    def q(i, rad=2.4):
        return geo.rrect(W - 2 * i, BACK - DECK - 2 * i, rad, 4, 0, (BACK + DECK) / 2)

    rim = geo.loft("rim", [geo.xy(q(0), SEAM - 0.4), *[geo.xy(q(6.0 * (1 - math.cos(math.radians(t)))), 31.0 - 9.6 * math.sin(math.radians(t))) for t in range(0, 91, 10)], geo.xy(q(7.8, 2), 21.4), geo.xy(q(7.8, 2), SEAM + 2), geo.xy(q(2.8, 2), SEAM + 2), geo.xy(q(2.8, 2), SEAM - 0.4)], s, closed=True)
    # the tray's rear wall stands outside the housing and frames the connectors
    wall = geo.prism("rearwall", [(202.5, 1.6), (211.9, 1.6), (212.9, 2.6), (FACE, 34), (FACE, 37.2), (213.8, 37.8), (209.0, 40.8), (202.5, 40.8)], "x", -w / 2 + 0.1, w / 2 - 0.1, s)
    geo.cut(wall, [geo.box("g", (12, 3.6, 17.4), (q * w / 2, 210.7, 19.4), None, 0) for q in (-1, 1)], s)
    for a, b, z0, z1 in (REAR, SLOT):
        for ob, y in ((tray, y1), (rim, BACK), (wall, BACK)):
            geo.cut(ob, [geo.box("r", (b - a, 24, z1 - z0), ((a + b) / 2, y, z0), None, 0)])
    geo.cut(rim, [geo.box("f", (24, 100, 40), (W / 2, 19.4, 6), None, 0)])
    geo.cut(tray, [geo.cylinder("reset", 2.6, -w / 2 - 3, -w / 2 + 5, "x", None, (-51, RIM - 5), 16)], m["dark"])
    out = [tray, lip, rim, wall, geo.cylinder("reset", 1.9, -w / 2 + 1.9, -w / 2 + 6, "x", m["black"], (-51, RIM - 5), 12)]
    # each foot stands at one end of an oval pad that points to the sides and to the middle
    for x in (-138, 138):
        for y in (-54, 178):
            u, v = (1 if x > 0 else -1) * 0.5, 0.866 if y < 0 else -0.866
            out.append(geo.cylinder("foot", 4.4, 0, 2, "z", m["foot"], (x, y), 24))
            ends = [(x, y), (x + 9 * u, y + 9 * v)]
            a0 = math.atan2(v, u)
            pad = [(ends[k // 9][0] + 6.4 * math.cos(a), ends[k // 9][1] + 6.4 * math.sin(a)) for k in range(18) for a in (a0 + math.radians(90 + 22.5 * (k % 9) + 180 * (k // 9)),)]
            out.append(geo.prism("pad", pad, "z", 0.6, 1.4, s, 0.3, 1))
    # long groove from the rear edge
    geo.cut(tray, [geo.box("g", (3.8, 100, 1.6), (92, 162, 0.9), None, 0)], m["dark"])
    geo.cut(wall, [geo.box("g", (3.8, 30, 2.4), (92, 210, 0.9), None, 0)], m["dark"])
    for x in (-w / 2 + 28, w / 2 - 28):  # raised ribs in two rows
        out += [geo.box("urib", (18, 1.4, 0.6), (x, -12 + i * 6.2, 0.7), s, 0) for i in range(18)]
    out.append(geo.decal("d_type", 52, 26, (28, 87, 1.12), (1, 0, 0), (0, -1, 0), m["print"], arts["type"][0]))
    return out


def floppy(m):
    """Fascia of the 3.5 inch drive in the right side; built looking to +X with its centre at y, z 0."""
    s, x1 = m["shell"], 9.0

    def funnel(a, b):  # cutter between two rectangles (y half, z0, z1) at depth x
        (ya, a0, a1, xa), (yb, b0, b1, xb) = a, b
        return geo.hull("n", [(xa, -ya, a0), (xb, -yb, b0), (xb, yb, b0), (xa, ya, a0)], [(xa, -ya, a1), (xb, -yb, b1), (xb, yb, b1), (xa, ya, a1)], None)

    ob = geo.prism("ffront", geo.rrect(107.0, 29.6, 1.2, 2), "x", 0, x1, s, 0.8, 2)
    # a field with sloped sides round the slot, the slot, and the finger notch with its sloped floor
    geo.cut(ob, [funnel((48.6, 2.9, 9.6, x1 - 2.2), (51.4, -1.8, 13.8, x1 + 0.3))], s)
    geo.cut(ob, [geo.box("slot", (30, 94, 5.5), (x1 - 13, 0, 3.4), None, 0)], m["dark"])
    geo.cut(ob, [funnel((20.4, 0.2, 6.0, x1 - 6), (20.4, -6.0, 6.0, x1 + 0.3))], s)
    geo.cut(ob, [geo.box("deep", (20, 40.8, 5.6), (x1 - 15.6, 0, 0.3), None, 0)], m["dark"])
    lamp = geo.cylinder("flamp", 1.5, x1 - 2, x1 + 0.1, "x", m["black"], (28.4, -4.7), 14)
    flap = geo.box("fflap", (1.2, 93, 5.0), (x1 - 6.4, 0, 3.7), m["disk"], 0.3, 1)
    return [ob, lamp, flap, geo.box("fill_drive", (5, 98, 26), (-3, 0, -13), m["black"], 0)]


def rear(m, arts):
    """Kinds, order and spacing of the connectors from their inner side; faces, panel edges and the inlet are ESTIMATES."""
    a, b, z0, z1 = REAR
    y, x = PLATE, PORTX
    out = [geo.box("rpanel", (b - a - 0.6, 1.0, z1 - z0 - 0.6), ((a + b) / 2, y - 0.5, z0 + 0.3), m["zinc"], 0)]
    out += ports.dsub(m, arts, 15, x["aui"], PORTZ, y, "da15")
    out += ports.dsub(m, arts, 50, x["scsi"], PORTZ, y, "hd50", size=(35.0, 7.0, 45.0))
    out += ports.dsub(m, arts, 20, x["par"], PORTZ, y, "hd20", size=(16.0, 7.0, 26.6))
    out += ports.dsub(m, arts, 9, x["ser"], PORTZ, y, "de9")
    a, b, z0, z1 = SLOT
    out.append(geo.box("slotcover", (b - a - 0.8, 1.2, z1 - z0 - 0.8), ((a + b) / 2, y - 0.6, z0 + 0.4), m["zinc"], 0.3, 1))
    for q in (a + 6, b - 6):
        out += ports.screw(m, arts, q, (z0 + z1) / 2, y + 0.6, 2.8, 1.5)
    ix, iz = INLET
    body = geo.prism("fill_inlet", geo.rrect(30.4, 23, 2, 2, ix, iz), "y", BACK - 17, BACK + 1.0, m["dark"], 0.4, 1)
    geo.cut(body, [geo.prism("c", ports.at(ports.iec_outline(27, 19.8, 5.2), ix, iz), "y", BACK - 16, BACK + 3, None)], m["black"])
    pins = ports.blades(m, ix, iz, BACK - 1)
    for p in pins:  # the inlet sits on the power supply, which is not modelled
        p.name = "fill_pin"
    out += [body, *pins]
    out += [geo.cylinder("bump", 3.6, 208, 215.6, "y", m["foot"], (q * 162, 9.4), 24, 1.2) for q in (-1, 1)]
    return out


def tabs(m):
    """Hooked tabs at the rear upper edge of the housing."""
    out = []
    for q in (-1, 1):
        c = q * 160
        hook = [(BACK - 1, 91.5), (BACK + 5.0, 91.5), (BACK + 5.0, 84.5), (BACK + 2.8, 84.5), (BACK + 2.8, 88.6), (BACK - 1, 88.6)]
        out.append(geo.prism("tab", hook, "x", c - 5, c + 5, m["shell"], 0.5, 2))
    return out


def fills(m):
    """Black behind the vents, so that no daylight shows; not part of the opened case."""
    k = m["black"]
    return [
        geo.box("fill_vent", (1, 84, 14), (W / 2 - 9, 145, 34), k, 0),
        geo.box("fill_fan", (1, 90, 58), (-W / 2 + 8, 160, 34), k, 0),
        geo.box("fill_fantop", (46, 74, 1), (-W / 2 + 32, 157, 85), k, 0),
        geo.box("fill_reset", (1, 14, 14), (-W / 2 + 7, 90, 33.5), k, 0),
    ]
