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
NOTCH = (-117.0, 16.5, 98.0)  # x0, x1 and rear end of the recess for the hinge block
DOOR = (-150.0, -20.5, DECK, 35.0)  # the memory door runs over the front edge of the deck
SILL, LINTEL = 9.5, 31.0  # lower and upper edge of the openings in the rear frame
WINDOWS = ((-148.7, -81.5), (-78.0, -26.0), (-23.0, 11.5), (14.6, 54.0))  # network, SCSI, parallel, serial
REAR = (-148.7, 54.0, SILL, LINTEL)  # all four, and the metal panel behind them
SLOT = (69.5, 166.0, SILL, LINTEL)  # opening of the expansion slot
PORTZ = 21.5
PORTX = {"aui": -113.0, "scsi": -52.0, "par": -5.0, "ser": 34.2}  # from the front; seen from behind the order is mirrored
INLET = (-91.0, 66.0)
FACE = 214.2  # rearmost point of the rear wall and of the swelling above it
SWELL = 334.0  # its width; only the profile is in a photo
PLATE = 204.5  # outer face of the connector panel, 9 mm inside the frame
VENT = (118.5, 194.5)  # rear corner grille, from front to rear
VENTY = [122.7 + 6.15 * i for i in range(12)]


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
    pts = [(DECK, SEAM - 8, 0), (BACK, SEAM - 8, 0), (BACK, H, 6), (RISER, H, 8), (RISER, DECKZ, 5), (DECK, DECKZ, 4.6)]
    ob = geo.prism("top", profile(pts), "x", -W / 2, W / 2, s)
    geo.bevel(ob, 4, 4, 40)
    geo.cut(ob, [geo.box("low", (W + 20, 300, 20), (0, 85, SEAM - 20), None, 0)])
    ins = [(DECK + t, SEAM - 5, 0), (BACK - t, SEAM - 5, 0), (BACK - t, H - t, 4), (RISER + t, H - t, 6), (RISER + t, DECKZ - t, 3), (DECK + t, DECKZ - t, 2)]
    cav = geo.prism("cav", profile(ins), "x", -W / 2 + t, W / 2 - t, None)
    x0, x1, y1 = NOTCH
    xm = (x0 + x1) / 2
    geo.cut(cav, [geo.box("n", (x1 - x0 + 2 * t, y1 + t - 30, 80), (xm, (y1 + t + 30) / 2, DECKZ - 1 - t), None, 0)])
    geo.cut(ob, [cav])
    geo.cut(ob, [geo.box("n", (x1 - x0, y1 - RISER + 6, 60), (xm, (y1 + RISER - 6) / 2, DECKZ - 0.01), None, 0)])
    dx0, dx1, dy0, dy1 = DOOR
    geo.cut(ob, [geo.box("d", (dx1 - dx0, dy1 - dy0 + 10, 12), ((dx0 + dx1) / 2, (dy0 + dy1) / 2 - 5, LIP), None, 0)])
    # right side: 21 slots, opening of the drive
    geo.cut(ob, [geo.box("s", (8, 1.8, 10.5), (W / 2 - 1, 108.8 + i * 3.62, 36.4), None, 0) for i in range(21)], s)
    geo.cut(ob, [geo.box("f", (10, 100, 40), (W / 2, 19.4, 6), None, 0)])
    # rear left corner: open on the side, a shallow field on the top, one round corner between them
    e = -W / 2
    arc = [(e + 4 - 2.5 * math.cos(t), H - 4 + 2.5 * math.sin(t)) for t in (math.radians(15 * i) for i in range(7))]
    field = [(e - 9, 36.5), (e + 6, 36.5), (e + 6, 83), (e + 1.5, 83), *arc, (-142, H - 1.5), (-142, H + 5), (e - 9, H + 5)]
    geo.cut(ob, [geo.prism("v", field, "y", *VENT, None)], s)
    geo.cut(ob, [geo.box("i", (32.4, 12, 26.6), (INLET[0], BACK, INLET[1] - 13.3), None, 0)])
    return ob


def swelling(m):
    """Curved surface that grows out of the housing's rear wall and meets the tray's rear wall."""
    pts = [(206, 74), (BACK, 73.2), (208.3, 70), (209.5, 66), (211.1, 60.5), (212.2, 53), (213.2, 45), (FACE, 38.2), (209.0, 41.5), (206, 41.5)]
    ob = geo.prism("swell", pts, "x", -SWELL / 2, SWELL / 2, m["shell"])
    for q in (-1, 1):  # its ends run out in a slope
        x = q * SWELL / 2
        geo.cut(ob, [geo.hull("e", [(x - q * 7, 216, 30), (x - q * 0.2, 207.4, 30), (x + q * 2, 207.4, 30), (x + q * 2, 216, 30)], [(x - q * 7, 216, 80), (x - q * 0.2, 207.4, 80), (x + q * 2, 207.4, 80), (x + q * 2, 216, 80)], None)])
    geo.cut(ob, [geo.prism("i", geo.rrect(36.5, 30.5, 2.5, 4, *INLET), "y", 200, 220, None)], m["shell"])
    return ob


def louvre(m):
    """Twelve round ribs that run up the side and over the edge, and the flat bars behind them."""
    s, e, r = m["shell"], -W / 2, 1.5
    out = []
    for y in VENTY:
        bend = [(e + 4 - 3.6 * math.cos(t), H - 4 + 3.6 * math.sin(t)) for t in (0, math.pi / 4, math.pi / 2)]
        path = [(e + 0.4, 38.2), (e + 0.4, 60), (e + 0.4, 84), *bend, (-160, H - 0.4), (-146, H - 0.4)]
        out.append(geo.tube("vrib", [(x, y, z) for x, z in path], r, s, 8, 2))
    out += [geo.box("vbar", (1.2, VENT[1] - VENT[0] + 2, 2.2), (e + 4.4, sum(VENT) / 2, 38.2 + 4.65 * i), m["foot"], 0) for i in range(10)]
    return out


LIP = 44.0  # lower edge of the memory door on the front face of the deck


def door(m):
    """Lid of the memory bay: it bends over the front edge of the deck and has a finger groove at the rear."""
    x0, x1, y0, y1 = DOOR
    g, t = 0.35, 2.4
    outer = profile([(y1 - g, DECKZ - t, 0), (y1 - g, DECKZ, 0), (y0, DECKZ, 4.6), (y0, LIP + g, 0), (y0 + t, LIP + g, 0), (y0 + t, DECKZ - t, 2)])
    ob = geo.prism("memdoor", outer, "x", x0 + g, x1 - g, m["shell"])
    geo.cut(ob, [geo.box("g", (18, 2.0, 3), (-86, 29.6, DECKZ - 1.2), None, 0.6, 1)], m["shell"])
    # its inner side is coated with metal
    ob.data.materials.append(m["foil"])
    for p in ob.data.polygons:
        if p.normal.z < -0.9 and p.center.z > DECKZ - t - 1:
            p.material_index = len(ob.data.materials) - 1
    ob["control"] = "door_memory"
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
    wall = geo.prism("rearwall", [(202.5, 1.3), (211.9, 1.3), (212.9, 2.3), (FACE, 34), (FACE, 37.2), (213.8, 37.8), (209.0, 40.8), (202.5, 40.8)], "x", -w / 2 + 0.1, w / 2 - 0.1, s)
    geo.cut(wall, [geo.box("g", (12, 3.6, 17.4), (q * w / 2, 210.7, 19.4), None, 0) for q in (-1, 1)], s)
    for a, b, z0, z1 in (REAR, SLOT):
        for ob, y in ((tray, y1), (rim, BACK)):
            geo.cut(ob, [geo.box("r", (b - a, 24, z1 - z0 + 0.6), ((a + b) / 2, y, z0 - 0.3), None, 0)])
    # the frame has a window for each connector; the bars between them stand a little back
    a, b, z0, z1 = REAR
    geo.cut(wall, [geo.box("r", (b - a, 10, z1 - z0), ((a + b) / 2, 211.6 + 5, z0), None, 0)])
    geo.cut(wall, [geo.box("r", (q - p, 40, z1 - z0), ((p + q) / 2, 205, z0), None, 0) for p, q in (*WINDOWS, SLOT[:2])])
    # a row of narrow slots along the rear edge of the underside, wider ones below the expansion slot
    geo.cut(wall, [geo.box("s", (25.8, 1.9, 6), (-147 + 27.05 * i, 208.8, -1), None, 0) for i in range(8)], m["dark"])
    geo.cut(wall, [geo.box("s", (31.0, 3.4, 6), (86.6 + 32.3 * i, 208.2, -1), None, 0) for i in range(3)], m["dark"])
    geo.cut(rim, [geo.box("f", (24, 100, 40), (W / 2, 19.4, 6), None, 0)])
    geo.cut(tray, [geo.cylinder("reset", 1.1, -w / 2 - 3, -w / 2 + 2, "x", None, (-36, RIM - 5), 12)], m["dark"])
    out = [tray, lip, rim, wall]
    # deep screw holes from below in the round of the housing, two a side
    for q in (-1, 1):
        for y in (79, 194):
            geo.cut(rim, [geo.cylinder("s", 4.1, 14, 30, "z", None, (q * 171.0, y), 20)], m["dark"])
            out.append(geo.cylinder("rscrew", 3.2, 28, 30.5, "z", m["steel"], (q * 170.4, y), 14, 0.5))
    # each foot stands at one end of an oval pad that points to the sides and to the middle
    for x in (-140, 140):
        for y in (-56, 192):
            u, v = (1 if x > 0 else -1) * 0.707, 0.707 if y < 0 else -0.707
            out.append(geo.cylinder("foot", 4.4, 0, 2, "z", m["foot"], (x, y), 24))
            ends = [(x, y), (x + 9 * u, y + 9 * v)]
            a0 = math.atan2(v, u)
            pad = [(ends[k // 9][0] + 6.4 * math.cos(a), ends[k // 9][1] + 6.4 * math.sin(a)) for k in range(18) for a in (a0 + math.radians(90 + 22.5 * (k % 9) + 180 * (k // 9)),)]
            out.append(geo.prism("pad", pad, "z", 0.6, 1.4, s, 0.3, 1))
    # long slot below the wall of the expansion bay, a short one near the right edge
    geo.cut(tray, [geo.box("g", (3.8, 99, 1.9), (68.5, 143.5, 0.9), None, 0), geo.box("g", (2.6, 37, 1.9), (162.5, 141.5, 0.9), None, 0)], m["dark"])
    for x in (-143, 143):  # raised ribs in two rows
        out += [geo.box("urib", (19, 1.8, 0.6), (x, -23 + i * 5.2, 0.7), s, 0) for i in range(19)]
    out.append(geo.decal("d_type", 58, 26, (0.5, 67, 1.12), (1, 0, 0), (0, -1, 0), m["print"], arts["type"][0]))
    return out


def floppy(m):
    """Fascia of the 3.5 inch drive in the right side; built looking to +X with its centre at y, z 0."""
    s, x1 = m["shell"], 9.0

    def funnel(a, b):  # cutter between two rectangles (y half, z0, z1) at depth x
        (ya, a0, a1, xa), (yb, b0, b1, xb) = a, b
        return geo.hull("n", [(xa, -ya, a0), (xb, -yb, b0), (xb, yb, b0), (xa, ya, a0)], [(xa, -ya, a1), (xb, -yb, b1), (xb, yb, b1), (xa, ya, a1)], None)

    ob = geo.prism("ffront", geo.rrect(107.0, 29.6, 1.2, 2), "x", 0, x1, s, 1.5, 3)
    # a field with sloped sides round the slot, the slot, and the finger notch with its sloped floor
    geo.cut(ob, [funnel((48.6, 2.9, 9.6, x1 - 2.2), (51.4, -1.8, 13.8, x1 + 0.3))], s)
    geo.cut(ob, [geo.box("slot", (30, 94, 5.5), (x1 - 13, 0, 3.4), None, 0)], m["dark"])
    geo.cut(ob, [funnel((20.4, 0.2, 6.0, x1 - 6), (20.4, -6.0, 6.0, x1 + 0.3))], s)
    geo.cut(ob, [geo.box("deep", (20, 40.8, 5.6), (x1 - 15.6, 0, 0.3), None, 0)], m["dark"])
    # no lamp: the drive has no eject button either, so this is the hole that pushes a stuck diskette out
    hole = geo.cylinder("fhole", 1.5, x1 - 2, x1 + 0.1, "x", m["black"], (28.4, -4.7), 14)
    # the dust flap hangs from the upper edge and leaves a gap below it, through which one looks into the drive
    flap = geo.box("fflap", (1.0, 93, 3.4), (x1 - 6.4, 0, 5.1), m["disk"], 0.3, 1)
    flap["control"] = "flap_fd0"
    return [ob, hole, flap]


def cap(m, x, z, top, low, h, holes):
    """Black dust cover, screwed over a connector: wider on the side of its two holes."""
    y = PLATE + 6.6
    if top > low:  # parallel: the body tapers downwards and has a round ear at each upper corner
        half = [(top / 2 - 2.2, h / 2), (top / 2 - 0.65, h / 2 - 0.65), (top / 2, h / 2 - 2.2), (top / 2 - 0.65, h / 2 - 3.75), (top / 2 - 1.2, h / 2 - 4.3), (low / 2 + 0.5, -h / 2 + 1.4), (low / 2 - 1.2, -h / 2)]
        pts = [*half, *((-px, pz) for px, pz in reversed(half))]
    else:
        pts = ports.rounded([(top / 2, h / 2), (-top / 2, h / 2), (-low / 2, -h / 2), (low / 2, -h / 2)], 1.5, 3)
    ob = geo.prism("dustcap", [(x + px, z + pz) for px, pz in pts], "y", y - 1.6, y, m["cap"], 0.3, 1)
    q = max(top, low) / 2 - 2.0
    return [ob, *(geo.cylinder("caphole", 0.55, y - 0.4, y + 0.03, "y", m["zinc"], (x + k * q, z + holes), 8) for k in (-1, 1))]


def rear(m, arts):
    """Metal panel with the four connectors, the card in the expansion slot and the mains inlet."""
    a, b, z0, z1 = REAR
    y, x, z = PLATE, PORTX, PORTZ
    panel = geo.box("rpanel", (b - a + 6, 1.0, z1 - z0 + 5), ((a + b) / 2, y - 0.5, z0 - 2), m["zinc"], 0)
    p0, p1 = WINDOWS[2]
    geo.cut(panel, [geo.cylinder("h", 2.1, y - 4, y + 3, "y", None, (p0 + 1.6 + 5.25 * i, 28.6), 20) for i in range(7)])
    out = [panel, geo.box("fill_holes", (p1 - p0 + 6, 0.6, 6), ((p0 + p1) / 2, y - 4.5, 26), m["black"], 0)]
    # network: 15-way socket on the metal plate of its sliding lock
    out += ports.dsub(m, arts, 15, x["aui"], z, y + 0.6, "da15", posts=False)
    c = x["aui"] + 1.5
    out += [geo.box("lock", (43, 0.8, 13), (c, y + 0.4, z - 6.7), m["steel"], 0), geo.box("lockgap", (2.0, 0.3, 12.4), (c + 22.7, y + 0.15, z - 6.2), m["black"], 0)]
    ear = geo.prism("ear", geo.rrect(7.0, 11.2, 0.8, 2, c + 18.2, z), "y", y + 0.8, y + 3.2, m["steel"], 0.7, 2)
    geo.cut(ear, [geo.box("n", (3.0, 9, 3.4), (c + 15.0, y + 3, z - 1.7), None, 0)], m["dark"])
    hook = geo.prism("ear", geo.rrect(7.6, 11.2, 0.8, 2, c - 18.0, z), "y", y + 0.8, y + 2.0, m["steel"], 0.3, 1)
    geo.cut(hook, [geo.hull("n", [(c - 13, y - 1, z - 0.9), (c - 13, y - 1, z + 0.9), (c - 17, y - 1, z + 0.9), (c - 17, y - 1, z - 0.9)], [(c - 13, y + 5, z - 0.9), (c - 13, y + 5, z + 0.9), (c - 17, y + 5, z + 0.9), (c - 17, y + 5, z - 0.9)], None)], m["dark"])
    geo.cut(hook, [geo.cylinder("n", 2.0, y + 0.9, y + 5, "y", None, (c - 18.4, z), 20)], m["dark"])
    out += [ear, hook]
    # SCSI and parallel under black dust covers; above each the edge of the metal shell shows
    for n, w, top, low, k in (("scsi", 44, 46, 49, -2.6), ("par", 25, 32.5, 27.5, 2.4)):
        out.append(geo.prism("shell", ports.at(ports.dshape(w, 9.6), x[n], z + 0.5), "y", y - 0.5, y + 4.9, m["steel"], 0.4, 1))
        out += cap(m, x[n], z - 0.7, top, low, 9.2, k)
        for q in (-1, 1):
            out += ports.screw(m, arts, x[n] + q * (w / 2 + 3.6), z + 0.5, y, 2.0, 2.2)
    out += ports.dsub(m, arts, 9, x["ser"], z, y, "de9")
    # serial card in the expansion slot: 25-way socket on long posts, two screws and two free holes
    a, b, z0, z1 = SLOT
    mid = (a + b) / 2
    plate = geo.box("slotplate", (b - a - 1.4, 1.0, z1 - z0 + 5), (mid, y - 0.5, z0 - 2), m["zinc"], 0)
    geo.cut(plate, [geo.cylinder("h", 2.0, y - 4, y + 3, "y", None, (mid + q * 38.6, 17), 20) for q in (-1, 1)])
    out += [plate, geo.box("fill_slot", (b - a - 4, 0.6, 9), (mid, y - 4.5, 12.5), m["black"], 0)]
    out += [geo.box("slotedge", (1.0, 6.5, z1 - z0 + 2), (mid + q * ((b - a) / 2 - 0.9), y + 3, z0 - 1), m["zinc"], 0) for q in (-1, 1)]
    out += ports.dsub(m, arts, 25, mid, 20.3, y, "db25", posts=False)
    for q in (-1, 1):
        out.append(ports.standoff(m, mid + q * 23.5, 20.3, y, 7.0, 2.65))
        out += ports.screw(m, arts, mid + q * 38.6, 25.0, y, 2.9, 1.6)
    ix, iz = INLET
    body = geo.prism("fill_inlet", geo.rrect(31.4, 25.6, 1.2, 2, ix, iz), "y", BACK - 17, BACK + 1.0, m["dark"], 0.4, 1)
    geo.cut(body, [geo.prism("c", ports.at(ports.iec_outline(27, 19.8, 5.2, down=False), ix, iz), "y", BACK - 16, BACK + 3, None)], m["black"])
    pins = ports.blades(m, ix, iz, BACK - 1, down=False)
    for p in pins:  # the inlet sits on the power supply, which is not modelled
        p.name = "fill_pin"
    out += [body, *pins]
    out += [geo.cylinder("bump", 3.6, 208, 215.6, "y", m["foot"], (q * 163.5, 5.6), 24, 1.2) for q in (-1, 1)]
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
        geo.box("fill_ventbar", (1, 76, 0.9), (W / 2 - 3.2, 145, 41.2), m["foot"], 0),
        geo.box("fill_fan", (1, 84, 56), (-W / 2 + 7.5, 156.5, 34), k, 0),
    ]
