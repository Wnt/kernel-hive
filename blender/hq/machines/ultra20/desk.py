"""Sun Ultra 20 (2005, AMD Opteron) with the 24.1-inch LCD X7197A, Type 7 keyboard and mouse.

MEASURED  system unit 433.6 x 199.6 x 467.5 mm, "Just the Facts: Sun Ultra 20", table of
          dimensions, 13 Jan 2006 (Sun System Handbook 3.4). The User Guide 819-2146
          rounds the same figures to 435 x 200 x 470.
          Monitor 588 wide, 277 deep, 468-513 high, picture 518.4 x 324.0 mm (1920 x 1200):
          X7197A Owner's Guide and handbook page (part 365-1423). Sun's own list of displays
          for the Ultra 20 has it, and it is the only 16:10 one: the guest runs 1280 x 800.
SCALED    front and rear layout off Sun's straight-on photos Ultra20_front_zoom.jpg and
          Ultra20_rear_zoom.jpg (2.42 and 2.33 px a mm); side seams off Ultra20_leftopen_zoom;
          side logo off Commons "Sun Ultra 20 Workstation (2005).jpeg"; monitor off the
          handbook's front and rear photos of 365-1423 and the guide's side view, figure 1-6;
          keyboard off deskthority "Suntype7sf.jpg" with the 19.05 mm key pitch;
          mouse proportions off a dealer's photos of 371-0788.
ESTIMATED keyboard height and side profile, mouse size (62 x 113 x 37 mm), relief depths,
          stand position (508 mm of the 468-513 mm range), monitor's
          foot thickness, everything behind the mesh.
"""

import math

import geo
import keyboard as kb
import pipeline as pl
from machines.ultra20 import ports
import sun
from parts import mark
from machines.ultra20 import live
from machines.ultra20.art import FRONT, IOLOW, IOTOP, LEDS, LEDX, SLOTS, type7_keys

try:
    import bmesh
    import bpy
except ImportError:
    bmesh = bpy = None

W, D, H = 199.6, 456.0, 433.6  # Sun gives 467.5 deep, thumbscrews included; the body scales to 456 in side photos
F, B = -D / 2, D / 2
X = (1, 0, 0)
BACK = (-1, 0, 0)


def materials(a):
    g = {"grain": a}
    m = {
        "silver": pl.material("silver", "#b6b7ba", 0.44, 0.25, normal=0.1, **g),
        "galv": pl.material("galv", "#a2a3a6", 0.42, 0.4, normal=0.1, **g),
        "steel": pl.material("steel", "#c4c5c6", 0.32, 0.8),
        "dark": pl.material("dark", "#161517", 0.6),
        "door": pl.material("door", "#29292b", 0.6),
        "io": pl.material("io", "#bfc1c6", 0.5),
        "meshb": pl.material("meshb", "#5d5c5e", 0.5, 0.4, tex=f"{a}/u20_mesh.png", blend=True),
        "mesh": pl.material("mesh", "#cfcecb", 0.42, 0.35, tex=f"{a}/u20_mesh.png", blend=True),
        # the supply's mesh has a material of its own: joined with the front one it pulled the middle of that surface
        # backwards, and the viewer then drew the dark rear sheet over the silver front sheet
        "meshp": pl.material("meshp", "#cfcecb", 0.42, 0.35, tex=f"{a}/u20_mesh.png", blend=True),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/u20_decals.png", blend=True),
        "print": pl.material("print", "#ffffff", 0.42, tex=f"{a}/u20_print.png"),
        "shell": pl.material("shell", "#929bb3", 0.38, 0.25, normal=0.07, **g),
        "indigo": pl.material("indigo", "#32335f", 0.22),
        "vent": pl.material("vent", "#ffffff", 0.5, 0.1, tex=f"{a}/u20_vent.png"),
        "neck": pl.material("neck", "#87909c", 0.45, normal=0.1, **g),
        "screen": pl.material("screen", "#15171a", 0.28),
        "tube": pl.material("tube", "#0b0c0d", 0.35),
        "kcase": pl.material("kcase", "#b7bcb9", 0.56, normal=0.2, **g),
        "key": pl.material("key", "#cbcbc2", 0.5, tex=f"{a}/type7.png"),
        "keymod": pl.material("keymod", "#a7aaa5", 0.52, tex=f"{a}/type7.png"),
        "mouse": pl.material("mouse", "#abb1b0", 0.36, 0.1, normal=0.04, **g),
        "mlight": pl.material("mlight", "#c3c6c3", 0.45, normal=0.05, **g),
        "cable": pl.material("cable", "#a5a8a6", 0.5),
    }
    m["black"] = m["dark"]  # one draw call less
    for k, c in (("mesh", "#5d5d5f"), ("meshb", "#5d5d5f"), ("meshp", "#b2b1b2")):  # the far version's average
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


class Parts(dict):
    """Lists of objects by real part, so the closed and the opened machine share one drawing.
    "shell" and "fake" exist only while closed: solid sides, and dark shapes behind the mesh."""

    def __missing__(self, key):
        self[key] = []
        return self[key]


def unit(m, arts):
    p = Parts()
    shell(m, arts, p["shell"])
    front(m, arts, p)
    rear(m, arts, p)
    feet(m, p["case"])
    return [ob for part in p.values() for ob in part]


def feet(m, p):
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.append(geo.box("foot", (24, 24, FOOT + 1), (sx * 70, sy * 185, 0), m["dark"], 1, 1))


def shell(m, arts, p):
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
    geo.cut(p[-1], [block("h", -72, 72, 378, 411, F + 40, F + 190, None, 0, 1)])  # room for the DVD tray
    p.append(mark(m, arts, "side", 86, (-xo - 0.15, 0, 236), (0, -1, 0)))


def hole(xa, ya, xb, yb, r=0.6):
    (x0, z1), (x1, z0) = px(xa, ya), px(xb, yb)
    return geo.prism("h", geo.rrect(x1 - x0, z1 - z0, r, 3, (x0 + x1) / 2, (z0 + z1) / 2), "y", F - 3, F + 40, None)


def front(m, arts, by):
    p, io, fake = by["bezel"], by["io"], by["fake"]
    slab = geo.prism("slab", geo.rrect(W, H - FOOT, 2.6, 4, 0, (H + FOOT) / 2), "y", F, F + SLAB, m["silver"])
    geo.bevel(slab, 1.5, 3, 50)
    mx0, mx1, mz0, mz1 = MESH
    mesh_hole = geo.prism("h", geo.rrect(mx1 - mx0, mz1 - mz0, 1.6, 3, 0, (mz0 + mz1) / 2), "y", F - 3, F + 40, None)
    geo.cut(slab, [mesh_hole])
    geo.cut(slab, [hole(155, 146, 480, 199, 1.0)], m["dark"])  # black sides, as in Sun's photo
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
    mats = {"tray": m["door"], "well": m["dark"], "wheel": m["steel"]}
    moving, still = live.tray(
        mats, (x0 + x1) / 2, F + 11, z0, F + 17
    )  # only while closed: the opened machine has its drive
    fake += [*moving, *still]
    for a, b, c, d in ((x0 - 1, x0 + 2.4, z0, z1), (x1 - 2.4, x1 + 1, z0, z1), (x0, x1, z1 - 2.2, z1 + 1),
                       (x0, x1, z0 - 1, z0 + 0.3)):  # fmt: skip
        fake.append(block("fill_lip", a, b, c, d, F + 9, F + 18, m["dark"], 0, 1))
    by["drive"].append(block("live_tray_cd", x0 + 2.6, x1 - 2.6, z0 + 1.6, z1 - 2.4, F + 5, F + 11, m["door"], 0.7, 2))
    (x0, z1), (x1, z0) = px(424, 216.5), px(481, 226)
    ej = geo.prism("live_button_cd", geo.rrect(x1 - x0, z1 - z0, 1.9, 5, (x0 + x1) / 2, (z0 + z1) / 2), "y", F - 0.9, F + 8,
                   m["silver"])  # fmt: skip
    geo.bevel(ej, 0.6, 2, 50)
    p.append(ej)
    cx, cz = px(168.5, 273)
    io.append(geo.cylinder("pwr", 3.4, F - 1.1, F + 8, "y", m["silver"], (cx, cz), 28, 0.6))
    cx, cz = px(195.5, 273)
    io.append(paint(geo.cylinder("live_lamp_power", 1.85, F + 0.1, F + 3, "y", None, (cx, cz), 18), m, arts, "oklens"))
    for a in (220, 268):
        (x0, z1), (x1, z0) = px(a, 264.6), px(a + 29, 281)
        io.append(block("fw", x0 + 2.6, x1 - 3.4, z0 + 2.7, z1 - 2.7, F + 1.2, F + 9, m["door"], 0.3, 1))
        io.append(block("fwr", x1 - 0.35, x1 - 0.05, z0 + 2, z1 - 2, F + 0.3, F + 5, m["steel"], 0, 1))
    for a in (322, 375.5):
        (x0, z1), (x1, z0) = px(a, 266), px(a + 33, 281)
        io.append(block("usb", x0 + 0.8, x1 - 0.8, z0 + 2.7, z0 + 4.6, F + 1.0, F + 9, m["door"], 0.2, 1))
        for u in (0.3, 0.62):  # what shows of the contacts
            q = x0 + (x1 - x0) * u
            io.append(
                paint(block("pin", q, q + 1.1, z0 + 0.3, z0 + 0.8, F + 1.6, F + 6, None, 0, 1), m, arts, "copper")
            )
    for x, c in ((436, "pink"), (467.5, "green")):
        io += jack(m, arts, px(x, 273), F, -1, c, 3.3)
    x, z, w, h = FRONT
    p.append(mark(m, arts, "front", h, (x + w / 2, F - 0.12, z + h / 2)))
    # mesh: two sheets, so the metal has a thickness when seen from the side
    pts = [(mx0 - 1, mz0 - 1), (mx1 + 1, mz0 - 1), (mx1 + 1, mz1 + 1), (mx0 - 1, mz1 + 1)]
    p.append(mesh_sheet("meshb", pts, F + 4.1, m["meshb"]))
    p.append(mesh_sheet("mesh", pts, F + 3.2, m["mesh"]))
    for ob in p[-2:]:  # both face the visitor: the far version's shade is measured on that side
        if ob.data.polygons[0].normal.y > 0:
            ob.data.flip_normals()
    # dim shapes behind it: fan shroud, drive cage, cables' shadow
    fake.append(block("cavity", mx0 - 1, mx1 + 1, mz0 - 1, mz1 + 1, F + 42, F + 44, m["dark"], 0, 1))
    fake.append(block("cage", -74, 40, 205, 290, F + 26, F + 43, m["dark"], 1, 1))
    for a in (-1, 1):  # black liner between the mesh and the drive bay
        fake.append(block("liner", a * (mx1 + 1), a * (mx1 - 0.6), mz0, mz1, F + 5, F + 43, m["dark"], 0, 1))
        z = mz1 - 0.6 if a > 0 else mz0 - 1
        fake.append(block("liner", mx0, mx1, z, z + 1.6, F + 5, F + 43, m["dark"], 0, 1))
    fake.append(block("cage", -68, 34, 214, 240, F + 22, F + 43, m["dark"], 1, 1))
    fake.append(block("cage", -68, 34, 252, 278, F + 22, F + 43, m["dark"], 1, 1))
    ring = [geo.xz([(q * math.cos(t), 95 + q * math.sin(t)) for t in turn(28)], y)
            for q, y in ((60, F + 43), (60, F + 26), (54, F + 26), (54, F + 43))]  # fmt: skip
    fake.append(geo.loft("fan", ring, m["black"], False, False))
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
        return [geo.xz([(at[0] + q * math.cos(t), at[1] + q * math.sin(t)) for t in turn(16)], y + s * d)
                for q, d in prof]  # fmt: skip

    body = geo.loft("jack", rings([(r, -2), (r, 0.5), (r - 0.3, 0.8), (1.9, 0.8), (1.75, 0.5), (1.75, -4)]),
                    None, False, False)  # fmt: skip
    if s < 0:
        return [paint(body, m, arts, colour)]
    rim = geo.loft("jrim", rings([(r + 1.0, -1), (r + 1.0, 0.3), (r + 0.1, 0.5), (r, 0)]), m["steel"], False, False)
    return [paint(body, m, arts, colour), rim, geo.cylinder("jh", 1.7, y - 3, y - 1.4, "y", m["dark"], at, 14)]


# --- rear panel --------------------------------------------------------------


def screw(m, x, z, y, r=3.3):
    def ring(q, d):
        return geo.xz([(x + q * math.cos(t), z + q * math.sin(t)) for t in turn(12)], y + d)

    return [
        geo.loft("sc", [ring(r, -1), ring(r, 1.1), ring(r * 0.72, 1.7)], m["steel"], False, True),
        geo.cylinder("sd", r * 0.34, y + 1.2, y + 1.85, "y", m["dark"], (x, z), 6),
    ]


def rect(x0, x1, z0, z1, r=0.6, y0=B - 40, y1=B + 20, n=3):
    return geo.prism("h", geo.rrect(abs(x1 - x0), z1 - z0, r, n, (x0 + x1) / 2, (z0 + z1) / 2), "y", y0, y1, None)


PHILLIPS = ((305, 222), (1108, 292), (137, 742), (1110, 745), (57, 548), (57, 2667), (1350, 188))


def rear(m, arts, by):
    p = by["case"]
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
    power(m, arts, by["psu"], psu, y)
    backplate(m, arts, by, io)
    cards(m, arts, by, slots)
    fan_grid(m, arts, by, fan, y)
    for a, b, d in ((305, 222, 0), (1108, 292, 0), (137, 742, 0), (1110, 745, 0), (505, 1383, 0), (710, 110, 1.6),
                    (55, 180, 1.6), (1350, 188, 1.6), (72, 372, 1.6), (57, 548, 1.6), (70, 955, 1.6), (715, 1913, 0),
                    (70, 1778, 1.6), (70, 2525, 1.6), (57, 2667, 1.6), (183, 3030, 1.6), (712, 3030, 1.6),
                    (1240, 3030, 1.6)):  # fmt: skip
        at = rx(70 + a / 3, 60 + b / 3)
        if (a, b) in PHILLIPS:
            p += ports.phillips(m, arts, *at, y + d, 3.7 if d == 0 else 3.0)
        else:
            p += ports.rivet(m, *at, y + d)
    for a, b in ((1370, 545), (1363, 2668)):  # captive thumbscrews with their lime collar
        x, z = rx(70 + a / 3, 60 + b / 3)
        by["thumbs"].append(
            paint(geo.cylinder("lime", 5.7, B - 1, B + 10.5, "y", None, (x, z), 26, 0.7), m, arts, "lime")
        )
        by["thumbs"] += ports.phillips(m, arts, x, z, B + 10.5, 3.6, 0.9)
    x, z = rx(523.5, 595)
    p.append(block("lock", x - 1.6, x + 1.6, z - 4.5, z + 4.5, B - 1, B - 0.55, m["dark"], 0, 1))
    (x0, z1), (x1, z0) = rx(70 + 563 / 3, 60 + 793 / 3), rx(70 + 917 / 3, 60 + 1072 / 3)
    pts = geo.rrect(x0 - x1, z1 - z0, 1.6, 3, (x0 + x1) / 2, (z0 + z1) / 2)
    p.append(ports.plate(m, arts, "label", pts, y + 0.9))
    x0, z0 = rx(367.5, 0)[0], rx(0, 1053)[1]
    p.append(face(m, arts, "slots", x0 - SLOTS[0], x0 - 0.3, z0, z0 + SLOTS[1], y + 0.15, BACK))
    for b in (912, 1792):  # clips stamped out of the panel
        x, z = rx(70 + 503 / 3, 60 + b / 3)
        p.append(block("clip", x - 3.4, x + 3.4, z - 4.4, z + 4.4, y - 1, y + 0.2, m["dark"], 0, 1))
        p.append(block("clip", x - 2.6, x + 2.6, z - 3.6, z + 3.8, y - 1, y + 0.7, m["galv"], 0.3, 1))


def psx(x, y):
    """Pixel of the enlarged power-supply close-up -> x, z."""
    return rx(110 + (x - 864) * 0.382, 125 + (y - 1277) * 0.382)


def power(m, arts, p, psu, y):
    (u, v), z = psx(1027, 1461), rx(0, 60 + 541 / 3)[1]  # the inlet goes through the mesh: a hole reached by a slit
    q, edge = ports.chamfer(u, v, 28, 21, 1, 5), rx(70 + 123.4 / 3, 0)[0]
    psu = [*psu, (edge, z - 0.05), (u, z - 0.05), (u, q[0][1]), q[0], *q[:0:-1], (u + 0.1, q[0][1]), (u + 0.1, z + 0.05),
           (edge, z + 0.05)]  # fmt: skip
    p.append(mesh_sheet("psub", psu, y - 0.9, m["meshp"], 4.08, True))
    p.append(mesh_sheet("psu", psu, y, m["meshp"], 4.08, True))
    x0, x1 = min(q[0] for q in psu), max(q[0] for q in psu)
    z0, z1 = min(q[1] for q in psu), max(q[1] for q in psu)
    p.append(block("psuin", x0, x1, z0, z1, B - 33, B - 30, m["dark"], 0, 1))
    for a, b, w, h, c in ((620, 290, 90, 60, "blue"), (1000, 400, 90, 290, "yellow"), (760, 480, 100, 40, "copper"),
                          (470, 370, 60, 60, "copper"), (870, 430, 60, 70, "pink")):  # fmt: skip
        (u, v), k = rx(70 + a / 3, 60 + b / 3), 1 / 7
        bit = block("coil", u - w * k / 2, u + w * k / 2, v - h * k / 2, v + h * k / 2, B - 27, B - 18, None, 1, 1)
        p.append(paint(bit, m, arts, c))

    def solid(a0, b0, a1, b1):
        (u1, v1), (u0, v0) = rx(70 + a0 / 3, 60 + b0 / 3), rx(70 + a1 / 3, 60 + b1 / 3)
        p.append(block("blank", u0, u1, v0, v1, y - 1, y + 0.25, m["io"], 0.2, 1))

    solid(127, 494, 480, 592)
    solid(192, 300, 440, 496)
    geo.cut(p[-1], [geo.prism("h", ports.chamfer(*psx(1027, 1461), 28, 21, 1, 5), "y", B - 40, B + 20, None)])
    solid(472, 203, 1040, 228)
    p += ports.inlet(m, *psx(1027, 1461), y)
    p += ports.mains_switch(m, arts, *psx(1196, 1515), y)
    for q in (1080, 1115, 1150):  # hooks above the mesh, and the comb at its side
        x, z = psx(q, 1306)
        p.append(block("hook", x - 1.6, x + 1.6, z - 2.4, z + 2.4, y - 0.2, y + 0.1, m["dark"], 0, 1))
        p.append(block("hook", x - 1.0, x + 1.2, z - 2.6, z + 1.0, y - 0.2, y + 0.8, m["steel"], 0.3, 1))
    for q in (1446, 1493, 1541, 1591, 1640, 1690):
        x, z = psx(1706, q)
        p.append(block("comb", x - 3.6, x + 3.4, z + 1.6, z + 2.3, y - 0.2, y + 0.1, m["dark"], 0, 1))
        p.append(geo.tube("comb", [(x + 3.2, y, z + 1.3), (x - 3.4, y, z + 1.3)], 0.5, m["steel"], 5, 1))


def backplate(m, arts, by, io):
    p, case = by["ports"], by["case"]
    x1, x0, z0, z1 = io
    y = B - 9  # floor of the recess
    by["fake"].append(block("iow", x0, x1, z0, z1, y - 9, y - 7, m["dark"], 0, 1))

    def at(x, y):  # pixel of the socket close-up
        return rx(105 + x * 0.1302, 470 + y * 0.1302)

    jacks = [(at(a, 855), c) for a, c in ((238, "green"), (462, "blue"), (688, "pink"))]
    usbs = [(at(a, b), b > 1500) for a, b in ((196, 1220), (350, 1220), (196, 1628), (344, 1628))]
    net, vga = at(556, 1220), at(234, 396)
    iop = block("iop", x0 + 4.2, x1 - 4, z0 + 1.6, z1 - 2, y - 2, y, m["io"], 0.4, 1)
    holes = [rect(u - 2.8, u + 2.8, v - 6.6, v + 6.6, 0.1, n=1) for (u, v), _ in usbs]
    holes += [geo.cylinder("h", 2.4, y - 9, y + 9, "y", None, q, 10) for q, _ in jacks]
    geo.cut(iop, [*holes, rect(net[0] - 6.3, net[0] + 6.3, net[1] - 7, net[1] + 7, 0.1, n=1)])
    case.append(iop)
    for a, b in ((x0 - 1, x0 + 1.2), (x1 - 1, x1 + 1)):
        case.append(block("iol", a, b, z0, z1, y - 2, B - 2.4, m["galv"], 0, 1))
    case.append(mark(m, arts, "ioname", 20.6, (rx(70 + 277 / 3, 0)[0], y + 0.15, rx(0, 60 + 1005 / 3)[1]), BACK))
    for key, (cx, zb, _, h) in (("iotop", IOTOP), ("iolow", IOLOW)):
        case.append(mark(m, arts, key, h, (cx, y + 0.15, zb + h / 2), BACK))
    p += ports.vga(m, arts, *vga, y)
    for q, c in jacks:
        p += jack(m, arts, q, y, 1, c)
    for q, white in usbs:
        p += ports.usb(m, arts, *q, y, white)
    p += ports.rj45(m, arts, *net, y)


def cards(m, arts, by, slots):
    p, card = by["case"], by["card"]
    x1, x0, z0, z1 = slots
    y = B - 8
    by["fake"].append(block("slotw", x0, x1, z0, z1, y - 4, y - 1, m["galv"], 0, 1))
    for a, b in ((x0 - 1, x0 + 1), (x1 - 1, x1 + 1)):
        p.append(block("slotl", a, b, z0, z1, y - 2, B - 2.4, m["galv"], 0, 1))
    xa, xb = rx(70 + 885 / 3, 0)[0], rx(70 + 160 / 3, 0)[0]
    for i in range(7):
        zt = rx(0, 560 + (511 + 141.6 * i) / 3)[1]
        zb = zt - 12.4
        (p if i else card).append(
            block("slot", xa, xb, zb, zt, y - 2, y + (0.9 if i else 1.2), m["galv" if i else "black"], 0.5, 1)
        )
        u0, u1 = rx(70 + 695 / 3, 0)[0], rx(70 + 228 / 3, 0)[0]
        if i < 6:
            rib = [(u0, y, zb - 3.4), (u1, y, zb - 3.4)]
            p.append(geo.tube("rib", rib, 1.3, m["steel"], 8, 1))
        if i:
            u2 = rx(70 + 480 / 3, 0)[0]
            for z in (zt - 1.6, zb + 2.2):
                p.append(geo.tube("rib", [(u2, y + 0.6, z), (u1, y + 0.6, z)], 0.75, m["steel"], 6, 1))
    y += 1.2

    def at(x, y):  # pixel of the bracket close-up
        return rx(110 + (x - 864) * 0.2257, 720 + (y - 1046) * 0.2257)

    for a in (1206, 1623):  # the graphics card: two DVI and an S-video socket
        card.extend(ports.dvi(m, arts, *at(a, 1149), y))
    card.extend(ports.svideo(m, arts, *at(1908, 1157), y))
    x, z = at(938, 1163)
    card.append(geo.cylinder("slotm", 2.2, y - 0.4, y + 0.06, "y", m["steel"], (x, z), 14))
    card.append(geo.cylinder("slotm", 1.7, y - 0.4, y + 0.1, "y", m["dark"], (x, z), 14))


def fan_grid(m, arts, by, fan, y):
    p, fake = by["case"], by["fake"]
    x1, x0, z0, z1 = fan
    cx, cz, st = (x0 + x1) / 2, (z0 + z1) / 2, (x1 - x0) / 12
    p.append(ports.fan_grille(m, x0, z0, st, y))

    def at(x, y):  # pixel of the grille close-up
        return rx(265 + (x - 864) * 0.2083, 415 + y * 0.2083)

    for b in (100, 912):  # the fan bracket's snaps come through four openings
        (u0, v1), (u1, v0) = at(866, b - 55), at(950, b + 52)
        p.append(paint(block("snap", u1, u0, v0 + 1, v1, y - 0.5, y + 0.9, None, 0.6, 1), m, arts, "white"))
        pts = [
            at(*q)
            for q in ((1888, b - 30), (1910, b - 57), (1954, b - 57), (1954, b + 55), (1908, b + 55), (1888, b + 24))
        ]
        p.append(geo.prism("snaph", pts, "y", y - 0.3, y + 0.08, m["dark"]))
        (u0, v1), (u1, v0) = at(1840, b - 35), at(1893, b + 34)
        p.append(paint(block("snap", u1, u0, v0, v1, y - 0.5, y + 0.9, None, 0.5, 1), m, arts, "white"))
    fake.append(block("fanw", x0 - 2, x1 + 2, z0 - 2, z1 + 2, B - 30, B - 28, m["dark"], 0, 1))
    r = 46.0
    out = geo.rrect(92, 92, 5, 6, cx, cz)
    ring = [
        (cx + r * math.cos(t), cz + r * math.sin(t))
        for t in (math.radians(-90 + 360 * (i + 0.5) / 28) for i in range(28))
    ]
    fake.append(paint(geo.loft("frame", [geo.xz(out, B - 9), geo.xz(ring, B - 9), geo.xz(ring, B - 28)], None, False, False),
                   m, arts, "white"))  # fmt: skip
    fake.append(geo.cylinder("hub", 17, B - 26, B - 11, "y", m["black"], (cx, cz), 24))
    disc = [(cx + 14.2 * math.cos(t), cz + 14.2 * math.sin(t)) for t in turn(24)]
    fake.append(ports.plate(m, arts, "fanlbl", disc, B - 10.8))
    for i in range(7):
        a = 2 * math.pi * i / 7
        q = [(16, 0), (46, -7), (46, 13), (16, 9)]
        pts = [(cx + u * math.cos(a) - v * math.sin(a), cz + u * math.sin(a) + v * math.cos(a)) for u, v in q]
        fake.append(geo.prism("blade", pts, "y", B - 20, B - 18.6, m["black"]))


# --- 24.1-inch LCD X7197A ------------------------------------------------------

MW, MH, TOP = 588.0, 388.0, 508.0
PIC, PICZ = (518.4, 324.0), 1.5  # picture, and its centre above the head's
BALL1, BALL2 = (85.0, 195.0), (134.0, 246.0)  # hinge axes: behind the bezel's face, below the head's top
OUTER = ((268, 265), (266, 169), (257, 102), (232, 57), (187, 30), (112, 18), (0, 13))  # vent field, half outline
INNER = ((176, 265), (172, 169), (167, 124), (147, 84), (112, 62), (67, 51), (0, 47))
LEG = ((0, 240), (70, 239), (130, 234), (187, 222), (232, 198), (257, 160), (268, 118), (275, 80), (279, 52))
FOOTY, FOOTX = 90.0, 282.0


def sm(x, d):
    """Pixel of Sun's front photo of the monitor -> x, z from the head's centre."""
    return (x - 748.5) / 2.38, MH / 2 - (d - 22) / 2.38


def curve(pts, per=4):
    """Catmull-Rom through 2D points."""
    p = [(2 * pts[0][0] - pts[1][0], 2 * pts[0][1] - pts[1][1]), *pts]
    p.append((2 * pts[-1][0] - pts[-2][0], 2 * pts[-1][1] - pts[-2][1]))
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:], strict=False):
        for s in range(per):
            t = s / per
            out.append(tuple(
                0.5 * (2 * b[i] + (c[i] - a[i]) * t + (2 * a[i] - 5 * b[i] + 4 * c[i] - d[i]) * t * t
                       + (3 * b[i] - a[i] - 3 * c[i] + d[i]) * t**3) for i in (0, 1)))  # fmt: skip
    return [*out, pts[-1]]


def arch(half, per=4):
    """Mirror a half outline to a whole arch, left foot to right foot, in head coordinates."""
    c = curve(half, per)
    return [(-x, MH / 2 - d) for x, d in c] + [(x, MH / 2 - d) for x, d in reversed(c[:-1])]


def lcd_loops(seg, arc):
    def lp(w, h, r, y, cz=0.0):
        return geo.xz(geo.rrect(w, h, r, seg, 0, cz), y)

    (w, h), z = PIC, PICZ
    loops = [lp(w + 1, h + 1, 0.6, 8.6, z), lp(w + 2.4, h + 2.4, 0.8, 5.2, z), lp(w + 8, h + 8, 1.4, 3.4, z)]
    loops += [lp(w + 9, h + 9, 1.6, 2.4, z), lp(w + 17, h + 16.4, 2, 0.6, z), lp(w + 18, h + 17.4, 2.2, 0, z)]
    for i, y in geo.edge_arc(1.8, arc):
        loops.append(lp(MW - 2 * i, MH - 2 * i, 4 - i * 0.6, y))
    return loops, lp


def vent(rows, mat, pitch=2.7):
    """The perforated field between the two arches; the holes stay square, as punched."""
    bm = bmesh.new()
    lay = bm.loops.layers.uv.new("art")
    vs = [[bm.verts.new(p) for p in r] for r in rows]
    for a, b in zip(vs, vs[1:], strict=False):
        for i in range(len(a) - 1):
            f = bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
            f.smooth = True
            for c in f.loops:
                c[lay].uv = (c.vert.co.x / pitch, c.vert.co.z / pitch)
    me = bpy.data.meshes.new("vent")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("vent", me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(mat)
    return ob


def housing(m, n=6, per=4, field="vent"):
    """Electronics housing: an arch swelling from the slab's back to a flat face."""
    a, b = arch(OUTER, per), arch(INNER, per)
    rows = []
    for k in range(n + 1):
        t = k / n
        y = 34.5 + 29.5 * math.sin(math.pi / 2 * min(1, t * 1.04)) ** 0.9
        rows.append(
            geo.xz([(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t) for p, q in zip(a, b, strict=True)], y)
        )
    out = [vent(rows, m[field])]
    out.append(geo.loft("hface", [rows[-1]], m["shell"], True, False))
    ledge = [r[0] for r in rows] + [r[-1] for r in reversed(rows)]
    out.append(geo.loft("ledge", [ledge], m["shell"], True, False))
    return out


def monitor(m, arts):
    loops, lp = lcd_loops(4, 3)
    loops += [lp(MW, MH, 4, 11), lp(MW - 2.4, MH - 2.4, 3.4, 11.4), lp(MW - 2.4, MH - 2.4, 3.4, 13.2)]
    loops += [lp(MW, MH, 4, 13.6), lp(MW, MH, 4, 31), lp(MW - 2, MH - 2, 3.4, 33.6), lp(MW - 6, MH - 6, 3, 34.4)]
    head = geo.loft("head", loops, m["shell"], False, True)
    geo.shade(head, math.radians(28))
    glass, edge = geo.crt_glass(PIC[0] + 1, PIC[1] + 1, 0.0, 8.0, PICZ, PIC, m["screen"], m["tube"], 1)
    p = [head, edge, *housing(m)]
    p.append(mark(m, arts, "side", 17.4, (*sm(745, 0)[:1], -0.12, sm(0, 46)[1])))
    top = MH / 2
    p.append(geo.box("grip", (53, 9, 5), (0, 27, top - 3.4), m["steel"], 1.6, 2))
    # buttons along the chin
    z = sm(0, 920)[1]
    for x, r, h in (
        (535, 5.4, 2.4),
        (645, 3.3, 1.6),
        (743, 7.6, 3.0),
        (838, 2.9, 1.6),
        (898, 5.0, 2.4),
        (957, 2.9, 1.6),
    ):
        x = sm(x, 0)[0]
        p.append(geo.cylinder("btn", r, -h, 2, "y", m["silver"], (x, z), 20, 0.7))
        p.append(geo.cylinder("ring", r + 0.7, -0.15, 1, "y", m["neck"], (x, z), 24))
    for what, x, rad in (("monitor", 715, 1.3), ("source_0", 559, 0.8), ("source_1", 576, 0.8)):
        lamp = geo.cylinder("live_lamp_" + what, rad, -0.5, 1, "y", None, (sm(x, 0)[0], z), 10)
        p.append(paint(lamp, m, arts, "monlens"))
    p.append(mark(m, arts, "osd", 12, (0, -0.1, z)))
    # back: logo, mounting plate, rating label, connector block, cable clips
    p.append(mark(m, arts, "side", 60.4, (4, 64.3, top - 86), BACK))
    p.append(block("plate", -111, 111, top - 244, top - 123, 63, 67.5, m["shell"], 0.8))
    for x, d in ((-102, 131), (0, 131), (102, 131), (-102, 234), (102, 234)):
        p += screw(m, x, top - d, 67.5, 3.4)
    swell = [geo.xz(geo.rrect_n(w, h, r, 5, 5, -26, top - 316), y) for w, h, r, y in
             ((440, 104, 50, 34), (432, 96, 47, 39), (412, 80, 39, 43.4), (370, 50, 24, 46), (330, 24, 11, 46.8))]  # fmt: skip
    p.append(geo.loft("swell", swell, m["shell"], False, True))
    geo.shade(p[-1], math.radians(50))
    w = arts["rating"][1]
    p.append(geo.decal("rating", 34 * w, 34, (0, 47.1, top - 297), BACK, (0, 0, 1), m["print"], arts["rating"][0]))
    p.append(block("usbblk", 138, 259, top - 387, top - 297, 33, 54, m["shell"], 3, 3))
    for d in (307, 332):
        for y in (40, 47):
            p.append(geo.box("usock", (1.2, 5, 13), (259, y, top - d - 14), m["dark"], 0.2, 1))
    p.append(geo.box("usockb", (1.2, 11, 11), (259, 43.5, top - 370), m["dark"], 0.4, 1))
    p.append(geo.box("usockt", (1.6, 6, 6), (259, 43.5, top - 367.5), m["neck"], 0.4, 1))
    for x in (101, 51, 1, -50, -100, -152, -203):
        q = [(x - 8.6, top - 380), (x - 10, top - 362), (x - 6, top - 338), (x - 3.4, top - 328), (x, top - 325.4),
             (x + 3.4, top - 328), (x + 6, top - 338), (x + 10, top - 362), (x + 8.6, top - 380)]  # fmt: skip
        p.append(geo.pipe("clip", [*q, q[0], q[1]], 0.95, 49.6, m["steel"], 5))
        p.append(block("cliph", x - 8, x + 8, top - 382, top - 378, 34, 50, m["shell"], 0.8, 1))
    for ob in [*p, glass]:
        geo.move(ob, (0, 0, TOP - top), (TILT, 0, 0), (0, BALL1[0], top - BALL1[1]))
    p += stand(m, arts)
    return p, glass


TILT = -2.0


def lathe_x(name, prof, y, z, mat, n=20):
    """Turned part on an axis along x: prof is (x, radius)."""
    return geo.loft(
        name, [geo.yz([(y + r * math.cos(a), z + r * math.sin(a)) for a in turn(n)], x) for x, r in prof], mat
    )


def ribbon(m, name, pts, width, thick, y0, lean, round_=1):
    """Flat bent bar: follows pts in x, z while its depth position leans with height."""
    loops = []
    for i, (x, z) in enumerate(pts):
        (xa, za), (xb, zb) = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        ln = math.hypot(xb - xa, zb - za)
        nx, nz = -(zb - za) / ln, (xb - xa) / ln
        y = y0 + (z - LEG[-1][1]) * lean
        sec = geo.rrect(width, thick, thick * 0.42, 2)
        if not round_:
            sec = [(a * width / 2, b * thick / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        loops.append([(x + nx * v, y + u, z + nz * v) for u, v in sec])
    ob = geo.loft(name, [[geo.Vector(q) for q in lp] for lp in loops], m["shell"])
    geo.shade(ob, math.radians(50))
    return ob


def bow(chord, height, n=22, y=0.0, drop=0.0):
    """Circular segment on its chord: the side view of a foot, as (y, z)."""
    r = (chord * chord / 4 + height * height) / (2 * height)
    a = math.asin(min(1, chord / 2 / r))
    return [
        (y + r * math.sin(-a + 2 * a * i / n), height - r + r * math.cos(-a + 2 * a * i / n) + drop)
        for i in range(n + 1)
    ]


def leg_path(per):
    c = curve(LEG, per)
    return [(-x, z) for x, z in reversed(c)] + c[1:]


def stand(m, arts, base=None):
    """`base` draws one foot; the X7203A stands on the same arch with feet of its own."""
    (y1, d1), (y2, d2) = BALL1, BALL2
    z1, z2 = TOP - d1, TOP - d2
    p = []
    for y, z in ((y1, z1), (y2, z2)):  # barrels with softly tapered ends
        p.append(lathe_x("barrel", [(-88, 8), (-87, 10.6), (-83, 12.6), (-64, 15), (64, 15), (83, 12.6), (87, 10.6), (88, 8)],
                         y, z, m["shell"]))  # fmt: skip
        geo.shade(p[-1], math.radians(40))
    p.append(lathe_x("arbor", [(-52, 15.5), (-51, 16), (51, 16), (52, 15.5)], y2, z2, m["silver"]))
    # the link: a dog bone round both axes
    ang = math.atan2(z2 - z1, y2 - y1)
    ln, bone = math.hypot(y2 - y1, z2 - z1), []
    for i in range(13):
        a = math.pi / 2 + math.pi * i / 12
        bone.append((16 * math.cos(a), 16 * math.sin(a)))
    bone += [(ln * 0.4, -9.5), (ln * 0.7, -9.5)]
    bone += [
        (
            ln + 12 * math.cos(-math.pi / 3 + 2 * math.pi / 3 * i / 6),
            12 * math.sin(-math.pi / 3 + 2 * math.pi / 3 * i / 6),
        )
        for i in range(7)
    ]
    bone += [(ln * 0.7, 9.5), (ln * 0.4, 9.5)]
    c, s = math.cos(ang), math.sin(ang)
    p.append(
        geo.prism("link", [(y1 + u * c - v * s, z1 + u * s + v * c) for u, v in bone], "x", -62, 62, m["silver"], 1, 2)
    )
    p.append(block("carrier", -60, 60, z1 - 12, z1 + 12, 66, y1, m["neck"], 2))
    for x in (-60, 60):
        p.append(block("lug", x - 8, x + 8, LEG[0][1] - 1, z2 - 2, y2 - 12, y2 + 10, m["shell"], 2))
    p.append(ribbon(m, "leg", leg_path(4), 62, 7.4, FOOTY, 0.225))
    for sx in (-1, 1):
        p += (base or foot)(m, arts, sx)
    return p


def foot(m, arts, sx):
    x = sx * FOOTX
    rim = geo.prism("rim", bow(277, 64, 26, FOOTY), "x", x - 11, x + 11, m["indigo"])
    geo.bevel(rim, 5, 3, 40)
    geo.shade(rim, math.radians(50))
    p = [rim]
    for s in (-1, 1):
        q = geo.prism("cheek", bow(204, 47, 22, FOOTY, 0.6), "x", x + s * 9, x + s * 11.9, m["shell"])
        geo.bevel(q, 0.7, 1, 40)
        p.append(q)
        p.append(mark(m, arts, "side", 17, (x + s * 12.1, FOOTY, 23), (0, s, 0)))
    return p


# --- Type 7 keyboard ---------------------------------------------------------

KW, KY0, KY1 = 494.0, -80.0, 73.6
KPORT = 46.0  # hub socket the mouse is plugged into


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

    lid = [(KW - 9, 6, 1.6), (KW - 5, 6, 2.6), (KW - 3.4, 6.4, -11.4), (KW - 5, 6, -11.0), (KW - 5, 6, -10.4)]
    lid += [(KW - 1.2, 7, -10.0), (KW, 7.4, -8.8), (KW, 7.4, -2.6), (KW - 1.2, 7, -0.8), (KW - 4, 6, 0)]
    yc0, deep, loops = (KY0 + KY1) / 2, KY1 - KY0, []
    for w, rad, dz in lid:
        pts = geo.rrect(w, w - KW + deep, rad, 4, 0, yc0)
        loops.append(geo.xy(pts, dz if dz > 0 else (lambda x, y, dz=dz: top(y) + dz)))
    body = geo.loft("kbcase", loops, m["kcase"])
    geo.shade(body, math.radians(35))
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
    capo = kb.caps("caps", keys, {"a": m["key"], "m": m["keymod"]}, white, sun.TOPCUT, 8.6, fine=True, seg=2)
    bm = geo.bmesh.new()  # one band less round each cap's foot, which the well hides: 2 500 triangles
    bm.from_mesh(capo.data)
    geo.bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < 0.01], context="VERTS")
    for v in bm.verts:
        if v.co.z < 2.01:
            v.co.z = 0
    bm.to_mesh(capo.data)
    bm.free()
    geo.move(capo, (0, 0, -4.4))
    kb.tilt_onto(capo, ang, yc, zc)
    up = (0, math.cos(math.radians(ang)), math.sin(math.radians(ang)))
    y = KY1 - 22.6
    p = [body, capo, mark(m, arts, "teal", 13.0, (1, KY1 - 9.6, top(KY1 - 9.6) + 0.15), X, up)]
    p.append(geo.decal("leds", *LEDS, (3, y, top(y) + 0.15), X, up, m["print"], arts["leds"][0]))
    for what, x in LEDX.items():  # the lenses of the lock lamps stand in the strip
        lamp = geo.cylinder("live_lamp_" + what, 0.9, -0.5, 0.3, "z", None, (3 - LEDS[0] / 2 + x, 0), 12)
        for v in lamp.data.vertices:
            v.co.y, v.co.z = v.co.y * up[1] - v.co.z * up[2] + y, v.co.z * up[1] + v.co.y * up[2] + top(y)
        p.append(paint(lamp, m, arts, "kblens"))
    for x in (KPORT, -41):  # hub sockets in the back edge; the mouse uses one
        p.append(geo.box("kusb", (15, 1.6, 7), (x, KY1 - 2.2, 12), m["steel"], 0.4, 1))
        p.append(geo.box("kusbh", (13, 1.8, 5), (x, KY1 - 2.0, 13), m["dark"], 0, 1))
    p.append(geo.box("kbay", (54, 3, 19), (154, KY1 - 3.7, 1.8), m["dark"], 0.8, 1))
    p.append(geo.box("kdoor", (22, 1.4, 11), (-73, KY1 - 2.5, 5), m["kcase"], 0.4, 1))
    for sx in (-1, 1):
        for y in (KY0 + 14, KY1 - 14):
            p.append(geo.box("kfoot", (30, 12, 3), (sx * 195, y, 0), m["dark"], 0.8, 1))
    return p


# --- mouse -------------------------------------------------------------------

ML = 56.5


def egg(k=1.0, n=56):
    """Plan outline, cable end at +y."""
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        c, s = math.cos(a), math.sin(a)
        y = ML * math.copysign(abs(s) ** (0.8 if s > 0 else 0.92), s)
        w = 28.6 + 2.6 * math.exp(-(((y + 12) / 26) ** 2))  # fullest under the palm
        out.append((k * w * math.copysign(abs(c) ** (0.7 if s > 0 else 0.86), c), k * y))
    return out


def seam(y):
    """Height of the line between the light flanks and the shell: low at the heel, up at the waist."""
    return 2.2 + 14.6 / (1 + math.exp(-(y + 17) / 6.5)) - 0.03 * max(0.0, y)


def crown(y):
    return 36.5 - 0.0053 * (y + 10) ** 2 + 0.000022 * (y + 10) ** 3


def dome(k, y):
    w = k**3
    s = seam(y / max(k, 0.5)) * w + 9.0 * (1 - w)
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
        out.append((k * 7.6 * math.cos(a) * t**0.5, 32.5 + k * 21.5 * math.sin(a)))
    return out


def optics(m, arts, rim):
    """Underside with the window of the optical sensor: a round hollow with the lens, open to a wedge the light falls through."""
    r, cy = 3.4, 3.4
    arc = [math.radians(-30 + 240 * i / 12) for i in range(13)]
    key = [(r * math.cos(t), cy + r * math.sin(t)) for t in arc] + [(-3.1, -5.5), (3.1, -5.5)]
    bm = bmesh.new()
    edges = []
    for loop in (rim, [(x, y, 0.8) for x, y in key]):
        vs = [bm.verts.new(q) for q in loop]
        edges += [bm.edges.new(q) for q in zip(vs, vs[1:] + vs[:1], strict=True)]
    bmesh.ops.triangle_fill(bm, use_beauty=True, edges=edges, normal=(0, 0, -1))
    for f in bm.faces:
        if f.normal.z > 0:
            f.normal_flip()
    me = bpy.data.meshes.new("munder")
    bm.to_mesh(me)
    bm.free()
    under = bpy.data.objects.new("munder", me)
    bpy.context.collection.objects.link(under)
    me.materials.append(m["mlight"])
    wall = geo.loft("mwell", [geo.xy(key, 0.8), geo.xy(key, 5.0)], m["dark"], False, True)
    wall.data.flip_normals()  # seen from inside
    wedge = [(-1.7, 2.4), (1.7, 2.4), (2.7, -5.1), (-2.7, -5.1)]
    lamp = geo.prism("live_lamp_mouse", wedge, "z", 3.2, 4.0, None)
    return [under, wall, paint(lamp, m, arts, "mouselens")]


def mouse(m, arts):
    low = [geo.xy(egg(0.97), 0.8), geo.xy(egg(1.0), 1.8)]
    low += [
        geo.xy(egg(1.018), lambda x, y: 1.8 + (seam(y) - 1.8) * 0.4),
        geo.xy(egg(0.995), lambda x, y: seam(y) - 0.1),
    ]
    base = geo.loft("mlow", low, m["mlight"], False, False)
    gap = [geo.xy(egg(0.995), lambda x, y: seam(y) - 0.1), geo.xy(egg(0.975), lambda x, y: seam(y) + 0.1),
           geo.xy(egg(0.975), lambda x, y: seam(y) + 0.6), geo.xy(egg(0.998), lambda x, y: seam(y) + 0.7)]  # fmt: skip
    groove = geo.loft("mgap", gap, m["dark"], False, False)
    ups = [geo.xy(egg(0.998), lambda x, y: seam(y) + 0.7)]
    for k in (0.998, 0.99, 0.972, 0.945, 0.905, 0.85, 0.78, 0.69, 0.58, 0.45, 0.3, 0.14):
        ups.append(geo.xy(egg(k), lambda x, y, k=k: dome(k, y) + 0.7 * k))
    shell = geo.loft("mtop", ups, m["mouse"], False, True)
    for o in (base, groove, shell):
        geo.shade(o, math.radians(50))
    p = [base, groove, shell, *optics(m, arts, low[0])]

    def lifted(k, h):
        return geo.xy(drop(k), lambda x, y: over(x, y) + 0.7 * min(1.0, math.hypot(x / 28, y / ML)) + h)

    p.append(geo.loft("drim", [lifted(1.06, -1), lifted(1.06, 0.12), lifted(0.9, 0.12)], m["dark"], False, False))
    isle = geo.loft("drop", [lifted(1, -1), lifted(1, 0.35), lifted(0.96, 0.6), lifted(0.75, 0.7), lifted(0.4, 0.75)],
                    m["mlight"], False, True)  # fmt: skip
    geo.shade(isle, math.radians(50))
    p.append(isle)
    wy = 42.5
    z = over(0, wy) + 0.2
    well = [geo.xy([(3.9 * math.cos(t), wy + 6.2 * math.sin(t)) for t in turn(24)], lambda x, y: over(x, y) + h)
            for h in (0.2, 1.6)]  # fmt: skip
    p.append(geo.loft("wwell", well, m["dark"]))
    prof = [(-3.1, 8.2), (-2.6, 9.6), (-1.2, 10.3), (1.2, 10.3), (2.6, 9.6), (3.1, 8.2)]
    p.append(lathe_x("wheel", prof, wy, z - 7.6, m["black"], 28))
    geo.shade(p[-1], math.radians(50))
    rect, asp = arts["teal"]
    p.append(drape("mlogo", 35, 35 / asp, 0, -27, m["decal"], rect, 0.75, 6))
    p.append(geo.cylinder("boot", 2.7, ML - 4, ML + 7, "y", m["cable"], (0, 10), 14, 0.6))
    return p


# --- silhouettes for the far version -----------------------------------------


def far_unit(m):
    return [
        geo.prism("f", geo.rrect(W, H - FOOT, 2.6, 1, 0, (H + FOOT) / 2), "y", F, B, m["silver"]),
        geo.box("f", (150, 390, FOOT), (0, 0, 0), m["dark"], 0),
    ]


def far_monitor(m):
    loops, lp = lcd_loops(1, 1)
    loops += [lp(MW, MH, 4, 34)]
    top = MH / 2
    p = [geo.loft("f", loops, m["shell"], False, True), *housing(m, 2, 1, "shell")]
    p.append(geo.box("f", (120, 20, 90), (198, 44, top - 387), m["shell"], 0))
    for w, pts in ((62, [(72, 186), (92, 183), (146, 242), (134, 255), (124, 250), (76, 202)]),
                   (87, [(y + 13 * math.cos(t), d + 13 * math.sin(t)) for (y, d) in (BALL1,) for t in turn(6)]),
                   (87, [(y + 13 * math.cos(t), d + 13 * math.sin(t)) for (y, d) in (BALL2,) for t in turn(6)])):  # fmt: skip
        p.append(geo.prism("f", [(y, top - d) for y, d in pts], "x", -w, w, m["shell"]))
    for o in p:
        geo.move(o, (0, 0, TOP - top), (TILT, 0, 0), (0, BALL1[0], top - BALL1[1]))
    p.append(ribbon(m, "f", leg_path(1), 62, 7.4, FOOTY, 0.225, 0))
    for sx in (-1, 1):
        p.append(geo.prism("f", bow(277, 64, 8, FOOTY), "x", sx * FOOTX - 11, sx * FOOTX + 11, m["indigo"]))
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
