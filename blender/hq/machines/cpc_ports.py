"""Sockets, edge connectors, plugs and leads of the CPC 6128 set. Every function works round its own origin
with the opening looking along +y; `turn` puts it in place. Sources: cpc.sources.md."""

import math

import geo

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = Vector = None

# contacts as (angle, slot turned to); None is the middle. Key way up, seen from outside.
SIX = [(a, a) for a in (30, -30, -90, -150, 150)] + [(None, 0)]
FIVE = [(a, a) for a in (0, -45, -90, -135, 180)]


def turn(parts, loc, rz=0.0):
    for o in parts:
        geo.move(o, loc, (0, 0, rz))
    return parts


def ring(q, y, n=24, x=0.0, z=0.0):
    return [Vector((x + q * math.cos(math.tau * i / n), y, z + q * math.sin(math.tau * i / n))) for i in range(n)]


def turned(name, prof, mat, n=20, cap0=True, cap1=True):
    """Lathe along y: prof = (radius, y)."""
    return geo.loft(name, [ring(q, y, n) for q, y in prof], mat, cap0, cap1)


def din(m, pins):
    """DIN socket: a round black body whose face is y = 0, key way up, a slot with a cross for each contact."""
    s, v = m["socket"], m["void"]
    out = [turned("dinbody", [(8.2, -12), (8.2, 0.0), (7.9, 0.3), (7.4, 0.3), (7.4, -5)], s, 28, True, False), geo.face("dingap", ring(7.4, -4.9, 28), (0, 1, 0), v),
           turned("dincore", [(6.5, -5), (6.5, -0.4), (6.2, -0.1)], s, 28, False, True)]  # fmt: skip
    pts, faces = [], []

    def flat(p):
        faces.append(list(range(len(pts), len(pts) + len(p))))
        pts.extend((-x, 0.0, z) for x, z in p)

    flat([(-1.4, 4.2), (1.4, 4.2), (1.4, 6.4), (-1.4, 6.4)])
    for a, t in pins:
        x, z = (0, 0) if a is None else (3.75 * math.cos(math.radians(a)), 3.75 * math.sin(math.radians(a)))
        if a is None:
            flat([(0.75 * math.cos(math.tau * i / 10), 0.75 * math.sin(math.tau * i / 10)) for i in range(10)])
            continue
        c, e = math.cos(math.radians(t)), math.sin(math.radians(t))
        for w, h in ((3.1, 0.75), (1.1, 1.9)):
            flat([(x + c * p - e * q, z + e * p + c * q) for p, q in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))])
    me = bpy.data.meshes.new("dinslots")
    me.from_pydata(pts, [], [f[::-1] for f in faces])
    me.materials.append(v)
    ob = bpy.data.objects.new("dinslots", me)
    bpy.context.collection.objects.link(ob)
    return [*out, ob]


def stud(name, prof, mat, x, y, n=16):
    """Lathe upright at x, y: prof = (radius, z)."""
    return geo.loft(name, [[Vector((x + q * math.cos(math.tau * i / n), y + q * math.sin(math.tau * i / n), z)) for i in range(n)] for q, z in prof], mat)


def dee(w, h, y, r=2.0, lean=1.2):
    """D outline, wide side up."""
    p = geo.rrect(w, h, r, 3)
    return geo.xz([(x * (1 + lean * (z / h) / (w / 2)), z) for x, z in p], y)


def joystick(m):
    """Male DE-9 with a black plastic shell, its rim at y = 0; five pins above, four below."""
    s = m["socket"]
    o = [geo.loft("deshell", [dee(19.0, 10.6, -9), dee(19.0, 10.6, -0.4), dee(18.4, 10.0, 0), dee(16.9, 8.5, 0), dee(16.6, 8.2, -0.5), dee(16.6, 8.2, -6)], s, True, True)]
    for n, z in ((5, 1.42), (4, -1.42)):
        for i in range(n):
            x = (i - (n - 1) / 2) * 2.77
            o.append(geo.move(turned("pin", [(0.5, -6), (0.5, -4.4), (0.25, -4.0)], m["chrome"], 7), (x, 0, z)))
    return o


def stereo(m):
    return [turned("jackring", [(3.1, -8), (3.1, 0.7), (2.8, 1.0), (2.0, 1.0), (1.7, 0.7), (1.7, -5)], m["chrome"], 20, True, False),
            geo.face("jackhole", ring(1.75, -0.6), (0, 1, 0), m["void"])]  # fmt: skip


def dc_jack(m):
    """Coaxial power socket in its square block; the face is y = 0."""
    b = geo.prism("dcblock", geo.rrect(11.0, 11.2, 0.4, 1), "y", -9, 0, m["socket"])
    geo.cut(b, [geo.cylinder("t", 3.1, -8, 2, "y", None, (0, 0), 20)], m["void"])
    return [b, turned("dcpin", [(1.05, -8), (1.05, -1.6), (0.7, -1.2)], m["chrome"], 12)]


def edge(m, n, w, gap):
    """Bare edge of the circuit board with n contacts a side at 2.54 mm and a slot at x = gap; the edge is y = 0."""
    o = [geo.box("board", (w, 14, 1.6), (0, -7, -0.8), m["pcb"], 0.2, 1)]
    geo.cut(o[0], [geo.box("t", (1.3, 9, 6), (gap, -3.5, -3), None, 0)])
    for i in range(n):
        x = (i - (n - 1) / 2) * 2.54
        for s in (-1, 1):
            if abs(x - gap) < 1.5:  # the slot that keeps a plug from going in the wrong way round
                continue
            o.append(geo.face("finger", [(x + a, y, s * 0.86) for a, y in ((-0.8, -8), (0.8, -8), (0.8, -0.35), (-0.8, -0.35))], (0, 0, s), m["gold"]))
    return o


def switch(m):
    """Slide switch: ribbed knob at the right end of its slot seen from behind."""
    o = [geo.box("slideback", (15, 1, 9), (0, -4.2, -4.5), m["void"], 0), geo.box("slide", (7.6, 8, 6.6), (2.3, 0.6, -3.3), m["socket"], 0.4, 1)]
    return o + [geo.box("sliderib", (0.55, 0.5, 6.0), (-0.8 + i * 1.05, 4.75, -3.0), m["socket"], 0) for i in range(7)]


def wheel(m):
    """Volume wheel, axis upright, its knurled rim 4 mm outside the panel."""
    fine = [(math.radians(35 + 110 * i / 52), 12.0 - 0.45 * (i % 2)) for i in range(53)]  # teeth only where they can be seen
    rough = [(math.radians(145 + 250 * i / 12), 12.0) for i in range(1, 12)]
    pts = [(r * math.cos(w), -8.0 + r * math.sin(w)) for w, r in fine + rough]
    return [geo.prism("wheel", pts, "z", -2.2, 2.2, m["rubber"]), geo.box("wheelback", (23, 1, 8), (0, -11, -4), m["void"], 0)]


# --- plugs and leads -----------------------------------------------------------


def relief(prof0, length, r0, r1, n, mat):
    """Ribbed strain relief from y = prof0 on."""
    p = []
    for i in range(n):
        r, y = r0 + (r1 - r0) * i / (n - 1), prof0 + i * length / n
        s = length / n
        p += [(r, y), (r, y + s * 0.62), (r * 0.8, y + s * 0.66), (r * 0.8, y + s * 0.98)]
    return turned("relief", p, mat, 11)


def din_plug(m):
    """Moulded DIN plug on a socket at y = 0: smooth body, ribbed grip, tapering relief. The lead leaves at y = 47."""
    g = [(7.0, -4), (7.0, 1.4), (8.0, 1.4), (8.4, 2.0), (8.4, 14.5)]
    for i in range(7):
        g += [(8.4, 15.0 + i * 1.6), (7.8, 15.6 + i * 1.6), (8.4, 16.0 + i * 1.6)]
    g += [(8.4, 27), (7.0, 29.5), (5.2, 30.5)]
    return [turned("dinplug", g, m["plug"], 20), relief(30, 17, 5.2, 3.8, 6, m["plug"])]


def dc_plug(m):
    """Barrel plug on a socket at y = 0. The lead leaves at y = 32."""
    return [turned("barrel", [(2.7, -5), (2.7, 1.6)], m["chrome"], 14), turned("dcplug", [(4.6, 1.2), (5.0, 1.7), (5.0, 15), (4.3, 17.5), (3.4, 18.2)], m["plug"], 16),
            relief(18, 14, 4.0, 3.0, 5, m["plug"])]  # fmt: skip


def gland(m):
    """Fixed strain relief of the 12 V lead, from y = 0 outwards. The lead leaves at y = 13."""
    return [turned("gland", [(6.0, -4), (6.0, 0.9), (4.6, 1.2), (4.6, 3.2), (5.0, 3.4), (5.0, 5.4), (4.2, 5.7), (4.2, 7.2), (4.5, 7.4), (4.5, 9.2), (3.7, 9.5), (3.7, 13)], m["cable"], 16)]


def mains_plug(m):
    """British 13 A plug lying on its back, pins up; the lead comes in along +y at y = -30, z = 9."""
    body = []
    for w, z in ((42, 0), (49, 2.5), (50, 23), (47.5, 26)):
        lp = geo.xy(geo.rrect(w, w, 9, 2, 0, 0), z)
        for v in lp:
            if v.y < 0:
                v.x *= 1 + 0.26 * v.y / 25
        body.append(lp)
    pins = [geo.box("mainspin", s, at, m["brass"], 0) for s, at in (((8, 4, 22.7), (0, 14, 26)), ((6.4, 4, 17.7), (-11.1, -8.2, 26)), ((6.4, 4, 17.7), (11.1, -8.2, 26)))]
    return [geo.loft("mainsplug", body, m["plug"]), *geo_at(turned("mainssleeve", [(4.2, -31), (5.2, -30), (6.5, -20)], m["plug"], 10), 9), *pins]


def geo_at(ob, z):
    geo.move(ob, (0, 0, z))
    return [ob]


def bend(pts, first=None, last=None, turn_by=9.0):
    """Smooth curve through pts, with points only where it has turned by `turn_by` degrees. `first` and `last`: what lies beyond the ends."""
    p = [Vector(q) for q in pts]
    p = [first or p[0] * 2 - p[1], *p, last or p[-1] * 2 - p[-2]]
    fine = []
    for i in range(1, len(p) - 2):
        q0, q1, q2, q3 = p[i - 1 : i + 3]
        for j in range(16):
            t = j / 16
            fine.append(0.5 * (2 * q1 + (q2 - q0) * t + (2 * q0 - 5 * q1 + 4 * q2 - q3) * t * t + (3 * q1 - q0 - 3 * q2 + q3) * t**3))
    fine.append(p[-2])
    out = [fine[0]]
    way = fine[1] - fine[0]
    for i in range(1, len(fine) - 1):
        nxt = fine[i + 1] - fine[i]
        if nxt.angle(way) > math.radians(turn_by):
            out.append(fine[i])
            way = nxt
    return [*out, fine[-1]]


def lead(before, coiled, after, rad, mat, per=14, n=7):
    """One lead with a coiled stretch: free points, (from, to, turns, radius of the loops), free points."""
    a, b, turns, r = Vector(coiled[0]), Vector(coiled[1]), coiled[2], coiled[3]
    d = (b - a).normalized()
    side = d.cross(Vector((0, 0, 1))).normalized()
    up = side.cross(d)
    loops = []
    for i in range(turns * per + 1):
        w = math.tau * i / per - math.pi / 2
        q = min(1.0, min(i, turns * per - i) / (0.8 * per))
        q = q * q * (3 - 2 * q)  # the first and the last loop wind down to the middle, so that the lead runs on without a kink
        s = r * (0.12 + 0.88 * q)
        out = (1 - q) * (5.0 if 2 * i > turns * per else -5.0)
        loops.append(a + (b - a) * i / (turns * per) + d * out + side * s * math.cos(w) + up * (s * math.sin(w)))
    head = bend([*before, loops[0]], None, loops[2])
    tail = bend([loops[-1], *after], loops[-3])
    return geo.tube("lead", [*head[:-1], *loops, *tail[1:]], rad, mat, n, 1)
