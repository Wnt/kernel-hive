"""The DataRover 840's case with all that sits in its walls, lying on its back in the frame of datarover_layout.py."""

import math

import geo
from machines import datarover_layout as lay
from machines import datarover_live as live
from machines.palm_unit import block, inset, lifted

try:
    from mathutils import Vector
except ImportError:
    Vector = None

GAP = 0.13
MAIN = [((-2, -24.9, -36), (43.2, 2, lay.SEAM)), ((-2, -2.3, lay.SEAM - 0.2), (42.2, 2, -7.1)), ((-2, -5.3, lay.SEAM - 0.2), (2.4, 2, -6.2))]
BACKUP = [((-2, -115, -36), (44.6, -88.9, -23.3))]


def ring(x, y, r, z, n=32, ry=None):
    return [Vector((x + r * math.cos(2 * math.pi * i / n), y + (ry or r) * math.sin(2 * math.pi * i / n), z)) for i in range(n)]


def turned(name, x, y, prof, mat, n=32):
    """Turned part or cutter standing on the face: prof = (radius, z)."""
    return geo.loft(name, [ring(x, y, r, z, n) for r, z in prof], mat)


def rod(name, axis, a, b, at, r, mat, n=24, soft=0.0):
    return geo.cylinder(name, r, a, b, axis, mat, at, n, soft)


def shrink(pts, d):
    """The outline drawn in by d as the lower half does: less at the rear wall and in front. A plain squeeze, so the corners keep their radius."""
    return [(d + x * (1 - 2 * d / lay.W), y * (1 - 0.78 * d / 113) - 0.38 * d) for x, y in pts]


def taper(z):
    return 0.244 * (lay.SEAM - z)


# --- the two halves --------------------------------------------------------


def outline():
    return [*lay.left_end(), *lay.right_part()]


def upper(m):
    r, side = 2.3, 0.45
    pts = outline()
    rings = [geo.xy(pts, lay.SEAM + 0.06)] + [geo.xy(inset(pts, side + i), -a) for i, a in reversed(geo.edge_arc(r, 5))]
    return geo.loft("case_front", rings, m["case"])


def under_rings(pick, floor, r=3.0):
    pts = outline()
    out = [(lay.SEAM - 0.06, 0.0)]
    out += [(floor + r - r * math.sin(math.pi / 2 * i / 5), taper(floor + r) + r * (1 - math.cos(math.pi / 2 * i / 5))) for i in range(6)]
    return [(pick(shrink(pts, d), z), z) for z, d in out]


def lower(m):
    """The underside is 3 mm lower under the batteries: two solids that run into each other."""
    n = len(lay.left_end())

    def right(p, z):
        rest = p[n:]
        return [(47.0, rest[-1][1]), (47.0, rest[0][1]), *rest[1:]]

    def left(p, z):
        a, b = lay.POD_X
        t = min(1.0, max(0.0, (z - lay.POD) / (lay.FLOOR - lay.POD)))
        x = a - 0.4 + (b - a) * t
        return [*p[:n], (x, p[n - 1][1]), (x, p[0][1])]

    return [geo.loft(name, [geo.xy(p, z) for p, z in reversed(under_rings(f, floor))], m["case"]) for name, f, floor in (("case_back", right, lay.FLOOR), ("case_pod", left, lay.POD))]


# --- the face --------------------------------------------------------------


def cover_seat(grow=0.0, n=10):
    """Outline of the hollow for the cover: its front edge is bowed."""
    a, b, r = 49.6 - grow, 165.0 + grow, 4.2
    front = [(a + r + (b - a - 2 * r) * i / n, -96.4 - grow - 4.3 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    lo = -96.4 - grow
    return [*lay.corner(a + r, lo + r, r, 180, 4)[:-1], *front, *lay.corner(b - r, lo + r, r, 270, 4)[1:], (b, 3), (a, 3)]


def face(m, case):
    void = m["void"]
    geo.cut(case, [geo.loft("c", [geo.xy(cover_seat(g), z) for g, z in ((0.35, 1), (0.35, 0.02), (0, -0.35), (0, lay.RECESS))], None)])
    x, y, z = lay.PICTURE
    w, h = lay.RASTER
    win = [geo.xy(geo.rrect(w + 2 * g, h + 2 * g, r, 4, x, y), q) for g, r, q in ((1.5, 1.6, 0.5), (1.5, 1.6, lay.RECESS + 0.01), (1.1, 1.3, lay.RECESS - 0.25), (0.15, 0.6, -2.95), (0.15, 0.6, z - 0.35))]
    geo.cut(case, [geo.loft("c", win, None)])
    x, y, a, b = lay.THUMB
    dish = [[Vector((x + a * k * math.cos(t), min(y - 0.02, y + b * k * math.sin(t)), q)) for t in (math.pi + math.pi * i / 24 for i in range(25))] for k, q in ((1.03, 0.6), (1.03, 0.02), (1, -0.25), (0.96, -1.2), (0.86, -2.3), (0.76, -2.75))]
    geo.cut(case, [geo.loft("c", dish, None)])
    geo.cut(case, [block("c", (104.3, -103.8, -8), (110.5, -100.4, -1), None)], void)
    out = [block("case_latch", (105.4, -102.7, -4.6), (109.4, -101.3, -3.1), m["case"], 0.2)]
    for bx, by in lay.OPTIONS.values():
        geo.cut(case, [turned("c", bx, by, ((6.7, 0.5), (6.7, 0.01), (6.35, -0.06), (6.0, -0.25), (5.7, -0.55), (5.5, -1.0), (5.4, -1.6)), None, 36)])
        geo.cut(case, [turned("c", bx, by, ((5.35, -1.2), (5.35, -4.5)), None, 36)], void)
    holes = [rod("c", "z", -1.4, 1, p, 0.52, None, 8) for p in (*lay.MIC, *lay.SPEAKER)]
    geo.cut(case, holes, void)
    return out


def options(m):
    """The two buttons; the left one is part of the pointing: with it pressed a tap means something else."""
    return {n: [turned(n, x, y, ((5.0, -4.2), (5.0, 0.15), (4.88, 0.42), (4.6, 0.6), (3.6, 0.76), (2.0, 0.86), (0.6, 0.9)), m["button"], 36)] for n, (x, y) in lay.OPTIONS.items()}


def flat_mark(m, arts, name, x0, y1, w, z=0.03):
    """Print on the face, x0 and y1 its upper left corner."""
    rect, k = arts[name]
    return geo.decal("d_" + name, w, w / k, (x0 + w / 2, y1 - w / k / 2, z), (1, 0, 0), (0, 1, 0), m["decal"], rect)


def glass(m):
    x, y, z = lay.PICTURE
    screen, edge = geo.crt_glass(lay.RASTER[0] + 2.4, lay.RASTER[1] + 2.4, 0, 0, 0, lay.RASTER, m["screen"], m["tube"])
    for ob in (screen, edge):
        geo.move(ob, (x, y, z), (-90, 0, 0))
    return screen, edge


# --- the walls -------------------------------------------------------------


def wall_mark(m, arts, name, side, at, w, h=None):
    """Print on a side wall above the seam, following its draught. `at` = (place along the wall, height) of its middle."""
    rect, k = arts[name]
    s, z = at
    lean = 0.45 / 12.4
    off = 0.06 - lean * (z - lay.SEAM)
    c, right, up = {
        "rear": ((s, off, z), (-1, 0, 0), (0, -lean, 1)),
        "right": ((lay.W + off, s, z), (0, 1, 0), (-lean, 0, 1)),
        "left": ((-off, s, z), (0, -1, 0), (lean, 0, 1)),
    }[side]
    return geo.decal("d_" + name, w, h or w / k, c, right, up, m["decal"], rect)


def rear(m, arts, front, back):
    """Hinge pocket, notches for the cover's barrels, telephone jack, back light switch, headphone and power jacks."""
    void = m["void"]
    b0, b1 = lay.BLOCK
    for ob in (front, back):
        geo.cut(ob, [block("c", (b0 - 0.3, -8.2, -19.7), (b1 + 0.3, 3, 2), None)])
    for x0, x1 in lay.BARRELS:
        geo.cut(front, [block("c", (x0 - 0.4, -5.4, -4.9), (x1 + 0.4, 3, 2), None)])
    out = []
    # what one sees in the pocket when the block is swung out: the opening for its catch and the reset button
    geo.cut(front, [block("c", (103.5, -11.5, -19.0), (118.0, -8, -14.0), None)], void)
    geo.cut(back, [block("c", (103.5, -11.5, -19.6), (118.0, -8, -14.0), None)], void)
    out.append(rod("reset", "y", -8.3, -7.9, (124.6, -16.6), 0.9, void, 14))
    x0, x1, z0, z1 = 142.0, 162.4, -22.7, -8.8
    for ob in (front, back):
        geo.cut(ob, [block("c", (x0, -1.6, z0), (x1, 3, z1), None)])
    # its door: the hinged edge is cut like a comb
    comb = [(x1 - 1.3, z0 + 0.12), (x1 - 0.8, z1 - 0.12), (x0 + 4.7, z1 - 0.12), (x0 + 4.7, z1 - 2.2), (x0 + 1.4, z1 - 2.2), (x0 + 1.4, z1 - 5.0), (x0 + 4.1, z1 - 5.0), (x0 + 4.1, z1 - 9.4), (x0 + 1.2, z1 - 9.4), (x0 + 1.2, z1 - 12.0), (x0 + 4.0, z1 - 12.0), (x0 + 4.0, z0 + 0.12)]
    out.append(geo.prism("tel_door", comb, "y", -1.45, -0.25, m["door"]))
    room = (0, 0.12, 0.12, -0.12, -0.12, 0.12, 0.12, -0.12, -0.12, 0)  # the teeth of the door turn between those of the strip
    strip = [(q - 0.22, z + d) for (q, z), d in zip(comb[2:], room, strict=True)]
    out.append(geo.prism("tel_strip", [*strip, (x0 + 0.1, z0 + 0.12), (x0 + 0.1, z1 - 0.12)], "y", -1.45, -0.3, m["door"]))
    out += live.tel_bay(m, front, back)
    rect, k = arts["handset"]
    out.append(geo.decal("d_handset", 13, 10.4, (153.4, -0.21, -15.7), (-1, 0, 0), (0, 0, 1), m["decal"], rect))
    for ob in (front, back):
        geo.cut(ob, [geo.hull("c", [(166.6, -2.6, -17.6), (174.6, -2.6, -17.6), (174.6, -2.6, -13.4), (166.6, -2.6, -13.4)], [(166.0, 1.2, -18.4), (175.4, 1.2, -18.4), (175.4, 1.2, -12.6), (166.0, 1.2, -12.6)], None)])
    out.append(block("switch_seat", (166.9, -2.62, -17.3), (174.3, -2.5, -13.7), void))
    out.append(block("switch_light", (169.0, -2.5, -15.2), (174.0, -1.4, -13.9), m["white"], 0.1))
    out.append(block("switch_light", (170.4, -1.6, -17.0), (172.9, 0.2, -14.0), m["white"], 0.15))
    for (x, z), r, bore, pin in (((68.2, -14.1), 3.55, 2.1, 0), ((56.0, -15.5), 5.1, 3.7, 1.55)):
        for ob in (front, back):
            geo.cut(ob, [rod("c", "y", -3.0, 3, (x, z), r, None, 32)], void)
        prof = ((r - 0.35, -2.9), (r - 0.35, -0.75), (r - 0.6, -0.5), (bore + 0.25, -0.5), (bore, -0.75), (bore, -2.9))
        rings = [[Vector((x + q * math.cos(2 * math.pi * i / 32), y, z + q * math.sin(2 * math.pi * i / 32))) for i in range(32)] for q, y in prof]
        out.append(geo.loft("jack", rings, m["jack"], cap0=False, cap1=False))
        if pin:
            out.append(rod("jack", "y", -2.95, -0.9, (x, z), pin, m["jack"], 20, 0.25))
            out.append(rod("jack_hole", "y", -0.92, -0.87, (x, z), 0.75, void, 14))
    for name, at, w in (("tel", (152.2, -6.5), 12.0), ("phones", (69.4, -8.9), 12.0), ("dc", (56.3, -8.95), 10.0), ("backlight", (168.9, -9.0), 19.0)):
        out.append(wall_mark(m, arts, name, "rear", at, w))
    return out


def left(m, arts, front):
    """Contrast wheel in its notch and the sliding power switch."""
    void = m["void"]
    y0, y1 = -36.9, -21.7
    arch = [(y0, -8.4), (y1, -8.4), (y1, -1.7), (-23.5, -0.7), (-26, 0.4), (-29.3, 1.0), (-32.6, 0.4), (-35.1, -0.7), (y0, -1.7)]
    geo.cut(front, [geo.prism("c", arch, "x", -2, 1.75, None)])
    geo.cut(front, [block("c", (1.2, -36.0, -3.0), (5.0, -22.6, -0.75), None)], void)
    n, r = 80, 9.4
    rim = [(10.0 + (r if k % 2 else r - 0.35) * math.cos(2 * math.pi * k / n), -29.3 + (r if k % 2 else r - 0.35) * math.sin(2 * math.pi * k / n)) for k in range(n)]
    wheel = geo.loft("wheel", [geo.xy(rim, z) for z in (-2.7, -1.0)], m["wheel"])
    y0, y1, z0, z1 = -61.2, -42.6, -8.4, -2.7
    geo.cut(front, [geo.prism("c", geo.rrect(y1 - y0, z1 - z0, 0.9, 3, (y0 + y1) / 2, (z0 + z1) / 2), "x", -2, 2.6, None)], void)
    slide = [geo.prism("power_slide", geo.rrect(15.0, 5.3, 1.0, 3, -50.4, -5.55), "x", 0.75, 2.5, m["case"], 0.15, 1)]
    slide += [block("power_slide", (-0.65, -q - 0.38, -8.0), (1.2, -q + 0.38, -3.1), m["case"], 0.3, 2) for q in (45.7, 48.7, 51.7, 54.6)]
    return [wheel, *slide, wall_mark(m, arts, "contrast", "left", (-28.8, -11.2), 14.0), wall_mark(m, arts, "power", "left", (-51.4, -11.2), 9.6)]


def right(m, arts, front, back):
    """Magic Bus behind its little door, the two card slots with their flaps and eject buttons."""
    void, w = m["void"], lay.W
    # the door runs round the front corner a little, so it is sawn out of the walls; a scoop above it for the nail
    box = [((w - 6, -103.4, -27.0), (w + 3, -86.0, lay.SEAM)), ((w - 6, -103.4, lay.SEAM - 0.1), (w + 3, -86.0, -8.9))]
    out = [lifted(back, "bus_door", box[:1], 0.35), lifted(front, "bus_door", box[1:], 0.35)]
    for ob in out:
        geo.move(ob, (-0.25, 0, 0))
    out += live.bus_bay(m, front, back, out)
    arch = [(-103.4, -10.5), (-86.0, -10.5), (-86.0, -8.9), (-88.4, -7.4), (-91.5, -6.3), (-94.7, -5.9), (-97.9, -6.3), (-101.0, -7.4), (-103.4, -8.9)]
    geo.cut(front, [geo.prism("c", arch, "x", w - 2.8, w + 3, None)])

    def side(z, d=0.0):  # the outer wall at height z
        return w - (taper(z) if z < lay.SEAM else 0.45 / 12.4 * (z - lay.SEAM)) - d

    def flap(name, y0, y1, z0, z1, mat, d=0.15, thick=1.3):
        zs = [z0, *([lay.SEAM] if z0 < lay.SEAM < z1 else []), z1]
        prof = [(side(z, d), z) for z in zs] + [(side(z, d) - thick, z) for z in reversed(zs)]
        return geo.loft(name, [[Vector((x, y, z)) for x, z in prof] for y in (y0, y1)], mat)

    # one long opening just under the seam
    geo.cut(back, [block("c", (w - 9, -83.6, -27.4), (w + 3, -7.4, -13), None)], void)
    for z0, z1 in ((-21.0, -15.6), (-27.1, -21.5)):
        out.append(flap("card_flap", -83.0 if z0 < -22 else -80.9, -26.8, z0, z1, m["case"], 0.25))
        out.append(flap("eject", -22.0, -8.6, z0 + 0.1, z1 - 0.2, m["flap"], 0.3, 4.0))
        out.append(block("steel_eject", (w - 7.0, -23.6, z0 + 1.6), (w - 5.0, -21.8, z0 + 2.9), m["steel"]))
    out.append(wall_mark(m, arts, "bus", "right", (-94.9, -3.4), 13.0))
    out.append(wall_mark(m, arts, "slots", "right", (-54.6, -11.3), 22.0))
    return out


def pen_slot(m, front, back):
    """Where the stylus goes in: a slit beside the right front corner."""
    geo.cut(back, [block("c", (146.8, -118, -21.6), (182.4, -99.0, -13), None)], m["void"])
    geo.cut(front, [geo.prism("c", [(168, -16), (182.4, -16), (182.4, -10.4), (180.8, -10.4), (174, -13.6)], "y", -118, -99.0, None)], m["void"])
    return []


# --- the underside ---------------------------------------------------------


def below(m, arts, name, at, z, w, turn=False, h=None):
    """Mark on the underside, read with the battery end up, or `turn`ed to read towards that end. `at` = its middle."""
    rect, k = arts[name]
    axes = ((-1, 0, 0), (0, 1, 0)) if turn else ((0, -1, 0), (-1, 0, 0))
    return geo.decal("d_" + name, w, h or w / k, (at[0], at[1], z - 0.04), *axes, m["decal"], rect)


def screw(m, x, y, z):
    head = turned("screw", x, y, ((2.05, z + 4.5), (2.05, z + 3.0), (1.8, z + 2.7)), m["screw"], 18)
    for w, h in ((2.4, 0.5), (0.5, 2.4)):
        geo.cut(head, [block("c", (x - w / 2, y - h / 2, z + 2), (x + w / 2, y + h / 2, z + 3.3), None)])
    return head


def grip(m, x, y):
    """Two bars for the thumb on a battery door."""
    return [block("case_bar", (x + q - 0.45, y - 6.2, lay.POD - 0.45), (x + q + 0.45, y + 6.2, lay.POD + 0.5), m["case"], 0.3, 2) for q in (0.6, 4.1)]


def underside(m, arts, back, pod):
    void, z = m["void"], lay.FLOOR
    out = []
    for x, y, q in lay.SCREWS:
        geo.cut(pod if q == lay.POD else back, [rod("c", "z", q - 2, q + 4.4, (x, y), 2.45, None, 22)], void)
        out.append(screw(m, x, y, q))
    # seat of the strut, open to the rear
    x0, x1 = lay.STRUT
    geo.cut(back, [block("c", (x0 - 0.35, -104.6, z - 2), (x1 + 0.35, 3, z + 2.5), None)])
    geo.cut(back, [block("c", (x0 - 0.35, -2.7, z - 2), (x1 + 0.35, 3, -19), None)])
    # the plain panel, the round ridge with the latch of the stand
    y0, y1 = -102.4, -7.9
    geo.cut(back, [geo.prism("c", geo.rrect(28.6, 94.5, 1.2, 3, 148.6, (y0 + y1) / 2), "z", z - 1, z + 0.3, None)])
    a, b = 164.3, 179.4
    for k, (u, v) in enumerate(((-62.6, y1 - 0.2), (y0 + 0.2, -78.4))):
        n = 12
        prof = [((a + b) / 2 - (b - a) / 2 * math.cos(math.pi * i / n), z + 0.4 - 3.4 * math.sin(math.pi * i / n) ** 0.7) for i in range(n + 1)]
        rings = []
        for y, s in ((u, 0.9), (u + (0.5 if u < v else -0.5), 1.0), (v - (1.2 if u < v else -1.2), 1.0), (v - (0.4 if u < v else -0.4), 0.93), (v, 0.8)):
            rings.append([Vector((x, y, z + 0.4 + (q - z - 0.4) * s)) for x, q in prof] + [Vector((b, y, z + 1)), Vector((a, y, z + 1))])
        out.append(geo.loft("case_ridge", rings, m["case"]))
    out.append(block("case_latch", (162.6, -78.0, z - 2.1), (178.6, -63.0, z + 1), m["case"], 0.7, 3))
    rect, _ = arts["chevron"]
    out.append(geo.decal("d_chevron", 12.6, 13.2, (170.8, -70.5, z - 2.14), (0, -1, 0), (-1, 0, 0), m["decal"], rect))
    out.append(below(m, arts, "cavity", (138.4, -54.0), z + 0.3, 4.0))
    feet = [((164.6, -100.0, z - 3.3), (168.0, -89.6, z)), ((45.0, -97.6, lay.POD - 0.55), (48.4, -87.4, lay.POD + 1))]
    out += [block("rubber", p, q, m["rubber"], 0.3, 2) for p, q in feet]
    # label
    rect, _ = arts["label"]
    geo.cut(back, [geo.prism("c", geo.rrect(26.2, 93.2, 0.7, 3, 66.6, -55.2), "z", z - 1, z + 0.25, None)])
    out.append(geo.decal("label", 92.6, 25.6, (66.6, -55.2, z + 0.2), (0, -1, 0), (-1, 0, 0), m["plate"], rect))
    # lock of the battery doors
    z = lay.POD
    seat = [geo.xy(geo.rrect(14.4 + 2 * g, 17.4 + 2 * g, 0.8, 3, 38.2, -56.6), q) for g, q in ((0.6, z - 1), (0.5, z), (-0.5, z + 1.3))]
    geo.cut(pod, [geo.loft("c", seat, None)])
    geo.cut(pod, [block("c", (33.6, -60.2, z - 1), (42.9, -53.0, z + 3.2), None)], void)
    out.append(block("lock_slide", (34.0, -59.9, z + 2.1), (42.5, -53.3, z + 3.1), m["case"]))
    out.append(block("lock_slide", (34.2, -57.2, z + 0.5), (42.4, -56.0, z + 2.6), m["case"], 0.3, 2))
    out.append(below(m, arts, "lock", (22.0, -56.6), z, 17.0, True))
    return out


def doors(m, arts, front, pod):
    """(main battery door, door of the backup cell): cut out of the case, so that every wall runs on across the gap."""
    main = lifted(pod, "door_main", [MAIN[0]], GAP)
    wall = lifted(front, "door_main", MAIN[1:], GAP)
    small = lifted(pod, "door_backup", BACKUP, GAP)
    z = lay.POD
    first = [main, wall, *grip(m, 34.6, -15.0), below(m, arts, "arrows", (32.0, -15.0), z, 15.0), below(m, arts, "main", (18.8, -20.6), z, 11.0, True)]
    second = [small, *grip(m, 34.6, -101.0), below(m, arts, "arrows", (32.0, -101.0), z, 15.0), below(m, arts, "backup", (18.2, -92.0), z, 11.0, True)]
    return first, second


def case(m, arts):
    """{name: objects} of the case without its stand, stylus and picture."""
    front = upper(m)
    back, pod = lower(m)
    keep = face(m, front)
    keep += [*rear(m, arts, front, back), *left(m, arts, front), *right(m, arts, front, back), *pen_slot(m, front, back)]
    low = underside(m, arts, back, pod)
    main, small = doors(m, arts, front, pod)
    marks = [("option", 29.9, -18.0, 10.0), ("option", 170.3, -17.9, 10.0), ("mic", 32.2, -7.1, 5.0), ("rabbit", 10.6, -91.2, 8.8)]
    keep += [flat_mark(m, arts, *q) for q in marks]
    return {"front": [front, *keep], "back": [back, pod, *low], "main": main, "backup": small, **options(m)}


def far(m):
    """Outline for the far version, near the shapes above."""
    k = m["case"]
    pts = [(0, -3), (3, 0), (182, 0), (185, -3), (185, -97), (182, -102), (150, -109.6), (128, -112.2), (105.5, -113), (80, -112), (55.5, -108.8), (49.6, -111.4), (3, -111.4), (0, -108.5)][::-1]
    low = shrink(pts, 5.0)
    seat = [(165, -1), (165, -96), (150, -99), (107, -101), (65, -99), (49.6, -96), (49.6, -1)]
    x, y, z = lay.PICTURE
    w, h = lay.RASTER[0] / 2, lay.RASTER[1] / 2
    hole = [(x + w, y + h), (x + w, y - h), (x + w * 0.6, y - h), (x, y - h), (x - w * 0.6, y - h), (x - w, y - h), (x - w, y + h)]
    side = geo.loft("f", [geo.xy(low, lay.FLOOR), geo.xy(shrink(pts, 2.8), lay.FLOOR + 3), geo.xy(pts, lay.SEAM), geo.xy(inset(pts, 0.6), -1.6), geo.xy(inset(pts, 2.2), 0.0)], k)
    geo.cut(side, [geo.loft("c", [geo.xy(seat[::-1], q) for q in (1.0, lay.RECESS)], None)])
    geo.cut(side, [geo.loft("c", [geo.xy(hole[::-1], q) for q in (1.0, z - 0.4)], None)])
    geo.cut(side, [block("c", (lay.BLOCK[0], -8, -19.7), (lay.BLOCK[1], 3, 2), None)])
    pod = geo.loft("f", [geo.xy([(4.6, -106), (47, -106), (47, -3), (4.6, -3)], lay.POD), geo.xy([(4.0, -107), (50, -107), (50, -2), (4.0, -2)], lay.FLOOR + 0.5)], k)
    knobs = [turned("f", bx, by, ((5.0, -0.2), (4.8, 0.7)), k, 10) for bx, by in lay.OPTIONS.values()]
    return [side, pod, *knobs]
