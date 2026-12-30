"""HP L1825, HP's 18.1-inch flat panel of 2003 (1280 x 1024), on its own beside the zx6000. HP's brochure for the machine names it first
among the displays. Desk frame: origin on the desk under the front of the bezel, front -Y, millimetres.

SCALED from a dealer's straight-on photographs of one (front, back, side, underside), with the picture of 359.0 x 287.2 mm as the measure.
ESTIMATED: height on the column (it slides; here as on the side photo), depth of the recess with the sockets, the lamp in the power key.
The dealer's own stickers on the bezel are left out. Sources: zx6000/sources.md.
"""

import math

import geo
import pipeline as pl
from machines.ultra20 import ports as up

from machines.mon_l1825 import art as drawn
from machines import paint as ground
from machines.dl380g9.kit import BACK, block, disc, ink, paint, sheet, turned, UP, X
from machines.rx2660.live import controls, tag

W, H, LOW = 396.0, 337.0, 90.0  # head, and how high it hangs
PIC = (359.0, 287.2)
MID = LOW + H / 2
PZ = LOW + 28.6 + PIC[1] / 2  # middle of the picture
RIM = 13.0  # depth of the silver front
BOX = (348.0, 187.0, 383.0, 76.0)  # raised part of the back: width, bottom, top, depth
SOCKETS = 63.0  # depth of the sockets' middle
INLET, AUDIO, DVI_X, VGA_X = 27.0, -18.0, -62.0, -113.0
DVI, POWER = (DVI_X, SOCKETS, BOX[1]), (INLET, SOCKETS, BOX[1])  # mouths of the sockets, facing down
LAMPS = {"lamp_monitor": {"on": "#8fd0ff", "amber": "#ffb21a"}}


def art(a):
    return drawn.artwork(a)


def materials(a):
    g = {"grain": a}
    m = {
        "silver": pl.material("l1silver", "#c9cbca", 0.42, 0.25, normal=0.05, **g),
        "shell": pl.material("l1shell", "#474a4b", 0.52, normal=0.3, **g),
        "steel": pl.material("l1steel", "#c6c7c6", 0.3, 0.8),
        "decal": pl.material("l1decal", "#ffffff", 0.45, tex=f"{a}/l1825_decals.png", blend=True),
        "print": pl.material("l1print", "#ffffff", 0.45, tex=f"{a}/l1825_print.png"),
        "screen": pl.material("screen", "#141618", 0.3),
        "tube": pl.material("tube", "#0b0c0d", 0.35),
    }
    return m | {"black": m["shell"], "dark": pl.material("l1dark", "#0c0c0d", 0.6)}


def loop(w, h, r, y, z, seg=5):
    return geo.xz(geo.rrect(w, h, r, seg, 0, z), y)


def dvi_plug(d):
    """Moulded DVI plug: mating face at the origin, body to +y; the cord leaves at y + 57."""
    q = [
        (38.6, 13.6, 2.2, 5.6),
        (40.0, 15.2, 2.6, 6.8),
        (40.0, 15.2, 2.6, 22),
        (34.0, 14.4, 4.0, 30),
        (18.0, 12.4, 5.0, 38),
        (12.6, 11.4, 5.6, 43),
        (10.4, 10.4, 5.0, 46),
        (8.8, 8.8, 4.2, 60),
    ]
    out = [geo.loft("dplug", [geo.xz(geo.rrect(w, h, min(r, h / 2 - 0.05), 3), y) for w, h, r, y in q], d["cord"])]
    out.append(geo.prism("dshell", up.chamfer(0, 0, 26.6, 9.4, 1.9, 0.9), "y", 0.6, 6, d["steel"]))
    out += [geo.cylinder("thumb", 3.3, 21, 36, "y", d["cord"], (s * 16.4, 0), 12) for s in (-1, 1)]
    return out


def bezel(m, seg=4):
    w, h = PIC
    rows = [
        loop(w, h, 0.4, 4.6, PZ, seg),
        loop(w + 1.4, h + 1.4, 0.8, 0.6, PZ, seg),
        loop(w + 2.4, h + 2.4, 1.2, 0, PZ, seg),
    ]
    rows += [loop(W - 2 * i, H - 2 * i, 5 - i, y, MID, seg) for i, y in geo.edge_arc(1.6, 3)]
    rows += [loop(W, H, 5, RIM, MID, seg), loop(W - 2, H - 2, 4, RIM + 0.4, MID, seg)]
    ob = geo.loft("bezel", rows, m["silver"], False, False)
    geo.shade(ob, math.radians(28))
    return ob


def shell(m):
    rows = [
        loop(W - 1, H - 1, 5, RIM - 0.4, MID),
        loop(W - 1.4, H - 1.4, 5, 34, MID),
        loop(W - 5, H - 5, 6, 37, MID),
        loop(W - 38, H - 34, 10, 50, MID - 2),
        loop(W - 44, H - 40, 10, 51, MID - 2),
    ]
    ob = geo.loft("shell", rows, m["shell"], False, True)
    geo.shade(ob, math.radians(30))
    w, lo, hi, deep = BOX
    # the raised box, rolled at its two sides
    half = [(0, 46), (0, 50), (1.6, 56), (5.4, 62), (11.4, 67.6), (19.6, 72), (30, deep)]  # the soft roll of the sides
    prof = [(-w / 2 + a, b) for a, b in half] + [(w / 2 - a, b) for a, b in half[::-1]]
    box = geo.loft(
        "box",
        [geo.xy(prof, lo), geo.xy(prof, hi - 6), geo.xy([(x * 0.97, 46 + (y - 46) * 0.72) for x, y in prof], hi)],
        m["shell"],
    )
    geo.shade(box, math.radians(35))
    # lower field that runs down from the sockets
    foot = [(-136, lo + 1), (-122, lo - 74), (-116, lo - 80), (116, lo - 80), (122, lo - 74), (136, lo + 1)]
    low = geo.prism("field", foot, "y", 49, 53, m["shell"], 1.4, 2)
    return [ob, box, low]


def marks(m, arts):
    y = BOX[3] + 0.12
    out = []
    w, lo, hi, deep = BOX
    for s in (-1, 1):  # the vents follow the roll of the box: two flat pieces each
        r = arts["vent"][0]
        u = r[0] + (r[2] - r[0]) * 0.56
        a, b = (r[0], r[1], u, r[3]), (u, r[1], r[2], r[3])
        out.append(geo.decal("d_vent", 28, 184, (s * (w / 2 - 40), y, (lo + hi) / 2 - 2), BACK, UP, m["decal"], a))
        out.append(
            geo.decal(
                "d_vent",
                20,
                184,
                (s * (w / 2 - 15.6), 70.3, (lo + hi) / 2 - 2),
                (-13, s * 8.0, 0),  # the box falls away towards its side
                UP,
                m["decal"],
                b,
            )
        )
        out.append(
            ink(
                m,
                arts,
                "side",
                11.0,
                (s * (W / 2 - 0.4), 23.5, MID),
                (0, 0, -s) if s > 0 else (0, 0, 1),
                (0, -1, 0) if s > 0 else (0, -1, 0),
            )
        )
    out.append(ink(m, arts, "top", 9.0, (0, 23.5, LOW + H - 0.4), BACK, (0, -1, 0)))
    # plates without their small print
    for x, z, a, b, c in (
        (-61, 135, 80, 38, "label"),
        (77, 141, 50, 30, "dark"),
        (84, 147, 32, 12, "white"),
        (-151, 116, 38, 24, "white"),
    ):
        yy = 53.1 if abs(x) < 120 else 42.6
        ob = block(
            "plate", x - a / 2, x + a / 2, yy - 0.4, yy + (0.4 if c == "white" else 0.15), z - b / 2, z + b / 2, None
        )
        out.append(paint(ob, m, arts, c))
    return out


def sockets(m, arts):
    out = []

    def down(parts, x):
        for p in parts:
            geo.move(p, (x, SOCKETS, BOX[1]), (-90, 0, 0))
        out.extend(parts)

    down(up.inlet(m, 0, 0, 0), INLET)
    down(up.dvi(m, arts, 0, 0, 0), DVI_X)
    face = up.chamfer(0, 0, 16.4, 7.4, 1.2, 0.6)
    down(
        [
            up.shell(m, face, 0.8, -0.5, 5.4, 1.2),
            up.plate(m, arts, "vga", face, 4.4),
            *up.standoff(m, -12.5, 0, 0),
            *up.standoff(m, 12.5, 0, 0),
        ],
        VGA_X,
    )
    for x, wide in ((DVI_X, 42.0), (VGA_X, 34.0)):  # bright plates behind the two sockets
        down([geo.prism("bright", geo.rrect(wide, 16.0, 0.8, 2), "y", -0.5, 0.25, m["steel"])], x)
    slits = [
        geo.decal("d_slits", 58, 15, (0, 0.12, 0), X, UP, m["decal"], arts["grate"][0]),
        geo.decal("d_slits", 9, 15, (-47, 0.12, 0), X, UP, m["decal"], arts["grate2"][0]),
    ]
    down([geo.move(q, (0, 0, 0), (0, 0, 180)) for q in slits], 82.0)
    down([turned("audio", [(4.6, -0.4), (4.4, 1.6), (2.2, 1.6), (2.0, 0.6)], m["steel"], 0, 0, 16)], AUDIO)
    return out


def keys(m, arts):
    z = PZ - PIC[1] / 2 - 21.8
    out = [ink(m, arts, "legends", 14.0, (30.0, -0.1, z + 4.6 + 8.0 - 3.6), X)]
    for x in drawn.KEYS:
        ob = turned("keyring", [(4.1, -0.05), (3.9, -0.05), (3.7, 0.4)], m["dark"], x, z, 24, False, False)
        out += [
            ob,
            paint(turned("key", [(3.7, 0.4), (3.7, -0.4), (3.3, -0.7)], None or m["print"], x, z, 24), m, arts, "key"),
        ]
    pill = [
        geo.xz(geo.rrect(8.4 - 2 * i, 4.2 - 2 * i, 2.1 - i, 5, drawn.AUTO, z), y)
        for i, y in ((0, -0.05), (0.3, -0.05), (0.3, -0.6), (0.7, -0.8))
    ]
    out.append(paint(geo.loft("key", pill, m["print"], False, True), m, arts, "key"))
    zz = z + 3.0
    out.append(
        turned("powring", [(5.9, -0.05), (5.6, -0.05), (5.4, 0.5)], m["dark"], drawn.POWER, zz, 30, False, False)
    )
    power = paint(
        turned("powkey", [(5.4, 0.5), (5.4, -0.5), (4.9, -0.9)], m["print"], drawn.POWER, zz, 30), m, arts, "blue"
    )
    out += tag("lamp_monitor", power)
    out.append(ink(m, arts, "name", 5.0, (-0.6, -0.1, PZ - PIC[1] / 2 - 6.0), X))
    b = geo.prism("badge", geo.rrect(17.4, 10.4, 0.8, 2, 0, LOW + H - 10.4), "y", -0.5, 0.6, m["dark"])
    out += [b, geo.decal("d_badge", 17, 10, (0, -0.56, LOW + H - 10.4), X, UP, m["print"], arts["badge"][0])]
    return out


def ring(w, d, r, cx, cy, z):
    return geo.xy(geo.rrect(w, d, r, 5, cx, cy), z)


def stand(m):
    k = m["shell"]
    # foot: a flattened oval with a kidney-shaped opening in front of the column
    n = 56
    cy, a, b = 90.0, 155.0, 101.0

    def oval(q, z):
        pts = []
        for i in range(n):
            t = math.tau * i / n
            c, s = math.cos(t), math.sin(t)
            p = 2 / 2.5
            pts.append((a * q * math.copysign(abs(c) ** p, c), cy + (b - a * (1 - q)) * math.copysign(abs(s) ** p, s)))
        return geo.xy(pts, z)

    base = geo.loft("base", [oval(0.985, 0), oval(1, 1.5), oval(1, 17), oval(0.99, 21), oval(0.965, 23)], k)
    hole = geo.rrect(168, 46, 22, 8, 0, 74)
    geo.cut(base, [geo.prism("c", hole, "z", 7, 40, None)], k)
    geo.shade(base, math.radians(34))
    out = [base]
    # column in two telescoping parts, leaning 3 degrees back
    foot = geo.loft("collar", [ring(82, 80, 12, 0, 150, z) for z in (22, 29)], k)
    low = geo.loft("inner", [ring(72, 65, 14, 0, 149.5 - (z - 27) * 0.05, z) for z in (27, 110)], k)
    top = geo.loft("outer", [ring(80, 70, 16, 0, 146 - (z - 102) * 0.055, z) for z in (102, 104, 258, 260)], k)
    out += [foot, low, top]
    y0 = 137.0
    key = [
        (34.5, 262.5),
        (33, 267),
        (27, 277),
        (18, 287),
        (7, 295),
        (-5, 299),
        (-15, 298.4),
        (-24, 294.6),
        (-31, 287),
        (-34.5, 277),
        (-34.5, 262.5),
    ]
    cap = [(y0 + a, b) for a, b in geo.smooth(key, 3)] if hasattr(geo, "smooth") else [(y0 + a, b) for a, b in key]
    head = geo.prism("cap", cap, "x", -39.5, 39.5, k, 5, 3)
    out.append(head)
    out.append(block("neck", -30, 30, y0 - 26, y0 + 26, 256, 264, m["dark"]))
    out.append(block("arm", -17, 17, BOX[3] + 4, y0 - 20, 264, 289, m["dark"], 1.5, 2))
    # the four-armed plate on the back
    p = [
        (-54, 326),
        (-44, 334),
        (-20, 322),
        (20, 322),
        (44, 334),
        (54, 326),
        (42, 300),
        (42, 250),
        (54, 224),
        (44, 216),
        (20, 226),
        (-20, 226),
        (-44, 216),
        (-54, 224),
        (-42, 250),
        (-42, 300),
    ]
    out.append(sheet("vesa", p[::-1], [disc(0, 276, 5, 12)], BOX[3] + 4.4, BOX[3], m["dark"]))
    for x in (-47, 47):
        for z in (225, 325):
            out.append(
                turned("screw", [(3.6, BOX[3] + 4.4), (3.4, BOX[3] + 6), (2.0, BOX[3] + 6.6)], m["dark"], x, z, 14)
            )
    for ob in (foot, low, top):
        geo.shade(ob, math.radians(35))
    return out


def far(m):
    k = m["shell"]
    w, lo, hi, deep = BOX
    out = [geo.loft("f", [loop(W, H, 5, 0, MID, 1), loop(W, H, 5, RIM, MID, 1)], m["silver"], False, False)]
    out.append(
        geo.loft(
            "f",
            [
                loop(PIC[0], PIC[1], 0.4, 3, PZ, 1),
                loop(PIC[0] + 2.4, PIC[1] + 2.4, 1.2, 0, PZ, 1),
                loop(W, H, 5, 0, MID, 1),
            ],
            m["silver"],
            False,
            False,
        )
    )
    out.append(
        geo.loft(
            "f",
            [loop(W, H, 5, RIM, MID, 1), loop(W - 5, H - 5, 5, 37, MID, 1), loop(W - 40, H - 36, 9, 51, MID - 2, 1)],
            k,
            False,
            True,
        )
    )
    out.append(block("f", -w / 2, w / 2, 48, deep, lo, hi, k, 10, 1))
    out.append(block("f", -40, 40, 102, 172, 104, 296, k))
    out.append(block("f", -36, 36, 116, 182, 20, 106, k))
    out.append(
        geo.prism(
            "f",
            [(155 * math.cos(t), 90 + 101 * math.sin(t)) for t in (math.tau * i / 14 for i in range(14))],
            "z",
            0,
            23,
            k,
        )
    )
    return out


def build(a, arts):
    m = materials(a)
    glass, border = geo.crt_glass(PIC[0], PIC[1], 0, 4.4, PZ, PIC, m["screen"], m["tube"])
    geo.bpy.data.objects.remove(border)
    parts = [bezel(m), *shell(m), *marks(m, arts), *sockets(m, arts), *keys(m, arts), *stand(m)]
    parts.append(
        block("backing", -PIC[0] / 2 - 3, PIC[0] / 2 + 3, 6, 7, PZ - PIC[1] / 2 - 3, PZ + PIC[1] / 2 + 3, m["dark"])
    )
    groups = {"monitor": parts}
    return {
        "controls": controls(groups, LAMPS, {}), "groups": groups, "glass": glass, "ground": ground(m["silver"]), "noao": (),
        "far": lambda: far(m), "far_size": 2048, "ao_size": {"monitor": (2048, 2048)},
    }  # fmt: skip
