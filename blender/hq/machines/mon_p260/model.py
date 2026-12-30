"""IBM P260 (6552-63N, Stealth Black), a 21-inch display with a flat-faced Sony FD Trinitron tube, October 1999, for the console of the
RS/6000 S80. Origin on the desk under the middle of the foot, front -Y, millimetres.

Front: IBM's own photo of the 7044-270 set, straightened with the corners of the picture. Outer size and picture from IBM's reference.
Rear housing and the places of the sockets after the sister display Sony GDM-5410 (Sun 365-1399): ESTIMATE. Sources: sources.md.
Head frame: x 0 in the middle, y 0 the front, z 0 the desk; `build` puts the middle of the foot at the origin.
"""

import math

import commodore as cbm
import geo
import pipeline as pl
import ports
from machines.ultra20 import ports as up
from geo import Vector

from machines.mon_p260 import art as print_art
from machines import paint, place
from machines.ultra80 import desk as sister
from machines.dim8100.live import tag
from machines.shared.ibm_live import gather

VIEW, PICTURE = (403.0, 302.0), (388.0, 291.0)
W, TOP, LOW, DEEP = 498.0, 504.0, 81.0, 507.0  # LOW: lower edge of the frame
CZ = 292.0  # middle of the picture
SEAM, FLARE = 46.0, 272.0  # ends of the frame and of the sloping case
CHIN = (187.0, 46.5, 7.0)  # half width, lower edge, front face
RIB = 6.0
BAND = (56.5, 74.5, 140.0)  # smooth strip among the ribs: lower and upper edge, right end
BTN = 65.0  # height of the row of buttons
FOOT_Y = 200.0
REAR, BACK = 452.0, (124.0, 170.0)  # recessed face with the sockets; its lower and upper edge
SOCKETS = {"mains": 93.0, "dvi": 22.0, "vga": -44.0}
SOCKET_Z = 147.0
GO, GZ = 14.8, 6.0  # what the sister's rear cover is moved by to give IBM's height and depth
ABOUT = {"lamp_monitor": {"on": "#63e04c", "amber": "#ffa31a"}}


def art(a):
    return print_art.artwork(a)


def materials(a):
    m = {
        "mon": pl.material("mon", "#25272a", 0.5, normal=0.16, grain=a),
        "back": pl.material("back", "#212326", 0.6, normal=0.3, grain=a),
        "stand": pl.material("stand", "#17181a", 0.36, normal=0.12, grain=a),
        "decal": pl.material("decal", "#ffffff", 0.7, tex=f"{a}/p260_decals.png", blend=True),
        "print": pl.material("print", "#ffffff", 0.45, tex=f"{a}/p260_print.png"),
        "screen": pl.material("screen", "#14161a", 0.1),
        "tube": pl.material("tube", "#0d0e10", 0.1),
    }
    for n, c in print_art.SWATCH.items():
        m[n] = pl.material(n, "#%02x%02x%02x" % c, 0.42)
    return m


def block(name, x0, x1, y0, y1, z0, z1, mat, r=0.0, seg=2):
    return geo.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, r, seg)


def frame(w, h, r, y, z=(LOW + TOP) / 2, seg=4):
    return geo.xz(geo.rrect(w, h, r, seg, 0, z), y)


def front(m):
    """Broad flat frame that falls a little towards the picture, its thin raised lip and the black gasket behind it."""
    k, h = m["mon"], TOP - LOW
    vw, vh = VIEW
    ob = geo.loft(
        "bezel",
        [
            frame(W - 4, h - 4, 4, SEAM),
            frame(W, h, 5, SEAM - 1),
            frame(W, h, 5, 6),
            frame(W - 1.0, h - 1.0, 5, 3.4),
            frame(W - 3.4, h - 3.4, 5, 1.2),
            frame(W - 8, h - 8, 4, 0.2),
            frame(W - 16, h - 16, 4, 0.0),
            frame(vw + 22, vh + 22, 4, 0.7, CZ),
            frame(vw + 17.4, vh + 17.4, 3, 0.9, CZ),
            frame(vw + 16.6, vh + 16.6, 3, 0.2, CZ),
            frame(vw + 14.4, vh + 14.4, 3, 0.2, CZ),
            frame(vw + 13.2, vh + 13.2, 2.4, 3.2, CZ),
        ],
        k,
        False,
        False,
    )
    geo.shade(ob, math.radians(24))
    rim = geo.loft(
        "gasket",
        [frame(vw + 13.2, vh + 13.2, 2.4, 3.2, CZ), frame(vw + 3, vh + 3, 1.5, 7.4, CZ), frame(vw, vh, 1, 7.4, CZ)],
        m["gasket"],
        False,
        False,
    )
    return [ob, rim]


def chin(m, arts):
    """Ribbed box under the frame, cut away below towards the rear; a smooth strip carries the buttons."""
    k, (hw, z0, y) = m["mon"], CHIN
    # ribs: one comb outline in x and y, drawn down to the lower edge, which then runs up to the rear
    n = round(2 * hw / RIB)
    p = 2 * hw / n
    comb = []
    for i in range(n):
        x = -hw + p * i
        comb += [(x + 0.9, 0.0), (x + p - 2.3, 0.0), (x + p - 1.8, 1.9), (x + p + 0.4, 1.9)]
    comb = [(-hw, 1.0), *comb[:-2], (hw, 1.0)]
    rows = [(y, LOW + 3), (y, z0 + 1.0), (y + 0.8, z0), (y + 4.0, z0)]
    loops = [[Vector((x, yy + d * (1 if i < 3 else 0.2), z)) for x, d in comb] for i, (yy, z) in enumerate(rows)]
    ribs = geo.loft("ribs", loops, k, False, False, False)
    geo.shade(ribs, math.radians(30))
    prof = [(y + 2.2, LOW + 4), (y + 2.2, z0 + 0.6), (y + 4.0, z0), (72.0, LOW - 2), (72.0, LOW + 4)]
    out = [ribs, geo.prism("chin", prof, "x", -hw, hw, k, 0.6, 1)]
    for s in (-1, 1):  # the ribs go on round the sides
        for i in range(9):
            q = y + 5.5 + RIB * i
            foot = z0 + (LOW - 2 - z0) * max(0.0, (q + 3 - y - 4) / (72 - y - 4)) + 0.6
            out.append(block("siderib", *sorted((s * (hw - 0.5), s * (hw + 1.4))), q, q + 3.4, foot, LOW + 2, k))
    a, b, right = BAND
    pts = [(-hw + 1.6, a), (right - 9, a)]
    pts += [
        (right - 9 + 9 * math.sin(t), (a + b) / 2 - 9 * math.cos(t)) for t in (math.pi * i / 8 for i in range(1, 8))
    ]
    pts += [(right - 9, b), (-hw + 1.6, b)]
    out.append(geo.prism("strip", pts, "y", y - 0.5, y + 4, k, 0.35, 1))
    return out + controls(m, arts, y - 0.5)


def knob(m, x, r, y, cap, n=20):
    """Round button in a dished black ring."""

    def loop(q, d):
        return [
            Vector((x + q * math.cos(2 * math.pi * i / n), y + d, BTN + q * math.sin(2 * math.pi * i / n)))
            for i in range(n)
        ]

    ring = geo.loft(
        "ring", [loop(r + 1.3, 0.1), loop(r + 1.3, -0.5), loop(r + 0.7, -0.7), loop(r, 0.02)], m["button"], False, True
    )
    rings = [loop(r - 0.5, 0.1), loop(r - 0.5, -0.9), loop(r - 1.0, -1.3), loop(r * 0.4, -0.9), loop(0.2, -0.8)]
    top = geo.loft("button", rings, m[cap], False, True)
    for ob in (ring, top):
        geo.shade(ob, math.radians(38))
    return [ring, top]


def controls(m, arts, y):
    out = knob(m, -118.0, 2.3, y, "white", 12)
    for x in (-93.0, -6.5, 11.5, 52.5, 71.0):
        out += knob(m, x, 4.0, y, "button")
    out += knob(m, 32.0, 4.0, y, "white")
    out += knob(m, 128.0, 7.6, y, "button", 28)
    # slide switch between the two inputs
    out.append(block("slot", -76.0, -64.0, y - 0.25, y + 1, BTN - 3.2, BTN + 3.2, m["button"], 0.2, 1))
    out.append(block("slide", -69.6, -65.0, y - 2.0, y + 1, BTN - 2.5, BTN + 2.5, m["black"], 0.5, 2))
    out += tag("lamp_monitor", block("lamp", 106.4, 109.8, y - 0.6, y + 1, BTN - 1.4, BTN + 1.4, m["lampoff"], 0.6, 2))
    for n, w, x, z, yy in (("name", 17.0, -165.0, BTN, y - 0.12), ("ibm", 36.0, -0.5, 480.0, 0.0)):
        rect, asp = arts[n]
        if n == "ibm":  # the frame falls 0.7 mm from its outer band to the lip, over the width of the top bar
            u = (TOP - 8 - z) / (TOP - 8 - (CZ + VIEW[1] / 2 + 11))
            yy = 0.7 * u - 0.14
        lean = (0, -0.0174, 1) if n == "ibm" else (0, 0, 1)
        out.append(geo.decal("d_" + n, w, w / asp, (x, yy, z), (1, 0, 0), lean, m["decal"], rect))
    return out


def shift(pts):
    return [(y + GO, z + GZ) for y, z in pts]


def back(m, arts):
    k = m["back"]
    loops = []
    for i in range(11):
        t = i / 10
        q = t**1.75
        top, low, hw = TOP - 0.8 - 90.5 * q, LOW + 2 + 40 * t, W / 2 - 0.8 - 47 * q
        loops.append(geo.xz(geo.rrect(2 * hw, top - low, 9, 4, 0, (top + low) / 2), SEAM + 0.8 + (FLARE - SEAM) * t))
    case = geo.loft("case", loops, k, False, True)
    geo.shade(case, math.radians(50))
    seam = [frame(W - 5, TOP - LOW - 5, 4, q) for q in (SEAM - 2, SEAM + 3)]
    out = [case, geo.loft("seam", seam, m["dark"], False, False)]
    inner = [sister.profile(1 - i / 20, 24) for i in range(21)]
    core = [(FLARE - 2, BACK[0]), (REAR, BACK[0]), (REAR, BACK[1] - 1), *shift(inner)]
    out.append(geo.prism("core", core, "x", -200, 200, k, 1.2, 2))
    band = geo.prism("cover", shift(sister.strip(0.0, 1.0, 20, 0, 24.6)), "x", -201.2, 201.2, k)
    geo.bevel(band, 2.2, 3, 50)
    slots = [
        geo.prism("c", shift(sister.strip(0.10, 0.52, 5, 3, 9)), "x", x - 2.9, x + 2.9, None)
        for x in [15.0 * (i - 12) for i in range(25)]
    ]
    geo.cut(band, slots, m["dark"])
    out.append(band)
    rect = arts["vent"][0]
    for s in (-1, 1):
        at = (s * 200.12, REAR - 88, 200.0)
        out.append(geo.decal("d_vent", *print_art.VENT, at, (0, s, 0), (0, 0, 1), m["decal"], rect))
    return out + sockets(m, arts)


def sockets(m, arts):
    y, z = REAR, SOCKET_Z
    out = [geo.prism("plate", geo.rrect(118, 30, 1.5, 2, -11, z), "y", y - 0.5, y + 0.7, m["black"])]
    out += up.dvi(m, arts, SOCKETS["dvi"], z, y + 0.7)
    out += ports.dsub(m, arts, 9, SOCKETS["vga"], z, y + 0.7, "vga", size=(16.9, 8.3, 24.99))
    ix = SOCKETS["mains"]
    hole = ports.at(ports.iec_outline(24.2, 17.0, 5.2, 1.4), ix, z)
    shell = block("inlet", ix - 16, ix + 16, y - 4, y + 2.0, z - 12.5, z + 12.5, m["black"], 1.0, 2)
    geo.cut(shell, [geo.prism("c", hole, "y", y - 10, y + 6, None)], m["black"])
    well = geo.loft("inletwell", [geo.xz(hole, y + 0.6), geo.xz(hole, y - 12)], m["dark"], False, True)
    return [*out, shell, well, *ports.blades(m, ix, z, y + 0.4)]


def stand(m, light=False):
    """Round plate with a broad low drum on it, on which the head turns and tilts."""
    k, n = m["stand"], 16 if light else 56

    def turned(name, prof):
        loops = [
            [Vector((r * math.cos(t), FOOT_Y + r * math.sin(t), z)) for t in (2 * math.pi * j / n for j in range(n))]
            for r, z in prof
        ]
        ob = geo.loft(name, loops, k, True, False)
        geo.shade(ob, math.radians(35))
        return ob

    if light:
        return [turned("foot", [(140, 0), (140, 9), (87, 14), (85, 46), (110, 90)])]
    plate = [(137, 0.0), (139.5, 1.4), (140, 3), (140, 8.4), (139, 10.2), (136.6, 11), (90, 13.4), (86, 13.6)]
    drum = [(88, 10), (88, 13), (86.6, 14.6), (86, 16), (86, 41), (85, 42.6), (79, 42.6), (79, 46)]
    bowl = [(76 + 42 * math.sin(t), 43 + 60 * (1 - math.cos(t))) for t in (math.pi / 2 * i / 9 for i in range(10))]
    bowl.append((118, 126))
    return [turned("foot", plate), turned("drum", drum), turned("bowl", bowl)]


def far(m):
    k, h, mid = m["mon"], TOP - LOW, (LOW + TOP) / 2
    out = [
        geo.loft(
            "f",
            [
                frame(VIEW[0], VIEW[1], 1, 6, CZ, 1),
                frame(VIEW[0] + 14, VIEW[1] + 14, 1, 2, CZ, 1),
                frame(W, h, 5, 0, mid, 1),
                frame(W, h, 5, SEAM, mid, 1),
                frame(W - 26, 380, 8, 160, 288, 1),
                frame(402, 292, 8, FLARE, 267, 1),
            ],
            k,
            False,
            True,
        )
    ]
    side = [
        (FLARE - 1, 124),
        (REAR, 124),
        (REAR, 170),
        (506, 170),
        (505, 306),
        (486, 374),
        (445, 413),
        (395, 423),
        (FLARE - 1, 413),
    ]
    out.append(geo.prism("f", side, "x", -201, 201, m["back"]))
    hw, z0, y = CHIN
    out.append(geo.prism("f", [(y, LOW + 1), (y, z0), (y + 4, z0), (72, LOW - 2), (72, LOW + 1)], "x", -hw, hw, k))
    return out + stand(m, True)


def build(a, arts):
    m = materials(a)
    glass, edge = geo.crt_face(*VIEW, None, 7.0, CZ, PICTURE, m["screen"], m["tube"], corner=0)
    parts = [*front(m), *chin(m, arts), *back(m, arts), edge]
    base = stand(m)
    cbm.swatch([*parts, *base], arts["swatch"], m["print"])
    to = (0, -FOOT_Y, 0)
    place([*parts, *base, glass], to)
    groups = {"monitor": parts, "stand": base}
    return {
        "groups": groups, "controls": gather(groups, ABOUT, {}), "glass": glass, "ground": paint(m["mon"]), "noao": (),
        "far_size": 2048, "ao_size": {"monitor": (2048, 2048), "stand": (1024, 1024)}, "far": lambda: place(far(m), to),
    }  # fmt: skip
