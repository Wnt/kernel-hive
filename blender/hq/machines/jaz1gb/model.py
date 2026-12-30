"""Iomega Jaz 1 GB, the external SCSI drive (model V1000S), on the desk beside the Intergraph TDZ 2000. Companion model ("part").

Built with y 0 at the front and z 0 at the base plate, then moved: origin on the desk under the middle, front -Y, mm. The cartridge lies in the
drive; the eject button brings it out. Sources: sources.md."""

import math

import commodore as cbm
import geo
import pipeline as pl
import ports
from parts import mark

from machines import paint
from machines.jaz1gb import art as jaz1gb_art, rear as jaz1gb_rear
from machines.dim8100.live import tag
from machines.shared.ibm_live import gather

D, FEET = 207.0, 2.4  # depth of the shell, height of the rubber feet
LID, STRIP = 34.1, 32.1  # tops of the raised lid and of the strip at its right
SLOT = (-57.5, 37.8, 14.9, 28.5)  # opening for the cartridge
WINDOW = [(-38, 18), (20, 18), (20, 57), (15, 66), (-31, 66), (-38, 59)]
RIBS = 169.0
TOP_AT = (-4.85, 34.5)  # middle of the upper label of the cartridge
HOLLOW = 128.0  # how deep the bay goes
OUT = 45.0  # how far the cartridge comes out
WALL = [
    (0.0, 60.8),
    (1.2, 61.8),
    (16.0, 64.0),
    (28.0, 63.0),
    (30.6, 62.4),
    (31.7, 61.5),
    (STRIP, 60.4),
]  # half width by height
LEAN = [
    (0.0, 3.4),
    (1.2, 2.4),
    (6.0, 1.2),
    (14.0, 0.2),
    (22.0, 0.0),
    (28.0, 0.3),
    (30.6, 0.9),
    (31.7, 1.7),
    (STRIP, 2.8),
]  # front face by height


def by(table, z):
    for (a, p), (b, q) in zip(table, table[1:], strict=False):
        if z <= b:
            return p + (q - p) * (z - a) / (b - a)
    return table[-1][1]


def bow(x):
    """The front is curved seen from above."""
    return 2.2 * (x / 64.0) ** 2


def front(x, z):
    return by(LEAN, z) + bow(x)


def plan(half, lean, rear=D, n=8, r=1.8):
    """Outline at one height, anticlockwise from the left end of the front."""
    xs = [-(half - r) + 2 * (half - r) * i / n for i in range(n + 1)]
    pts = [(-half, lean + bow(half) + r), (-half + r * 0.3, lean + bow(half) + r * 0.3)]
    pts += [(x, lean + bow(x)) for x in xs]
    return [
        *pts,
        (half - r * 0.3, lean + bow(half) + r * 0.3),
        (half, lean + bow(half) + r),
        (half, rear),
        (-half, rear),
    ]


def materials(a):
    g = {"grain": a}
    m = {
        "green": pl.material("green", "#22342f", 0.46, normal=0.32, **g),
        "print": pl.material("print", "#ffffff", 0.45, tex=f"{a}/jaz_print.png"),
        "decal": pl.material("decal", "#ffffff", 0.4, tex=f"{a}/jaz_decals.png", blend=True),
        "pane": pl.material("pane", "#ffffff", 0.12, tex=f"{a}/jaz_pane.png", blend=True),
        "steel": pl.material("steel", "#c2c1ba", 0.32, 0.8),
    }
    m["pane"]["far"] = [0.13, 0.118, 0.122]  # one tone in the far version: the label seen through the pane
    return m | {n: pl.material(n, c, 0.5) for n, c in jaz1gb_art.SWATCH.items()}


def art(a):
    return jaz1gb_art.artwork(a)


def shell(m):
    g, d = m["green"], m["dark"]
    zs = sorted({z for z, _ in WALL} | {z for z, _ in LEAN})
    body = geo.loft("body", [geo.xy(plan(by(WALL, z), by(LEAN, z)), z) for z in zs], g)
    x0, x1, z0, z1 = SLOT
    geo.cut(body, [geo.box("s", (x1 - x0, HOLLOW + 10, z1 - z0), ((x0 + x1) / 2, HOLLOW / 2 - 5, z0), None, 0)], d)
    geo.cut(body, [geo.prism("s", WINDOW, "z", 26, 40, None)], g)
    geo.cut(body, [geo.box("s", (140, 60, 20), (0, RIBS + 30, 28.6), None, 0)], g)  # room for the ribs
    geo.cut(body, [geo.box("s", (40, RIBS - 88, 20), (65, (RIBS + 88) / 2, 30.6), None, 0)], g)
    geo.cut(body, [jaz1gb_rear.recess()], g)
    # the lid lies on top: over the slot it reaches the front, right of it a step lower the block with the lamps
    n = 8
    edge = [(-61.9 + 101.9 * i / n, front(-61.9 + 101.9 * i / n, 30.0) + 0.4) for i in range(n + 1)]
    lid = geo.prism("lid", [*edge, (40, 13.6), (45, 13.6), (45, RIBS), (-61.9, RIBS)], "z", 28.4, LID, g)
    geo.bevel(lid, 1.0, 2, 40)
    geo.cut(lid, [geo.prism("s", WINDOW, "z", 20, 40, None)], g)
    geo.cut(lid, [geo.box("s", (x1 - x0, 30, 10), ((x0 + x1) / 2, 0, SLOT[3] - 10), None, 0)], d)
    out = [body, lid, *ribs(m), *seams(m)]
    for o in out[:2]:
        geo.shade(o, math.radians(28))
    return out


def ribs(m):
    """The rear end and the strip behind the right front foot are ribbed across, stepping down at the back."""
    out = []

    def comb(x0, x1, y0, y1, n, z0, z1, floor):
        p = (y1 - y0) / n
        pts = [(y0, floor)]
        for i in range(n):
            y, z = y0 + p * i, z0 + (z1 - z0) * (i / n) ** 2
            pts += [(y, z - 1.3), (y + p * 0.42, z - 1.3), (y + p * 0.52, z), (y + p * 0.94, z)]
        out.append(geo.prism("ribs", [*pts, (y1, z1), (y1, floor)], "x", x0, x1, m["green"]))
        geo.shade(out[-1], math.radians(20))

    comb(-62.0, 62.0, RIBS, D, 11, 33.2, 30.2, 28.0)
    comb(45.2, 62.0, 88.0, RIBS, 24, STRIP, STRIP, 30.0)
    return out


def seams(m):
    """Joints between the front bezel, the shell and the base."""
    out = []
    d = m["dark"]

    def hoop(y, z0, x0):
        for s in (-1, 1):
            pts = [(by(WALL, z) + 0.06, z) for z in (z0, 8, 16, 24, 28, 30.6)]
            for (a, z), (b, w) in zip(pts, pts[1:], strict=False):
                out.append(
                    geo.face(
                        "seam", [(s * a, y, z), (s * a, y + 0.6, z), (s * b, y + 0.6, w), (s * b, y, w)], (s, 0, 0), d
                    )
                )
        z = STRIP + 0.05
        out.append(geo.face("seam", [(x0, y, z), (61.0, y, z), (61.0, y + 0.6, z), (x0, y + 0.6, z)], (0, 0, 1), d))

    hoop(13.6, 1.2, 45.2)
    hoop(84.0, 1.2, 45.2)
    out.append(geo.box("seam", (106.0, 0.6, 0.12), (-8.5, 13.9, LID - 0.05), d, 0))
    out.append(geo.box("seam", (0.7, 154.0, 0.12), (45.4, 91.5, STRIP - 0.05), d, 0))
    out.append(geo.box("seam", (121.0, 0.6, 0.12), (0, 84.3, -0.08), d, 0))
    return out


def rest(m, x, y, z):
    """Raised round rest with a dimple, for the feet of a second drive standing on top."""
    c = lambda r: ports.circle(r, 20)  # noqa: E731
    rings = [(8.2, -0.8), (7.8, 1.6), (7.0, 2.6), (5.6, 2.8), (4.6, 2.2), (3.6, 1.2)]
    ob = geo.loft("rest", [[(x + a, y + b, z + h) for a, b in c(r)] for r, h in rings], m["green"], False, True)
    geo.shade(ob, math.radians(50))
    return ob


def lens(m, x):
    """A lamp that wraps over the upper front edge."""
    hw = 1.4
    pts = [(front(x, 26.0) + 0.3, 25.9), *((front(x, z) - 0.3, z) for z in (26.6, 28.0, 30.6, 31.7, STRIP))]
    pts += [
        (front(x, STRIP) + 1.2, STRIP + 0.3),
        (front(x, STRIP) + 2.2, STRIP + 0.2),
        (front(x, STRIP) + 2.2, STRIP - 2),
        (6.0 + bow(x), 26.0),
    ]
    ob = geo.prism("lens", pts, "x", x - hw, x + hw, m["lampoff"])
    geo.shade(ob, math.radians(30))
    rim = [
        geo.box("lensgap", (0.4, 0.5, 5.0), (x + s * (hw + 0.2), front(x, 28) + 0.2, 25.8), m["dark"], 0)
        for s in (-1, 1)
    ]
    return ob, rim


def face(m, arts):
    """Marks, lamps, eject button and the hole for a paper clip."""
    out = []
    green, r1 = lens(m, 47.2)
    amber, r2 = lens(m, 54.9)
    out += [*tag("lamp_power", green), *tag("lamp_drive", amber), *r1, *r2]
    bx, bz = 50.8, 15.5
    y = front(bx, bz)
    out.append(geo.cylinder("button_ring", 5.3, y - 0.12, y + 2, "y", m["dark"], (bx, bz), 28))
    loops = [(4.5, y + 3), (4.5, y - 0.9), (4.2, y - 1.35), (3.4, y - 1.5)]
    b = geo.loft("button", [geo.xz(ports.circle(r, 28, bx, bz), q) for r, q in loops], m["button"], False, True)
    geo.shade(b, math.radians(50))
    out += tag("button_eject", b)
    out.append(
        geo.cylinder(
            "clip_hole", 0.6, front(15.3, 12.8) - 0.08, front(15.3, 12.8) + 1, "y", m["dark"], (15.3, 12.8), 12
        )
    )

    def printed(name, w, h, cx, cz):
        out.append(
            geo.wrap_decal(
                "d_" + name,
                lambda u, v: geo.Vector((cx + u * w, front(cx + u * w, cz + v * h) - 0.12, cz + v * h)),
                m["decal"],
                arts[name][0],
                6,
                5,
            )
        )

    s = jaz1gb_art
    printed("name", *s.NAME, 38.1, 6.0)
    printed("eye", *s.EYE, -55.0, 8.7)
    return out


def cartridge(m, arts):
    """Black cartridge with its two labels; it lies in the bay and comes out with the eject button."""
    x0, x1, z0, z1 = SLOT
    cx, w, h = (x0 + x1) / 2, x1 - x0 - 1.4, z1 - z0 - 1.4
    k = m["cartridge"]
    z = z0 + 0.6
    n = 8

    def edge(x):
        return 1.6 + bow(x) * 0.9

    xs = [cx - w / 2 + w * i / n for i in range(n + 1)]
    out = []
    for lo, hi in ((z, z + h * 0.46), (z + h * 0.5, z + h)):
        c = geo.prism("cartridge", [*((x, edge(x)) for x in xs), (cx + w / 2, 104), (cx - w / 2, 104)], "z", lo, hi, k)
        geo.bevel(c, 0.5, 1, 50)
        out.append(c)
    out.append(geo.box("cartridge_mid", (w - 1, 98, 1.0), (cx, 54, z + h * 0.45), k, 0))
    lw, lh = jaz1gb_art.LABEL
    lx, lz = cx - 3.0, z + h / 2
    out.append(
        geo.wrap_decal(
            "label",
            lambda u, v: geo.Vector((lx + u * lw, edge(lx + u * lw) - 0.1, lz + v * lh)),
            m["print"],
            arts["label"][0],
            6,
            1,
        )
    )
    tw, th = jaz1gb_art.TOP
    out.append(geo.decal("toplabel", tw, th, (*TOP_AT, z + h + 0.1), (1, 0, 0), (0, 1, 0), m["print"], arts["top"][0]))
    return tag("tray_cartridge", *out)


def pane(m, arts):
    xs, ys = [p[0] for p in WINDOW], [p[1] for p in WINDOW]
    return mark(
        {"decal": m["pane"]},
        arts,
        "pane",
        max(ys) - min(ys),
        ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, LID - 1.3),
        (1, 0, 0),
        (0, 1, 0),
    )


def place(parts):
    for o in parts:
        geo.move(o, (0, -D / 2, FEET))
    return parts


def far(m):
    """One shell with the slot closed by the cartridge's face."""
    g = m["green"]
    zs = (0, 16, 30.6, STRIP)
    body = geo.loft("far_body", [geo.xy(plan(by(WALL, z), by(LEAN, z), D, 4), z) for z in zs], g)
    geo.cut(body, [jaz1gb_rear.recess()], g)
    lid = geo.prism(
        "far_lid",
        [
            (-61.9, front(61.9, 30) + 0.4),
            (-20, front(20, 30) + 0.3),
            (40, front(40, 30) + 0.4),
            (40, 13.6),
            (45, 13.6),
            (45, RIBS),
            (-61.9, RIBS),
        ],
        "z",
        30.0,
        LID,
        g,
    )
    tail = geo.box("far_tail", (124, D - RIBS - 0.1, 3), (0, (RIBS + D) / 2, 29.8), g, 0)
    feet = [
        geo.cylinder("far_rest", 7.6, STRIP - 0.5, LID + 2.6, "z", g, p, 10) for p in ((54, 33), (54, 151), (-49, 151))
    ]
    skirt = geo.box("far_feet", (108, 170, 2.6), (0, 103, -FEET), g, 0)
    return place([body, lid, tail, *feet, skirt])


def build(a, arts):
    m = materials(a)
    parts = shell(m) + face(m, arts) + jaz1gb_rear.panel(m, arts)
    parts += [rest(m, 54, 33, STRIP), rest(m, 54, 151, STRIP), rest(m, -49, 151, LID), pane(m, arts)]
    parts += [
        geo.cylinder("foot", 6.0, -FEET, 0.4, "z", m["rubber"], (x, y), 14, 0.5) for x in (-50, 50) for y in (22, 151)
    ]
    cart = cartridge(m, arts)
    place(parts + cart)
    cables = jaz1gb_rear.leads(m)
    for g in (parts, cart, cables):
        cbm.swatch(g, arts["swatch"], m["print"])
    groups = {"drive": parts + cart, "cables": cables}
    about = {
        "lamp_power": {"on": "#7be000"},
        "lamp_drive": {"on": "#ffc400"},
        "button_eject": {"press": (0, 1.3, 0), "works": "tray_cartridge"},
        "tray_cartridge": {"name": "Jaz cartridge", "open": {"move": (0, -OUT, 0), "time": 0.7}},
    }
    return {
        "groups": groups, "controls": gather(groups, about, {}), "glass": None, "ground": paint(m["green"]), "noao": (),
        "far": lambda: far(m), "far_size": 1024, "ao_size": {"drive": (2048, 2048), "cables": (512, 512)}, "under": 20,
    }  # fmt: skip
