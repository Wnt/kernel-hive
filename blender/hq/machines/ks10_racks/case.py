"""The KS10 cabinet: end panels, cap, header with its controls, both doors, rack frame, feet.

Cabinet frame in millimetres: x to the viewer's right, y from the front door's face (0) to the rear
(762), z up from the floor. Sizes and sources: sources.md. "Rear view" x runs the other way.
"""

import math

import geo
import pipeline as pl
from machines.ks10_racks import sheet as sh
from parts import mark

try:
    import bmesh
    import bpy
except ImportError:
    bmesh = bpy = None

W, D, H = 700.0, 762.0, 1524.0  # W scaled off four photos, D and H from DEC's table (its 27 in, 686, is too little)
SIDE = 20.0  # thickness of an end panel
IN = W / 2 - SIDE  # half the clear width between the end panels
DOOR = (-323.0, 324.0, 82.0, 1324.0)
BACK = (-320.5, 319.5, 79.0, 1498.0)
PITCH = 12.7  # slots stand half an inch apart in both doors
PIN = (-306.0, 14.0)  # the front door turns on its sprung pins
KNUCKLE = (325.2, -6.0)  # hinge line of the rear door from its middle and face
HEAD, CTRL = 47.0, 26.0  # how far the header lies behind the door: left part, control part
FRONT_ROWS = [(z, z + 55.3, [PITCH * (i - 23) for i in range(47)]) for z in (642.0, 702.0)]
BAND_TOPS = (1473.0, 1319.5, 1075.0, 921.0, 767.0, 613.0, 370.5, 217.0)
BACK_ROWS = [(t - 55.8 - d, t - d, [PITCH * (i - 22.5) for i in range(46)]) for t in BAND_TOPS for d in (0.0, 61.0)]
RACK_FRONT, RACK_BACK = 64.0, 700.0  # planes of the rack posts


def materials(a, arts):
    g = {"grain": a}
    m = {
        "cream": pl.material("ks_cream", "#d0ccbf", 0.5, normal=0.6, **g),
        "door": pl.material("ks_door", "#d9dad2", 0.5, normal=0.6, **g),
        "orange": pl.material("ks_orange", "#a34a1e", 0.42, normal=0.6, **g),
        "grey": pl.material("ks_grey", "#66656a", 0.8, normal=0.9, **g),
        "gold": pl.material("ks_gold", "#ffffff", 0.36, 0.85, tex=f"{a}/ks10_chromate.png"),
        "steel": pl.material("ks_steel", "#c3c6c7", 0.36, 0.85),
        "decal": pl.material("ks_decal", "#ffffff", 0.45, tex=f"{a}/ks10_decals.png", blend=True),
        "table": pl.material("ks_table", "#a9a8a3", 0.6, normal=0.4, **g),
        "dark": pl.material("ks_dark", "#1b1b1d", 0.95),
        "plain": pl.material("ks_plain", "#ffffff", 0.42, tex=f"{a}/ks10_plain.png"),
    }
    m["plain"]["flat"] = pl.srgb("#1c1c1e")[:3]
    from machines.ks10_racks import art as ks10_art

    for n, c in ks10_art.FLAT.items():  # stand-ins; swatch() turns them all into `plain`
        m[n[3:]] = pl.material(n, c, 0.45)
    return m


def end_panel(m, s):
    """s = -1 left, 1 right. A pan: open towards the frame."""
    out, cy, cz = s * W / 2, D / 2, (H + 60) / 2
    hz = H - 60

    def ring(inset, x):
        return geo.yz(geo.rrect(D - 2 * inset, hz - 2 * inset, max(35 - inset, 4), 6, cy, cz), x)

    r = 7.0
    prof = [(r * (1 - math.sin(t)), r * (1 - math.cos(t))) for t in (math.pi / 6 * i for i in range(4))]
    rings = [ring(i, out - s * a) for i, a in prof]
    rings += [ring(0, s * (IN + 2.5)), ring(0.8, s * (IN + 0.6)), ring(2.5, s * IN), ring(18, s * IN), ring(18, s * (IN + 1.5)),
              ring(2, s * (IN + 1.5)), ring(4, out - s * 1.6)]  # fmt: skip
    return geo.loft("endpanel", rings, m["cream"])


def cap(m):
    """Orange top: one skin, turned down 54 mm in front and 22 at the rear, its ends rounded over (8 mm) and
    closed. The black strip behind its rear edge stops the light between cap and rear door."""

    def bend(cy, cz, r, a0, a1, n=5):
        t = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
        return [(cy + r * math.cos(q), cz + r * math.sin(q)) for q in t]

    f, b, t, r, end = 14.0, 752.0, H - 1.5, 8.0, IN - 1.2
    path = [(f + 12, 1470), *bend(f + 5, 1475, 5, 270, 180, 3), *bend(f + 14, t - 14, 14, 180, 90), *bend(b - 9, t - 9, 9, 90, 0, 3), (b, 1502), (b - 6, 1502)]

    def inner(d):
        """The path drawn in by d: front, top and rear edge only, the open underside stays put."""
        return [(min(max(y, f + d), b - d), min(z, t - d) if z > 1480 else z + d * (z < 1474)) for y, z in path]

    rows = [(-1, r * (1 - math.cos(q)), r * (1 - math.sin(q))) for q in (math.pi / 6 * i for i in range(4))]
    rows += [(1, d, e) for _, d, e in reversed(rows)]
    bm = bmesh.new()
    vs = [[bm.verts.new((s * (end - d), y, z)) for y, z in inner(e)] for s, e, d in ((s, e, d) for s, d, e in rows)]
    for p, q in zip(vs, vs[1:], strict=False):
        for i in range(len(path) - 1):
            bm.faces.new((p[i], p[i + 1], q[i + 1], q[i]))
    bm.faces.new(vs[0][::-1])
    bm.faces.new(vs[-1])
    bm.normal_update()
    if max(bm.faces, key=lambda p: p.calc_center_median().z).normal.z < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    me = bpy.data.meshes.new("cap")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("cap", me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(m["orange"])
    geo.shade(ob)
    return [ob, sh.box("fill_capback", -329, 329, 736, 738, 1470, 1515, m["char"])]


# --- header -------------------------------------------------------------------

K = 0.99  # the header was first scaled for a cabinet 711 wide
LEDS = [K * (181.9 + 42.55 * i) for i in range(4)]
SWITCHES = [K * (181.5 + 23.2 * i) for i in range(4)]
LED_Z, SW_Z, LOCK_X = 1432.0, 1383.5, K * 282.2


def header(m, arts):
    z0, z1 = 1334.8, 1467.0
    front = [(-328.6, CTRL + 8), (-328.6, CTRL), (-323.4, CTRL), (-321, CTRL + 1), (-318.6, CTRL + 4), (-311.6, HEAD - 5), (-308.6, HEAD - 1.6),
             (-303.5, HEAD), (K * 128, HEAD), (K * 133, HEAD - 1.3),
             (K * 137, HEAD - 4), (K * 148, CTRL + 5), (K * 152, CTRL + 1.6), (K * 157, CTRL), (326.5, CTRL), (328.2, CTRL + 0.6), (328.6, CTRL + 2.4),
             (328.6, CTRL + 18)]  # fmt: skip
    back = []
    for i, p in enumerate(front):  # the same line 2 mm behind
        a, b = front[max(i - 1, 0)], front[min(i + 1, len(front) - 1)]
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        back.append((p[0] - (b[1] - a[1]) / d * 2, p[1] + (b[0] - a[0]) / d * 2))
    panel = geo.prism("header", [*front, *reversed(back)], "z", z0, z1, m["orange"])
    y = CTRL
    holes = [sh.rod("c", 5.6, y - 5, y + 8, x, LED_Z, None, 20) for x in LEDS]
    holes += [sh.box("c", x - 9.1, x + 9.1, y - 5, y + 8, SW_Z - 14.4, SW_Z + 14.4, None) for x in SWITCHES]
    holes += [sh.rod("c", 11.3, y - 5, y + 8, LOCK_X, SW_Z, None, 24)]
    geo.cut(panel, holes)
    parts = [panel]
    for n, x in zip(("state", "fault", "power", "remote"), LEDS, strict=True):
        dome = [(1.4, 1.8), (3.6, 0.8), (4.7, -1.2)]
        parts.append(geo.loft("led_" + n, [geo.xz([(x + r * math.cos(q), LED_Z + r * math.sin(q)) for q in (math.tau * i / 12 for i in range(12))], y - d)
                                      for r, d in dome], m["lens"], cap1=False))  # fmt: skip
    parts.append(sh.box("ledback", LEDS[0] - 9, LEDS[-1] + 9, y + 4, y + 6, LED_Z - 9, LED_Z + 9, m["black"]))
    for i, x in enumerate(SWITCHES):
        # rocker with its lower half pressed: the top stands 10 mm proud
        side = [(y + 5, SW_Z - 13), (y - 1.6, SW_Z - 13), (y - 2.2, SW_Z - 1), (y - 10.5, SW_Z + 9.4), (y - 9.6, SW_Z + 10.4), (y + 1, SW_Z + 13.2),
                (y + 5, SW_Z + 13.2)]  # fmt: skip
        parts.append(geo.prism("rocker", side, "x", x - 7.9, x + 7.9, m["red" if i == 3 else "white"], 0.6, 2))
    parts.append(sh.box("swback", SWITCHES[0] - 11, SWITCHES[-1] + 11, y + 5, y + 7, SW_Z - 16, SW_Z + 16, m["black"]))
    ring = [(11.6, 1), (11.6, 3.0), (10.9, 4.0), (9.3, 4.0), (9.3, 2.0)]
    chrome = [(9.3, 2.0), (9.3, 4.6), (8.6, 5.4), (6.4, 4.6), (6.2, 3.6), (0.01, 3.6)]
    for n, prof, mat in (("lockring", ring, "black"), ("lock", chrome, "steel")):
        parts.append(geo.loft(n, [geo.xz([(LOCK_X + r * math.cos(q), SW_Z + r * math.sin(q)) for q in (math.tau * i / 28 for i in range(28))], y - d)
                                  for r, d in prof], m[mat], cap0=False))  # fmt: skip
    parts.append(sh.box("keyway", LOCK_X - 0.75, LOCK_X + 0.75, y - 3.8, y - 3, SW_Z - 3.9, SW_Z + 3.9, m["black"]))
    parts.append(sh.rod("lockback", 12.5, y + 3, y + 5, LOCK_X, SW_Z, m["black"], 20))

    def put(n, h, x, z, plane=y):
        parts.append(mark(m, arts, n, K * h, (x, plane - 0.15, z)))

    put("digital", 37.8, K * -218.9, 1433.0, HEAD)
    put("dec2020", 312 * 0.130, K * -87.9, 1386.0, HEAD)
    put("lights", 4, K * (181.9 - 6 + 72), LED_Z + 11.4)
    put("switches", 4, K * (181.5 - 8 + 43.5), SW_Z + 19.2)
    put("remote", 9.2, LOCK_X - 0.4, SW_Z + 21.7)
    for n, dz in (("disable", 15.7), ("protect", 0.2), ("enable", -15.6)):
        put(n, 4, LOCK_X + 18.7 + 11, SW_Z + dz)
    put("lead_d", 2.0, LOCK_X + 8.6 - 0.4, SW_Z + 15.0)
    put("lead_u", 2.0, LOCK_X + 8.6 - 0.4, SW_Z - 14.9)
    put("lead_p", 0.8, LOCK_X + 15.8, SW_Z + 0.2)
    put("one", 4, LOCK_X - 18.3, SW_Z + 12.8)
    put("zero", 4, LOCK_X - 18.1, SW_Z - 12.6)
    # charcoal ledge between header and door, with the pin at its left end
    parts.append(sh.box("ledge", -329, 329, 5, 60, 1326.0, 1331.0, m["char"], 1.0, 1))
    parts.append(sh.box("ledgeback", -329, 329, 60, 62, 1326, 1345, m["char"]))
    parts.append(sh.box("ledgeback", -329, 329, 60, 62, 1452, 1506, m["char"]))
    parts.append(sh.lathe("pin", [(3.2, 1331), (3.2, 1333.5), (1.6, 1335), (0.01, 1335.1)], -307, 14, m["steel"], 12))
    return parts


# --- doors --------------------------------------------------------------------


def latch(m, x, z):
    """Quarter-turn latch flush in a dimple, turned with a hexagon key."""
    prof = [(8.2, 0.25), (6.6, 0.5), (6.0, 1.7), (3.4, 1.7), (3.2, 0.9), (3.2, -3.0), (0.01, -3.0)]
    n = 24
    rings = [geo.xz([(x + r * math.cos(math.tau * i / n), z + r * math.sin(math.tau * i / n)) for i in range(n)], -d) for r, d in prof]
    ob = geo.loft("latch", rings, m["steel"], cap0=False)
    return [ob, sh.rod("latchhole", 3.2, -0.3, 0.5, x, z, m["black"], 6), sh.box("latcharm", x - 9, x + 24, 6, 9, z - 9, z + 9, m["steel"])]


def front_door(m):
    parts = [sh.pan("door", *DOOR, FRONT_ROWS, m["door"], tip=3), *latch(m, 218, 1047)]
    # inside: two stiffening hats, and the black baffle whose foam frame leaves a window behind the slots
    for z0, z1 in ((1003, 1103), (327, 431)):
        prof = [(1.0, z0 - 22), (2.2, z0 - 22), (2.2, z0 - 1), (15, z0), (15, z1), (2.2, z1 + 1), (2.2, z1 + 22), (1.0, z1 + 22)]
        parts.append(geo.prism("hat", prof, "x", -300, 300, m["door"]))
    for x0, x1, z0, z1 in ((-318, 317, 760, 785), (-318, 317, 600, 640), (-318, -172, 640, 760), (212, 317, 640, 760)):
        parts.append(sh.box("baffle", x0, x1, 8, 10, z0, z1, m["char"]))
    for x0, x1, z0, z1 in ((-190, 230, 760, 780), (-190, 230, 622, 640), (-190, -172, 640, 760), (212, 230, 640, 760)):
        parts.append(sh.box("foam", x0, x1, 10, 30, z0, z1, m["foam"]))
    for z in (1285, 118):  # sprung hinge pins at the left edge
        parts.append(geo.cylinder("hingepin", 4, z - 30, z + 22, "z", m["steel"], PIN, 10))
        parts.append(sh.box("hingeseat", -322, -292, 1.6, 24, z + 6, z + 10, m["door"]))
        parts.append(sh.box("hingeseat", -322, -292, 1.6, 24, z - 14, z - 10, m["door"]))
    return parts


def back_door(m, arts):
    """Made facing the viewer like the front one, then turned round to the rear."""
    parts = [sh.pan("backdoor", *BACK, BACK_ROWS, m["grey"]), *latch(m, -270, 1137)]
    for z0, z1 in ((1108, 1172), (412, 468)):
        prof = [(1.0, z0 - 14), (2.2, z0 - 14), (2.2, z0 - 1), (15, z0), (15, z1), (2.2, z1 + 1), (2.2, z1 + 14), (1.0, z1 + 14)]
        parts.append(geo.prism("hat", prof, "x", -300, 300, m["grey"]))
    for z in (1346, 227):  # lift-off hinges, half on the door
        for a, b in ((-33.5, -0.4), (0.4, 33.5)):
            parts.append(geo.cylinder("knuckle", 6.2, z + a, z + b, "z", m["grey"], KNUCKLE, 16, 0.8))
    # pocket with the user information card, over the last slots of the top pair
    parts.append(sh.box("card", 234.1, 308.9, -1.0, 0.1, 1359.6, 1489.4, m["white"]))
    parts.append(mark(m, arts, "pouch", 134, (271.5, -1.2, 1423.5)))
    parts.append(mark(m, arts, "rating", 19.6, (243.5, -0.2, 90.0)))
    parts.append(mark(m, arts, "approval", 14, (179.0, -0.2, 90.6)))
    for p in parts:
        geo.move(p, (0, D, 0), (0, 0, 180))
    return parts


# --- frame and feet -----------------------------------------------------------


def chromate(parts):
    """Lay the tile of yellow-chromated zinc (350 x 1400 mm) along every rail, each from another spot."""
    for i, ob in enumerate(p for p in parts if any(x and x.name.startswith("ks_gold") for x in p.data.materials)):
        me = ob.data
        size = [max(v.co[a] for v in me.vertices) - min(v.co[a] for v in me.vertices) for a in range(3)]
        far = size.index(max(size))
        a, b = (q for q in range(3) if q != far)
        lay = pl.layer(me, "art").data
        for li in me.loops:
            co = me.vertices[li.vertex_index].co
            lay[li.index].uv = ((co[a] + co[b]) / 350 + 0.37 * i, co[far] / 1400 + 0.23 * i)
    return parts


def frame(m, arts):
    """Zinc-dichromate rack: posts with EIA holes (the holes are printed), rails, floor pan, black base."""
    g, parts = m["gold"], []
    z0, z1 = 92.0, 1502.0

    def post(x0, x1, plane, web, hole, low=z0):
        """Flange x0..x1 in the rack plane from z = low up, web at the edge `web`; holes on the line x = hole."""
        s = 1 if plane < D / 2 else -1  # inwards
        ya, yb = sorted((plane, plane + s * 2))
        parts.append(sh.box("post", x0, x1, ya, yb, low, z1 - 37, g))
        wa, wb = (web, web + 2) if web == x0 else (web - 2, web)
        ya, yb = sorted((plane + s * 2, plane + s * 32))
        parts.append(sh.box("post", wa, wb, ya, yb, low, z1 - 37, g))
        for i in range(6):
            z = 130 + 222.25 * i
            off = 3.8 if s > 0 else -3.8
            if low < z and z + 222.25 < z1 - 30:
                parts.append(mark(m, arts, "rail", 222.25, (hole + off, plane - s * 0.15, z + 111.1), (s, 0, 0)))

    post(-324, -281, RACK_FRONT, -324, -289)
    post(166, 194, RACK_FRONT, 194, 177, 795)  # stands on the middle rail
    post(292, 327, RACK_FRONT, 327, 300)
    post(-321, -281, RACK_BACK, -321, -288)
    post(172, 221, RACK_BACK, 221, 179)
    post(290, 311, RACK_BACK, 290, 303)
    parts.append(sh.box("strike", 312, 328, RACK_BACK - 35, RACK_BACK - 3, 95, 1490, m["char"]))
    for plane, s in ((RACK_FRONT, 1), (RACK_BACK, -1)):
        for a, b, web in ((1465, z1, 1500), (z0, 127, z0)):
            ya, yb = sorted((plane, plane + s * 2))
            parts.append(sh.box("rail", -326, 327, ya, yb, a, b, g))
            ya, yb = sorted((plane, plane + s * 40))
            parts.append(sh.box("rail", -326, 327, ya, yb, web, web + 2, g))
        y = plane - s * 0.6
        for x in (-228, -118, -20, 115):  # hexagon bolts along the foot
            parts.append(sh.rod("bolt", 6.5, *sorted((y - s * 4, y + s * 0.6)), -x if s < 0 else x, 107, m["steel"], 6))
    parts.append(mark(m, arts, "rating", 19.6, (-222, RACK_BACK + 0.15, 1483.5), (-1, 0, 0)))
    parts.append(sh.box("midrail", -324, 327, RACK_FRONT - 2, RACK_FRONT, 765, 795, g))
    for x0, x1 in ((-326, -324), (326, 328)):
        for a, b in ((1466, 1500), (94, 126), (770, 800)):
            parts.append(sh.box("siderail", x0, x1, RACK_FRONT + 2, RACK_BACK - 2, a, b, g))
    parts.append(sh.box("floorpan", -322, 170, 72, RACK_BACK - 8, 91, 93, m["dark"]))
    c = m["char"]
    # long black foot rails under the end panels, fork channels between them, rubber plugs
    for s in (-1, 1):
        parts.append(sh.box("footrail", *sorted((s * 312, s * 344)), 40, 716, 44, 90, c, 1, 1))
        for y0, y1 in ((36, 74), (690, 728)):
            parts.append(sh.box("corner", *sorted((s * 243, s * 312)), y0, y1, 36, 38, c))
            parts.append(sh.box("corner", *sorted((s * 243, s * 245)), y0, y1, 36, 90, c))
    for x0, x1, bump in ((-158, -6, -62), (43, 193, 117)):
        parts.append(sh.box("channel", x0, x1, 38, 724, 64, 90, c, 2, 1))
        for y in (66, 696):
            parts.append(sh.lathe("plug", [(15, 48), (17.5, 50), (19, 60), (27, 64)], bump, y, m["rubber"], 14))
    for x0, x1 in ((-243, -158), (193, 243)):
        for y0, y1 in ((38, 44), (718, 724)):
            parts.append(sh.box("crossbar", x0, x1, y0, y1, 72, 90, c))
    return chromate(parts)


def foot(m, x, y, dark):
    """Levelling foot; the two dark ones in front are the stabilisers at the ends of the foot rails."""
    a = m["char"] if dark else m["steel"]
    pad = m["rubber"] if dark else m["foot"]
    parts = [sh.lathe("pad", [(17.6, 0), (18.6, 1), (18.8, 9)], x, y, pad, 14),
             sh.lathe("cup", [(19.4, 8), (20.4, 9.5), (20.4, 14), (18.5, 17.5), (12, 20), (10, 23), (6, 24)], x, y, a, 14),
             sh.lathe("nut", [(8.2, 28.5), (8.2, 37.6)], x, y, a, 6)]  # fmt: skip
    if dark:
        parts.append(geo.prism("barrel", geo.rrect(29, 34, (3, 14, 14, 3), 5, x, y + 4), "z", 31, 74, a, 0.8, 1))
        geo.move(parts[-1], (0, 0, 0), (0, 0, -90 if x > 0 else 90), (x, y, 0))
        geo.move(parts[-1], (0, 0, 0), (0, 0, 90 if x > 0 else -90), (x, y, 0))
        parts += [sh.thread("rodthread", 7.5, x, y, 22, 33, a), sh.thread("rodthread", 7.5, x, y, 72, 80, a)]
    else:
        parts.append(sh.thread("rodthread", 5.4, x, y, 22, 90, a))
        parts.append(sh.box("footplate", x - 24, x + 24, y - 13, y + 13, 38, 40.5, a, 0.6, 1))
        for d in (-15, 15):
            parts.append(sh.lathe("rivet", [(3.4, 40.5), (3.0, 42), (0.01, 43)], x + d, y - 7, a, 8))
    return parts


def caster(m, x, y, turn):
    r, w = 36.0, 32.0
    prof = [(r - 7, -w / 2), (r - 2.4, -w / 2 + 1), (r, -w / 2 + 6), (r, w / 2 - 6), (r - 2.4, w / 2 - 1), (r - 7, w / 2)]
    n = 24
    rings = [geo.yz([(k * math.cos(math.tau * i / n), r + 3 + k * math.sin(math.tau * i / n)) for i in range(n)], q) for k, q in prof]
    parts = [geo.loft("wheel", rings, m["rubber"])]
    for s in (-1, 1):
        plate = [(-17, 86), (17, 86), (8, r + 1), (3, r - 6), (-5, r - 5), (-9, r + 1)]
        parts.append(geo.prism("fork", plate, "x", *sorted((s * 17.5, s * 20)), m["steel"]))
        parts.append(geo.cylinder("axle", 6, *sorted((s * 20, s * 25)), "x", m["steel"], (0, r + 3), 6))
    parts.append(sh.box("fork", -20, 20, -18, 18, 85, 88, m["steel"]))
    for p in parts:
        geo.move(p, (x, y, 0), (0, 0, turn))
    return parts


def stabilisers(m):
    """The two black feet in front: they pull forward before the option drawer may come out."""
    return foot(m, -317, 20, True) + foot(m, 317, 20, True)


def feet(m, front=True):
    parts = stabilisers(m) if front else []
    for s in (-1, 1):
        for y in (52, 712):
            parts += foot(m, s * 277, y, False)
    for x, y, turn in ((-222, 96, 28), (222, 96, -14), (-222, 668, 24), (222, 668, -30)):
        parts += caster(m, x, y, turn)
    return parts
