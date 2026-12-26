"""Case of the CPC 6128: cover, tray, disc drive. Local frame: x = 0 the middle, y = -85 the front and 85 the rear,
z = 0 the underside (the feet reach 3.5 lower). Sources: cpc.sources.md."""

import math

import geo
from commodore import plate
from machines.cpc_ports import stud
from parts import mark

try:
    import bmesh
    import bpy
except ImportError:
    bmesh = bpy = None

W, D, H = 510.0, 170.0, 44.5
SPLIT = 6.5  # cover above, tray below
STEP = 147.0  # keyboard part to the left, level drive housing to the right
BAND = 58.2  # front of the band along the rear
SLOPE = 12.2 / 143
TILT = math.degrees(math.atan(SLOPE))
T = 2.5
FALL = 1.5
FACE = 83.5  # the port panel is sunk by 1.5
PANEL = 1.7  # the side panel is sunk by this
LEDGE = 10.0  # the tray's black strip reaches this high under the side panel
SEAM = 18.8  # below this line the port panel belongs to the tray
PITCH = 5.08
TONGUES = ((-72.6, -13.3), (55.0, 124.0), (-241.8, -228.0))
OPENINGS = ((-228.0, -72.6), (-13.3, 55.0))
SCREWS = ((15, 21), (246, 6), (384.6, 21), (98, 142), (213, 146), (391, 143), (11, 156))
WELL = {213: 3.4, 246: 3.7}  # radius of the narrower screw wells
FEET = ((22.4, 32), (22, 144), (255.7, 19.7), (256, 148), (487, 19), (487, 148))
BUMPS = ((35.4, 21), (138.4, 14), (268.6, 21.6), (301, 14), (45.7, 142), (93.2, 155.7), (304, 141))


def deck(y):
    return 28.3 + SLOPE * (y + D / 2)


def under(u, v):
    """Point of the underside photo (from the left, from the front) in the case's frame."""
    return u - W / 2, v - D / 2


def plan(i, r, z):
    return geo.xy(geo.rrect(W - 2 * i, D - 2 * i, r, 4), z)


def _above(i):
    """Cutter for what is missing above the sloping deck, `i` inside the outer surface."""
    y1, x1, y0, x0 = BAND + i, STEP + i, -D, -W
    r = 4.0 + i
    pts = [(x0, y0), (x1, y0)]
    pts += [(x1 - r + r * math.cos(a), y1 - r + r * math.sin(a)) for a in (math.pi / 2 * k / 5 for k in range(6))]
    pts += [(x0, y1)]
    return geo.loft("t", [geo.xy(pts, lambda x, y: deck(y) - i), geo.xy(pts, 80)], None)


def _wedge(i):
    """The band falls 1.5 mm from the rear to its front edge."""
    s = FALL / (D / 2 - BAND)
    return geo.prism("t", [(BAND - 6, H - FALL - 6 * s - i), (D / 2, H - i), (D / 2, 80), (BAND - 6, 80)], "x", -W, STEP - 0.4 + i, None)


def soften(ob, r, seg):
    """Round the convex edges: r on the outline, less where a low step leaves no room, nothing on the shallow step between
    the band and the drive housing, which runs out to nothing."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.01)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(0.2), verts=bm.verts, edges=bm.edges)
    w = bm.edges.layers.float.new("bevel_weight_edge")

    def weight(e):
        if len(e.link_faces) != 2 or not e.is_convex or e.calc_face_angle() < math.radians(40):
            return 0
        v = [q.co for q in e.verts]
        if all(q.y > BAND - 0.5 and abs(q.x - STEP) < 1.0 and q.z > H - FALL - 0.3 for q in v):
            return 0
        if all(q.z < SPLIT + 1 for q in v):
            return 0
        outer = any(all(t(q) for q in v) for t in (lambda q: q.x < 0.1 - W / 2, lambda q: q.x > W / 2 - 0.1, lambda q: q.y > D / 2 - 0.1, lambda q: q.y < 1.6 - D / 2))
        return 1 if outer and not all(abs(q.x - STEP) < 0.1 for q in v) else 0.35

    for e in bm.edges:
        e[w] = weight(e)
    bm.to_mesh(ob.data)
    bm.free()
    mod = ob.modifiers.new("round", "BEVEL")
    mod.width, mod.segments, mod.limit_method, mod.use_clamp_overlap = r, seg, "WEIGHT", False
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier="round")
    geo.shade(ob)


def open_edges(ob):
    """Number of open edges; a boolean can drop a sliver without a word."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    n = sum(not e.is_manifold for e in bm.edges)
    bm.free()
    return n


def comb():
    """(x, kind) of the slots along the upper rear edge."""
    out = []
    for i in range(89):
        out.append((-223.5 + PITCH * i, "tall" if 70 <= i <= 76 else "blind" if i in (31, 38, 41, 58, 68, 69, 77, 78, 79, 80, 81) else "open"))
    return out


def port_holes():
    """Cutters of the round and square holes in the port panel; they cross the seam, so both sides use them."""
    y = D / 2 - 6

    def hood(x, z, r, low, n=14):
        """Round above, straight sides down to a flat floor at `low`."""
        return geo.prism("t", [(x - r, low), (x + r, low), *((x + r * math.cos(math.pi * i / n), z + r * math.sin(math.pi * i / n)) for i in range(n + 1))], "y", y, y + 12, None)

    return [
        hood(-62.8, 16.0, 6.4, 9.0),
        geo.prism("t", geo.rrect(11.4, 11.6, 0.3, 1, -45, 16.8), "y", y, y + 12, None),
        hood(-24.8, 18.2, 8.9, 9.6),
        geo.prism("t", geo.rrect(13.0, 7.7, 0.3, 1, 75.3, 17.8), "y", y, y + 12, None),
        geo.prism("t", geo.rrect(21.6, 5.8, 0.3, 1, 111.2, 20.0), "y", y, y + 12, None),
    ]


def arch(d, z, r, a, b):
    """Hooded cutout of the left side, open downwards: a round top at height z on straight sides."""
    y = d - D / 2
    pts = [(y - r, 2.6), (y + r, 2.6)] + [(y + r * math.cos(t), z + r * math.sin(t)) for t in (math.pi * k / 12 for k in range(13))]
    return geo.prism("t", pts, "x", a, b, None)


def cover(m):
    k = m["case"]
    box = [(-W / 2, -D / 2), (W / 2, -D / 2), (W / 2, D / 2), (-W / 2, D / 2)]
    ob = geo.loft("cover", [geo.xy(box, SPLIT + 0.35), geo.xy(box, H)], k)
    geo.cut(ob, [_above(0)])
    geo.cut(ob, [_wedge(0)])
    geo.cut(ob, [geo.box("t", (W, 10, 90), (STEP - W / 2, -D / 2 - 5 + 1.5, -10), None, 0)])
    soften(ob, 2.6, 3)
    room = geo.loft("room", [plan(T, 1.5, -5), plan(T, 1.5, H - T)], None)
    geo.cut(room, [_above(T)])
    geo.cut(room, [geo.box("t", (W, 10, 90), (STEP + T - W / 2, -D / 2 - 5 + 1.5 + T, -10), None, 0)])
    geo.cut(ob, [room])
    # sunk port panel at the rear, sunk side panel at the left
    geo.cut(ob, [geo.prism("t", [(-242, -9), (121.5, -9), (126, 33), (-242, 33)], "y", FACE, 99, None)])
    y0, y1 = 57.5 - 85, 143 - 85
    geo.cut(ob, [geo.prism("t", [(y0, -5), (y1, -5), (y1, deck(y1) - 3.4), (y0, deck(y0) - 3.4)], "x", -270, -W / 2 + PANEL, None)])
    geo.cut(ob, [geo.box("t", (12, y1 - y0, LEDGE + 5), (-W / 2, (y0 + y1) / 2, -5), None, 0)])
    # well of the keyboard
    geo.cut(ob, [geo.prism("t", geo.rrect(344.6, 96.6, 1.0, 2, -56, -13.6), "z", 20, 70, None)])
    # ports: connectors, the tray's own part of the panel, single holes
    geo.cut(ob, [geo.box("t", (b - a, 12, SEAM + 5), ((a + b) / 2, 84, -5), None, 0) for a, b in OPENINGS])
    geo.cut(ob, [geo.box("t", (b - a + 0.2, 12, SEAM + 5), ((a + b) / 2, 84, -5), None, 0) for a, b in TONGUES])
    geo.cut(ob, port_holes())
    geo.cut(ob, [arch(118, 17.5, 8.2, -262, -246), arch(68, 13.0, 5.6, -262, -246),
                 geo.prism("t", [(-4.8, 2), (15.8, 2), (15.8, 19.4), (13.6, 21.4), (-2.6, 21.4), (-4.8, 19.4)], "x", -262, -246, None)])  # fmt: skip
    # the drive's opening, the two screw notches of the right side
    geo.cut(ob, [geo.box("t", (98, 12, 45), (201, -D / 2, -5), None, 0)])
    geo.cut(ob, [geo.box("t", (8, 8, 19.5), (W / 2, d - 85, 0), None, 0) for d in (30, 92)])
    # vents, in one cut and last: a further boolean on the comb drops slivers
    s = comb()
    floor = [(80, 43), (82, 43), (83.5, 41.5), (83.5, 36), (91, 36), (91, 56), (80, 56)]  # blind ones: notched alike, with a floor
    size = {"open": (20, 36), "tall": (40, 15)}
    geo.cut(ob, [geo.prism("t", floor, "x", x - 1.3, x + 1.3, None) if q == "blind" else geo.box("t", (2.6, 11, size[q][0]), (x, D / 2 + 0.5, size[q][1]), None, 0) for x, q in s])
    n = ob.modifiers.new("flat", "WEIGHTED_NORMAL")  # the big faces stay flat, the roundings carry the turn
    n.keep_sharp, n.weight = True, 100
    geo.apply_mods(ob)
    if holes := open_edges(ob):
        raise ValueError(f"cover: {holes} open edges")
    return ob


def tray(m):
    k = m["tray"]
    ob = geo.loft("tray", [plan(3.4, 3, 0), plan(1.6, 3, 0.6), plan(0.4, 3, 1.9), plan(0, 3, 3.6), plan(0, 3, SPLIT)], k)
    geo.cut(ob, [geo.box("t", (W, 10, 30), (STEP - W / 2, -D / 2 - 5 + 1.5, -10), None, 0)])
    geo.cut(ob, [geo.loft("t", [plan(T, 2, T), plan(T, 2, 20)], None)])
    geo.cut(ob, [geo.box("t", (368, 20, 30), (-58, FACE + 10, 3.0), None, 0)])
    geo.cut(ob, [geo.box("t", (366.0, 12, 20), (-59.0, 84, 3.0), None, 0)])  # the connectors and the tray's own stretches of panel: x -242 to 124
    # vents below: along the front edge and four groups along the rear
    cuts = []
    for a, b, v0, v1 in ((28.3, 237.6, -1, 9), (255.3, 482, -1, 9), (186.3, 238, 160, 169), (326.3, 338.6, 160, 169), (386.3, 393, 160, 169), (421.3, 484, 160, 169)):
        for i in range(int((b - a) / PITCH) + 1):
            x, _ = under(a + i * PITCH, 0)
            cuts.append(geo.box("t", (2.6, v1 - v0, 8), (x, (v0 + v1) / 2 - 85, -4), None, 0))
    geo.cut(ob, cuts)
    geo.cut(ob, [geo.cylinder("t", WELL.get(u, 5.2), -2, 9, "z", None, under(u, v), 20) for u, v in SCREWS])
    geo.cut(ob, [geo.box("t", (10, 12.2, 9), (*under(368, 99.6), -3), None, 0), geo.box("t", (25.3, 27, 9), (*under(368.3, 149), -3), None, 0)])
    strip = geo.box("strip", (T, 85.2, LEDGE - 2.8), (-W / 2 + PANEL + T / 2, 15.25, 2.6), k, 0.3, 1)
    geo.cut(strip, [geo.cylinder("t", 5.6, -262, -246, "x", None, (68 - 85, 13.0), 24)])
    out = [ob, strip]
    # posts of the screws: a deep well with the head at its end
    for u, v in SCREWS:
        x, y = under(u, v)
        r, z = WELL.get(u, 5.2), 5 if u == 213 else 11
        ring = [geo.xy(geo.rrect(2 * q, 2 * q, q * 0.999, 4, x, y), h) for q, h in ((r, 0.4), (r, z), (0.1, z))]
        out.append(geo.loft("well", ring, k, False, False))
        out.append(stud("screw", [(2.3, z - 1.6), (3.0, z - 1.0), (3.0, z)], m["chrome"], x, y, 14))
        out += [geo.box("cross", (*q, 0.1), (x, y, z - 1.68), m["void"], 0) for q in ((3.6, 0.8), (0.8, 3.6))]
    for u, v in FEET:
        out.append(stud("foot", [(5.8, -3.5), (6.4, -3.2), (6.5, -2.6), (6.5, 0.5)], m["rubber"], *under(u, v), 16))
    for u, v in BUMPS:
        out.append(stud("bump", [(3.5, -1.2), (4.0, -0.8), (4.0, 0.5)], k, *under(u, v), 10))
    for u, v in ((406.8, 24.6), (407.6, 129)):
        x, y = under(u, v)
        out.append(geo.loft("boss", [geo.xy(geo.rrect(2 * q, 2 * q, q * 0.999, 3, x, y), z) for q, z in ((4.4, 0.2), (4.4, -0.8), (2.2, -0.8), (2.2, 0))], k, False, True))
    # hatch under the volume wheel with its latch
    x, y = under(368.3, 149)
    out.append(geo.box("hatch", (24.7, 20.6, 1.8), (x, y + 2.6, 0.1), k, 0.3, 1))
    out.append(geo.box("latch", (13.5, 4.6, 1.6), (x, y - 9.6, 0.4), k, 0.3, 1))
    return out


def rear_panel(m):
    """The tray's part of the port panel: three stretches of wall up to the seam."""
    a, b, c = (geo.box("tongue", (q - p - 0.3, T, SEAM - 3.2), ((p + q) / 2, FACE - T / 2, 3.0), m["tray"], 0) for p, q in TONGUES)
    h = port_holes()
    geo.cut(a, h[:3])
    geo.cut(b, h[3:])
    return [a, b, c]


def labels(m, arts):
    """Plates on the cover; raised letters by the ports."""
    s = FALL / (D / 2 - BAND)  # slope of the band
    flat = (0, 1, s)

    def top(x0, x1, r0, r1, name):
        y = D / 2 - (r0 + r1) / 2
        z = H - FALL + (y - BAND) * s
        a = geo.box("rim", (x1 - x0 + 0.5, r1 - r0 + 0.5, 0.5), (0, 0, -0.35), m["groove"], 0)
        geo.move(a, ((x0 + x1) / 2, y, z), (math.degrees(math.atan(s)), 0, 0))
        return [a, plate(m, arts, name, x1 - x0, r1 - r0, ((x0 + x1) / 2, y, z + 0.2), (1, 0, 0), flat)]

    o = top(-228.8, -107.8, 9.5, 22.7, "name") + top(82.6, 117.6, 8.9, 21.9, "colour")
    y = D / 2 - 8.9 - 8.4
    z = H - FALL + (y - BAND) * s
    lamp = geo.box("lamp", (6.7, 3.4, 0.5), (0, 0, 0), m["lamp"], 0.15, 1)
    o.append(geo.move(lamp, (82.6 + 29.55, y, z), (math.degrees(math.atan(s)), 0, 0)))
    o.append(geo.box("rim", (95.6, 139.6, 0.5), (202.5, -10.5, H - 0.35), m["groove"], 0))
    o.append(plate(m, arts, "drive", 95, 139, (202.5, -10.5, H + 0.2), (1, 0, 0), (0, 1, 0)))
    return o


def rear_labels(m, arts):
    y, left = FACE + 0.06, (-1, 0, 0)

    def t(name, x, z, h=3.7):
        return mark(m, arts, name, h, (x, y, z), left)

    hi = [t("PRINTER", -199, 30), t("EXPANSION", -115, 30), t("MONITOR", -13.4, 30.4), t("DISC DRIVE 2", 22, 30), t("12V DC", -62.8, 27), t("5V DC", -45, 27),
          t("POWER", 74.2, 26.2), t("VOLUME", 110.4, 26.8), t("ON", 63.6, 21.2, 3.4), t("OFF", 88.2, 21.2, 3.4), t("+", 97.5, 21.2, 3.4), t("-", 122.2, 21.2, 3.4)]  # fmt: skip
    x, up = -W / 2 + PANEL - 0.06, (0, 0, 1)
    s = (0, -math.cos(math.atan(SLOPE)), -math.sin(math.atan(SLOPE)))
    for name, d, z in (("TAPE", 133.5, 24.8), ("JOYSTICK", 90.5, 24.0), ("STEREO", 67.5, 22.4)):
        hi.append(mark(m, arts, name, 3.7, (x, d - 85, z), s, up))
    return hi


def fills(m):
    """Dark stand-ins behind the openings."""
    v = m["deep"]
    side = [(-79, 2.6), (69, 2.6), (69, 38), (56, 36), (-79, deck(-79) - 9)]
    return [geo.prism("fill_room", side, "x", -249, 146, v), *fill_drive(m),
            geo.box("fill_gap", (14, 12, 36), (149, 69.5, 4.4), v, 0),
            geo.box("fill_comb", (455, 1, 6), (0, 74, 37), v, 0),
            geo.box("fill_floor", (370, 11.6, 0.5), (-58, 75.0, 2.55), v, 0),  # also behind the stretches of wall, for a look in at an angle
            *(geo.box("fill_floor", (b - a + 0.4, 15.0, 0.5), ((a + b) / 2, 76.7, 2.6), v, 0) for a, b in OPENINGS)]  # fmt: skip


DRIVE = (201, -D / 2 + 2.0, SPLIT + 0.1)
PIN = (2.5, 26.0)  # y, z of the flap's hinge in the frame of `drive`


def fill_drive(m):
    """Stand-in for the drive, with the room for the disc behind the slot: 84 x 7.7 mm, 38 mm deep, the steel floor with the hub."""
    x, y, z = DRIVE
    ob = geo.box("fill_drive", (100.8, 150, 36.5), (200.8, 0, 4.4), m["deep"], 0)
    geo.cut(ob, [geo.box("t", (84.0, 40.0, 7.7), (x + 0.2, y + 26.0, z + 19.3), None, 0)], m["void"])
    out = [ob, geo.box("fill_plate", (76.0, 33.0, 0.6), (x + 0.2, y + 29.0, z + 19.32), m["chrome"], 0)]
    out += [geo.box("fill_rail", (3.6, 34.0, 6.4), (x + 0.2 + s * 40.0, y + 28.6, z + 19.4), m["socket"], 0.3, 1) for s in (-1, 1)]
    out.append(geo.cylinder("fill_hub", 9.0, z + 19.9, z + 21.4, "z", m["socket"], (x + 0.2, y + 38.0), 24, 0.4))
    return out


def controls(base, top, at):
    """Lamps, eject button and flap; `at` is where the computer stands."""

    def pick(obs, *names):
        return [o for o in obs if o.name.split(".")[0] in names]

    def on(x, y, z):
        return (at[0] + x, at[1] + y, at[2] + z)

    x, y, z = DRIVE
    return {
        "lamp_power": {"of": "system", "parts": pick(top, "lamp"), "at": on(112.2, 67.7, 43), "on": "#ff2438"},
        "lamp_fd0": {"of": "system", "parts": pick(base, "led"), "at": on(x - 36.1, y, z + 3.4), "on": "#ff2438"},
        "button_eject": {"of": "system", "parts": pick(base, "eject", "rib"), "at": on(x + 32.5, y - 2.4, z + 6.9), "name": "Eject button", "press": (0, 3.4, 0)},
        "flap_fd0": {"of": "system", "parts": pick(base, "flap"), "at": on(x + 0.3, y + PIN[0], z + PIN[1]), "name": "Flap of the disc slot",
                     "open": {"axis": (1, 0, 0), "deg": 84, "time": 0.25}},
    }  # fmt: skip


def drive(m):
    """3-inch drive round its own origin: x = 0 the middle, y = 0 the face, z = 0 the lower edge; 98 x 33.5 mm seen from the front."""
    k, w, h = m["face"], 97.6, 33.3

    def at(u0, u1, v0, v1):
        """Rectangle given from the upper left corner: centre and size."""
        return (u0 + u1) / 2 - w / 2, h - (v0 + v1) / 2, u1 - u0, v1 - v0

    def hole(u0, u1, v0, v1, a, b, r=0.6):
        x, z, p, q = at(u0, u1, v0, v1)
        return geo.prism("t", geo.rrect(p, q, r, 2, x, z), "y", a, b, None)

    f = geo.prism("driveface", geo.rrect(w, h, 0.4, 1, 0, h / 2), "y", 0, 9, k)
    geo.cut(f, [hole(7, 91, 6.3, 14, -1, 12, 0.3)], m["void"])
    geo.cut(f, [hole(31.9, 64.4, 2.9, 6.6, -1, 6, 0.3)], m["void"])
    x0, z0, p, q = at(32.4, 64.7, 13.6, 21)
    side = [(-1, z0 - q / 2), (1.1, z0 - q / 2), (1.1, z0 + q / 2), (-1, z0 + q / 2)]
    geo.cut(f, [geo.prism("t", side, "x", x0 - p / 2, x0 + p / 2, None)], k)
    geo.cut(f, [hole(71.4, 91.3, 22.4, 30.4, -1, 7, 0.8), hole(9.2, 16.2, 27.9, 31.9, -1, 1.6, 0.5)], m["void"])
    pad = [(x0 + a * p / 2, 1.05, z0 + b * q / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    o = [f, geo.face("fingerpad", pad, (0, -1, 0), m["pad"])]
    x, z, p, q = at(9.8, 88.4, 6.7, 13.7)
    o.append(geo.box("flap", (p, 1.2, q), (x, 1.9, z - q / 2), k, 0.3, 1))
    x, z, p, q = at(9.4, 16, 28.1, 31.7)
    o.append(geo.box("led", (p, 1.6, q), (x, 0.7, z - q / 2), m["red"], 0.4, 1))
    x, z, p, q = at(71.9, 90.8, 22.9, 29.9)
    o.append(geo.box("eject", (p, 5.4, q), (x, 0.3, z - q / 2), k, 0.7, 2))
    o += [geo.box("rib", (p - 2.4, 0.7, 0.55), (x, -2.55, z - q / 2 + 1.2 + i * 1.15), k, 0) for i in range(5)]
    return o
