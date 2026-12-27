"""Amiga 500 case: top and bottom half, trapdoor, expansion cover, key wells, vents, labels.

Case frame: x from the middle, y = d - 165 where d is the distance from the front edge, z from
the desk. Sizes and their sources: a500.sources.md.
"""

import math

import geo
from commodore import rounded
from parts import mark

try:
    from mathutils import Matrix, Vector
except ImportError:
    Matrix = Vector = None

W, D, WALL = 474.0, 330.0, 2.5
SLOPE = 15.2
TS, CS, SS = (f(math.radians(SLOPE)) for f in (math.tan, math.cos, math.sin))
DECK = 61.3
U = 19.05
PART = [(330, 28.4), (159, 28.4), (150.7, 42.9), (0, 7.4)]  # parting line, rear to front


def on(x, s, h=0.0):
    """Point on the sloping key panel: s up the slope from the front nose, h above it."""
    return Vector((x, 6 + s * CS - h * SS - 165, 16.4 + s * SS + h * CS))


UP = (0, CS, SS)


def tilted(ob):
    ob.data.transform(Matrix.Translation(Vector((0, 6 - 165, 16.4))) @ Matrix.Rotation(math.radians(SLOPE), 4, "X"))
    return ob


def offset(pts, dist):
    """Closed polygon with edge i (point i to i+1) moved inwards by dist[i]; the points run clockwise."""
    n, lines, out = len(pts), [], []
    for i, p in enumerate(pts):
        a, b = Vector(p), Vector(pts[(i + 1) % n])
        e = (b - a).normalized()
        nrm = Vector((e.y, -e.x))
        lines.append((a + nrm * dist[i], e, nrm))
    for i in range(n):
        (p, e, m), (q, f, k) = lines[i - 1], lines[i]
        det = e.x * f.y - e.y * f.x
        if abs(det) < 0.02:
            v = Vector(pts[i]) + (m * dist[i - 1] + k * dist[i]) / 2
        else:
            v = p + e * (((q.x - p.x) * f.y - (q.y - p.y) * f.x) / det)
        out.append((v.x, v.y))
    return out


UPPER = [(0, 7.4), (0.1, 10), (1.2, 13.2), (3.3, 15.4), (6.5, 16.5), (177.4, 62.95), (179, 63.0), (181.8, 61.5), (183, DECK),
         (291.5, DECK), (293.2, 60.5), (296.4, 53.6), (315.6, 53.2), (319.6, 40.4), (328.2, 40), (330, 38.2)]  # fmt: skip
LOWER = [(330, 28.4), (330, 17.3), (321.5, 17.3), (314, 3), (312.5, 1.8), (29, 1.8), (9, 2.2), (3.6, 3.4), (0.9, 5.4), (0, 7.4)]


UPPER_IN = [(0, 7.4), (0.6, 11.5), (6.5, 16.5), (171.3, DECK), (293, DECK), (295, 53.6), (315.6, 53.2), (319.6, 40.2), (330, 40)]
LOWER_IN = [(330, 28.4), (330, 18), (321.5, 17.6), (313, 1.8), (14, 1.8), (2, 4.5), (0, 7.4)]  # plainer, for the hollows


def body(prof, back, walls, i, over, r=2.6):
    """Side profile run across the width, long edges rounded by r. `back` is the rest of the parting
    line, `walls` the number of edges that are outside faces, `i` the inset of the hollow, `over`
    how far the hollow runs past the parting line."""
    pts = [*prof, *back]
    rows = []
    for ins, adv in geo.edge_arc(r, 3):
        rows.append((W / 2 - i - adv, offset(pts, [i + ins if k < walls else -over for k in range(len(pts))])))
    rows = [(-x, p) for x, p in rows] + list(reversed(rows))
    return geo.loft("b", [[Vector((x, d - 165, z)) for d, z in p] for x, p in rows], None)


def side_cut(poly, z0, x0, z1, x1, s):
    """Cutter for what lies outside a wall leaning from x0 at z0 to x1 at z1, within a side polygon."""

    def lp(f):
        return [Vector((s * f(z), d - 165, z)) for d, z in poly]

    return geo.loft("c", [lp(lambda z: x0 + (x1 - x0) * (z - z0) / (z1 - z0)), lp(lambda z: W / 2 + 12)], None)


def upper_solid(i=0.0, over=0.0):
    prof = UPPER_IN if i else UPPER
    ob = body(prof, PART[:3], len(prof), i, over, 0.8 if i else 2.6)
    for s in (-1, 1):
        deck = [(176.2 - i, 70), (192 - i, 40 - i), (340, 40 - i), (340, 70)]
        geo.cut(ob, [side_cut(deck, 40, W / 2 - 4.5 - i, 61, W / 2 - 5.6 - i, s)])
        rear = [(289.2 - i, 71), (301.3 - i, 40 - i), (341, 40 - i), (341, 71)]
        geo.cut(ob, [side_cut(rear, 40, W / 2 - 8.6 - i, 58, W / 2 - 11 - i, s)])
    rear_corners(ob, i)
    return ob


def lower_solid(i=0.0, over=0.0):
    prof = LOWER_IN if i else LOWER
    ob = body(prof, [PART[2], PART[1]], len(prof) - 1, i, over, 0.8 if i else 2.6)
    for s in (-1, 1):
        t = [(4, -4), (4, -1.2 + i), (12, 1.0 + i), (152 - i * 0.4, 33.4 + i), (161.6 - i * 0.4, 17.6 + i), (341, 17.6 + i), (341, -4)]
        geo.cut(ob, [side_cut(t, 1.8, 221 - i, 33.4, 233.5 - i, s)])
    # the port panel stands back under the rear edge
    k = [(319 - i, 41), (315.6 - i, -3), (343, -3), (343, 41)]
    geo.cut(ob, [geo.prism("c", [(d - 165, z) for d, z in k], "x", -222 - i, 222 + i, None)])
    if i:  # the outside gets its corners after the bevel, see halves()
        rear_corners(ob, i)
    return ob


CORNER = 12.0  # the two rear corners in plan


def rear_corners(ob, i=0.0):
    """Large upright radius at both rear corners, the hollow following the outside."""
    r, x, y = CORNER - i, W / 2 - i, D - 165 - i
    for s in (-1, 1):
        arc = [(s * (x - r + r * math.sin(math.pi / 2 * k / 8)), y - r + r * math.cos(math.pi / 2 * k / 8)) for k in range(9)]
        pts = [(s * (x - r), y + 9), *arc[:1], *arc[1:], (s * (x + 9), y - r), (s * (x + 9), y + 9)]
        geo.cut(ob, [geo.prism("c", pts if s > 0 else list(reversed(pts)), "z", -5, 40.6, None)])


def round_ledge(ob, m, under=False):
    """One rounded edge all round, along both flanks, the corners and the rear: on top of the ledge behind the deck,
    or `under` the bottom half's overhang."""
    r = 2.6 if under else 2.2
    y1 = D - 165

    def lp(i, z):
        w, c = W / 2 - i, CORNER - i
        back = [(w - c + c * math.sin(math.pi / 2 * k / 8), y1 - CORNER + c * math.cos(math.pi / 2 * k / 8)) for k in range(9)]
        pts = [*back, (w, -20.0), (-w, -20.0), *((-x, y) for x, y in reversed(back))]
        return geo.xy(pts, z)

    if under:
        loops = [lp(r, 5), lp(r, 17.58), *[lp(i, 17.6 + a) for i, a in geo.edge_arc(r, 4)], lp(0, 40)]
    else:
        loops = [lp(0, 10), *[lp(i, 40 - a) for i, a in reversed(geo.edge_arc(r, 4))], lp(2.5, 40.02), lp(2.5, 60)]
    keep = geo.loft("k", loops, None)
    z0, tall = (14.0, 6.2) if under else (28.0, 12.4)
    tool = geo.box("t", (W + 10, D - 165 + 5 - 26.9, tall), (0, (26.9 + D - 165 + 5) / 2, z0), None, 0)
    geo.cut(tool, [keep])
    geo.cut(ob, [tool], m["case"])


def dress(obs, m):
    for x in obs:
        x.data.materials.clear()
        x.data.materials.append(m)
        for p in x.data.polygons:
            p.material_index = 0
    return obs


def halves(m):
    up, low = dress([upper_solid(), lower_solid()], m["case"])
    for ob in (up, low):  # the edges the side cuts left sharp
        geo.bevel(ob, 0.8, 1 if ob is low else 2, 40)
    round_ledge(up, m)
    rear_corners(low)
    round_ledge(low, m, True)
    hollow = upper_solid(WALL, 6)
    # the deck is thicker where the grooves run, or they would come out underneath
    geo.cut(hollow, [geo.box("k", (500, 68, 20), (0, 255 - 165, 53.8), None, 0)])
    geo.cut(up, [hollow], m["case"])
    geo.cut(low, [lower_solid(WALL, 6)], m["case"])
    band = [(-6, 7.4 - 1.42), (150.7, 42.9), (159, 28.4), (340, 28.4)]
    pts = [(d, z - 0.36) for d, z in band] + [(d, z + 0.36) for d, z in reversed(band)]
    for ob in (up, low):  # the parting gap
        geo.cut(ob, [geo.prism("gap", [(d - 165, z) for d, z in pts], "x", -250, 250, None)], m["seam"])
    return up, low


def core(m):
    """Black block inside the walls: slots and gaps show darkness, not the far wall."""
    p = [(45, 8), (45, 16.5), (160, 47.7), (288, 49), (288, 8)]
    lips = [geo.box("fill_lip", (1.6, 34, 5), (s * 233.6, 303 - 165, 25.6), m["seam"], 0) for s in (-1, 1)]  # behind the parting gap
    for s in (-1, 1):  # and round the rear corners
        arc = [(s * (225 + 10.3 * math.sin(math.pi / 2 * k / 6)), 318 - 165 + 10.3 * math.cos(math.pi / 2 * k / 6)) for k in range(7)]
        lips.append(geo.prism("fill_lip", [(s * 222.5, 150), (s * 222.5, 163.3), *arc, (s * 235.3, 150)], "z", 25.6, 30.6, m["seam"]))
    return [geo.prism("fill_core", [(d - 165, z) for d, z in p], "x", -211, 211, m["void"]), *lips]


# --- key wells ---------------------------------------------------------------

X0, ROW0, FROW = -224.9, 108.0, 137.7
XF1, XF6, XDEL, XPAD = -196.8, -67.3, 81.0, 149.2


def wells(up, m):
    g = 2.1
    h = U / 2 + g
    r = [ROW0 - i * U for i in range(5)]

    def rect(x, w, s0, s1):
        return [(x - g, s0 - h), (x + w * U + g, s0 - h), (x + w * U + g, s1 + h), (x - g, s1 + h)]

    l0, l1, l2, l3 = X0 - g, X0 + 0.75 * U - g, X0 + 14.75 * U + g, X0 + 15.5 * U + g
    main = [(l0, r[0] + h), (l0, r[3] - h), (l1, r[3] - h), (l1, r[4] - h), (l2, r[4] - h), (l2, r[3] - h), (l3, r[3] - h), (l3, r[0] + h)]
    a = XDEL
    arrows = [(a - g, r[3] - h), (a + 3 * U + g, r[3] - h), (a + 3 * U + g, r[3] + h), (a + 2 * U + g, r[3] + h),
              (a + 2 * U + g, r[2] + h), (a + U - g, r[2] + h), (a + U - g, r[3] + h), (a - g, r[3] + h)]  # fmt: skip
    polys = [main, arrows, rect(X0, 1, FROW, FROW), rect(XF1, 6.25, FROW, FROW), rect(XF6, 6.25, FROW, FROW),
             rect(XDEL, 3, r[0], r[0]), rect(XPAD, 4, r[4], r[0])]  # fmt: skip
    for p in polys:
        geo.cut(up, [tilted(geo.prism("w", p, "z", -7, 9, None))], m["case"])


# --- deck: grooves, slots, comb, lettering --------------------------------------

A = [(111.3, 191), (111.3, 191.6), (113.8, 192.8), (115.4, 194.4), (127.2, 211.8), (128.4, 212.6), (129.7, 212.4), (130.9, 195),
     (131.6, 193.1), (133.6, 192), (133.6, 191), (123.4, 191), (123.4, 191.6), (125.4, 192.5), (126.1, 193.8), (126.1, 197.2),
     (125.4, 197.8), (118.9, 197.8), (117, 194.8), (117, 193), (119.4, 191.8), (119.4, 191)]  # fmt: skip
HOLE = [(120.9, 199.3), (125.6, 199.3), (125.9, 205.6), (125.2, 205.8)]
M = [(134.2, 191), (134.2, 191.8), (136.9, 192.8), (138.1, 194.6), (142.7, 208.8), (142.2, 210.4), (140.6, 211), (140.6, 211.8),
     (148.2, 211.8), (148.6, 210.8), (149.3, 198.6), (149.8, 198.6), (157.5, 211.0), (158.8, 212), (165.4, 212), (165.4, 211.2),
     (163.3, 209.8), (159.2, 193.6), (161.5, 192), (161.5, 191), (150.9, 191), (150.9, 191.7), (153.6, 192.9), (156.7, 205.6),
     (155.8, 205.6), (146.2, 191.4), (145.0, 191.2), (144.6, 192.4), (143.6, 205.4), (142.8, 205.6), (139.3, 195.4), (139.5, 193),
     (142, 192), (142, 191)]  # fmt: skip
I_ = [(162.2, 191), (162.2, 191.7), (164.8, 193), (169.8, 209), (169.6, 210.4), (168.2, 211), (168.2, 212), (178.2, 212), (178.2, 211.2),
      (175.3, 209.8), (170.7, 193.8), (170.9, 192.7), (173.2, 191.7), (173.2, 191)]  # fmt: skip
G = [(197.7, 211.5), (196, 212.4), (193, 212.8), (189, 212.4), (184.5, 210.8), (180.5, 208), (177, 204), (175.2, 199.5), (175.2, 196),
     (176.8, 193.2), (180, 191.2), (184, 190.4), (189, 190.6), (192.6, 191.6), (194.8, 198.6), (195.9, 200), (197.6, 200.4), (197.6, 201.1),
     (187.4, 201.1), (187.4, 200.4), (188.6, 199.7), (189, 198), (187.9, 193.4), (187.2, 192.1), (185.8, 191.7), (183.5, 192.2),
     (181.5, 194.4), (180.6, 197.5), (181, 201.5), (183, 206), (186, 209.2), (189.5, 211), (192.8, 211.4), (194.6, 210.8), (195.3, 209.4),
     (195.2, 207), (196.4, 207)]  # fmt: skip
LETTERS = [A, M, I_, G, [(x + 83.5, y) for x, y in A]]
WEBS = [(-222.9, -197.8), (-193.9, -167.0), (-163.1, -135.0), (-131.1, -103.1), (-99.2, -71.4), (-67.5, -39.6), (-35.7, -7.9), (-4.0, 26.6), (30.5, 62.0)]


def deck(up, m):
    parts = []
    ys = [230.1 + 6.24 * i - 165 for i in range(9)]
    geo.cut(up, [geo.box("g", (468.7, 2.7, 12), (218.7 - 234.35, y, DECK - 4.7), None, 0) for y in ys], m["rib"])
    parts.append(geo.box("fill_grille", (26, 56, 0.8), (-216.5, 252 - 165, 49.2), m["void"], 0))
    slots = [geo.box("s", (b - a, 1.9, 9), ((a + b) / 2, y, DECK - 11), None, 0) for y in ys[:8] for a, b in WEBS]
    geo.cut(up, slots, m["void"])
    for p in LETTERS:
        geo.cut(up, [geo.prism("l", [(x, y - 165) for x, y in p], "z", DECK - 1.0, DECK + 3, None)], m["case"])
    for dx in (0, 83.5):
        parts.append(geo.prism("isle", [(x + dx, y - 165) for x, y in HOLE], "z", DECK - 1.5, DECK, m["case"]))
    comb = [(293.6, 57.4), (294.4, 58.2), (319, 57.8), (320, 57.0), (324.4, 39.8), (319, 39.6), (314.8, 52.8), (293.6, 53)]
    for i in range(72):
        x = -224.55 + i * 449.1 / 71
        parts.append(geo.prism("tooth", [(d - 165, z) for d, z in comb], "x", x - 1.45, x + 1.45, m["case"]))
    # closed end of the comb: a panel a little lower and shorter than the last rib, its rear edge parallel to the rib's
    prof = [(292.5, 39.6), (292.5, 56.4), (316.6, 56.0), (317.6, 55.2), (321.6, 39.6)]
    for s in (-1, 1):
        lo = [[Vector((s * 223.0, d - 165, z)) for d, z in prof]]
        for a, b in ((0.8, 0.0), (0.25, 0.25), (0.0, 0.8)):  # rounded round its outer face
            lo.append([Vector((s * (228.9 - (z - 40) * 0.05 - a), d - 165 - b * (d > 300), z - b * (z > 50))) for d, z in prof])
        parts.append(geo.loft("endpanel", lo, m["case"]))
    return parts


def upper_details(up, m, arts):
    p = []
    geo.cut(up, [tilted(geo.box("seam", (W + 10, 0.9, 6), (0, 149.4, -0.9), None, 0))], m["groove"])
    for s, name, bar in ((142.3, "PWR", "ledpower"), (134.0, "DRV", "leddrive")):
        geo.cut(up, [tilted(geo.box("led", (16.5, 2.4, 9), (209.4, s, -6), None, 0))], m["ledslot"])
        # it fills the slot from below, and goes to the bottom half: see `computer` in a500.py
        p.append(tilted(geo.box(bar, (17.5, 3.4, 2), (209.4, s, -2.9), m["dim"], 0)))
        w = 3.95 * arts[name][1]
        p.append(mark(m, arts, name, 3.95, on(199.6 - w / 2, s - 0.1, 0.06), (1, 0, 0), UP))
    geo.cut(up, [tilted(geo.prism("seat", geo.rrect(15.8, 15.6, 1.1, 2, 210.1, 163.6), "z", -0.5, 3, None))], m["groove"])
    p.append(rounded(m, arts, "bcase", 15.4, 15.2, 0.9, on(210.1, 163.6, -0.12), (1, 0, 0), UP))
    return p


# --- floppy drive opening and eject button, right side ----------------------------


def floppy(up, low, m):
    x = W / 2
    geo.cut(up, [geo.box("f", (30, 96, 5.1), (x, 240 - 165, 40.1), None, 0)], m["void"])
    geo.cut(up, [geo.box("f", (13, 34, 40), (x - 2.2, 240 - 165, 44.6), None, 0)], m["case"])
    geo.cut(up, [geo.box("f", (4, 29, 12), (x, 241 - 165, 31.8), None, 0)], m["case"])
    geo.cut(up, [geo.box("f", (30, 29, 3.2), (x, 241 - 165, 37.4), None, 0)], m["void"])
    for ob in (up, low):
        geo.cut(ob, [geo.box("b", (30, 17.4, 7.6), (x, 281.5 - 165, 25.8), None, 0)], m["void"])
    btn = geo.box("eject", (9, 16.4, 6.6), (x - 3.2, 281.5 - 165, 26.3), m["case"], 1.0, 2)
    thumb = geo.box("thumb", (2.6, 37, 15.6), (x - 9.8, 240 - 165, 45), m["case"], 0)  # the finger recess has its own wall
    cheeks = [geo.box("thumb", (5, 1.5, 15.6), (x - 8.5, 240 + s * 17.73 - 165, 45), m["case"], 0) for s in (-1, 1)]
    return [btn], [thumb, *cheeks], [geo.box("fill_drive", (4, 108, 10.6), (x - 12, 240 - 165, 36.6), m["void"], 0)]


# --- bottom half --------------------------------------------------------------


def bottom(low, m, arts):
    """All that is cut into or fixed under the bottom half: (parts, trapdoor, expansion cover, fills)."""
    p, fills, slots = [], [], []
    rear = ((116.6, 175.0, 10), (40.9, 97.4, 10), (-13.4, 21.0, 7), (-110.2, -54.4, 10), (-185.6, -129.2, 10))
    front = ((-34.5, -9.6, 5), (-110.5, -55.0, 10), (-187.7, -130.7, 10))
    for rows, d, ln in ((rear, 256.5, 35), (front, 94.3, 36.5)):
        for x0, x1, n in rows:
            slots += [(x0 + 1.2 + i * (x1 - x0 - 2.4) / (n - 1), d, ln) for i in range(n)]
    slots += [(-20 - i * 6.2, 247, 16) for i in range(3)]
    geo.cut(low, [geo.prism("v", geo.rrect(2.4, ln, 1.1, 1, x, d - 165), "z", -1, 8, None) for x, d, ln in slots], m["void"])
    screws = [(209.8, 10.3), (-7.2, 10.7), (-212, 10.3)]
    geo.cut(low, [geo.cylinder("h", 5.6, -1, 3.4, "z", None, (x, d - 165), 16) for x, d in screws], m["case"])
    for x, d in [*screws, (120.3, 290), (120.7, 193.4)]:
        z = 3.2 if d < 20 else 1.6
        p.append(geo.cylinder("screw", 3.0, z - 0.8, z + 1, "z", m["steel"], (x, d - 165), 10))
        for q in ((3.4, 0.7), (0.7, 3.4)):
            p.append(geo.box("cross", (*q, 0.1), (x, d - 165, z - 0.88), m["void"], 0))
    small = [(192.8, 291.8, 3), (143.7, 203.6, 2.2), (-32.8, 282.7, 2.4), (-55.2, 197.9, 2.4), (-212, 296.9, 2)]
    geo.cut(low, [geo.cylinder("h", r, -1, 8, "z", None, (x, d - 165), 10) for x, d, r in small], m["void"])
    geo.cut(low, [geo.box("h", (7.5, 4, 9), (-119.5, 54 - 165, -1), None, 0)], m["void"])
    clips = (122.2, 50, -52, -124)
    geo.cut(low, [geo.box("c", (11.5, 14, 9), (x, 19.5 - 165, -1), None, 0) for x in clips], m["void"])
    fills += [geo.box("fill_clip", (11, 9, 0.6), (x, 22 - 165, 4.6), m["steel"], 0) for x in clips]
    for x, d in ((182.7, 305), (-194.8, 305), (186, 30.2), (-198.3, 30)):
        p.append(geo.cylinder("foot", 6.4, 0, 2.4, "z", m["case"], (x, d - 165), 14))
    p.append(mark(m | {"decal": m["flat"]}, arts, "under", 34, (-7.2, 176.6 - 165, 1.72), (-1, 0, 0), (0, 1, 0)))
    x0, x1, d0, d1 = 1.8, 186.5, 50.0, 149.6
    cx, cy = (x0 + x1) / 2, (d0 + d1) / 2 - 165
    geo.cut(low, [geo.box("t", (x1 - x0, d1 - d0, 12), (cx, cy, -1), None, 0)], m["case"])
    door = [geo.box("door", (x1 - x0 - 0.8, d1 - d0 - 0.8, 2.4), (cx, cy, 1.8), m["case"], 0.3, 1)]
    geo.cut(door[0], [geo.box("t", (4, 19, 12), (184, 100 - 165, -1), None, 0)], m["void"])
    door.append(geo.box("latch", (2.4, 17.6, 1.8), (184.2, 100 - 165, 2.2), m["case"], 0.3, 1))
    # expansion port cover: it folds round the lower edge
    d0, d1 = 84.0, 221.0
    cy, half = (d0 + d1) / 2 - 165, (d1 - d0 - 0.8) / 2
    geo.cut(low, [geo.box("e", (40, d1 - d0, 18.8), (-229, cy, -1.6), None, 0)], m["case"])
    prof = [(-226.9, 16.8), (-221.0, 1.8), (-209.4, 1.8), (-209.4, 4.3), (-219.2, 4.3), (-224.1, 16.8)]
    cover = [geo.prism("cover", prof, "y", cy - half, cy + half, m["case"])]
    fills.append(geo.box("fill_edge", (6, 112, 9), (-217, cy, 6.4), m["void"], 0))
    return p, door, cover, fills


def rim(m, up):
    """The bottom half's rear edge stands up into a step of the top half, over the ports."""
    geo.cut(up, [geo.box("r", (453, 20, 14), (0, 335 - 165, 21.6), None, 0)], m["case"])
    # one moulding: a bar with rounded edges that turns down at both ends to the bottom half
    out = [(-226.2, 28.2), (-226.2, 34.2), (-225.2, 35.2), (225.2, 35.2), (226.2, 34.2), (226.2, 28.2),
           (222.8, 28.2), (222.8, 30.4), (221.4, 31.7), (-221.4, 31.7), (-222.8, 30.4), (-222.8, 28.2)]  # fmt: skip
    bar = geo.prism("rim", out, "y", 318.6 - 165, 330 - 165, m["case"], 0.5, 2)
    behind = [(316.4, 26), (319.2, 26), (319.2, 34.8), (316.4, 34.8)]
    p = [geo.cylinder("screw", 2.5, 30.6, 32, "z", m["steel"], (x, 325.6 - 165), 8) for x in (182, -7.8, -195)]  # under the lip
    return [bar, *p, geo.prism("rim", [(d - 165, z) for d, z in behind], "x", -226.4, 226.4, m["case"])]


__all__ = ["UP", "bottom", "core", "deck", "floppy", "halves", "on", "rim", "tilted", "upper_details", "wells"]
