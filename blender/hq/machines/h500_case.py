"""NZXT H500, white: the one-piece steel skin (front, top and lower left side), the two doors, the feet and the top ports.

Case frame, mm: x right from the front (-105..105), y front -214 .. rear 214, z 0 on the desk .. 460. Sizes: the maker's 210 x 460 x
428 mm; everything else is read off squared-up photos (sources and pixel frames in h500.sources.md).
"""

import math

import geo
from machines import h500_holes as holes
import pipeline as pl

W, F, B, Z0, TOP = 105.0, -214.0, 214.0, 25.0, 460.0
T = 1.2  # sheet
SHROUD = 122.0  # top of the white lower left side


def materials(a):
    pr, cl = f"{a}/h500_print.png", f"{a}/h500_clear.png"
    m = {
        "white": pl.material("white", "#e2e3e6", 0.42, grain=a, normal=0.07),
        "black": pl.material("black", "#48484c", 0.52, grain=a, normal=0.22),
        "print": pl.material("print", "#ffffff", 0.5, tex=pr),
        "gloss": pl.material("gloss", "#070708", 0.07),
        "decal": pl.material("clear", "#ffffff", 0.45, tex=cl, blend=True),
        "steel": pl.material("steel", "#c2c3c6", 0.28, 1.0),
        "glass": pl.material("glass", "#17181a", 0.03),
        "glow": pl.material("glow", "#ffffff", 0.35, tex=f"{a}/h500_glow.png"),
        "cable": pl.material("cable", "#1b1b1d", 0.62),
    }
    m["dark"], m["galv"] = m["black"], m["steel"]
    m[
        "white"
    ].use_backface_culling = True  # sheet with both sides modelled: its hidden backs lie edge-on behind the fronts
    m["gloss"].use_backface_culling = True  # border of the glass: its back lies along the edge of the white front
    p = m["glass"].node_tree.nodes["Principled BSDF"]
    p.inputs["Alpha"].default_value = 0.16
    m["glass"].blend_method = "BLEND"
    nt = m["glow"].node_tree
    p, t = nt.nodes["Principled BSDF"], next(n for n in nt.nodes if n.type == "TEX_IMAGE")
    key = "Emission Color" if "Emission Color" in p.inputs else "Emission"
    nt.links.new(t.outputs["Color"], p.inputs[key])
    p.inputs["Emission Strength"].default_value = 1.05
    m["glow"]["noao"] = True
    return m


# --- helpers shared by the h500_* files ----------------------------------------


def tint(ob, m, arts, name):
    """Paint an object with one swatch of the print sheet: saves a material, so a draw call."""
    u0, v0, u1, v1 = arts["sw_" + name][0]
    ob.data.materials.clear()
    ob.data.materials.append(m["print"])
    lay = pl.layer(ob.data, "art").data
    lay.foreach_set("uv", [(u0 + u1) / 2, (v0 + v1) / 2] * len(lay))
    return ob


def frame(name, outer, inner, axis, a, b, mat, edge=0.4, back=False):
    """Flat ring between two outlines of as many points, from depth a to its face at b, outer rim softened by `edge`."""
    on = {"x": geo.yz, "y": geo.xz, "z": geo.xy}[axis]
    s = math.copysign(edge, b - a)
    cx, cz = (sum(p[i] for p in outer) / len(outer) for i in (0, 1))

    def shrink(p):
        return [
            (x - math.copysign(min(edge, abs(x - cx)), x - cx), z - math.copysign(min(edge, abs(z - cz)), z - cz))
            for x, z in p
        ]

    loops = [on(outer, a), on(outer, b - s), on(shrink(outer), b), on(inner, b), on(inner, a)]
    if back:
        loops.append(on(outer, a))
    return geo.loft(name, loops, mat, False, False)


def rect(x0, z0, x1, z1, r=0.01, seg=3):
    if not seg:
        return [
            (max(x0, x1), min(z0, z1)),
            (max(x0, x1), max(z0, z1)),
            (min(x0, x1), max(z0, z1)),
            (min(x0, x1), min(z0, z1)),
        ]
    return geo.rrect(abs(x1 - x0), abs(z1 - z0), r, seg, (x0 + x1) / 2, (z0 + z1) / 2)


def ring(r, n=24, cx=0.0, cz=0.0, a=0.0):
    return [(cx + r * math.cos(a + 2 * math.pi * i / n), cz + r * math.sin(a + 2 * math.pi * i / n)) for i in range(n)]


def flat(name, pts, axis, at, mat, want):
    """A single polygon that looks along `want`."""
    on = {"x": geo.yz, "y": geo.xz, "z": geo.xy}[axis]
    return geo.face(name, on(pts, at), want, mat)


def lathe(name, prof, axis, mat, at=(0, 0), n=20, cap0=False, cap1=True):
    """Turned part: prof is [(radius, depth)]."""
    on = {"x": geo.yz, "y": geo.xz, "z": geo.xy}[axis]
    return geo.loft(name, [on(ring(r, n, *at), d) for r, d in prof], mat, cap0, cap1)


def picture(m, arts, name, w, h, c, right, up, mat="print"):
    return geo.decal("p_" + name, w, h, c, right, up, m[mat], arts[name][0])


def quarters(m, arts, name, half, c, right, up, mat="decal"):
    """Four mirrored quarters round a centre; the sheet has the upper left one."""
    c, r, u = geo.Vector(c), geo.Vector(right), geo.Vector(up)
    u0, v0, u1, v1 = arts[name][0]
    out = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            q = (u0, v0, u1, v1) if sx < 0 else (u1, v0, u0, v1)
            q = q if sy > 0 else (q[0], v1, q[2], v0)
            out.append(geo.decal("perf", half, half, c + r * sx * half / 2 + u * sy * half / 2, r, u, m[mat], q))
    return out


def cross_screw(m, arts, c, axis="y", out=1, r=3.4, tall=1.9):
    """Black pan-head screw with its cross; c is the point on the sheet it sits on."""
    i = "xyz".index(axis)
    uv = [c[k] for k in range(3) if k != i]
    d = c[i]
    ob = lathe(
        "scr",
        [(r, d - out * 0.3), (r, d + out * tall * 0.45), (r * 0.8, d + out * tall * 0.9), (r * 0.5, d + out * tall)],
        axis,
        m["black"],
        uv,
        12,
    )
    q = r * 0.55
    n = [0, 0, 0]
    n[i] = out
    face = d + out * (tall + 0.03)
    a = [
        flat("sx", w, axis, face, m["black"], n)
        for w in (
            rect(uv[0] - q, uv[1] - q * 0.24, uv[0] + q, uv[1] + q * 0.24, 0.01, 0),
            rect(uv[0] - q * 0.24, uv[1] - q, uv[0] + q * 0.24, uv[1] + q, 0.01, 0),
        )
    ]
    return [ob, *(tint(s, m, arts, "void") for s in a)]


def thumbscrew(m, arts, c, axis="y", out=1, r=5.0, tall=6.5):
    """Knurled black thumbscrew with a cross recess."""
    i = "xyz".index(axis)
    uv = [c[k] for k in range(3) if k != i]
    d = c[i]
    on = {"x": geo.yz, "y": geo.xz, "z": geo.xy}[axis]
    n = 28

    def star(r0, r1, z):
        return on(
            [
                (
                    uv[0] + (r1 if k % 2 else r0) * math.cos(2 * math.pi * k / n),
                    uv[1] + (r1 if k % 2 else r0) * math.sin(2 * math.pi * k / n),
                )
                for k in range(n)
            ],
            d + out * z,
        )

    loops = [
        star(r * 0.72, r * 0.72, 0),
        star(r * 0.72, r * 0.72, 1.4),
        star(r * 0.93, r, 1.6),
        star(r * 0.93, r, tall - 0.5),
        star(r * 0.86, r * 0.86, tall),
    ]
    ob = geo.loft("thumb", loops, m["black"], False, True)
    q = r * 0.5
    nn = [0, 0, 0]
    nn[i] = out
    a = [
        flat("sx", w, axis, d + out * (tall + 0.03), m["black"], nn)
        for w in (
            rect(uv[0] - q, uv[1] - 0.6, uv[0] + q, uv[1] + 0.6, 0.01, 0),
            rect(uv[0] - 0.6, uv[1] - q, uv[0] + 0.6, uv[1] + q, 0.01, 0),
        )
    ]
    return [ob, *(tint(s, m, arts, "void") for s in a)]


# --- skin ----------------------------------------------------------------

VENT = (0.4, 93.5)  # middle of the top vent: x, y
PY = B - 400.5  # depth of the row of top ports


def px(v):
    """Top ports: x from the distance to the right-hand side."""
    return W - v


def skin(m, arts):
    out = []
    body = geo.box("skin", (2 * W, B - F, TOP - Z0), (0, 0, Z0), m["white"], 1.3, 2)
    big = 400
    # hollow it, open to the right, the rear and below; then the window of the left side
    geo.cut(body, [geo.box("c", (2 * big, big * 2, TOP - T + big), (-W + T + big, F + T + big, -big), m["white"], 0)])
    geo.cut(body, [geo.box("c", (60, 600, TOP - 1.5 - SHROUD), (-W, F + 1.0 + 300, SHROUD), m["white"], 0)])
    h = holes.TOP_HALF
    cuts = [geo.box("c", (2 * h, 2 * h, 20), (VENT[0], VENT[1], TOP - 10), m["white"], 0),
            geo.cylinder("c", 8.6, TOP - 9, TOP + 9, "z", m["white"], (px(38.6), PY), 40)]  # fmt: skip
    cuts += [geo.box("c", (6.8, 13.4, 20), (px(v), PY, TOP - 10), m["white"], 0) for v in (59, 75)]
    cuts += [
        geo.cylinder("c", r, TOP - 9, TOP + 9, "z", m["white"], (px(v), PY), 24)
        for v, r in ((89.5, 3.4), (104.5, 3.4), (117.5, 1.5))
    ]
    geo.cut(body, cuts)
    out.append(body)
    out += quarters(m, arts, "topq2", h, (*VENT, TOP - 1.1), (0, 1, 0), (-1, 0, 0))
    out += quarters(m, arts, "topq", h, (*VENT, TOP - 0.02), (0, 1, 0), (-1, 0, 0))
    out.append(picture(m, arts, "frontmark", 47, 12.9, (0, F - 0.06, 76), (1, 0, 0), (0, 0, 1), "decal"))
    out.append(geo.box("rail2", (1.2, B - F - 44, 14), (W - 8.6, 10, TOP - T - 17), m["black"], 0))
    return out + ports(m, arts)


def ports(m, arts):
    out = []
    x = px(38.6)
    z = TOP
    # power button: lit ring in the skin, white cap a hair proud of it
    out.append(
        lathe("pw1", [(8.6, z - 0.5), (8.55, z - 1.3), (6.9, z - 1.3)], "z", m["gloss"], (x, PY), 40, False, False)
    )
    glow = frame("pwg", ring(8.15, 40, x, PY), ring(7.4, 40, x, PY), "z", z - 2, z - 0.2, m["glow"], 0.01)
    u = arts["g_pwr"][0]
    lay = pl.layer(glow.data, "art").data
    lay.foreach_set("uv", [(u[0] + u[2]) / 2, (u[1] + u[3]) / 2] * len(lay))
    out.append(glow)
    out.append(
        lathe("pwcap", [(7.0, z - 4), (7.0, z + 0.05), (6.6, z + 0.45), (3, z + 0.5)], "z", m["white"], (x, PY), 40)
    )
    for v in (59, 75):
        c = (px(v), PY)
        o, i = (
            rect(c[0] - 3.15, c[1] - 6.55, c[0] + 3.15, c[1] + 6.55, 0.4, 1),
            rect(c[0] - 2.5, c[1] - 6.1, c[0] + 2.5, c[1] + 6.1, 0.3, 1),
        )
        out.append(
            geo.loft(
                "usbs",
                [geo.xy(o, z - 8), geo.xy(o, z - 0.8), geo.xy(i, z - 0.8), geo.xy(i, z - 5)],
                m["steel"],
                False,
                False,
            )
        )
        out.append(picture(m, arts, "usbp", 5, 12.2, (*c, z - 4.4), (-1, 0, 0), (0, -1, 0)))
    for v in (89.5, 104.5):
        c = (px(v), PY)
        out.append(
            lathe(
                "jk",
                [(3.35, z - 4), (3.35, z - 0.4), (3.1, z - 0.1), (2.5, z - 0.1), (2.3, z - 0.5), (2.3, z - 4)],
                "z",
                m["steel"],
                c,
                22,
                False,
                False,
            )
        )
        out.append(tint(flat("jh", ring(2.35, 14, *c), "z", z - 2.2, m["black"], (0, 0, 1)), m, arts, "void"))
    out.append(
        tint(
            lathe("led", [(1.5, z - 3), (1.5, z - 0.5), (0.8, z - 0.2)], "z", m["black"], (px(117.5), PY), 14),
            m,
            arts,
            "grey",
        )
    )
    for v, s in ((89.5, "phones"), (104.5, "mic"), (117.5, "drive")):
        out.append(picture(m, arts, "sym_" + s, 4.4, 4.75, (px(v), PY - 8.2, z + 0.04), (1, 0, 0), (0, 1, 0), "decal"))
    return out


# --- doors ---------------------------------------------------------------


def right_door(m, arts):
    """Steel right side: a tray with folded edges, 8 x 102 holes near its front edge, two tabs folded onto the rear.
    It ends 4 mm short of the rear edge: the black wall shows there, and only the tabs cross it."""
    y0, y1, z0, z1 = F + 2.6, B - 4.0, Z0 + 2.4, TOP - 2.6
    o = rect(y0, z0, y1, z1, 3.0, 3)
    s = rect(y0 + 0.7, z0 + 0.7, y1 - 0.7, z1 - 0.7, 2.6, 3)
    va, vb = F + 13.0, F + 13.0 + 8 * holes.SIDE_P
    za = TOP - 14 - 6 * holes.SIDE_ROWS * holes.SIDE_P
    hole = rect(va, za, vb, TOP - 14, 0.01, 3)
    # the fold runs back as a wedge: an inner wall square to the front, or a hem's rim, would lie edge-on right behind the white
    # front, and its depth is then too steep to sort. One closed skin, so that its hidden backs can be left out.
    k = rect(y0 + 2, z0 + 2, y1 - 2, z1 - 2, 2.0, 3)
    loops = [
        geo.yz(o, W - 11),
        geo.yz(o, W - 2.2),  # the closed version drops what lies deeper in the gap round the door
        geo.yz(o, W - 0.7),
        geo.yz(s, W),
        geo.yz(hole, W),
        geo.yz(hole, W - T),
        geo.yz(k, W - T),
    ]
    out = [geo.loft("door", loops, m["white"], closed=True)]
    ph = holes.SIDE_ROWS * holes.SIDE_P
    for name, x in (("side2", W - 1.1), ("side", W - 0.02)):
        for k in range(6):
            out.append(
                picture(
                    m, arts, name, vb - va, ph, (x, (va + vb) / 2, za + (k + 0.5) * ph), (0, 1, 0), (0, 0, 1), "decal"
                )
            )
    # black filter frame with its mesh behind the holes: a short round-cornered window, then six long ones, bars between them
    z = TOP - 16
    for i in range(7):
        h = 30.0 if i == 0 else (TOP - 16 - 30 - za) / 6 - 6
        top, low = (TOP - 9 if i == 0 else z + 3), (za - 5 if i == 6 else z - h - 3)
        out.append(
            frame(
                "mesh",
                rect(va - 4, low, vb + 4, top, 0.5, 2),
                rect(va + 2, z - h, vb - 2, z, 3.5, 2),
                "x",
                W - 9.2,
                W - 10,
                m["black"],
                0.2,
            )
        )
        z -= h + 6
    out.append(
        tint(
            flat("mesh2", rect(va - 2, za - 3, vb + 2, TOP - 12, 1, 1), "x", W - 9.5, m["black"], (1, 0, 0)),
            m,
            arts,
            "void",
        )
    )
    for v0, v1 in ((60, 102.5), (332, 375)):
        z1_, z0_ = TOP - v0, TOP - v1
        poly = [(W - 0.4, z0_), (W - 0.4, z1_), (W - 7, z1_), (W - 11, z1_ - 5), (W - 11, z0_ + 5), (W - 7, z0_)]
        out.append(geo.box("tabs", (T, 6.6, z1_ - z0_), (W - 0.05 - T / 2, B - 2.4, z0_), m["white"], 0.25, 1))
        out.append(geo.prism("tab", poly, "y", B - 0.4, B + 0.9, m["white"], 0.25, 1))
        out += thumbscrew(m, arts, (W - 6, B + 0.9, (z0_ + z1_) / 2), r=3.6, tall=6.0)
    return out


def glass_door(m, arts):
    """4 mm tempered glass with its black printed border and the black steel strip along the rear edge."""
    x = -W
    y0, y1, z0, z1 = F + 1.6, B - 2.2, SHROUD + 1.0, TOP - 2.8
    o = rect(y0, z0, y1, z1, 2.0, 3)
    s = rect(y0 + 0.5, z0 + 0.5, y1 - 0.5, z1 - 0.5, 1.8, 3)
    w = rect(y0 + 28, z0 + 5, y1 - 12, z1 - 20, 2.0, 3)
    rim = geo.loft(
        "gborder", [geo.yz(o, x + 4), geo.yz(o, x + 0.5), geo.yz(s, x), geo.yz(w, x)], m["gloss"], False, False
    )
    e = rect(y0 + 12, z0 + 1, y1, z1, 2.0, 3)  # its black back keeps clear of the white front, which hides it edge-on
    inner = tint(geo.loft("gback", [geo.yz(e, x + 4), geo.yz(w, x + 4)], m["black"], False, False), m, arts, "dark")
    pane = flat("pane", w, "x", x, m["glass"], (-1, 0, 0))
    out = [rim, inner, pane]
    # strip that carries the thumbscrew at the top of the rear edge
    out.append(geo.box("gstrip", (4.6, 1.6, z1 - z0), (x + 2.4, y1 + 0.9, z0), m["black"], 0.3, 1))
    out.append(geo.box("gtab", (11, 1.4, 22), (x + 5.8, B + 0.2, z1 - 27), m["black"], 0.4, 1))
    out += thumbscrew(m, arts, (x + 6.2, B + 0.9, z1 - 15), r=3.8, tall=6.0)
    return out


def feet(m, arts):
    out = []
    for y in (F + 60, B - 63):
        for x in (-W + 18, W - 18):
            lo, hi = geo.rrect(20, 41, 2.5, 2, x, y), geo.rrect(21, 54, 2.5, 2, x, y)
            mid = geo.rrect(20.6, 48, 2.5, 2, x, y)
            out.append(
                geo.loft(
                    "foot",
                    [
                        geo.xy(geo.rrect(18, 39, 2, 2, x, y), 0),
                        geo.xy(lo, 1.2),
                        geo.xy(mid, 13),
                        geo.xy(hi, 24),
                        geo.xy(hi, Z0 + 0.4),
                    ],
                    m["black"],
                )
            )
    return out


def underside(m, arts):
    """The filter under the power supply with its 3 x 3 windows, the filter strip at the front, the three grooves the drive cage
    slides in and the pressed line between them. Along and across are shares of the bottom plate, read off kotelo-pohja.jpg."""
    out = []

    def at(u, v):  # u from the rear, v from the glass side
        return -W + 2 * W * v, B - (B - F) * u

    def slab(name, u0, u1, v0, v1, lo, sheet=None):
        (x0, y0), (x1, y1) = at(u0, v0), at(u1, v1)
        if sheet:
            return tint(flat(name, rect(x0, y0, x1, y1, 1.5, 2), "z", lo, m["black"], (0, 0, -1)), m, arts, sheet)
        return geo.box(name, (x1 - x0, y0 - y1, 26.1 - lo), ((x0 + x1) / 2, (y0 + y1) / 2, lo), m["black"], 0)

    for us, vs in (
        ((0.012, 0.04, 0.15, 0.18, 0.29, 0.31, 0.42, 0.447), (0.16, 0.19, 0.385, 0.44, 0.62, 0.66, 0.845, 0.87)),
        ((0.905, 0.915, 0.965, 0.975), (0.13, 0.145, 0.38, 0.4, 0.62, 0.64, 0.855, 0.87)),
    ):
        out.append(slab("fvoid", us[0], us[-1], vs[0], vs[-1], 25.8, "void"))
        for a, b in zip(us[::2], us[1::2], strict=True):  # bars across, then the short ones between them
            out.append(slab("fbar", a, b, vs[0], vs[-1], 24.2))
        for a, b in zip(us[1:-1:2], us[2:-1:2], strict=True):
            out += [slab("fbar", a, b, c, d, 24.2) for c, d in zip(vs[::2], vs[1::2], strict=True)]
    for v in (0.25, 0.335, 0.555):
        out.append(slab("groove", 0.59, 0.895, v - 0.008, v + 0.008, 25.8, "void"))
    out += [slab("crease", 0.462, 0.467, 0.16, 0.89, 25.3), slab("crease", 0.467, 0.89, 0.885, 0.89, 25.3)]
    return out


def far_backs(m, arts):
    """See h500_rear.far_backs: the same behind the top vent."""
    h = holes.TOP_HALF
    return [
        tint(
            flat("fb", rect(VENT[0] - h, VENT[1] - h, VENT[0] + h, VENT[1] + h), "z", TOP - 5, m["black"], (0, 0, 1)),
            m,
            arts,
            "void",
        )
    ]


def far(m):
    """Silhouette with a real, hollow window: skin, tray, card, radiator and cable bar as plain blocks."""
    k = m["black"]
    b = [geo.box("f", (2 * W, 6, TOP - Z0), (0, F + 3, Z0), k, 0), geo.box("f", (2 * W, B - F - 6, 6), (0, 3, TOP - 6), k, 0),
         geo.box("f", (2 * W, B - F - 6, SHROUD - Z0), (0, 3, Z0), k, 0),
         geo.box("f", (40, B - F - 6, TOP - 6 - SHROUD), (W - 20, 3, SHROUD), k, 0),
         geo.box("f", (2 * W - 40, 6, TOP - 6 - SHROUD), (-20, B - 3, SHROUD), k, 0),
         geo.box("f", (3, 27, TOP - 6 - SHROUD), (-W + 1.5, F + 19.5, SHROUD), k, 0),
         geo.box("f", (3, 14, TOP - 6 - SHROUD), (-W + 1.5, B - 13, SHROUD), k, 0),
         geo.box("f", (3, B - F - 47, 18), (-W + 1.5, 6, TOP - 24), k, 0),
         geo.box("f", (120, 294, 44), (2, 58, 207), k, 0), geo.box("f", (126, 52, 276), (-5, -156, 127), k, 0),
         geo.box("f", (30, 52, 310), (65, -88, SHROUD), k, 0), geo.box("f", (118, 28, 118), (-35, 193, 293), k, 0),
         geo.box("f", (110, 118, 28), (0, 93, 427), k, 0), geo.box("f", (48, 80, 80), (47, 83, 294), k, 0),
         geo.box("f", (46, 36, 134), (50, 8, 275), k, 0)]  # fmt: skip
    b += [geo.box("f", (20, 48, Z0), (x, y, 0), k, 0) for x in (-W + 18, W - 18) for y in (F + 60, B - 63)]
    return b
