"""Case of the HP 9000 Model 370 and what its HP 7958A disc drive shares with it: the louvred front, the sheet-metal cover, the
standard HP connectors. Built round the unit's own origin; sizes in hp370_layout."""

import math

import geo
import ports as pt
from machines import hp370_layout as L
from parts import mark, wide

RIGHT = (-1, 0, 0)  # print that is read from behind


def bx(x0, x1, y0, y1, z0, z1, mat=None, r=0.0, seg=1, name="b"):
    """Box by its limits."""
    return geo.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, r, seg)


def materials(a):
    import pipeline as pl
    from machines import hp370_art as ha

    g = {"grain": a}
    keys = {"tex": f"{a}/hp370_keys.png"}
    return {
        "cream": pl.material("cream", "#cfc9ba", 0.6, **g),
        "grey": pl.material("grey", "#918d85", 0.6, **g),
        "steel": pl.material("steel", "#cdd0d1", 0.45, 0.45),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/hp370_decals.png", blend=True),
        "print": pl.material("print", "#ffffff", 0.5, tex=f"{a}/hp370_print.png"),
        **{n: pl.material(n, c, 0.5) for n, c in ha.SWATCH.items()},
        "screen": pl.material("screen", "#20262e", 0.25),
        "tube": pl.material("tube", "#1f2624", 0.22),
        "keya": pl.material("keya", "#b3b0a6", 0.55, **keys),
        "keyf": pl.material("keyf", "#8b8983", 0.55, **keys),
        "keyw": pl.material("keyw", "#d8d4c8", 0.55, **keys),
    }


def fins(top):
    """Upper edge of each fin, from the first one."""
    return [top - 14.9 - L.PITCH * i for i in range(L.FINS)]


def fin(m, x0, x1, z, f, whole):
    """One louvre: a thin bar, round at the case's own corners and square where it stops at a button or a badge."""
    w, dep = L.W / 2, 9.3
    pts = [(x1, f + dep), (x0, f + dep)]
    for x, s in ((x0, -1), (x1, 1)):
        if abs(abs(x) - w) < 0.01:
            r = 5.0
            arc = [
                (s * (w - r + r * math.sin(t)), f + r - r * math.cos(t))
                for t in (math.pi / 2, math.pi / 3, math.pi / 6, 0)
            ]
            pts += arc if s < 0 else arc[::-1]
        else:
            pts.append((x, f))
    ob = geo.prism("fin", pts, "z", z - L.FINH, z, m["cream"])
    geo.bevel(ob, 0.45, 1, 40)
    return ob


def bezel(m, arts, f, z0, first, badge, badge_z, live):
    """The moulded front, `f` its face: a hollow frame, the louvres from number `first` on, name plate, LINE key and lamp."""
    w, c = L.W / 2, m["cream"]
    top = z0 + (L.Z1 - L.Z0)
    zs = fins(top)
    hi = zs[first] + (L.PITCH - L.FINH)  # underside of the plain part above the louvres
    lo = zs[-1] - L.PITCH
    frame = bx(-w, w, f, f + L.BZ + 8, z0, top, c, 5.0, 4, "bezel")
    geo.cut(frame, [bx(-w - 5, w + 5, f + L.BZ, f + 60, z0 - 5, top + 5)], c)
    geo.cut(frame, [bx(-w + 2.6, w - 2.6, f + 2.6, f + L.BZ + 9, z0 + 2.6, top - 2.6)], m["shade"])
    geo.cut(frame, [bx(-w - 5, w + 5, f - 5, f + 9.3, lo, hi)], c)
    out = [frame]
    bx0, bx1, kx0, kx1, lx0, lx1 = -w + 13, -w + 63, -w + 14, -w + 34.6, w - 36, w - 22
    n = L.FINS
    for i in range(first, n):
        cuts = []
        if first == 0 and i < 2:
            cuts = [(bx0, bx1)]
        elif i >= n - 2:
            cuts = [(kx0 - 0.5, kx1 + 1.4)]
            if i == n - 2:
                cuts.append((lx0, lx1))
        x = -w
        for a, b in [*cuts, (w, None)]:
            out.append(fin(m, x, a, zs[i], f, False))
            x = b
    for x in (-w + 0.225 * L.W, -w + 0.497 * L.W, -w + 0.765 * L.W):
        out.append(bx(x - 0.9, x + 0.9, f + 6.0, f + 13.0, lo, hi, c, 0, 1, "rib"))
    bz = zs[0] - 3.4 if first == 0 else badge_z
    if first == 0:
        out.append(bx(bx0 + 0.2, bx1 - 0.2, f + 0.2, f + 5, bz - 4.35, bz + 4.35, m["shade"], 0, 1, "badgeback"))
    ob = geo.decal(
        "d_badge",
        50.0,
        8.7,
        ((bx0 + bx1) / 2 + (0 if first == 0 else 2.0), f - 0.15 if first else f + 0.1, bz),
        (1, 0, 0),
        (0, 0, 1),
        m["print"],
        arts[badge][0],
    )
    out.append(ob)
    key = bx(kx0, kx1, f - 1.3, f + 16, zs[n - 1] - 2.7, zs[n - 1] + 4.9, m["line"], 0.9, 2, "live_button_line")
    out.append(key)
    kz = zs[n - 1] + 1.1
    out.append(mark({"decal": m["print"]}, arts, "f_line", 7.0, ((kx0 + kx1) / 2 + 0.3, f - 1.36, kz)))
    out[-1].name = "live_button_line"
    out.append(mark(m, arts, "f_onoff", 3.4, (kx0 + 11, f - 0.06, z0 + 5.4)))
    out.append(mark(m, arts, "f_lineon", 3.4, (w - 27, f - 0.06, z0 + 5.4)))
    z = zs[n - 2]
    out.append(bx(lx0 + 2.2, lx1 - 2.0, f + 2.4, f + 14, z - 3.6, z + 1.2, m["ledoff"], 0.5, 1, "live_" + live))
    out.append(bx(-w + 3.2, w - 3.2, f + 13.4, f + 14.0, z0 + 3, top - 3, m["deep"], 0, 1, "fill_front"))
    return out


def cover(m, f, b, z0, z1, wall=1.6):
    """Top and sides of painted steel, folded in one piece, open below, in front and behind."""
    w = L.W / 2
    ob = bx(-w, w, f, b, z0, z1, m["cream"], 2.2, 2, "cover")
    geo.cut(ob, [bx(-w + wall, w - wall, f - 9, b + 9, z0 - 9, z1 - wall)], m["cream"])
    lip = []
    for s in (-1, 1):  # the folded edge that one sees at the rear
        lip.append(
            bx(
                *sorted((s * (w - 4.0), s * (w - wall + 0.1))),
                b - 5.5,
                b - 0.4,
                z0 + 1,
                z1 - 4,
                m["cream"],
                0,
                1,
                "coverlip",
            )
        )
    lip.append(bx(-w + 4, w - 4, b - 5.5, b - 0.4, z1 - 3.0, z1 - wall + 0.1, m["cream"], 0, 1, "coverlip"))
    return [ob, *lip]


# --- connectors, all looking to the rear ----------------------------------------------------------------------------------


def thumbscrew(m, arts, x, z, y, r=4.4, ln=6.5):
    """Captive screw: knurled steel head with a cross."""
    pts = [
        ((r if i % 2 else r * 0.93) * math.cos(math.pi * i / 8), (r if i % 2 else r * 0.93) * math.sin(math.pi * i / 8))
        for i in range(16)
    ]
    head = pt.turned(
        "thumb",
        [(pts, y), (pts, y + ln - 0.6), ([(a * 0.88, b * 0.88) for a, b in pts], y + ln)],
        m["steel"],
        x,
        z,
        False,
        True,
    )
    return [
        head,
        geo.decal("d_cross", r * 1.1, r * 1.1, (x, y + ln + 0.06, z), RIGHT, (0, 0, 1), m["decal"], arts["cross"][0]),
    ]


def stud(name, r, y0, y1, mat, at, n=12):
    """Low screw head looking to the rear, its edge broken by one face."""
    c = pt.circle
    return pt.turned(name, [(c(r, n), y0), (c(r, n), y1 - r * 0.16), (c(r * 0.84, n), y1)], mat, *at, False, True)


def bare(obs, y):
    """Take the faces off the unseen side of the sheets whose inner side lies at depth y: the closed machine never shows them."""
    import bmesh

    for ob in obs:
        b = bmesh.new()
        b.from_mesh(ob.data)
        gone = [f for f in b.faces if f.normal.y < -0.99 and abs(f.calc_center_median().y - y) < 0.05]
        if gone:
            bmesh.ops.delete(b, geom=gone, context="FACES")
            b.to_mesh(ob.data)
        b.free()


def bnc(m, x, z, y, nut=7.4, hexed=True):
    """BNC jack: nut, barrel with its two lugs, white insulator and gilt contact."""
    rim = pt.circle(nut, 18)
    if hexed:
        pts = pt.circle(nut, 6)
        rim = [
            tuple(a[j] + (b[j] - a[j]) * k / 3 for j in (0, 1))
            for a, b in zip(pts, pts[1:] + pts[:1], strict=True)
            for k in range(3)
        ]
    c = pt.circle
    body = pt.turned(
        "bnc",
        [
            (rim, y),
            (rim, y + 2.2),
            (c(5.4, 18), y + 2.4),
            (c(4.8, 18), y + 4.4),
            (c(4.8, 18), y + 13),
            (c(4.1, 18), y + 13),
            (c(4.1, 18), y + 5),
        ],
        m["steel"],
        x,
        z,
    )
    out = [body, pt.plate("bncface", c(4.15, 16), x, z, y + 5.1, m["shade"])]
    out.append(geo.cylinder("bncpin", 2.1, y + 5, y + 10.6, "y", m["white"], (x, z), 14))
    out.append(geo.cylinder("bncpin", 0.8, y + 10, y + 10.75, "y", m["gold"], (x, z), 8))
    for s in (-1, 1):
        out.append(
            bx(x + s * 5.2 - 0.7, x + s * 5.2 + 0.7, y + 8.6, y + 10.4, z - 0.9, z + 0.9, m["steel"], 0, 1, "lug")
        )
    return out


def ribbon(m, arts, x, z, y, black=True):
    """HP-IB socket: 24-way micro-ribbon in its steel shell between two black jack posts."""
    out = []
    a, b, i = pt.dshape(39.6, 15.0, 3.4, 2), pt.dshape(35.4, 11.4, 2.6, 2), pt.dshape(33.0, 9.4, 2.0, 2)
    out.append(
        pt.turned(
            "ribbon", [(a, y), (a, y + 1.6), (b, y + 3.4), (b, y + 9.0), (i, y + 9.0), (i, y + 3.0)], m["steel"], x, z
        )
    )
    out.append(pt.plate("ribface", i, x, z, y + 5.6, m["print"], arts["ribbon"][0], (33.0, 9.4)))
    for s in (-1, 1):
        out.append(pt.standoff(m, x + s * 23.5, z, y, 8.0, 3.9, "black" if black else "steel"))
    return out


def hil(m, x, z, y, dark=True, frame="steel"):
    """HP-HIL socket: a steel frame round the stepped opening of a 4-way modular jack."""
    w, h = 17.2, 13.0
    body = bx(x - w / 2, x + w / 2, y - 9, y + 0.7, z - h / 2, z + h / 2, m[frame], 0.3, 1, "hil")
    inner = m["black"] if dark else m["white"]
    o = [
        (-7.2, 4.7),
        (7.2, 4.7),
        (7.2, 1.5),
        (6.2, 1.5),
        (6.2, -0.6),
        (4.7, -0.6),
        (4.7, -3.4),
        (-4.7, -3.4),
        (-4.7, -0.6),
        (-6.2, -0.6),
        (-6.2, 1.5),
        (-7.2, 1.5),
    ]
    geo.cut(body, [geo.prism("c", pt.at(o, x, z), "y", y - 8, y + 5, None)], inner)
    pins = [
        bx(
            x + (i - 1.5) * 1.25 - 0.25,
            x + (i - 1.5) * 1.25 + 0.25,
            y - 7,
            y - 1.2,
            z - 3.3,
            z - 2.4,
            m["gold"],
            0,
            1,
            "hilpin",
        )
        for i in range(4)
    ]
    return [body, *pins]


def handle(m, x0, x1, z, y, out=17.0, r=2.9):
    """Bent aluminium pull."""
    q = 6.0
    pts = [
        (x0, y - 1, z),
        (x0, y + out - q, z),
        (x0 + q * 0.3, y + out - q * 0.3, z),
        (x0 + q, y + out, z),
        (x1 - q, y + out, z),
        (x1 - q * 0.3, y + out - q * 0.3, z),
        (x1, y + out - q, z),
        (x1, y - 1, z),
    ]
    return geo.tube("handle", pts, r, m["steel"], 8, 2)


def inlet(m, x, z, y, w, h, upright=True):
    """Mains inlet: black moulding with three blades. `upright`: turned a quarter, as in the computer."""
    ob = bx(x - w / 2, x + w / 2, y - 21, y + 1.2, z - h / 2, z + h / 2, m["black"], 2.4, 2, "inlet")
    o = pt.iec_outline(24.4, 17.0, 4.4)
    if upright:
        o = [(b, -a) for a, b in o]
    geo.cut(ob, [geo.prism("c", pt.at(o, x, z), "y", y - 18, y + 5, None)], m["black"])
    out = [ob]
    for a, b in ((-7, 2.0), (7, 2.0), (0, -2.0)):
        a, b, sx, sz = (b, -a, 4.0, 2.0) if upright else (a, b, 2.0, 4.0)
        out.append(
            bx(x + a - sx / 2, x + a + sx / 2, y - 18, y - 3, z + b - sz / 2, z + b + sz / 2, m["steel"], 0, 1, "blade")
        )
    return out


def fuse(m, x, z, y, r=5.4):
    c = pt.circle
    ring = pt.turned(
        "fuse",
        [(c(r, 18), y - 1), (c(r, 18), y + 1.2), (c(r * 0.82, 18), y + 1.4), (c(r * 0.82, 18), y + 0.4)],
        m["black"],
        x,
        z,
    )
    cap = pt.turned(
        "fusecap",
        [(c(r * 0.78, 18), y - 1), (c(r * 0.78, 18), y + 2.0), (c(r * 0.7, 18), y + 2.4)],
        m["fuse"],
        x,
        z,
        False,
        True,
    )
    return [ring, cap, bx(x - r * 0.5, x + r * 0.5, y + 2, y + 2.5, z - 0.8, z + 0.8, m["shade"], 0, 1, "fuseslot")]


__all__ = [
    "RIGHT",
    "bezel",
    "bare",
    "bnc",
    "bx",
    "cover",
    "fins",
    "fuse",
    "handle",
    "hil",
    "inlet",
    "mark",
    "materials",
    "ribbon",
    "stud",
    "thumbscrew",
    "wide",
]
