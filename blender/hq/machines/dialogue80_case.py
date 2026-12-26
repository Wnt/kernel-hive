"""Display unit of the Dialogue 80: housing in two halves, front ring, black panel, tube, base with what shows at its rear."""

import math

import bits
import geo
import pipeline as pl
import ports
from machines import dialogue80_layout as lay
from machines.dialogue80_layout import (
    APEX,
    BU,
    BV,
    CW,
    CX,
    EDGE,
    FOOT,
    PH,
    PR,
    PW,
    RADIUS,
    REAR,
    RIM,
    RING,
    SEAM,
    TH,
    A,
    T,
)
from parts import mark

WALL = 3.0
SIN, COS = math.sin(A), math.cos(A)


def materials(a):
    g = {"grain": a}
    return {
        "case": pl.material("case", "#d9d2bd", 0.6, normal=0.7, **g),
        "kshell": pl.material("kshell", "#c3beb0", 0.58, normal=0.7, **g),
        "panel": pl.material("panel", "#17181b", 0.62, normal=0.35, **g),
        "kplate": pl.material("kplate", "#302e32", 0.62, normal=1.0, **g),
        "key": pl.material("key", "#ffffff", 0.42, tex=f"{a}/d80_keys.png"),
        "steel": pl.material("steel", "#b9bab8", 0.35, 0.9),
        "dark": pl.material("dark", "#17171a", 0.6),
        "cable": pl.material("cable", "#4c4e52", 0.5),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/d80_decals.png", blend=True),
        "print": pl.material("print", "#ffffff", 0.45, tex=f"{a}/d80_print.png"),
        "screen": pl.material("screen", "#1c211f", 0.12),
        "tube": pl.material("tube", "#23282a", 0.14),
    }


def boxed(ob):
    """From the box frame (x, u, v) to the display frame."""
    return geo.move(ob, (0, 0, EDGE), (-TH, 0, 0))


def faced(ob):
    """From the panel frame (x, d, w) to the display frame."""
    return geo.move(ob, (0, 0, EDGE), (-T, 0, 0))


def at_box(x, u, v):
    s, c = math.sin(math.radians(TH)), math.cos(math.radians(TH))
    return x, u * c + v * s, EDGE - u * s + v * c


def at_panel(x, d, w):
    s, c = math.sin(math.radians(T)), math.cos(math.radians(T))
    return x, d * c + w * s, EDGE - d * s + w * c


def outline(g, seg=7):
    return geo.rrect(PW + 2 * g, PH + 2 * g, PR + g, seg, 0, PH / 2)


def front(g, d, seg=7):
    """Outline g mm outside the panel, d mm behind its plane; box frame."""
    return [geo.Vector((x, w * SIN + d, w * COS)) for x, w in outline(g, seg)]


def rear(g, u, seg=7):
    return [geo.Vector((x, u, w * COS)) for x, w in outline(g, seg)]


def ring(m):
    """Light frame round the panel."""
    s = [(-0.3, 7), (-0.3, 1.0), (0.4, 0.2), (1.6, 0), (6.4, 0), (8.4, 0.7), (9.9, 2.4), (10.6, 4.6), (RIM, 8), (RIM, RING),
         (RIM - 1.5, RING), (RIM - 1.5, RING + 3), (RIM - WALL, RING + 3), (RIM - WALL, 7)]  # fmt: skip
    return boxed(geo.loft("ring", [front(*q) for q in s], m["case"], closed=True))


def housing(m):
    """(lower half, upper half) behind the ring."""
    r = 20.0
    n = 5
    loops = [
        rear(-14, REAR - WALL),
        rear(2, REAR - WALL - 4),
        rear(RIM - WALL, REAR - r),
        front(RIM - WALL, RING + 0.9),
        front(RIM, RING + 0.9),
    ]
    loops += [
        rear(RIM - r * (1 - math.cos(math.pi / 2 * i / n)), REAR - r + r * math.sin(math.pi / 2 * i / n))
        for i in range(n + 1)
    ]
    ob = geo.loft("housing", loops, m["case"])
    slots = [
        geo.box("s", (4.6, 2.2, 30), (sx * 118, 184 + 6.72 * i, PH * COS - 8), None, 0)
        for sx in (-1, 1)
        for i in range(22)
    ]
    slots += [geo.box("s", (4.2, 40, 26), (-140 + 8 * i, REAR, (PH + RIM) * COS - 16), None, 0) for i in range(36)]
    geo.cut(ob, slots, m["dark"])
    low, high = geo.halve(ob, "z", SEAM, 1.1)
    # opening in the floor: the tab of the logic board and the wiring go down into the base
    geo.cut(low, [geo.box("s", (282, 237, 30), (0, 244.5, -30), None, 0)], m["case"])
    low.name, high.name = "housing_low", "housing_top"
    lip = geo.loft("housing_lip", [[geo.Vector((x, u, z)) for x, u in pts] for pts, z in lip_loops()], m["case"])
    return [boxed(low), boxed(lip)], [boxed(high)]


def lip_loops():
    """Tongue inside the parting line, a U round the sides and the rear."""
    h, u0, u1 = PW / 2 + RIM - WALL - 0.1, 66.0, REAR - WALL - 0.1

    def lp(t):
        return [(h, u0), (h, u1 - 16), (h - 16, u1), (-h + 16, u1), (-h, u1 - 16), (-h, u0), (-h + t, u0), (-h + t, u1 - 16 - t / 2),
                (-h + 16 + t / 2, u1 - t), (h - 16 - t / 2, u1 - t), (h - t, u1 - 16 - t / 2), (h - t, u0)]  # fmt: skip

    return [(lp(1.6), SEAM - 6), (lp(1.6), SEAM + 4)]


def on_glass(pts, off):
    return [geo.Vector((x, geo.tube_y(x - CX, w, CW, APEX, RADIUS) + off, w)) for x, w in pts]


def bowed(x0, x1, w0, w1, r, k=0.0):
    """Opening whose sides bow a little like the edge of a tube's face."""
    out = []
    cx, cw, w, h = (x0 + x1) / 2, (w0 + w1) / 2, x1 - x0, w1 - w0
    for x, z in geo.rrect_n(w, h, r, 5, 6):
        bx = x + math.copysign(3.0 * k * (1 - (2 * z / h) ** 2), x) * min(1, abs(2 * x / w)) ** 6
        bz = z + math.copysign(3.0 * k * (1 - (2 * x / w) ** 2), z) * min(1, abs(2 * z / h)) ** 6
        out.append((cx + bx, cw + bz))
    return out


def panel(m, arts):
    """Black front with its recess and the sloping reveal down to the glass."""
    x0, x1, w0, w1 = lay.HOLE

    def flat(g, d):
        return geo.xz(geo.rrect_n(PW - 2 * g, PH - 2 * g, PR - g, 5, 6, 0, PH / 2), d)

    def hole(g, d):
        return geo.xz(bowed(x0 - g, x1 + g, w0 - g, w1 + g, 13 + g), d)

    pic = bowed(*lay.PIC, 20, 1)
    loops = [
        flat(0.4, 8),
        flat(0.4, 3.1),
        flat(1.0, 2.5),
        hole(1.2, 2.5),
        hole(0.35, 2.85),
        hole(0, 3.8),
        on_glass(pic, -1.6),
        on_glass(pic, 0.8),
    ]
    ob = geo.loft("front", loops, m["panel"], False, False)
    p = mark(m, arts, "cray", 11.75, (149.5, 2.42, 44.5))
    return [faced(ob), faced(p)]


SINK = 0.9  # mm


def tube(m):
    made = geo.crt_face(264, 207, RADIUS, APEX, CW, lay.RASTER, m["screen"], m["tube"])
    # The picture leaves a wide border here, and the page lays one coarse glass over both, which would cut into it:
    # behind the picture's outline the border falls back a little more than the curve does.
    w, h = lay.RASTER
    for v in made[1].data.vertices:
        out = max(abs(v.co.x) - w / 2, abs(v.co.z - CW) - h / 2, 0)
        v.co.y += min(out / 10, 1) * SINK
    return [faced(geo.move(o, (CX, 0, 0))) for o in made]


def under(y, w=-RIM):
    """Height of the housing's lower face at depth y."""
    s, c = math.sin(math.radians(TH)), math.cos(math.radians(TH))
    v = w * COS
    return EDGE - (y - v * s) / c * s + v * c


def base(m):
    """Foot: light box under the housing, dark ribbed plinth, four rubber pads."""
    w, y0, y1 = FOOT
    cy = (y0 + y1) / 2

    def lp(g, z):
        return geo.xy(geo.rrect(w + 2 * g, y1 - y0 + 2 * g, 9 + g, 4, 0, cy), z)

    def top(x, y):
        return under(y) - 0.3

    ob = geo.loft("base", [lp(0, 14), lp(0, top), lp(-WALL, top), lp(-WALL, 14)], m["case"], closed=True)
    geo.cut(ob, [geo.prism("s", geo.rrect(272, 29, 3, 3, 0, 30.5), "y", y1 - 9, y1 + 9, None)], m["case"])
    plinth = geo.box("plinth", (w - 6, y1 - y0 - 6, 11.5), (0, cy, 2.5), m["dark"], 0.8, 1)
    foot = geo.box("plinth", (w + 5, y1 - y0 + 5, 2.6), (0, cy, 2.0), m["dark"], 0.8, 1)
    ribs = [geo.box("plinth", (2.2, y1 - y0 + 3, 9), (-142 + 7.1 * i, cy, 4.4), m["dark"], 0) for i in range(41)]
    ribs += [geo.box("plinth", (w + 3, 2.2, 9), (0, y0 + 5 + 7.1 * i, 4.4), m["dark"], 0) for i in range(35)]
    pads = [
        geo.cylinder("pad", 9, 0, 3, "z", m["dark"], (sx * 122, y), 16) for sx in (-1, 1) for y in (y0 + 24, y1 - 24)
    ]
    return [ob, plinth, foot, *ribs, *pads]


def knob(m):
    """Brightness control under the right front corner."""
    x, y = 154.0, 60.0
    z = under(y)
    n = 16
    rib = [
        (x + (4.6 + 0.35 * (i % 2)) * math.cos(math.pi * i / n), y + (4.6 + 0.35 * (i % 2)) * math.sin(math.pi * i / n))
        for i in range(2 * n)
    ]
    return [
        geo.prism("knob", rib, "z", z - 10.5, z - 1.5, m["case"], 0.6, 1),
        geo.cylinder("knob", 3, z - 2, z + 4, "z", m["dark"], (x, y), 12),
    ]


def spot(a, h):
    """A place on the logic board's component side in the box frame."""
    return lay.BW / 2 - a, BU, h + BV


def sheet(name, at, size, rect, mat, cut=()):
    """Printed face that looks to the rear."""
    x, u, v = at
    return geo.decal(name, *size, (x, u, v), (-1, 0, 0), (0, 0, 1), mat, rect)


def rear_stand_ins(m, arts):
    """What of the logic board shows through the base: the real board takes its place in the open version."""
    out = []
    x, u, v = spot((58 + 335) / 2, 20.5)
    out.append(sheet("fill_tab", (x, u, v), (277, 41), arts["tab"][0], m["print"]))
    k = bits.Kit(
        {n: [(arts[n][0][0] + arts[n][0][2]) / 2, (arts[n][0][1] + arts[n][0][3]) / 2] for n in ("black", "brass")},
        {n: arts[n] for n in ("sw1", "sw2", "db25")},
    )
    for a in lay.SOCKETS.values():
        socket(k, spot(a, lay.JH))
    for i, (a, h) in enumerate(lay.DIPSW[:2]):
        x, u, v = spot(a, h)
        k.at(x, u, v, 180, 0, 90).box(27, 11, 7.5, "black")
        k.label(f"sw{i + 1}", 27, 11, z=7.55)
    out.append(k.make("fill_ports", m["print"]))
    out.append(geo.box("fill_behind", (286, 3, 60), (0, BU - 6, BV - 1), m["dark"], 0))
    return [boxed(o) for o in out]


def socket(k, at, face="db25"):
    """Board-mounted female DB-25 of black plastic with brass jack posts; looks to the rear."""
    x, u, v = at
    k.at(x, u, v, 180, 0, 90)
    k.box(55.4, 12.6, 5.5, "black", taper=0.4)
    n, loops = 0, []
    for z, g in ((5.5, 0.6), (12.2, 0.6), (12.6, 0.2)):
        pts = ports.dshape(38.9 + 2 * g, 8.3 + 2 * g, 1.6)
        if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1], strict=True)) < 0:
            pts = pts[::-1]
        loops.append(k._add([(p, q, z) for p, q in pts]))
        n = len(pts)
    for a, b in zip(loops, loops[1:], strict=False):
        for i in range(n):
            j = (i + 1) % n
            k.poly([a + i, a + j, b + j, b + i], "black")
    k.poly([loops[-1] + i for i in range(n)], "black")
    k.label(face, 39.3, 8.7, z=12.62)
    for s in (-1, 1):
        k.at(x + s * 23.52, u, v, 180, 0, 90).tube(
            [(2.9, 5), (2.9, 11), (2.3, 11.6), (1.4, 11.6), (1.4, 9)], "brass", "z", 6
        )


def inlet(m):
    """Mains inlet in the notch of the board's tab, and the plate that carries it (ESTIMATE)."""
    a, h = lay.INLET
    x, u, v = spot(a, h)
    o = ports.iec_outline(27.5, 20, 5)
    i = ports.iec_outline(24.5, 17, 4.4)
    ob = ports.turned("iec", [(o, u - 2), (o, u + 10), (i, u + 10), (i, u - 6)], m["dark"], x, v, False, True)
    return [boxed(ob)]


def fills(m):
    """Dark mass behind slots and gaps."""
    core = geo.loft(
        "fill_core", [rear(RIM - WALL - g, u, 3) for g, u in ((18, REAR - 4), (3.5, REAR - 24), (3.5, 116))], m["dark"]
    )
    return [boxed(core), geo.box("fill_foot", (270, 200, 60), (0, 235, 14), m["dark"], 0)]


def leads(m, end):
    """Mains cord and one RS-232 lead: out at the rear, down to the desk and at `end` into the desk's cable hole."""
    x, u, v = spot(lay.SOCKETS["J1"], lay.JH)
    plug = [
        boxed(o)
        for o in ports.dsub_plug(m, x, v, u + 7, 46, 15, 20, "dark", cord=7.4, out=10)
        if not o.name.startswith("dnose")
    ]
    a = at_box(x, u + 42, v)
    ex, ey = end
    cord = [
        geo.tube(
            "lead",
            [
                a,
                (x + 1, a[1] + 14, 14),
                (x + 3, a[1] + 28, 4.4),
                (ex + 14, ey - 30, 6.5),
                (ex + 8, ey - 7, 6.2),
                (ex + 8, ey, -3),
                (ex + 8, ey, -36),
            ],
            3.7,
            m["cable"],
            10,
            6,
        )
    ]
    xi, ui, vi = spot(*lay.INLET)
    main = boxed(ports.iec_plug(m, xi, vi, ui + 10, mat="dark"))
    b = at_box(xi, ui + 67, vi)
    cord.append(
        geo.tube(
            "lead",
            [
                b,
                (xi + 6, b[1] + 9, 7),
                (xi + 26, b[1] + 16, 3.8),
                (ex - 14, ey - 30, 6.5),
                (ex - 8, ey - 7, 6.2),
                (ex - 8, ey, -3),
                (ex - 8, ey, -36),
            ],
            3.6,
            m["cable"],
            10,
            6,
        )
    )
    return [*plug, main, *cord]
