"""Silicon Graphics granite 21-inch monitor, made by Hitachi as CM2198MSG: the standard monitor of the Onyx, drawn in chapter
3 of its owner's guide. Companion model ("part"). Origin at the middle of the foot, front -Y, mm.
Outer size from SGI's figures, shape scaled from line drawings, no photo known: sources.md."""

import math

try:
    import bpy
except ImportError:
    bpy = None

import commodore as cbm
import geo
import pipeline as pl
import ports
import sgi
from parts import mark, wide

from machines import paint
from machines.mon_sgi21 import art as mon_sgi21_art
from machines.dim8100.live import tag
from machines.shared.ibm_live import gather

W, LOW, HIGH = 488.0, 58.0, 474.0  # front moulding: width, lowest and highest point (both at the middle)
FRONT, REAR = -215.0, 319.0  # both at the middle
BACK, JOIN = FRONT + 117.0, FRONT + 157.0  # where the moulding starts to slope in, and where it meets the cabinet
EDGE = 5.0  # bow of its upper and lower edge
MID, H = (LOW + HIGH) / 2, HIGH - LOW - 2 * EDGE
CZ, OW, OH = 273.5, 453.0, 343.0  # opening at the face; it bows by 4 mm more
TUBE = (FRONT + 3.0, 1080.0, 1.0)  # middle of the glass, its radius, as round upright as sideways
RASTER = (388.0, 291.0)
BW, BB, BT = 407.0, 85.0, 405.0  # cabinet
SAG = 14.0  # how far its rear face bulges
REC = (-183.0, 183.0, 94.0, 178.0)  # recess of the connector panel
PANEL = REAR - SAG - 20.0  # its floor
VIDEO = (-39.8, 144.4)  # 13W3 socket, x and height; the lead of set_onyx ends here
PLUG_Y = PANEL + 1.0


def bow(x):
    """How far the front falls back towards its sides."""
    return 10.0 * (x / (W / 2)) ** 2


def rear(x):
    return REAR - SAG * (x / (BW / 2)) ** 2


def bent(w, h, r, cz, up, side=0.0, n=8):
    """Rounded rectangle whose edges bow outwards: `up` mm above and below, `side` mm at the sides."""
    out = []
    for x, z in geo.rrect_n(w, h, r, 4, n):
        a, b = 2 * x / w, 2 * z / h
        out.append((x + math.copysign(side * (1 - b * b) * abs(a) ** 6, x), cz + z + math.copysign(up * (1 - a * a) * abs(b) ** 6, z)))
    return out


def materials(a):
    g = {"grain": a}
    return {
        "gran": pl.material("granite", "#b0b3b1", 0.56, speck=f"{a}/speck_gran.png", **g),
        "screen": pl.material("screen", "#14181c", 0.1),
        "tube": pl.material("tube", "#1c1b1e", 0.1),
        "chrome": pl.material("brass", "#ab9450", 0.3, 0.8),
        "steel": pl.material("steel", "#c4c4be", 0.3, 0.6),
        "dark": pl.material("dark", "#1a1b1d", 0.6),
        "black": pl.material("black", "#1d1e21", 0.5),
        "ivory": pl.material("ivory", "#c9cbc5", 0.4),
        "rim": pl.material("rim", "#6f6d66", 0.4),
        "led": pl.material("led", "#5a1a1a", 0.3),
        "gold": pl.material("gold", "#c99a34", 0.4),
        "panel": pl.material("panel", "#a9a9a2", 0.5),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/mon_sgi21_decals.png", blend=True),
        "print": pl.material("print", "#ffffff", 0.45, tex=f"{a}/mon_sgi21_print.png"),
    }


def art(a):
    return mon_sgi21_art.artwork(a)


def mouth(grow, dy):
    """The inner edge of the bezel, lying on the glass: 425 x 292 mm at the corners, 436 x 337 between them."""
    return [(x, geo.tube_y(x, z, CZ, *TUBE) + dy, z) for x, z in bent(425 + grow, 300 + grow, 5, CZ, 18.0, 5.5, 12)]


def front(m, arts):
    f, g = FRONT, m["gran"]

    def lp(pts, y, bend=1.0):
        return [(x, y + bend * bow(x), z) for x, z in pts]

    loops = [mouth(0, 1.2), mouth(0, -0.6), lp(bent(OW - 3, OH - 3, 6, CZ, 4, 0, 12), f + 1.6), lp(bent(OW, OH, 7, CZ, 4, 0, 12), f)]
    for i, y in geo.edge_arc(7, 4):
        loops.append(lp(bent(W - 2 * i, H - 2 * i, 20 - i * 0.6, MID, EDGE, 0, 12), f + y))
    loops.append(lp(bent(W, H, 20, MID, EDGE, 0, 12), BACK - 2, 0))
    loops.append(lp(bent(W - 3, H - 4, 19, MID, EDGE, 0, 12), BACK + 1, 0))
    cz = (BT + BB) / 2
    loops += [[(x, JOIN + d + SAG * (1 - (2 * x / BW) ** 2), z) for x, z in bent(BW + e, BT - BB + e, 14, cz, 0, 0, 12)] for d, e in ((-1, 2), (2, -6))]
    b = geo.loft("bezel", loops, g, False, False)
    geo.shade(b, math.radians(26))
    out = [b]
    glass, edge = geo.crt_face(446, 346, TUBE[1], TUBE[0], CZ, RASTER, m["screen"], m["tube"], 12, vert=TUBE[2], corner=6.0)
    edge.name = "caps_tube_border"  # not "tube_edge": the far tube is made in build() below, in one piece; "caps" keeps its normals
    out.append(edge)
    out.append(geo.loft("gasket", [mouth(1, -0.5), mouth(-4, -0.5), mouth(-4.6, 0.4)], m["dark"], False, False))
    z = LOW + 20.0  # the name, half-way between the opening and the lower edge (F2)
    out += sgi.badge(m, 0.6, z, 9.2, f - 0.4)
    out.append(wide(m, arts, "silicon", 38.5, (-32.3, f + bow(32) - 0.6, z)))
    out.append(wide(m, arts, "graphics", 49.0, (38.5, f + bow(38) - 0.6, z)))
    return out + strip(m, arts), glass


def strip(m, arts):
    """Control strip hanging under the front (F2): x from the drawing, about 1.15 mm a pixel."""
    f, g, lo, hi = FRONT + 5.0, m["gran"], LOW - 21.0, LOW + 12.0
    xs = [-191 + 382 * i / 16 for i in range(17)]
    plan = [(x, f + bow(x)) for x in xs] + [(191, f + 80), (-191, f + 80)]
    body = geo.prism("strip", plan, "z", lo, hi, g)
    geo.bevel(body, 1.6, 2, 40)
    out = [body]

    def key(x, w, h, z, mat, name="button", out_by=0.7):
        b = geo.box(name, (w, 3.0, h), (0, 0, 0), m[mat], 0.4, 1)
        return geo.move(b, (x, f + bow(x) + 1.5 - out_by, z), (0, 0, math.degrees(2 * 10.0 * x / (W / 2) ** 2)))

    def ink(name, h, x, z):
        s = 2 * 10.0 * x / (W / 2) ** 2
        return mark(m, arts, name, h, (x, f + bow(x) - 0.35, z), (math.cos(s), math.sin(s), 0))

    row, up = lo + 4.6, lo + 13.2
    out += [key(-169, 18, 3.2, row, "ivory"), ink("STORE", 3.6, -169, up)]
    for i, s in enumerate(mon_sgi21_art.SIGNS):
        x = -126.7 + 21.5 * i
        out += [key(x, 18, 3.2, row, "ivory"), key(x - 6.6, 3.8, 3.8, up - 1.9, "dark", "lamp", 0.35), ink(s, 7.4, x + 2.8, up)]
    for x, s in ((56.6, "minus"), (75.8, "plus")):
        out += [key(x, 18, 3.2, row, "ivory"), ink(s, 5.0, x, up)]
    out += [key(105.5, 18, 3.2, row, "ivory"), ink("DEGAUSS", 3.4, 105.5, up), *tag("lamp_monitor", key(128.6, 3.4, 3.4, up - 1.7, "led", "lamp", 0.5))]
    out.append(key(150.5, 35, 17.6, lo + 1.7, "gran", "power", 1.6))
    out += [key(x, 0.7, 17.8, lo + 1.6, "dark", "strip_gap", 0.15) for x in (132.4, 168.6)]
    return out


def cabinet(m, arts):
    g, d = m["gran"], m["dark"]
    hw = BW / 2
    n = 12
    back = [(hw - 9 + 9 * math.sin(a), rear(hw - 9) - 9 + 9 * math.cos(a)) for a in (1.571, 1.1, 0.65, 0.25)]
    back += [(x, rear(x)) for x in [(hw - 14) * (1 - 2 * i / n) for i in range(n + 1)]]
    back += [(-x, y) for x, y in back[3::-1]]
    body = geo.prism("cabinet", [(-hw, JOIN - 0.5), (hw, JOIN - 0.5), *back], "z", BB, BT, g)
    geo.bevel(body, 6.0, 3, 60)
    x0, x1, z0, z1 = REC
    geo.cut(body, [geo.prism("s", geo.rrect(x1 - x0, z1 - z0, 4, 2, (x0 + x1) / 2, (z0 + z1) / 2), "y", PANEL, REAR + 14, None)], g)
    slits = [(s * 92.5, 303 + 13.5 * i) for s in (-1, 1) for i in range(6)]
    geo.cut(body, [geo.box("s", (165, 40, 5.0), (x, REAR - 10, z), None, 0) for x, z in slits], d)
    out = [body]
    for x, z in slits:  # the drawing shows the slots broken up by fine ribs
        for i in range(1, 11):
            q = x - 82.5 + 15 * i
            out.append(geo.box("slot_rib", (2.0, 5, 5.4), (q, rear(q) - 4.2, z - 0.2), g, 0))
    # raised lip round the recess
    lip = []
    for off, dy in ((0.0, -1.0), (0.0, 1.4), (2.4, 1.4), (3.4, -0.3)):
        lip.append([(x, rear(x) + dy, z) for x, z in geo.rrect_n(x1 - x0 + 2 * off, z1 - z0 + 2 * off, 4 + off, 2, 12, (x0 + x1) / 2, (z0 + z1) / 2)])
    rim = geo.loft("recess_lip", lip[::-1], g, False, False)
    geo.shade(rim, math.radians(50))
    out.append(rim)
    return out + louvres(m, -1) + louvres(m, 1) + connectors(m, arts, body)


def louvres(m, s):
    """Raised panel of horizontal louvres that covers most of one side."""
    g = m["gran"]
    y0, y1, z0, z1, n = JOIN + 4, rear(BW / 2) - 45, 94.0, 361.0, 24
    face = BW / 2
    p = (z1 - z0 - 12) / n
    pts = [(face - 1, z0), (face + 3.6, z0), (face + 3.6, z0 + 6)]
    for i in range(n):
        z = z0 + 6 + p * i
        pts += [(face + 0.5, z + 0.2), (face + 0.5, z + p * 0.42), (face + 3.6, z + p * 0.52), (face + 3.6, z + p - 0.2)]
    pts += [(face + 3.6, z1), (face - 1, z1)]
    pts = [(s * x, z) for x, z in pts]
    ob = geo.loft("louvres", [[(x, y, z) for x, z in (pts if s > 0 else pts[::-1])] for y in (y0, y1 - 14)], g)
    geo.shade(ob, math.radians(20))
    post = geo.box("louvre_post", (5.2, 18, z1 - z0), (s * (face + 1.6), y1 - 5, z0), g, 0.8, 1)
    return [ob, post]


def connectors(m, arts, body):
    """Recessed panel (F1), seen from behind: inlet upright at the left, DIN socket under it, vent grid, 13W3."""
    y, d = PANEL, m["dark"]
    out = [ports.plate("grid", geo.rrect(313, 14.6, 0.5, 1), -19.5, 163.3, y + 0.25, m["print"], arts["grid"][0], (313, 14.6))]
    ix, iz = 157.6, 148.0
    up = [[(b, -a) for a, b in ports.iec_outline(w, h, c)] for w, h, c in ((44, 28, 6), (30, 23, 5), (24.6, 17.4, 4.2))]
    geo.cut(body, [geo.prism("s", [(ix + a, iz + b) for a, b in up[2]], "y", y - 15, y + 4, None)], d)
    out.append(ports.turned("inlet", [(up[0], y - 0.4), (up[0], y + 1.6), (up[1], y + 2.0), (up[2], y + 2.0), (up[2], y - 13)], m["black"], ix, iz, False, True))
    pins = ports.blades(m, 0, 0, y - 1)
    out += [geo.move(p, (ix, 0, iz), (0, 90, 0)) for p in pins]
    c = ports.circle
    out.append(geo.box("din_block", (18, 2.4, 17), (155.7, y + 1.0, 102.4), m["black"], 0.5, 1))
    out.append(ports.turned("din", [(c(6.4, 20), y + 2.1), (c(6.4, 20), y + 3.0), (c(5.4, 20), y + 3.0), (c(5.4, 20), y + 2.3)], m["rim"], 155.7, 110.9))
    for a in (30, 90, 150, 210, 330):
        q = math.radians(a)
        out.append(geo.box("din_hole", (1.1, 0.3, 1.1), (155.7 + 3.3 * math.cos(q), y + 2.35, 110.4 + 3.3 * math.sin(q)), m["steel"], 0))
    out.append(geo.box("video_plate", (75, 1.2, 17.6), (VIDEO[0], y + 0.5, VIDEO[1] - 8.8), m["panel"], 0.3, 1))
    return out + ports.dsub(m, arts, 25, *VIDEO, PLUG_Y, "13w3")


def foot(m):
    """Broad square plate with sloping edges, and the round swivel."""
    g = m["gran"]
    rings = [geo.xy(geo.rrect(w, d, r, 4), z) for w, d, r, z in ((374, 384, 12, 0.8), (380, 390, 14, 3), (380, 390, 14, 7), (344, 354, 11, 26), (338, 348, 10, 28))]
    out = [geo.loft("foot", rings, g)]
    c = [[(r * math.cos(2 * math.pi * i / 36), r * math.sin(2 * math.pi * i / 36), z) for i in range(36)] for r, z in ((100, 27), (118, 31), (130, 40), (135, 52), (135, 92))]
    out.append(geo.loft("swivel", c, g))
    return out + [geo.box("pad", (26, 14, 2), (x, y, -0.1), m["dark"], 0) for x in (-150, 150) for y in (-158, 158)]


def ground_of_specks():
    """Call before the far bake. The paint behind a print is taken as the plain mean of the speckle tile; the bake shows the mean of
    linear light, 0.76 and not 0.88 of the colour, and each print would stand in a paler box."""
    for mat in bpy.data.materials:
        if "granite" in mat.name and "flat" in mat:
            mat["flat"] = [c * 0.865 for c in mat["flat"]]


def build(a, arts):
    m = materials(a)
    parts, glass = front(m, arts)
    parts += cabinet(m, arts) + foot(m)
    # the far tube: picture and border in one mesh, so that both have the glass's own colour and gloss in one draw
    tube = geo.join(geo.crt_face(446, 346, TUBE[1], TUBE[0], CZ, RASTER, m["screen"], m["tube"], 6, vert=TUBE[2], corner=6.0), "far_tube")
    geo.one_surface([glass, next(p for p in parts if p.name.startswith("caps_tube_border")), tube])
    pl.order_layers(tube, ("art",))
    light = tube.data
    bpy.data.objects.remove(tube)

    def shell():
        glass.data = light  # build.py calls this after the near file is written
        ground_of_specks()
        return far(m)

    cbm.swatch(parts, arts["patch"], m["print"])
    groups = {"monitor": parts}
    return {"groups": groups, "controls": gather(groups, {"lamp_monitor": {"on": "#ff3a22"}}, {}), "glass": glass, "ground": paint(m["gran"]), "noao": (), "far_size": 2048, "ao_size": {"monitor": (2048, 2048)}, "far": shell}


def far(m):
    g, f = m["gran"], FRONT

    def lp(w, h, r, y, cz, up, bend=1.0, side=0.0):
        return [(x, y + bend * bow(x), z) for x, z in bent_far(w, h, r, cz, up, side)]

    inner = [(x, geo.tube_y(x, z, CZ, *TUBE) + 4.0, z) for x, z in bent_far(425, 300, 5, CZ, 18.0, 5.5)]
    cz = (BT + BB) / 2
    join = [(x, JOIN + SAG * (1 - (2 * x / BW) ** 2), z) for x, z in bent_far(BW, BT - BB, 10, cz, 0)]
    end = [(x, rear(x), z) for x, z in bent_far(BW, BT - BB, 8, cz, 0)]
    out = [geo.loft("far_bezel", [inner, lp(OW, OH, 7, f, CZ, 4), lp(W - 12, H - 12, 15, f, MID, EDGE), lp(W, H, 20, f + 8, MID, EDGE), lp(W, H, 20, BACK, MID, EDGE, 0), join], g, False, False)]
    body = geo.loft("far_body", [join, end], g)
    x0, x1, z0, z1 = REC
    geo.cut(body, [geo.box("s", (x1 - x0, 60, z1 - z0), ((x0 + x1) / 2, PANEL + 30, z0), None, 0)], g)
    out.append(body)
    out.append(geo.hull("far_strip", *[[(-191, f + 11, z), (0, f + 5, z), (191, f + 11, z), (191, f + 85, z), (-191, f + 85, z)] for z in (LOW - 21, LOW + 12)], g, 0))
    out.append(geo.loft("far_foot", [geo.xy(geo.rrect(w, d, r, 1), z) for w, d, r, z in ((380, 390, 12, 0.8), (380, 390, 12, 7), (340, 350, 10, 28))], g))
    ring = [(math.cos(math.pi * i / 7), math.sin(math.pi * i / 7)) for i in range(14)]
    out.append(geo.loft("far_swivel", [[(r * c, r * s, z) for c, s in ring] for r, z in ((104, 27), (131, 41), (135, 90))], g))
    return out


def bent_far(w, h, r, cz, up, side=0.0):
    pts = []
    for x, z in geo.rrect_n(w, h, r, 1, 4):
        a, b = 2 * x / w, 2 * z / h
        pts.append((x + math.copysign(side * (1 - b * b) * abs(a) ** 6, x), cz + z + math.copysign(up * (1 - a * a) * abs(b) ** 6, z)))
    return pts
