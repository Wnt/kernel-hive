"""Case of the Power Macintosh 9500 without its rear panel: cover sheet, front moulding, bezels, CD tray, base tray, feet.
Own frame: x = 0 the middle, y = 0 the flat sides of the bezels (they bow out to y = -6), z = 0 the desk.

The case is the Quadra 800's, 70 mm taller: the same flanks, bulges, louvres, top with its crescent of holes, base and feet, which are
imported and stretched over z = 200, where they are plain sheet. Sizes and grades: sources.md."""

import math

import geo
from commodore_live import named
from machines.quadra800 import case as q8
from machines.shared.apple_live import lamp
from machines.dim8100.live import tray as cd_tray
from machines.pm9500.art import OPEN, PLATE
from machines.quadra800.case import BD, BOW, BUMPS, BW, BX, HW, slab, slope, STRIP, wave, Y1, Z0
from parts import mark

try:
    import bmesh
    import bpy
except ImportError:
    bmesh = bpy = None

GROW = 70.0
BULGE, CROWN = 8.0, 148.0  # how far the bulges stand out and how high they reach; the Quadra's drawing has 14 and 139
ROUND, RIM = 34.0, 0.75  # their half width, and the share of it where the round back turns into the hollow rim
Z1 = q8.Z1 + GROW
X0, X1 = BX - BW, BX + BW  # sides of the bezels
CD, FD, BL, LOW = (380.2, 430.0), (329.2, 379.3), (277.8, 328.3), (Z0, 276.9)
CDZ = (CD[0] + 15.2, CD[0] + 33.7)  # lower and upper edge of the opening before the CD tray
TRAY = (
    X0 + 85.5,
    129.0,
    CD[0] + 16.2,
    CD[0] + 32.9,
    6.0,
)  # tray's front: middle, width, lower and upper edge, y of its face
EJECT, CLIP = (X0 + 140.0, CD[0] + 9.2), (X0 + 125.2, CD[0] + 9.2)
FDS, FDCLIP = (19.2, 27.8), (X0 + 109.0, FD[0] + 13.1)
LED, BUTTON = (82.0, 66.6), (82.0, 43.3)
PLATE_TOP, APPLE_Z, PPC_Z = 53.4, 65.4, 255.6


def taller(*obs):
    """Quadra 800 sheet and mouldings, stretched to the height of the 9500."""
    for ob in obs:
        for v in ob.data.vertices:
            if v.co.z > 200.0:
                v.co.z += GROW
        ob.data.update()
    return list(obs)


def dome(y, z):
    """Depth of the bulges over the feet: a round back, half a ball at its top, that runs out into the sheet through a hollow rounding.
    The light in the studio photo from the side falls evenly over the back and turns within about 9 mm at its rims."""
    r = min(math.hypot(y - c, max(0.0, z - (CROWN - ROUND))) for c in BUMPS) / ROUND
    if r >= 1:
        return 0.0
    return BULGE * ((1 - r) ** 2 / (1 - RIM) if r > RIM else 1 - r * r / RIM)


def lip(k):
    """Rim of the base tray, which follows the bulges with the same net as the sheet over it; its section is the Quadra's."""
    ys = merged({16.4, Y1, *(c + ROUND * t / 11 for c in BUMPS for t in range(-11, 12))}, 0.3)

    def lp(z, inset, end=0.0):
        r = [(HW + dome(y, 40) - inset, min(max(y, 16.4 + end), Y1 - end)) for y in ys]
        return geo.xy(r + [(-x, y) for x, y in reversed(r)], z)

    way = (
        (Z0, 0.9),
        (17.4, 0.1),
        (17.7, 0.7),
        (18.2, 0.7),
        (18.5, 0.1),
        (20.0, 0.1),
        (20.3, 0.5),
        (20.3, 3.0, 2.6),
        (Z0 + 3, 3.4, 2.6),
    )
    return geo.loft("tray", [lp(*w) for w in way], k)


def merged(values, gap):
    """Sorted, without those that come closer than `gap` to one before them."""
    out = []
    for v in sorted(values):
        if not out or v - out[-1] > gap:
            out.append(v)
    return out


def side(m, s):
    """One flank of the cover with its nine rows of 27 louvres: the Quadra's sheet with a net fine enough for the round tops. Heights over
    200 are the Quadra's, as `taller` expects them."""
    cols, rows = q8.louvres()
    edges = [v for c in cols for v in c]
    fine = [c + ROUND * t / 11 for c in BUMPS for t in range(-11, 12)]
    ys = merged({q8.Y0, Y1, *edges, *(v for v in fine if min(abs(v - e) for e in edges) > 1.0)}, 0.3)
    low, top = rows[-1][1], CROWN - ROUND
    zs = [20.4, *(v for r in rows for v in r), (low + top) / 2]
    zs += [top + ROUND * t / 12 for t in range(13)] + [q8.Z1 - 4.0]
    row = {round(a, 3) for a, _b in rows}
    bm = bmesh.new()
    vs = [[bm.verts.new((s * (HW + dome(y, z)), y, z)) for y in ys] for z in zs]
    for i in range(len(zs) - 1):
        for j in range(len(ys) - 1):
            mid = (ys[j] + ys[j + 1]) / 2
            if round(zs[i], 3) in row and any(a < mid < b for a, b in cols):
                continue
            q = (vs[i][j], vs[i][j + 1], vs[i + 1][j + 1], vs[i + 1][j])
            if zs[i] < top or min(abs(c - mid) for c in BUMPS) > ROUND:
                tris = (q,)
            elif mid < min(BUMPS, key=lambda c: abs(c - mid)):  # in the round tops the diagonals run along the rim
                tris = ((q[0], q[1], q[2]), (q[0], q[2], q[3]))
            else:
                tris = ((q[0], q[1], q[3]), (q[1], q[2], q[3]))
            for t in tris:
                bm.faces.new(t if s > 0 else t[::-1])
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    # the plain sheet becomes large faces; what is bent, and all that touches it, keeps its net: a large face would carry the light away
    plain = [e for e in bm.edges if all(abs(abs(v.co.x) - HW) < 1e-6 for f in e.link_faces for v in f.verts)]
    corners = [v for v in bm.verts if all(abs(abs(w.co.x) - HW) < 1e-6 for f in v.link_faces for w in f.verts)]
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(0.4), verts=corners, edges=plain)

    def normal(p):
        dy, dz = slope(dome, p.y, p.z)
        return geo.Vector((s, -dy, -dz))

    return q8.sheet(bm, "coverside", m["cover"], normal)


def on_bow(name, art, w, h, cx, cz, mat, lift=0.09, nu=10):
    """Print that follows the bow of the front."""

    def at(u, v):
        x = cx + u * w
        return (x, -BOW * wave(x) - lift, cz + v * h)

    return geo.wrap_decal(name, at, mat, art, nu, 1)


# --- bezels --------------------------------------------------------------------------------------


def scoop(cx, half, z, deep, inner, n=24):
    """Cutter of the thumb hollow under a slot: `deep` at the bowed face, still `inner` deep where the slot ends."""
    xs = [cx - half + 2 * half * i / n for i in range(n + 1)]

    def lp(t, d):  # t: 0 the face, 1 the back
        def y(x):
            return (1 - t) * -BOW * wave(x) + t * 6.0

        low = [geo.Vector((x, y(x), z - 0.02 - d * (0.5 * (1 + math.cos(math.pi * (x - cx) / half))))) for x in xs]
        return low + [geo.Vector((x, y(x), z + 1.5)) for x in reversed(xs)]

    steps = (-0.3, 0, 0.2, 0.4, 0.6, 0.8, 1.06)  # small steps: long twisted faces would catch the light
    ob = geo.loft("c", [lp(t, deep + (inner - deep) * t) for t in steps], None)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm, faces=bm.faces)  # its twisted faces have to mean the same to both sides of the cut
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def cd_bezel(m, arts):
    k = m["case"]
    ob = slab("bezel", X0, X1, *CD, 0, 6.0, k, flat=True)
    a, b, (z0, z1) = X0 + 18.0, X0 + 153.0, CDZ
    wide = geo.hull("c", [(a - 13, -9, z0), (b + 9.5, -9, z0), (b + 9.5, -9, z1 + 3.6), (a - 13, -9, z1 + 3.6)],
                    [(a, 6.2, z0), (b, 6.2, z0), (b, 6.2, z1), (a, 6.2, z1)], None)  # fmt: skip
    geo.cut(
        ob, [scoop(X0 + 77, 53, z0, 5.0, 1.0)], k
    )  # before the slot: the other way round scraps of the face stay behind
    geo.cut(ob, [wide], k)
    geo.cut(ob, [geo.cylinder("c", 1.15, -9, 9, "y", None, CLIP, 14)], m["void"])
    x, z = EJECT
    geo.cut(ob, [geo.prism("c", geo.rrect(14.2, 5.2, 2.55, 5, x, z), "y", -9, 9, None)], m["gap"])
    y = -BOW * wave(x)
    key = [
        geo.xz(geo.rrect(13.4 - s, 4.4 - s, 2.15 - s / 2, 5, x, z), y + d)
        for s, d in ((0, 4.6), (0, 0.1), (0.4, -0.5), (1.4, -0.7))
    ]
    p = [ob, geo.loft("ejectkey", key, m["button"])]
    p.append(
        on_bow(
            "d_eject", arts["ejectmark"][0], 5.0, 5.0 / arts["ejectmark"][1], X0 + 153.0, CD[0] + 9.3, m["decal"], nu=2
        )
    )
    # the drive's own front, seen as a narrow frame round the tray, and the dark throat behind it
    cx, w, t0, t1, y = TRAY
    frame = geo.box("fill_frame", (b - a + 5, 2.0, z1 - z0 + 5), ((a + b) / 2, y + 0.9, z0 - 2.5), m["traylip"], 0)
    geo.cut(frame, [geo.box("c", (w + 1.4, 9, t1 - t0 + 1.2), (cx, y, t0 - 0.6), None, 0)], m["gap"])
    ring = [
        (cx - w / 2 - 0.7, t0 - 0.6),
        (cx + w / 2 + 0.7, t0 - 0.6),
        (cx + w / 2 + 0.7, t1 + 0.6),
        (cx - w / 2 - 0.7, t1 + 0.6),
    ]
    throat = geo.loft("fill_collar", [geo.xz(ring, q) for q in (y + 1.8, y + 13.6)], m["well"], False, False)
    lip = geo.box("traylip", (w, 4.0, t1 - t0), (cx, y + 2.0, t0), m["traylip"], 0.6, 2)
    goes, stays = cd_tray(m, y + 4.0, t0 - 0.4)
    for o in (*goes, *stays):
        geo.move(o, (cx, 0, 0))
    return [*p, frame, throat, lip, *goes, *stays]


def bezels(m, arts):
    k = m["case"]
    fd = slab("bezel", X0, X1, *FD, 0, 6.0, k, flat=True)
    z = FD[0]
    geo.cut(fd, [scoop(X0 + 83, 44, z + FDS[0], 7.8, 2.6)], k)
    geo.cut(fd, [q8.funnel(X0 + 35.6, X0 + 128.6, z + FDS[0], z + FDS[1], 20.0)], k)
    geo.cut(fd, [geo.cylinder("c", 1.15, -9, 9, "y", None, FDCLIP, 14)], m["void"])
    low = slab("bezel", X0, X1, *LOW, 0, 6.0, k)
    p = [*cd_bezel(m, arts), fd, slab("bezel", X0, X1, *BL, 0, 6.0, k), low, *badge(m, arts, low)]
    for z1 in (FD[0], BL[0], CD[0]):  # dark depth of the seams between the bezels
        p.append(
            geo.wrap_decal(
                "seamdark",
                lambda u, v, z=z1: (BX + u * 164, 2.4 - BOW * wave(BX + u * 164), z - 0.45 + v * 1.7),
                m["plate"],
                arts["k_dark"][0],
                14,
                1,
            )
        )
    for x, z in (CLIP, FDCLIP):
        p.append(geo.box("clipdark", (4, 0.5, 4), (x, 6.9, z - 2), m["void"], 0))
    p.append(geo.box("fdface", (100, 0.5, 18), (X0 + 82, 6.6, FD[0] + FDS[0] - 6), m["black"], 0))
    return p


def plate_outline(inset=0.0, n=12):
    """Opening of the badge: straight above and at its sides, bowed downwards below."""
    w, side, mid = OPEN
    r, hw = 1.7 - inset, w / 2 - inset
    low = [(hw * (1 - 2 * i / n), -(side + (mid - side) * (1 - (1 - 2 * i / n) ** 2)) + inset) for i in range(n + 1)]
    pts = [
        (-hw, -inset - r),
        (-hw + r * 0.3, -inset - r * 0.3),
        (-hw + r, -inset),
        *((hw * t, -inset) for t in (-0.6, -0.3, 0, 0.3, 0.6)),
        (hw - r, -inset),
        (hw - r * 0.3, -inset - r * 0.3),
        (hw, -inset - r),
    ]
    corner = lambda q: (q[0], q[1] + r)  # noqa: E731
    low = [
        corner(low[0]),
        (low[0][0] - r * 0.3, low[0][1] + r * 0.25),
        *low[1:-1],
        (low[-1][0] + r * 0.3, low[-1][1] + r * 0.25),
        corner(low[-1]),
    ]
    return [(BX + x, PLATE_TOP + z) for x, z in [*pts, *low][::-1]]


def badge(m, arts, front):
    """The plate sunk in the front, the apple over it, the PowerPC mark high above."""

    def ring(d, inset=0.0):
        return [(x, d - BOW * wave(x), z) for x, z in plate_outline(inset)]

    lp = [[geo.Vector(q) for q in ring(*a)] for a in ((-4.0,), (0.0,), (1.6,))]
    geo.cut(front, [geo.loft("c", lp, None)], m["case"])
    p = [on_bow("p_badge", arts["badge"][0], *PLATE, BX, PLATE_TOP + 0.5 - PLATE[1] / 2, m["plate"], -0.85, 12)]
    w, d = arts["powerpc"][1], 6.6
    p.append(on_bow("d_powerpc", arts["powerpc"][0], w * d, d, BX - 1.4, PPC_Z, m["decal"]))
    p.append(on_bow("d_apple", arts["apple"][0], 10.7, 10.7, BX + 0.2, APPLE_Z, m["decal"], nu=4))
    return p


# --- front moulding ------------------------------------------------------------------------------


def front(m, arts):
    """Moulding that carries the bezels, with the lamp and the power button in its right strip."""
    k, p, n = m["case"], [], 10
    xs = [-HW] + [BX - 61 + 122 * i / n for i in range(n + 1)] + [HW]
    zc, high = (Z0 + Z1) / 2, Z1 - Z0

    def y(x):
        return STRIP - BOW * wave(x)

    pts = [(x, y(x)) for x in xs] + [(HW, STRIP + 3)] + [(x, y(x) + 3) for x in reversed(xs[:-1])]
    ob = geo.prism("front", pts, "z", Z0, Z1, k)
    geo.bevel(ob, 1.6, 2, 40)
    holes = [((X0 + 6, X0 + 161), (CD[0] + 6, CD[1] - 8)), ((X0 + 22, X0 + 142), (FD[0] + 8, FD[1] - 8))]
    geo.cut(ob, [geo.box("c", (b - a, 30, d - c), ((a + b) / 2, 5, c), None, 0) for (a, b), (c, d) in holes], k)
    geo.cut(ob, [geo.cylinder("c", 1.6, 0, 16, "y", None, LED, 16)], m["gap"])
    geo.cut(ob, [geo.cylinder("c", 4.8, 0, 16, "y", None, BUTTON, 56)], m["gap"])
    p.append(ob)
    rim = [geo.xz(geo.rrect(w, h, r, 2, 0, zc), yy) for w, h, r, yy in
           ((196, high, 2.0, STRIP + 2), (196, high, 2.0, 15.2), (190, high - 6, 1.0, 15.2), (190, high - 6, 1.0, STRIP + 2))]  # fmt: skip
    p.append(geo.loft("frontrim", rim, k, False, False, True))
    p.append(
        geo.loft(
            "seam", [geo.xz(geo.rrect(195, high - 1, 2.0, 2, 0, zc), yy) for yy in (14.8, 17.6)], m["gap"], False, False
        )
    )
    p.append(geo.cylinder("led", 1.45, STRIP + 0.6, STRIP + 4, "y", m["ledoff"], LED, 14, 0.3))
    x, z = BUTTON

    def around(r, d):
        return geo.xz(
            [(x + r * math.cos(i * math.pi / 28), z + r * math.sin(i * math.pi / 28)) for i in range(56)], STRIP + d
        )

    p.append(
        geo.loft(
            "ring",
            [around(r, d) for r, d in ((5.7, 0.06), (5.4, -0.35), (5.0, -0.35), (4.6, 0.7), (4.6, 5))],
            k,
            False,
            False,
        )
    )
    key = [around(r, d) for r, d in ((3.9, 5), (3.9, 0.1), (3.5, -0.35))]
    p.append(geo.loft("powerkey", key, m["button"]))
    p.append(mark(m, arts, "powermark", 4.6, (x, STRIP - 0.41, z)))
    p[-1].name = "d_powerkey"
    return p


# --- cover and base ------------------------------------------------------------------------------


def cover(m, arts):
    """Everything that comes away with the cover."""
    t = m["sheet"]
    p = [*taller(side(m, -1), side(m, 1), q8.top(m)), *bezels(m, arts), *front(m, arts)]
    liner = geo.box("liner", (192, 0.8, 338 + GROW), (0, 16.0, 20.4), t, 0)
    tools = [geo.box("c", (b - a, 8, d - c), ((a + b) / 2, 16, c), None, 0) for (a, b), (c, d) in
             (((X0 + 5, X0 + 162), (CD[0] - 3, CD[1] - 5)), ((X0 + 26, X0 + 139), (FD[0] - 6, FD[1] - 18)))]  # fmt: skip
    tools += [geo.cylinder("c", 6.5, 10, 20, "y", None, q, 16) for q in (LED, BUTTON)]
    geo.cut(liner, tools, t)
    p.append(liner)
    for q in (-1, 1):  # dark stand-ins close behind the louvres and the holes
        p.append(geo.box("fill_louvre", (0.6, 338, 60), (q * (HW - 1.6), 195, 27.5), m["void"], 0))
        for c in BUMPS:
            ys = [
                c + ROUND * t / 11 for t in range(-11, 12)
            ]  # so close that no daylight comes in by one slot and out by the next
            pts = [(q * (HW - 2), ys[0]), *((q * (HW + dome(y, 40) - 0.25), y) for y in ys), (q * (HW - 2), ys[-1])]
            p.append(geo.prism("fill_bulge", pts, "z", 21.0, 88.0, m["void"]))
        f = geo.box(
            "flange", (9.4, 0.8, 336 + GROW), (q * 92.2, Y1 - 1.2, 21), t, 0
        )  # folded rear flange with its screw holes
        geo.cut(f, [geo.cylinder("c", 3, 360, 380, "y", None, (q * 93.6, z), 8) for z in (32, 228, 411)], t)
        p.append(f)
    p.append(geo.box("fill_holes", (122, 92, 0.6), (q8.DISH[0], 298, Z1 - 4.6), m["void"], 0))
    p.append(geo.box("flange", (172, 0.8, 10), (0, Y1 - 1.2, Z1 - 11.2), t, 0))
    return p


def base(m, arts):
    """The Quadra's plastic tray with its feet; what stands behind the slots of its bezels is not wanted here."""
    out = [lip(m["case"])]
    for o in q8.base(m, arts):
        if o.name.startswith(("fill_", "tray")):
            bpy.data.objects.remove(o)
            continue
        if max(abs(v.co.x) for v in o.data.vertices) > HW:  # feet and their print: 73 mm across
            mid = [sum(v.co[i] for v in o.data.vertices) / len(o.data.vertices) for i in (0, 1)]
            for v in o.data.vertices:
                v.co.x, v.co.y = (q + (p - q) * 1.045 for p, q in zip(v.co.xy, mid, strict=True))
                v.co.x -= math.copysign(BD - BULGE, mid[0])
        out.append(o)
    out.append(geo.box("fill_fd", (125, 1, 40), (BX, 19, FD[0] + 5), m["void"], 0))
    return out


def controls(parts, at):
    """Lamp, tray and buttons of the placed computer."""
    x, y, z = at

    def button(names, press, **more):
        obs = named(parts, *names)
        return {"of": "system", "parts": obs, "at": lamp("system", obs, "")["at"], "press": press, **more}

    return {
        "lamp_power": lamp("system", named(parts, "led"), "#6be03a"),
        "tray_cd": {"of": "system", "parts": named(parts, "traylip", "fill_tray"), "at": (x + TRAY[0], y + TRAY[4] + 2, z + (TRAY[2] + TRAY[3]) / 2),
                    "name": "Tray of the CD-ROM drive", "open": {"move": (0, -126, 0), "time": 1.6}},
        "button_cd": button(("ejectkey",), (0, 1.2, 0), name="Eject button of the CD-ROM drive", works="tray_cd"),
        "button_power": button(("powerkey", "d_powerkey"), (0, 1.6, 0), name="Power button"),
    }  # fmt: skip


__all__ = ["CD", "Z1", "base", "controls", "cover"]
