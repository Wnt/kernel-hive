"""Silicon Graphics granite 20-inch colour monitor, made by Sony as GDM-20D11: the monitor drawn beside the Octane in its
Owner's Guide. Companion model ("part") for the Octane and other SGI machines. Origin at the middle of the foot, front -Y, mm.
Sources: sources.md."""

import math

try:
    import bpy
except ImportError:
    bpy = None

import commodore as cbm
import geo
import pipeline as pl
import ports
import sgi
from parts import mark, wide

from machines import paint
from machines.mon_20d11 import art as mon_20d11_art
from machines.octane import case
from machines.dim8100.live import tag
from machines.shared.ibm_live import gather

W, H, LOW = 470.0, 405.0, 64.0  # front moulding and its lower edge
FRONT, SHELL, REAR = -190.0, -62.0, 308.0
MID = LOW + H / 2
CZ, OW, OH = 269.0, 404.0, 302.0  # opening in the front
TUBE = (FRONT + 8.0, 1270.0, 0.0)  # middle of the glass, its radius, straight up and down: a Trinitron
RASTER = (388.0, 291.0)
BW, BT, BB = 350.0, 436.0, 150.0  # the rear face: width, top, bottom
GAP = 26.0  # how far the hood's edge drops from the rear face to the front moulding


def bow(x):
    return 9.0 * (x / (W / 2)) ** 2


def materials(a):
    g = {"grain": a}
    return {
        "gran": pl.material("granite", "#b6b5b0", 0.56, speck=f"{a}/speck_gran.png", **g),
        "screen": pl.material("screen", "#14181c", 0.1),
        "tube": pl.material("tube", "#1c1b1e", 0.1),
        "chrome": pl.material("brass", "#ab9450", 0.3, 0.8),
        "steel": pl.material("steel_p", "#c4c4be", 0.3, 0.6),
        "dark": pl.material("dark", "#1a1b1d", 0.6),
        "black": pl.material("black", "#1d1e21", 0.5),
        "ivory": pl.material("ivory", "#d8d9d2", 0.4),
        "rim": pl.material("rim", "#6f6d66", 0.4),
        "beige": pl.material("beige", "#b3ae9c", 0.5),
        "gold": pl.material("gold", "#c99a34", 0.4),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/mon_20d11_decals.png", blend=True),
        "print": pl.material("print", "#ffffff", 0.45, tex=f"{a}/mon_20d11_print.png"),
    }


def art(a):
    return mon_20d11_art.artwork(a)


def front(m, arts):
    def lp(w, h, r, y, cz=0.0, bend=1.0):
        return [(x, y + bend * bow(x), z) for x, z in geo.rrect_n(w, h, r, 4, 8, 0, cz)]

    f = FRONT
    loops = [lp(OW - 9, OH - 9, 5, f + 27, CZ, 0.5), lp(OW - 7.5, OH - 7.5, 5, f + 13, CZ, 0.9), lp(OW + 1, OH + 1, 6, f + 1.4, CZ), lp(OW + 3, OH + 3, 7, f, CZ)]
    for i, y in geo.edge_arc(9, 4):
        loops.append(lp(W - 2 * i, H - 2 * i, max(15 - i * 0.6, 8), f + y, MID))
    loops += [lp(W, H, 15, SHELL - 34, MID, 0), lp(W - 10, H - 6, 14, SHELL - 2, MID - 3, 0), lp(W - 13, H - 9, 13, SHELL, MID - 3, 0), lp(W - 40, H - 40, 13, SHELL, MID - 3, 0)]
    b = geo.loft("bezel", loops, m["gran"], False, False)
    geo.shade(b, math.radians(26))
    out = [b]
    glass, edge = geo.crt_face(OW - 6, OH - 6, TUBE[1], TUBE[0], CZ, RASTER, m["screen"], m["tube"], 12, vert=TUBE[2], corner=2.0)
    edge.name = "caps_tube_border"  # not "tube_edge": build.py would export the far border as a third draw; "caps" keeps its normals
    out.append(edge)
    seal = [[(x, geo.tube_y(x, z, CZ, *TUBE) + dy, z) for x, z in geo.rrect_n(w, h, r, 4, 12, 0, CZ)] for w, h, r, dy in ((OW - 7, OH - 7, 5, -0.4), (OW - 11.5, OH - 11.5, 4, -0.4), (OW - 12, OH - 12, 4, 0.4))]
    out.append(geo.loft("gasket", seal, m["dark"], False, False))
    # name, on the lower band
    z = LOW + 25.5  # half-way between the opening and the lower edge (F)
    out += sgi.badge(m, -5.5, z, 9.2, f + bow(5) - 0.4)
    out.append(wide(m, arts, "silicon", 34.5, (-37.0, f + bow(37) - 0.5, z)))
    out.append(wide(m, arts, "graphics", 43.0, (33.0, f + bow(33) - 0.5, z)))
    # control strip hanging under the front
    x0, x1 = -162.0, 156.0
    # it lies just behind the lower edge of the moulding and follows its bow (F)
    xs = [x0 + (x1 - x0) * i / 14 for i in range(15)]

    def y(x):
        return f + 3.0 + bow(x)

    lower = [[(x, y(x) + d, LOW - z) for x in xs] + [(x1, f + 90, LOW - z), (x0, f + 90, LOW - z)] for d, z in ((3.0, 19.0), (0.8, 18.2), (0, 16.4), (0, -4.0))]
    st = geo.loft("strip", [[geo.Vector(p) for p in q] for q in lower], m["gran"])
    geo.shade(st, math.radians(35))
    out.append(st)
    out.append(geo.box("strip_gap", (0.5, 1, 16), (111.5, y(111.5) + 0.42, LOW - 17), m["rim"], 0))
    out.append(geo.box("strip_gap", (0.5, 1, 16), (-108, y(108) + 0.42, LOW - 17), m["rim"], 0))
    out.append(geo.box("power", (15, 5, 9.5), (140, y(140) + 1.2, LOW - 13.5), m["gran"], 1.0, 2))
    out.append(mark(m, arts, "power", 5.5, (140, y(140) - 1.5, LOW - 8.8)))
    for x, dz in ((107, 0), (116, 0), (96, -2.7)):  # a lamp each side of the dividing line, a third mark lower (F)
        out.append(geo.box("lamp", (4, 1, 1.7), (x, y(x) + 0.3, LOW - 8.2 + dz), m["rim"], 0.2, 1))
        if x == 116:  # which mark is the lamp of the power is an ESTIMATE: the one beside its button
            tag("lamp_monitor", out[-1])
    for x in (58.4, 73.4):
        out.append(geo.box("button", (14, 4, 4), (x, y(x) + 1.0, LOW - 9.6), m["ivory"], 0.8, 2))
    return out, glass


def section(q, n=5):
    """The cabinet at q = 0 (front moulding) to 1 (rear face): half width, top, bottom, lower edge of the hood."""
    w = 226 + (BW / 2 - 226) * q
    return w, 458 + (BT - 458) * q, 72 + (BB - 72) * q, 372 + (BT - 36 - 372) * q


def cabinet(m, arts):
    g = m["gran"]
    out = []
    d = REAR - SHELL

    def y(q):
        return SHELL - 2 + (d + 2) * q

    # hood: ribs run across the top and down the sides
    def arch(q, inset):
        w, t, _, e = section(q)
        w, t = w - inset, t - inset
        r = 12.0
        half = [(w, e), (w, t - r)] + [(w - r + r * math.cos(a), t - r + r * math.sin(a)) for a in (0.52, 1.05)] + [(w - r, t)]
        return [(x, y(q), z) for x, z in half] + [(-x, y(q), z) for x, z in reversed(half)]

    n, last = 33, 0.90
    loops = []
    for i in range(n):
        a = last * i / n
        s = last / n
        loops += [arch(a, 3.2), arch(a + 0.36 * s, 3.2), arch(a + 0.42 * s, 0), arch(a + 0.96 * s, 0)]
    loops += [arch(last, 0), arch(1 - 3 / d, 0), arch(1, 3)]
    hood = geo.loft("hood", loops, g, False, False)
    geo.shade(hood, math.radians(30))
    out.append(hood)
    # plain body under it, set in by a groove along the hood's edge
    def body(q, k):
        w, t, b, e = section(q)
        e -= 17.0
        if k == 0:
            return [(-w, b + 6), (-w, e), (w, e), (w, b + 6), (w - 6, b), (-w + 6, b)]
        return [(-w + 6, e - 2), (-w + 6, t - 8), (w - 6, t - 8), (w - 6, e - 2)]

    for k, name in ((0, "body"), (1, "body_groove")):
        a, b = [[(x, y(q), z) for x, z in body(q, k)] for q in (0, 1 - (4 if k else 0) / d)]
        ob = geo.hull(name, a, b, g, 0)
        geo.bevel(ob, 3.0 if k == 0 else 0.5, 2, 40)
        out.append(ob)
    w, t, b, e = section(1)
    out.append(geo.hull("rear_top", *[[(x, yy, z) for x, z in ((-w + i, e), (-w + i, t - 9 - i), (-w + 9 + i, t - i), (w - 9 - i, t - i), (w - i, t - 9 - i), (w - i, e))] for yy, i in ((REAR - 12, 0.4), (REAR, 3))], g, 0))
    # recess for the connectors, open downwards
    rz, rh, rw = BB, 76.0, 318.0
    ry = REAR - 46.0
    r = 13.0
    top = [(rw / 2 - r + r * math.cos(a), rz + rh - r + r * math.sin(a)) for a in (0, 0.39, 0.785, 1.18, math.pi / 2)]
    top += [(-x, z) for x, z in top[::-1]]
    geo.cut(out[1], [geo.prism("s", [(rw / 2, rz - 30), *top, (-rw / 2, rz - 30)], "y", ry, REAR + 14, None)], g)
    lip = [(rw / 2, rz + 1), *top, (-rw / 2, rz + 1)]  # soft raised edge round it (R)
    rows = []
    for off, dy in ((0.0, -1.0), (0.0, 1.2), (0.9, 1.9), (2.4, 1.9), (3.6, 0.9), (4.4, -0.2)):
        rows.append([(x + math.copysign(off, x) * min(1, max(0, (abs(x) - rw / 2 + r) / r)), REAR + dy, z + off * min(1, max(0, (z - rz - rh + r) / r))) for x, z in lip])
    rim = geo.loft("recess_lip", [list(q) for q in zip(*rows)], g, False, False, False)
    case.outwards(rim)
    geo.shade(rim, math.radians(60))
    out.append(rim)
    n = 47
    for i in range(n):
        x = -rw / 2 + 20 + (rw - 40) * i / (n - 1)
        out.append(geo.box("comb", (3.3, 9, 6.6), (x, REAR - 4.6, rz + rh - 6.4), g, 0))
    out.append(geo.box("comb_shade", (rw - 34, 1, 7), (0, REAR - 10, rz + rh - 6.6), m["dark"], 0))
    # connector plate: beige metal over the viewer's right two thirds
    plate = geo.box("panel", (211, 1.2, 62), (-43.5, ry + 0.8, rz + 7), m["beige"], 0.4, 1)
    out.append(plate)
    y1 = ry + 1.4
    right, up = (-1, 0, 0), (0, 0, 1)
    # mains inlet
    ix, iz = 89.0, rz + 46
    geo.cut(out[1], [geo.prism("s", [(ix + a, iz + b) for a, b in ports.iec_outline(27, 20, 4.6)], "y", ry - 17, ry + 4, None)], m["dark"])
    out.append(ports.turned("inlet", [(ports.iec_outline(30, 23, 5), ry - 0.4), (ports.iec_outline(30, 23, 5), ry + 1.6), (ports.iec_outline(24.6, 17.4, 4.2), ry + 1.6), (ports.iec_outline(24.6, 17.4, 4.2), ry - 15)], m["black"], ix, iz, False, True))
    out += ports.blades(m, ix, iz, ry - 1)
    out.append(mark(m, arts, "AC IN", 3.2, (89, ry + 0.2, rz + 24), right, up))
    out.append(ports.plate("caution", geo.rrect(37, 13, 0.8, 1), 90.5, rz + 14, ry + 0.25, m["print"], arts["caution"][0], (37, 13)))
    out += ports.dsub(m, arts, 25, *VIDEO, y1, "13w3")
    out.append(geo.box("video_nut", (6, 5, 17), (VIDEO[0] - 34, y1 + 1.4, VIDEO[1] - 8.5), m["dark"], 0.4, 1))
    c = ports.circle  # SERVICE: black collar, thin dull ring, dark face with its pin holes (R)
    out.append(ports.turned("service", [(c(8.6, 28), y1 - 0.4), (c(8.6, 28), y1 + 1.2), (c(7.8, 28), y1 + 1.8), (c(6.2, 28), y1 + 1.8), (c(6.2, 28), y1 - 0.2)], m["black"], -101, rz + 38))
    out.append(ports.turned("service_ring", [(c(6.2, 28), y1 + 0.2), (c(6.0, 28), y1 + 0.7), (c(5.4, 28), y1 + 0.7), (c(5.3, 28), y1 - 0.2)], m["rim"], -101, rz + 38))
    out.append(ports.plate("service_face", c(5.4, 28), -101, rz + 38, y1 + 0.1, m["print"], arts["mini"][0], (10.8, 10.8)))
    out.append(ports.turned("panel_screw", [(ports.circle(3.2, 14), y1), (ports.circle(2.6, 14), y1 + 1.2), (ports.circle(1.2, 14), y1 + 0.8)], m["dark"], -92, rz + 57, False, True))
    out.append(mark(m, arts, "SERVICE", 3.0, (-78, y1 + 0.1, rz + 37), right, up))
    out.append(mark(m, arts, "JANUARY,", 3.0, (-110, y1 + 0.1, rz + 17), right, up))
    out.append(mark(m, arts, "1995", 3.0, (-138, y1 + 0.1, rz + 17), right, up))
    # type plate
    out.append(ports.plate("label", geo.rrect(231, 75, 2.0, 2), 13, rz + 128, REAR + 0.15, m["print"], arts["label"][0], (231, 75)))
    return out


VIDEO = (32.0, BB + 47.0)  # the 13W3 socket, x and height; the Octane's cable ends here


def foot(m):
    """Broad square plate with the tilt and swivel dome."""
    g = m["gran"]
    rings = [geo.xy(geo.rrect(w, d, r, 4, 0, -8), z) for w, d, r, z in ((384, 336, 9, 0.8), (390, 342, 10, 3), (390, 342, 10, 23), (386, 338, 9, 27), (374, 326, 8, 28.5))]
    out = [geo.loft("foot", rings, g)]
    c = [[(r * math.cos(2 * math.pi * i / 32), -8 + r * math.sin(2 * math.pi * i / 32), z) for i in range(32)] for r, z in ((112, 28), (112, 34), (120, 40), (150, 74), (150, 125))]
    out.append(geo.loft("swivel", c, g))
    for x in (-160, 160):
        for y in (-145, 130):
            out.append(geo.box("pad", (26, 14, 2), (x, y, -0.1), m["dark"], 0))
    return out


def linked(ob):
    bpy.context.collection.objects.link(ob)
    return ob


def build(a, arts):
    m = materials(a)
    parts, glass = front(m, arts)
    parts += cabinet(m, arts) + foot(m)
    screen, border = geo.crt_face(OW - 6, OH - 6, TUBE[1], TUBE[0], CZ, RASTER, m["screen"], m["tube"], 6, vert=TUBE[2], corner=2.0)
    bpy.data.objects.remove(screen)
    edge = next(p for p in parts if p.name.startswith("caps_tube_border"))
    geo.one_surface([glass, edge, border])
    bpy.context.collection.objects.unlink(border)  # the far shell takes it in
    cbm.swatch(parts, {**arts["patch"], "steel_p": arts["patch"]["steel"]}, m["print"])
    groups = {"monitor": parts}
    return {"groups": groups, "controls": gather(groups, {"lamp_monitor": {"on": "#63e04c"}}, {}), "glass": glass, "ground": paint(m["gran"]), "noao": (), "far_size": 2048, "ao_size": {"monitor": (2048, 2048)}, "far": lambda: [*far(m), linked(border)]}


def far(m):
    g = m["gran"]
    f = FRONT

    def lp(w, h, r, y, cz, n=2, k=3):
        return [(x, y + bow(x) * (y < SHELL - 40), z) for x, z in geo.rrect_n(w, h, r, n, k, 0, cz)]

    out = [geo.loft("far_bezel", [lp(OW - 9, OH - 9, 5, f + 24, CZ), lp(OW + 2, OH + 2, 6, f, CZ), lp(W - 10, H - 10, 10, f, MID), lp(W, H, 14, f + 8, MID), lp(W, H, 14, SHELL - 42, MID), lp(W - 11, H - 7, 13, SHELL, MID - 3)], g, False, True)]
    a, b = [[(x, y, z) for x, z in ((-w, lo), (-w, t - 6), (-w + 8, t), (w - 8, t), (w, t - 6), (w, lo))] for y, (w, t, lo, _) in ((SHELL - 2, section(0)), (REAR, section(1)))]
    body = geo.hull("far_body", a, b, g, 0)
    geo.cut(body, [geo.box("s", (318, 60, 106), (0, REAR - 16, BB - 30), None, 0)], g)
    out.append(body)
    out.append(geo.box("far_strip", (318, 83, 28), (-3, f + 48.5, LOW - 20), g, 0))
    out.append(geo.box("far_foot", (390, 342, 28), (0, -8, 0.6), g, 0))
    ring = [(math.cos(math.pi * i / 6), math.sin(math.pi * i / 6)) for i in range(12)]
    out.append(geo.loft("far_swivel", [[(r * c, -8 + r * s, z) for c, s in ring] for r, z in ((114, 27), (120, 40), (151, 74), (151, 120))], g))
    return out
