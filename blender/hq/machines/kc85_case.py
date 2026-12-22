"""KC 85/4 base unit: two moulded frames, two bent sheets, the side rails, front and rear panels, module covers,
sockets, buttons and feet. Millimetres; x = 0 the middle, y = 0 the front of the frame and 257 the rear, z = 0 the
underside of the frame (the feet reach to -7). Sizes and their sources: kc85.sources.md."""

import math

import geo
from parts import wide

try:
    import bmesh
    import bpy
    from mathutils import Vector
except ImportError:
    bmesh = bpy = Vector = None

W, D, H, R = 384.0, 257.0, 71.5, 11.0
BEZEL, LIP = 15.0, 1.7  # depth of a frame; its edge seen from the front
RAIL = 31.0  # height of the side rails' middle line
FOOTX = 163.0
PF, PR = 0.7, D - 0.7  # faces of the front and the rear panel
SLOTS = {"c": (-112.7, 51.6), "8": (30.9, 51.4)}
SW, SH = 124.0, 19.5
TAPE, KEYB = (-132.4, 25.4), (-91.7, 25.4)
AERIAL, MAINS = (38.4, 51.0), (163.6, 15.3)  # cable outlets of the rear
fx = lambda px: (px - 1001) * 0.2019  # noqa: E731  a pixel of the straight front photo in mm
fz = lambda py: (930 - py) * 0.2019  # noqa: E731
rx = lambda u: 192 - u  # noqa: E731  from the squared-up rear photo: u from its left, v from the top
rz = lambda v: H - v  # noqa: E731


def ring(inset, y, flip=False, z0=H / 2, seg=6):
    r = max(R - inset, 1.0)
    return geo.xz(geo.rrect(W - 2 * inset, H - 2 * inset, r, seg, 0, z0), (D - y) if flip else y)


def stadium(w, h, x, z, n=5):
    return geo.rrect(w, h, h / 2 - 0.01, n, x, z)


def frame(m, rear=False):
    """Moulded frame with a wall of 2.5 mm; the front and the rear one are alike."""
    p = [(0, BEZEL), (0, 1.6), (0.25, 0.75), (0.75, 0.2), (1.2, 0.0), (LIP, 0.35), (LIP, 1.9), (2.5, 1.9), (2.5, BEZEL)]
    ob = geo.loft("frame", [ring(i, y, rear) for i, y in p], m["frame"], closed=True)
    y = 12.95 if not rear else D - 12.95
    cuts = [geo.box("t", (25.4, 4.6, 3), (s * 164, y + (0.4 if not rear else -0.4), H - 0.9), None, 0) for s in (-1, 1)]
    geo.cut(ob, cuts, m["frame"])
    out = [ob]
    for s in (-1, 1):
        y0 = 10.6 if not rear else D - 15.0
        out.append(geo.box("foot", (24.4, 4.4, 7.6), (s * FOOTX, y0 + 2.2, -7), m["frame"], 0.7, 1))
        # rounded end of the side rail
        a, b = (6.2, BEZEL + 0.05)
        pts = [(b, RAIL - 6), *((a + 6 - 6 * math.sin(t), RAIL - 6 * math.cos(t)) for t in (math.pi * i / 8 for i in range(9))), (b, RAIL + 6)]
        if rear:
            pts = [(D - y1, z) for y1, z in reversed(pts)]
        x0, x1 = sorted((s * (W / 2 - 1), s * (W / 2 + 1.6)))
        out.append(geo.prism("tab", pts, "x", x0, x1, m["frame"], 0.5, 1))
    return out


VENTX = [c + 20.55 * i for c in (-172.0, -79.1, 15.0, 109.7) for i in range(4)]  # middles of the 16 columns
VENTY = [D - 34.1 - 7.26 * i for i in range(12)]
SCREWS = [(s, y, z) for s in (-1, 1) for y in (48, D - 47) for z in (RAIL + 13.3, RAIL - 13.3)]


def slot(x, y, w=7.55, r=1.75):
    """One vent, 8 corners."""
    s = w - 0.97 * r
    return [(x + s, y - r), (x + w, y - r / 2), (x + w, y + r / 2), (x + s, y + r), (x - s, y + r), (x - w, y + r / 2), (x - w, y - r / 2), (x - s, y - r)]


def drop_skin(ob, axis, at):
    """Take the flat inner skin of a sheet away: the walls of its openings stay, and the outer skin shows from both sides."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if abs(f.normal[axis]) > 0.9 and abs(f.calc_center_median()[axis] - at) < 0.02], context="FACES")
    bm.to_mesh(ob.data)
    bm.free()


def one_skin(ob, z):
    """`drop_skin` for a bent sheet, but only where the vents are: there it doubles the triangles and nobody sees it."""
    drop_skin(ob, 2, z)
    w, ends = W / 2 - R, ((BEZEL + 0.35, VENTY[-1] - 4), (VENTY[0] + 4, D - BEZEL - 0.35))
    return [geo.face("sheet", [Vector(q) for q in ((-w, a, z), (w, a, z), (w, b, z), (-w, b, z))], (0, 0, 1 if z < H / 2 else -1), ob.data.materials[0]) for a, b in ends]


def sheet(m, arts, low):
    """One of the two bent covers: 1 mm sheet, from under the rail round the edge to the other side."""
    side = []
    for i in (0.4, 1.4):
        r, w = R - i, W / 2 - i
        arc = [(w - r + r * math.cos(a), H - i - r + r * math.sin(a)) for a in (math.pi / 2 * k / 6 for k in range(7))]
        half = [(w, RAIL + 0.3), *arc]
        side.append(half + [(-x, z) for x, z in reversed(half)])
    pts = side[0] + side[1][::-1]
    if low:
        pts = [(x, 0.0 + (H - z) if z > RAIL + 1 else RAIL - 0.3) for x, z in pts]
    ob = geo.prism("sheet", pts, "y", BEZEL + 0.35, D - BEZEL - 0.35, m["sheet"])
    out = [ob]
    mine = [q for q in SCREWS if (q[2] < RAIL) == low]
    dish = []
    for s, y, z in mine:
        x = s * (W / 2 - 0.4)
        dish.append(geo.loft("t", [geo.yz([(y + r * math.cos(a), z + r * math.sin(a)) for a in (math.pi * k / 7 for k in range(14))], x + s * dx) for r, dx in ((4.4, 0.4), (4.1, 0), (3.0, -0.7))], None))
    geo.cut(ob, dish, m["sheet"])
    a, b = (-2, 4) if low else (H - 4, H + 2)
    geo.cut(ob, [geo.prism("t", slot(x, y), "z", a, b, None) for x in VENTX for y in VENTY], m["sheet"])
    out += one_skin(ob, 1.4 if low else H - 1.4)
    geo.shade(ob, math.radians(35))
    for s, y, z in mine:
        x = s * (W / 2 - 1.15)
        f = [geo.yz([(y + r * math.cos(a), z + r * math.sin(a)) for a in (math.pi * k / 7 for k in range(14))], x + s * dx) for r, dx in ((2.7, 0), (2.7, 0.6), (2.0, 1.1))]
        out.append(geo.loft("screw", f, m["screw"], False, True))
        for u, v in ((2.9, 0.8), (0.8, 2.9)):
            out.append(geo.decal("cross", u, v, (x + s * 1.13, y, z), (0, s, 0), (0, 0, 1), m["void"], (0, 0, 0, 0)))
    return out


def rails(m):
    return [geo.prism("rail", [(s * (W / 2 - 1.0), RAIL - 6), (s * (W / 2 + 1.4), RAIL - 5.7), (s * (W / 2 + 1.4), RAIL + 5.7), (s * (W / 2 - 1.0), RAIL + 6)], "y", BEZEL + 0.1, D - BEZEL - 0.1, m["strip"]) for s in (-1, 1)]


def hole(name, pts, y0, y1, mat):
    """Wall of an opening behind the panel."""
    return geo.loft(name, [geo.xz(pts, y0), geo.xz(pts, y1)], mat, False, False)


def bar(m, a, b, t, y, face=-1):
    """A printed line from a to b (x, z)."""
    (x0, z0), (x1, z1) = a, b
    d = math.hypot(x1 - x0, z1 - z0)
    nx, nz = -(z1 - z0) / d * t / 2, (x1 - x0) / d * t / 2
    ex, ez = (x1 - x0) / d * t / 2, (z1 - z0) / d * t / 2
    q = [(x0 - ex + nx, z0 - ez + nz), (x0 - ex - nx, z0 - ez - nz), (x1 + ex - nx, z1 + ez - nz), (x1 + ex + nx, z1 + ez + nz)]
    return geo.face("bar", [Vector((x, y, z)) for x, z in q], (0, face, 0), m["ink"])


def panel(m, flip, holes):
    y = PF if not flip else PR - 1
    ob = geo.prism("panel", geo.rrect(W - 2 * LIP - 0.5, H - 2 * LIP - 0.5, R - LIP - 0.2, 6, 0, H / 2), "y", y, y + 1, m["alu"])
    for group in holes:
        geo.cut(ob, [geo.prism("t", p, "y", y - 3, y + 4, None) for p in group], m["alu"])
    return ob


def socket(m, arts, at):
    x, z = at
    p = [hole("bore", stadium(16.4, 16.4, x, z), PF + 0.9, PF + 2.6, m["soft"])]
    c = [geo.xz(stadium(d, d, x, z), y) for d, y in ((16.4, PF + 2.6), (14.7, PF + 2.6), (13.4, PF + 3.2), (12.7, PF + 6.4))]
    p.append(geo.loft("collar", c, m["black"], False, True))
    p.append(geo.decal("p_din", 12.6, 12.6, (x, PF + 6.35, z), (1, 0, 0), (0, 0, 1), m["decal"], arts["din"][0]))
    p.append(geo.box("earth", (1.7, 1.2, 0.7), (x, PF + 2.6, z - 8.0), m["screw"], 0))
    return p


BUTTONS = {"RESET": (fx(1343.5), fz(832)), "POWER": (fx(1660), fz(832))}
LEDS = {"green": (fx(926), fz(831)), "red": (fx(1544), fz(832))}
# printed lines from each control to its name: pixels of the front photo
LEADS = {"TAPE": ((373, 831), (427, 887), (475, 887), 431, 874), "KEYBOARD": ((577, 834), (629, 887), (719, 887), 628, 875), "SYSTEM": ((935, 840), (983, 889), (1063, 889), 993, 877),
         "RESET": ((1390, 847), (1431, 890), (1502, 890), 1449, 879), "POWER": ((1704, 848), (1747, 890), (1822, 890), 1760, 877)}  # fmt: skip


def front(m, arts):
    slots = [geo.rrect(SW, SH, 0.6, 1, x, z) for x, z in SLOTS.values()]
    round_ = [stadium(16.4, 16.4, *TAPE), stadium(16.4, 16.4, *KEYB), *(stadium(4.8, 4.8, *q, 3) for q in LEDS.values()), *(stadium(21.6, 8.4, *q) for q in BUTTONS.values())]
    p = [panel(m, False, [slots, round_])]
    y = PF - 0.05
    p.append(bar(m, (fx(58), fz(757.5)), (fx(1945), fz(757.5)), 0.7, y))
    for s, (a, b, c, tx, tz) in LEADS.items():
        q = [(fx(u), fz(v)) for u, v in (a, b, c)]
        p += [bar(m, q[0], q[1], 0.42, y), bar(m, q[1], q[2], 0.42, y)]
        w = arts["h"][s] * arts[s][1]
        p.append(wide(m, arts, s, w, (fx(tx) + w / 2, y, fz(tz))))
    for s, px, pz in (("C", 104, 644.5), ("8", 809, 647.5)):
        p.append(wide(m, arts, s, arts["h"][s] * arts[s][1], (fx(px), y, fz(pz))))
    p.append(wide(m, arts, "logo", 53.0, (fx(1555) - 0.3 + 26.5, y, fz(666.5))))
    p.append(wide(m, arts, "BASIS", 24.6, (fx(1681), y, fz(703.5))))
    p += socket(m, arts, TAPE) + socket(m, arts, KEYB)
    for n, (x, z) in LEDS.items():
        dome = [geo.xz(stadium(2 * r, 2 * r, x, z, 3), yy) for r, yy in ((2.2, PF + 2), (2.2, PF - 0.2), (1.7, PF - 0.9), (0.8, PF - 1.3))]
        p.append(geo.loft("caps_led", dome, m[n], False, True))
        geo.shade(p[-1], math.radians(70))
    for x, z in BUTTONS.values():
        b = [geo.xz(stadium(20.5 - 2 * i, 7.3 - 2 * i, x, z), yy) for i, yy in ((0, PF + 6), (0, -7.0), (0.25, -7.6), (0.8, -8.0))]
        p.append(geo.loft("button", b, m["frame"], False, True))
    p.append(geo.box("fill_dark", (370, 0.4, 62), (0, 8.4, 4.5), m["void"], 0))
    return p


def cover(m, x, z):
    """Blank cover of a module slot: raised block with a finger notch above and below; its plug sits in the slot."""
    hw, hh, r = 64.9, 12.6, 2.2
    top = [(14.6, hh), (12.4, hh - 2), (-10.6, hh - 2), (-13.2, hh)]
    pts = [(hw - r, hh), *top, (-hw + r, hh)]
    arc = lambda cx, cz, a0: [(cx + r * math.cos(a0 + math.pi / 6 * i), cz + r * math.sin(a0 + math.pi / 6 * i)) for i in range(4)]  # noqa: E731
    pts = [*arc(hw - r, -hh + r, -math.pi / 2), *arc(hw - r, hh - r, 0), *top, *arc(-hw + r, hh - r, math.pi / 2), *arc(-hw + r, -hh + r, math.pi)]
    pts += [(-13.2, -hh), (-10.6, -hh + 2), (12.4, -hh + 2), (14.6, -hh)]
    loop = lambda k, y: [Vector((x + u * (1 - k / hw), y, z + v * (1 - k / hh))) for u, v in pts]  # noqa: E731
    a = geo.loft("cover", [loop(0, PF - 0.15), loop(0, -5.5), loop(0.3, -6.1), loop(0.9, -6.4)], m["frame"])
    geo.shade(a, math.radians(38))
    b = geo.box("stub", (SW - 1, 6, SH - 1), (x, PF + 2.9, z - SH / 2 + 0.5), m["frame"], 0)
    # the slit behind the notches: a full dark line below, two thin dashes above
    clip = [geo.box("clip", (w, 0.5, h), (x + u, PF - 0.3, z + v), m["void"], 0) for u, w, v, h in ((1, 22, -11.85, 0.5), (-4.6, 8, 11.0, 0.28), (6.2, 5, 11.0, 0.28))]
    return [a, b, *clip]


BOXES = ((16.6, 4.1, 42.8, 31.0), (46.2, 4.6, 135.6, 31.1), (139.1, 5.0, 235.2, 31.4), (238.6, 5.0, 368.2, 31.4), (139.0, 37.8, 235.0, 64.0), (238.5, 37.9, 368.3, 64.2))
REAR_TEXT = (("rft", 21.8, 17.6), ("made", 17.5, 33.9), ("veb", 54.1, 12.4), ("muehl", 78.7, 18.7), ("220", 45.5, 42.2), ("50", 68.2, 42.2), ("35", 87.4, 42.2), ("class2", 104.9, 42.3),
             ("star", 117.2, 42.4), ("mpf", 45.5, 50.4), ("vor1", 45.2, 57.4), ("vor2", 45.2, 62.8), ("tvrgb", 181.7, 10.4), ("exp", 262.8, 10.0), ("out", 338.2, 9.9))  # fmt: skip
OPEN = {"tv": (169.0, 14.3, 210.7, 24.5), "exp": (262.4, 14.2, 345.3, 24.6)}


PINS, PINS_L, PINS_R = (4.0, 13), (7.6, 13), (46.3, 13)  # mm from the end of the board to the first pin, and how many


def pin(m, x, y, z, w=0.4, h=2.3):
    """Three sides of a solder pin; its rear and its foot cannot be seen."""
    q = [Vector((x + u, y + v, z)) for u, v in ((-w, -0.8), (-w, 0), (w, 0), (w, -0.8))]
    bm = bmesh.new()
    a, b = [bm.verts.new(p) for p in q], [bm.verts.new((p.x * 0.65 + x * 0.35, p.y, z + h)) for p in q]
    for i in range(3):
        bm.faces.new((a[i], b[i], b[i + 1], a[i + 1]))
    me = bpy.data.meshes.new("pin")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("pin", me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(m["black"])
    return ob


def rear(m, arts):
    left = (-1, 0, 0)
    slots = [geo.rrect(b - a, d - c, 0.3, 1, rx((a + b) / 2), rz((c + d) / 2)) for a, c, b, d in OPEN.values()]
    p = [panel(m, True, [slots, [stadium(8.6, 8.6, *AERIAL), stadium(12.0, 12.0, *MAINS)]])]
    y = PR + 0.05
    for a, b, c, d in BOXES:
        q = [(rx(a), rz(b)), (rx(c), rz(b)), (rx(c), rz(d)), (rx(a), rz(d))]
        p += [bar(m, q[i], q[(i + 1) % 4], 0.45, y, 1) for i in range(4)]
    for s, u, v in REAR_TEXT:
        w = arts["h"][s] * arts[s][1]
        dv = {"veb": 0.35, "vor1": -0.4, "vor2": -0.4, "muehl": -0.3}.get(s, 0)  # descenders and dots
        p.append(wide(m, arts, s, w, (rx(u) - w / 2, y, rz(v + dv)), left))
    # bare edges of the boards over the white contact strips
    for (a, b, sockets) in ((264.4, 341.6, ((267.6, 299.6), (308.4, 340.2))), (173.4, 208.4, ((173.4, 203.0),))):
        w, x, z = b - a, rx((a + b) / 2), rz(18.9)
        p.append(geo.box("edge", (w, 24, 1.5), (x, PR - 13.4, z), m["board"], 0))
        # green upper face behind the bare edge, with the solder pins of the connectors standing on it
        top = z + 1.55
        p.append(geo.face("green", [Vector((x + s * w / 2, q, top)) for s, q in ((-1, PR - 2.6), (1, PR - 2.6), (1, PR - 25), (-1, PR - 25))], (0, 0, 1), m["mask"]))
        for first, n in ((PINS,) if len(sockets) == 1 else (PINS_L, PINS_R)):
            p += [pin(m, rx(a + first + 2.17 * i), PR - 8.5, top) for i in range(n)]
        for c, d in sockets:
            p.append(geo.box("strip", (d - c, 9, 6.6), (rx((c + d) / 2), PR - 12.5, z - 6.8), m["white"], 0))
            p.append(geo.decal("p_ribs", d - c, 5.9, (rx((c + d) / 2), PR - 7.95, z - 3.4), left, (0, 0, 1), m["plate"], arts["ribs"][0]))
    p.append(geo.box("keying", (6.6, 5, 6.4), (rx(304), PR - 9.6, rz(25.7)), m["black"], 0))
    for x, z, r, t in ((*AERIAL, 4.8, 2.2), (*MAINS, 6.7, 2.6)):  # grommets
        n = 18
        c = lambda q, yy, x=x, z=z, n=n: geo.xz([(x + q * math.cos(2 * math.pi * i / n), z + q * math.sin(2 * math.pi * i / n)) for i in range(n)], yy)  # noqa: E731
        p.append(geo.loft("grommet", [c(r, PR), c(r, PR + t - 0.6), c(r - 0.7, PR + t), c(r * 0.45, PR + t), c(r * 0.45, PR - 2)], m["black"], False, False))
    p.append(geo.box("fill_dark", (370, 0.4, 62), (0, D - 21, 4.5), m["void"], 0))
    return p


def inner(m, arts):
    """What shows dimly through the vents, above and below: the solder side of the boards, and on the right the mains
    transformer in the dark. Gone in the open version."""
    p = [geo.decal("fill_board", 380, 104, (0, 187, z), (1, 0, 0), (0, s, 0), m["plate"], arts[n][0]) for n, z, s in (("boards", 61, 1), ("boards_low", 13, -1))]
    return [*p, geo.box("fill_floor", (370, 205, 0.4), (0, 128, 40), m["void"], 0)]


def build(m, arts):
    """(chassis, lid, cover C, cover 8)"""
    base = [*frame(m), *frame(m, True), *sheet(m, arts, True), *rails(m), *front(m, arts), *rear(m, arts), *inner(m, arts)]
    return base, sheet(m, arts, False), cover(m, *SLOTS["c"]), cover(m, *SLOTS["8"])


def far(m):
    k = m["frame"]
    out = [geo.loft("f", [ring(0.6, 0, seg=2), ring(0, 1, seg=2), ring(0, D - 1, seg=2), ring(0.6, D, seg=2)], k)]
    out += [geo.box("f", (129.5, 6.5, 25), (x, -3.2, z - 12.5), k, 0) for x, z in SLOTS.values()]
    out += [geo.box("f", (20.4, 8.4, 7.2), (x, -4, z - 3.6), k, 0) for x, z in BUTTONS.values()]
    return out + [geo.box("f", (24.4, 4.4, 7.4), (s * FOOTX, y, -7), k, 0) for s in (-1, 1) for y in (12.8, D - 12.8)]
