"""The Cube itself: clear acrylic sleeve with its silver box, and the core that hangs in it. Origin: middle of the
footprint, desk z = 0, front -Y, millimetres. Every loose part is an object of its own.

SLEEVE  sleeve_acrylic, sleeve_box (sheet box glued into it), sleeve_grille, sleeve_screw, sleeve_apple
CORE    core_plate + core_pan (painted bottom), core_top, core_post x 4, sink_* (heat sink), handle_*, ports from g4cube_ports
"""

import math

import apple_art
import geo
import pipeline as pl

from machines import g4cube_art as ca
from machines import g4cube_glass as gl
from machines import g4cube_ports as cp
from machines.g4cube_live import power_mark

W, H = 195.0, 248.0
R = 17.0
BOX, BR, Z0, Z1 = 176.6, 8.5, 57.0, 238.6  # the silver box behind the acrylic
TOP = 244.0  # where refraction shows its top (really Z1): 4 mm below the surface, as seen from about 60 degrees
FOOT = 185.0  # inner width of the acrylic at the desk
P = cp.P
VENT = (121.6, 63.0, 1.0)  # width, depth, middle
SLOT_F, SLOT_R = -75.0, 74.5
LATCH_Y = 9.2


def stad(w, h, n=8, cx=0.0, cy=0.0):
    return geo.rrect(w, h, min(w, h) / 2 - 0.005, n, cx, cy)


def ring(w, r, seg=6, e=13.0):
    """Rounded square with an extra point `e` mm from every corner, so that the sheen of the corners fades out."""
    p = geo.rrect(w, w, r, seg)
    out = []
    n = seg + 1
    for i, a in enumerate(p):
        b, c = p[i - 1], p[(i + 1) % len(p)]
        if i % n == 0:
            d = math.dist(a, b)
            out.append((a[0] + (b[0] - a[0]) * e / d, a[1] + (b[1] - a[1]) * e / d))
        out.append(a)
        if i % n == seg:
            d = math.dist(a, c)
            out.append((a[0] + (c[0] - a[0]) * e / d, a[1] + (c[1] - a[1]) * e / d))
    return out


def stadium_cut(z0, z1, a, b, cy, grow=0.0):
    """Cutter from a (w, h) at z0 to b at z1."""
    return geo.loft("s", [geo.xy(stad(a[0] + grow, a[1] + grow, 8, 0, cy), z0), geo.xy(stad(b[0] + grow, b[1] + grow, 8, 0, cy), z1)], None)


def cable_arch():
    """Outline of the wide opening in the rear foot, x and z."""
    import ports

    half = [(80, -6), (66.5, -6), (66.0, 0.0), (62.5, 9.0), (56.0, 33.0), (46.0, 52.0)]
    pts = [*half, *[(-x, z) for x, z in reversed(half)]]
    out = []
    rad = {2: 3.0, 3: 6.0, 4: 26.0, 5: 13.0, 6: 13.0, 7: 26.0, 8: 6.0, 9: 3.0}
    for i, p in enumerate(pts):
        if i not in rad:
            out.append(p)
            continue
        tri = [pts[i - 1], p, pts[(i + 1) % len(pts)]]
        q = ports.rounded(tri, rad[i], 4)
        out += q[5:10]
    return out


def skin(ob, uv):
    """Give every face of a clear sleeve its field of the drawn acrylic, see g4cube_glass."""
    me = ob.data
    lay = pl.layer(me, "art").data
    for f in me.polygons:
        n, c = f.normal, f.center
        d = max(abs(c.x), abs(c.y))
        outward = n.x * c.x + n.y * c.y > 0
        tone = None
        if n.z > 0.9 and c.z > H - 1:
            kind = "top"
        elif c.z > H - 1.4 and d > 90:
            tone = "lip"
        elif c.z < 1.2 and n.z < -0.5:
            tone = "sole"
        elif abs(n.y) < 0.95 and c.y > 84 and c.z < 54 and abs(c.x) < 70 and (abs(n.z) > 0.1 or abs(n.x) > 0.99) and abs(c.y - 93) < 5:
            tone = "arch"
        elif d > 90 and outward:
            kind = "wall"
        elif c.z < Z0 + 0.5:
            kind = "foot"
        elif abs(c.y) > 60:
            kind = "slot"
        else:
            tone = "soft"
        for li in f.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            if tone:
                lay[li].uv = uv[tone]
            elif kind == "top":
                lay[li].uv = gl.put(uv["top"], 0.5 + v.x / W, 0.5 + v.y / W)
            elif kind == "wall":
                lay[li].uv = gl.put(uv["wall"], gl.unroll(v.x, v.y, gl.side_of(n)), v.z / H)
            elif kind == "foot":
                k = W / (FOOT + (BOX - FOOT) * min(1.0, max(0.0, v.z / Z0)))
                lay[li].uv = gl.put(uv["foot"], gl.unroll(v.x * k, v.y * k, gl.side_of(-n)), v.z / gl.FOOT[1])
            else:
                lay[li].uv = gl.put(uv["slot"], 0.5 + v.x / gl.SLOT[0], (v.z - TOP) / (H - TOP))
    return ob


def acrylic(m, arts):
    loops = [geo.xy(ring(W - 2 * i, R - i), z) for i, z in ((0.9, 0.0), (0.0, 0.9), (0.0, H - 1.5), (0.45, H - 0.45), (1.5, H))]
    ob = geo.loft("sleeve_acrylic", loops, m["sclear"])
    hole = [geo.xy(ring(w, r), z) for w, r, z in ((FOOT + 0.14, 12.5, -1.0), (FOOT, 12.5, 0.0), (BOX + 0.6, BR + 0.3, Z0), (BOX + 0.6, BR + 0.3, TOP))]
    geo.cut(ob, [geo.loft("s", hole, None)])
    cuts = [stadium_cut(TOP - 1, H + 1, (120.0, 3.6), (149.4, 13.9), SLOT_F), stadium_cut(TOP - 1, H + 1, (144, 15), (144, 15), SLOT_R)]
    cuts.append(stadium_cut(TOP - 1, H + 1, VENT[:2], VENT[:2], VENT[2], 0.8))
    cuts += [geo.cylinder("s", 3.1, TOP - 1, H + 1, "z", None, (s * 75.0, 1.0), 16) for s in (-1, 1)]
    cuts.append(geo.prism("s", cable_arch(), "y", 82, 104, None))
    geo.cut(ob, cuts)
    import bmesh

    bm = bmesh.new()  # the walls against the silver box carry no picture of their own
    bm.from_mesh(ob.data)
    gone = []
    for f in bm.faces:
        c, n = f.calc_center_median(), f.normal
        if c.z > Z0 + 0.4 and c.z < TOP + 0.05 and max(abs(c.x), abs(c.y)) < BOX / 2 + 0.5 and (abs(n.z) > 0.9 or max(abs(c.x), abs(c.y)) > 82):
            gone.append(f)
    bmesh.ops.delete(bm, geom=gone, context="FACES")
    bm.to_mesh(ob.data)
    bm.free()
    geo.shade(ob, math.radians(35))
    return skin(ob, arts["glass"])


def apple(m, arts):
    """Raised slate apple with its pale edge."""
    k = 57.0 / 854
    out = []
    for i, (pts, sharp) in enumerate(((apple_art.BODY, (0, 5, 10)), (apple_art.LEAF, (0, 4)))):
        q = [((x - 495) * k, 186 - (y - 66) * k) for x, y in apple_art.smooth(pts, sharp, 3)]
        q = [p for j, p in enumerate(q) if math.dist(p, q[j - 1]) > 0.05]
        out.append(geo.prism(f"sleeve_apple{i}", q, "y", -BOX / 2 - 2.0, -BOX / 2 + 0.4, m["slatee"]))
        # the print is cut to the shape: a square one would shade the box behind it
        s, x0, z0 = 1000 * k * 0.985, 5 * k, 186 - (500 - 66) * k
        pic = geo.face("d_apple", [(x, -BOX / 2 - 2.05, z) for x, z in q], (0, -1, 0), m["decal"])
        lay = pl.layer(pic.data, "art").data
        u0, v0, u1, v1 = arts["apple_front"][0]
        for lp in pic.data.loops:
            c = pic.data.vertices[lp.vertex_index].co
            lay[lp.index].uv = (u0 + (u1 - u0) * (0.5 + (c.x - x0) / s), v0 + (v1 - v0) * (0.5 + (c.z - z0) / s))
        out.append(pic)
    return out


def box(m, arts):
    """Silver sheet box, open below. Its top stands TOP - Z1 higher than on the real machine: refraction lifts it to
    there for the eye, and an ordinary clear material cannot. Drive slot, row of air holes and vent sit in that top."""
    q = [(0, Z0), (0, Z1 - 1.0), (0.3, Z1 - 0.3), (1.0, Z1), (2.2, Z1 + 0.05), (2.2, TOP - 0.3), (2.6, TOP)]
    ob = geo.loft("sleeve_box", [geo.xy(geo.rrect(BOX - 2 * i, BOX - 2 * i, BR - i, 5), z) for i, z in q], m["liner"])
    geo.cut(ob, [geo.prism("s", geo.rrect(BOX - 2, BOX - 2, BR - 1, 5), "z", Z0 - 5, Z1 - 1.0, None)])
    geo.cut(ob, [geo.prism("s", geo.rrect(BOX - 6.4, BOX - 6.4, BR - 3.2, 5), "z", Z0 - 5, TOP - 1.0, None)])
    geo.cut(ob, [stadium_cut(TOP - 4, TOP + 3, VENT[:2], VENT[:2], VENT[2], 0.6), stadium_cut(TOP - 4, TOP + 3, (121, 4.6), (121, 4.6), SLOT_F)])
    dress(ob, m, arts)
    out = [ob]
    floor = geo.prism("sleeve_airslot", stad(147.6, 14.8, 6, 0, SLOT_R), "z", TOP, TOP + 0.1, m["liner"])
    uvmap(floor, m["sheet"], arts["airslot"][0], (0, SLOT_R), (148, 15), lambda f: f.normal.z > 0.9)
    out.append(floor)
    for s in (-1, 1):  # felt lips of the drive slot
        out.append(geo.box("sleeve_felt", (121.5, 2.2, 1.4), (0, SLOT_F + s * 1.45, TOP - 2.6), m["felt"], 0.2, 1))
    out.append(geo.box("fill_slot", (125, 9, 0.6), (0, SLOT_F, TOP - 4.6), m["black"], 0))
    seam = [(-0.13, Z0 + 0.5), (0.13, Z0 + 0.5), (0.13, Z1 - 1.2), (-0.13, Z1 - 1.2)]
    out.append(geo.face("sleeve_seam", [(x, BOX / 2 + 0.03, z) for x, z in seam], (0, 1, 0), m["brickd"]))
    out += apple(m, arts)
    d = m["decal"]
    out.append(geo.decal("d_appleshadow", 72, 72, (0, -BOX / 2 - 0.1, 157.5), (1, 0, 0), (0, 0, 1), d, arts["apple_shadow"][0]))
    out.append(geo.decal("d_shadow", 90, 52, (0, BOX / 2 + 0.16, 93.0), (-1, 0, 0), (0, 0, 1), d, arts["approvals_sh"][0]))
    out.append(geo.decal("d_print", 74, 46, (0, W / 2 + 0.06, 93.0), (-1, 0, 0), (0, 0, 1), d, arts["approvals"][0]))
    out += power_mark("sleeve_powerlamp", m["markoff"], 0, 51.0, "z", TOP - 0.2, TOP + 0.1)
    return out


def dress(ob, m, arts):
    """Satin on the sides of the box, mirrored dashes on the step under its top."""
    me = ob.data
    me.materials.append(m["sheet"])
    lay = pl.layer(me, "art").data
    for f in me.polygons:
        n, c = f.normal, f.center
        if abs(n.z) > 0.3 or n.x * c.x + n.y * c.y < 0 or max(abs(c.x), abs(c.y)) < 80:
            continue
        rect, z0, z1 = (*arts["satin"][:1], Z0, Z1) if c.z < Z1 - 0.5 else (*arts["band"][:1], Z1, TOP)
        f.material_index = len(me.materials) - 1
        side = gl.side_of(n)
        for li in f.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            lay[li].uv = gl.put(rect, 0.5 if z0 == Z0 else gl.unroll(v.x, v.y, side), (v.z - z0) / (z1 - z0))


def uvmap(ob, mat, rect, at, size, test):
    """Map a print, seen from above, over the faces that pass `test`."""
    me = ob.data
    me.materials.append(mat)
    lay = pl.layer(me, "art").data
    u0, v0, u1, v1 = rect
    for f in me.polygons:
        if test(f):
            f.material_index = len(me.materials) - 1
            for li in f.loop_indices:
                c = me.vertices[me.loops[li].vertex_index].co
                u, v = 0.5 + (c.x - at[0]) / size[0], 0.5 + (c.y - at[1]) / size[1]
                lay[li].uv = (u0 + (u1 - u0) * u, v0 + (v1 - v0) * v)


def grille(m):
    """Vent of the top: rim and thirteen blades, flush with the acrylic."""
    w, h, cy = VENT
    top, low = H - 0.2, H - 15.5
    q = [(0, low), (0, top - 0.6), (0.5, top), (2.6, top), (3.1, top - 0.6), (3.1, low)]
    out = [geo.loft("sleeve_grille", [geo.xy(stad(w - 2 * i, h - 2 * i, 10, 0, cy), z) for i, z in q], m["grille"], closed=True)]
    r, s = h / 2 - 3.0, w / 2 - h / 2
    for k in range(13):
        x = (k - 6) * 8.0
        a = max(0.0, abs(x) - s)
        y = math.sqrt(max(0.0, r * r - a * a))
        out.append(geo.box("sleeve_blade", (2.0, 2 * y, top - 0.6 - low), (x, cy, low), m["grille"], 0.3, 1))
    return out


def screws(m, arts):
    """The two turned steel discs, each standing on a short neck over the top."""
    out = []
    for s in (-1, 1):
        at = (s * 75.0, 1.0)

        def turn(name, q, mat, top=True, at=at):
            return geo.loft(name, [[(at[0] + r * math.cos(math.pi * i / 14), at[1] + r * math.sin(math.pi * i / 14), z) for i in range(28)] for r, z in q], mat, False, top)

        out.append(turn("sleeve_screw", [(2.8, H - 0.5), (2.8, H + 1.7), (3.4, H + 2.0), (4.8, H + 2.3), (5.0, H + 2.5), (5.0, H + 3.0), (4.7, H + 3.3)], m["steel"]))
        rect = arts["turned"][0]
        ring = [(at[0] + 4.65 * math.cos(math.pi * i / 14), at[1] + 4.65 * math.sin(math.pi * i / 14), H + 3.33) for i in range(28)]
        disc = geo.face("sleeve_disc", ring, (0, 0, 1), m["sheet"])
        lay = pl.layer(disc.data, "art").data
        for lp in disc.data.loops:
            v = disc.data.vertices[lp.vertex_index].co
            lay[lp.index].uv = gl.put(rect, 0.5 + (v.x - at[0]) / 9.6, 0.5 + (v.y - at[1]) / 9.6)
        out.append(disc)
    return out


def sleeve(m, arts):
    """Everything that stays when the core slides out. The prints come before the acrylic: it is drawn over them."""
    return [*box(m, arts), *grille(m), *screws(m, arts), acrylic(m, arts)]


# --- core ----------------------------------------------------------------------


def plate_uv(ob, rect, cx, cy, w, h):
    """Print seen from below, with the rear of the machine at the bottom."""
    lay = pl.layer(ob.data, "art").data
    u0, v0, u1, v1 = rect
    for lp in ob.data.loops:
        c = ob.data.vertices[lp.vertex_index].co
        lay[lp.index].uv = (u0 + (u1 - u0) * (0.5 + (c.x - cx) / w), v0 + (v1 - v0) * (0.5 - (c.y - cy) / h))
    return ob


def bottom(m, arts):
    s = ca.PLATE
    out = []
    floor = geo.face("core_latchfloor", geo.xy(geo.rrect(147.5, 39.5, 3.2, 3, 0, LATCH_Y), P + 9.0), (0, 0, -1), m["plate"])
    out.append(plate_uv(floor, arts["latchfloor"][0], 0, LATCH_Y, 147.5, 39.5))
    face = geo.face("core_plate", geo.xy(geo.rrect(s - 4.4, s - 4.4, 7.0, 6), P), (0, 0, -1), m["plate"])
    out.append(plate_uv(face, arts["plate"][0], 0, 0, s, s))
    a = [(2.2 - 2.2 * math.sin(t), P + 2.2 * (1 - math.cos(t))) for t in (0, 0.5, 1.05, math.pi / 2)]
    loops = [geo.xy(geo.rrect(s - 2 * i, s - 2 * i, 9 - i, 6), z) for i, z in [*a, (0, P + 14.0), (1.2, P + 14.0)]]
    out.append(geo.loft("core_pan", loops, m["silver"], False, False))
    out.append(geo.loft("fill_pan", [geo.xy(geo.rrect(s - 2.4, s - 2.4, 7.8, 6), z) for z in (P + 14.0, P + 0.4)], m["black"], False, False))
    q = [(151.4, 43.4, 4.8, P - 0.02), (149.6, 41.6, 4.2, P + 0.5), (148.6, 40.6, 3.7, P + 1.8), (147.4, 39.4, 3.2, P + 9.0)]
    well = geo.loft("core_latchwell", [geo.xy(geo.rrect(w, h, r, 4, 0, LATCH_Y), z) for w, h, r, z in q], m["silver"], False, False)
    out.append(well)
    d = m["decal"]
    down = ((1, 0, 0), (0, -1, 0))
    out.append(geo.decal("d_strip", 136, 6.4, (1.0, 36.1, P - 0.06), *down, d, arts["strip"][0]))
    out.append(geo.decal("d_label", 135, 7.1, (0.1, -79.3, P - 0.06), *down, d, arts["label"][0]))
    return out


def handle(m):
    """The latch: a flat bar on two legs that swings out as a handle."""
    q = [(0.7, P - 1.6), (0.0, P - 0.9), (0.0, P + 1.6), (0.7, P + 2.3)]
    bar = geo.loft("handle_bar", [geo.xy(geo.rrect(148 - 2 * i, 27 - 2 * i, 3.2 - i, 4, 0, LATCH_Y), z) for i, z in q], m["silver"])
    geo.cut(bar, [geo.prism("s", stad(13.6, 9.4, 6, -59.1, LATCH_Y), "z", P - 5, P + 1.4, None)], m["dark"])
    lock = geo.prism("handle_lock", stad(12.6, 8.4, 6, -59.1, LATCH_Y), "z", P - 1.4, P + 1.5, m["silver"], 0.4, 1)
    slot = geo.prism("handle_slot", geo.rrect(6.8, 3.0, 0.9, 2, -59.1, LATCH_Y), "z", P - 1.44, P - 1.2, m["black"])
    out = [bar, lock, slot]
    for s in (-1, 1):
        out.append(geo.prism("handle_leg", stad(10.4, 27.0, 5, s * 66.5, LATCH_Y), "z", P + 2.2, 150.0, m["silver"]))
    return out


def chassis(m):
    s = ca.PLATE
    top = geo.loft("core_top", [geo.xy(geo.rrect(s - 2 * i, s - 2 * i, 9 - i, 6), z) for i, z in ((0, 224.0), (0, 234.6), (1.4, 236.0), (2.0, 235.0), (1.2, 224.0))], m["metal"], False, False)
    lid = geo.prism("core_toplate", geo.rrect(s - 2.8, s - 2.8, 7.6, 6), "z", 235.0, 236.0, m["metal"])
    geo.cut(lid, [geo.prism("s", geo.rrect(126, 104, 14, 4), "z", 230, 240, None), stadium_cut(230, 240, (128, 9), (128, 9), SLOT_F), stadium_cut(230, 240, (150, 12), (150, 12), SLOT_R)])
    out = [top, lid]
    for sx in (-1, 1):
        for sy in (-1, 1):
            a = [(sx * (s / 2 - 1.6 - 7.4 + 7.4 * math.cos(t)), sy * (s / 2 - 1.6 - 7.4 + 7.4 * math.sin(t))) for t in [math.pi / 2 * i / 5 for i in range(6)]]
            q = [(sx * (s / 2 - 1.6), sy * (s / 2 - 17)), *a, (sx * (s / 2 - 17), sy * (s / 2 - 1.6)), (sx * (s / 2 - 17), sy * (s / 2 - 4)), (sx * (s / 2 - 4), sy * (s / 2 - 17))]
            out.append(geo.prism("core_post", q, "z", P + 13, 225, m["metal"]))
    return out


def sink(m):
    """Black fins below the vent, with the fine wires that cross them."""
    out = []
    for k in range(15):
        out.append(geo.box("sink_fin", (1.2, 100, 24), ((k - 7) * 8.0, 1.0, 202), m["fins"], 0))
    for j in range(11):
        out.append(geo.box("sink_wire", (112, 0.7, 0.7), (0, 1.0 + (j - 5) * 9.0, 229.0), m["wired"], 0))
    out.append(geo.loft("fill_sink", [geo.xy(geo.rrect(114, 105, 14, 4), z) for z in (200.6, 232.2)][::-1], m["black"], False, True))
    return out


def core(m, arts):
    out = bottom(m, arts) + cp.ports_all(m, arts) + handle(m) + chassis(m) + sink(m)
    out.append(geo.box("fill_under", (s := ca.PLATE - 2.6, s, 0.6), (0, 0, P + 13), m["black"], 0))
    return out


BAY = ((-58, -80, 86), (58, 80, 198))


def bare(ob, at=None):
    """Take the clear skins off a finished group before the far version is baked from it: they would shade and hide what is
    behind them. The near version has been written by then. `at` is the Cube's place when `ob` is its sleeve."""
    import bmesh

    def like(word):
        return {i for i, x in enumerate(ob.data.materials) if x and word in x.name}

    clear, ink, sheet = like("clear"), like("decal"), like("sheet")
    bm = bmesh.new()
    bm.from_mesh(ob.data)

    def gone(f):
        c = f.calc_center_median()
        if f.material_index in clear:
            return True
        if not at:
            return False
        y = c.y - at[1]
        rim = -BOX / 2 - 2.03 < y < -BOX / 2 - 0.1 and f.material_index in sheet  # white rim of the apple: specks from afar
        shade = -BOX / 2 - 0.15 < y < -BOX / 2 - 0.05  # the apple's soft shadow would leave its square in the bake
        return rim or (f.material_index in ink and (shade or (y > 80 and c.z < 120)))

    bmesh.ops.delete(bm, geom=[f for f in bm.faces if gone(f)], context="FACES")
    bm.to_mesh(ob.data)
    bm.free()


def unwire(ob):
    """Drop the thin wires over the heat sink before the far bake: with the blades they turn into a chequerboard."""
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(228.9 < v.co.z < 229.8 for v in f.verts)], context="FACES")
    bm.to_mesh(ob.data)
    bm.free()


def far(m, k):
    return [geo.loft("f", [geo.xy(geo.rrect(BOX, BOX, BR, 2), z) for z in (Z0, Z1)] + [geo.xy(geo.rrect(BOX - 5, BOX - 5, BR - 2, 2), z) for z in (Z1, TOP)], k),
            geo.prism("f", stad(*VENT[:2], 4, 0, VENT[2]), "z", TOP, H - 0.2, k)]  # fmt: skip


def far_sleeve(m, arts):
    """The acrylic for the far version, with the same picture on it."""
    outer = geo.loft("f", [geo.xy(geo.rrect(W, W, R, 2), z) for z in (0.0, H)], m["sclear"], False, True)
    inner = geo.loft("f", [geo.xy(geo.rrect(w, w, r, 2), z) for w, r, z in ((FOOT, 12.5, 0.0), (BOX, BR, Z0))], m["sclear"], False, False)
    return [skin(o, arts["glass"]) for o in (inner, outer)]
