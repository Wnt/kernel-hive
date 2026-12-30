"""Silicon Graphics 1600SW flat panel monitor (1998), 1600 x 1024, the display that made the O2's flat panel adapter known.

A model of its own, placed beside the O2 by the `with` entry of o2/spec.json. Early marks: cube and "SiliconGraphics". Sources in
sources.md. Desk frame: origin under the middle of the panel, front -Y, millimetres.
"""

import math

import art as ar
import geo
import pipeline as pl
import ports
from sgi_art import cube_flat

from machines import paint
from machines.o2 import art as o2_art, marks as o2_marks
from machines.dim8100.live import tag
from machines.shared.ibm_live import gather

W, H, BOTTOM = 454.0, 320.3, 87.0  # panel; height of its lower middle as in the side photo
SCREEN = (369.6, 236.5)
TOPW = 38.5  # width of the frame above the picture
CZ = BOTTOM + H - TOPW - SCREEN[1] / 2 - 1.2
Y0 = -34.0  # foremost line of the frame
BACK = Y0 + 63.6
REAR = BACK + 98  # rear edge of the foot; the column stands on it well clear of the panel
TOP = 335.0  # top of the column


def outline(k=0.0, n=9, low=None, high=None):
    """The panel's outline, drawn in by k (`low` and `high`: below and above): straight above, widest a little under the middle,
    bowed below, sharp corners."""
    low, high = k if low is None else low, k if high is None else high
    z0, z1 = BOTTOM + 10 + low, BOTTOM + H - high
    t = [i / n for i in range(n)]

    def half(q):
        return 224.5 - 6.0 * q + 4 * 5.3 * q * (1 - q) - k

    out = [(-half(0) + 2 * half(0) * q, z0 - 10 * 4 * q * (1 - q)) for q in t]
    out += [(half(q), z0 + (z1 - z0) * q) for q in t]
    out += [(half(1) - 2 * half(1) * q, z1) for q in t]
    return out + [(-half(1 - q), z1 - (z1 - z0) * q) for q in t]


SWEEP = 128.0  # height over which the rear shell swings in below


def back_y(z):
    """Depth of the rear shell at height z, clear of its sides."""
    q = min(1.0, max(0.0, (BOTTOM + SWEEP - z) / SWEEP))
    return Y0 + 24 + 31 * math.sqrt(max(0.0, 1 - q * q))


def window(grow, n=9):
    w, h = SCREEN[0] / 2 + 1.2 + grow, SCREEN[1] / 2 + 1.2 + grow
    t = [i / n for i in range(n)]
    out = [(-w + 2 * w * q, CZ - h) for q in t] + [(w, CZ - h + 2 * h * q) for q in t]
    return out + [(w - 2 * w * q, CZ + h) for q in t] + [(-w, CZ + h - 2 * h * q) for q in t]


# Vents of the rear, lifted from popcorn-16 laid out flat (x to the left seen from behind, z from the desk). Six rows run along the
# top, fan out round the corners in twelve steps and go on down the sides; six more fan out round the lower corners. Outermost first.
FAN = [
    [(100, 381), (113, 381), (126, 381), (141, 382), (156, 382), (175, 382), (195, 379), (200, 360), (202, 341), (204, 324), (204.5, 310), (205, 296), (205.5, 283)],
    [(100, 370), (112, 370), (124, 371), (137, 371), (150, 371), (167, 371), (183, 366), (191, 352), (192.5, 335), (193, 320), (194, 307), (194.5, 295), (195, 283)],
    [(100, 359.5), (111, 360), (122, 360), (133, 360), (145.5, 360), (159, 359), (171, 353.5), (179, 343), (182, 330), (183, 317), (183.5, 305), (184, 294), (185, 283)],
    [(100, 349.5), (109, 349.5), (119, 350), (129, 350), (139, 349.5), (150, 346.5), (159, 341), (166.5, 333), (171.5, 323), (173.5, 312.5), (174, 302), (174.5, 293), (175, 283)],
    [(100, 339.5), (108, 339.5), (116.5, 339.5), (125, 338.5), (132.5, 336), (140, 333), (147, 328), (153, 321.5), (158, 314.5), (161.5, 307), (163.5, 299), (164.5, 291), (165, 283)],
    [(100, 329.5), (107, 329.5), (113.5, 329), (120, 327.5), (126, 325), (132, 322), (137, 318), (142, 313), (146, 307.5), (150, 302), (152.5, 296), (154, 289.5), (155, 283)],
]  # fmt: skip
SIDES = [(236, 226.5, 215), (234, 221), (237, 227), (239, 232), (236,), (240,)]  # where each row ends above the ridge
LOWER = [
    [(206.5, 174.5), (205.5, 158.5), (204.5, 140.5), (200, 121), (183, 110), (164, 109.5), (147, 108.5), (132, 108), (117, 107)],
    [(196, 178.5), (196, 163), (196, 145), (191, 129), (175.5, 121.5), (158.5, 118.5), (143.5, 116.5), (130, 115.5), (116.5, 115)],
    [(186, 182), (186, 167), (185, 151.5), (179.5, 138.5), (168, 130), (153.5, 127), (139.5, 125.5), (127, 124.5), (115.5, 124), (104, 124), (93.5, 124)],
    [(176, 185), (175.5, 173), (172.5, 160), (166.5, 150), (157.5, 141), (147, 137), (135.5, 135.5), (124.5, 134.5), (114, 134), (104, 134), (93.5, 134)],
    [(165, 189), (163, 179.5), (159, 170.5), (153, 162), (146.5, 155), (138.5, 150), (130, 146.5), (121, 144.5), (112, 144), (104, 144), (93.5, 144)],
    [(153.5, 193), (151, 186), (147, 179), (142.5, 172.5), (137.5, 167), (131.5, 162), (124.5, 158.5), (118, 156.5), (110.5, 155), (103, 155)],
]  # fmt: skip


def vents():
    """Every vent as (x, z, radius): the holes grow towards the outer rows."""
    out = []
    for r in range(6):
        rad = 1.95 - 0.14 * r
        side = FAN[r][-1][0]
        half = [*FAN[r], *((side + 0.5, z) for z in (273.5, 264, 254.7, 245.5)), *((side + 0.5, z) for z in SIDES[r]), *LOWER[r]]
        if r == 2:
            half.append((83, 124))
        out += [(s * x, z, rad) for s in (1, -1) for x, z in half]
        out += [(-90 + 10 * i, FAN[r][0][1], rad) for i in range(19)]
        if r < 2:  # the two lowest rows pass under the plate
            out += [(-100 + 10 * i, (107, 115)[r], rad) for i in range(21)]
    return out


def mix(a, b, t):
    return [(x + (u - x) * t, z + (v - z) * t) for (x, z), (u, v) in zip(a, b, strict=True)]


def art(a):
    at = ar.Atlas(1024, 1024)
    out = {}
    pale = (206, 208, 198)

    def put(name, pic):
        out[name] = (at.add(pic), pic.width / pic.height)

    put("word", o2_art.polygons(o2_marks.WORD, (60, 650, 1310, 840), pale, 1).resize((625, 95), ar.Image.LANCZOS))
    put("cube", cube_flat(160, pale))
    # rating plate, lower left corner cut in a wide curve: the lines that can be read whole on the photo, the rest left out
    im = ar.Image.new("RGBA", (532, 696), (0, 0, 0, 0))
    d = ar.ImageDraw.Draw(im)
    sky, ink = (186, 196, 208, 255), (40, 44, 58)
    d.rectangle((0, 0, 531, 320), fill=sky)
    d.rectangle((376, 300, 531, 695), fill=sky)
    d.ellipse((0, -56, 752, 695), fill=sky)
    d.rectangle((532, 0, 752, 695), fill=(0, 0, 0, 0))
    d.text((266, 88), "Silicon Graphics 1600SW", font=ar.font("Nimbus Sans:bold", 36), fill=ink, anchor="mm")
    d.text((266, 128), "Flat Panel Monitor", font=ar.font("Nimbus Sans", 30), fill=ink, anchor="mm")
    d.text((266, 212), "U.S. Patents Pending", font=ar.font("Nimbus Sans", 28), fill=ink, anchor="mm")
    d.line((0, 256, 531, 256), fill=(90, 98, 116), width=3)
    d.rectangle((108, 312, 520, 460), fill=(232, 234, 234, 255))
    x = 150
    while x < 480:
        w = 3 + (x * 7919) % 7
        d.rectangle((x, 340, x + w, 426), fill=(40, 40, 44, 255))
        x += w + 4 + (x * 104729) % 7
    put("label", im)
    at.im.save(f"{a}/mon_1600sw_decals.png")
    # rear with its rows of small vents, drawn over the whole outline
    k = 4
    im = ar.Image.new("RGB", (round(W * k), round(H * k)), (255, 255, 255))
    d = ar.ImageDraw.Draw(im)
    for x, z, rad in vents():
        x, z, rad = (W / 2 - x) * k, (BOTTOM + H - z) * k, rad * k
        d.ellipse((x - rad, z - rad, x + rad, z + rad), fill=(52, 52, 56))
        d.ellipse((x - rad * 0.7, z - rad * 0.3, x + rad * 0.7, z + rad * 0.95), fill=(170, 170, 172))
    d.rectangle(((W / 2 - 108) * k, (BOTTOM + H - 170.6) * k, (W / 2 - 101) * k, (BOTTOM + H - 169.4) * k), fill=(60, 60, 64))
    im.save(f"{a}/mon_1600sw_vents.png")
    return out


def materials(a):
    g = {"grain": a}
    m = {
        "case": pl.material("case", "#5a5c69", 0.42, normal=0.1, **g),
        "rear": pl.material("rear", "#5a5c69", 0.45, tex=f"{a}/mon_1600sw_vents.png"),
        "blue": pl.material("blue", "#364266", 0.42, normal=0.08, **g),
        "tube": pl.material("tube", "#0b0c0e", 0.35),
        "dark": pl.material("dark", "#17181b", 0.6),
        "steel": pl.material("steel", "#c4c4c0", 0.3, 0.9),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/mon_1600sw_decals.png", blend=True),
        "screen": pl.material("screen", "#101214", 0.3),
    }
    m["black"] = m["dark"]
    return m


# --- panel ---


def face_y(t):
    """Depth of the frame's face: t runs 0 to 1 from the outer edge to the window. A soft ridge near the edge, then a slope in."""
    return Y0 + 3.0 * (1 - min(1, t / 0.24)) ** 2 + (11.0 * ((t - 0.24) / 0.76) ** 1.3 if t > 0.24 else 0)


def panel(m, arts):
    o, w = outline(), window(0)
    front = [(o, Y0 + 20.0), (o, Y0 + 5.0), (outline(0.5), Y0 + 3.4)]
    front += [(mix(outline(1.2), w, t), face_y(t)) for t in (0.0, 0.08, 0.24, 0.4, 0.6, 0.8, 1.0)]
    front.append((w, Y0 + 16))
    frame = geo.loft("frame", [geo.xz(p, y) for p, y in front], m["case"], False, False)
    geo.shade(frame, math.radians(28))
    # quarter of an ellipse from the edge to the flat middle
    turn = [math.radians(a) for a in (0, 12, 24, 36, 48, 60, 72, 82)]
    rows = [(outline(0.6), Y0 + 20.0)]
    for a in turn:
        q = 1 - math.cos(a)
        rows.append((outline(0.6 + 46 * q, low=0.6 + SWEEP * q, high=0.6 + 26 * q), Y0 + 24 + 31.0 * math.sin(a)))
    last = rows[-1][0]
    mid = [(0.0, CZ + 40)] * len(o)
    rows += [(mix(last, mid, 0.35), Y0 + 55.3), (mix(last, mid, 0.7), Y0 + 55.6), (mix(last, mid, 0.98), Y0 + 55.6)]
    back = geo.loft("back", [geo.xz(p, y) for p, y in rows], m["rear"], False, True)
    lay = pl.layer(back.data, "art").data
    for lp in back.data.loops:
        v = back.data.vertices[lp.vertex_index].co
        lay[lp.index].uv = (0.5 - v.x / W, (v.z - BOTTOM) / H)
    out = [frame, back]
    # lamp and power button in a drop-shaped dish
    bz = BOTTOM + 23.5
    t = 0.47
    y = face_y(t)
    drop = [(-127 + 8.0 * math.cos(a), bz + 7.6 * math.sin(a)) for a in [math.radians(-110 + 220 * i / 14) for i in range(15)]]
    drop += [(-143.0, bz + 3.0), (-146.4, bz), (-143.0, bz - 3.0)]
    geo.cut(frame, [geo.prism("c", drop, "y", Y0 - 5, y + 2.6, None)])
    out.append(geo.cylinder("pbutton", 5.6, y - 0.6, y + 4, "y", m["blue"], (-127, bz), 28, 1.0))
    out.append(geo.cylinder("plamp", 1.8, y + 1.0, y + 4, "y", m["steel"], (-142.4, bz), 14, 0.5))
    out.append(geo.prism("dish", drop, "y", y + 2.4, y + 3.2, m["case"]))
    for n, x, h in (("cube", 100.5, 16.6), ("word", 141, 9.6)):
        rect, asp = arts[n]

        def at(u, v, x=x, h=h, asp=asp):
            return (x + u * h * asp, 0.0, BOTTOM + 22.2 + v * h)  # lay_on gives the depth

        out.append(lay_on(geo.wrap_decal("d_" + n, at, m["decal"], rect, 6, 4), frame))
    return out


def lay_on(ob, ground, lift=0.12):
    """Drop a print straight back on to `ground`."""
    from mathutils.bvhtree import BVHTree

    tree = BVHTree.FromPolygons([v.co for v in ground.data.vertices], [list(p.vertices) for p in ground.data.polygons])
    for v in ob.data.vertices:
        hit = tree.ray_cast(geo.Vector((v.co.x, -400, v.co.z)), geo.Vector((0, 1, 0)))[0]
        v.co.y = hit.y - lift
    return ob


# The swell across the rear: x, upper and lower edge, height above the shell. Seen from behind it runs out to both sides from the arm,
# which hides behind the column.
SWELL_L = [(84.5, 237, 206, 6), (100, 233.5, 206, 6), (120, 228.5, 205, 5.6), (140, 221.5, 203, 5), (160, 214, 201, 3.6), (180, 208, 198, 1.8), (192, 204, 196, 0.6), (199, 202, 195, -1)]
SWELL_R = [(-18, 240, 210, 6), (-60, 238, 208, 8), (-100, 233, 206, 9), (-138, 224, 204, 7.4), (-160, 216.5, 196, 5.4), (-180, 207, 184, 3), (-194, 200, 182, 0.7), (-201, 197, 181, -1)]
# The tilt lever, a crescent that hangs free from the arm, clear of the shell: x, upper and lower edge. Lifted from popcorn-16 in the
# plane where the side photo (IMG 7209) shows it, which also gives its lean.
LEVER = [(-98, 229, 207), (-112, 226, 204), (-126, 221, 200), (-140, 215.5, 194.5), (-152, 210, 189), (-163, 204, 183.5), (-173, 198, 177), (-181, 192, 172.5), (-186.5, 186.5, 171.5), (-190, 180, 174.5)]


def raised(name, rows, back, mat):
    """A soft swell that grows out of the shell: sections of `rows`."""
    from mathutils.bvhtree import BVHTree

    tree = BVHTree.FromPolygons([v.co for v in back.data.vertices], [list(p.vertices) for p in back.data.polygons])

    def shell(x, z):
        hit = tree.ray_cast(geo.Vector((x, 400, z)), geo.Vector((0, -1, 0)))[0]
        return hit.y if hit else back_y(z)

    loops = []
    for x, hi, lo, up in rows:
        ring = []
        for i in range(13):
            q = i / 12
            z = hi + (lo - hi) * q
            soft = (1 - math.cos(math.pi * q / 0.65)) / 2 if q < 0.65 else math.sin(math.pi / 2 * min(1.0, (1 - q) / 0.35))
            ring.append(geo.Vector((x, shell(x, z) + up * soft - 0.3, z)))
        deep = [geo.Vector((x, shell(x, z) - 4, z)) for z in (lo, hi)]
        loops.append(ring + deep)
    ob = geo.loft(name, loops, mat)
    geo.shade(ob, math.radians(50))
    return ob


def sockets(m, arts, back):
    """Shelf with the leads' sockets, the rating plate on the shell's sweep below it, and the swell across the rear."""
    y = Y0 + 56
    top = [(18, 206), (84.5, 206), (84.5, 236.5), (62, 239), (40, 240.3), (18, 240.6)]
    out = [geo.loft("shelf", [geo.xz(top, y - 8), geo.xz(top, y + 4), geo.xz([(x, z if z < 207 else z - 2.2) for x, z in top], y + 5)], m["case"])]
    out.append(geo.box("shelfseam", (66.5, 0.4, 0.6), (51.2, y + 5, 219.6), m["dark"], 0))
    out += [raised("swell", SWELL_L, back, m["case"]), raised("swell", SWELL_R, back, m["case"])]
    out.append(geo.wrap_decal("d_label", lambda u, v: (51.2 - u * 66.5, back_y(161.5 + v * 87) + 0.5, 161.5 + v * 87), m["decal"], arts["label"][0], 1, 14))
    out.append(ports.turned("dcjack", [(ports.circle(4.4, 18), y + 4.8), (ports.circle(4.4, 18), y + 6.4), (ports.circle(2.8, 18), y + 6.4), (ports.circle(2.8, 18), y + 2)], m["steel"], 64.5, 224))
    out.append(ports.turned("sensor", [(ports.circle(2.8, 14), y + 4.8), (ports.circle(2.8, 14), y + 5.6), (ports.circle(1.7, 14), y + 5.6), (ports.circle(1.7, 14), y + 2)], m["dark"], 51.5, 212.5))
    # strain relief the lead comes out of: the lead itself belongs to the O2's set
    st = [(ports.circle(6.2, 16), y + 4.5), (ports.circle(6.2, 16), y + 9), (ports.circle(4.6, 16), y + 12)]
    out.append(ports.turned("relief", st, m["dark"], 38, 224, False, True))
    return out


# --- stand ---


# column by height: rear and front face behind the foot's rear edge, left and right side, joint of the blue strip.
# Depths from the side photo (IMG 7209), widths below 105 mm from the front one (IMG 7208), at the top from popcorn-16.
COLUMN = [(16, 19, 107, -121, 96, -47), (30, 18, 100, -122, 88, -51), (55, 17, 88, -123.5, 76, -56), (80, 16, 78, -125, 66, -60), (105, 15.5, 71, -126, 58, -65),
          (145, 15, 64, -127, 47, -71), (190, 14.5, 60, -128.5, 35, -78), (240, 14.5, 59, -130, 23, -85), (335, 16, 59, -131.5, 6, -93)]  # fmt: skip


def column(z):
    """Section of the column at height z: (left, right, joint of the blue strip, front, rear)."""
    v = [r[0] for r in COLUMN]
    i = max(0, min(len(v) - 2, sum(z >= a for a in v) - 1))
    q = (z - v[i]) / (v[i + 1] - v[i])

    def slope(k, c):
        a, b = max(0, k - 1), min(len(v) - 1, k + 1)
        return (COLUMN[b][c] - COLUMN[a][c]) / (v[b] - v[a])

    def at(c):
        h = v[i + 1] - v[i]
        a, b = COLUMN[i][c], COLUMN[i + 1][c]
        return (2 * q**3 - 3 * q**2 + 1) * a + (q**3 - 2 * q**2 + q) * h * slope(i, c) + (3 * q**2 - 2 * q**3) * b + (q**3 - q**2) * h * slope(i + 1, c)

    return at(3), at(4), at(5), REAR - at(2), REAR - at(1)


def stand(m):
    """Off-centre column, its outer strip blue, on the bean-shaped foot; a dark arm carries the panel."""
    out = []
    crown = [(TOP - 13 + 13 * math.sin(math.radians(a)), 13 * (1 - math.cos(math.radians(a)))) for a in (0, 20, 40, 58, 74, 90)]
    zs = [(z, 0.0) for z in (12, 20, 30, 42, 55, 68, 82, 96, 112, 130, 150, 175, 205, 240, 285)] + crown
    for name, mat, pick in (("column", "case", 0), ("strip", "blue", 1)):
        loops = []
        for z, k in zs:
            a, b, j, f, r = column(max(16, z))
            x0, x1 = (j + 0.25, b - k) if pick == 0 else (a + k, j - 0.25)
            f, r = f + k, r - k
            big, small = (r - f) * 0.49, (r - f) * 0.36  # the blue side is round from front to rear
            rad = [small, small, 0.4, 0.4] if pick == 0 else [0.4, 0.4, min(big, x1 - x0 - 1), min(big, x1 - x0 - 1)]
            loops.append(geo.xy(geo.rrect(x1 - x0, r - f, rad, 7, (x0 + x1) / 2, (f + r) / 2), z))
        ob = geo.loft(name, loops, m[mat], False, True)
        geo.shade(ob, math.radians(40))
        out.append(ob)
    # arm from the column to the panel, and the lever that hangs from it beside the column
    out.append(geo.prism("arm", [(BACK - 6, 252), (REAR - 57, 247), (REAR - 57, 206), (BACK + 12, 206), (BACK - 6, 214)], "x", -106, -25, m["case"], 5, 3))
    loops = []
    for x, hi, lo in LEVER:
        ring = []
        for i in range(12):
            t = math.tau * i / 12
            z = (hi + lo) / 2 + (hi - lo) / 2 * math.sin(t)
            lean = 19 + 7 * min(1.0, max(0.0, (z - 178) / 45))
            ring.append(geo.Vector((x, BACK + lean + 2.6 * math.copysign(abs(math.cos(t)) ** 0.7, math.cos(t)), z)))
        loops.append(ring)
    ob = geo.loft("armlever", loops, m["case"])
    geo.shade(ob, math.radians(50))
    out.append(ob)
    pts = foot(0)
    rows = [(foot(1.2), 0.0), (pts, 1.6), (pts, 4.5), (foot(1.6), 8.0), (foot(6), 11.5), (foot(16), 14.6), (foot(34), 17.2), (foot(55), 18.6), (foot(74), 19)]
    ob = geo.loft("foot", [geo.xy(p, z) for p, z in rows], m["case"])
    geo.shade(ob, math.radians(40))
    out.append(ob)
    # height lever: a blue tab that comes out of the column's rear and turns down
    lz = 52
    r = column(lz)[4]
    loops = []
    for i in range(9):  # half a moon seen from behind: the lip draws in to both sides
        u = (i - 4) / 4
        k = math.sqrt(max(0.0, 1 - u * u)) * 0.85 + 0.15
        prof = [(r - 2, lz + 6), (r + 5 * k, lz + 5.5), (r + 10 * k, lz + 2), (r + 12 * k, lz + 2 - 5 * k), (r + 12 * k, lz + 2 - 11 * k), (r + 9 * k, lz + 2 - 11 * k)]
        loops.append(geo.yz([*prof, (r + 8 * k, lz + 2 - 4 * k), (r + 4 * k, lz + 2 - 1.5 * k), (r - 2, lz)], 36 + 12 * u))
    ob = geo.loft("lever", loops, m["blue"])
    geo.shade(ob, math.radians(50))
    out.append(ob)
    return out


def foot(k, n=56):
    """Bean: 356 x 171 mm, its front edge drawn in left of the middle."""
    out = []
    a, b = 178 - k, 85.5 - k
    for i in range(n):
        t = 2 * math.pi * i / n
        c, s = math.cos(t), math.sin(t)
        x, y = a * math.copysign(abs(c) ** 0.92, c), b * math.copysign(abs(s) ** 0.92, s)
        if s < 0:
            y += (26 - 0.2 * k) * math.exp(-(((x + 18) / 62) ** 2)) * (-s)
            y += 14 * max(0.0, x / 178) * (-s)
        out.append((x + 6, y + REAR - 85.5))
    return out


def build(a, arts):
    m = materials(a)
    shell = panel(m, arts)
    parts = shell + sockets(m, arts, shell[1]) + stand(m)
    picture = SCREEN[1] * 1288 / 1024
    glass, edge = geo.crt_glass(SCREEN[0] + 2.6, SCREEN[1] + 2.6, 0, Y0 + 14.6, CZ, (picture, SCREEN[1]), m["screen"], m["tube"])
    parts.append(edge)
    for ob in parts:
        if ob.name.startswith("plamp"):
            tag("lamp_monitor", ob)
    lamps = {"lamp_monitor": {"on": "#7be04c", "saving": "#ffcf3a"}}  # owner's guide, chapter 1: green in use, yellow when saving power
    return {
        "controls": gather({"monitor": parts}, lamps, {}),
        "groups": {"monitor": parts}, "glass": glass, "ground": paint(m["case"]), "noao": (), "ao_size": {"monitor": (2048, 2048)},
        "far": lambda: far(m),
    }  # fmt: skip


def far(m):
    o = outline(0, 3)
    w = window(0, 3)
    rows = [(outline(40, 3, 105, 26), Y0 + 55), (outline(14, 3, 40, 8), Y0 + 45), (o, Y0 + 24), (o, Y0 + 4), (mix(o, w, 0.28), Y0), (w, Y0 + 13), (w, Y0 + 15.5)]
    out = [geo.loft("f", [geo.xz(p, y) for p, y in rows], m["case"], True, True)]
    loops = []
    for z in (16, 42, 80, 130, TOP - 6, TOP):
        a, b, _j, f, r = column(z)
        if z == TOP:
            a, b, f, r = a + 9, b - 9, f + 9, r - 9
        loops.append(geo.xy(geo.rrect(b - a, r - f, 13, 2, (a + b) / 2, (f + r) / 2), z))
    out.append(geo.loft("f", loops, m["case"], False, True))
    out.append(geo.loft("f", [geo.xy(foot(k, 28), z) for k, z in ((0, 0), (0, 5), (16, 14.6), (60, 19))], m["case"]))
    return out
