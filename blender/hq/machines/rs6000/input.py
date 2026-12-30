"""Keyboard, three-button mouse and leads of the IBM 7020-40P.

The keyboard is IBM's 51G8572, the RS/6000 version of the 101-key Enhanced Keyboard: the shell and keys of
`valuepoint_modelm` with its own legends. The mouse is the one photographed on a 40P: its outline was measured there
with a solved camera, its height and underside are estimates. Mouse frame: middle at 0, 0; buttons and cord at +Y,
z 0 the desk. Sources: sources.md.
"""

import math

import art
import geo
import keyboard as kb
import ports

from machines import place
from machines.shared import ibm_live
from machines.rs6000 import art as print_art
from machines.valuepoint import modelm as kbd

KEYS = (-345, -392, 0)  # clear of the front door when it lies open
MOUSE = (62, -400, 0)
GREEN, BROWN = (40, 130, 92), (122, 88, 92)
SWATCH = {
    "kdark": "#1b1c1e",
    "kvoid": "#070708",
    "ivory": "#d6d0bf",
    "joint": "#3a362e",
    "cable": "#bdb8aa",
    "bolt": "#c3c4c1",
    "ball": "#4a4a4c",
    "mink": "#8f8a7b",
}

# mouse, millimetres
L, W, HT = 104.0, 64.0, 33.0
SPLIT = 10.0  # joint of the shell and the base at the sides
JOINT = (8.0, 3.4)  # rear edge of the buttons at the sides, y from the middle; its bow toward the hand
SLIT = 11.4  # the two slits between the buttons, from the middle
CORD = (0.0, L / 2, 8.2)


# --- art stage --------------------------------------------------------------
def tinted(item, colour):
    kind, x, y, size, fn = item
    return (kind, x, y, size, lambda d, px, py, s, _ink: fn(d, px, py, s, colour))


def keys():
    """The rows of the shared keyboard with the prints of the 51G8572: green Alt, Ctrl/Act, brown second functions."""
    rows = PLAIN()
    seen = 0
    for k in rows[5][0][:5]:
        if seen in (1, 3):
            k.items = [tinted(it, GREEN) for it in k.items]
        if seen == 4:
            k.items = [kbd.txt("Ctrl/", 1.2, 9.0), tinted(kbd.txt("Act", 8.3, 9.0), BROWN)]
        seen += 1
    for caps, _low in rows[2:]:
        for k in caps:
            if k.x > kbd.FX + 18.9 * kbd.U and k.tone == "light":
                k.items = [k.items[0], *(tinted(it, BROWN) for it in k.items[1:])]
    return rows


PLAIN = kbd.keys


def artwork(a):
    from machines.valuepoint import art as vpa

    out, at = {}, art.Atlas(2048, 1024, bg=(40, 40, 42, 255), pad=6)

    def logo(deg, w, h, wide, ink, bg):
        return vpa.slanted(
            w, h, 24, bg, deg, lambda d, k, c: vpa.logo(d, c - wide / 2 * k, c - 3.5 * k, wide * k, ink, 0.03)
        )

    for name, pic in (
        ("vp_kbadge", logo(36, 27, 19, 17.6, (52, 52, 54), (190, 189, 180))),
        ("vp_locks", vpa.lock_panel()),
        ("vp_klabel", art.Image.new("RGB", (32, 16), (200, 198, 188))),
    ):
        out[name] = (at.add(pic), pic.width / pic.height)
    out["in_swatch"] = {}
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        out["in_swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.convert("RGB").save(f"{a}/rs_input.png")
    flat = [q for caps, _low in keys() for q in caps]
    out["vp_keys"] = kb.legends(flat, f"{a}/rs_keys.png", (36, 37, 44), "Nimbus Sans", kbd.TOP, 10.0, (4096, 1024))
    return out


# --- keyboard ---------------------------------------------------------------
def materials(a):
    import pipeline as pl

    m = {
        "pearl": pl.material("pearl", "#c9c7bb", 0.58, normal=0.4, grain=a),
        "key": pl.material("key", "#d6d4ca", 0.52, tex=f"{a}/rs_keys.png"),
        "keydark": pl.material("keydark", "#a19f93", 0.52, tex=f"{a}/rs_keys.png"),
        "plate": pl.material("plate", "#ffffff", 0.55, tex=f"{a}/rs_input.png"),
    }
    for n, c in SWATCH.items():  # all end up in `plate`, see cbm.swatch
        m[n] = pl.material(n, c, 0.55)
    m |= {"dark": m["kdark"], "void": m["kvoid"], "steel": m["bolt"], "mseat": m["pearl"], "blank": m["kdark"]}
    return m


def keyboard(m, arts):
    """Caps with fewer rings; without the older keyboard's label, whose number would be wrong here."""
    caps, plain = kb.caps, kbd.keys
    kb.caps, kbd.keys = (lambda *q: caps(*q[:10], 2, *q[11:12], plain=True)), keys
    try:
        parts = kbd.keyboard(m, arts)
    finally:
        kb.caps, kbd.keys = caps, plain
    return [p for p in parts if not p.name.startswith(("p_vp_klabel", "kslit"))] + ibm_live.lock_lamps(m, arts)


# --- mouse ------------------------------------------------------------------
def ring(i, z, top=None):
    """Outline inset by i: straight sides, small round corners, the hand's end bowed. `top` gives the height at (x, y)."""
    out = []
    a, r = W / 2 - i, max(9.0 - i * 0.5, 3.0)
    for x, y in geo.rrect_n(2 * a, L - 2 * i, r, 5, 9, 0, 0):
        e = x / a
        x *= 1 - 0.022 * (0.5 - y / L)  # a little narrower at the hand
        if y < 0:
            y += 2.6 * e * e * min(1.0, -2 * y / L)
        out.append(geo.Vector((x, y, top(x, y, z) if top else z)))
    return out


def back(y):
    """Height of the shell along the middle (ESTIMATE): highest under the palm, low at the buttons."""
    t = min(max(y / L + 0.5, 0.0), 1.0)
    pts = ((0.0, 24.0), (0.15, 30.0), (0.36, HT), (0.6, 30.5), (0.85, 23.0), (1.0, 17.5))
    for (a, p), (b, q) in zip(pts, pts[1:], strict=False):
        if t <= b:
            s = (t - a) / (b - a)
            return p + (q - p) * s
    return pts[-1][1]


def smooth_back(y):
    return sum(back(y + d) for d in range(-12, 13, 3)) / 9


def crown(k):
    """Height of a ring that has risen the share k of the way from the joint to the back."""
    return lambda x, y, _z: SPLIT + (smooth_back(y) - 1.6 * (x / (W / 2)) ** 2 - SPLIT) * k


def ridge(ob, last):
    """Close the shell along its back with a face between each pair of opposite points: one large face would not lie on the bow."""
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(ob.data)

    def side(s):
        at = sorted((p for p in last if p.x * s > 0), key=lambda p: (round(p.y, 3), p.x * s * (1 if p.y < 0 else -1)))
        return [min(bm.verts, key=lambda v, p=p: (v.co - p).length) for p in at]

    a, b = side(-1), side(1)
    for i in range(len(a) - 1):
        bm.faces.new((a[i], b[i], b[i + 1], a[i + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def letters(m, h):
    """IBM in dark bars on the shell, upright for the hand, at its left."""
    x0, y0, w, lean = -(W / 2 - 8.0), -(L / 2 - 11.6), 12.4, 0.3
    out = []
    for r, bars in enumerate(print_art.LOGO):
        for a, b, c, d in bars:
            q = []
            for u, v in ((a, 0), (b, 0), (c, 1), (d, 1)):
                y = y0 - w * (0.0527 * r + 0.03 * v)
                x = x0 + u * w / 1000 + lean * (y - y0)
                q.append((x, y, h(x, y, 0) + 0.06))
            out.append(geo.face("mletter", q, (0, 0, 1), m["mink"]))
    return out


def mouse(m):
    base = geo.loft(
        "mbase",
        [ring(4.0, 0.8), ring(2.0, 1.4), ring(0.5, 5), ring(0.2, SPLIT - 1.0), ring(0.2, SPLIT - 0.3), ring(2.0, SPLIT + 3)],
        m["ivory"],
    )
    rim = [ring(1.2, SPLIT - 0.5), ring(0.3, SPLIT - 0.5), ring(0, SPLIT), ring(0, SPLIT + 0.9)]
    for q in range(1, 6):
        t = math.pi / 2 * q / 5
        rim.append(ring(7.0 * (1 - math.cos(t)), 0, crown(0.45 + 0.55 * math.sin(t))))
    rim += [ring(i, 0, crown(1.0)) for i in (13, 21, 28)]
    top = ridge(geo.loft("mtop", rim, m["ivory"], True, False), rim[-1])
    n = 14
    xs = [-(W / 2 + 4) + (W + 8) * i / n for i in range(n + 1)]
    # the front ends of the buttons draw back in the middle, where the base shows below them
    lip = [(x, L / 2 - 3.4 * max(0.0, 1 - (x / 27) ** 2)) for x in xs]
    geo.cut(
        top,
        [geo.prism("s", [*lip, (W / 2 + 4, L / 2 + 6), (-W / 2 - 4, L / 2 + 6)], "z", SPLIT - 3, 40, None)],
        m["ivory"],
    )

    def edge(x):
        return JOINT[0] - JOINT[1] * (1 - (x / (W / 2)) ** 2)

    line = [(x, edge(x)) for x in xs]
    geo.cut(
        top, [geo.prism("s", [*line, *[(x, y + 0.55) for x, y in line[::-1]]], "z", SPLIT + 2.5, 40, None)], m["joint"]
    )
    for s in (-1, 1):
        x = s * SLIT
        geo.cut(
            top,
            [geo.box("s", (0.5, L / 2 + 6 - edge(x), 40), (x, (edge(x) + 0.3 + L / 2 + 6) / 2, SPLIT + 2.5), None, 0)],
            m["joint"],
        )
    for ob in (base, top):
        geo.shade(ob, math.radians(40))
    # underside: plain ball ring and two glides, ESTIMATE
    out = [base, top, *letters(m, crown(1.0))]
    for name, r, d, mat, at in (
        ("mring", 16.0, 0.12, "ivory", (0, 6)),
        ("mhole", 7.4, 0.2, "void", (0, 6)),
        ("mball", 6.0, 0.35, "ball", (0, 6)),
        ("mpad", 5.0, 0.5, "dark", (0, 41)),
        ("mpad", 5.0, 0.5, "dark", (0, -40)),
    ):
        out.append(geo.cylinder(name, r, 0.8 - d, 1.0, "z", m[mat], at, 18))
    boot = [
        (ports.circle(3.4, 12), L / 2 - 6),
        (ports.circle(3.4, 12), L / 2 + 0.6),
        (ports.circle(2.4, 12), L / 2 + 1.4),
    ]
    out.append(ports.turned("mboot", boot, m["ivory"], CORD[0], CORD[2], True, True))
    return out


# --- leads ------------------------------------------------------------------
def video_plug(m, x, y, z):
    """Moulded HD-15 plug on the graphics card (ESTIMATE, no photo shows it): hood, two thumbscrews, ribbed relief."""
    s = [(31, 14.6, 3, y + 7.2), (31, 14.6, 3, y + 24), (27, 14, 5, y + 30), (15, 13, 6, y + 40)] + ports.relief(
        12.4, y + 40.2, y + 58, 4, 9.6
    )
    out = [ports.grip("vgaplug", s, m["cable"], x, z)]
    for q in (-1, 1):
        c = [
            (ports.circle(2.2, 10), y + 23),
            (ports.circle(3.2, 10), y + 23.4),
            (ports.circle(3.2, 10), y + 34),
            (ports.circle(2.6, 10), y + 34.8),
        ]
        out.append(ports.turned("thumb", c, m["cable"], x + q * 12.5, z, True, True))
    return out, (x, y + 57, z)


def monitor_cord(side):
    """Where the lead of the 14V beside the unit ends, on the desk; `side` is its place in spec.json."""
    from machines.mon_14v import model as mon

    (px, _, pz), turn = side
    n = (0.0, 0.2442, -0.9697)
    out = []
    for d in (9.0, 13.0, 24.0):
        x, y, z = -50.0, 385.0 - mon.FOOT_Y + n[1] * d, mon.under(385.0) + mon.STAND + n[2] * d
        c, s = math.cos(turn), math.sin(turn)
        out.append((px * 1000 + x * c - y * s, -pz * 1000 + x * s + y * c, z))
    return out


def leads(m, unit, rear, side):
    """Keyboard and mouse cords round the left of the unit, between it and the monitor; the monitor's own lead behind."""
    c, out, uy = m["cable"], [], unit[1]
    ends = {}
    for name, (x, z) in (("keyboard", rear.KEYB), ("mouse", rear.MOUSE)):
        out += ports.minidin_plug(m, x + unit[0], z, uy + rear.Y + 0.3, "cable")
        ends[name] = (x + unit[0], uy + rear.Y + 31.5, z)
    ex, ey, ez = (p + q for p, q in zip(kbd.cord_end(), KEYS, strict=True))
    px, py, pz = ends["keyboard"]
    way = [
        (ex, ey - 6, ez),
        (ex, ey + 6, ez - 2),
        (ex + 14, ey + 22, 4),
        (-330, -232, 2.9),
        (-290, -160, 2.9),
        (-282, 40, 2.9),
        (-286, 180, 2.9),
        (-272, 246, 2.9),
        (-242, 278, 2.9),
        (px - 10, py + 28, 4),
        (px, py + 10, pz - 3),
        (px, py - 4, pz),
    ]
    out.append(geo.tube("kcord", way, 2.7, c, 8, 5))
    mx, my, mz = (p + q for p, q in zip(CORD, MOUSE, strict=True))
    px, py, pz = ends["mouse"]
    way = [(mx, my - 2, mz), (mx, my + 10, mz - 1.5), (mx - 4, my + 38, 2.2), (mx - 40, my + 78, 2.1), (-80, -256, 2.1), (-210, -250, 2.1), (-254, -196, 2.1), (-262, 0, 2.1), (-262, 160, 2.1), (-264, 222, 7.9), (-256, 272, 7.9), (-232, 306, 2.4),
           (px - 14, py + 58, 2.4), (px - 1, py + 30, 5), (px, py + 10, pz - 2), (px, py - 4, pz)]  # fmt: skip
    out.append(geo.tube("mcord", way, 2.0, c, 7, 4))
    plug, (px, py, pz) = video_plug(m, rear_x(unit), uy + rear.YS - 1.1, rear.PCI[0] - 1.6)
    p0, p1, p2 = monitor_cord(side)
    way = [
        p0,
        p1,
        p2,
        (p2[0] + 2, p2[1] + 22, 40),
        (p2[0] + 30, p2[1] + 52, 6),
        (-420, 262, 4.2),
        (-300, 312, 4.2),
        (-150, 330, 4.2),
        (px - 40, 326, 6),
        (px - 6, py + 34, 46),
        (px, py + 14, pz - 7),
        (px, py - 3, pz),
    ]
    return out + plug + [geo.tube("video", way, 3.6, c, 9, 5)]


def rear_x(unit):
    return unit[0] - 26.8  # the graphics card's socket, see rs6000_rear.slots


def everything(a, arts, unit, rear, side):
    """Three groups, all standing in the frame of the desk."""
    import commodore as cbm

    m = materials(a)
    groups = {
        "keyboard": place(keyboard(m, arts), KEYS),
        "mouse": place(mouse(m), MOUSE),
        "cables": leads(m, unit, rear, side),
    }
    for obs in groups.values():
        cbm.swatch(obs, arts["in_swatch"], m["plate"])
    return groups


def far(mat):
    shell = geo.loft(
        "f", [ring(3, 0.8)[::3], ring(0, SPLIT)[::3], ring(1.5, 0, crown(0.75))[::3], ring(9, 0, crown(1.0))[::3]], mat
    )
    return place(kbd.far(mat), KEYS) + place([shell], MOUSE)
