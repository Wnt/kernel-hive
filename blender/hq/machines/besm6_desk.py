"""The four desks of the BESM-6: sloping box, varnished board on brackets, keys, lamps, meters, knobs, handles. Frame of the cabinet it hangs on."""

import math

import geo
from machines import besm6_keys as keys
from machines import besm6_layout as lay
from machines import besm6_live as live
from machines import besm6_prints as prints
from machines.besm6_layout import on
from machines.besm6_mesh import Sheet

C, S = math.cos(lay.A), math.sin(lay.A)
AXIS = ((1, 0, 0), (0, C, S), (0, -S, C))  # right, up the slope, out of the panel


def shell(m, i):
    """Box of the desk with its slanting ends, the raised lip along the lower edge and the seam under the window."""
    loops = [[(lay.half(i, side, y), y, z) for y, z in lay.PROFILE] for side in (0, 1)]
    out = [geo.loft("desk", loops, m["pale"])]
    for w0, w1, h in ((318, 322, 1.6), (331, 343, 2.6)):  # two beads
        q = []
        for side in (0, 1):
            k = lay.half(i, side, -w1 * C)
            k += 3 if side == 0 else -3
            q.append([on(k, w0, -0.5), on(k, w0 + 1.4, h), on(k, w1 - 1.4, h), on(k, w1, -0.5)])
        out.append(geo.loft("bead", q, m["pale"]))
    out.append(geo.box("seam", (lay.W - 6, 6, 7), (0, 0.5, lay.SILL - 1), m["bm_void"], 0))
    return out


def board(m, i, rect, flat):
    """Varnished board and its two brackets, each with a bolt at the foot of the desk."""
    pts = lay.BOARDS[i]
    z0, z1 = lay.BOARD_Z
    s = Sheet(flat)
    u0, v0, u1, v1 = rect
    s.poly([(*p, z1) for p in pts], [(u0 + (u1 - u0) * min(1, (-335 - p[1]) / 340), v0 + (v1 - v0) * (p[0] + 560) / 1120) for p in pts])
    s.quad([(*p, z0) for p in pts][::-1], "bm_edge")
    n = len(pts)
    for k in range(n):
        a, b = pts[k], pts[(k + 1) % n]
        s.quad([(*a, z0 + 2), (*b, z0 + 2), (*b, z1), (*a, z1)], "bm_edge")
    top = s.object("board", m["print"])
    out = [top]
    for x in lay.BRACKETS[i]:
        out.append(geo.prism("leaf", [(-341, 640), (-341, z0), (-600, z0), (-600, z0 - 8), (-354, 640)], "x", x - 1.5, x + 1.5, m["pale"], 0))
        out.append(geo.box("foot", (22, 10, 34), (x, -345, 634), m["pale"], 2, 1))
        out.append(geo.cylinder("bolt", 7, -362, -349, "y", m["bm_dull"], (x, 650), 8))
    return out


def screws(m, i, flat):
    s = Sheet(flat)
    for c in lay.TRIOS[i]:
        for k in (-1, 0, 1):
            s.dome(on(c + 30.5 * k, 312), AXIS, ((4, 0), (3.4, 1.4), (0, 1.6)), "bm_dull")
    for x, w in {0: (), 1: ((-470, 26), (-262, 28), (-216, 30), (-80, 32)), 2: ((435, 23),), 3: ((62, 83), (62, 173))}[i]:
        s.dome(on(x, w), AXIS, ((3.4, 0), (2.8, 1.4), (0, 1.6)), "bm_dull")
    return s.object("screws", m["print"])


def handles(m, i):
    """Bright flat bar on two legs along each slanting end."""
    out = []
    for side in (0, 1):
        k = 1 if side else -1
        at = lambda w, h, k=k, side=side: on(lay.half(i, side, -w * C) - k * 24, w, h)  # noqa: E731
        path = [at(84, 0), at(84, 34), at(88, 42), at(96, 45), at(196, 45), at(204, 42), at(208, 34), at(208, 0)]
        q = []
        for n, p in enumerate(path):  # a strip 14 wide, 5 thick, bent over
            a, b = path[max(0, n - 1)], path[min(len(path) - 1, n + 1)]
            t = geo.Vector(b) - geo.Vector(a)
            t.normalize()
            r = geo.Vector((1, 0, 0))
            r = (r - t * r.dot(t)).normalized()
            f = t.cross(r)
            p = geo.Vector(p)
            q.append([tuple(p + r * x * 7 + f * y * 2.5) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        out.append(geo.loft("handle", q, m["bm_steel"]))
    return out


def caps(m, arts, loose=None):
    """Every key and lamp of the four desks: a list of meshes, one a desk. Into the dict `loose` go those that work, as name: (desk, mesh, place)."""
    sheets = [Sheet(arts["flat"]) for _ in range(4)]
    b, half = 7.6, keys.DEPTH / 2
    for desk, x, w, colour, word, up in keys.table():
        s = sheets[desk]
        w -= half
        h = 8.6 if up else 0.6

        def ring(r, z, x=x, w=w):
            return [on(x - r, w + half - b + r, z), on(x + r, w + half - b + r, z), on(x + r, w - half + b - r, z), on(x - r, w - half + b - r, z)]

        rows = [ring(b - 0.2, 0), ring(b - 0.2, h), ring(b, h), ring(b, h + 3.4), ring(b - 1.5, h + 5.4)]
        own = Sheet(arts["flat"]) if loose is not None and desk == 1 and (x, w + half) in live.KEYS else None
        for n, col in ((0, "bm_k"), (2, "bm_" + colour), (3, "bm_" + colour)):
            if n == 0 and not up:
                continue
            for k in range(4):
                a, c = rows[n], rows[n + 1]
                (own if own and n else s).quad([a[k], a[(k + 1) % 4], c[(k + 1) % 4], c[k]], col)
        (own or s).quad(rows[4], arts["caps"][colour + word])
        if own:
            loose[live.KEYS[x, w + half][0]] = (desk, own.object("cap", m["print"]), on(x, w, h))
    for desk, x, w in keys.lamps():
        rim, glass = ((5.6, 0), (5.2, 1), (4.8, 1.1)), ((4.8, 1.1), (4.3, 2.8), (2.5, 4.2), (0, 4.6))
        s = sheets[desk]
        s.dome(on(x, w), AXIS, rim, ("bm_brass", "bm_dull"), 12)
        if loose is not None and (desk, x, w) == live.POWER:
            s = Sheet(arts["flat"])
        s.dome(on(x, w), AXIS, glass, "bm_lens", 12)
        if s is not sheets[desk]:
            loose["lamp_power"] = (desk, s.object("lens", m["print"]), on(x, w, 3))
    return [s.object("caps", m["print"]) for s in sheets]


def decals(m, arts):
    out = []
    for desk, x, w, wide, high, h, rect in arts["decals"]:
        out.append((desk, geo.decal("print", wide, high, on(x, w, h), AXIS[0], AXIS[1], m["decal"], rect)))
    return out


def raised(name, pts, h0, h1, mat, r):
    """Slab on the panel from an outline in (x, w), its upper edge cut by r."""
    cx, cw = (sum(p[k] for p in pts) / len(pts) for k in (0, 1))
    size = max(abs(p[0] - cx) for p in pts)
    k = 1 - r / size
    rows = [[on(x, w, h0) for x, w in pts], [on(x, w, h1 - r) for x, w in pts], [on(cx + (x - cx) * k, cw + (w - cw) * k, h1) for x, w in pts]]
    return geo.loft(name, rows, mat)


def disc(s, x, w, rings, col, n=24):
    s.dome(on(x, w), AXIS, rings, col, n)


def pointer(s, x, w, turn, fat, line):
    """Knob with a pointer on a brown skirt; `turn` in degrees from straight up the slope."""
    disc(s, x, w, ((8, 0), (7.6, 4), (0, 4)), "bm_brass", 12)
    a = math.radians(turn)
    c, k = math.cos(a), math.sin(a)
    r = 8.5 if fat else 5.5
    out = [(-r, -6), (-r * 0.6, -9), (r * 0.6, -9), (r, -6), (r, 6), (2.6, 16), (-2.6, 16), (-r, 6)]
    rows = [[on(x + p * c + q * k, w - (q * c - p * k), h) for p, q in [(p * f, q * f) for p, q in out]] for h, f in ((4, 1), (13, 0.95), (16, 0.75))]
    for u, v in zip(rows, rows[1:], strict=False):
        for i in range(8):
            s.quad([u[i], u[(i + 1) % 8], v[(i + 1) % 8], v[i]], "bm_black")
    s.poly(rows[2], [s.flat["bm_black"]] * 8)
    tip = [(-0.7, 2), (0.7, 2), (0.7, 11), (-0.7, 11)] if line else [(-1.3, -1.3), (1.3, -1.3), (1.3, 1.3), (-1.3, 1.3)]  # else its screw
    s.quad([on(x + p * c + q * k, w - (q * c - p * k), 16.3) for p, q in tip], "bm_glint" if line else "bm_brass")


def tall(s, x, w, r=11, h=42):
    disc(s, x, w, ((r, 0), (r * 0.92, h - 4), (r * 0.8, h), (0, h)), "bm_black", 14)


def lugs(name, x, w, half, r, h, mat):
    """Round body on a flange with four rounded lugs, as one outline."""
    pts = []
    for i in range(48):
        a = 2 * math.pi * i / 48
        d = abs(math.degrees(a) % 90 - 45)
        k = r if d > 12 else r + (half * math.sqrt(2) + 6 - r) * (1 - (d / 12) ** 2) ** 0.5
        pts.append((x + k * math.cos(a), w - k * math.sin(a)))
    return raised(name, pts, 0, h, mat, 1.5)


def meters(m, flat):
    """Desk of the external units: voltmeter, thermometer, loudspeaker, black disc, hour counter, knobs."""
    black = m["bm_black"]
    s = Sheet(flat)
    # voltmeter: a frame round its sunken window
    frame = [(x, -w) for x, w in geo.rrect(176, 166, 14, 4, -37.5, -123)]
    inner = [(x, -w) for x, w in geo.rrect(122, 86, 5, 4, -37.5, -105.5)]
    rows = []
    for pts, h in ((frame, 0), (frame, 6), ([(-37.5 + (x + 37.5) * 0.96, 123 + (w - 123) * 0.96) for x, w in frame], 9), (inner, 9), (inner, 4)):
        rows.append([on(x, w, h) for x, w in pts])
    out = [geo.loft("volt", rows, black, cap0=False, cap1=True)]
    # thermometer
    out.append(lugs("therm", 161, 143, 25, 32, 6, black))
    disc(s, 161, 143, ((30, 6), (30, 13.5), (28, 16), (0, 16)), "bm_black", 28)
    # loudspeaker in its pale ring
    disc(s, 266, 98, ((53, 0), (53, 2.4), (46, 2.4), (45, 0.8), (0, 0.8)), ["bm_pale", "bm_pale", "bm_mesh", "bm_mesh"], 36)
    disc(s, 343, 153, ((46, 0), (46, 2), (45.2, 2.8), (0, 2.8)), "bm_black", 36)
    # hour counter
    out.append(lugs("hours", 433, 152, 33, 40, 5, black))
    disc(s, 433, 152, ((37, 5), (37, 11), (35, 13), (0, 13)), "bm_black", 28)
    for x, w, h in ((136, 118, 6), (186, 118, 6), (136, 168, 6), (186, 168, 6), (400, 119, 5), (466, 119, 5), (400, 185, 5), (466, 185, 5), (260, 43, 2.4), (218, 117, 2.4), (305, 118, 2.4)):
        s.dome(on(x, w, h), AXIS, ((4.4, 0), (3.6, 2.2), (0, 2.8)), "bm_steel", 12)
    for i, k in enumerate(prints.KNOBS):
        pointer(s, k[0], prints.KNOB_W, (-52, -48, -52, -52, -50, -52, -50, -40, -48)[i], i in (0, 1, 2, 5, 8), i == 6)
    for i in range(5):
        tall(s, -546 + 40.7 * i, 46, 11, 34)
    tall(s, -544, 225, 12, 38)
    tall(s, -492, 222, 12, 32)
    tall(s, -582, 230, 9, 16)
    tall(s, 372, 95, 9.5, 24)
    disc(s, -470, 81, ((13, 0), (12, 2), (0, 2)), "bm_black", 16)
    disc(s, -427, 81, ((13, 0), (12, 2), (0, 2)), "bm_red", 16)
    out.append(raised("name", [(416, 52), (486, 52), (486, 38), (416, 38)], 0, 1.2, m["bm_dull"], 0.4))
    out.append(s.object("bits", m["print"]))
    return out


def control_knobs(m, flat):
    s = Sheet(flat)
    for x in (17, 508):
        disc(s, x, 281, ((8.5, 0), (8, 9), (5, 24), (4, 26), (0, 26)), "bm_black", 14)
    return s.object("bits", m["print"])
