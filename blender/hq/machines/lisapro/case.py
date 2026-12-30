"""Case of the Apple ProFile: sand-coloured cover and base, two dark rear plates, badges, six feet.

Own frame: x right seen from the front, y from the front face (0) to the rear (223.8), z up from the
soles of the feet; 438.9 x 223.8 x 111.5 mm. Places read off straight-on photos of the front, the rear
and the underside, scaled by those sizes. See sources.md.
"""

import math

import commodore
import geo
import pipeline as pl

W, D, H = 438.9, 223.8, 111.5
HW = W / 2
FLOOR = 10.6  # underside of the base over the soles
SEAM = 46.4
TOP_R, EDGE, WALL = 20.0, 6.0, 2.5
LIP = 17.5  # lower edge of the front face
FACE = HW - EDGE  # the cover's face ends here; the base makes the bevelled corner beside it
REAR = (-1, 0, 0)  # "right" for anyone reading the rear
PLATES = {
    "left": ((42.0, 28.3), (204.6, 28.3), (200.0, 102.4), (43.8, 102.4)),
    "right": ((-206.0, 28.3), (12.0, 28.3), (11.4, 102.4), (-200.0, 102.4)),
}
SCREWS = ((196.0, 98.8), (48.1, 98.8), (6.0, 98.8), (-197.6, 98.8))
DB25, INLET, SWITCH = (-150.0, 89.3), (-134.0, 48.5), (-184.6, 50.0)
FEET = ((184, 186), (179, 66), (33, 146), (33, 65), (-188, 185), (-190, 67))


def materials(a):
    """Made once a file: the Lisa's own paint is taken where she stands in it."""
    g = {"grain": a}

    def once(name, *q, **kw):
        return geo.bpy.data.materials.get(name) or pl.material(name, *q, **kw)

    return {
        "case": once("case", "#cbc2aa", 0.56, normal=0.6, **g),
        "panel": once("panel", "#57524b", 0.52, normal=0.9, **g),
        "pf": once("pf", "#ffffff", 0.46, tex=f"{a}/lisapro_sheet.png"),
        **{n: once("p_" + n, "#777777", 0.5) for n in SWATCHED},
    }


SWATCHED = (
    "void",
    "dark",
    "steel",
    "zinc",
    "grey",
    "rubber",
    "ivory",
    "cord",
    "lens",
    "brass",
    "shade",
    "pinhole",
    "plate",
    "stripe",
)


def paint(parts, m, arts):
    commodore.swatch(parts, {"p_" + n: q for n, q in arts["swatch"].items()}, m["pf"])
    return parts


def print_(m, arts, name, w, at, right=(1, 0, 0), up=(0, 0, 1)):
    rect, asp = arts[name]
    return geo.decal("d_" + name, w, w / asp, at, right, up, m["pf"], rect)


# --- shell ---------------------------------------------------------------------------


def fillet(pts, radii, seg):
    """Open run of corners, each rounded with seg[i] steps."""
    out = []
    for i, (p, r, n) in enumerate(zip(pts, radii, seg, strict=True)):
        if not r or i in (0, len(pts) - 1):
            out.append(p)
            continue
        p, a, b = geo.Vector(p), geo.Vector(pts[i - 1]), geo.Vector(pts[i + 1])
        u, v = (a - p).normalized(), (b - p).normalized()
        half = math.acos(max(-1.0, min(1.0, u.dot(v)))) / 2
        t = min(r / math.tan(half), (a - p).length * 0.95, (b - p).length * 0.95)
        for j in range(n + 1):
            s = j / n
            q = p + u * t * (1 - s) ** 2 + v * t * s**2
            out.append((q.x, q.y))
    return out


def under(y, off=0.0):
    """Height of the underside: level, rising under the front, rounded into the face."""
    if y < 5:
        z = LIP + 5 - math.sqrt(max(0.0, 25 - (5 - y) ** 2))
    elif y < 12:
        z = LIP
    elif y < 38:
        z = LIP + (FLOOR - LIP) * (y - 12) / 26
    else:
        z = FLOOR
    return z + off


def section(y, off=0.0):
    """Loop across the body at depth y, `off` inside the outer skin."""
    front = max(0.0, EDGE - y) if off == 0 else max(0.0, EDGE - (y - off)) * 0.8
    r = 4.0
    back = r - math.sqrt(max(0.0, r * r - max(0.0, y - (D - off - r)) ** 2))
    k = off + front + back
    rad = TOP_R - off
    top = H - off - (rad - math.sqrt(max(0.0, rad * rad - max(0.0, TOP_R - y) ** 2))) - back
    low = under(y, off) + back
    hw = HW - k
    shoulder = min(103.5 - off * 0.4, top - 7.5)

    def slope(z):
        return hw - 4.6 * max(0.0, z - SEAM) / (103.5 - SEAM)

    xs = slope(shoulder)
    right = fillet(
        [(0, low), (hw, low), (hw, SEAM), (xs, shoulder), (xs - 8.6, top), (0, top)],
        (0, 10, 0, 3, 3, 0),
        (0, 5, 0, 2, 2, 0),
    )
    right = right[1:-1]
    return geo.xz([*right, *[(-x, z) for x, z in reversed(right)]], y)


STATIONS = (0.0, 0.8, 2.4, 5.0, 6.0, 9.0, 12.0, 16.0, 20.0, 29.0, 38.0, 130.0, 219.8, 221.4, 222.8, 223.8)


def shell(m):
    ob = geo.loft("shell", [section(y) for y in STATIONS], m["case"])
    ys = [y + WALL if y < 20 else y for y in STATIONS[:-4]] + [215.0, 219.0, 221.3]
    ys[8] = 20.0 + 0.4
    geo.cut(ob, [geo.loft("s", [section(y, WALL) for y in ys], None)], m.get("inner"))
    return ob


def plan(grow):
    """The base in plan: all of the body but the strip behind the cover's face."""
    f, g, big, b = FACE + grow, 12.0 - grow, 300.0, 240.0
    return [(-big, b), (-big, -5), (-f, -5), (-f, g + 2 * grow), (f, g + 2 * grow), (f, -5), (big, -5), (big, b)][::-1]


def opening(name, y0, y1, r=2.8):
    pts = PLATES[name]
    ob = geo.prism("s", fillet_loop(pts, r), "y", y0, y1, None)
    return ob


def fillet_loop(pts, r, seg=3, grow=0.0):
    """Closed polygon with rounded corners, `grow` larger all round."""
    c = sum((geo.Vector(p) for p in pts), geo.Vector((0, 0))) / len(pts)
    pts = [(p[0] + math.copysign(grow, p[0] - c.x), p[1] + math.copysign(grow, p[1] - c.y)) for p in pts]
    out = []
    n = len(pts)
    for i in range(n):
        out += fillet([pts[i - 1], pts[i], pts[(i + 1) % n]], (0, r, 0), (0, seg, 0))[1:-1]
    return out


def body(m, deep=False):
    """(cover, base). `deep` makes real shells with all openings; without it both are solid, for the closed set."""
    if deep:
        ob = shell(m)
        geo.cut(ob, [opening("left", 215, 230), opening("right", 215, 230)], m["case"])
    else:
        ob = geo.loft("shell", [section(y) for y in STATIONS], m["case"])
        geo.cut(ob, [opening("left", 214, 230), opening("right", 214, 230)], m["void"])
    # teeth along the rear edge of the top
    teeth = [geo.box("s", (3.1, 14, 12), (183.0 - 6.1 * i, 222.4, 105.3), None, 0) for i in range(21)]
    teeth += [geo.box("s", (3.1, 14, 12), (-7.6 - 6.25 * i, 222.4, 105.3), None, 0) for i in range(29)]
    geo.cut(ob, teeth, m["case"] if deep else m["shade"])
    base_tool = geo.prism("s", plan(0), "z", -10, SEAM, None)
    cover, base = geo.part(ob, base_tool)
    geo.cut(cover, [geo.prism("s", plan(0.25), "z", -10, SEAM + 0.5, None)])
    cover.name, base.name = "cover", "base"
    # the rectangle pressed into the top, open towards the front
    run = [(-193.5, 65), (-193.5, 200), (193.5, 200), (193.5, 65)]
    line = fillet(run, (0, 5, 5, 0), (0, 4, 4, 0))
    inner = fillet([(-190.9, 65), (-190.9, 197.4), (190.9, 197.4), (190.9, 65)], (0, 3, 3, 0), (0, 4, 4, 0))
    geo.cut(cover, [geo.prism("s", line + inner[::-1], "z", H - 0.7, H + 3, None)], m["case"])
    # wells of the three front plates
    wells = [
        geo.prism("s", geo.rrect(w, 16.6, 1.6, 3, x, 51.8), "y", -3, 1.0, None)
        for x, w in ((-173.0, 16.5), (-141.4, 45.0), (172.5, 16.2))
    ]
    geo.cut(cover, wells, m["case"])
    slots = [geo.box("s", (3.0, 18.5, 12), (186.0 - 6.25 * i, 26.0, 8), None, 0) for i in range(21)]
    slots += [geo.box("s", (3.0, 18.5, 12), (x, 26.0, 8), None, 0) for x in (43, 36.6, 30.2, 23.8, 17.4)]
    slots += [geo.box("s", (3.0, 18.5, 12), (-28 - 6.2 * i, 26.0, 8), None, 0) for i in range(27)]
    if deep:
        slots += [geo.box("s", (2.4, 7, 8), (195 - 5.8 * i, 216.0, 7), None, 0) for i in range(26)]
        slots += [geo.box("s", (2.4, 7, 8), (-15 - 6.25 * i, 216.0, 7), None, 0) for i in range(25)]
        for s in (-1, 1):
            slots += [geo.box("s", (14, 2.4, 12), (s * 216, 129 + 5.2 * i, 8), None, 0) for i in range(14)]
        for y0, n in ((61, 24), (86, 24)):
            slots += [geo.box("s", (3.0, 20.5, 6), (-28 - 6.2 * i, y0 - 6, 9), None, 0) for i in range(n)]
        slots += [
            geo.box("s", (21, 2.8, 6), (33, y, 9), None, 0)
            for y in (*[166 + 5.6 * i for i in range(8)], *[80 + 5.8 * i for i in range(9)])
        ]
    geo.cut(base, slots, m["case"] if deep else m["void"])
    return cover, base


# --- what is fixed to it ----------------------------------------------------------------


def feet(m, z=FLOOR + 0.4):
    out = []
    for x, y in FEET:
        turn = [math.radians(-90 + 90 * c + 22.5 * i) for c in range(4) for i in range(5)]
        a, b = geo.rrect(21, 21, 1.2, 4, x, y), [(x + 7.6 * math.cos(t), y + 7.6 * math.sin(t)) for t in turn]
        b2 = [(x + (p - x) * 0.86, y + (q - y) * 0.86) for p, q in b]
        out.append(geo.loft("foot", [geo.xy(a, z), geo.xy(b, 1.0), geo.xy(b2, 0.0)], m["rubber"], cap0=False))
    return out


def screw(m, x, z, y, r=2.7):
    """Phillips screw that looks to the rear."""
    out = [geo.cylinder("screw", r, y - 0.6, y + 1.5, "y", m["steel"], (x, z), 12)]
    for w, h in ((r * 1.25, 0.7), (0.7, r * 1.25)):
        out.append(geo.box("cross", (w, 0.1, h), (x, y + 1.5, z - h / 2), m["void"], 0))
    return out


FACE_Y = 222.0  # outer face of the rear plates


def plates(m, arts, cut=True):
    """Two dark plates with their slots, labels and screws."""
    out = {}
    for name, first, step, n in (("left", 185.0, 6.18, 21), ("right", -17.1, 6.23, 17)):
        ob = geo.prism("plate_" + name, fillet_loop(PLATES[name], 2.5, 3, -0.45), "y", FACE_Y - 1.2, FACE_Y, m["panel"])
        geo.bevel(ob, 0.3, 1)
        tools = [geo.box("s", (3.1, 8, 26), (first - step * i, FACE_Y, 72.3), None, 0) for i in range(n)]
        if name == "right":
            tools.append(geo.prism("s", geo.rrect(55.3, 17.4, 0.6, 2, DB25[0], DB25[1]), "y", 215, 230, None))
            tools.append(geo.prism("s", geo.rrect(31.6, 23.6, 4.6, 3, *INLET), "y", 215, 230, None))
            tools.append(geo.prism("s", geo.rrect(15.4, 33.4, 0.8, 2, *SWITCH), "y", 215, 230, None))
        geo.cut(ob, tools, m["panel"])
        out[name] = [ob]
    out["left"].append(print_(m, arts, "rating", 151.0, (122.5, FACE_Y + 0.06, 49.7), REAR))
    out["right"].append(print_(m, arts, "caution", 108.8, (-49.5, FACE_Y + 0.06, 48.5), REAR))
    for i, (x, z) in enumerate(SCREWS):
        out["left" if i < 2 else "right"] += screw(m, x, z, FACE_Y)
    return out


def inlet(m, y):
    """Mains inlet with its flange behind the plate; the earth blade is above the other two."""
    x, z = INLET
    w, h, k = 28.6, 20.6, 4.6

    def rim(e, yy):
        return geo.xz(geo.rrect(w - 2 * e, h - 2 * e, 4.2 - e, 3, x, z), yy)

    def well(yy):
        a, b = w / 2 - 2.6, h / 2 - 2.6
        out = []
        for p in rim(0, 0):
            sx, sz = math.copysign(1, p.x - x), math.copysign(1, p.z - z)
            t = math.atan2(abs(p.z - z) - (h / 2 - 4.2), abs(p.x - x) - (w / 2 - 4.2)) / (math.pi / 2)
            c = k if sz > 0 else 0.7
            out.append((x + sx * (a - c * t), z + sz * (b - c * (1 - t))))
        return geo.xz(out, yy)

    ob = geo.loft("inlet", [rim(0, y - 6), rim(0, y + 1.0), rim(0.5, y + 1.6), well(y + 1.6), well(y - 13)], m["dark"])
    out = [ob]
    for dx, dz in ((0.0, 2.4), (-6.8, -2.6), (6.8, -2.6)):
        out.append(geo.box("blade", (2.0, 11, 4.0), (x + dx, y - 7.4, z + dz - 2), m["steel"], 0.3, 1))
    return out


def rocker(m, arts, y):
    x, z = SWITCH
    f = [
        geo.xz(geo.rrect(14.8 - 2 * e, 32.8 - 2 * e, 0.8, 1, x, z), yy)
        for e, yy in ((0, y - 12), (0, y + 0.8), (1.6, y + 0.8), (1.6, y - 9))
    ]
    out = [geo.loft("frame", f, m["dark"])]
    # pressed at its upper half: on
    prof = [(y - 8, z - 14.3), (y + 5.4, z - 14.3), (y + 1.0, z), (y - 2.6, z + 14.3), (y - 8, z + 14.3)]
    key = geo.prism("rocker", prof, "x", x - 5.6, x + 5.6, m["dark"])
    geo.bevel(key, 0.5, 1)
    out.append(key)
    rect, _ = arts["rocker"]
    u0, v0, u1, v1 = rect
    mid = (v0 + v1) / 2
    a, b = geo.Vector((x, y + 5.4, z - 14.3)), geo.Vector((x, y + 1.0, z))
    c = geo.Vector((x, y - 2.6, z + 14.3))
    for p, q, r in ((a, b, (u0, v0, u1, mid)), (b, c, (u0, mid, u1, v1))):
        up = (q - p).normalized()
        n = up.cross(geo.Vector((-1, 0, 0))) * -1
        n = n if n.y > 0 else -n
        out.append(geo.decal("d_rocker", 10.4, (q - p).length * 0.93, (p + q) / 2 + n * 0.07, REAR, up, m["pf"], r))
    return out


def port(m, y):
    """The 25-way socket in its window, with the zinc plate that shows round it."""
    from machines.lisa import rear as lisa_rear

    x, z = DB25
    out = [geo.box("portplate", (56, 1, 18), (x, y - 1.8, z - 9), m["zinc"], 0)]
    for p in lisa_rear.db25({**m, "ivory": m["dark"]}, "dark"):
        out.append(geo.move(p, (x, y - 1.2, z + 0.6)))
    return out


def fronts(m, arts):
    out = [print_(m, arts, "apple", 16.5, (-173.0, 0.95, 51.8)), print_(m, arts, "badge", 45.0, (-141.4, 0.95, 51.8)),
           print_(m, arts, "ready", 16.2, (172.5, 0.95, 51.8))]  # fmt: skip
    lens = geo.box("ready", (6.0, 1.6, 3.2), (172.4, 1.0, 46.7), m["lens"], 0.3, 1)
    return [*out, lens]


def closed(m, arts):
    """All the closed ProFile shows, in its own frame."""
    cover, base = body(m)
    pl_ = plates(m, arts)
    parts = [
        cover,
        base,
        *pl_["left"],
        *pl_["right"],
        *port(m, FACE_Y),
        *inlet(m, FACE_Y),
        *rocker(m, arts, FACE_Y),
        *feet(m),
        *fronts(m, arts),
    ]
    return paint(parts, m, arts)


def far(m):
    """A dozen faces for the far model."""
    prof = [(0, 22), (0, 92), (6, 105), (20, 111.5), (222, 111.5), (223.8, 109), (223.8, 11), (38, 11), (5, 17.5)]
    ob = geo.prism("f", prof, "x", -HW + 5, HW - 5, m["case"])
    for v in ob.data.vertices:
        v.co.x *= 1 + (0.022 if 30 < v.co.z < 95 else 0.0)
    return [ob, geo.box("f", (400, 150, 11), (0, 122, 0), m["case"], 0)]
