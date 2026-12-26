"""HP Visualize B160L that opens: the inner tray slides out of its case and comes apart down to the backplane.

Case, front, rear and ports are the closed model's own pieces (b160l_case.py, b160l_rear.py).  Order of removal: labels
on the storage tray's cover and the service manual (massa/ref/hp-visualize-b160l/b1xx-service.pdf).

SCALED     chassis, power supply, fans: hBn5U5xAd3Y 12m55s, 13m10s, 13m20s; P79zeH299dA 00m05s, 02m50s; c21, c85, c90
ESTIMATED  sheet thickness, everything below the main board, the hidden sides of the power supply
"""

import math

import bits
import bpy
import geo
import openable as op
import pipeline as pl
from commodore import swatch
from inside import cable, plated
from machines import b160l_inside_board as bd
from machines import b160l_inside_drives as dr
from machines import b160l_layout as lay

AT = (-40, 120, 0)
STEPS = (
    "Loosen the four thumbscrews",
    "Slide the case off the main tray",
    "Take the cover off the storage tray",
    "Unplug the drive cables",
    "Take out the drives",
    "Lift out the storage tray",
    "Pull out the retainers",
    "Slide out the system board",
    "Pull the memory, the cache and the heat sink",
    "Take out the fans and the speaker",
    "Remove the power supply and the backplane",
)


def materials(base, a):
    return base | {
        "boards": pl.material("boards", "#ffffff", 0.44, tex=f"{a}/b160l_boards.png"),
        "bits": pl.material("bits", "#ffffff", 0.5, tex=f"{a}/b160l_inside.png"),
        "zinc": pl.material("zinc", "#c3c9cd", 0.36, 0.72, tex=f"{a}/b160l_zinc.png"),
    }


def bare(obs, m, names=("plate", "tub", "bay", "bayside")):
    """Painted on the outside only: faces that look into the machine are plated metal (c90)."""
    for ob in obs:
        if ob.name.split(".")[0] not in names:
            continue
        ob.data.materials.append(m["zinc"])
        i = len(ob.data.materials) - 1
        for f in ob.data.polygons:
            if f.normal.y < -0.5:
                f.material_index = i
    return plated(obs, m)


def base(m, uv, rects, plate):
    z = m["zinc"]
    y0, y1 = -198.0, 223.6
    x0, x1 = -214.0, 196.8
    floor = geo.prism("floor", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], "z", 8.0, lay.ZF, z)
    holes = [
        geo.cylinder("c", 12, 0, 20, "z", None, (-46 + 33 * i, -150 + 33 * j), 14) for i in range(7) for j in range(10)
    ]
    geo.cut(floor, holes)
    p = [floor]
    p.append(geo.box("lip", (1.0, y1 - y0, 4.4), (x1 + 0.5, (y0 + y1) / 2, 8.0), z, 0))
    p.append(geo.box("lip", (1.0, y1 - y0, 9.0), (x0 + 0.5, (y0 + y1) / 2, 8.0), z, 0))
    p.append(geo.box("lip", (x1 - x0, 1.0, 2.8), ((x0 + x1) / 2, y0 + 0.5, 8.0), z, 0))
    p.append(geo.box("lip", (x1 - x0, 8, 1.0), ((x0 + x1) / 2, y1 - 4, lay.ZF), z, 0))
    # top flange of the rear plate
    p.append(geo.box("flange", (392, 9, 1.0), (-10, 219.6, 108.6), z, 0.2, 1))
    k = bits.Kit(uv, rects)
    for x, y in lay.HOLES:  # keyhole studs of the main board
        k.at(x, y, lay.ZF).tube([(2.6, 0), (2.6, 4.9)], "tin", "z", 10)
    for x in (-206, -92):  # rests of the power supply
        for y in (-100, 40, 190):
            k.at(x, y, lay.ZF).box(9, 16, 0.6, "zincdark")
    return [*plated(p, m), *bare(plate, m), k.make("bits_base", m["bits"])]


def backplane(m, uv, rects, br):
    z = m["zinc"]
    xa, xb = lay.SUPPORT
    y0, y1 = -139.0, 205.0
    sheet = geo.prism("sheet", [(y0, lay.ZF + 0.2), (y1, lay.ZF + 0.2), (y1, 102), (y0, 102)], "x", xa, xb, z)
    cuts = [geo.box("c", (9, 106, 40), (xa, -38, 14), None, 0), geo.box("c", (9, 54, 40), (xa, 160.7, 14), None, 0)]
    cuts += [geo.cylinder("c", 3.4, -90, -70, "x", None, (y, 82), 12) for y in (-120, -70, -10, 50, 120, 180)]
    geo.cut(sheet, cuts)
    p = [sheet, geo.box("sheet", (7, y1 - y0, 1.0), (xb + 2.6, (y0 + y1) / 2, 101.2), z, 0.2, 1)]
    p.append(geo.tube("rod", [(xb + 4.4, y0 + 4, 104.4), (xb + 4.4, y1 - 4, 104.4)], 2.3, m["steel"], 10, 2))
    (py0, py1), (pz0, pz1) = lay.PLANE_Y, lay.PLANE_Z
    pcb = bd.upright(m, br, "plane", "plane", (lay.PLANE[0] + lay.PLANE[1]) / 2, py0, py1, pz0, pz1, 1.6)
    k = bits.Kit(uv, rects)
    x = lay.PLANE[0]

    def slot(y, z, ln, deep, th, col, face):
        k.at(x - deep / 2, y, z).box(deep, ln, th, col, z=-th / 2, floor=True)
        h, w = th / 2, ln / 2
        k.at(x - deep - 0.02, y, z).quad([(0, w, -h), (0, -w, -h), (0, -w, h), (0, w, h)], face)

    for y, zz in lay.PCI:
        slot(y, zz, 85, 11, 8.0, "white", "pcislot")
    y, zz, ln = lay.EISA
    slot(y, zz, ln, 11, 9.0, "eisa", "eisaslot")
    for y, zz in lay.GSC:
        slot(y, zz, 62, 5.4, 8.0, "socket", "gscslot")
    k.at(x, 26, 78, 0, -90)
    k.box(26, 26, 3.0, "chip", z=0.3, taper=0.2)
    for y, w, zc in (
        (lay.J23[1], lay.J23[3], 23.5),
        (lay.J24[1], lay.J24[3], 23.5),
    ):  # pin side of the connectors to the main board
        k.at(lay.PLANE[1] + 3.4, y, zc).box(6.8, w, 11.6, "hm", z=-6, floor=True)
    for y in (-52, -8, 36):  # sockets for the power supply
        k.at(x - 1.4, y, 34).box(2.8, 34, 16, "natural", z=-8, floor=True)
    for y in (-130, -80, 40, 100, 184):
        k.at(xa - 1.7, y, 94).tube([(2.6, -1.7), (2.6, 1.7)], "tin", "x", 8)
    return [*plated(p, m), pcb, k.make("bits_plane2", m["bits"])]


def psu(m, uv, rects, inlet):
    x0, x1, y0, y1, z0, z1 = lay.PSU
    k = bits.Kit(uv, rects)
    cx, cy, w, d, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, z1 - z0
    k.at(cx, cy, z0)
    k.box(w, d, h - 1, "psu", floor=True)
    k.box(w, d, 1.0, "psu", z=h - 1, taper=0.8)
    zt = z1 + 0.03
    # recessed fixings in the corners, seam of the lid
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.at(cx + sx * (w / 2 - 9), cy + sy * (d / 2 - 11), zt).tube(
                [(5.4, 0), (4.6, 0.3), (4.2, 0.3, "zincdark")], "psu", "z", 16
            )
            k.at(cx + sx * (w / 2 - 9), cy + sy * (d / 2 - 11), zt + 0.3).screw(3.0, 0, 1.0)
    k.at(cx, y1 - 14, zt).box(w - 40, 0.5, 0.05, "black")
    for s in (-1, 1):
        k.at(cx + s * (w / 2 - 2.6), cy, zt).box(0.5, d - 30, 0.04, "zincdark")
    k.at(cx - 14, cy + 74, zt + 0.05, 90).label("psu_rating", 72, 67)
    k.at(cx + 12, cy - 44, zt + 0.05, 90).label("psu_warn", 66, 74)
    for i in range(3):  # contact blocks towards the backplane
        k.at(x1 + 0.25, -52 + 44 * i, 27).box(0.4, 30, 13, "latch", floor=True)
        k.box(0.44, 26, 0.5, "natural", z=6)
    for i in range(9):  # air slots at the front end
        for j in range(3):
            k.at(cx + (i - 4) * 12, y0 - 0.02, z0 + 11 + j * 11).box(9, 0.05, 5, "black")
    k.at(-104.6, y1 + 0.6, 34).box(22, 1.4, 25, "psu")
    return [*inlet, k.make("bits_psu", m["bits"])]


def shroud(m, uv, rects):
    """Light grey plastic frame that holds the fans and the loudspeaker (hBn5U5xAd3Y 13m10s)."""
    x0, x1, y0, y1 = lay.SHROUD
    k = bits.Kit(uv, rects)
    top, lo, c = 105.0, lay.ZF + 0.1, "shroud"
    yb = y1 - 1.2
    k.at((x0 + x1) / 2, yb, top - 5).box(x1 - x0, 2.4, 5, c, floor=True)  # upper rail and its flange
    k.at((x0 + x1) / 2, yb - 3, top - 1.6).box(x1 - x0, 8, 1.6, c, floor=True)
    k.at((x0 + x1) / 2, yb, lo).box(x1 - x0, 2.4, 3, c)
    s = lay.FAN[0] / 2
    for fx, fz in ((f[0], lay.FAN_Z) for f in lay.FANS):
        for q in (-1, 1):
            k.at(fx + q * (s + 1.9), -168, lo).box(2.0, 38, top - lo, c, floor=True)
            k.at(fx + q * (s - 4), yb, lo).box(7, 2.4, top - lo - 2, c, floor=True)
            for zz in (fz - 34, fz + 34):  # windows of the snap hooks
                k.at(fx + q * (s + 1.9), -170, zz - 6).box(2.04, 8, 13, "black")
    sx, _, w, h = lay.SPEAKER
    # tube behind the loudspeaker
    k.at(sx, -170, 40)
    k.tube([(17, -14), (17, 18), (15, 18), (15, -14)], c, "y", 24)
    k.at(sx, -150, lo).box(w - 6, 2.0, 60, c, floor=True)
    speaker_holder(k, sx, lay.SPEAKER[1], c)
    for fx, end in (
        (lay.FANS[0][0] + 30, -60),
        (lay.FANS[1][0] - 34, -70),
    ):  # sleeved leads of the fans, red at the root
        way = [(fx, -152, 98), (fx + (end - fx) * 0.4, -148, 106.6), (end, -149, 106)]
        for path, r, col in ((way, 1.5, "wblack"), ([(fx - 5, -155, 97), (fx - 2, -153, 98.6), way[0]], 0.7, "wred")):
            k.at()
            cable(k, path, r, col, 8, 5)
    k.at(-66, -144.6, 96).box(8, 5, 11, "white", floor=True)
    return [k.make("bits_shroud", m["bits"])]


def one_fan(m, uv, rects, i):
    x, _ = lay.FANS[i]
    s, d = lay.FAN
    k = bits.Kit(uv, rects)
    dr.fan(k, x, -157, lay.FAN_Z, s, d, 7, 90)
    return [k.make(f"bits_fan{i}", m["bits"])]


def rounded(a, b, r, n=56):
    """Points of a rounded rectangle (half sizes a, b) at even angles; r = a makes round ends."""
    out = []
    for i in range(n):
        c, s = math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)
        lo, hi = 0.0, a + b
        for _ in range(26):
            q = (lo + hi) / 2
            x, y = abs(q * c) - (a - r), abs(q * s) - (b - r)
            out_ = math.hypot(max(x, 0), max(y, 0)) + min(max(x, y), 0) > r
            lo, hi = (lo, q) if out_ else (q, hi)
        out.append((lo * c, lo * s))
    return out


def speaker(m, uv, rects):
    """Upright oval loudspeaker: chromated plate, gasket, dark cone with a round cap and two drops of glue (c21)."""
    x, y, w, h = lay.SPEAKER
    k = bits.Kit(uv, rects)
    cz = lay.ZF + 2.2 + h / 2
    k.at(x, y, cz, 0, 0, 90)  # local z looks to the front
    a, b = w / 2, h / 2
    u0, v0, u1, v1 = k.rects["spkplate"][0]
    last = None
    for ra, rb, rr, z, col in (
        (a, b, 4.5, 0, None),
        (a, b, 4.5, 1.2, "yellowzn"),
        (20.6, 31.0, 19.6, 1.2, "plate"),
        (20.0, 30.4, 19.6, 1.8, "white"),
        (20.0, 30.4, 19.6, 3.0, "gasket"),
        (18.2, 28.6, 18.0, 3.0, "gasket"),
        (18.0, 28.4, 17.8, 2.0, "cone"),
        (17.2, 27.6, 17.0, 3.4, "cone"),
        (16.2, 26.6, 16.0, 3.5, "cone"),
        (15.0, 25.4, 14.8, 1.8, "cone"),
        (8.2, 8.2, 8.2, -4.0, "cone"),
        (8.0, 8.0, 8.0, -2.8, "conecap"),
        (6.4, 6.4, 6.4, -2.6, "conecap"),
        (5.8, 5.8, 5.8, -3.0, "cone"),
        (4.6, 4.6, 4.6, -1.9, "conecap"),
        (0.3, 0.3, 0.3, -1.4, "conecap"),
    ):
        pts = rounded(ra, rb, rr)
        i, n = k._add([(*p, z) for p in pts]), len(pts)
        if last:
            o, before = last
            for j in range(n):
                q = (j + 1) % n
                c = col
                if col == "plate":
                    four = (before[j], before[q], pts[q], pts[j])
                    c = [(u0 + (p[0] + a) / w * (u1 - u0), v0 + (p[1] + b) / h * (v1 - v0)) for p in four]
                k.poly([o + j, o + q, i + q, i + j], c)
        last = i, pts
    for s in (-1, 1):  # glue over the leads of the coil
        drop = [(4.6, -7.6, -3.7), (6.4, -8.0, -3.6), (7.6, -13, -1.9), (8.8, -16.4, -0.7), (7.6, -18.8, 0.1), (5.4, -18.6, 0.0), (4.7, -16.0, -0.9), (5.2, -12, -2.2)]  # fmt: skip
        i = k._add([(s * p[0], p[1], p[2] + 0.9) for p in drop])
        t = k._add([(s * 5.7, -9, -1.4), (s * 6.6, -16.0, 1.9)])
        for j in range(8):
            e = [i + j, i + (j + 1) % 8, t + (0 if j in (0, 7) else 1)]
            k.poly(e if s < 0 else e[::-1], "glue")
        for e in ([i + 1, i + 2, t + 1, t], [i + 7, t, t + 1]):
            k.poly(e if s < 0 else e[::-1], "glue")
    k.at(x, y, cz, 0, 0, -90).tube([(13.6, 6.4), (13.6, 8), (13.4, 16), (12.6, 16.6)], "zinc", "z", 24)
    return [k.make("bits_speaker", m["bits"])]


def speaker_holder(k, x, y, c):
    """White moulding between the fans: pierced panel, arch, two hooks and the lugs that grip the plate (c21, c85)."""

    def bar(x0, x1, y0, y1, z0, z1):
        k.at(x + (x0 + x1) / 2, (y0 + y1) / 2, z0).box(x1 - x0, y1 - y0, z1 - z0, c, floor=True)

    e, f0, f1 = 18.4, y + 15.4, y + 17.4
    bar(-e, e, f0, f1, 84, 88)
    bar(-e, e, f0, f1, 94, 96.6)
    for s in (-1, 1):
        for u, v, z0, z1 in (
            (4.6, e, 88, 94),
            (3.6, 9.2, 96.6, 104.4),
            (14.0, e, 96.6, 104.4),
            (9.2, 14.0, 101.6, 104.4),
        ):
            bar(*sorted((s * u, s * v)), f0, f1, z0, z1)
        bar(*sorted((s * (e - 1.6), s * e)), f1, -150, 84, 104.4)  # cheeks back to the rail
        bar(*sorted((s * 18.6, s * 21.4)), y + 2, f0 + 2, 71, 84)
        bar(*sorted((s * 20.6, s * 27.4)), y - 0.6, y + 2.4, 70, 83)
        bar(*sorted((s * 20.6, s * 26.0)), y - 0.6, y + 2.4, 11.6, 21)
        bar(*sorted((s * 8.6, s * 12.4)), y + 3, f0, 80.6, 84.4)
        k.at(x + s * 9.4, y + 3, 78.0).tube([(0.3, 0), (2.0, 0.2), (2.0, 6.4), (0.3, 6.6)], c, "z", 12)
    # the arch stands over the loudspeaker's magnet and is open below, so that the loudspeaker comes out straight
    k.at(x, 0, 66)
    ends, n = [(17.4, y + 5), (17.4, f1), (15.8, f1), (15.8, y + 5)], 22
    turn = [math.radians(-112 + 224 * i / n) for i in range(n + 1)]
    q = [k._add([(r * math.sin(a), d, r * math.cos(a)) for r, d in ends]) for a in turn]
    for a, b in zip(q, q[1:], strict=False):
        for i in range(4):
            j = (i + 1) % 4
            k.poly([a + i, b + i, b + j, a + j], c)
    k.poly([q[0] + i for i in range(4)], c)
    k.poly([q[-1] + i for i in (3, 2, 1, 0)], c)


def card_clip(m, uv, rects):
    """Black retainer at the outer edge of the option cards (c85, P79zeH299dA 00m05s)."""
    k = bits.Kit(uv, rects)
    x, y, z = -206.0, 24.0, lay.PSU[5] + 0.3
    k.at(x, y, z).box(11, 52, 4, "fanblk", floor=True)
    k.at(x - 4.4, y, z + 4).box(2.2, 50, 40, "fanblk", floor=True)
    for s in (-1, 1):
        k.at(x, y + s * 24, z + 4).box(10, 2.4, 40, "fanblk", floor=True)
        k.at(x + 1, y + s * 12, z + 30).box(12, 9, 3, "fanblk", floor=True)
    k.at(x, y, z + 42).box(13, 50, 2.6, "fanblk", floor=True)
    return [k.make("bits_clip", m["bits"])]


def memory_clip(m, uv, rects):
    """Black retainer across the tops of the modules (hBn5U5xAd3Y 13m20s)."""
    k = bits.Kit(uv, rects)
    x0, x1, z = -46.0, 40.0, 54.0
    c = (x0 + x1) / 2
    for y in (132, 156):
        k.at(c, y, z).box(x1 - x0, 20, 2.2, "fanblk", floor=True)
        for s in (-1, 1):
            k.at(c, y + s * 9.2, z + 2.2).box(x1 - x0, 1.6, 6.4, "fanblk", taper=0.2)
    k.at(x1 - 8, 144, z).box(16, 44, 9.4, "fanblk", floor=True, taper=0.6)
    k.at(x1 - 8, 144, z + 9.4).box(12, 14, 3, "fanblk", taper=0.6)
    k.at(x0 + 3, 144, z).box(6, 44, 7, "fanblk", floor=True)
    return [k.make("bits_memclip", m["bits"])]


def grain_where_seen(grain=pl.grain_uv):
    """Grain coordinates only on faces whose material reads them: the thousands of leads and pads do not, and unused
    coordinates were a seventh of the packed file.  Holds for this build only."""

    def wanted(mat):
        nodes = mat.node_tree.nodes if mat and mat.node_tree else ()
        return any(n.type == "UVMAP" and n.uv_map == "grain" for n in nodes)

    def lay(ob):
        grain(ob)
        uv, keep = ob.data.uv_layers["grain"].data, [wanted(mat) for mat in ob.data.materials]
        for f in ob.data.polygons:
            if keep and not keep[f.material_index]:
                for i in f.loop_indices:
                    uv[i].uv = (0, 0)

    pl.grain_uv = lay


def open_kit(m, arts, unit):
    grain_where_seen()
    uv, rects, br = arts["in_uv"], arts["in"], arts["boards"]
    back = {o for obs in unit.values() for o in obs if o.name.startswith("fill_")} | set(unit["fake"])
    u = {n: [o for o in obs if o not in back] for n, obs in unit.items() if n not in ("fill", "fake")}
    for o in back:
        bpy.data.objects.remove(o)  # backing of the closed version; left in the scene it would shade the open one
    for g in u.values():
        swatch(g, arts["swatch"], m["print"])
    P, up = op.Part, op.move
    simm = [
        bd.module(m, uv, rects, br, f"simm{i}", "simm", lay.SIMMS[i], 52.0, 160.0, 34.0, SIMM, 13) for i in range(4)
    ]
    cache = [
        bd.module(m, uv, rects, br, f"cache{i}", "cache", lay.CACHES[i], -103.8, 28.2, 36.0, CACHE, 20, 1.05)
        for i in range(2)
    ]
    T = "drivetray"
    parts = [
        P("base", "Main tray", base(m, uv, rects, u["plate"]), ao=(1280, 1024), note="Slides out of the case with everything on it."),
        P("panel_case", "Case", u["case"], [up(2, (0, -482, 0), (0, 0.32)), up(2, (0, 0, 135), (0.3, 0.5)), up(2, (0, 966, 0), (0.46, 0.84)), up(2, (0, 0, -135), (0.82, 1))],
          ao=(1536, 1024), note="Painted steel with a plastic front. One cover for the whole computer."),
        P("screws_rear", "Thumbscrews", u["screws"], [up(1, (0, 26, 0))], note="Four of them hold the tray in the case."),
        P("backplane", "Backplane", backplane(m, uv, rects, br), [up(11, (0, 0, 165), (0, 0.36))], ao=(1024, 512), note="Links the system board, the option slots and the power supply."),
        P("psu", "Power supply", psu(m, uv, rects, u["inlet"]), [up(11, (0, -16, 0), (0.3, 0.42)), up(11, (0, 0, 8), (0.42, 0.52)), up(11, (-150, 0, 0), (0.52, 0.94)), up(11, (0, 0, -4), (0.9, 1))], ao=(1024, 512), note="200 W, Delta DPS-200QB."),
        P("shroud", "Fan holder", shroud(m, uv, rects), ao=(512, 512), note="White moulding that holds both fans and the loudspeaker."),
        P("fan_1", "Fan, option side", one_fan(m, uv, rects, 0), [up(10, (0, 0, 100), (0.3, 1))], ao=(512, 512), note="Cools the option cards."),
        P("fan_2", "Fan, processor side", one_fan(m, uv, rects, 1), [up(10, (0, 0, 100), (0.3, 1))], ao=(512, 512), note="Cools the processor and the memory."),
        P("speaker", "Loudspeaker", speaker(m, uv, rects), [up(10, (0, -130, 0), (0, 0.6))], note="Slides out of the front of the fan holder."),
        P("retainer_card", "Card retainer", card_clip(m, uv, rects), [up(7, (0, 0, 88), (0, 0.45)), up(7, (-30, 0, 0), (0.3, 0.6))], note="Steadies the outer edge of option cards. Both slots are empty."),
        P("retainer_memory", "Memory retainer", memory_clip(m, uv, rects), [up(7, (0, 0, 110), (0.3, 1))], note="Keeps the memory modules in their sockets."),
        P(T, "Storage tray", dr.tray(m, uv, rects, u["scsi"]), [up(6, (0, -26, 0), (0, 0.18)), up(6, (0, 0, 100), (0.14, 0.45)), up(6, (0, 526, 0), (0.42, 1))], ao=(1024, 1024),
          note="Carries the drives above the system board."),
        P("panel_drives", "Storage tray cover", dr.cover(m, uv, rects), [up(3, (0, -12, 0), (0, 0.15)), up(3, (0, 0, 90), (0.12, 0.4)), up(3, (-150, 492, 0), (0.36, 0.86)), up(3, (0, 0, -56), (0.84, 1))],
          ao=(1024, 1024), note="The label shows how the machine comes apart."),
        P("floppy_carrier", "Floppy carrier", dr.carrier(m, uv, rects), [up(5, (0, 0, 60), (0, 0.6))], T, note="Empty pan for a 3.5-inch floppy drive, an option."),
        P("disk", "Hard disk", dr.disk(m, uv, rects), [up(5, (0, 0, 60), (0.2, 0.9))], T, note="3.5-inch SCSI disk on a slide that locks without tools."),
        P("cdrom", "CD-ROM drive", dr.cdrom(m, uv, rects, u["cd"]), [up(5, (0, -120, 0), (0.1, 0.8))], T, note="SCSI drive; it leaves through the front."),
        P("cable_scsi", "SCSI cable", dr.scsi_cable(m, uv, rects), [up(4, (0, 0, 8), (0, 0.25)), up(4, (0, 0, 100), (0.3, 1))], T, note="From the system board to the disk, the CD-ROM drive and the rear socket."),
        P("cable_power", "Drive power cable", dr.power_cable(m, uv, rects), [up(4, (0, 0, 8), (0, 0.25)), up(4, (0, 0, 100), (0.3, 1))], T, note="Feeds the hard disk and the CD-ROM drive."),
        P("mainboard", "System board", [*bd.mainboard(m, uv, rects, br), *u["ports"], *u["knobs"]], [up(8, (222, 0, 0))], ao=(1280, 1280),
          note="Processor, memory, graphics, sound, SCSI and network on one board. It slides out sideways."),
        *(P(f"ram_{i + 1}", f"Memory module {i + 1}", simm[i], [up(9, (0, 0, 76 - 11 * i), (0.05 * i, 0.7 + 0.1 * i))], "mainboard", note="Modules work in pairs." if i == 0 else "The same kind as module 1.") for i in range(4)),
        *(P(f"cache_{i + 1}", f"Cache module {i + 1}", cache[i], [up(9, (0, 0, 72 - 14 * i), (0.1 * i, 0.8 + 0.1 * i))], "mainboard", note="Second-level cache, fitted in pairs." if i == 0 else "The other half of the pair.") for i in range(2)),
        P("heatsink", "Heat sink", bd.heatsink(m, uv, rects), [up(9, (0, 0, 62), (0.2, 1))], "mainboard", note="Under it sits the PA-7300LC processor at 160 MHz."),
    ]  # fmt: skip
    return {
        "parts": parts,
        "steps": STEPS,
        "replaces": ["system"],
        "cables": [],
        "at": AT,
        "motions": [op.move(1, (0, -225, 0))],
    }  # drawn forward on the table: the case and the storage tray go behind it


SIMM = [(10 + 11.0 * i, 17, 7.4, 17) for i in range(4)] + [(65 + 11.0 * i, 17, 7.4, 17) for i in range(4)]
CACHE = [(22, 18, 14, 20), (52, 18, 14, 20), (80, 18, 14, 20), (110, 18, 14, 20)]
