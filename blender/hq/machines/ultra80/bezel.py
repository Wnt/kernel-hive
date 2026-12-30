"""Front mouldings of the Ultra 80 / Blade 1000 enclosure: the bowed lower bezel with its smile-shaped air intakes, and the
drive bezel above it. The forms differ between the two machines, so each hands over its own `spec`:

  prof    [(z, mm in front of the chassis)]  side profile, from Sun's open-side photo
  width   [(z, half width)]                  outline from the front, from the front photo
  waves   [(z at the edge, z in the middle, lens half width, lens height, crease half width)]  from the front photo
  arch    (z of the tips, z of the middle)   the arched lower edge
  box     (half width, z0, z1)               the drive bezel, which stands in a shallow hollow of the lower one
  hollow  [(z, half width)]                  the outline of that hollow
"""

import math

import geo
from machines.ultra80 import case as uc

NC = 18  # columns a side
GAP = 249.0  # below this height a dark gap shows between the bezel's edge and the teeth of the covers


def lerp(tab, q):
    tab = sorted(tab)
    if q <= tab[0][0]:
        return tab[0][1]
    for (a, u), (b, v) in zip(tab, tab[1:], strict=False):
        if q <= b:
            t = (q - a) / (b - a)
            t = t * t * (3 - 2 * t) * 0.35 + t * 0.65  # softened, so that the profile has no corners
            return u + (v - u) * t
    return tab[-1][1]


def smooth(tab, n=5):
    """Chaikin: the measured points as a round curve."""
    p = sorted(tab)
    for _ in range(n - 2):
        out = [p[0]]
        for a, b in zip(p, p[1:], strict=False):
            out += [(a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25), (a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75)]
        p = [*out, p[-1]]
    return p


def plain(tab, q):
    if q <= tab[0][0]:
        return tab[0][1]
    for (a, u), (b, v) in zip(tab, tab[1:], strict=False):
        if q <= b:
            return u + (v - u) * (q - a) / (b - a)
    return tab[-1][1]


class Skin:
    def __init__(self, s):
        self.s = s
        self.prof, self.wide = smooth(s["prof"]), smooth(s["width"])
        self.hol = smooth(s["hollow"], 5)  # (z, half width)

    def half(self, z):
        return plain(self.wide, z)

    def fwd(self, x, z):
        """How far the bezel stands in front of the chassis at (x, z)."""
        p = plain(self.prof, z)
        e = p - 2.5  # from the side the edge lies on the outline (Sun's own left photo, video frame of the left side)
        t = min(1.0, abs(x) / self.half(z))
        f = p - (p - e) * t**5 - 2.0 * t * t
        bw, z0, _ = self.s["box"]
        if z > self.hol[0][0]:  # the hollow round the drive bezel
            b = plain(self.hol, z)
            if abs(x) < b:
                if z < z0:
                    k = 0.0  # below the drive bezel the hollow is so shallow that it is only a printed shade
                else:
                    k = (b - abs(x)) / max(1.0, b - bw + 3) * min(1.0, max(0.0, (z - z0 - 4) / 9))  # it starts behind the drive bezel
                f -= self.s.get("deep", 7.0) * min(1.0, max(0.0, k))
        return f

    def y(self, x, z):
        return uc.YF - self.fwd(x, z)


def flank(bm, edge, flip):
    """Side wall from the skin's edge back to the teeth. Below GAP only its front 6 tenths are the skin; behind that it is dark."""
    walls = []
    for (p, q) in zip(edge, edge[1:], strict=False):
        cuts = (0.0, 0.6, 1.0) if p.z < GAP and q.z < GAP else (0.0, 1.0)
        for n, (s, t) in enumerate(zip(cuts, cuts[1:], strict=False)):
            walls.append((p, q, s, t, n))
    seen = {}

    def at(c, t, n):
        key = (round(c.z, 3), t, n)
        if key not in seen:
            seen[key] = bm.verts.new((c.x - math.copysign(0.6 * t, c.x), c.y + (uc.YF - 3.0 - c.y) * t, c.z))
        return seen[key]

    for p, q, s, t, n in walls:
        a, b, c, d = at(p, s, n), at(q, s, n), at(q, t, n), at(p, t, n)
        bm.faces.new((a, d, c, b) if flip else (a, b, c, d)).material_index = n


def band(sk, m, name, top, low, first, last):
    """The skin between two waves (None: the upper edge or the arch), with its folded-in lips."""
    s = sk.s
    za, zb = (top[0] if top else s["ztop"]), (low[0] if low else s["arch"][0])
    rows = max(5, round((za - zb) / (6.5 if first else 12.5)))

    def edge_z(w, u, upper):
        """Height of a band's edge at u = x / half width. A lens opens below its wave line."""
        if w is None:
            return s["ztop"] if upper else s["arch"][0] + (s["arch"][1] - s["arch"][0]) * max(0.0, 1 - abs(u / 0.93) ** 2.1)
        x = u * sk.half(w[0])
        z = w[0] + (w[1] - w[0]) * (1 - u * u)
        if upper and abs(x) < w[2]:
            z -= w[3] * (1 - (x / w[2]) ** 2)
        return z

    def knots(w):
        if w is None:
            return None
        return w[2] / sk.half(w[0])

    ka, kb = knots(top), knots(low)
    ka, kb = ka or kb or 0.4, kb or ka or 0.4
    inner = 10

    def col(i, t):
        """Column -> u; the lens's corner always has a column of its own."""
        k = ka + (kb - ka) * t
        a = abs(i)
        u = k * a / inner if a <= inner else k + (1 - k) * (1 - (1 - (a - inner) / (NC - inner)) ** 1.5)
        return math.copysign(u, i) if i else 0.0

    bw, z0, _ = s["box"]
    w_lens = top[2] if top else 0.0
    grid = []
    for j in range(rows + 1):
        t = j / rows
        t = t * 0.7 + (3 * t * t - 2 * t**3) * 0.3
        line = []
        for i in range(-NC, NC + 1):
            u = col(i, t)
            zt, zl = edge_z(top, u, True), edge_z(low, u, False)
            z = zt + (zl - zt) * t
            if first:  # up here the columns gather at the rim of the hollow
                q = min(1.0, max(0.0, (z - z0 + 14) / 14))
                b = plain(sk.hol, z) / sk.half(z)
                a = abs(i)
                v = b * a / (NC - 5) if a <= NC - 5 else b + (1 - b) * (a - NC + 5) / 5
                u += (math.copysign(v, i) - u) * q * q * (3 - 2 * q) if i else 0.0
            x = u * sk.half(z)
            y = sk.y(x, z)
            if top:  # below the wave the skin starts a step further back and comes out again
                step = s.get("step", 2.4) * max(0.0, 1 - (x / top[4]) ** 2) if abs(x) < top[4] else 0.0
                y += step * max(0.0, 1 - (zt - z) / 13.0) ** 2
            if top and j == 0 and w_lens <= abs(x) < top[4]:  # tucked behind the skin above, so that no gap opens; past the crease the two meet
                k = min(1.0, step / 0.3)
                y, z = y + 0.25 * k, z + 0.6 * k
            line.append(geo.Vector((x, y, z)))
        grid.append(line)
    bm = geo.bmesh.new()
    vs = [[bm.verts.new(p) for p in ln] for ln in grid]
    bw, z0, _ = s["box"]
    for j in range(rows):
        for i in range(2 * NC):
            q = (vs[j][i], vs[j + 1][i], vs[j + 1][i + 1], vs[j][i + 1])
            if first and all(abs(v.co.x) < bw - 3 and v.co.z > z0 + 3 for v in q):
                continue
            bm.faces.new(q)

    def lip(row, dy, dz):
        back = [bm.verts.new(v.co + geo.Vector((0, dy, dz))) for v in row]
        for i in range(len(row) - 1):
            bm.faces.new((row[i], row[i + 1], back[i + 1], back[i]))

    if top:
        lip([bm.verts.new(v.co) for v in vs[0]], 1.2, 1.6)
    if low:
        lip([bm.verts.new(v.co) for v in vs[-1]][::-1], 5.0, 0.6)
    for side in (0, -1):
        flank(bm, [r[side].co.copy() for r in vs], side == 0)
    if first:
        lip([bm.verts.new(v.co) for v in vs[0]], 8.0, 0.0)
    if last:  # arched chamfer, kick plate behind it, floor
        a = vs[-1]
        b, c, d = [], [], []
        for v in a:
            u = v.co.x / sk.half(v.co.z)
            q = max(0.0, 1 - abs(u / 0.93) ** 2.1)
            b.append(bm.verts.new((v.co.x * 0.985, v.co.y + 2 + 9 * q, v.co.z - 1.0 - 3.2 * q)))
            c.append(bm.verts.new((v.co.x * 0.985, v.co.y + 2.2 + 9 * q, uc.FOOT + 1.2)))
            d.append(bm.verts.new((v.co.x * 0.985, uc.YF - 1.0, uc.FOOT + 1.2)))
        for p, q in ((a, b), (b, c), (c, d)):
            for i in range(len(p) - 1):
                bm.faces.new((p[i], q[i], q[i + 1], p[i + 1]))
    me = geo.bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob = geo.bpy.data.objects.new(name, me)
    geo.bpy.context.collection.objects.link(ob)
    me.materials.append(m["skin"])
    me.materials.append(m["dark"])
    geo.shade(ob, math.radians(26))
    return ob


def scoops(sk, m, w):
    """Behind each intake: a pale floor that climbs from the lower lip, and the dark slit above it."""
    n, rows = 16, []
    for back, up in ((1.2, 0.02), (3.4, 0.5), (5.2, 0.86)):
        ln = []
        for i in range(n + 1):
            x = (2 * i / n - 1) * (w[2] + 0.4)
            u = x / sk.half(w[0])
            line = w[0] + (w[1] - w[0]) * (1 - u * u)
            h = w[3] * max(0.0, 1 - (x / w[2]) ** 2)
            ln.append(geo.Vector((x, sk.y(x, line) + 1.4 + back, line - h * (1 - up) - 0.25)))
        rows.append(ln)
    bm = geo.bmesh.new()
    vs = [[bm.verts.new(p) for p in r] for r in rows]
    for a, b in zip(vs, vs[1:], strict=False):
        for i in range(n):
            bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    me = geo.bpy.data.meshes.new("scoop")
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob = geo.bpy.data.objects.new("scoop", me)
    geo.bpy.context.collection.objects.link(ob)
    me.materials.append(m["skin"])
    geo.shade(ob, 1.0)
    y = sk.y(0, w[1]) + 11.0
    dark = geo.face("fill_slit", [(-w[2] - 3, y, w[1] - w[3] - 4), (w[2] + 3, y, w[1] - w[3] - 4), (w[2] + 3, y, w[0] + 5), (-w[2] - 3, y, w[0] + 5)], (0, -1, 0), m["dark"])
    return [ob, dark]


def lower(m, spec):
    sk = Skin(spec)
    waves = spec["waves"]
    out = []
    edges = [None, *waves, None]
    for i, (a, b) in enumerate(zip(edges, edges[1:], strict=False)):
        out.append(band(sk, m, "skin", a, b, i == 0, i == len(waves)))
    for w in waves:
        out += scoops(sk, m, w)
    return sk, out


def on_skin(sk, m, arts, name, w, x, z, nu=8, nv=6):
    """Print lying on the bowed skin, w mm wide, its middle at (x, z)."""
    rect, asp = arts[name]
    h = w / asp

    def at(u, v):
        px, pz = x + u * w, z + v * h
        return geo.Vector((px, sk.y(px, pz) - 0.32, pz))

    return geo.wrap_decal("d_" + name, at, m["decal"], rect, nu, nv)


def drive_box(m, half, z0, z1, y_top, y_low, bays, r=2.2):
    """Drive bezel: a hollow box, its front leaning a little, with an opening for each bay (x0, x1, z0, z1)."""
    w = 2 * half

    def at(z):
        return y_low + (y_top - y_low) * (z - z0) / (z1 - z0)

    loops = []
    for inset, back in geo.edge_arc(r, 3):
        pts = geo.rrect(w - 2 * inset, z1 - z0 - 2 * inset, 2.2, 3, 0, (z0 + z1) / 2)
        loops.append([geo.Vector((x, at(z) + back, z)) for x, z in pts])
    pts = geo.rrect(w, z1 - z0, 2.2, 3, 0, (z0 + z1) / 2)
    loops.append(geo.xz(pts, uc.YF - 4))
    ob = geo.loft("drivebezel", loops, m["bezel"])
    inner = geo.rrect(w - 5, z1 - z0 - 5, 1, 2, 0, (z0 + z1) / 2)
    geo.cut(ob, [geo.loft("c", [[geo.Vector((x, at(z) + 2.6, z)) for x, z in inner], geo.xz(inner, uc.YF + 5)], None)])
    geo.cut(ob, [uc.box("c", a, b, uc.YF - 60, uc.YF - 10, c, d, None, 0) for a, b, c, d in bays])
    ts = [q / 8 for q in range(-8, 9)]  # the shallow crescent pressed into the top, 64 mm wide (video frames of both machines)
    pts = [(32 * t, uc.YF - 9.5 - 9 * t * t) for t in ts] + [(32 * t, uc.YF - 15.5 - 3 * t * t) for t in ts[-2:0:-1]]
    low = [(x * 0.9, y + (uc.YF - 13 - y) * 0.5) for x, y in pts]
    geo.cut(ob, [geo.loft("c", [geo.xy(low, z1 - 1.1), geo.xy(pts, z1 + 0.1), geo.xy(pts, z1 + 3)], None)])
    return ob, at


def seal(m, y, bay, inner, name="bayseal"):
    """Dark rim behind the gap round something that fills an opening `bay`, down to the outline `inner`: also a machine whose front is
    lifted off shows no light line there. y: its depth, a number or a function of z."""
    a, b, c, d = (q + s for q, s in zip(bay, (-1.5, 1.5, -1.5, 1.5), strict=True))
    e, f, g, h = inner
    at = y if callable(y) else lambda z: y
    out = []
    for p, q, r, s in ((a, b, c, g), (a, b, h, d), (a, e, g, h), (f, b, g, h)):
        out.append(geo.face(name, [(p, at(r), r), (q, at(r), r), (q, at(s), s), (p, at(s), s)], (0, -1, 0), m["shade"]))
    return out


def button_seal(m, x, z, y):
    """The same behind the round gap of the power button, its middle at (x, z)."""
    c = [(math.cos(2 * math.pi * i / 24), math.sin(2 * math.pi * i / 24)) for i in range(24)]
    return geo.loft("btnseal", [geo.xz([(x + r * p, z + r * q) for p, q in c], y) for r in (8.0, 5.0)], m["shade"], False, False)


def blank_bay(m, at, bay, inner=None, gap=0.45):
    """Filler panel of a bay; `inner` outlines the knock-out for a narrower drive as a fine groove."""
    a, b, c, d = bay
    pts = [(a + gap, c + gap), (b - gap, c + gap), (b - gap, d - gap), (a + gap, d - gap)]
    out = [geo.hull("filler", [(x, at(z) + 0.25, z) for x, z in pts], [(x, at(z) + 2.6, z) for x, z in pts], m["bezel"], 0.3, 1)]
    out += seal(m, lambda z: at(z) + 2.7, bay, (a + 2, b - 2, c + 2, d - 2))
    back = [(a - 1, c - 1), (b + 1, c - 1), (b + 1, d + 1), (a - 1, d + 1)]
    out.append(geo.face("fill_bay", [(x, at(z) + 5.0, z) for x, z in back], (0, -1, 0), m["dark"]))
    if inner:
        e, f, g, h = inner
        cuts = [uc.box("c", x - 0.4, x + 0.4, at(g) - 3, at(g) + 1.4, g, h + 0.4, None, 0) for x in (e, f)]
        geo.cut(out[0], [uc.box("c", e - 0.4, f + 0.4, at(h) - 3, at(h) + 1.4, h - 0.4, h + 0.4, None, 0)], m["shade"])
        for c1 in cuts:
            geo.cut(out[0], [c1], m["shade"])
    return out
