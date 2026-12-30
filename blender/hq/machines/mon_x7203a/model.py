"""Sun 24.1-inch LCD X7203A (365-1427, Samsung BR24CS, August 2006), on its own beside the Ultra 45 and the Ultra 40. Desk frame:
origin on the desk under the bezel's middle, front -Y, millimetres: the same frame as the X7197A in ultra20/desk.py.

MEASURED  picture 518.4 x 324.0 mm, 591.5 mm over the feet, 276.0 mm deep: Sun System Handbook 3.4, page of the 365-1427.
SCALED    head, prints, keys, vents, hinge and labels off Sun's picture of the front, its photo of the rear (1.87 px a mm) and a
          dealer's photo of the front (1.48 px a mm). Arch, hinge and feet are the X7197A's to within the photo's accuracy, so they
          are drawn by ultra.stand, with feet of this model.
ESTIMATED height on the hinge (503 mm as in the three pictures; the handbook's 458 mm must be the lowest position), depth of
          the shell, sockets in the recess, sockets at the side, lamp.
"""

import math

import commodore as cbm
import geo
import pipeline as pl
from machines.ultra20 import desk as ultra
from machines.ultra20 import ports as up
from parts import mark, wide

from machines.mon_x7203a import art as drawn
from machines import paint
from machines.dim8100.live import tag
from machines.shared.ibm_live import gather

W, H, TOP = 561.0, 362.0, 503.0
PIC, PICZ = (518.4, 324.0), 2.5
SIDE = 24.0  # depth of the straight side
FRAME = (482.0, 296.0, 48.0, -9.0)  # raised frame of the back: width, height, corner, middle above the head's
ROOF = H / 2 - 297.0
BACK = (-1, 0, 0)
LAMP = {"lamp_monitor": {"on": "#5fe03c", "amber": "#ffb21a"}}
HD15 = -75.0  # socket the Ultra 45 uses, facing down at height ROOF, depth SOCKET
DVI = 52.0
SOCKET = 45.0


def art(a):
    return drawn.artwork(a)


def materials(a):
    g = {"grain": a}
    m = {
        "shell": pl.material("shell", "#a6a8a5", 0.38, 0.45, normal=0.05, **g),
        "alu": pl.material("alu", "#c3c5c4", 0.3, 0.75, normal=0.03, **g),
        "steel": pl.material("steel", "#c4c5c6", 0.3, 0.85),
        "decal": pl.material("decal", "#ffffff", 0.4, tex=f"{a}/x7203a_decals.png", blend=True),
        "print": pl.material("print", "#ffffff", 0.42, tex=f"{a}/x7203a_prints.png"),
        "screen": pl.material("screen", "#15171a", 0.28),
        "tube": pl.material("tube", "#0b0c0d", 0.35),
    }
    return m | {k: pl.material(k, c, 0.45) for k, c in drawn.PAINT.items()}


def d(px):
    """Pixels below the head's top edge in Sun's rear photo -> height from the head's middle."""
    return H / 2 - px / 1.872


def lp(w, h, r, y, z=0.0, seg=6, n=10):
    return geo.xz(geo.rrect_n(w, h, r, seg, n, 0, z), y)


def bezel(m, seg=6, n=1, arc=3):
    (w, h), z = PIC, PICZ
    loops = [lp(w, h, 0.5, 6.4, z, seg, n), lp(w + 1.6, h + 1.6, 0.8, 5.4, z, seg, n), lp(w + 11, h + 11, 3, 0.7, z, seg, n), lp(w + 12.4, h + 12.4, 3.4, 0, z, seg, n)]  # fmt: skip
    for i, y in geo.edge_arc(2.2, arc):
        loops.append(lp(W - 2 * i, H - 2 * i, 7 - i * 0.6, y, 0, seg, n))
    loops.append(lp(W, H, 7, SIDE - 3, 0, seg, n))
    ob = geo.loft("bezel", loops, m["shell"], False, False)
    geo.shade(ob, math.radians(26))
    return ob


# the back inwards from the frame's outline: inset, depth
RELIEF = ((0, 51), (2.5, 53.6), (5, 54), (8, 52.6), (10, 51), (40, 55), (42, 60.5), (44.5, 62.8), (49, 63.6))


def shell(m, seg=8, n=10):
    fw, fh, r, z = FRAME
    loops = [
        lp(W - 0.6, H - 0.6, 7, SIDE - 3.2, 0, seg, n),
        lp(W - 0.6, H - 0.6, 7, SIDE - 1, 0, seg, n),
        lp(W - 4, H - 4, 6, SIDE, 0, seg, n),
    ]
    for q, y in RELIEF:
        loop = lp(fw - 2 * q, fh - 2 * q, max(r - q, 7), y, z, seg, n)
        if q > 41:  # the middle panel's edges bow inwards
            a, b = fw / 2 - q, fh / 2 - q
            loop = [
                geo.Vector(
                    (
                        p.x * (1 - 0.017 * max(0, 1 - ((p.z - z) / b) ** 2)),
                        p.y,
                        z + (p.z - z) * (1 - 0.05 * max(0, 1 - (p.x / a) ** 2)),
                    )
                )
                for p in loop
            ]
        loops.append(loop)
    ob = geo.loft("shell", loops, m["shell"], False, True)
    geo.shade(ob, math.radians(32))
    return ob


class Onto:
    """Puts flat things on the back of the shell."""

    def __init__(self, ob):
        from mathutils.bvhtree import BVHTree

        me = ob.data
        self.tree = BVHTree.FromPolygons([v.co for v in me.vertices], [p.vertices for p in me.polygons])

    def y(self, x, z):
        hit = self.tree.ray_cast(geo.Vector((x, 200, z)), geo.Vector((0, -1, 0)))[0]
        return hit.y

    def slot(self, a, b, wide_, mat):
        """A slot from a to b in (x, z), laid on the surface in three pieces."""
        ax, bx = geo.Vector((a[0], a[1])), geo.Vector((b[0], b[1]))
        t = (bx - ax).normalized()
        n = geo.Vector((-t.y, t.x)) * wide_ / 2
        rows = []
        for i in range(4):
            p = ax + (bx - ax) * i / 3
            y = max(self.y(*(p + n)), self.y(*(p - n))) + 0.22
            rows.append(((p.x + n.x, y, p.y + n.y), (p.x - n.x, y, p.y - n.y)))
        return [
            geo.face("slot", [rows[i][0], rows[i][1], rows[i + 1][1], rows[i + 1][0]], (0, 1, 0), mat) for i in range(3)
        ]


def vents(m, on):
    fw, fh, r, z0 = FRAME
    out = []
    for i in range(75):  # along the top edge
        x = -220.5 + 441 * i / 74
        out += on.slot((x, d(20)), (x, d(45)), 2.7, m["slot"])
    for s in (-1, 1):  # beside the recess, along the bottom edge
        for i in range(13):
            x = s * (137 + 74 * i / 12)
            out += on.slot((x, d(650)), (x, d(669)), 2.7, m["slot"])
        # the channel round the middle panel, walked from the top's middle to the recess
        a, b, step = fw / 2 - r, fh / 2 - r, 5.7
        lo, hi = 11.5, 38.5
        path = [((k * step + 2.8, z0 + b), 90.0) for k in range(int(a / step) + 1)]
        path += [((a, z0 + b), 90 - 90 * (k + 0.5) / 9) for k in range(9)]
        path += [((a, z0 + b - (k + 0.5) * 2 * b / 35), 0.0) for k in range(35)]
        path += [((a, z0 - b), -90 * (k + 0.5) / 9) for k in range(9)]
        path += [((a - (k + 0.5) * step, z0 - b), -90.0) for k in range(10)]
        for (x, z), deg in path:
            c, q = math.cos(math.radians(deg)), math.sin(math.radians(deg))
            blank = (deg == 90 and x < 28) or (deg == 0 and d(397) < z < d(304) + 22) or (deg == -90 and x < 163)
            p, e = ((s * (x + c * (r - g)), z + q * (r - g)) for g in (lo, hi))
            out += on.slot(p, e, 2.6, m["rib" if blank else "slot"])
    return out


def keys(m, arts):
    """Six lip keys and the power key on the chin, bright on top and shaded below."""
    z = -H / 2 + 6.4
    out = []
    for x in (*drawn.KEYS, drawn.POWER):
        out.append(geo.box("gap", (15.0, 0.3, 5.0), (x, -0.02, z - 2.5), m["dark"], 0.1, 1))
        prof = [(0.5, z - 1.9), (-1.2, z - 1.5), (-2.4, z + 0.7), (-2.2, z + 1.7), (-1.4, z + 2.1), (0.5, z + 2.1)]
        out.append(geo.prism("key", prof, "x", x - 7.1, x + 7.1, m["alu"], 0.5, 2))
    out.append(mark(m, arts, "legend", 13, (200, -0.08, z)))
    lens = geo.box("lamp", (2.6, 0.5, 0.8), (drawn.POWER, -2.45, z + 0.5), m["greenoff"], 0.15, 1)
    return out + tag("lamp_monitor", lens)


def sockets(m, arts):
    """In the roof of the recess, facing down. Which ones: the handbook. Their order: ESTIMATE."""
    out = []

    def down(parts, x):
        for p in parts:
            geo.move(p, (x, SOCKET, ROOF), (-90, 0, 0))
        out.extend(parts)

    down(up.inlet(m, 0, 0, 0), 100)
    face = up.chamfer(0, 0, 24.4, 7.2, 1.7, 0.7)
    down([up.shell(m, face, 0.9, -0.5, 5.4, 1.4), up.plate(m, arts, "dvi", face, 4.1), *up.standoff(m, -16.4, 0, 0), *up.standoff(m, 16.4, 0, 0)], DVI)  # fmt: skip
    for x, c in ((25, "rca_g"), (11, "rca_b"), (-3, "rca_r"), (-17, "rca_y")):
        down([geo.cylinder("rcab", 5.4, -0.5, 1.6, "y", m[c], (0, 0), 20, 0.3), geo.cylinder("rca", 4.1, 1, 8, "y", m["steel"], (0, 0), 16, 0.3),
              geo.cylinder("rcah", 1.7, 7.9, 8.1, "y", m["void"], (0, 0), 10)], x)  # fmt: skip
    down(up.svideo(m, arts, 0, 0, 0), -34)
    vga = up.vga(m | {"galv": m["steel"]}, arts, 0, 0, 0)
    for p in [q for q in vga if q.name.startswith(("vgab", "vgah"))]:
        vga.remove(p)
        geo.bpy.data.objects.remove(p)
    for p in vga:
        geo.move(p, rot=(0, 90, 0))
    down(vga, HD15)
    down([geo.box("usbb", (8.4, 3, 7.6), (0, 0.6, -3.8), m["steel"], 0.6, 1), geo.box("usbbh", (7, 0.4, 6.2), (0, 2.1, -3.1), m["void"], 0.5, 1),
          geo.box("usbbt", (4.4, 0.6, 2.4), (0, 2.2, -1.2), m["rib"], 0.1, 1)], -108)  # fmt: skip
    return out


def rear(m, arts):
    s = shell(m)
    vent = vents(m, Onto(s))
    geo.cut(s, [geo.box("c", (256, 80, 100), (0, 26.5 + 40, ROOF - 100), None, 0)], m["shell"])
    geo.cut(s, [geo.box("c", (60, 60, 51.3), (-245 - 30, 29 + 30, d(541)), None, 0)], m["shell"])
    out = [s]
    out += vent
    for z in (d(400), d(480)):  # two USB sockets facing sideways
        out += [geo.box("usock", (1.4, 6.8, 14.4), (-245.4, 40, z - 7.2), m["steel"], 0.3, 1), geo.box("usockh", (1.6, 4.8, 12.4), (-245.6, 40, z - 6.2), m["void"], 0.1, 1),
                geo.box("usockt", (1.8, 1.6, 10.4), (-245.8, 39, z - 5.2), m["rib"], 0.1, 1)]  # fmt: skip
    # round plate of the hinge with its raised rim
    z = d(367)
    disc = [(91, 63), (91, 66.8), (90, 69), (88, 70), (86, 69), (84.4, 66.6), (83.6, 65.6), (40, 65.6)]
    ring = [geo.xz([(r * math.cos(t), z + r * math.sin(t)) for t in ultra.turn(56)], y) for r, y in disc]
    out.append(geo.loft("disc", ring, m["shell"], False, True))
    geo.shade(out[-1], math.radians(40))
    out.append(wide(m, arts, "logo", 80, (0, 65.8, d(284)), BACK))
    for x in (-51, 51):
        out.append(geo.cylinder("hole", 4.6, 65.3, 65.8, "y", m["dark"], (x, d(274)), 18))
        out.append(geo.cylinder("screw", 3.2, 65.3, 66.6, "y", m["steel"], (x, d(274)), 16, 0.5))
    for x in (-126, 126):
        out.append(geo.cylinder("dimple", 1.6, 62, 64, "y", m["dark"], (x, d(364)), 10))
    y = 26.72
    for what, w, h, x, zz in (
        ("rating", 91, 46, -74, d(622)),
        ("serial", 84, 14, 80, d(615)),
        ("caution", 91, 14, 76, d(650)),
    ):
        out.append(
            geo.decal(
                what, w, h, (x, y, zz), BACK, (0, 0, 1), m["decal" if what == "caution" else "print"], arts[what][0]
            )
        )
    for x in (-172, 172):  # wire clips for the cords
        z0, z1 = d(603), d(677)
        q = [(x - 9, z0), (x - 9, z1 + 3), (x - 6, z1), (x + 6, z1), (x + 9, z1 + 3), (x + 9, z0)]
        out.append(geo.pipe("clip", q, 1.0, 57, m["steel"], 6))
        for s_ in (-9, 9):
            out.append(geo.cylinder("clipe", 1.0, 40, 58, "y", m["steel"], (x + s_, z0), 6))
    return out


def dvi():
    return hd15(DVI)


def hd15(x=HD15):
    """Middle of the analog socket's mouth, or of the DVI socket's, for the cable of the machine it stands beside."""
    y0, z0 = ultra.BALL1[0], ultra.TOP - ultra.BALL1[1]
    t, y, z = math.radians(ultra.TILT), SOCKET - ultra.BALL1[0], ROOF + TOP - H / 2 - z0
    return x, y0 + y * math.cos(t) - z * math.sin(t), z0 + y * math.sin(t) + z * math.cos(t)


def foot(m, arts, sx):
    x, cy = sx * ultra.FOOTX, ultra.FOOTY
    rim = geo.prism("rim", ultra.bow(276, 64, 26, cy), "x", x - 11, x + 11, m["shell"])
    geo.bevel(rim, 6.0, 5, 40)
    geo.shade(rim, math.radians(50))
    out = [rim]
    for s in (-1, 1):
        cheek = geo.prism("cheek", ultra.bow(252, 54.5, 26, cy, 0.8), "x", x + s * 10, x + s * 11.2, m["blue"])
        out.append(cheek)
    return out


def stand(m, arts):
    parts = ultra.stand(
        {"shell": m["alu"], "silver": m["alu"], "neck": m["alu"]}, arts, lambda _, a, sx: foot(m, a, sx)
    )
    for ob in parts:
        if ob.name.startswith("barrel"):  # 164 mm here, 176 on the X7197A
            for v in ob.data.vertices:
                v.co.x *= 164 / 176
    return parts


def lean(parts):
    about = (0, ultra.BALL1[0], ultra.TOP - ultra.BALL1[1])
    for p in parts:
        geo.move(p, (0, 0, TOP - H / 2))
        geo.move(p, (0, 0, 0), (ultra.TILT, 0, 0), about)
    return parts


def far(m):
    k = m["shell"]
    fw, fh, r, z = FRAME
    head = bezel(m, 1, 1, 1)
    rings = [
        lp(W, H, 7, SIDE - 3, 0, 1, 1),
        lp(W - 4, H - 4, 6, SIDE, 0, 1, 1),
        lp(fw, fh, r, 52, z, 1, 1),
        lp(fw - 90, fh - 90, 8, 63, z, 1, 1),
    ]
    q = ultra
    p = [head, geo.loft("f", rings, k, False, True)]
    lean(p)
    for y, zz in ((q.BALL1[0], q.TOP - q.BALL1[1]), (q.BALL2[0], q.TOP - q.BALL2[1])):
        p.append(geo.cylinder("f", 14, -82, 82, "x", m["alu"], (y, zz), 6))
    y1, z1, y2, z2 = q.BALL1[0], q.TOP - q.BALL1[1], q.BALL2[0], q.TOP - q.BALL2[1]
    p.append(
        geo.prism(
            "f", [(y1 - 8, z1 - 13), (y2 - 6, z2 - 11), (y2 + 11, z2 + 8), (y1 + 9, z1 + 13)], "x", -62, 62, m["alu"]
        )
    )
    p.append(q.ribbon({"shell": m["alu"]}, "f", q.leg_path(1), 62, 7.4, q.FOOTY, 0.225, 0))
    for sx in (-1, 1):
        x = sx * q.FOOTX
        p.append(geo.prism("f", q.bow(276, 64, 8, q.FOOTY), "x", x - 11, x + 11, k))
    return p


def build(a, arts):
    m = materials(a)
    glass, border = geo.crt_glass(PIC[0], PIC[1], 0, 6.0, PICZ, PIC, m["screen"], m["tube"])
    geo.bpy.data.objects.remove(border)  # the picture fills the glass
    parts = [bezel(m), *rear(m, arts), *keys(m, arts), *sockets(m, arts)]
    parts.append(wide(m, arts, "logo", 25.6, (0, -0.1, H / 2 - 7.6)))
    parts.append(mark(m, arts, "name", 4, (0, -0.1, -H / 2 + 6.6)))
    parts.append(geo.box("backing", (PIC[0] + 8, 1, PIC[1] + 8), (0, 8, PICZ - PIC[1] / 2 - 4), m["void"], 0))
    lean([*parts, glass])
    parts += stand(m, arts)
    cbm.swatch(parts, arts["swatch"], m["print"])
    return {
        "controls": gather({"monitor": parts}, LAMP, {}),
        "groups": {"monitor": parts}, "glass": glass, "ground": paint(m["shell"]), "noao": (),
        "far": lambda: far(m), "far_size": 2048, "ao_size": {"monitor": (2048, 2048)},
    }  # fmt: skip
