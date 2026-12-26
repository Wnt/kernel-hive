"""Front of the Sun Blade 1000: the violet lower bezel with four S-shaped waves and a scoop at each end of every wave, and
the grey drive bezel with DVD drive, blank bay and smart card reader. Places are pixels of Sun's front photo
(kasikirja-SunBlade1000_front_zoom.jpg, 529 x 1000); the side profile comes from the open-side photo.
"""

import math

import geo
from machines import blade1000_live as live
from machines import ultra80_bezel as bz
from machines import ultra80_case as uc
from parts import mark

SPEC = {
    "prof": [(7, 26.5), (37, 30.7), (72, 35.2), (125, 40.1), (179, 42.3), (241, 43.0), (263, 41.5), (303, 37.0), (347, 32.0), (410, 26.0), (447, 21.5)],
    "width": [(12, 88.8), (86, 92.8), (131, 95.4), (200, 97.6), (300, 98.0), (447, 95.5)],
    "waves": [(223.5, 211.6, 206.9), (177.3, 164.5, 161.3), (131.1, 118.2, 114.4), (85.8, 72.6, 70.0)],  # edge, middle, foot of the scoops
    "arch": (12.4, 30.2),
    "ztop": 446.0,
    "box": (84.1, 263.5, 447.0),
    "hollow": [(251.5, 5), (447, 5)],
    "deep": 0.0,
}  # fmt: skip
XI, XO = 44.8, 82.0  # inner end of a scoop and the place where it is deepest
UB = 0.8645  # the edge of the opening for the drive bezel
US = (0, 0.09, 0.18, 0.27, 0.35, 0.41, 0.46, 0.50, 0.56, 0.63, 0.70, 0.77, UB, 0.92, 0.95, 0.985, 1)


def bx(px):
    return (px - 244) / 2.2


def bzz(py):
    return 447 - (py - 13) / 2.2


BAYS = [(-75.5, 75.5, 381.0, 426.0), (-75.0, 75.6, 328.0, 373.0), (-51.4, 51.8, 293.4, 319.0)]
LOGO = 68.0, 0.2, 239.7  # width and middle of the Sun mark
KNOCK = (-51.4, 51.8, 328.0, 355.4)


class Skin(bz.Skin):
    def fwd(self, x, z):
        p = bz.plain(self.prof, z)
        e = 0.72 * p  # a broad plain flank, seen in the Commons photo
        t = min(1.0, abs(x) / self.half(z))
        return p - (p - e) * t**8 - 1.0 * t * t


def line(w, u):
    """Height of a wave at u = x / half width: flat at the edge and in the middle, an S between."""
    k = 0.5 * (1 + math.cos(math.pi * u)) / 2 + 0.5 * (1 - u * u)
    return w[0] + (w[1] - w[0]) * k


def scoop(w, u, half):
    """(height, depth) of the hollow under a wave at u."""
    a = abs(u) * half
    if a <= XI:
        return 1.6, 2.0
    q = min(1.0, (a - XI) / (XO - XI))
    top = line(w, XI / half)
    h = max(1.6, line(w, u) - (top + (w[2] - top) * math.sin(q * math.pi / 2)))
    return h, 2.0 + 5.5 * math.sin(q * math.pi / 2)


def band(sk, m, top, low):
    """One moulding between two waves; None is the upper edge or the arch."""
    s = sk.s
    us = [-u for u in US[:0:-1]] + list(US)

    def low_z(u):
        if low:
            return line(low, u)
        x = u * sk.half(12)
        c = math.cos(math.pi / 2 * min(1.0, abs(x) / 74)) ** 2
        return s["arch"][0] + (s["arch"][1] - s["arch"][0]) * c

    grid = []
    steps = [(0, q) for q in (0, 0.34, 0.67, 1)] + [(1, q) for q in (0.22, 0.5, 0.78, 1)] if top else [(0, q) for q in (0, 0.28, 0.55, 0.8, 1)] + [(1, q) for q in (0.2, 0.45, 0.7, 1)]
    for part, q in steps:
        row = []
        for u in us:
            zl = low_z(u)
            if top:
                z0 = line(top, u)
                h, d = scoop(top, u, sk.half(z0))
                z = z0 - h * q if part == 0 else z0 - h + (zl - z0 + h) * q
                back = d * (1 - q) if part == 0 else 0.0
            else:
                z = s["ztop"] + (262.8 - s["ztop"]) * q if part == 0 else 262.8 + (zl - 262.8) * q
                back = 0.0
            x = u * sk.half(z)
            row.append(geo.Vector((x, sk.y(x, z) + back, z)))
        grid.append(row)
    bm = geo.bmesh.new()
    vs = [[bm.verts.new(p) for p in r] for r in grid]
    n = len(us)
    for j in range(len(vs) - 1):
        for i in range(n - 1):
            f = (vs[j][i], vs[j + 1][i], vs[j + 1][i + 1], vs[j][i + 1])
            if not top and steps[j + 1][0] == 0 and max(abs(us[i]), abs(us[i + 1])) < UB + 0.001:
                continue  # the opening behind the drive bezel
            bm.faces.new(f)

    def strip(row, moves):
        prev = [bm.verts.new(v.co) for v in row]
        for f in moves:
            nxt = [bm.verts.new(f(v.co)) for v in row]
            for i in range(n - 1):
                bm.faces.new((prev[i], nxt[i], nxt[i + 1], prev[i + 1]))
            prev = nxt

    if top:
        strip(vs[0][::-1], [lambda c: c + geo.Vector((0, 1.0, 1.4))])
    if low:
        strip(vs[-1], [lambda c: c + geo.Vector((0, 9.0, 0.5))])
    else:  # under the arch: a deep lip, then the kick plate and the floor
        foot = uc.FOOT + 1.2
        strip(vs[-1], [lambda c: geo.Vector((c.x, c.y + 1.2, c.z - 0.5)), lambda c: geo.Vector((c.x * 0.98, c.y + 24, max(foot + 0.4, c.z - 1.0))),
                       lambda c: geo.Vector((c.x * 0.98, c.y + 23, foot)), lambda c: geo.Vector((c.x * 0.98, uc.YF - 1.0, foot))])  # fmt: skip
    for side in (0, -1):
        bz.flank(bm, [r[side].co.copy() for r in vs], side == 0)
    if not top:  # rim of the opening: the drive bezel stands a little inside it at its foot
        a, b = us.index(-UB), us.index(UB)
        for row in (vs[4][a : b + 1], [r[a] for r in vs[:5]], [r[b] for r in vs[:5]][::-1]):
            prev = [bm.verts.new(v.co) for v in row]
            back = [bm.verts.new(v.co + geo.Vector((0, 9.0, 0))) for v in row]
            for i in range(len(row) - 1):
                bm.faces.new((prev[i], prev[i + 1], back[i + 1], back[i]))
        strip(vs[0][::-1], [lambda c: c + geo.Vector((0, 8.0, 0))])
    me = geo.bpy.data.meshes.new("skin")
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob = geo.bpy.data.objects.new("skin", me)
    geo.bpy.context.collection.objects.link(ob)
    me.materials.append(m["skin"])
    me.materials.append(m["dark"])
    geo.shade(ob, math.radians(24))
    return ob


def lower(m):
    sk = Skin(SPEC)
    edges = [None, *SPEC["waves"], None]
    return sk, [band(sk, m, a, b) for a, b in zip(edges, edges[1:], strict=False)]


# --- drive bezel ------------------------------------------------------------


def slab(m, at, bay, back, gap=0.8):
    """Upright front of a drive, `back` mm behind the bezel's face at its foot."""
    a, b, c, d = bay
    y = at(c) + back
    front = uc.box("drive", a + gap, b - gap, y, y + 4, c + gap, d - gap, m["bezel"], 0.5, 1)
    fill = geo.face("fill_bay", [(a - 1, y + 4.5, c - 1), (b + 1, y + 4.5, c - 1), (b + 1, y + 4.5, d + 1), (a - 1, y + 4.5, d + 1)], (0, -1, 0), m["dark"])
    return front, y, fill


def dvd(m, arts, at):
    ob, y, fill = slab(m, at, BAYS[0], 1.6)
    x0, x1, z0, z1 = opening = (bx(98.9), bx(387.5), bzz(110.4), bzz(72.0))
    tray, still = live.drawer(m, ob, opening, y)
    pan, button = live.eject(m, ob, (bx(336), bx(364.8), bzz(138.4), bzz(124.8)), y)
    geo.bpy.data.objects.remove(fill)
    a, b, c, d = BAYS[0]
    rim = bz.seal(m, y + 4.3, BAYS[0], (a + 0.9, b - 0.9, c + 0.9, d - 0.9))
    strips = ((a - 1, b + 1, c - 1, z0 - 1.5), (a - 1, b + 1, z1 + 1.5, d + 1), (a - 1, x0 - 1.5, z0 - 1.5, z1 + 1.5), (x1 + 1.5, b + 1, z0 - 1.5, z1 + 1.5))
    back = [geo.face("fill_bay", geo.xz([(p, r), (q, r), (q, s), (p, s)], y + 4.5), (0, -1, 0), m["dark"]) for p, q, r, s in strips]
    geo.cut(ob, [geo.cylinder("c", 0.8, y - 3, y + 3, "y", None, (bx(381), bzz(121.8)), 10)], m["dark"])
    led = uc.box("led", bx(303.5), bx(314), y - 0.3, y + 1, bzz(134.4), bzz(129.6), m["dark"], 0.2, 1)
    signs = [mark(m, arts, n, h, (bx(px), y - 0.08, bzz(py))) for n, h, px, py in (("disc", 7.0, 124, 90.5), ("dvd", 8.2, 243, 90.5), ("eject", 3.4, 372.6, 131))]
    live.tag("tray_cd", *signs[:2])
    live.tag("lamp_cd", led)
    return [ob, *tray, *still, *button, pan, *back, *rim, led, *signs]


def reader(m, arts, at):
    """Smart card reader: lamp, slot, and the thumb recess across the slot."""
    ob, y, fill = slab(m, at, BAYS[2], 1.0)
    cx, cz = 0.4, bzz(323.8)

    def oval(a, b, yy):
        return geo.xz([(cx + a * math.cos(2 * math.pi * i / 32), cz + b * math.sin(2 * math.pi * i / 32)) for i in range(32)], yy)

    geo.cut(ob, [geo.loft("c", [oval(18.3, 7.4, y - 1), oval(17.8, 7.0, y), oval(15.5, 5.4, y + 1.6), oval(11, 3, y + 2.4)], None)])
    geo.cut(ob, [uc.box("c", bx(183.2), bx(306), y - 3, y + 8, cz - 1.8, cz + 1.8, None, 0)], m["dark"])
    a, b, c, d = BAYS[2]
    rim = bz.seal(m, y + 4.3, BAYS[2], (a + 0.9, b - 0.9, c + 0.9, d - 0.9))
    rim.append(uc.box("slotback", bx(183.2) - 2, bx(306) + 2, y + 4.02, y + 4.4, cz - 4, cz + 4, m["dark"], 0))
    lamp = geo.cylinder("led", 1.5, y - 0.4, y + 1, "y", m["dark"], (bx(192.2), bzz(307.8)), 14)
    live.tag("lamp_card", lamp)
    return [ob, fill, *rim, lamp, mark(m, arts, "cardin", 7.6, (bx(322.4), y - 0.08, bzz(322)))]


def bezel(m, arts):
    sk, out = lower(m)
    half, z0, z1 = SPEC["box"]
    box, at = bz.drive_box(m, half, z0, z1, uc.YF - 38.0, uc.YF - 38.6, BAYS)
    out += [*dvd(m, arts, at), *bz.blank_bay(m, at, BAYS[1], KNOCK), *reader(m, arts, at)]
    px, pz = bx(92.6), bzz(382)
    y = at(pz)
    geo.cut(box, [geo.cylinder("c", 6.5, y - 5, y + 9, "y", None, (px, pz), 32)])
    out.append(box)
    circ = [(math.cos(2 * math.pi * i / 32), math.sin(2 * math.pi * i / 32)) for i in range(32)]
    ring = [geo.xz([(px + r * c, pz + r * s) for c, s in circ], y + d) for r, d in ((6.0, 6), (6.0, 0.5), (5.5, 0.1), (3.4, 0.9), (1.2, 1.2))]
    out.append(geo.loft("button", ring, m["bezel"], False, True))
    out.append(bz.button_seal(m, px, pz, y + 5.8))
    s = uc.YF - 19.0  # dark behind the gap between the drive bezel's foot and the skin
    out.append(geo.face("footseal", geo.xz([(-half, z0 - 6), (half, z0 - 6), (half, z0 - 0.1), (-half, z0 - 0.1)], s), (0, -1, 0), m["dark"]))
    out.append(geo.face("fill_btn", [(px + 6.6 * c, y + 6, pz + 6.6 * s) for c, s in circ], (0, -1, 0), m["dark"]))
    out += live.button_lamp(m, px, pz, y + 1.0)
    out.append(mark(m, arts, "i_power", 5.4, (px, at(bzz(351.6)) - 0.06, bzz(351.6))))
    x, z = bx(245.8), bzz(377.8)
    out.append(uc.box("tile", x - 24.5, x + 24.5, at(z) - 0.35, at(z) + 0.6, z - 5.2, z + 5.2, m["bezel"], 0.2, 1))
    out.append(mark({**m, "decal": m["print"]}, arts, "badge", 10.2, (x, at(z) - 0.45, z)))
    for x in (bx(130), bx(361)):
        out.append(uc.box("snap", x - 3.0, x + 3.0, uc.YF - 37.6, uc.YF - 20, z0 - 1.1, z0 + 0.4, m["bezel"], 0.3, 1))
    out += live.logo(m, arts, sk, *LOGO)
    out.append(bz.on_skin(sk, m, arts, "driven", 24.0, 1.6, 49.8, 4, 3))
    xs = -sk.half(298)  # the slim grey plate let into the bezel's left flank
    out.append(uc.box("flank", xs - 0.3, xs + 1.5, uc.YF - 15.5, uc.YF - 7.0, 271, 326, m["bezel"], 0.3, 1))
    return out


def far(m, arts, at):
    """`at`: place of the front on the desk."""
    sk = Skin(SPEC)
    if "lamp_logo_power" in geo.bpy.data.objects:
        live.flat_logo(m, arts, sk, *LOGO, at)
    loops = []
    for z in (8, 47, 100, 171, 235, 262, 330, 446):
        w = sk.half(z)
        loops.append([geo.Vector((x * w, sk.y(x * w, z), z)) for x in (-1, -0.8, -0.4, 0, 0.4, 0.8, 1)] + [geo.Vector((w, uc.YF - 2, z)), geo.Vector((-w, uc.YF - 2, z))])
    half, z0, z1 = SPEC["box"]
    return [geo.loft("fb", loops, m["skin"]), uc.box("fb", -half, half, uc.YF - 38.5, uc.YF, z0, z1, m["bezel"], 0)]
