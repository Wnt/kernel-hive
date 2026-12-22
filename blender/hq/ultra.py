"""Sun Ultra 20 (2005, AMD Opteron) with the 19-inch LCD X7198A, Type 7 keyboard and mouse.

MEASURED  system unit 433.6 x 199.6 x 467.5 mm, "Just the Facts: Sun Ultra 20", table of
          dimensions, 13 Jan 2006 (Sun System Handbook 3.4). The User Guide 819-2146
          rounds the same figures to 435 x 200 x 470.
          Monitor 412.5 wide, 220 deep, 406.5-496.5 high, head 66 deep, picture
          376.3 x 301.1 mm: X7198A Owner's Guide and handbook page (NEC L194RH, 2005).
SCALED    front and rear layout off Sun's straight-on photos Ultra20_front_zoom.jpg and
          Ultra20_rear_zoom.jpg (2.42 and 2.33 px a mm); side seams off Ultra20_leftopen_zoom;
          side logo off Commons "Sun Ultra 20 Workstation (2005).jpeg"; monitor off the
          handbook's 365-1425 front, left and rear photos and figure 1-3 of its guide;
          keyboard off deskthority "Suntype7sf.jpg" with the 19.05 mm key pitch;
          mouse proportions off a dealer's photos of 371-0788.
ESTIMATED keyboard height and side profile, mouse size (62 x 113 x 37 mm), relief depths,
          stand position (440 mm of the 406-496 mm range), everything behind the mesh.
"""

import math

import geo
import keyboard as kb
import pipeline as pl
import sun
from parts import mark
from ultra_art import FRONT, IOLOW, IOTOP, LEDS, SLOTS, type7_keys

try:
    import bmesh
    import bpy
except ImportError:
    bmesh = bpy = None

W, D, H = 199.6, 467.5, 433.6
F, B = -D / 2, D / 2
X = (1, 0, 0)
BACK = (-1, 0, 0)


def materials(a):
    g = {"grain": a}
    m = {
        "silver": pl.material("silver", "#c3c4c6", 0.46, 0.25, **g),
        "galv": pl.material("galv", "#8c8d90", 0.44, 0.45, **g),
        "steel": pl.material("steel", "#c4c5c6", 0.32, 0.8),
        "dark": pl.material("dark", "#1a191b", 0.6),
        "door": pl.material("door", "#3b3d3d", 0.5, **g),
        "io": pl.material("io", "#aeb0b5", 0.5, **g),
        "meshb": pl.material("meshb", "#5d5c5e", 0.5, 0.4, tex=f"{a}/u20_mesh.png", blend=True),
        "mesh": pl.material("mesh", "#cfcecb", 0.42, 0.35, tex=f"{a}/u20_mesh.png", blend=True),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/u20_decals.png", blend=True),
        "print": pl.material("print", "#ffffff", 0.42, tex=f"{a}/u20_print.png"),
        "shell": pl.material("shell", "#c6c8cd", 0.42, 0.1, **g),
        "neck": pl.material("neck", "#87909c", 0.45, **g),
        "screen": pl.material("screen", "#15171a", 0.28),
        "tube": pl.material("tube", "#0b0c0d", 0.35),
        "kcase": pl.material("kcase", "#c0c6c5", 0.56, **g),
        "key": pl.material("key", "#d3d3cb", 0.5, tex=f"{a}/type7.png"),
        "keymod": pl.material("keymod", "#b3b6b2", 0.52, tex=f"{a}/type7.png"),
        "mouse": pl.material("mouse", "#b0b9b7", 0.4, 0.1, **g),
        "mlight": pl.material("mlight", "#cdcfcc", 0.5, **g),
        "cable": pl.material("cable", "#a5a8a6", 0.5),
        "black": pl.material("black", "#1c1c1e", 0.5),
    }
    for k, c in (("mesh", "#6b6a6b"), ("meshb", "#6b6a6b")):  # the far version's average
        m[k]["far"] = pl.srgb(c)[:3]
    return m


def paint(ob, m, arts, name):
    """Give a part a plain colour from the print sheet's swatches: no extra draw call."""
    u0, v0, u1, v1 = arts["sw_" + name][0]
    ob.data.materials.clear()
    ob.data.materials.append(m["print"])
    for p in ob.data.polygons:
        p.material_index = 0
    lay = pl.layer(ob.data, "art")
    for lp in lay.data:
        lp.uv = ((u0 + u1) / 2, (v0 + v1) / 2)
    return ob


def mesh_sheet(name, pts, y, mat, pitch=5.0, turn=False, at=(0, 0)):
    """Flat polygon in the front plane carrying the hexagon tile at true scale."""
    ob = geo.loft(name, [geo.xz(pts, y)], mat, True, False)
    lay = pl.layer(ob.data, "art")
    for lp in ob.data.loops:
        co = ob.data.vertices[lp.vertex_index].co
        a, b = (co.x - at[0]) / pitch, (co.z - at[1]) / pitch
        if turn:
            a, b = b, a
        lay.data[lp.index].uv = (a / 1.732, b)
    return ob


def px(x, y):
    """Pixel of Sun's front photo -> x, z in mm."""
    return -W / 2 + (x - 77) / 2.42, H - (y - 77) / 2.42


def rx(x, y):
    """Pixel of Sun's rear photo -> x, z (seen from behind, so x runs the other way)."""
    return W / 2 - (x - 75) / 2.33, H - (y - 73) / 2.335


def block(name, x0, x1, z0, z1, y0, y1, mat, r=0.5, seg=2):
    return geo.box(name, (abs(x1 - x0), y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, r, seg)


# --- system unit -----------------------------------------------------------

SLAB, FOOT = 18.4, 4.0  # front moulding's depth, height of the feet
MESH = (-84.9, 84.9, H - 417.8, H - 95.9)


def unit(m, arts):
    p = []
    xo, z0 = W / 2, FOOT
    y0, y1 = F + SLAB + 0.7, B
    # folded top cover, two side panels and the base rail, each with its own gap
    p.append(block("top", -xo, xo, H - 25.6, H, y0, y1, m["silver"], 1.6, 3))
    for s in (-1, 1):
        a, b = (s * xo, s * (xo - 9))
        p.append(block("side", a, b, z0 + 15.3, H - 26.2, y0 + 0.4, y1, m["silver"], 1.0, 2))
        p.append(block("rail", a - s * 0.6, b, z0, z0 + 14.8, y0, y1, m["silver"], 0.8, 2))
    p.append(block("floor", -xo + 5, xo - 5, z0 + 0.4, z0 + 10, y0, y1 - 1, m["galv"], 0.5, 1))
    p.append(block("core", -xo + 1.4, xo - 1.4, z0 + 9, H - 8, F + 60, B - 34, m["dark"], 0, 1))
    side = arts["side"]
    p.append(mark(m, arts, "side", 86, (-xo - 0.15, F + 0.485 * D, 236), (0, -1, 0)))
    assert side
    front(m, arts, p)
    rear(m, arts, p)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.append(geo.box("foot", (24, 24, FOOT + 1), (sx * 70, sy * 185, 0), m["dark"], 1, 1))
    return p


def hole(xa, ya, xb, yb, r=0.6):
    (x0, z1), (x1, z0) = px(xa, ya), px(xb, yb)
    return geo.prism("h", geo.rrect(x1 - x0, z1 - z0, r, 3, (x0 + x1) / 2, (z0 + z1) / 2), "y", F - 3, F + 40, None)


def front(m, arts, p):
    slab = geo.prism("slab", geo.rrect(W, H - FOOT, 2.6, 4, 0, (H + FOOT) / 2), "y", F, F + SLAB, m["silver"])
    geo.bevel(slab, 1.5, 3, 50)
    mx0, mx1, mz0, mz1 = MESH
    mesh_hole = geo.prism(
        "h", geo.rrect(mx1 - mx0, mz1 - mz0, 1.6, 3, 0, (mz0 + mz1) / 2), "y", F - 3, F + 40, None
    )
    geo.cut(slab, [mesh_hole])
    geo.cut(slab, [hole(155, 146, 480, 199, 1.0)])
    fire = []
    for a in (220, 268):
        (x0, z1), (x1, z0) = px(a, 264.6), px(a + 29, 281)
        fire.append(geo.prism("h", [(x0, z0), (x1 - 2, z0), (x1, z0 + 1.8), (x1, z1 - 1.8), (x1 - 2, z1), (x0, z1)],
                              "y", F - 3, F + 40, None))  # fmt: skip
    ports = [*fire, hole(322, 266, 355, 281, 0.2), hole(375.5, 266, 408, 281, 0.2), hole(423, 215.5, 482, 227, 2.3)]
    for x in (168.5, 195.5, 436, 467.5):
        cx, cz = px(x, 273)
        rad = 3.75 if x < 170 else 2.0 if x < 200 else 3.4
        ports.append(geo.cylinder("h", rad, F - 3, F + 40, "y", None, (cx, cz), 24))
    geo.cut(slab, ports, m["dark"])
    geo.shade(slab, math.radians(30))
    p.append(slab)
    # drive door behind its opening, eject bar, power button, status light
    (x0, z1), (x1, z0) = px(155, 146), px(480, 199)
    p.append(block("bay", x0 - 1, x1 + 1, z0 - 1, z1 + 1, F + 9, F + 16, m["dark"], 0, 1))
    p.append(block("door", x0 + 2.6, x1 - 2.6, z0 + 1.6, z1 - 2.4, F + 5, F + 11, m["door"], 0.7, 2))
    (x0, z1), (x1, z0) = px(424, 216.5), px(481, 226)
    ej = geo.prism("eject", geo.rrect(x1 - x0, z1 - z0, 1.9, 5, (x0 + x1) / 2, (z0 + z1) / 2), "y", F - 0.9, F + 8,
                   m["silver"])  # fmt: skip
    geo.bevel(ej, 0.6, 2, 50)
    p.append(ej)
    cx, cz = px(168.5, 273)
    p.append(geo.cylinder("pwr", 3.4, F - 1.1, F + 8, "y", m["silver"], (cx, cz), 28, 0.6))
    cx, cz = px(195.5, 273)
    p.append(paint(geo.cylinder("ok", 1.85, F + 0.1, F + 3, "y", None, (cx, cz), 18, 0.3), m, arts, "lime"))
    for a in (220, 268):
        (x0, z1), (x1, z0) = px(a, 264.6), px(a + 29, 281)
        p.append(block("fw", x0 + 2.6, x1 - 3.4, z0 + 2.7, z1 - 2.7, F + 1.2, F + 9, m["door"], 0.3, 1))
    for a in (322, 375.5):
        (x0, z1), (x1, z0) = px(a, 266), px(a + 33, 281)
        p.append(block("usb", x0 + 0.8, x1 - 0.8, z0 + 2.7, z0 + 4.6, F + 1.0, F + 9, m["door"], 0.2, 1))
    for x, c in ((436, "pink"), (467.5, "green")):
        p += jack(m, arts, px(x, 273), F, -1, c, 3.3)
    x, z, w, h = FRONT
    p.append(mark(m, arts, "front", h, (x + w / 2, F - 0.12, z + h / 2)))
    # mesh: two sheets, so the metal has a thickness when seen from the side
    pts = [(mx0 - 1, mz0 - 1), (mx1 + 1, mz0 - 1), (mx1 + 1, mz1 + 1), (mx0 - 1, mz1 + 1)]
    p.append(mesh_sheet("meshb", pts, F + 4.1, m["meshb"]))
    p.append(mesh_sheet("mesh", pts, F + 3.2, m["mesh"]))
    # dim shapes behind it: fan shroud, drive cage, cables' shadow
    p.append(block("cavity", mx0 - 1, mx1 + 1, mz0 - 1, mz1 + 1, F + 42, F + 44, m["dark"], 0, 1))
    p.append(block("cage", -74, 40, 205, 290, F + 26, F + 43, m["door"], 1, 1))
    p.append(block("cage", -68, 34, 214, 240, F + 22, F + 43, m["galv"], 1, 1))
    p.append(block("cage", -68, 34, 252, 278, F + 22, F + 43, m["galv"], 1, 1))
    ring = [geo.xz([(q * math.cos(t), 95 + q * math.sin(t)) for t in turn(28)], y)
            for q, y in ((60, F + 43), (60, F + 26), (54, F + 26), (54, F + 43))]  # fmt: skip
    p.append(geo.loft("fan", ring, m["door"], False, False))
    # badge, nameplate, sticker
    (x0, z1), (x1, z0) = px(262, 343), px(371, 398.5)
    p.append(paint(block("badge", x0, x1, z0, z1, F - 1.2, F + 3.4, m["dark"], 0.8, 2), m, arts, "slate"))
    p.append(face(m, arts, "badge", x0 + 0.7, x1 - 0.7, z0 + 0.7, z1 - 0.7, F - 1.32))
    (x0, z1), (x1, z0) = px(265, 1027), px(373, 1040)
    p.append(block("plate", x0, x1, z0, z1, F - 0.6, F + 3.4, m["steel"], 0.4, 2))
    p.append(face(m, arts, "name", x0 + 0.4, x1 - 0.4, z0 + 0.4, z1 - 0.4, F - 0.72))
    (x0, z1), (x1, z0) = px(307, 1093), px(330.5, 1122.5)
    p.append(face(m, arts, "opteron", x0, x1, z0, z1, F - 0.15))


def turn(n):
    return [2 * math.pi * i / n for i in range(n)]


def face(m, arts, name, x0, x1, z0, z1, y, right=X):
    return geo.decal(name, x1 - x0, z1 - z0, ((x0 + x1) / 2, y, (z0 + z1) / 2), right, (0, 0, 1), m["print"],
                     arts[name][0])  # fmt: skip


def jack(m, arts, at, y, s, colour, r=3.6):
    """Colour-coded 3.5 mm socket; s = -1 faces the front, 1 the rear."""

    def rings(prof):
        return [geo.xz([(at[0] + q * math.cos(t), at[1] + q * math.sin(t)) for t in turn(24)], y + s * d)
                for q, d in prof]  # fmt: skip

    body = geo.loft("jack", rings([(r, -2), (r, 0.5), (r - 0.3, 0.8), (1.9, 0.8), (1.75, 0.5), (1.75, -4)]),
                    None, False, False)  # fmt: skip
    if s < 0:
        return [paint(body, m, arts, colour)]
    rim = geo.loft("jrim", rings([(r + 1.0, -1), (r + 1.0, 0.3), (r + 0.1, 0.5), (r, 0)]), m["steel"], False, False)
    return [paint(body, m, arts, colour), rim, geo.cylinder("jh", 1.7, y - 3, y - 1.4, "y", m["dark"], at, 14)]


# --- rear panel --------------------------------------------------------------


def screw(m, x, z, y, r=3.3):
    return [
        geo.cylinder("sc", r, y - 1, y + 1.7, "y", m["steel"], (x, z), 14, 0.5),
        geo.cylinder("sd", r * 0.4, y + 1.2, y + 1.85, "y", m["dark"], (x, z), 6),
    ]


def rect(x0, x1, z0, z1, r=0.6, y0=B - 40, y1=B + 20, n=3):
    return geo.prism("h", geo.rrect(abs(x1 - x0), z1 - z0, r, n, (x0 + x1) / 2, (z0 + z1) / 2), "y", y0, y1, None)


def rear(m, arts, p):
    xo, y = W / 2, B - 2.2  # y: the galvanised panel, a little inside the folded rim
    pan = block("panel", -xo + 8, xo - 8, FOOT + 8, H - 10, B - 5, y, m["galv"], 0, 1)
    psu = [(125, 250), (470, 250), (470, 201), (1045, 201), (1062, 225), (1062, 800), (560, 792), (560, 765),
           (440, 708), (172, 705), (122, 620)]  # fmt: skip
    psu = [rx(70 + a / 3, 60 + b / 3) for a, b in psu]
    io = (*rx(105.5, 0)[:1], *rx(220, 0)[:1], rx(0, 713)[1], rx(0, 342)[1])
    slots = (*rx(105.5, 0)[:1], *rx(367, 0)[:1], rx(0, 1051)[1], rx(0, 717)[1])
    fan = (*rx(277, 0)[:1], *rx(482, 0)[:1], rx(0, 625)[1], rx(0, 421)[1])
    geo.cut(pan, [geo.prism("h", psu, "y", B - 40, B + 20, None)])
    geo.cut(pan, [rect(*io, 4)])
    geo.cut(pan, [rect(*slots, 4)])
    geo.cut(pan, [rect(*fan, 1)])
    p.append(pan)
    # folded rim: the top flange with mitred corners, side flanges and the steel base strip
    p.append(block("rimt", -xo + 1, xo - 1, H - 15, H - 1.2, B - 4, B - 0.6, m["silver"], 0.5, 1))
    p.append(block("rimb", -xo + 12, xo - 1, FOOT + 0.5, FOOT + 12.4, B - 4, B - 0.6, m["galv"], 0.5, 1))
    for s in (-1, 1):
        p.append(block("rims", s * (xo - 1), s * (xo - 11.8), FOOT + 1, H - 15.2, B - 4, B - 0.7, m["silver"], 0.4, 1))
        p.append(block("seam", s * (xo + 0.1), s * (xo - 11.8), H - 26, H - 25.4, B - 1, B - 0.5, m["dark"], 0, 1))
        a, b = (s * (xo - 2), H - 3), (s * (xo - 12), H - 15)
        p.append(geo.tube("mitre", [(a[0], B - 0.6, a[1]), (b[0], B - 0.6, b[1])], 0.35, m["dark"], 4, 1))
        p.append(geo.tube("weld", [(s * (xo - 11.9), B - 0.8, FOOT + 12), (s * (xo - 11.9), B - 0.8, H - 15)], 0.3,
                          m["dark"], 4, 1))  # fmt: skip
    power(m, arts, p, psu, y)
    backplate(m, arts, p, io)
    cards(m, arts, p, slots)
    fan_grid(m, arts, p, fan, y)
    for a, b, d in ((305, 222, 0), (1108, 292, 0), (137, 742, 0), (1110, 745, 0), (505, 1383, 0), (710, 110, 1.6),
                    (55, 180, 1.6), (1350, 188, 1.6), (72, 372, 1.6), (57, 548, 1.6), (70, 955, 1.6), (715, 1913, 0),
                    (70, 1778, 1.6), (70, 2525, 1.6), (57, 2667, 1.6), (183, 3030, 1.6), (712, 3030, 1.6),
                    (1240, 3030, 1.6)):  # fmt: skip
        p += screw(m, *rx(70 + a / 3, 60 + b / 3), y + d)
    for a, b in ((1370, 545), (1363, 2668)):  # captive thumbscrews with their lime collar
        x, z = rx(70 + a / 3, 60 + b / 3)
        p.append(paint(geo.cylinder("lime", 5.7, B - 1, B + 5, "y", None, (x, z), 26, 0.7), m, arts, "lime"))
        p += screw(m, x, z, B + 5, 3.6)
    x, z = rx(523.5, 595)
    p.append(block("lock", x - 1.6, x + 1.6, z - 4.5, z + 4.5, B - 1, B - 0.55, m["dark"], 0, 1))
    (x0, z1), (x1, z0) = rx(70 + 563 / 3, 60 + 793 / 3), rx(70 + 917 / 3, 60 + 1072 / 3)
    p.append(face(m, arts, "label", x1, x0, z0, z1, y + 0.9, BACK))
    x0, z0 = rx(367.5, 0)[0], rx(0, 1053)[1]
    p.append(face(m, arts, "slots", x0 - SLOTS[0], x0 - 0.3, z0, z0 + SLOTS[1], y + 0.15, BACK))
    for b in (912, 1792):  # clips stamped out of the panel
        x, z = rx(70 + 503 / 3, 60 + b / 3)
        p.append(block("clip", x - 3.4, x + 3.4, z - 4.4, z + 4.4, y - 1, y + 0.2, m["dark"], 0, 1))
        p.append(block("clip", x - 2.6, x + 2.6, z - 3.6, z + 3.8, y - 1, y + 0.7, m["galv"], 0.3, 1))


def power(m, arts, p, psu, y):
    p.append(mesh_sheet("psub", psu, y - 0.9, m["meshb"], 4.08, True))
    p.append(mesh_sheet("psu", psu, y, m["mesh"], 4.08, True))
    x0, x1 = min(q[0] for q in psu), max(q[0] for q in psu)
    z0, z1 = min(q[1] for q in psu), max(q[1] for q in psu)
    p.append(block("psuin", x0, x1, z0, z1, B - 33, B - 30, m["dark"], 0, 1))
    for a, b, w, h, c in ((620, 290, 90, 60, "blue"), (1000, 400, 90, 290, "yellow"), (760, 480, 100, 40, "copper"),
                          (470, 370, 60, 60, "copper"), (870, 430, 60, 70, "pink")):  # fmt: skip
        (u, v), k = rx(70 + a / 3, 60 + b / 3), 1 / 7
        bit = block("coil", u - w * k / 2, u + w * k / 2, v - h * k / 2, v + h * k / 2, B - 24, B - 10, None, 1, 1)
        p.append(paint(bit, m, arts, c))

    def solid(a0, b0, a1, b1):
        (u1, v1), (u0, v0) = rx(70 + a0 / 3, 60 + b0 / 3), rx(70 + a1 / 3, 60 + b1 / 3)
        p.append(block("blank", u0, u1, v0, v1, y - 1, y + 0.25, m["io"], 0.2, 1))

    solid(127, 494, 480, 592)
    solid(192, 300, 440, 496)
    solid(472, 203, 1040, 228)
    (u1, v1), (u0, v0) = rx(70 + 198 / 3, 60 + 320 / 3), rx(70 + 416 / 3, 60 + 490 / 3)
    p.append(block("iec", u0, u1, v0, v1, y - 1, y + 3, m["black"], 0.8, 2))
    c, w, h = ((u0 + u1) / 2, (v0 + v1) / 2), 23.5, 17.0
    pts = [(c[0] - w / 2, c[1] + h / 2), (c[0] - w / 2, c[1] - h / 2 + 5), (c[0] - w / 2 + 5, c[1] - h / 2),
           (c[0] + w / 2 - 5, c[1] - h / 2), (c[0] + w / 2, c[1] - h / 2 + 5), (c[0] + w / 2, c[1] + h / 2)]  # fmt: skip
    p.append(geo.prism("iecin", pts, "y", y + 2, y + 3.3, m["dark"]))
    for dx, dz in ((-7, 2), (7, 2), (0, -3)):
        p.append(block("pin", c[0] + dx - 1, c[0] + dx + 1, c[1] + dz - 3, c[1] + dz + 3, y + 2, y + 3.7, m["steel"], 0.3, 1))
    (u1, v1), (u0, v0) = rx(70 + 428 / 3, 60 + 413 / 3), rx(70 + 577 / 3, 60 + 520 / 3)
    p.append(block("sw", u0, u1, v0, v1, y - 1, y + 2, m["black"], 0.7, 2))
    rock = block("rock", u0 + 3, u1 - 3, v0 + 2.6, v1 - 2.6, y, y + 4.2, m["black"], 0.8, 2)
    p.append(geo.move(rock, rot=(0, 0, 9), about=((u0 + u1) / 2, y + 2, 0)))
    u, v = (u0 + u1) / 2, (v0 + v1) / 2
    p.append(block("one", u + 4.2, u + 4.8, v - 1.8, v + 1.8, y + 4, y + 4.75, m["io"], 0, 1))
    o = [geo.xz([(u - 4.4 + q * math.cos(t), v + q * math.sin(t)) for t in turn(16)], y + 3.9) for q in (1.8, 1.3)]
    p.append(geo.loft("nil", o, m["io"], False, False))


def backplate(m, arts, p, io):
    x1, x0, z0, z1 = io
    y = B - 9  # floor of the recess
    p.append(block("iow", x0, x1, z0, z1, y - 4, y - 1, m["dark"], 0, 1))
    p.append(block("iop", x0 + 4.2, x1 - 4, z0 + 1.6, z1 - 2, y - 2, y, m["io"], 0.4, 1))
    for a, b in ((x0 - 1, x0 + 1.2), (x1 - 1, x1 + 1)):
        p.append(block("iol", a, b, z0, z1, y - 2, B - 2.4, m["galv"], 0, 1))
    p.append(mark(m, arts, "ioname", 21, (rx(70 + 277 / 3, 0)[0], y + 0.15, rx(0, 60 + 1005 / 3)[1]), BACK))
    for key, (cx, zb, _, h) in (("iotop", IOTOP), ("iolow", IOLOW)):
        p.append(mark(m, arts, key, h, (cx, y + 0.15, zb + h / 2), BACK))
    # upright VGA socket
    x, z = rx(70 + 196 / 3, 60 + 1385 / 3)
    p.append(block("vgab", x - 5, x + 5, z - 17, z + 17, y - 1, y + 0.6, m["dark"], 4, 3))
    p.append(block("vga", x - 4.6, x + 4.6, z - 9.6, z + 9.6, y, y + 5.4, m["steel"], 1.6, 2))
    p.append(paint(block("vgaf", x - 3.6, x + 3.6, z - 8.4, z + 8.4, y + 1, y + 5.8, None, 1.2, 2), m, arts, "vga"))
    pins = [(x - 2.1 + 2.1 * c, z - 5.4 + 2.5 * r + 0.6 * c) for c in range(3) for r in range(5)]
    p += [block("pn", u - 0.4, u + 0.4, v - 0.4, v + 0.4, y + 5, y + 5.95, m["dark"], 0, 1) for u, v in pins]
    for s in (-1, 1):
        p += screw(m, x, z + s * 12.7, y + 2.6, 2.5)
    for a, c in ((197, "green"), (287, "blue"), (371, "pink")):
        p += jack(m, arts, rx(70 + a / 3, 560 + 63 / 3), y, 1, c)

    def usb(a, b, tongue):
        x, z = rx(70 + a / 3, 560 + b / 3)
        p.append(block("usb", x - 3.3, x + 3.3, z - 7, z + 7, y - 1, y + 3, m["steel"], 0.4, 1))
        p.append(block("usbh", x - 2.7, x + 2.7, z - 6.4, z + 6.4, y, y + 3.15, m["dark"], 0, 1))
        p.append(block("usbt", x + 0.2, x + 2.1, z - 5.6, z + 5.6, y, y + 3.3, m[tongue], 0, 1))

    for a, b in ((186, 205), (245, 205), (183, 365), (239, 365)):
        usb(a, b, "io" if b > 300 else "black")
    x, z = rx(70 + 318 / 3, 560 + 205 / 3)
    p.append(block("rj", x - 6.4, x + 6.4, z - 7.2, z + 7.2, y - 1, y + 3, m["steel"], 0.4, 1))
    p.append(block("rjh", x - 5, x + 5, z - 5.6, z + 5.6, y, y + 3.15, m["dark"], 0, 1))
    p += [block("rjc", x + 1.2, x + 4.4, z - 4 + i, z - 3.6 + i, y, y + 3.25, m["steel"], 0, 1) for i in range(8)]


def cards(m, arts, p, slots):
    x1, x0, z0, z1 = slots
    y = B - 8
    p.append(block("slotw", x0, x1, z0, z1, y - 4, y - 1, m["galv"], 0, 1))
    for a, b in ((x0 - 1, x0 + 1), (x1 - 1, x1 + 1)):
        p.append(block("slotl", a, b, z0, z1, y - 2, B - 2.4, m["galv"], 0, 1))
    xa, xb = rx(70 + 885 / 3, 0)[0], rx(70 + 160 / 3, 0)[0]
    for i in range(7):
        zt = rx(0, 560 + (511 + 141.6 * i) / 3)[1]
        zb = zt - 12.4
        p.append(block("slot", xa, xb, zb, zt, y - 2, y + (0.9 if i else 1.2), m["galv" if i else "black"], 0.5, 1))
        u0, u1 = rx(70 + 695 / 3, 0)[0], rx(70 + 228 / 3, 0)[0]
        if i < 6:
            rib = [(u0, y, zb - 3.4), (u1, y, zb - 3.4)]
            p.append(geo.tube("rib", rib, 1.3, m["steel"], 8, 1))
        if i:
            u2 = rx(70 + 480 / 3, 0)[0]
            for z in (zt - 1.6, zb + 2.2):
                p.append(geo.tube("rib", [(u2, y + 0.6, z), (u1, y + 0.6, z)], 0.75, m["steel"], 6, 1))
    z = rx(0, 560 + 552 / 3)[1]
    y += 1.2
    for a in (350, 636):  # the graphics card: two DVI and an S-video socket
        x = rx(70 + a / 3, 0)[0]
        p.append(block("dvi", x - 13, x + 13, z - 4.6, z + 4.6, y - 1, y + 4.6, m["steel"], 1.4, 2))
        p.append(paint(block("dvif", x - 11.6, x + 11.6, z - 3.4, z + 3.4, y, y + 5, None, 1, 2), m, arts, "cream"))
        for r in range(3):
            for c in range(8):
                u, v = x + 3.6 - 1.9 * c, z - 2 + 2 * r
                p.append(block("dp", u - 0.45, u + 0.45, v - 0.45, v + 0.45, y + 4.4, y + 5.12, m["dark"], 0, 1))
        p.append(block("dp", x + 6, x + 10, z - 0.3, z + 0.3, y + 4.4, y + 5.12, m["dark"], 0, 1))
        p.append(block("dp", x + 7.7, x + 8.3, z - 2, z + 2, y + 4.4, y + 5.12, m["dark"], 0, 1))
        for s in (-1, 1):
            p += screw(m, x + s * 16.4, z, y + 1.4, 2.4)
    x = rx(70 + 826 / 3, 0)[0]
    p.append(geo.cylinder("svid", 6, y - 1, y + 3, "y", m["steel"], (x, z), 24, 0.4))
    p.append(geo.cylinder("svin", 4.6, y, y + 3.2, "y", m["dark"], (x, z), 20))
    p.append(block("svk", x - 1.2, x + 1.2, z + 0.4, z + 2.6, y + 2, y + 3.4, m["black"], 0, 1))


def fan_grid(m, arts, p, fan, y):
    x1, x0, z0, z1 = fan
    n, cx, cz = 12, (x0 + x1) / 2, (z0 + z1) / 2
    st = (x1 - x0) / n
    for i in range(1, n):
        b = 0.75
        p.append(block("gv", x0 + i * st - b, x0 + i * st + b, z0, z1, B - 5, y - 0.1, m["galv"], 0, 1))
        p.append(block("gh", x0, x1, z0 + i * st - b, z0 + i * st + b, B - 5, y, m["galv"], 0, 1))
    for sx in (-1, 1):  # corners the punch leaves solid
        for sz in (-1, 1):
            u, v = cx + sx * (x1 - x0) / 2, cz + sz * (x1 - x0) / 2
            p.append(block("gc", min(u, u - sx * st), max(u, u - sx * st), min(v, v - sz * st), max(v, v - sz * st),
                           B - 5, y - 0.02, m["galv"], 0, 1))  # fmt: skip
    p.append(block("fanw", x0 - 2, x1 + 2, z0 - 2, z1 + 2, B - 30, B - 28, m["dark"], 0, 1))
    r = 47.0
    out = geo.rrect(96, 96, 6, 6, cx, cz)
    ring = [(cx + r * math.cos(t), cz + r * math.sin(t)) for t in (math.radians(-90 + 360 * (i + 0.5) / 28) for i in range(28))]
    p.append(paint(geo.loft("frame", [geo.xz(out, B - 9), geo.xz(ring, B - 9), geo.xz(ring, B - 28)], None, False, False),
                   m, arts, "white"))  # fmt: skip
    p.append(geo.cylinder("hub", 17, B - 26, B - 11, "y", m["black"], (cx, cz), 28, 1))
    p.append(geo.cylinder("hubl", 14.5, B - 12, B - 10.8, "y", m["io"], (cx, cz), 28))
    for i in range(7):
        a = 2 * math.pi * i / 7
        q = [(16, 0), (46, -7), (46, 13), (16, 9)]
        pts = [(cx + u * math.cos(a) - v * math.sin(a), cz + u * math.sin(a) + v * math.cos(a)) for u, v in q]
        bl = geo.prism("blade", pts, "y", B - 20, B - 18.6, m["black"])
        p.append(bl)


# --- 19-inch LCD -------------------------------------------------------------

MW, MH, TOP = 412.5, 337.5, 440.0
PIC = (376.3, 301.1)
MZ, TILT = TOP - MH, -2.0


def lcd_loops(seg, arc):
    ow, oh = PIC[0] + 2.4, PIC[1] + 2.4

    def lp(w, h, r, y, cz=0.0):
        return geo.xz(geo.rrect(w, h, r, seg, 0, cz), y)

    loops = [lp(ow, oh, 0.6, 5.5), lp(ow + 0.4, oh + 0.4, 0.8, 2), lp(ow + 3.2, oh + 3.2, 1.6, 0.2)]
    loops.append(lp(ow + 4, oh + 4, 2, 0))
    for i, y in geo.edge_arc(3.2, arc):
        loops.append(lp(MW - 2 * i, MH - 2 * i, 6 - i * 0.6, y))
    return loops, lp


def monitor(m, arts):
    loops, lp = lcd_loops(5, 4)
    loops += [lp(MW, MH, 6, 23), lp(MW - 1.2, MH - 1.2, 5.6, 23.5), lp(MW - 1.2, MH - 1.2, 5.6, 24.3)]
    loops += [lp(MW - 0.2, MH - 0.2, 6, 24.8), lp(MW - 1, MH - 1, 6, 36), lp(MW - 5, MH - 5, 6, 39.5)]
    loops += [lp(MW - 14, MH - 14, 8, 40.2)]
    zc = 22.0  # the electronics housing sits high
    for w, h, r, y in ((386, 262, 44, 40.6), (346, 224, 34, 44.6), (338, 216, 32, 52), (330, 208, 30, 59),
                       (318, 196, 26, 64), (300, 178, 20, 66), (281, 169, 10, 66.2), (279, 167, 9, 67.4)):  # fmt: skip
        loops.append(lp(w, h, r, y, zc))
    head = geo.loft("head", loops, m["shell"], False, True)
    geo.shade(head, math.radians(28))
    p = [head]
    glass, edge = geo.crt_glass(PIC[0] + 2.4, PIC[1] + 2.4, 0.0, 5.0, 0.0, PIC, m["screen"], m["tube"], 1)
    p.append(edge)
    # cooling slits all round the housing's foot, except along the bottom
    path = geo.rrect(366, 243, 40, 9, 0, zc)
    span = [(path[i], path[(i + 1) % len(path)]) for i in range(len(path))]
    walk, step = 0.0, 4.6
    for (xa, za), (xb, zb) in span:
        ln = math.hypot(xb - xa, zb - za)
        while walk < ln:
            x, z = xa + (xb - xa) * walk / ln, za + (zb - za) * walk / ln
            walk += step
            if z < zc - 104:
                continue
            nx, nz = (zb - za) / ln, -(xb - xa) / ln
            s = geo.box("slit", (15.5, 1.4, 1.7), (0, 0, -0.85), m["dark"], 0)
            geo.move(s, rot=(0, 0, 5.7))  # lies on the slope of the ring
            geo.move(s, (x, 42.7, z), (0, -math.degrees(math.atan2(nz, nx)), 0))
            p.append(s)
        walk -= ln
    p.append(mark(m, arts, "teal", 7.6, (0, -0.12, MH / 2 - 9)))
    # recess under the housing with the sockets, and the rating plate
    zb = -MH / 2
    for x, w, mat in ((118, 22, "black"), (102, 9, "black"), (-86, 26, "steel"), (-118, 19, "steel")):
        p.append(geo.box("sock", (w, 8, 9), (x, 43, zb + 58), m[mat], 0.8, 1))
        p.append(geo.box("sockh", (w - 5, 3, 1), (x, 43, zb + 57.6), m["dark"], 0, 1))
    p.append(geo.box("rate", (118, 0.5, 44), (124, 40.3, zb + 9), m["neck"], 0.2, 1))
    p.append(geo.decal("rl", 50, 21, (-124, 40.75, zb + 40), BACK, (0, 0, 1), m["print"], arts["label"][0]))
    for x in (-75, 75):
        p += screw(m, x, zb + 9, 39.6, 2.6)
    # button strip hanging under the chin
    for a, b in ((0, 28), (39, 58), (59, 86), (87, 111)):
        q = geo.box("btn", (b - a - 0.5, 9, 8.2), (-55.5 + (a + b) / 2, 7.5, zb - 8.6), m["silver"], 2.6, 3)
        p.append(q)
    p.append(geo.box("bar", (108, 7, 7), (0, 9.4, zb - 7.6), m["neck"], 1, 1))
    joy = geo.cylinder("joy", 4.6, 0.6, 9, "y", m["silver"], (-22, zb - 4.6), 20, 1.6)
    p.append(joy)
    p.append(mark(m, arts, "osd", 8, (0, 2.86, zb - 4.6)))
    p.append(paint(geo.box("led", (2.2, 1, 1.4), (36.4, 3.1, zb - 5.3), None, 0.3, 1), m, arts, "led"))
    p.append(geo.box("spine", (104, 14, 12), (0, 20, zb - 6), m["neck"], 1.5, 2))
    for ob in [*p, glass]:
        geo.move(ob, (0, 0, MZ + MH / 2), (TILT, 0, 0), (0, 60, 0))
    p += stand(m, arts)
    return p, glass


BASEY = 55.0  # base centre behind the bezel's face


def stand(m, arts):
    cover = [(151, 246), (153, 243), (152.5, 225), (151, 208), (144, 190), (134, 172), (133, 160), (137, 140),
             (157, 58), (155, 52), (113, 52), (96, 134), (90, 150), (91, 162), (112, 194), (117, 206), (123, 240),
             (126, 246)]  # fmt: skip
    col = geo.prism("cover", [(y, z) for y, z in reversed(cover)], "x", -61, 61, m["shell"])
    geo.bevel(col, 2.6, 3, 40)
    notch = geo.box("n", (38, 60, 16), (0, 150, 44), None, 2, 2)
    geo.cut(col, [notch], m["dark"])
    geo.shade(col, math.radians(35))
    p = [col]
    p.append(geo.prism("foot", [(112, 14), (100, 60), (95, 128), (118, 150), (146, 60), (150, 14)], "x", -48, 48, m["neck"]))
    geo.bevel(p[-1], 2, 2, 40)
    hub = [(104 + 0 * t, 0) for t in ()]
    n = 28
    hub = [(62 + 55 * math.cos(2 * math.pi * i / n), 214 + 55 * math.sin(2 * math.pi * i / n)) for i in range(n)]
    p.append(geo.prism("hub", hub, "x", -52, 52, m["shell"], 1.2, 2))
    p.append(geo.prism("web", [(100, 175), (125, 175), (135, 235), (100, 235)], "x", -50, 50, m["neck"]))
    disc = []
    for r, z in ((104, 0), (107.4, 1.2), (109.6, 4), (110, 7), (109.4, 10), (107, 12.6), (102, 14), (70, 15.6), (30, 16.4)):
        disc.append(geo.xy([(r * math.cos(t), BASEY + r * math.sin(t)) for t in turn(72)], z))
    base = geo.loft("base", disc, m["shell"])
    geo.shade(base, math.radians(40))
    p.append(base)
    # logo on the sloping back of the cover: it leans from (157, 58) to (137, 140)
    d = (137 - 157, 140 - 58)
    t = 0.72
    p.append(mark(m, arts, "violet", 36, (0, 157 + d[0] * t + 0.35, 58 + d[1] * t + 0.1), BACK, (0, d[0], d[1])))
    return p


# --- Type 7 keyboard ---------------------------------------------------------

KW, KY0, KY1 = 494.0, -80.0, 73.6


def keyboard(m, arts):
    keys, white = type7_keys(), arts["type7"]["white"]
    kb.assign(keys, arts["type7"])
    ox = -(18 * kb.U + 16 + 4 * kb.U - 8 - 2 * kb.U) / 2
    for k in keys:
        k.x += ox
    ang, zc, yc = 6.6, 31.0, 22.0
    t = math.tan(math.radians(ang))

    def top(y):
        return zc + (y - yc) * t

    prof = [(KY0 + 5, 2), (KY0 + 0.6, 7), (KY0, top(KY0) - 5), (KY0 + 3.4, top(KY0 + 3.4))]
    prof += [(KY1 - 5, top(KY1 - 5)), (KY1, top(KY1) - 6), (KY1, 8), (KY1 - 4, 2)]
    body = geo.prism("kbcase", prof, "x", -KW / 2, KW / 2, m["kcase"])
    geo.bevel(body, 2.6, 4, 28)
    groups = {}
    for k in keys:
        cx = k.x + k.w / 2
        gx = 0 if cx < ox - 8 else 1 if cx < ox + 15 * kb.U else 2 if cx < ox + 18 * kb.U + 9 else 3
        key = (gx, k.y >= 0)
        if k.y < 0 and gx == 0:
            key = (gx, 0, k.w > 20)
        elif k.y < 0 and gx == 1:
            key = (gx, 0, int((k.x - ox - 36) // (4 * kb.U + 8)))
        elif gx == 2 and k.y >= 0:
            key = (gx, 1, 0 if k.y < 2 * kb.U else 1 if k.y < 4 * kb.U else 2)
        groups.setdefault(key, []).append(k)
    for g in groups.values():
        geo.cut(body, [kb.tilt_onto(kb.well(g, -9, 20), ang, yc, zc)], m["dark"])
    capo = kb.caps("caps", keys, {"a": m["key"], "m": m["keymod"]}, white, sun.TOPCUT, 8.6)
    geo.move(capo, (0, 0, -4.4))
    kb.tilt_onto(capo, ang, yc, zc)
    up = (0, math.cos(math.radians(ang)), math.sin(math.radians(ang)))
    y = KY1 - 22.6
    p = [body, capo, mark(m, arts, "teal", 11.7, (1, KY1 - 9.6, top(KY1 - 9.6) + 0.15), X, up)]
    p.append(geo.decal("leds", *LEDS, (3, y, top(y) + 0.15), X, up, m["print"], arts["leds"][0]))
    for x in (-140, 60):  # USB sockets in the back edge
        p.append(geo.box("kusb", (13, 1.4, 5.8), (x, KY1 + 0.2, 17), m["dark"], 0.2, 1))
    for sx in (-1, 1):
        for y in (KY0 + 14, KY1 - 14):
            p.append(geo.box("kfoot", (30, 12, 3), (sx * 195, y, 0), m["dark"], 0.8, 1))
    return p


# --- mouse -------------------------------------------------------------------

ML = 56.5


def egg(k=1.0, n=56):
    """Plan outline, cable end at +y: narrow shoulders, a slight waist, full heel."""
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        c, s = math.cos(a), math.sin(a)
        y = ML * math.copysign(abs(s) ** (0.8 if s > 0 else 0.92), s)
        w = 27.6 + 3.4 * (1 / (1 + math.exp((y + 6) / 11)))  # shoulders to heel
        w -= 1.0 * math.exp(-(((y - 12) / 15) ** 2))
        out.append((k * w * math.copysign(abs(c) ** (0.7 if s > 0 else 0.86), c), k * y))
    return out


def seam(y):
    """Height of the line between the light flanks and the shell."""
    if y < -42:
        return 2.6
    return 2.6 + 13.4 * math.sin(math.pi / 2 * min(1.0, (y + 42) / 38)) - max(0.0, y - 10) * 0.13


def crown(y):
    return 36.5 - 0.0062 * (y + 10) ** 2 + 0.000022 * (y + 10) ** 3


def dome(k, y):
    s = seam(y / max(k, 0.2) if k > 0.6 else y)
    return s + (crown(y) - s) * max(0.0, 1 - k**2.5) ** (1 / 2.0)


def over(x, y):
    """Shell height above a point: find the outline scale that passes through it."""
    ring, best = egg(1, 180), 0.0
    a = math.atan2(y, x)
    for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1], strict=True):
        a0, a1 = math.atan2(y0, x0), math.atan2(y1, x1)
        if a1 < a0:
            a1 += 2 * math.pi
        b = a if a >= a0 - 1e-9 else a + 2 * math.pi
        if a0 - 1e-9 <= b <= a1 + 1e-9:
            f = (b - a0) / max(a1 - a0, 1e-9)
            best = math.hypot(x, y) / math.hypot(x0 + (x1 - x0) * f, y0 + (y1 - y0) * f)
            break
    return dome(min(best, 1), y)


def drape(name, w, h, cx, cy, mat, uv, lift=0.2, n=10):
    """A print that follows the mouse's back."""
    bm = bmesh.new()
    lay = bm.loops.layers.uv.new("art")
    u0, v0, u1, v1 = uv
    grid = []
    for j in range(n + 1):
        ys = [(cx + w * (i / n - 0.5), cy + h * (j / n - 0.5)) for i in range(n + 1)]
        grid.append([bm.verts.new((x, y, over(x, y) + lift)) for x, y in ys])
    for j in range(n):
        for i in range(n):
            f = bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
            f.smooth = True
            for lp, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)), strict=True):
                lp[lay].uv = (u0 + (u1 - u0) * a / n, v0 + (v1 - v0) * b / n)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(mat)
    return ob


def drop(k, n=28):
    """Teardrop round the wheel: blunt at the cable end, pointed toward the palm."""
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        t = (1 + math.sin(a)) / 2  # 0 at the point, 1 in front
        out.append((k * 8.8 * math.cos(a) * t**0.75, 32.5 + k * 21.5 * math.sin(a)))
    return out


def mouse(m, arts):
    low = [geo.xy(egg(0.93), 0.8), geo.xy(egg(0.965), 1.6)]
    low += [geo.xy(egg(0.985), lambda x, y: 1.6 + (seam(y) - 1.6) * 0.45), geo.xy(egg(0.995), lambda x, y: seam(y) - 0.1)]
    base = geo.loft("mlow", low, m["mlight"], True, False)
    gap = [geo.xy(egg(0.995), lambda x, y: seam(y) - 0.1), geo.xy(egg(0.975), lambda x, y: seam(y) + 0.1),
           geo.xy(egg(0.975), lambda x, y: seam(y) + 0.6), geo.xy(egg(0.998), lambda x, y: seam(y) + 0.7)]  # fmt: skip
    groove = geo.loft("mgap", gap, m["dark"], False, False)
    ups = [geo.xy(egg(0.998), lambda x, y: seam(y) + 0.7)]
    for k in (0.998, 0.99, 0.972, 0.945, 0.905, 0.85, 0.78, 0.69, 0.58, 0.45, 0.3, 0.14):
        ups.append(geo.xy(egg(k), lambda x, y, k=k: dome(k, y) + 0.7 * k))
    shell = geo.loft("mtop", ups, m["mouse"], False, True)
    for o in (base, groove, shell):
        geo.shade(o, math.radians(50))
    p = [base, groove, shell]

    def lifted(k, h):
        return geo.xy(drop(k), lambda x, y: over(x, y) + 0.7 * min(1.0, math.hypot(x / 28, y / ML)) + h)

    p.append(geo.loft("drim", [lifted(1.06, -1), lifted(1.06, 0.12), lifted(0.9, 0.12)], m["dark"], False, False))
    isle = geo.loft("drop", [lifted(1, -1), lifted(1, 0.35), lifted(0.96, 0.6), lifted(0.75, 0.7), lifted(0.4, 0.75)],
                    m["mlight"], False, True)  # fmt: skip
    geo.shade(isle, math.radians(50))
    p.append(isle)
    wy = 42.0
    z = over(0, wy) + 1.0
    well = [geo.xy([(4.7 * math.cos(t), wy + 8.2 * math.sin(t)) for t in turn(24)], lambda x, y: over(x, y) + h)
            for h in (0.2, 1.25)]  # fmt: skip
    p.append(geo.loft("wwell", well, m["dark"]))
    pts = [(wy + (10.4 - 0.4 * (i % 2)) * math.cos(t), z - 7.6 + (10.4 - 0.4 * (i % 2)) * math.sin(t))
           for i, t in enumerate(turn(48))]  # fmt: skip
    p.append(geo.prism("wheel", pts, "x", -3.0, 3.0, m["black"], 0.5, 1))
    rect, asp = arts["teal"]
    p.append(drape("mlogo", 35, 35 / asp, 0, -24, m["decal"], rect, 0.75))
    p.append(geo.cylinder("boot", 2.7, ML - 4, ML + 7, "y", m["cable"], (0, 10), 14, 0.6))
    return p


# --- silhouettes for the far version -----------------------------------------


def far_unit(m):
    return [
        geo.prism("f", geo.rrect(W, H - FOOT, 2.6, 1, 0, (H + FOOT) / 2), "y", F, B, m["silver"]),
        geo.box("f", (150, 390, FOOT), (0, 0, 0), m["dark"], 0),
    ]


def far_monitor(m):
    loops, lp = lcd_loops(2, 1)
    loops += [lp(MW, MH, 6, 36), lp(386, 262, 44, 40.6, 22), lp(338, 216, 32, 52, 22), lp(290, 172, 18, 67, 22)]
    p = [geo.loft("f", loops, m["shell"], False, True), geo.box("f", (112, 22, 11), (0, 14, -MH / 2 - 9), m["neck"], 0)]
    for o in p:
        geo.move(o, (0, 0, MZ + MH / 2), (TILT, 0, 0), (0, 60, 0))
    col = [(151, 246), (151, 208), (134, 172), (133, 160), (157, 58), (150, 14), (112, 14), (100, 60), (92, 150),
           (66, 180), (66, 240)]  # fmt: skip
    p.append(geo.prism("f", list(reversed(col)), "x", -58, 58, m["shell"]))
    disc = [geo.xy([(r * math.cos(t), BASEY + r * math.sin(t)) for t in turn(28)], z) for r, z in ((109, 0), (110, 7), (103, 14))]
    p.append(geo.loft("f", disc, m["shell"]))
    return p


def far_keyboard(m):
    ob = geo.prism("f", [(-247, KY0), (247, KY0), (247, KY1), (-247, KY1)], "z", 2, 30, m["kcase"])
    for v in ob.data.vertices:
        if v.co.z > 10:
            v.co.z = 23.5 + (v.co.y - KY0) * 0.112
    return [ob]


def far_mouse(m):
    lo = [geo.xy(egg(0.97, 16), 1), geo.xy(egg(1, 16), 10)]
    lo += [geo.xy(egg(k, 16), lambda x, y, k=k: dome(k, y) + 0.5) for k in (0.85, 0.5, 0.2)]
    return [geo.loft("f", lo, m["mouse"])]
