"""Lisa 2 cabinet: two side shells, top cover, front panel, base with its feet. See lisa.sources.md.

Machine frame: x right, y from the foremost point of the front panel (0) to the back panel (388),
z up from the desk. The front leans back LEAN degrees; parts on it are drawn upright and laid over.
"""

import math

import geo
import pipeline as pl
from parts import mark

W, D, H = 475.0, 388.0, 350.0
HW = W / 2
SEAM = 217.0  # the top cover meets the side shells here
WALL = 2.5
LEAN = 3.6
FY, FZ, FH = 0.8, 109.0, 229.8  # the front panel's lower front edge and its height
RASTER = (200.0, 150.0)  # the station's 4:3 picture, as wide as on the lit unit in 840018020225/08
TUBE = (520.0, 7.0)  # radius of the glass and depth of its middle behind the face, fitted to the same photo


def materials(a):
    g = {"grain": a}
    return {
        "case": pl.material("case", "#cbc2aa", 0.56, normal=0.6, **g),
        "key": pl.material("key", "#857b69", 0.5, tex=f"{a}/lisa_keys.png"),
        "flat": pl.material("flat", "#ffffff", 0.5, tex=f"{a}/lisa_decals.png"),
        # a paint of its own: the far bake reads the ground under a print from the material
        "sheet": pl.material("sheet", "#a29d8c", 0.5),
        "steel": pl.material("steel", "#c9c6bc", 0.33, 0.85),
        "decal": pl.material("decal", "#ffffff", 0.42, tex=f"{a}/lisa_decals.png", blend=True),
        "screen": pl.material("screen", "#1c211f", 0.12),
        "tube": pl.material("tube", "#1d1f1f", 0.14),
        **{n: pl.material(n, "#777777", 0.5) for n in SWATCHED},
    }


SWATCHED = ("dark", "void", "white", "cover", "taupe", "pinhole", "ivory", "lamp", "led", "rubber",
            "grey", "pink", "brown", "olive", "brass", "shade")  # fmt: skip


def FX(px):
    """Pixel of the square-on Musee Bolo photo (1500 wide crop) -> mm from the centre."""
    return (px - 748.5) * 0.3306


def FV(py):
    """... -> mm up the front panel from its lower edge."""
    return (748 - py) * 0.3306


def lean(ob):
    return geo.move(ob, (0, FY, FZ), (-LEAN, 0, 0))


def on_front(x, v, w=0.0):
    c, s = math.cos(math.radians(LEAN)), math.sin(math.radians(LEAN))
    return (x, FY + v * s + w * c, FZ + v * c - w * s)


# --- side silhouette ------------------------------------------------------------

# corner (y, z), then for the edge that starts there: how far its bevel cuts in, how deep it is in x
SIDE = [
    ((18.8, 339.8), 8, 9), ((21.5, 346.5), 14, 14), ((27.5, 350.0), 20.5, 20.5),
    ((341.0, 325.2), 20.5, 20.5), ((381.0, 293.0), 6, 5), ((381.0, 0.6), 0.6, 0.6), ((168.0, 0.6), 19, 7),
    ((164.2, 58.0), 17.5, 7), ((162.6, 67.5), 14, 7), ((158.0, 74.8), 10, 7), ((150.0, 79.0), 5.5, 7),
    ((18.0, 102.4), 5, 7), ((12.4, 103.8), 5, 7), ((8.4, 106.4), 5, 7), ((6.0, 110.0), 5, 7), ((5.5, 115.0), 5, 7),
]  # fmt: skip


def inset(e, b, s):
    """How far an edge stands in from the silhouette, `s` mm in from the flank."""
    if e == b and e > 5.6:  # a true round
        return e - math.sqrt(max(0.0, e * e - max(0.0, e - s) ** 2))
    if s >= b:
        return 0.0
    return e * (1 - s / b) + 1.0 * max(0.0, 1 - s / 1.4)


def outline(s, more=0.0):
    """SIDE with every edge moved in; corners are where the moved edges cross."""
    n = len(SIDE)
    lines = []
    for i in range(n):
        (a, e, b), c = SIDE[i], SIDE[(i + 1) % n][0]
        dy, dz = c[0] - a[0], c[1] - a[1]
        ln = math.hypot(dy, dz)
        d = inset(e, b, s) + more
        ny, nz = dz / ln, -dy / ln  # clockwise in (y, z): this points inwards
        lines.append(((a[0] + ny * d, a[1] + nz * d), (dy / ln, dz / ln)))

    def cross(i, j):
        (p, u), (q, v) = lines[i], lines[j]
        det = u[0] * v[1] - u[1] * v[0]
        t = ((q[0] - p[0]) * v[1] - (q[1] - p[1]) * v[0]) / det
        return (p[0] + u[0] * t, p[1] + u[1] * t)

    # a short edge that has shrunk past nothing is dropped, or the outline would cross itself
    live = list(range(n))
    while True:
        at = {e: cross(live[k - 1], e) for k, e in enumerate(live)}
        run = {}
        for k, e in enumerate(live):
            b = at[live[(k + 1) % len(live)]]
            run[e] = (b[0] - at[e][0]) * lines[e][1][0] + (b[1] - at[e][1]) * lines[e][1][1]
        worst = min(live, key=run.get)
        if run[worst] > 0.2:
            break
        live.remove(worst)
    # the corners of dropped edges sit a hair before the next live one, so every outline has n points
    out = []
    for i in range(n):
        gone = 0
        while (i + gone) % n not in at:
            gone += 1
        nxt = (i + gone) % n
        w = lines[live[live.index(nxt) - 1]][1]
        out.append((at[nxt][0] - w[0] * 0.04 * gone, at[nxt][1] - w[1] * 0.04 * gone))
    return out


STATIONS = (0.0, 1.4, 2.8, 4.6, 7.0, 10.0, 14.5, 20.5)


def top_line(y):
    return 350.0 - (y - 27.5) * (350.0 - 325.2) / (341.0 - 27.5)


SLOPE = math.degrees(math.atan((350.0 - 325.2) / (341.0 - 27.5)))


def side(m, s):
    """One side shell (s = -1 left, 1 right), open towards the middle, with its 43 slots."""
    loops = [geo.yz(outline(t), s * (HW - t)) for t in STATIONS]
    ob = geo.loft("side", [*loops, geo.yz(outline(20.5), s * SEAM)], m["case"])
    inner = [geo.yz(outline(t, WALL), s * (HW - WALL - t)) for t in STATIONS]
    geo.cut(ob, [geo.loft("s", [*inner[:-1], geo.yz(outline(20.5, WALL), s * (SEAM - 4))], None)], m["case"])
    # mouths for the front and the back panel
    mouth = geo.prism("s", geo.rrect(457.4, 260, (0, 7, 7, 0), 4, 0, FH + 1.6 - 130), "y", -20, 12, None)
    geo.cut(ob, [lean(mouth)], m["case"])
    geo.cut(ob, [geo.box("s", (457.4, 42, 24), (0, 1, 86), None, 0)], m["case"])
    geo.cut(ob, [geo.prism("s", geo.rrect(460.6, 330, (0, 8, 8, 0), 4, 0, 285.4 - 165), "y", 370, 400, None)], m["case"])
    cuts = []
    for i in range(43):
        y = 47.2 + 6.6 * i
        b = geo.box("s", (12, 3.2, 45), (s * HW, 0, -45), None, 0)
        cuts.append(geo.move(b, (0, y, top_line(y) - 24.0), (-SLOPE, 0, 0)))
    geo.cut(ob, cuts, m["shade"])  # their walls lie in shadow in every photo
    return ob


def cover(m):
    """The top cover, one sheet of plastic from the lip over the front panel to the rear slope."""
    out = [(17.7, 340.6), (18.8, 341.5), (21.5, 346.5), (27.5, 350.0), (341.0, 325.2), (381.0, 293.0), (381.0, 284.6)]
    inn = [(378.5, 284.6), (378.5, 291.8), (340.1, 322.8), (28.0, 347.4), (23.4, 344.8), (21.0, 340.6)]
    ob = geo.prism("cover", out + inn, "x", -SEAM + 0.45, SEAM - 0.45, m["case"])
    geo.bevel(ob, 0.5, 2, 20)
    dy, dz = 40.0, -32.2
    a = -math.degrees(math.atan2(-dz, dy))
    cuts = []
    for i in range(70):
        b = geo.box("s", (3.0, 37, 14), (6.02 * (i - 34.5), 0, -7), None, 0)
        cuts.append(geo.move(b, (0, 341 + dy * 0.49, 325.2 + dz * 0.49), (a, 0, 0)))
    geo.cut(ob, cuts, m["case"])
    return ob


# --- front panel -----------------------------------------------------------------


def funnel(name, rings, mat, back=1.6, away=0.4, mid=None):
    """Thin-walled recess from loops of equal length; the same shape again, `away` further in, is its outside."""
    outer = []
    n = len(rings[0])
    for r in reversed(rings[1:]):
        c = sum((p for p in r), geo.Vector()) / n
        if mid is not None:
            c.x = mid
        outer.append([p + geo.Vector((math.copysign(back, p.x - c.x), away, math.copysign(back, p.z - c.z))) for p in r])
    return geo.loft(name, [*rings, *outer], mat, closed=False, cap0=False, cap1=False)


def dense(loop, step=26.0):
    """The loop with extra points on its long straight sides (the same count for loops of like shape)."""
    out = []
    n = len(loop)
    for i, p in enumerate(loop):
        q = loop[(i + 1) % n]
        out.append(p)
        k = 8 if (q - p).length > 6 * step else 4 if (q - p).length > 3 * step else 1
        out += [p.lerp(q, j / k) for j in range(1, k)]
    return out


def front(m, arts):
    c = m["case"]
    x0, x1 = FX(62.5), FX(1432)
    cx = (x0 + x1) / 2
    w = x1 - x0

    def ring(y, d=0.0):
        """Outline at depth y: small round on three sides, the long roll at the bottom."""
        t = 2.6 - math.sqrt(max(0, 2.6**2 - max(0, 2.6 - y) ** 2))
        b = 13 - math.sqrt(max(0, 169 - max(0, 13 - y) ** 2))
        lo, hi = b + d, FH - t - d
        return geo.xz(geo.rrect(w - 2 * t - 2 * d, hi - lo, 6.0 - min(d, 3), 4, cx, (lo + hi) / 2), y)

    slab = geo.loft("front", [ring(y) for y in (0, 0.25, 0.9, 2.2, 4.2, 7.5, 12, 17)], c)
    geo.cut(slab, [geo.loft("s", [ring(y, 2.7) for y in (2.7, 3.4, 5, 7.5, 12, 24)], None)], c)
    # screen mouth: hole in the slab, then the sloping walls as one moulding with a soft lip
    ox, oz, ow, oh = FX(501), FV(399), 766 * 0.3306, 582 * 0.3306
    ix, iz, iw, ih = FX(507.5), FV(384.5), 725 * 0.3306, 515 * 0.3306
    geo.cut(slab, [geo.prism("s", geo.rrect(ow + 2.4, oh + 2.4, 5.0, 5, ox, oz), "y", -5, 12, None)], c)
    rings = [
        geo.xz(geo.rrect(a_, b_, r, 5, x, z), y)
        for a_, b_, r, x, z, y in (
            (ow + 2.4, oh + 2.4, 5.0, ox, oz, 0), (ow + 0.9, oh + 0.9, 4.6, ox, oz, 0.35), (ow, oh, 4.2, ox, oz, 1.4),
            (iw + 1.0, ih + 1.4, 5.2, ix, iz, 27), (iw, ih, 5.0, ix, iz, 28.6), (iw, ih, 5.0, ix, iz, 31),
        )
    ]  # fmt: skip
    # the lip runs back to the glass: more points on the long sides, the last rings on the tube's own curve
    rings = [dense(r) for r in rings]
    for r, d in zip(rings[-3:], (-1.4, 0.0, 2.0), strict=True):
        for p in r:
            p.y = geo.tube_y(p.x - ix, p.z, iz, TUBE[1], TUBE[0]) + d
    # its quads twist: a thinner wall lets the outer skin through the visible one
    parts = [slab, funnel("mouth", rings, c, 3.4, 0.0)]
    # louvres: a blind groove the whole length, open behind it only where the photo shows black
    groove = []
    first = 84
    rows = [first, *[116 + 30.45 * i for i in range(10)]]
    for i, py in enumerate(rows):
        a, b = (FX(64), FX(1425)) if i == 0 else (FX(901), FX(1425))
        z = FV(py) - 1.15 + (0 if i == 0 else 0.9)
        groove.append(geo.box("s", (b - a, 14, 2.35), ((a + b) / 2, 0, z), None, 0))
        if i:
            groove.append(geo.box("s", (12, 14, 2.35), (FX(82), 0, FV(py) - 1.15), None, 0))
    geo.cut(slab, groove, c)
    # cut right through; strips behind close the blind stretches
    zt, zb = FV(74), FV(400)
    for p, q in ((56, 108), (890, 963), (1111, 1115), (1263, 1267), (1412, 1430)):
        parts.append(geo.box("rib", (FX(q) - FX(p), 1.6, zt - zb), ((FX(p) + FX(q)) / 2, 8.6, zb), m["shade"], 0))
    parts.append(geo.box("rib", (FX(964) - FX(56), 1.6, 5), ((FX(964) + FX(56)) / 2, 8.6, FV(84) - 2.5), m["shade"], 0))
    # diskette mouth: narrow funnel and the wide finger notch, one outline
    r0, r1, r2, r3 = FX(1087), FX(1385), FX(1295.5), 1.6
    zl, zh, zn, zt = FV(548), FV(520), FV(569), FV(500)
    out = [(r0, zl), (r2, zl), (r2, zn), (r1, zn), (r1, zt), (r2, zt), (r2, zh), (r0, zh)]
    out = rounded(out, (r3, r3, r3, 2.2, 2.2, 2.2, r3, r3), 3)
    a0, a1, a2 = FX(1094), FX(1379), FX(1298)
    inn = [(a0, FV(543)), (a2, FV(543)), (a2, FV(554)), (a1, FV(554)), (a1, FV(526)), (a2, FV(526)), (a2 - 0.01, FV(526)), (a0, FV(526))]
    inn = rounded(inn, (0.5, 0.5, 0.5, 0.5, 0.5, 0.003, 0.003, 0.5), 3)
    geo.cut(slab, [geo.prism("s", out, "y", -5, 12, None)], c)
    lip = [geo.xz(out, 0), geo.xz([(x + (q - x) * 0.12, z + (v - z) * 0.12) for (x, z), (q, v) in zip(out, inn, strict=True)], 0.8)]
    parts.append(funnel("slot", [*lip, geo.xz(inn, 7.5), geo.xz(inn, 9)], c, 1.2, mid=FX(1330)))
    # the badge: a silver rim pressed into the face, the colours just inside it
    import apple_art

    n, bx, bz = 21.2 / 0.854, FX(1337.5), FV(652)
    k = n / 1000
    for pts, sh, per in ((apple_art.BODY, (0, 5, 10), 3), (apple_art.LEAF, (0, 4), 3)):
        q = [(bx + (x - 495) * k, bz - (y - 493) * k) for x, y in apple_art.smooth(pts, sh, per)]
        mx, mz = sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q)
        g = 1.045 if len(pts) > 9 else 1.13
        rim = [(mx + (x - mx) * g, mz + (z - mz) * g) for x, z in q]
        ob = geo.loft("rim", [geo.xz(rim, 0.05), geo.xz(rim, -0.35), geo.xz(q, -0.55)], m["steel"], cap0=False, cap1=False)
        parts.append(ob)
    parts.append(mark(m, arts, "front", n, (bx + 0.005 * n, -0.6, bz - 0.007 * n)))
    # power-on light behind the last louvre
    parts.append(geo.box("led", (7.2, 5, 1.9), (FX(1369), 4.0, FV(390) + 0.0), m["led"], 0.3, 1))
    for p in parts:
        lean(p)
    return parts


def rounded(pts, rs, seg):
    """Round each corner of a polygon that has right angles; always seg+1 points a corner."""
    out = []
    n = len(pts)
    for i in range(n):
        p, a, b = (geo.Vector(q) for q in (pts[i], pts[i - 1], pts[(i + 1) % n]))
        u, v = (a - p).normalized(), (b - p).normalized()
        r = rs[i]
        for j in range(seg + 1):
            t = math.pi / 2 * j / seg
            q = p + u * r * (1 - math.sin(t)) + v * r * (1 - math.cos(t))
            out.append((q.x, q.y))
    return out


def picture(m):
    """The tube, leaning with the front; the picture lies on the curved glass itself."""
    ix, iz = FX(507.5), FV(384.5)
    glass, edge = geo.crt_face(252, 182, TUBE[0], TUBE[1], iz, RASTER, m["screen"], m["tube"], 12)
    for p in (glass, edge):
        geo.move(p, (ix, 0, 0))
        lean(p)
    return glass, edge


# --- base ----------------------------------------------------------------------------

UNDER = ((20.5, 104.0), (150.0, 79.8))  # the plate under the front, in (y, z)


def under(x, t, off=0.0):
    """Point on the underside, `t` mm back from its front edge, `off` below it."""
    (a, b), (c, d) = UNDER
    ln = math.hypot(c - a, d - b)
    u, v = (c - a) / ln, (d - b) / ln
    t -= 6  # places were read from the edge of the side shells
    return (x, a + u * t + v * off, b + v * t - u * off)


def base(m, arts):
    c, d = m["case"], m["dark"]
    parts = []
    # one bent plate: under the front, round the bend, down to the desk
    out = [UNDER[0], UNDER[1], (158.0, 76.6), (164.4, 70.0), (166.0, 62.0), (171.0, 2.0)]
    inn = [(173.5, 2.0), (168.5, 62.0), (166.6, 71.4), (159.4, 78.8), (150.6, 82.3), (20.9, 106.4)]
    plate = geo.prism("base", out + inn, "x", -SEAM + 0.5, SEAM - 0.5, c)
    geo.bevel(plate, 0.4, 1, 40)
    u, v = under(0, 1), under(0, 0)
    way = tuple(p - q for p, q in zip(u, v, strict=True))
    ang = math.degrees(math.atan2(way[2], way[1]))

    def below(ob, x, t, off=0.0):
        """Lay an object built on z=0 facing down onto the underside."""
        return geo.move(ob, under(x, t, off), (ang, 0, 0))

    # finger pads that release the panel
    for x in (-61.0, 107.0):
        geo.cut(plate, [below(geo.box("s", (23, 24, 20), (0, 0, -10), None, 0.8, 1), x, 13)], c)
        pad = geo.prism("pad", [*[(9.6 * math.cos(math.pi * i / 10), -9.6 * math.sin(math.pi * i / 10)) for i in range(11)], (-9.6, 5), (9.6, 5)],
                        "z", -1.2, 5, c, 1.0, 2)  # fmt: skip
        parts += [below(pad, x, 19), below(geo.box("padbase", (30, 17, 1.6), (0, 0, 2.7), c, 0.3, 1), x, 16)]
    # two rows of air slots, screws in their sloped channels
    slots = [below(geo.box("s", (3.3, 32, 12), (0, 0, -6), None, 0), -168 + 7.5 * i, t)
             for i in range(28) for t in (62, 98) if i < 12 or t > 70]  # fmt: skip
    geo.cut(plate, slots, c)
    for x, t in ((-184, 46), (-57, 38), (57, 46), (184, 38)):
        geo.cut(plate, [below(geo.box("s", (9.6, 26, 3), (0, 0, -1.6), None, 1.0, 1), x, t - 9)], c)
        parts.append(below(geo.cylinder("screw", 4.0, -1.0, 1.6, "z", m["steel"], (0, 0), 14, 0.7), x, t))
        parts += [below(geo.box("cross", sz, (0, 0, -1.12), d, 0), x, t) for sz in ((4.4, 1.0, 0.3), (1.0, 4.4, 0.3))]
    back = tuple(way)
    rect, asp = arts["rating"]
    parts.append(geo.decal("d_rating", 74, 74 / asp, under(125, 73, 0.15), back, (1, 0, 0), m["decal"], rect))
    rect, asp = arts["serial"]
    fwd = tuple(-q for q in way)
    parts.append(geo.decal("d_serial", 69, 69 / asp, under(-124, 30, 0.15), (1, 0, 0), fwd, m["decal"], rect))
    parts += jack(m, plate)
    parts.append(plate)
    floor = geo.box("floorplate", (2 * SEAM - 1, 205, 1.6), (0, 275, 1.4), m["steel"], 0)
    parts.append(floor)
    for s in (-1, 1):
        parts += foot(m, s)
        parts += [geo.cylinder("pad", 8, 0, 2.2, "z", m["rubber"], (s * 200, y), 16, 0.4) for y in (190, 355)]
    return parts


def jack(m, plate):
    """On-off button and the phone-plug socket for the keyboard, left of the right foot."""
    c, d = m["case"], m["dark"]
    x, face = 161.0, lambda z: 171.0 - (z - 2) * 5 / 60
    geo.cut(plate, [geo.box("s", (15.8, 12, 15.8), (162.4, face(42), 34.6), None, 1.0, 2)], c)
    btn = geo.box("btn", (14.6, 9, 14.4), (162.4, face(42) + 3.4, 35.3), m["lamp"], 1.0, 3)
    # the tray that takes the plug's body, and the deeper square with the socket
    geo.cut(plate, [geo.box("s", (39, 14, 17.6), (149.8, face(21), 12.4), None, 1.2, 2)], c)
    geo.cut(plate, [geo.box("s", (17.2, 12, 14.6), (160.4, face(21) + 1, 13.8), None, 0.6, 1)], c)
    well = geo.box("well", (19, 2, 17), (160.4, face(21) + 6.2, 12.4), c, 0.2, 1)
    nut = geo.cylinder("nut", 5.4, face(21) + 1.2, face(21) + 5.8, "y", m["steel"], (x, 21.2), 22, 0.8)
    hole = geo.cylinder("bore", 3.5, face(21) + 1.0, face(21) + 1.6, "y", m["void"], (x, 21.2), 16)
    floor = geo.box("tray", (42, 1.4, 20), (149.8, face(21) + 3.3, 11.2), c, 0.1, 1)
    geo.cut(floor, [geo.box("s", (17.2, 12, 14.6), (160.4, face(21) + 1, 13.8), None, 0)], c)
    back = geo.box("fill_button", (22, 2, 22), (162.4, face(42) + 9, 31), d, 0)
    return [btn, well, nut, hole, floor, back]


def foot(m, s):
    """Bent strap: upright on the base, toe forward. The bevel is wide outside and narrow inside."""
    x0 = 172.0

    def prof(i):
        """Side view, moved in by i on the upper and front faces."""
        t = [(70.0 + i * 0.7, 1.2), (70.0 + i * 0.7, 13.0 - i * 0.8), (74.0 + i, 16.8 - i)]
        t.append((138.0 + i, 30.6 - i))
        a, r = (138.0 + i, 30.6 - i), 13.0
        for j in range(1, 6):
            q = math.radians(-78 + 78 * j / 5)
            t.append((a[0] + r * (math.cos(q) - math.cos(math.radians(-78))), a[1] + r * (math.sin(q) - math.sin(math.radians(-78)))))
        t += [(t[-1][0] + 4.5, 84.0), (176.0, 80.0), (176.0, 1.2)]
        return t

    loops = [(0.0, 3.6), (0.4, 3.1), (4.0, 0.3), (5.0, 0.0), (47.0, 0.0), (49.0, 0.35), (58.6, 5.4), (59.0, 6.1)]
    ob = geo.loft("foot", [geo.yz(prof(i), x0 + x) for x, i in loops], m["case"])
    for v in ob.data.vertices:  # the toe is 40 mm wide, the upright 59
        t = min(1.0, max(0.0, (150.0 - v.co.y) / 80.0))
        v.co.x = x0 + (v.co.x - x0) * (1 - 0.32 * t) + 4 * t
        near = max(0.0, 1 - (v.co.y - 70.0) / 5.0)  # the two front corners in plan
        if near > 0:
            mid = x0 + 24
            edge = abs(v.co.x - mid) - 15
            if edge > 0:
                v.co.y += near * edge * edge / 6
        v.co.x *= s
    if s < 0:
        ob.data.flip_normals()
    geo.shade(ob)
    pad = geo.box("pad", (26, 14, 1.4), (s * (x0 + 24), 84, 0), m["rubber"], 0.3, 1)
    return [ob, pad]


def core(m):
    """Stand-ins that keep the slots black until the insides are made."""
    prof = [(34, 106.4), (34, 114), (50, 114), (64, 333), (338, 319), (366, 294), (366, 12), (180, 12), (174, 70), (166, 78), (150, 85)]
    a = geo.prism("fill_core", prof, "x", -231, 231, m["void"])
    b = geo.box("fill_drive", (108, 40, 34), (166, 32, FZ + FV(552)), m["void"], 0)
    geo.cut(b, [geo.box("s", (104, 60, 30), (166, 20, FZ + FV(552) + 2), None, 0)], m["void"])  # the slot is simply open, 50 mm deep
    # behind the louvres: the photo shows only darkness there
    v = geo.box("fill_louvre", (FX(1440) - FX(940), 1.5, FV(70) - FV(410)), ((FX(1440) + FX(940)) / 2, 21, FV(410)), m["void"], 0)
    ends = [geo.box("fill_vent", (3, 30, 62), (x, 52, 270), m["void"], 0) for x in (-230, 230)]
    return [a, lean(geo.move(b, (0, 0, -FZ))), lean(v), *ends]


def cabinet(m, arts):
    """(fixed parts, front panel, top cover, glass)"""
    glass, edge = picture(m)
    fixed = [side(m, -1), side(m, 1), *base(m, arts), *core(m), edge]
    return fixed, front(m, arts), [cover(m)], glass
