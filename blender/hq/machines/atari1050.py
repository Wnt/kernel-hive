"""Atari 1050 disk drive (1983), a desk mate of the 800XL. Origin: middle of the front, y = 0 the front of the brown
frame, rear +y, z = 0 the desk. It does not open.

MEASURED  88.9 H x 188 W x 304.8 D mm (owner's manual, appendix M). Everything else SCALED from photos by a camera fit
          held by those figures, about 3 percent; table: atari800xl.sources.md. Prints come from atari800xl_art.py.

  drive(m, arts) -> parts     far(m) -> plain version     SIO1, SIO2, POWER: points the plugs push against (rear)
"""

import math

import geo
from commodore import rounded
from machines.atari800xl_case import convex
from parts import mark

try:
    from mathutils import Vector
except ImportError:
    Vector = None

W, D, H = 188.0, 304.8, 88.9
SEAM, LOW = 49.3, 3.2
REAR = D - 6.5  # the sunk connector panel
SIO1, SIO2, POWER = (23.9, REAR, 20.3), (-23.9, REAR, 20.3), (-58.2, REAR - 1.5, 20.2)
SELECT = (58.2, 24.8, 15.1, 9.8)
BARREL_END = 30.0
LEFT = (-1, 0, 0)


TOP1, TOP2 = 17.6, 37.3  # where the metal strip begins and ends
Z0, Z1 = 83.6, 86.3  # height of the front edge and of the strip's front edge
CORNER, SIDE = 84.4, 92.3  # upper edge of the flanks, which lean in above the parting line
RIM = 9.6  # the edge of the underside; its floor stands out to LOW
NOSE = 21.0  # the front slopes back below this height, except over the block with the power switch
BLOCK = (-77.0, -31.0)


def corner(y):
    """Height of the flank's upper edge; it falls a little towards the front."""
    return CORNER - 2.2 * max(0.0, 1 - y / TOP2)


def planes():
    def tri(a, b, c, out):
        a, b, c = Vector(a), Vector(b), Vector(c)
        n = (b - a).cross(c - a).normalized()
        return a, n if n.dot(Vector(out)) > 0 else -n

    p = [(Vector((0, 0, LOW)), Vector((0, 0, -1))), (Vector((0, 0, H)), Vector((0, 0, 1))), (Vector((0, 0, 0)), Vector((0, -1, 0))), (Vector((0, D, 0)), Vector((0, 1, 0)))]
    p.append(tri((0, 0, Z0), (1, 0, Z0), (0, TOP1, Z1), (0, -1, 1)))
    p.append(tri((0, TOP1, Z1), (1, TOP1, Z1), (0, TOP2, H), (0, -1, 1)))
    p.append(tri((0, D - 6, H), (1, D - 6, H), (0, D, CORNER), (0, 1, 1)))
    p.append(tri((0, D, SEAM), (1, D, SEAM), (0, D - 3.5, RIM), (0, 1, 0)))
    for s in (-1, 1):
        p.append(tri((s * W / 2, 0, SEAM), (s * W / 2, 9, SEAM), (s * SIDE, 0, CORNER), (s, 0, 0)))
        p.append(tri((s * 85.4, 0, H), (s * 85.4, 9, H), (s * SIDE, 0, CORNER), (s, 0, 1)))
        p.append(tri((s * 85.4, TOP2, H), (s * SIDE, TOP2, CORNER), (s * SIDE, 0, corner(0)), (s, 0, 1)))
        p.append(tri((s * W / 2, 0, SEAM), (s * W / 2, 9, SEAM), (s * 92.6, 0, RIM + 6), (s, 0, -1)))
        p.append(tri((s * 92.6, 0, RIM + 6), (s * 92.6, 9, RIM + 6), (s * 87.6, 0, RIM), (s, 0, -1)))
    return p


FRAME = (-79.5, 75.5, 28.0, 77.4)  # opening of the brown frame
FACE_Y = 8.0
FLOOR = (74.3, 28.0, 292.5)


def slots_rear():
    return [(i - 10) * 7.8 for i in range(21)]


def slots_side():
    return [50.4 + 7.92 * i for i in range(31)]


def slots_floor():
    return [54.6 - 7.8 * i for i in range(15)]


def hood():
    """What of the closed box is the brown front: 4 mm of the flanks, the slope below, the top as far as the metal strip."""
    s = [(-10, -5), (16.5, -5), (16.5, 14.5), (4.2, NOSE + 1.6), (4.2, 80.6), (TOP1, 80.6), (TOP1, 99), (-10, 99)]
    return geo.prism("t", s, "x", -200, 200, None)


def nose(x0, x1):
    """Cutter of the slope under the front."""
    return geo.prism("t", [(-9, NOSE + 5.8), (17, RIM), (17, -9), (-9, -9)], "x", x0, x1, None)


def rim():
    """Cutter round the raised floor of the underside, whose edges slope."""
    w, a, b = FLOOR
    lp = lambda i, z: geo.xy([(u * (w + i), v) for u, v in ((-1, a - i), (1, a - i), (1, b + i), (-1, b + i))], z)  # noqa: E731
    return geo.loft("t", [lp(0, LOW - 0.01), lp(5.6, RIM), lp(60, RIM), lp(60, -9), lp(0, -9)], None, closed=True)


def corners():
    """Cutters of the lower corners of the front, which are cut off less and less towards the rear."""
    return [geo.hull("t", [(s * 95.5, -1, 26.5), (s * 81.6, -1, 3), (s * 95.5, -1, 3)], [(s * 95.5, 17, 18), (s * 86.0, 17, 3), (s * 95.5, 17, 3)], None) for s in (-1, 1)]


def shell(m):
    body = convex("fdcase", planes(), m["cream"])
    geo.bevel(body, 0.8, 1, 20)
    body, front = geo.part(body, hood())
    front.name = "fdfront"
    front.data.materials.clear()
    front.data.materials.append(m["brown"])
    a, b = BLOCK
    geo.cut(front, [nose(-300, a), nose(b, 300)])  # between the two stands the block of the power switch
    geo.cut(front, corners())
    geo.cut(body, [rim()])
    a, b, c, d = FRAME
    geo.cut(body, [geo.box("t", (b - a + 6, 50, d - c + 4), ((a + b) / 2, 25, c - 2), None, 0)], m["black"])  # room for the mechanism
    # parting line and the sunk panel at the rear
    geo.cut(body, [groove()])
    geo.cut(body, [geo.prism("t", [(80, D + 5), (80, D + 0.1), (73.6, REAR), (-73.6, REAR), (-80, D + 0.1), (-80, D + 5)], "z", -5, SEAM - 8.8, None)])
    # the edge of the raised floor under the panel, open in 15 notches
    b = FLOOR[2]
    geo.cut(body, [geo.box("t", (3.9, 14, 12), (x, b + 2.6, LOW - 8.6), None, 0) for x in slots_floor()])
    geo.cut(body, [geo.box("t", (3.8, 11.0, RIM - LOW - 2.5), (x, b - 0.4, LOW + 1.8), None, 0) for x in slots_floor()], m["void"])
    # each vent is a shallow channel with a narrow slit along the outer side of its floor
    t = [geo.prism("t", [(D - 2.6, 58.4), (D + 3, 56.4), (D + 3, H + 4), (D - 7.6, H + 4), (D - 7.6, H - 3), (D - 2.6, H - 7)], "x", x - 1.9, x + 1.9, None) for x in slots_rear()]
    geo.cut(body, t)
    t = [geo.prism("t", [(D - 5.5, 59.2), (D - 2, 59.2), (D - 2, H - 7), (D - 6.6, H - 3.4), (D - 8.6, H - 5), (D - 5.5, H - 8)], "x", *((x - 1.85, x - 1.2) if x < 0 else (x + 1.2, x + 1.85)), None) for x in slots_rear()]
    geo.cut(body, t, m["black"])
    for s in (-1, 1):
        geo.cut(body, [geo.box("t", (12, 3.9, 14), (s * (84.4 + 6), y, 82.0), None, 0) for y in slots_side()])
    dark = [geo.box("fill_slots", (0.35, 246, 0.35), (s * 84.3, 169.2, 82.6), m["black"], 0) for s in (-1, 1)]
    dark += [geo.box("fill_slots", (7.6, 246, 0.25), (s * 88.5, 169.2, 81.95), m["black"], 0) for s in (-1, 1)]
    dark += [geo.box("fill_slots", (0.25, 246, 6.0), (s * 84.45, 169.2, 82.0), m["black"], 0) for s in (-1, 1)]
    # the opening of the frame, its edges sloping in; behind the thin front its walls go on to the mechanism
    a, b, c, d = FRAME
    r = lambda i, y: geo.xz([(a - i, c - i), (b + i, c - i), (b + i, d + i), (a - i, d + i)], y)  # noqa: E731
    lip = geo.box("lip", (b - a + 5, 5.2, d - c + 3.4), ((a + b) / 2, 6.7, c - 1.7), m["brown"], 0)
    geo.cut(lip, [geo.loft("t", [r(0, 0), r(0, 30)], None)])
    geo.cut(front, [geo.loft("t", [r(3.1, -0.6), r(2.6, 0), r(0, 4.15), r(0, 30)], None)])
    x0, x1, z0, z1 = WINDOW
    geo.cut(front, [geo.box("t", (x1 - x0, 14.0, z1 - z0), ((x0 + x1) / 2, 6.0, z0), None, 0)], m["pit"])
    geo.cut(body, [geo.box("t", (x1 - x0 + 1, 16.0, z1 - z0 + 1), ((x0 + x1) / 2, 12.0, z0 - 0.5), None, 0)], m["pit"])
    x, z = LAMP
    geo.cut(front, [geo.loft("t", [circle(q, y, (x, z), 20) for q, y in ((4.7, -0.6), (4.2, 0.0), (2.7, 2.6), (2.7, 6))], None)])
    front.data.materials.append(m["umber"])  # nothing lights the plastic from below
    for q in front.data.polygons:
        if q.normal.z < -0.3 and q.center.z < NOSE + 1:
            q.material_index = len(front.data.materials) - 1
    return [body, front, lip, *dark]


WINDOW = (-67.4, -49.7, 11.4, 19.8)
LAMP = (-38.6, 16.2)


def circle(r, y, at, n):
    return geo.xz([(at[0] + r * math.cos(2 * math.pi * i / n), at[1] + r * math.sin(2 * math.pi * i / n)) for i in range(n)], y)


def groove():
    """Hairline round the case at the parting line."""
    ob = geo.loft("t", [geo.xy(geo.rrect(2 * w, dd, 0.5, 1, 0, D / 2), z) for w, dd, z in ((93.4, D - 1.4, SEAM - 0.25), (110, D + 40, SEAM - 0.25), (110, D + 40, SEAM + 0.25), (93.4, D - 1.4, SEAM + 0.25))], None, closed=True)
    return ob


SHAFT = (-45.6, 68.0)  # x and z of the lever's shaft


def controls(parts, at):
    """Two lamps and the lever of the placed drive, whose group is called "drive"."""
    from commodore_live import named

    of = lambda name, x, y, z: {"of": "drive", "parts": named(parts, name), "at": (at[0] + x, at[1] + y, at[2] + z)}  # noqa: E731
    return {
        "lamp_fd0": {**of("fdled", -61.7, FACE_Y - 1.6, 38.8), "on": "#ff2436"},
        "lamp_drive_power": {**of("fdpower", LAMP[0], 0.7, LAMP[1]), "on": "#ff2436"},
        "lever_fd0": {**of("lever", SHAFT[0], FACE_Y - 0.3, SHAFT[1]), "name": "Lever of the disk drive", "open": {"axis": (0, 1, 0), "deg": -90, "time": 0.35}},
    }


def mechanism(m, arts):
    """Black grained face of the drive in the frame: slot, lever, finger notches, light."""
    a, b, c, d = FRAME
    y = FACE_Y
    f = geo.box("drive", (b - a + 1, 38, d - c - 2.2), ((a + b) / 2, y + 19, c + 1.0), m["fdface"], 0.6, 1)
    # bevelled run-in under the slot, the two finger scallops, then the slot
    geo.cut(f, [geo.hull("t", [(-77.6, y - 1, 49.8), (73.6, y - 1, 49.8), (68.6, y + 4.4, 57.0), (-71, y + 4.4, 57.0)], [(-77.6, y - 1, 57.6), (73.6, y - 1, 57.6), (68.6, y + 4.4, 57.6), (-71, y + 4.4, 57.6)], None)])
    for z in (60.2, 54.4):
        geo.cut(f, [geo.loft("t", [circle(q, y + e, (15.7, z), 24) for q, e in ((9.8, -0.6), (9.3, 0.0), (8.2, 1.1), (6.2, 2.2), (3.4, 3.0))], None)])
    geo.cut(f, [geo.box("t", (138.6, 36, 2.7), (-1.2, y + 17, 56.9), None, 0)], m["black"])
    p = [f, *(geo.box("guide", (13.0, 28, 0.9), (x, y + 20, 57.0), m["ivory"], 0) for x in (-63.8, 61.4))]
    # lever: a wide faceted wedge on its shaft, then the narrower grip. Drawn as it stands open, along the slot and over it;
    # then turned a quarter to the right about its shaft: shut, the grip hangs down across the slot
    y -= 0.7
    q = lambda x0, x1, z0, z1, yy: [(x0, yy, z0), (x1, yy, z0), (x1, yy, z1), (x0, yy, z1)]  # noqa: E731
    lever = [geo.hull("lever", q(-51.6, -39.6, 61.2, 73.4, y + 0.4), [(-48.6, y - 9.0, 63.6), (-43.2, y - 10.4, 63.0), (-42.0, y - 9.4, 71.2), (-48.2, y - 7.4, 71.4)], m["fdface"])]
    lever.append(geo.hull("lever", q(-43.0, -6.6, 63.0, 73.0, y + 0.4), q(-41.0, -8.0, 63.6, 72.6, y - 5.4), m["fdface"]))
    lever.append(geo.hull("lever", q(-41.0, -8.0, 63.6, 72.6, y - 5.4), q(-37.4, -9.6, 64.6, 69.0, y - 10.6), m["fdface"]))
    for o in lever:
        geo.bevel(o, 0.5, 1)
        geo.move(o, rot=(0, 90, 0), about=(SHAFT[0], 0, SHAFT[1]))
    p += lever
    y = FACE_Y
    led = geo.cylinder("fdled", 2.1, y - 1.6, y + 1, "y", m["led"], (-61.7, 38.8), 12, 0.7)
    p.append(led)
    # behind the window: the slide, pushed over to ON; the rest is dark
    x0, x1, z0, z1 = WINDOW
    p.append(geo.box("slide", (12.3, 4.0, z1 - z0 - 0.8), (x1 - 6.25, 3.2, z0 + 0.4), m["black"], 0.4, 1))
    p.append(geo.cylinder("fdpower", 2.6, 0.7, 5, "y", m["led"], LAMP, 14, 0.9))
    p.append(mark(m, arts, "tab1050", arts["h"]["tab1050"], (-55.6, -0.06, 22.6)))
    return p


def strip(m, arts):
    """Metal strip over the sloping edge, folded down at both ends."""
    y0, y1 = TOP1 + 0.1, TOP2 - 0.1
    n = Vector((0, -(H - Z1), TOP2 - TOP1)).normalized()
    z = lambda y: Z1 + (H - Z1) * (y - TOP1) / (TOP2 - TOP1)  # noqa: E731
    loops = []
    for side, fall in ((-1, True), (-1, False), (1, False), (1, True)):  # the fold follows the slanting corner of the case
        ends = [Vector((side * (SIDE + 0.05), y, corner(y) + 0.1)) if fall else Vector((side * (SIDE - (z(y) - corner(y)) * (SIDE - 85.4) / (H - CORNER)), y, z(y))) for y in (y0, y1)]
        x = side
        lift = n if not fall else n * 0.6 + Vector((math.copysign(0.7, x), 0, 0.3))
        loops.append([ends[0] + lift * 0.05, ends[1] + lift * 0.05, ends[1] + lift * 0.5, ends[0] + lift * 0.5])
    ob = geo.loft("strip", loops, m["alu"])
    geo.shade(ob, math.radians(20))
    up = (0, TOP2 - TOP1, H - Z1)
    mid = Vector((-73.9 + 25.3, (y0 + y1) / 2, z((y0 + y1) / 2))) + n * 0.56
    pr = mark(m, arts, "strip1050", arts["h"]["strip1050"], mid, (1, 0, 0), up)
    return [ob, pr]


def rear(m, arts, body):
    from machines.atari800xl_ports import circle as ring
    from machines.atari800xl_ports import sio_shape, sio_socket

    t = [geo.prism("t", [(q[0] + a, q[2] + b) for a, b in sio_shape()], "y", REAR - 14.2, REAR + 5, None) for q in (SIO1, SIO2)]
    x, z, w, h = SELECT
    t.append(geo.box("t", (w, 16, h), (x, REAR, z - h / 2), None, 0))
    c = (POWER[0], POWER[2])
    geo.cut(body, [geo.loft("t", [ring(r, REAR + y, c) for r, y in ((7.35, 0.9), (6.75, 0.0), (5.25, -2.0), (5.25, -2.5))], None)], m["cone"])
    t.append(geo.cylinder("t", 5.25, REAR - 8, REAR - 2.4, "y", None, c, 24))
    geo.cut(body, t, m["black"])
    p = []
    for q in (SIO1, SIO2):
        p += sio_socket(m, q[0], q[2], REAR, flip=-1)
    # the slide switch: its grey body fills the lower half, the black slide stands above it
    p.append(geo.box("select", (w + 0.6, 3, 5.2), (x, REAR - 5.0, z - h / 2 - 0.4), m["insert"], 0.4, 1))
    p.append(geo.box("select", (5.6, 3.4, 4.2), (x + 0.4, REAR - 5.6, z + 0.1), m["black"], 0.3, 1))
    p.append(geo.loft("jack", [ring(5.25, REAR - 2.4, c), ring(3.4, REAR - 2.4, c), ring(3.1, REAR - 7.6, c)], m["shell"], False, False))
    p.append(geo.cylinder("jackpin", 1.0, REAR - 7.9, REAR - 3.2, "y", m["bright"], c, 8))
    y = REAR + 0.05
    for s, px, pz in (("SEL1050", 57.9, 33.9), ("IO1050", 0.0, 33.35), ("PWR1050", -58.2, 33.9)):
        p.append(mark(m, arts, s, arts["h"][s], (px, y, pz), LEFT))
    return p


def barrel_plug(m):
    p = [geo.loft("barrel", [circle(2.75, 1, (0, 0), 24), circle(2.75, -4.6, (0, 0), 24)], m["steel"], False, True)]
    p.append(geo.loft("tail", [circle(r, y, (0, 0), 14) for r, y in ((4.2, -0.8), (4.6, -0.3), (4.6, 13), (3.8, 14), (2.6, BARREL_END))], m["cord"]))
    p += [geo.cylinder("rib", 4.2 - i * 0.25, 15.6 + i * 2.6, 17 + i * 2.6, "y", m["cord"], (0, 0), 10) for i in range(5)]
    return p


def drive(m, arts):
    body, front, *dark = shell(m)
    p = [body, front, *dark, *rear(m, arts, body), *mechanism(m, arts), *strip(m, arts)]
    return [*p, *underside(m, arts)]


def underside(m, arts):
    """Feet, vents, screw holes, the two brown lugs that hold the front, label. The side vents are drawn on, not cut."""
    p = [geo.cylinder("fdfoot", 6.8, 0, LOW + 0.4, "z", m["rubber"], (x, y), 16) for x in (-66.5, 66.5) for y in (35.5, 283.5)]
    a, b = BLOCK
    p.append(geo.box("plinth", (b - a, 14, RIM - LOW + 1), ((a + b) / 2, 23.4, LOW), m["cream"], 0.4, 1))
    w = FLOOR[0]
    e = 0.05
    for i in range(27):
        y = 64.4 + 7.96 * i
        for s in (-1, 1):
            if i not in (1, 25):  # those two are closed on the rim
                g = [(s * (w + 5.5), RIM - e), (s * 87.0, RIM - e)] if i != 8 else []
                u = [(s * (w - 2.0), LOW - e), (s * w, LOW - e), (s * (w + 5.5), RIM - e), *g[1:]]
            else:
                u = [(s * (w - 2.0), LOW - e), (s * w, LOW - e), (s * (w + 2.0), LOW + 1.85 - e)]
            p += [geo.face("fdvent", [(q[0], y - 1.9, q[1]), (q[0], y + 1.9, q[1]), (r[0], y + 1.9, r[1]), (r[0], y - 1.9, r[1])], (0, 0, -1), m["void"]) for q, r in zip(u, u[1:], strict=False)]
    for s in (-1, 1):
        for y in (56.4, 277.8):
            p.append(geo.face("fdhole", geo.xy(geo.rrect(7.4, 7.4, 3.7, 2, s * 83.2, y), RIM - e), (0, 0, -1), m["void"]))
    for x in (82.0, -20.5):
        p.append(geo.box("lug", (9.4, 7.6, 1.4), (x, 18.6, RIM - 0.5), m["brown"], 0))
        p.append(geo.cylinder("lugscrew", 2.6, RIM - 0.9, RIM, "z", m["steel"], (x, 18.8), 10))
    p.append(rounded(m, arts, "label1050", 73.0, 52.5, 0.4, (0.0, 164.8, LOW - e), (-1, 0, 0), (0, 1, 0)))
    return p


def far(m):
    body, front = geo.part(convex("f", planes(), m["cream"]), hood())
    front.data.materials.clear()
    front.data.materials.append(m["brown"])
    x0, x1 = BLOCK
    geo.cut(front, [nose(-300, x0), nose(x1, 300)])
    geo.cut(front, corners())
    geo.cut(body, [rim()])
    low = [geo.box("f", (x1 - x0, 14, RIM - LOW + 1), ((x0 + x1) / 2, 23.4, LOW), m["cream"], 0)]
    low += [geo.cylinder("f", 6.8, 0, LOW + 0.4, "z", m["rubber"], (x, y), 8) for x in (-66.5, 66.5) for y in (35.5, 283.5)]
    a, b, c, d = FRAME
    face = geo.face("f", [(a, -0.3, c), (b, -0.3, c), (b, -0.3, d), (a, -0.3, d)], (0, -1, 0), m["fdface"])
    bar = geo.face("f", [(-84, TOP1, Z1 + 0.3), (84, TOP1, Z1 + 0.3), (84, TOP2, H + 0.3), (-84, TOP2, H + 0.3)], (0, -0.17, 0.98), m["alu"])
    return [body, front, face, bar, *low]
