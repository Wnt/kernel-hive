"""Atari 1050 disk drive (1983), a desk mate of the 800XL. Origin: middle of the front, y = 0 the front of the brown
frame, rear +y, z = 0 the desk. It does not open.

MEASURED  88.9 H x 188 W x 304.8 D mm (owner's manual, appendix M). Everything else SCALED from photos by a camera fit
          held by those figures, about 3 percent; table: atari800xl.sources.md. Prints come from atari800xl_art.py.

  drive(m, arts) -> parts     far(m) -> plain version     SIO1, SIO2, POWER: points the plugs push against (rear)
"""

import math

import geo
from machines.atari800xl_case import convex
from parts import mark

try:
    from mathutils import Vector
except ImportError:
    Vector = None

W, D, H = 188.0, 304.8, 88.9
SEAM, LOW = 41.0, 4.6
REAR = D - 3.2  # the sunk connector panel
SIO1, SIO2, POWER = (26.0, REAR, 17.6), (-18.6, REAR, 17.6), (-53.5, REAR, 16.6)
SELECT = (60.5, 14.4, 13.0, 5.4)
BARREL_END = 30.0
LEFT = (-1, 0, 0)


def planes():
    def tri(a, b, c, out):
        a, b, c = Vector(a), Vector(b), Vector(c)
        n = (b - a).cross(c - a).normalized()
        return a, n if n.dot(Vector(out)) > 0 else -n

    p = [(Vector((0, 0, LOW)), Vector((0, 0, -1))), (Vector((0, 0, H)), Vector((0, 0, 1))), (Vector((0, 0, 0)), Vector((0, -1, 0))), (Vector((0, D, 0)), Vector((0, 1, 0)))]
    p.append(tri((0, 0, 81.9), (1, 0, 81.9), (0, 9.2, 85.4), (0, -1, 1)))
    p.append(tri((0, 9.2, 85.4), (1, 9.2, 85.4), (0, 23.5, H), (0, -1, 1)))
    p.append(tri((0, D - 7, H), (1, D - 7, H), (0, D, H - 7.6), (0, 1, 1)))
    for s in (-1, 1):
        p.append((Vector((s * W / 2, 0, 0)), Vector((s, 0, 0))))
        p.append(tri((s * 84.6, 0, H), (s * 84.6, 9, H), (s * W / 2, 0, 80.2), (s, 0, 1)))
        p.append(tri((s * W / 2, 0, SEAM + 2), (s * W / 2, 9, SEAM + 2), (s * 91.2, 0, 19), (s, 0, -1)))
        p.append(tri((s * 91.2, 0, 19), (s * 91.2, 9, 19), (s * 83, 0, LOW), (s, 0, -1)))
    return p


FRAME = (-79.5, 75.5, 28.0, 77.4)  # opening of the brown frame
FACE_Y = 8.0


def slots_rear():
    return [(i - 10) * 7.55 for i in range(21)]


def slots_side():
    return [33.0 + 7.6 * i for i in range(34)]


def shell(m):
    body = convex("fdcase", planes(), m["cream"])
    geo.bevel(body, 0.8, 1, 20)
    body, front = geo.part(body, geo.box("t", (400, 40, 300), (0, -10.8, -50), None, 0))  # brown to y = 9.2
    front.data.materials.clear()
    front.data.materials.append(m["brown"])
    geo.cut(front, [geo.box("t", (400, 40, 20), (0, 0, -11.2), None, 0)])  # the frame ends at 8.8
    geo.cut(body, [geo.box("t", (400, 1.0, 300), (0, 9.2, -50), None, 0)])
    a, b, c, d = FRAME
    geo.cut(body, [geo.box("t", (b - a + 6, 45, d - c + 4), ((a + b) / 2, 28, c - 2), None, 0)], m["black"])  # room for the mechanism
    # parting line and the sunk panel at the rear
    geo.cut(body, [groove()])
    geo.cut(body, [geo.prism("t", [(83, D + 5), (83, D + 0.1), (77.5, REAR), (-77.5, REAR), (-83, D + 0.1), (-83, D + 5)], "z", -5, SEAM - 6.5, None)])
    # each vent is a shallow channel with a narrow slit along one side of its floor
    t = [geo.prism("t", [(D - 2.6, 49.8), (D + 3, 47.8), (D + 3, H + 4), (D - 8.6, H + 4), (D - 8.6, H - 3), (D - 2.6, H - 10)], "x", x - 1.9, x + 1.9, None) for x in slots_rear()]
    geo.cut(body, t)
    t = [geo.prism("t", [(D - 5.5, 50.6), (D - 2, 50.6), (D - 2, H - 9.6), (D - 7.6, H - 3.4), (D - 9.6, H - 5), (D - 5.5, H - 10)], "x", x - 1.85, x - 0.6, None) for x in slots_rear()]
    geo.cut(body, t, m["black"])
    for s in (-1, 1):
        geo.cut(body, [geo.box("t", (12, 3.9, 14), (s * (83.6 + 6), y, 77.6), None, 0) for y in slots_side()])
    dark = [geo.box("fill_slots", (0.35, 255, 0.35), (s * 83.5, 158.5, 78.2), m["black"], 0) for s in (-1, 1)]
    dark += [geo.box("fill_slots", (9.6, 255, 0.25), (s * 88.6, 158.5, 77.55), m["black"], 0) for s in (-1, 1)]
    dark += [geo.box("fill_slots", (0.25, 255, 10.0), (s * 83.65, 158.5, 77.6), m["black"], 0) for s in (-1, 1)]
    # the opening of the frame, its edges sloping in
    a, b, c, d = FRAME
    r = lambda i, y: geo.xz(geo.rrect(b - a + 2 * i, d - c + 2 * i, 0.6, 1, (a + b) / 2, (c + d) / 2), y)  # noqa: E731
    geo.cut(front, [geo.box("t", (17.2, 30, 8.4), (-58.3, 0, 11.6), None, 0)], m["black"])  # window of the power switch
    geo.cut(front, [geo.loft("t", [r(3.1, -0.6), r(2.6, 0), r(0, 4.6), r(0, 30)], None)])
    return [body, front, *dark]


def groove():
    """Hairline round the case at the parting line."""
    ob = geo.loft("t", [geo.xy(geo.rrect(2 * w, dd, 0.5, 1, 0, D / 2), z) for w, dd, z in ((93.4, D - 1.4, SEAM - 0.25), (110, D + 40, SEAM - 0.25), (110, D + 40, SEAM + 0.25), (93.4, D - 1.4, SEAM + 0.25))], None, closed=True)
    return ob


def mechanism(m, arts):
    """Black grained face of the drive in the frame: slot, lever, finger notches, light."""
    a, b, c, d = FRAME
    y = FACE_Y
    f = geo.box("drive", (b - a + 1, 30, d - c - 2.2), ((a + b) / 2, y + 15, c + 1.0), m["fdface"], 0.6, 1)
    # bevelled run-in under the slot, then the slot, then the half-round notches
    geo.cut(f, [geo.hull("t", [(-68.0, y - 1, 51.0), (66.5, y - 1, 51.0), (64.5, y + 4.4, 57.0), (-66, y + 4.4, 57.0)], [(-68.0, y - 1, 57.6), (66.5, y - 1, 57.6), (64.5, y + 4.4, 57.6), (-66, y + 4.4, 57.6)], None)])
    geo.cut(f, [geo.box("t", (131.4, 24, 2.7), (-0.9, y + 11, 56.9), None, 0)], m["black"])
    for s, z in ((1, 60.6), (-1, 55.0)):
        q = [(15.7 + 9.4 * math.cos(math.pi * i / 12), z + s * 9.4 * math.sin(math.pi * i / 12)) for i in range(13)]
        geo.cut(f, [geo.hull("t", [(x, y - 1, zz) for x, zz in q], [(15.7 + (x - 15.7) * 0.72, y + 4.6, z + (zz - z) * 0.72) for x, zz in q], None)])
    p = [f]
    # lever, turned down over the slot
    lv = geo.prism("lever", [(y + 2, 70.6), (y - 2.2, 70.6), (y - 5.0, 67.4), (y - 5.6, 58.4), (y - 4.2, 55.0), (y - 1.4, 55.0), (y + 2, 60.4)], "x", -46.0, -9.0, m["fdface"])
    geo.bevel(lv, 0.8, 2)
    p.append(lv)
    p.append(geo.box("leverbase", (44, 3, 5.0), (-27.5, y - 0.2, 68.6), m["fdface"], 0.5, 1))
    led = geo.cylinder("fdled", 2.1, y - 1.6, y + 1, "y", m["led"], (-61.7, 38.8), 12, 0.7)
    p.append(led)
    # tab with switch and light under the frame
    p.append(geo.box("tab", (45.0, 13.0, 7.2), (-53.2, 6.45, 3.0), m["brown"], 0.6, 2))
    p.append(geo.box("slide", (5.4, 4.0, 5.0), (-62.5, 3.4, 13.2), m["black"], 0.3, 1))
    p.append(geo.box("slidebed", (17, 0.6, 2.2), (-58.3, 5.6, 14.6), m["board"], 0))
    p.append(geo.cylinder("fdpower", 2.5, -1.6, 2, "y", m["led"], (-38.4, 16.4), 12, 0.9))
    p.append(mark(m, arts, "tab1050", arts["h"]["tab1050"], (-55.6, -0.06, 22.6)))
    return p


def strip(m, arts):
    """Metal strip over the sloping edge, folded down at both ends."""
    y0, y1 = 9.3, 23.2
    n = Vector((0, -(H - 85.4), 14.3)).normalized()
    z = lambda y: 85.4 + (H - 85.4) * (y - 9.2) / 14.3  # noqa: E731
    drop = H - 80.0
    loops = []
    for side, fall in ((-1, drop), (-1, 0), (1, 0), (1, drop)):  # the fold follows the slanting corner of the case
        ends = [Vector((side * 94.0, y, 80.3)) if fall else Vector((side * (84.6 + (H - z(y)) * 1.08), y, z(y))) for y in (y0, y1)]
        x = side
        lift = n if not fall else n * 0.6 + Vector((math.copysign(0.7, x), 0, 0.3))
        loops.append([ends[0] + lift * 0.05, ends[1] + lift * 0.05, ends[1] + lift * 0.5, ends[0] + lift * 0.5])
    ob = geo.loft("strip", loops, m["alu"])
    geo.shade(ob, math.radians(20))
    up = (0, 14.3, H - 85.4)
    mid = Vector((-73.9 + 25.3, (y0 + y1) / 2, z((y0 + y1) / 2))) + n * 0.56
    pr = mark(m, arts, "strip1050", arts["h"]["strip1050"], mid, (1, 0, 0), up)
    return [ob, pr]


def rear(m, arts, body):
    from machines.atari800xl_ports import circle, sio_shape, sio_socket

    t = [geo.prism("t", [(q[0] + a, q[2] + b) for a, b in sio_shape()], "y", REAR - 14.2, REAR + 5, None) for q in (SIO1, SIO2)]
    x, z, w, h = SELECT
    t.append(geo.box("t", (w, 8, h), (x, REAR, z - h / 2), None, 0))
    t.append(geo.cylinder("t", 5.4, REAR - 6, REAR + 5, "y", None, (POWER[0], POWER[2]), 24))
    geo.cut(body, t, m["black"])
    p = []
    for q in (SIO1, SIO2):
        p += sio_socket(m, q[0], q[2], REAR, flip=-1)
    p.append(geo.box("select", (4.4, 1.6, 3.4), (x + 2.6, REAR - 2.4, z - 1.7), m["socket"], 0.4, 1))  # set as drive 1: the black switch hides the white one
    c = (POWER[0], POWER[2])
    p.append(geo.loft("jack", [circle(5.3, REAR - 1.0, c), circle(3.1, REAR - 1.0, c), circle(3.0, REAR - 5.6, c)], m["socket"], False, False))
    p.append(geo.cylinder("jackpin", 1.0, REAR - 6, REAR - 1.8, "y", m["steel"], c, 8))
    y = REAR + 0.05
    for s, px, pz in (("SEL1050", 60.5, 24.4), ("IO1050", 3.6, 29.6), ("PWR1050", -56.0, 26.4)):
        p.append(mark(m, arts, s, arts["h"][s], (px, y, pz), LEFT))
    return p


def barrel_plug(m):
    from machines.atari800xl_ports import circle

    p = [geo.loft("barrel", [circle(2.75, 1), circle(2.75, -4.6)], m["steel"], False, True)]
    p.append(geo.loft("tail", [circle(r, y, (0, 0), 14) for r, y in ((4.2, -0.8), (4.6, -0.3), (4.6, 13), (3.8, 14), (2.6, BARREL_END))], m["cord"]))
    p += [geo.cylinder("rib", 4.2 - i * 0.25, 15.6 + i * 2.6, 17 + i * 2.6, "y", m["cord"], (0, 0), 10) for i in range(5)]
    return p


def drive(m, arts):
    body, front, *dark = shell(m)
    p = [body, front, *dark, *rear(m, arts, body), *mechanism(m, arts), *strip(m, arts)]
    for x in (-72, 72):
        for y in (34, D - 30):
            p.append(geo.cylinder("fdfoot", 7.0, 0, LOW + 0.4, "z", m["rubber"], (x, y), 16))
    return p


def far(m):
    body = convex("f", planes(), m["cream"])
    body, front = geo.part(body, geo.box("t", (400, 40, 300), (0, -10.8, -50), None, 0))
    front.data.materials.clear()
    front.data.materials.append(m["brown"])
    a, b, c, d = FRAME
    face = geo.face("f", [(a, -0.3, c), (b, -0.3, c), (b, -0.3, d), (a, -0.3, d)], (0, -1, 0), m["fdface"])
    bar = geo.face("f", [(-84, 9.6, 86.0), (84, 9.6, 86.0), (84, 22.8, 89.2), (-84, 22.8, 89.2)], (0, -0.23, 0.97), m["alu"])
    return [body, front, face, bar]
