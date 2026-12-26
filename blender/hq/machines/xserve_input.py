"""Apple Keyboard A1243 (2007, aluminium, with numeric keypad), Mighty Mouse A1152 and the Apple Mini-DVI to DVI Adapter.

Key layout read from the drawing in Apple's iMac (Early 2008) User's Guide; 430 mm wide. Own frames: underside z = 0, user side -Y, mm."""

import math

import geo
import keyboard as kb
import pipeline as pl
import ports

from machines import g5_input as gi
from machines import g5_ports as gp
from machines import xserve_icons as ic
from machines.xserve_kit import block, rect, swatch_uv

try:
    import bmesh
    import bpy
except ImportError:  # the repo's Python gate parses this without Blender
    bmesh = bpy = None

W, D = 430.0, 114.3
U = kb.U
GAPS = 6.6  # between the three blocks, beyond the pitch
FROW = 11.4  # pitch of the low function row
CAP = 3.35  # how much narrower a cap is than its pitch
KW = 14.5 * U + 3 * U + 4 * U + 2 * GAPS
KX, KY = -KW / 2, D / 2 - 3.5
SLOPE = math.tan(math.radians(4.6))
FRONT = 6.4  # height of the plate's front edge
CORD = (0.0, D / 2 + 1.0, 9.4)
PORT = (W / 2, 43.0, 8.8)  # the right-hand USB port


def plate_z(y):
    return FRONT + (y + D / 2) * SLOPE


# --- keys ---------------------------------------------------------------------


def T(anchor, x, y, size, s):
    """Words that `art.keytop` cannot set: centred on x ("tc") or ending there ("tr")."""
    return ("fn", x, y, size, ic.words(s, anchor))


def _word(s, w, side="l", h=15.7):
    if side == "r":
        return T("tr", w - CAP - 1.5, h - 2.0, 1.75, s)
    return ("t", 1.5, h - 2.0, 1.75, s)


def keys():
    """109 keys, US: [Key]. Legends: 't' from the left, `T` centred or from the right, icons as functions."""
    out = []
    capw = U - CAP

    def add(x, y, w, h, items, **kw):
        out.append(kb.Key(x, y, w, h, items, dish=0.0, **kw))

    def one(s, z=3.3, h=15.7):
        return [T("tc", capw / 2, h / 2 + z * 0.37, z, s)]

    def two(a, b):
        return [T("tc", capw / 2, 6.3, 2.75, a), T("tc", capw / 2, 12.6, 2.75, b)]

    f = 14.5 * U / 14
    small = FROW - CAP
    icons = [
        ic.dim,
        ic.bright,
        ic.expose,
        ic.dash,
        None,
        None,
        ic.rewind,
        ic.play,
        ic.forward,
        ic.mute,
        ic.quiet,
        ic.loud,
    ]
    for i in range(14):
        cw = f - CAP
        if i == 0:
            it = [("t", 1.4, small - 1.7, 1.75, "esc")]
        elif i == 13:
            it = [("fn", cw / 2 - 1.5, small / 2 - 1.5, 3.0, ic.eject)]
        else:
            it = [T("tr", cw - 1.0, small - 1.1, 1.3, f"F{i}")]
            if icons[i - 1]:
                it.append(("fn", cw / 2 - 1.6, small / 2 - 1.9, 3.2, icons[i - 1]))
        add(i * f, 0, f, FROW, it)
    y = FROW
    x = 0.0
    for a, b in zip("~!@#$%^&*()_+", "`1234567890-=", strict=True):
        add(x, y, U, U, two(a, b))
        x += U
    add(x, y, 1.5 * U, U, [_word("delete", 1.5 * U, "r")])
    y += U
    add(0, y, 1.5 * U, U, [_word("tab", 1.5 * U)])
    x = 1.5 * U
    for c in "QWERTYUIOP":
        add(x, y, U, U, one(c))
        x += U
    for a, b in ("{[", "}]", "|\\"):
        add(x, y, U, U, two(a, b))
        x += U
    y += U
    add(0, y, 1.75 * U, U, [_word("caps lock", 1.75 * U)])
    x = 1.75 * U
    for c in "ASDFGHJKL":
        add(x, y, U, U, one(c))
        x += U
    for a, b in (":;", "\"'"):
        add(x, y, U, U, two(a, b))
        x += U
    w = 1.75 * U
    add(x, y, w, U, [T("tr", w - CAP - 1.5, 5.6, 1.75, "enter"), _word("return", w, "r")])
    y += U
    add(0, y, 2.25 * U, U, [_word("shift", 2.25 * U)])
    x = 2.25 * U
    for c in "ZXCVBNM":
        add(x, y, U, U, one(c))
        x += U
    for a, b in ("<,", ">.", "?/"):
        add(x, y, U, U, two(a, b))
        x += U
    add(x, y, 2.25 * U, U, [_word("shift", 2.25 * U, "r")])
    y += U
    x = 0.0
    for name, w, side in (
        ("control", 1.5, "l"),
        ("option", 1.25, "l"),
        ("command", 1.5, "l"),
        ("", 6.0, ""),
        ("command", 1.5, "r"),
        ("option", 1.25, "r"),
        ("control", 1.5, "r"),
    ):
        it = [_word(name, w * U, side)] if name else []
        if name == "option":
            it.append(("t", 1.5, 5.6, 1.75, "alt") if side == "l" else T("tr", w * U - CAP - 1.5, 5.6, 1.75, "alt"))
        if name == "command":
            it.append(("fn", 1.6 if side == "l" else w * U - CAP - 4.8, 3.2, 3.2, ic.command))
        add(x, y, w * U, U, it)
        x += w * U
    # middle block
    x0 = 14.5 * U + GAPS
    for i in range(3):
        add(x0 + i * U, 0, U, FROW, [T("tr", capw - 1.0, small - 1.1, 1.3, f"F{13 + i}")])
    for r, names in enumerate((("fn", "home", "page\nup"), ("delete", "end", "page\ndown"))):
        for i, s in enumerate(names):
            if s == "delete":
                it = [("fn", capw / 2 - 1.8, 3.2, 3.6, ic.delfwd), T("tc", capw / 2, 13.2, 1.75, s)]
            else:
                it = [T("tc", capw / 2, 8.6 if "\n" not in s else 7.2, 1.75, s)]
            add(x0 + i * U, FROW + r * U, U, U, it)
    ya = FROW + 3 * U
    for i, j, way in ((1, 0, "u"), (0, 1, "l"), (1, 1, "d"), (2, 1, "r")):
        add(x0 + i * U, ya + j * U, U, U, [("fn", capw / 2 - 1.5, 6.3, 3.0, ic.triangle(way))])
    # keypad
    x0 += 3 * U + GAPS
    for i in range(4):
        add(x0 + i * U, 0, U, FROW, [T("tr", capw - 1.0, small - 1.1, 1.3, f"F{16 + i}")])
    grid = (("clear", "=", "/", "*"), "789-", "456+", "123")
    for r, row in enumerate(grid):
        for i, s in enumerate(row):
            it = one(s) if len(s) == 1 else [T("tc", capw / 2, 8.6, 1.75, s)]
            add(x0 + i * U, FROW + r * U, U, U, it)
    y = FROW + 4 * U
    add(x0, y, 2 * U, U, [T("tc", (2 * U - CAP) / 2, 9.1, 3.3, "0")])
    add(x0 + 2 * U, y, U, U, one("."))
    add(x0 + 3 * U, FROW + 3 * U, U, 2 * U, [T("tc", capw / 2, 31.0, 1.75, "enter")])
    return sorted(out, key=lambda k: k.h)  # full shelves on the print sheet


def caps(ks, mat, white, lift=2.1):
    """Low flat caps with rounded edges, all in one object, standing in the slope of the plate."""
    bm = bmesh.new()
    lay = bm.loops.layers.uv.new("art")
    for k in ks:
        w, h = k.w - CAP, k.h - CAP
        cx, cy = KX + k.x + k.w / 2, KY - k.y - k.h / 2
        rings = []
        for i, z in ((0.0, -1.0), (0.0, lift - 0.55), (0.16, lift - 0.16), (0.55, lift)):
            rings.append(
                [
                    bm.verts.new((cx + x, cy + y, plate_z(cy + y) + z))
                    for x, y in geo.rrect(w - 2 * i, h - 2 * i, 1.7 - i, 2)
                ]
            )
        fs = []
        for a, b in zip(rings, rings[1:], strict=False):
            n = len(a)
            fs += [bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j])) for j in range(n)]
        fs.append(bm.faces.new(rings[-1]))
        u0, v0, u1, v1 = k.rect
        for f in fs:
            f.smooth = True
            top = f is fs[-1]
            for lp in f.loops:
                a, b = (lp.vert.co.x - cx) / w + 0.5, (lp.vert.co.y - cy) / h + 0.5
                lp[lay].uv = (u0 + (u1 - u0) * a, v0 + (v1 - v0) * b) if top else white[:2]
    me = bpy.data.meshes.new("caps")
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("caps", me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(mat)
    geo.shade(ob, math.radians(35))
    return ob


def keyboard(m, arts):
    """(parts, lens of the caps lock)"""
    ks = keys()
    kb.assign(ks, arts["a1243"])
    a = W / 2
    yb, yf = D / 2, -D / 2
    zb, zf = plate_z(yb), plate_z(yf)

    def body(i, x):
        """Section of the bent aluminium sheet: thin edge in front, a rounded roll behind."""
        q = [(yf + 0.6 + i, zf - 2.2 + i), (yf + i, zf - 1.6), (yf + i, zf - 0.7), (yf + 0.7 + i, zf - i)]
        q += [
            (yb - 5.0, plate_z(yb - 5.0) - i),
            (yb - 1.8 - i * 0.6, zb - 0.9 - i * 0.6),
            (yb - i, zb - 3.4),
            (yb - i, 4.2 + i),
            (yb - 1.2 - i, 3.0 + i),
        ]
        return geo.yz(q, x)

    out = [
        geo.loft(
            "kbd_plate",
            [body(0.7, -a), body(0.2, -a + 0.2), body(0, -a + 0.7), body(0, a - 0.7), body(0.2, a - 0.2), body(0.7, a)],
            m["alu"],
        )
    ]
    # white underside: a thin pan, and the thick bar behind with the electronics and the ports
    pan = [
        (yf + 1.0, zf - 2.1),
        (yb - 26, plate_z(yb - 26) - 2.4),
        (yb - 26, plate_z(yb - 26) - 5.6),
        (yf + 2.0, zf - 4.6),
    ]
    out.append(geo.prism("kbd_pan", pan, "x", -a + 0.9, a - 0.9, m["under"], 0.4, 1))
    bar = [(yb - 27, plate_z(yb - 27) - 3), (yb - 1.4, 3.4), (yb - 3.0, 1.2), (yb - 24, 1.2), (yb - 27, 3.0)]
    out.append(geo.prism("kbd_bar", bar, "x", -a + 0.7, a - 0.7, m["under"], 0.8, 2))
    for s in (-1, 1):
        out.append(block("kbd_foot", s * (a - 40), s * (a - 8), yf + 4, yf + 9, 0, zf - 4.2, m["under"], 0.4))
        out.append(block("kbd_foot", s * (a - 60), s * (a - 8), yb - 18, yb - 8, 0, 1.4, m["under"], 0.3))
    # dark slits round the caps
    for k in ks:
        cx, cy = KX + k.x + k.w / 2, KY - k.y - k.h / 2
        w, h = (k.w - CAP) / 2 + 0.32, (k.h - CAP) / 2 + 0.32
        out.append(
            geo.face(
                "kbd_slit",
                [(x, y, plate_z(y) + 0.06) for x, y in rect(cx - w, cx + w, cy - h, cy + h)],
                (0, 0, 1),
                m["dark"],
            )
        )
    out.append(caps(ks, m["keycap"], arts["a1243"]["white"]))
    c = next(k for k in ks if any(q[-1] == "caps lock" for q in k.items))
    x, y = KX + c.x + CAP / 2 + 2.2, KY - c.y - CAP / 2 - 3.6
    lens = geo.cylinder("kbd_lamp", 0.62, 0, 0.09, "z", m["sheet"], (x, y), 10)
    swatch_uv(geo.move(lens, (0, 0, plate_z(y) + 2.08)), m, arts, "lens_c")
    # one USB port in each end of the bar
    for s in (-1, 1):
        for o in gp.usb_a(m)[0]:
            geo.move(o, (0, 0, 0), (0, 0, -90 * s))
            out.append(geo.move(o, (s * (a + 0.05), PORT[1], PORT[2])))
    out.append(geo.cylinder("kbd_relief", 2.4, yb - 1, yb + 8, "y", m["cable"], (0, CORD[2]), 12, 0.6))
    return out, lens


# --- mouse --------------------------------------------------------------------

ML, MW = 113.0, 62.0


def oval(w, d, z, n=48, p=2.35):
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        c, s = math.cos(t), math.sin(t)
        out.append(
            geo.Vector((math.copysign(abs(c) ** (2 / p), c) * w / 2, math.copysign(abs(s) ** (2 / p), s) * d / 2, z))
        )
    return out


def dome(t):
    """(share of the outline, height) up the shell."""
    return math.cos(t) ** 0.72, 9.0 + 24.6 * math.sin(t) ** 0.94


def mouse(m, arts):
    """Mighty Mouse: one white shell over a low base; ball in its round hole in front, a force pad in each flank."""
    low = [
        oval(MW - 7, ML - 8, 0.7),
        oval(MW - 4.4, ML - 5, 1.2),
        oval(MW - 1.6, ML - 1.8, 5.0),
        oval(MW - 0.6, ML - 0.6, 8.2),
    ]
    out = [geo.loft("mouse_base", low, m["side"], True, False)]
    out.append(
        geo.loft("mouse_gap", [oval(MW - 1.2, ML - 1.2, 8.1), oval(MW - 1.2, ML - 1.2, 9.1)], m["ball"], False, False)
    )
    rows = [oval(MW - 0.5, ML - 0.5, 8.8)]
    for i in range(10):
        k, z = dome(math.pi / 2 * i / 10.4)
        rows.append(oval(MW * k, ML * k, z))
    shell = geo.loft("mouse_shell", rows, m["gloss"], False, True)
    out.append(shell)

    def top(x, y):
        hit = shell.ray_cast(geo.Vector((x, y, 60)), geo.Vector((0, 0, -1)))
        return hit[1].z if hit[0] else 20.0

    y = 27.0
    z = top(0, y)
    out.append(
        geo.loft(
            "mouse_ring",
            [
                [
                    geo.Vector((r * math.cos(t), y + r * math.sin(t), top(r * math.cos(t), y + r * math.sin(t)) + e))
                    for t in (2 * math.pi * i / 20 for i in range(20))
                ]
                for r, e in ((4.3, 0.02), (4.1, 0.22), (3.5, 0.04))
            ],
            m["ball"],
            False,
            True,
        )
    )
    ball = [
        geo.xy([(q * math.cos(t), y + q * math.sin(t)) for t in (2 * math.pi * i / 18 for i in range(18))], z - 2.0 + h)
        for q, h in ((3.2, 1.6), (3.1, 2.3), (2.6, 3.2), (1.7, 3.9), (0.6, 4.2))
    ]
    out.append(geo.loft("mouse_ball", ball, m["ball"], False, True))
    lay = lambda u, v: geo.Vector((7.0 * u, -31 + 8.4 * v, top(7.0 * u, -31 + 8.4 * v) + 0.06))  # noqa: E731
    out.append(geo.wrap_decal("d_mouse_apple", lay, m["decal"], arts["mouse_apple"][0], 3, 4))
    for s in (-1, 1):  # the pads one squeezes
        pts = []
        for q in range(24):
            t = 2 * math.pi * q / 24
            yy, zz = 13 + 11.0 * math.cos(t), 10.6 + 3.9 * math.sin(t)
            hit = shell.ray_cast(geo.Vector((s * 60, yy, max(zz, 9.0))), geo.Vector((-s, 0, 0)))
            x = hit[1].x if hit[0] else s * MW / 2
            pts.append(geo.Vector((x + s * 0.18, yy, max(zz, 9.0))))
        c = sum(pts, geo.Vector()) / 24
        rim = [p + geo.Vector((-s * 0.5, 0, 0)) for p in pts]
        inner = [c + (p - c) * 0.86 + geo.Vector((s * 0.35, 0, 0)) for p in pts]
        out.append(geo.loft("mouse_pad", [rim, pts, inner], m["pale"], False, True))
    out.append(
        ports.grip(
            "mouse_relief",
            [(5.0, 5.0, 2.4, ML / 2 - 2), (4.6, 4.6, 2.2, ML / 2 + 5), (3.6, 3.6, 1.7, ML / 2 + 9)],
            m["cable"],
            0,
            5.6,
        )
    )
    return out


MOUSE_CORD = (0.0, ML / 2 + 8.0, 5.6)


# --- adapter ------------------------------------------------------------------


def minidvi_plug(m):
    """White moulded plug of the adapter, contacts forward at y = 0; its cord leaves at y = 36."""
    s = [
        (16.4, 9.4, 1.8, 1.2),
        (17.4, 10.4, 2.2, 1.9),
        (17.4, 10.4, 2.4, 20),
        (13, 8.6, 3, 24),
        (6.6, 6.6, 3.1, 25.4),
        (5.6, 5.6, 2.7, 36),
    ]
    return [
        geo.box("adapter_nose", (8.9, 6.0, 4.9), (0, -1.0, -2.45), m["steel"], 0.6, 1),
        ports.grip("adapter_plug", s, m["cable"]),
    ]


def dvi_socket(m):
    """Its other end, a block with the DVI socket; the cord comes in at y = 0, the plug goes in at y = 40 looking to +Y."""
    s = [
        (5.6, 5.6, 2.7, 0),
        (6.6, 6.6, 3.1, 10),
        (22, 11, 3, 12),
        (38.4, 15.4, 2.6, 17),
        (38.4, 15.4, 2.6, 39.4),
        (37.6, 14.6, 2.2, 40),
    ]
    return [ports.grip("adapter_block", s, m["cable"])]


def far(m):
    """Keyboard and mouse as plain blocks."""
    a, z0, z1 = W / 2, plate_z(-D / 2), plate_z(D / 2)
    q = [(-a, -D / 2), (a, -D / 2), (a, D / 2), (-a, D / 2)]
    ks = [geo.hull("f", [(x, y, 1.0) for x, y in q], [(x, y, z1 if y > 0 else z0) for x, y in q], m["alu"])]
    for x0, x1, y0, y1 in (
        (0, 14.5 * U, 0, FROW + 5 * U),
        (14.5 * U + GAPS, 17.5 * U + GAPS, 0, FROW + 2 * U),
        (17.5 * U + 2 * GAPS, 21.5 * U + 2 * GAPS, 0, FROW + 5 * U),
    ):
        p = [
            (KX + x0 + 1.6, KY - y1 + 1.6),
            (KX + x1 - 1.6, KY - y1 + 1.6),
            (KX + x1 - 1.6, KY - y0 - 1.6),
            (KX + x0 + 1.6, KY - y0 - 1.6),
        ]
        ks.append(geo.face("f", [(x, y, plate_z(y) + 2.0) for x, y in p], (0, 0, 1), m["alu"]))
    mo = [
        geo.loft(
            "f",
            [oval(MW * r, ML * r, z, 12) for r, z in ((0.9, 1), (1, 9), (0.86, 22), (0.5, 31), (0.1, 33.5))],
            m["alu"],
        )
    ]
    return ks, mo


usb_plug, dvi_plug, fw_plug, mains_plug, brick = gi.usb_plug, gi.dvi_plug, gi.fw_plug, gi.mains_plug, gi.brick
__all__ = [
    "CORD",
    "MOUSE_CORD",
    "PORT",
    "brick",
    "dvi_plug",
    "dvi_socket",
    "far",
    "fw_plug",
    "keyboard",
    "keys",
    "mains_plug",
    "minidvi_plug",
    "mouse",
    "pl",
    "usb_plug",
]
