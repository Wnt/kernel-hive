"""Macintosh 21" Color Display (1991), Apple's largest display of its day with 1152 x 870 points. Own frame: x = 0 the middle, front at -y,
z = 0 the lower edge of the chin; the whole head stands LIFT over the desk. Sizes: Service Source (498 W x 470 H x 530 D mm, picture 371 x 280 mm);
shapes from its drawings and Apple's own picture. Item by item: wgs95.sources.md."""

import math

import geo
import ports
from apple_art import rainbow
from machines.quadra800_marks import SERIF, Label, din_face, icon, vivid
from parts import mark

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = Vector = None

HW, LIFT = 249.0, 44.0
SAG, REAR = 22.0, 23.0  # bow of the front and of the rear face
H, STEP = 426.0, 31.0  # height of the front, of the chin
SEAM, BAND, ARC = 84.0, 94.0, 196.0  # y of the seam, of the shoulder's start, of its middle
BOXW, BOXY, BZ0, BZ1 = 208.0, 485.0, 56.0, 352.0
RASTER, TUBE_R, GZ = (371.0, 280.0), 1300.0, 232.0
OPEN = (389.0, 296.0)
KNOBS = ((-175.0, "contrast"), (-111.0, "sun"))
KZ, KR, KH = 8.6, 14.4, 2.0
BAR = (142.0, 188.0, 8.0, 23.6)
MAINS, VIDEO = (-152.0, 108.0), (124.0, 104.0)
NOTCH = (-104.0, 29.0, 46.0)


def bow(x):
    return -SAG * (1 - (x / HW) ** 2)


def rear(x):
    return BOXY + REAR * (1 - (x / BOXW) ** 2)


def on_front(parts, x, z, out=0.0):
    deg = math.degrees(math.atan(2 * SAG * x / HW**2))
    for o in parts:
        geo.move(o, (x, bow(x) - out, z), (0, 0, deg))
    return parts


def on_rear(parts, x, z, out=0.0):
    deg = -math.degrees(math.atan(2 * REAR * x / BOXW**2))
    for o in parts:
        geo.move(o, (x, rear(x) + out, z), (0, 0, deg))
    return parts


def curved(w, h, r, cz, y, n=14, seg=2):
    return [Vector((x, bow(x) + y, z)) for x, z in geo.rrect_n(w, h, r, seg, n, 0, cz)]


def strip(x0, x1, f, d0, d1, n=16):
    xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    return [(x, f(x) + d0) for x in xs] + [(x, f(x) + d1) for x in reversed(xs)]


def bezel(m):
    cz, h, w = (STEP + 1.6 + H) / 2, H - STEP - 1.6, 2 * HW
    ow, oh = OPEN
    lp = [geo.xz(geo.rrect_n(w - 1.2, h, 4, 2, 14, 0, cz), SEAM), curved(w, h, 4.4, cz, 4.2), curved(w - 1.1, h - 1.1, 4.0, cz, 1.3), curved(w - 4.2, h - 4.2, 3.0, cz, 0.0),
          curved(ow + 18, oh + 17, 5.0, GZ, 0.0), curved(ow + 16, oh + 15, 4.4, GZ, 0.8), curved(ow, oh, 3.0, GZ, 9.0), curved(ow - 0.8, oh - 0.8, 3.0, GZ, 10.2), curved(ow - 0.8, oh - 0.8, 3.0, GZ, 21)]  # fmt: skip
    return geo.loft("bezel", lp, m["case"], True, False)


def swelling(m, x):
    """One of the two swellings of the chin: a flat dome that dips below the chin's edge."""
    rings = [
        (KR, 7.0),
        (KR, 0.9),
        (KR - 0.4, 0.2),
        (KR - 1.6, -0.4),
        (KR - 4.2, -1.1),
        (KR - 7.6, -1.7),
        (KR - 11, -KH),
        (1.0, -KH - 0.05),
    ]
    n = 32
    ob = geo.loft(
        "caps_swelling",
        [
            [Vector((r * math.cos(2 * math.pi * i / n), y, r * math.sin(2 * math.pi * i / n))) for i in range(n)]
            for r, y in rings
        ],
        m["case"],
    )
    geo.shade(ob, math.radians(60))
    return ob


def chin(m, arts):
    k, p = m["case"], []
    ob = geo.prism(
        "chin",
        [(x, bow(x) + 4.6) for x in (-HW + 1.2 + (2 * HW - 2.4) * i / 24 for i in range(25))]
        + [(HW - 1.2, SEAM), (-HW + 1.2, SEAM)],
        "z",
        0,
        STEP - 1.2,
        k,
    )
    geo.bevel(ob, 2.4, 3, 40)
    x0, x1, z0, z1 = BAR
    geo.cut(ob, [geo.prism("c", strip(x0, x1, bow, -6, 13, 4), "z", z0, z1, None)], m["gap"])
    b = geo.prism("frontbar", strip(x0 + 0.9, x1 - 0.9, bow, 3.7, 12, 4), "z", z0 + 0.9, z1 - 0.9, k)
    geo.bevel(b, 1.0, 2, 40)
    p += [ob, b, geo.prism("chinstep", strip(-HW + 3, HW - 3, bow, 7.0, 40), "z", STEP - 3, STEP + 2.6, m["gap"])]
    for x, ic in KNOBS:
        q = [
            swelling(m, x),
            geo.cylinder("wheel", 12.6, 9, 22, "y", m["wheel"], (0, -2.4), 20),
            mark(m, arts, "s_" + ic, 5.6, (0, -KH - 0.1, 0)),
        ]
        p += on_front(q, x, KZ, -4.6)
    p += on_front([mark(m, arts, "s_apple", 11.8, (0, -0.1, 0))], -200.0, 57.0)
    p += on_front([geo.box("lampmon", (13.6, 0.9, 2.5), (0, -0.1, -1.25), m["ledoff"], 0.2, 1)], 178.0, 57.4)
    return p


def shell(m):
    """Rear cover: rim, shoulders that sweep in to the grooved box, bowed back."""
    k, p, w = m["case"], [], 2 * HW
    cz = H / 2
    p.append(
        geo.loft(
            "seam",
            [geo.xz(geo.rrect(w - 5, H - 5, 3, 2, 0, cz), y) for y in (SEAM - 2, SEAM + 3)],
            m["gap"],
            False,
            False,
        )
    )
    p.append(
        geo.loft(
            "rim",
            [
                geo.xz(geo.rrect(a, b, 4, 3, 0, cz), y)
                for a, b, y in (
                    (w - 6, H - 6, SEAM + 1.2),
                    (w - 1.0, H - 1.0, SEAM + 1.6),
                    (w, H, SEAM + 2.6),
                    (w, H, BAND),
                )
            ],
            k,
        )
    )
    sg = ARC - BAND
    big = ((HW - 0.5) ** 2 + sg * sg) / (2 * sg)
    arc = [
        ((HW - 0.5) * (1 - i / 20), ARC - big + math.sqrt(big * big - ((HW - 0.5) * (1 - i / 20)) ** 2))
        for i in range(41)
    ]
    sh = geo.prism("shoulder", arc, "z", 0.4, H - 0.4, k)
    y1, up, dn = 262.0, (H - BZ1) / sg, BZ0 / sg
    geo.cut(
        sh,
        [
            geo.prism(
                "c", [(BAND, H - 0.4), (y1, H - up * (y1 - BAND)), (y1, H + 60), (BAND, H + 60)], "x", -300, 300, None
            )
        ],
        k,
    )
    geo.cut(
        sh, [geo.prism("c", [(BAND, 0.4), (y1, dn * (y1 - BAND)), (y1, -60), (BAND, -60)], "x", -300, 300, None)], k
    )
    p.append(sh)
    return p


def back_box(m, arts):
    k = m["case"]
    xs = [BOXW - 2 * BOXW * i / 24 for i in range(25)]
    ob = geo.prism("backbox", [(-BOXW, 112), (BOXW, 112)] + [(x, rear(x)) for x in xs], "z", BZ0, BZ1, k)
    geo.bevel(ob, 4.0, 3, 40)
    g, d = 2.4, 2.2
    sides = []
    for i in range(24):
        z = BZ1 - 13 - 11.5 * i
        for s in (-1, 1):
            sides.append(geo.box("c", (d * 2, 380, g), (s * BOXW, 112 + 190, z - g / 2), None, 0))
    geo.cut(ob, sides, k)
    geo.cut(
        ob,
        [
            geo.prism(
                "c",
                strip(-BOXW + 12, BOXW - 12, rear, -d, 9, 12),
                "z",
                BZ1 - 13 - 11.5 * i - g / 2,
                BZ1 - 13 - 11.5 * i + g / 2,
                None,
            )
            for i in range(12)
        ],
        k,
    )
    tops = []
    for i in range(33):
        x = (i - 16) * 12.2
        tops.append(geo.box("c", (g, rear(x) - 6 - 180, 2 * d), (x, (rear(x) - 6 + 180) / 2, BZ1 - d), None, 0))
    geo.cut(ob, tops, k)
    x0, x1, top = NOTCH
    geo.cut(ob, [geo.box("c", (x1 - x0, 90, top + 20), ((x0 + x1) / 2, 500, BZ0 - 20), None, 0)], k)
    well = on_rear([geo.prism("c", geo.rrect(29, 62, 8, 4), "y", -16, 9, None)], *MAINS) + on_rear(
        [geo.prism("c", geo.rrect(17, 50, 6, 4), "y", -11, 9, None)], *VIDEO
    )
    well += on_rear([geo.cylinder("c", 8.4, -7, 9, "y", None, (0, 0), 24)], MAINS[0], 158.0) + on_rear(
        [geo.cylinder("c", 7.0, -5, 9, "y", None, (0, 0), 24)], VIDEO[0], 146.0
    )
    geo.cut(ob, well, k)
    return [ob, *back_parts(m, arts)]


def back_parts(m, arts):
    p = []
    # mains inlet on its end in the lower part of the well, the power switch over it
    y = -7.0
    f = ports.iec_outline(27.4, 19.6, 5.0)
    b = geo.prism("inletb", geo.rrect(31, 23.6, 1.2, 2), "y", -15.8, y, m["black"])
    geo.cut(b, [geo.prism("c", f, "y", -14.4, 3, None)], m["black"])
    q = [
        b,
        *(
            geo.box("blade", (2.0, 6.4, 4.0), (dx, y - 4.2, dz - 2.0), m["steel"], 0.4, 1)
            for dx, dz in ((-7, 2.0), (7, 2.0), (0, -2.4))
        ),
    ]
    for o in q:
        geo.move(o, (0, 0, -14.4), (0, 90, 0))
    q += [geo.box("rockerwell", (20, 1.2, 24), (0, -15.4, 6.0), m["black"], 0), geo.hull("rocker", [(-7, -15, 7.4), (7, -15, 7.4), (7, -15, 28.6), (-7, -15, 28.6)], [(-7, -8.6, 8.4), (7, -8.6, 8.4), (7, -11.6, 27.6), (-7, -11.6, 27.6)], m["black"], 0.6, 2)]  # fmt: skip
    p += on_rear(q, *MAINS)
    p += on_rear([geo.cylinder("backbutton", 6.8, -7, -0.6, "y", m["button"], (0, 0), 24, 0.6)], MAINS[0], 158.0)
    p += on_rear([geo.cylinder("backbutton", 5.6, -5, -0.8, "y", m["button"], (0, 0), 24, 0.6)], VIDEO[0], 146.0)
    v = ports.dsub({**m, "print": m["plate"], "dark": m["black"]}, arts, 15, 0, 0, -10.4, "db15", posts=False)
    for o in v:
        geo.move(o, (0, 0, 0), (0, 90, 0))
    p += on_rear(v, *VIDEO)
    w, h, z = 134.0, 74.0, 172.0
    p.append(
        geo.wrap_decal(
            "p_drating",
            lambda u, t: (-14 - u * w, rear(-14 - u * w) + 0.14, z + t * h),
            m["plate"],
            arts["s_rating"][0],
            10,
            1,
        )
    )
    p.append(mark(m, arts, "s_wave", 8.0, (-131.0, rear(-131) + 0.1, 92.0), (-1, 0.13, 0)))
    p.append(mark(m, arts, "s_video", 8.0, (107.0, rear(107) + 0.1, 104.0), (-1, -0.11, 0)))
    return p


def dee(r, back, half, z, n=24, cy=165.0, rib=0.0):
    """D plan of the foot: round in front, square behind."""
    pts = [(half, back)]
    pts += [
        (
            (r + (rib if i % 2 else 0)) * math.cos(math.radians(-180 * i / n)),
            cy + (r + (rib if i % 2 else 0)) * math.sin(math.radians(-180 * i / n)),
        )
        for i in range(n + 1)
    ]
    return geo.xy([*pts, (-half, back)], z)


def stand(m, arts):
    k, p = m["case"], []
    r, back = 163.0, 350.0
    p.append(
        geo.loft(
            "foot",
            [
                dee(a, back + a - r, a, z)
                for a, z in (
                    (r - 1.6, 0.8),
                    (r, 2.4),
                    (r, 8.8),
                    (r - 1.4, 9.2),
                    (r - 1.4, 10.2),
                    (r, 10.6),
                    (r, 17.0),
                    (r - 1.8, 18.8),
                )
            ],
            k,
        )
    )
    a = r - 9
    p.append(geo.loft("turntable", [dee(a, 300, a, z, 120, rib=1.5) for z in (18.6, 44)], k))
    p.append(geo.loft("swivelgap", [dee(r - 6, 320, r - 6, z) for z in (17.8, 19.6)], m["gap"]))
    p.append(
        geo.loft(
            "cradle",
            [
                [Vector((x, y, z)) for x, y in ((-126, 150), (126, 150), (126, 398), (-126, 398))]
                for z in (40, LIFT + BZ0 + 3)
            ],
            k,
        )
    )
    p.append(geo.box("cradlefoot", (252, 52, 13), (0, 322, 17), k, 1.0, 1))
    for x, y in ((-104, 100), (104, 100), (-120, 320), (120, 320), (0, 40)):
        p.append(geo.box("pad", (24, 14, 0.8), (x, y, 0), m["pad2"], 0))
    # three bus sockets: two in front, one behind
    for t in (-128, -52):
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
        q = [
            ports.turned(
                "busring",
                [(ports.circle(5.3, 20), 0.12), (ports.circle(4.7, 20), 0.12), (ports.circle(4.7, 20), -0.4)],
                m["gap"],
            ),
            ports.plate("busface", ports.circle(4.75, 20), 0, 0, 0.06, m["plate"], arts["s_din"][0], (9.6, 9.6)),
        ]
        for o in q:
            geo.move(o, (0, 0, 0), (0, 0, t - 90))
            geo.move(o, (r * c, 165 + r * s, 9.6))
        p += q
    p += [
        ports.turned(
            "busring",
            [(ports.circle(5.3, 20), 350.12), (ports.circle(4.7, 20), 350.12), (ports.circle(4.7, 20), 349)],
            m["gap"],
            0,
            9.6,
        ),
        ports.plate("busface", ports.circle(4.75, 20), 0, 9.6, 350.06, m["plate"], arts["s_din"][0], (9.6, 9.6)),
    ]
    return p


def display(m, arts):
    body = [bezel(m), *chin(m, arts), *shell(m), *back_box(m, arts)]
    ow, oh = OPEN
    glass, edge = geo.crt_face(ow + 5, oh + 5, TUBE_R, 0.0, GZ, RASTER, m["screen"], m["tube"], 14, 1.0, 4)
    for o in (glass, edge):
        geo.move(o, (0, bow(0) + 14.0, 0))
    back = [
        geo.loft(
            "throat",
            [curved(ow + 8, oh + 8, 3, GZ, 20.4), curved(ow - 1.0, oh - 1.0, 3, GZ, 20.4)],
            m["void"],
            False,
            False,
        ),
        geo.box("throatback", (ow + 30, 1, oh + 30), (0, 44, GZ - oh / 2 - 15), m["void"], 0),
    ]
    body += [edge, *back]
    for o in [*body, glass]:
        geo.move(o, (0, 0, LIFT))
    return [*body, *stand(m, arts)], glass


def far(m):
    k = m["case"]
    ow, oh = OPEN
    f = [
        curved(ow, oh, 3, GZ, 20, 4, 1),
        curved(ow + 8, oh + 8, 3, GZ, 0, 4, 1),
        curved(2 * HW, H, 4, H / 2, 0, 4, 1),
        geo.xz(geo.rrect_n(2 * HW - 2, H, 4, 1, 4, 0, H / 2), BAND),
    ]
    sg = ARC - BAND
    big = (HW**2 + sg * sg) / (2 * sg)
    arc = [(HW * (1 - i / 6), ARC - big + math.sqrt(big * big - (HW * (1 - i / 6)) ** 2)) for i in range(13)]
    sh = geo.loft(
        "f",
        [
            [Vector((x, y, BZ0 / sg * (y - BAND))) for x, y in arc],
            [Vector((x, y, H - (H - BZ1) / sg * (y - BAND))) for x, y in arc],
        ],
        k,
    )
    bx = geo.prism(
        "f",
        [(-BOXW, 112), (BOXW, 112)] + [(x, rear(x)) for x in (BOXW - 2 * BOXW * i / 8 for i in range(9))],
        "z",
        BZ0,
        BZ1,
        k,
    )
    out = [geo.move(o, (0, 0, LIFT)) for o in (geo.loft("f", f, k, False, True), sh, bx)]
    return [
        *out,
        geo.loft("f", [dee(163, 350, 163, z, 10) for z in (0, 18)], k),
        geo.loft("f", [dee(154, 300, 154, z, 10) for z in (18, 60)], k),
    ]


def rating():
    """134 x 74 mm: only what the sources prove; no family number, as none could be read."""
    a = Label(134, 74, 7, (214, 214, 214), (54, 56, 68))
    a.apple(5, 4, 8)
    a.text(17, 12, 'Macintosh 21" Color Display', 5.2, 74, SERIF)
    a.lines(17, 21, 4.4, 2.4, (("Apple Computer, Inc.", 30), ("Cupertino, California", 28)), SERIF)
    a.lines(17, 35, 3.6, 2.0, (("100\u2013240V~", 14), ("50\u201360 Hz", 13)))
    a.lines(17, 46, 3.0, 1.7, (("This device complies with Part 15 of the FCC Rules.", 50), ("Operation is subject to the following two conditions: (1) this", 58), ("device may not cause harmful interference, and (2) this", 54),
                               ("device must accept any interference received, including", 54), ("interference that may cause undesired operation.", 47)))  # fmt: skip
    a.rule(80, 18, 80, 70)
    a.triangle(88, 24, 6)
    a.text(94, 26, "WARNING", 2.2, 16, "Nimbus Sans")
    a.lines(
        84,
        34,
        3.0,
        1.7,
        (
            ("To prevent electrical shock,", 34),
            ("do not remove cover.", 26),
            ("No user-serviceable parts inside.", 39),
            ("Refer servicing to qualified", 34),
            ("service personnel.", 22),
        ),
    )
    return a.done()


def prints(put):
    put("s_apple", vivid(rainbow(260)))
    for n, s in (("contrast", 5), ("sun", 5), ("wave", 6.8), ("video", 6.4)):
        put("s_" + n, icon(n, s, 0.45))
    put("s_rating", rating())
    put("s_din", din_face(4, (34, 34, 36)))
