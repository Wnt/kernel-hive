"""Alto II control cabinet: welded shell on ball-caster skids, louvred front panel, rear cover, connector chassis.

Cabinet frame: x to the viewer's right from the middle, y back from the front face, z up from the bottom sheet.
"""

import math

import geo
import pipeline as pl
from parts import mark

W, H, D = 501.7, 551.0, 638.0
LIP, SHEET = 6.8, 2.0
SKID, FLOOR = 48.0, -17.0
LEFT = (-1, 0, 0)  # reading direction seen from behind
COLS = [k * 64.6 for k in (-2.5, -1.5, -0.5, 0.5, 1.5, 2.5)]
ROWS = [336 - 25.8 * k for k in range(13)]


def materials(a):
    g = {"grain": a}
    return {
        "case": pl.material("case", "#c5bba7", 0.6, normal=0.8, **g),  # paint of the steel cabinet
        "cream": pl.material("cream", "#dcd1b6", 0.6, normal=0.8, **g),  # display, keyboard, keyset: lighter and yellower
        "black": pl.material("black", "#1c1b1b", 0.55, normal=0.8, **g),
        "void": pl.material("void", "#040404", 1.0),
        "smoke": pl.material("smoke", "#0b0a0b", 0.13),
        "alu": pl.material("alu", "#b9b5ab", 0.42, 0.75),
        "steel": pl.material("steel", "#c4c0b4", 0.3, 0.9),
        "chrome": pl.material("chrome", "#c9c7c0", 0.16, 0.95),
        "chromate": pl.material("chromate", "#d2c08c", 0.42, 0.1),
        "bits": pl.material("bits", "#ffffff", 0.4, tex=f"{a}/alto_swatch.png"),
        "key": pl.material("key", "#ffffff", 0.42, tex=f"{a}/alto_keys.png"),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/alto_decals.png", blend=True),
        "screen": pl.material("screen", "#1d2422", 0.12),
        "tube": pl.material("tube", "#262d2a", 0.14),
    }


def tint(m, arts, name, *parts):
    """Give whole parts one plain colour of the shared swatch material."""
    uv = arts["swatch"][name]
    for ob in parts:
        ob.data.materials.clear()
        ob.data.materials.append(m["bits"])
        lay = pl.layer(ob.data, "art").data
        for lp in lay:
            lp.uv = uv
        for p in ob.data.polygons:
            p.material_index = 0
    return list(parts)


def turned(name, rings, at, mat, n=20, axis="z"):
    """Turned part: (radius, height) rings round a vertical line, or along y with axis='y'."""
    c = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
    x, y, z = at
    if axis == "z":
        loops = [[geo.Vector((x + r * a, y + r * b, z + h)) for a, b in c] for r, h in rings]
    else:
        loops = [[geo.Vector((x + r * a, y + h, z + r * b)) for a, b in c] for r, h in rings]
    return geo.loft(name, loops, mat)


def screw(m, arts, x, z, y, r=4.2, side=1, kind="cross", mat="steel"):
    """Domed screw head on a wall that faces along y; side 1 = rear, -1 = front."""
    head = turned("screw", [(r, 0), (r, side * 0.9), (r * 0.72, side * 1.9), (r * 0.3, side * 2.2)], (x, y, z), m[mat], 14, "y")
    return [head, mark(m, arts, kind, r * 1.9, (x, y + side * 2.35, z), (-side, 0, 0))]


def slots(cols, rows, y0, y1, w=51.0, h=12.0):
    return [geo.prism("s", geo.rrect(w, h, h / 2 - 0.05, 3, x, z), "y", y0, y1, None) for x in cols for z in rows]


def grip(m, wall, s):
    """Sunk grip in one side: raised bead round a nearly square opening, sloping frame, pocket, finger strip along the top."""
    c, y, z, w, h = m["case"], 318.5, 355.0, 227.0, 72.0

    def ring(out, d, r, low=0.0):
        """Outline `out` mm outside the opening, d mm inside the wall's face; `low` lifts its lower edge."""
        a = geo.rrect(w + 2 * out, h + 2 * out - low, r, 2, y, z + low / 2)
        return [geo.Vector((s * (W / 2 - d), p, q)) for p, q in (a if s > 0 else a[::-1])]

    geo.cut(wall, [geo.prism("s", geo.rrect(w, h, 2.5, 3, y, z), "x", s * (W / 2 - 9), s * (W / 2 + 9), None)], c)
    bead = geo.loft("gripbead", [ring(3.4, 0.3, 5.5), ring(2.6, -1.1, 5.0), ring(0.8, -1.1, 3.2), ring(0.1, 2.4, 2.5)], c, cap0=False, cap1=False)
    tray = geo.loft("grip", [ring(0.3, 2.0, 2.5), ring(-10.5, 5.5, 1.0, 2.0), ring(-13.0, 8.0, 1.0, 3.0), ring(-13.0, 16.0, 1.0, 3.0)], c, cap0=False)
    x = [s * (W / 2 - d) for d in (2.6, 3.6, 5.0, 14.0)]
    strip = geo.prism("gripstrip", [(x[0], z + h / 2 + 0.3), (x[1], z + h / 2 - 11), (x[2], z + h / 2 - 22), (x[3], z + h / 2 - 22), (x[3], z + h / 2 + 0.3)], "y", y - w / 2 + 11, y + w / 2 - 11, c)
    return [bead, tray, strip]


def shell(m):
    c = m["case"]
    ob = geo.box("shell", (W, D, H), (0, D / 2, 0), c, 2.6, 3)
    geo.cut(ob, [geo.box("s", (W - 2 * LIP, D + 60, H - 2 * LIP), (0, D / 2, LIP), None, 0)], c)
    geo.cut(ob, [geo.box("s", (W - 2 * SHEET, D - 40, H - 2 * SHEET), (0, D / 2, SHEET), None, 0)], c)
    # joints of the top plate and of the side sheets
    j, front, rear, low, high = 0.8, 46, 600, 10, H - 12
    for x in (-239.6, 239.6):
        geo.cut(ob, [geo.box("s", (j, rear - front, 4), (x, (front + rear) / 2, H - 0.9), None, 0)], m["black"])
    for y in (front, rear):
        geo.cut(ob, [geo.box("s", (W + 20, j, 4), (0, y, H - 0.9), None, 0)], m["black"])
    for s in (-1, 1):  # each side sheet is let into a frame: a joint on all four sides
        x = s * (W / 2 + 1.1)
        for y in (front, rear):
            geo.cut(ob, [geo.box("s", (4, j, high - low), (x, y, low), None, 0)], m["black"])
        for z in (low, high):
            geo.cut(ob, [geo.box("s", (4, rear - front, j), (x, (front + rear) / 2, z - j / 2), None, 0)], m["black"])
    parts = [ob]
    for s in (-1, 1):
        parts += grip(m, ob, s)
    return parts


def caster(m, x, y, s):
    """Hooded ball caster: chromed ball with its band; its top and stem are hidden under the sheet."""
    r = 29.0
    c = geo.Vector((x, y, FLOOR + r))
    rings = []
    for deg in (-88, -76, -64, -52, -40, -28, -16, -3, -2.9, 2.9, 3, 16, 28, 40, 52, 64, 76, 88):
        t = math.radians(deg)
        k = r - (1.4 if abs(deg) < 2.95 else 0)
        rings.append((k * math.cos(t), k * math.sin(t)))
    ball = turned("caps_ball", rings, c, m["chrome"], 29)
    geo.move(ball, rot=(0, 52 * s, 0), about=c)
    return [ball, geo.cylinder("stem", 8, FLOOR + 2 * r - 3, SKID - 2, "z", m["steel"], (x, y), 12, 0)]


def skid_profile():
    """Section of one side sheet, right-hand side: flat wing, soft bend down, small bend under the cabinet."""

    def arc(cx, cz, r, a0, a1, n):
        return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

    upper = [(350, SKID), *arc(281, SKID - 20, 20, 90, 170, 6), *arc(248.6, 6.5, 6.4, -10, -90, 4), (190, 0.1)]
    lower = [(190, -2.9), *arc(248.6, 6.5, 9.4, -90, -10, 4), *arc(281, SKID - 20, 17, 170, 90, 6), (350, SKID - 3)]
    return upper + lower


def skids(m, arts):
    """One bent sheet a side: straight front edge from the cabinet out to a small corner, a caster under each corner."""
    c, parts, r = m["case"], [], 13.0
    for s in (-1, 1):
        ob = geo.prism("skid", [(s * x, z) for x, z in skid_profile()], "y", 6, 627, c)
        for y, d in ((6, 1), (627, -1)):
            arc = [(350 - r + r * math.sin(math.pi / 2 * i / 6), y + d * (r - r * math.cos(math.pi / 2 * i / 6))) for i in range(7)]
            geo.cut(ob, [geo.prism("s", [(s * p, q) for p, q in [(352, y - 2 * d), (350 - r, y - 2 * d), *arc, (352, y + d * r)]], "z", 30, 60, None)], c)
        parts.append(ob)
        for y in (29, 604):
            parts += caster(m, s * 310, y, s)
    return parts


def thin(ob, y, m, box):
    """Leave out the inner face of a slotted wall and close it with the plain dark sheet that lies there."""
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(ob.data)
    side = 1 if box[1] > y else -1
    gone = [f for f in bm.faces if f.normal.y * side > 0.99 and abs(f.calc_center_median().y - y) < 0.05]
    bmesh.ops.delete(bm, geom=gone, context="FACES")
    bm.to_mesh(ob.data)
    bm.free()
    (w, z0, z1), back = box[0], box[1]
    return geo.box("backsheet", (w, 0.6, z1 - z0), (0, back, z0), m["black"], 0)


def front_panel(m, arts):
    """Folded sheet box with 78 slots, expanded metal behind them, a sheet-metal catch at each side."""
    c = m["case"]
    w, z0, z1, y = 486.0, 4.0, 362.0, -38.0
    ob = geo.box("louvre", (w, 37.4, z1 - z0), (0, y + 18.7, z0), c, 3.0, 3)
    geo.cut(ob, [geo.box("s", (w - 3, 60, z1 - z0 - 3), (0, y + 31.5, z0 + 1.5), None, 0)], c)
    geo.cut(ob, slots(COLS, ROWS, y - 5, y + 8), c)
    for s in (-1, 1):
        geo.cut(ob, [geo.box("s", (24, 24, 43), (s * 226, y + 9, 159), None, 0)], c)
    parts = [ob, thin(ob, y + 1.5, m, ((w - 2, z0 + 1, z1 - 1), y + 3.9))]
    for s in (-1, 1):  # catch: flat plate, a raised edge down both long sides, set in from the edge of the panel
        parts.append(geo.box("catch", (25, 1.4, 44), (s * 226, y + 1.4, 158.5), m["alu"], 0))
        parts += [geo.box("catchbar", (2.6, 3.2, 43), (s * 226 + d, y + 0.6, 159), m["alu"], 0.6, 1) for d in (-10.7, 10.7)]
    for s in (-1, 1):  # two screws in each folded side
        for z in (80, 265):
            head = turned("screw", [(4.2, 0), (4.2, 0.9), (2.4, 2.1)], (0, 0, 0), m["steel"], 12, "y")
            parts.append(geo.move(head, (s * w / 2, y / 2, z), (0, 0, -90 * s)))
    for x in COLS:
        for z in ROWS:
            parts.append(mark(m, arts, "mesh", 15.0, (x, y + 3.2, z)))
    return parts


def rear_cover(m, arts):
    """Flat cover with one row of slots at the top and two at the bottom, six screws."""
    c = m["case"]
    ob = geo.box("rearcover", (486, 8, 404), (0, D + 4, 136), c, 1.8, 2)
    geo.cut(ob, [geo.box("s", (483, 20, 401), (0, D - 3.6, 137.5), None, 0)], c)
    cols = [63.3 * k for k in range(-3, 4)]
    geo.cut(ob, slots(cols, (512, 183, 158), D - 4, D + 20), c)
    parts = [ob, thin(ob, D + 6.4, m, ((481, 139, 536), D + 4.0))]
    for x in cols:
        for z in (512, 183, 158):
            parts.append(mark(m, arts, "mesh", 15.0, (x, D + 4.6, z), LEFT))
    for x, z in ((234, 488), (234, 189), (-234, 488), (-234, 189)):
        parts += screw(m, arts, x, z, D + 7.8)
    return parts


# --- connector chassis -------------------------------------------------------------

DX, CORD = -39.0, (-36.5, 30.0)
DROWS = {"J1": 118.0, "J2": 102.0, "J3": 86.0, "J4": 70.0}
J5 = 51.5
PY = 622.0  # rear face of the connector plate
CHASSIS = 424.0  # width of the chassis it closes: narrower than the opening, held by a bracket at each side


def rear_rack(m, arts, fine=False):
    """Rear mounting rails with their round holes, and the yellow bracket at each side that holds the chassis. The closed
    model, near its triangle limit, has every second hole and plain brackets; the one that opens is `fine`."""
    out = [geo.box("rail", (15, 1.6, 526), (s * 236, 630, 12), m["case"], 0) for s in (-1, 1)]
    out += [mark(m, arts, "hole", 7, (s * 238, 630.95, 30 + 15.88 * k), LEFT) for s in (-1, 1) for k in range(0, 32, 1 if fine else 2)]
    for s in (-1, 1):
        ear = geo.box("rearbracket", (50, 1.6, 48), (s * 219, 632, 60), m["chromate"], 0)
        out.append(ear)
        if not fine:
            continue
        geo.cut(ear, [geo.prism("s", geo.rrect(13, 5.6, 2.7, 3, s * 205, z), "y", 625, 640, None) for z in (70, 98)], m["chromate"])
        for z in (68, 100):
            out += screw(m, arts, s * 236, z, 632.9, 4.4)
    return out


def dsub(m, arts, x, z, y, w, face, h=8.4, flange=None, lock=True, shell="steel", plate=None):
    """D connector on a wall that faces the rear: flange, shell standing out, contact face, two posts."""
    f = flange or w + 14
    d = 1.4
    pts = [(x - w / 2, z + h / 2), (x + w / 2, z + h / 2), (x + w / 2 - d, z - h / 2), (x - w / 2 + d, z - h / 2)]
    parts = [geo.box("dflange", (f, 1.0, h + 4.0), (x, y + 0.5, z - h / 2 - 2.0), m[plate or shell], 0.4, 1)]
    ob = geo.prism("dshell", pts, "y", y, y + 6.0, m[shell])
    geo.bevel(ob, 1.6, 2, 40)
    geo.cut(ob, [geo.prism("s", [(x + (a - x) * (1 - 1.6 / w), z + (b - z) * (1 - 1.6 / h)) for a, b in pts], "y", y + 4.9, y + 9, None)], m[shell])
    parts.append(ob)
    parts.append(mark(m, arts, face, h - 1.3, (x, y + 5.05, z), LEFT))
    for s in (-1, 1) if lock else ():
        parts.append(geo.cylinder("post", 2.5, y, y + 5, "y", m["steel"], (x + s * (f / 2 - 3.2), z), 6, 0.3))
    return parts


def chassis(m, arts):
    g = m["chromate"]
    back = geo.box("chassis", (CHASSIS, 1.6, 124), (0, PY - 3.0, 11), g, 0)
    plate = geo.box("portplate", (197, 2.0, 124.5), (0.6, PY - 1.0, 11), g, 0.4, 1)
    x6, x7 = 39.6, 39.4
    notch = [(x6 - 7.4, 140), (x6 - 7.4, 114), *[(x6 - 7.4 * math.cos(math.pi * i / 8), 114 - 7.4 * math.sin(math.pi * i / 8)) for i in range(1, 8)], (x6 + 7.4, 114), (x6 + 7.4, 140)]

    def dee(x, z, w, h):
        return [(x - w / 2, z + h / 2), (x + w / 2, z + h / 2), (x + w / 2 - 1.8, z - h / 2), (x - w / 2 + 1.8, z - h / 2)]

    holes = [notch, dee(x6, 71, 41, 11.4), dee(x7, 53, 55, 13)]
    holes += [geo.rrect(3.4, 3.4, 1.69, 3, x, z) for x, z in ((x6 - 24, 71), (x6 + 24, 71), (x7 - 31, 53), (x7 + 31, 53), (55.7, 98), (42.7, 98))]
    for ob in (plate, back):
        geo.cut(ob, [geo.prism("s", h, "y", PY - 12, PY + 9, None) for h in holes], g)
    parts = [back, plate]
    for n, z in DROWS.items():
        parts += dsub(m, arts, DX, z, PY, 38.9, "d25", 8.4, 53, True, "steel", "chromate")
        parts.append(mark(m, arts, "t_" + n, 13.6, (DX - 35.5 - 6.8 * arts["t_" + n][1], PY + 0.15, z - 0.8), LEFT))
    parts += dsub(m, arts, DX, J5, PY, 52.6, "d50", 10.4, 67, True, "steel", "chromate")
    parts.append(mark(m, arts, "t_J5", 13.6, (DX - 38 - 6.8 * arts["t_J5"][1], PY + 0.15, J5 - 1), LEFT))
    for n, x, z in (("t_J6", x6 + 28.5, 69), ("t_J7", x7 + 35.5, 50)):
        parts.append(mark(m, arts, n, 15.2, (x + 7.6 * arts[n][1], PY + 0.15, z), LEFT))
    for x, z in ((88.5, 106), (87.5, 33), (-86, 31), (-84.5, 128)):
        parts += screw(m, arts, x, z, PY, 4.6)
    cx, cz = CORD
    grom = geo.prism("grommet", geo.rrect(17.5, 25, 8.7, 6, cx, cz), "y", PY, PY + 7, m["black"])
    geo.bevel(grom, 1.6, 2, 40)
    parts += tint(m, arts, "rubber", grom)
    return parts


def fills(m):
    """Black stand-ins for the card cage and the supply."""
    v = m["void"]
    return [geo.box("fill_front", (484, 3, 392), (0, 6, 8), v, 0), geo.box("fill_rear", (484, 3, 396), (0, 634, 141), v, 0),
            geo.box("fill_cage", (440, 560, 376), (0, 310, 14), v, 0), geo.box("fill_gap", (486, 3, 148), (0, 22, 396), v, 0)]  # fmt: skip


def cabinet(m, arts):
    """(fixed parts, front panel, rear cover)"""
    fixed = [*shell(m), *skids(m, arts), *chassis(m, arts), *fills(m)]
    return [*fixed, *front_rack(m, arts), *rear_rack(m, arts)], front_panel(m, arts), rear_cover(m, arts)


def front_rack(m, arts):
    """Front mounting rails and the slotted strip under the drive."""
    rail = [geo.box("rail", (14, 1.6, 530), (s * 236.5, 9, 10), m["case"], 0) for s in (-1, 1)]
    rail += [mark(m, arts, "hole", 7, (s * 237, 8.05, 24 + 31.75 * k + d)) for s in (-1, 1) for k in range(12, 17) for d in (0, 15.9)]
    # strip with upright slots between the drive and the front panel
    strip = geo.box("ventstrip", (486, 2, 38), (0, 1.2, 363.5), m["case"], 0)
    geo.cut(strip, [geo.box("s", (3.4, 12, 25), (6.4 * (k - 26.5), 1.2, 371), None, 0) for k in range(54)], m["case"])
    rail += [strip, thin(strip, 2.2, m, ((480, 365, 401), 4.0))]
    for s in (-1, 1):
        rail += screw(m, arts, s * 188, 385, 0.2, 4.2, -1)
    return rail
