"""Keyboard of the Kaypro II: a blue steel tray, a brushed aluminium top plate, 62 black and 14 blue caps.

Local frame of the key field: x from the left edge of ESC, y up the plate from the top of the arrow
row, z 0 on the plate; `seat` lays it on the wedge. The wedge stands with its rear edge at y 0.
"""

import math

import geo
import keyboard as kb
import pipeline as pl

from machines import kaypro_art as pr

U = kb.U
W, D = 457.2, 203.2  # width and depth of the tray
REAR, NOSE, FOOT = 62.0, 21.0, 5.0  # heights of its walls, and the rubber feet under it
SLOPE = math.degrees(math.atan((REAR - NOSE) / D))
X0 = 189.5  # key field x of the middle of the machine
Y0 = 68.8  # plate y of the rear edge of the tray
TOP = (6.0, 5.6)
STEP = 5.4  # height of the shoulders over the plate at their edges
SINK, HIGH = 3.0, 14.5
PROUD = 5.4  # the socket stands out of the wall
JACK = (-83.0, 33.0)  # x and height of the telephone socket in the rear wall


class Key(kb.Key):
    def __init__(self, name, x, row, w=1.0, h=1.0, pad=False):
        super().__init__(x * U, row * U, w * U, h * U, (), "a", min(row, 4) if not pad else row, 0.55)
        self.name, self.pad = name, pad


def layout():
    """Every cap that `caps` makes; RETURN is L-shaped and comes from `ret`."""
    k = [Key(n, 11 + i, 0) for i, n in enumerate(("^u", "^d", "^l", "^r"))]
    k += [Key(n, i, 1) for i, n in enumerate(("ESC", "!\n1", "@\n2", "#\n3", "$\n4", "%\n5", "^\n6", "&\n7", "*\n8", "(\n9", ")\n0", "_\n-", "+\n=", "~\n`", "BACK\nSPACE"))]
    k += [Key("TAB", 0, 2, 1.5)] + [Key(n, 1.5 + i, 2) for i, n in enumerate((*"QWERTYUIOP", "{\n[", "}\n]"))] + [Key("DEL", 14.5, 2)]
    k += [Key("CTRL", -0.75, 3), Key("CAPS\nLOCK", 0.25, 3)]
    k += [Key(n, 1.75 + i, 3) for i, n in enumerate((*"ASDF", "BELL\nG", *"HJKL", ":\n;", "\"\n'"))] + [Key("|\n\\", 14.5, 3)]
    k += [Key("SHIFT", 0.62, 4, 1.18), Key("SHIFT", 12.62, 4, 1.18), Key("LINE\nFEED", 14.25, 4)]
    k += [Key(n, 2.25 + i, 4) for i, n in enumerate((*"ZXCVBNM", "<\n,", ">\n.", "?\n/"))]
    k += [Key("", 2.5, 5, 9)]
    x = 16.65
    for r, row in enumerate((("7", "8", "9", "-"), ("4", "5", "6", ","), ("1", "2", "3"))):
        k += [Key(n, x + i, r + 1, pad=True) for i, n in enumerate(row)]
    k += [Key("ENTER", x + 3, 3, 1, 2, True), Key("0", x, 4, 2, pad=True), Key(".", x + 2, 4, pad=True)]
    return k


def shoulders(m):
    """Low smooth steps, hollow across, that widen CAPS LOCK to the right and both SHIFT keys to either side."""
    out = []
    for x0, x1, row, s in ((1.25, 1.75, 3, 1), (0.25, 0.62, 4, -1), (1.80, 2.25, 4, 1), (12.25, 12.62, 4, -1), (13.80, 14.25, 4, 1)):
        a, b, n, loops = x0 * U, x1 * U, 6, []
        # the inner end runs into the sloping side of the key, the outer one has its own steep side
        a, b = (a - 2.6, b - 0.45) if s > 0 else (a + 0.45, b + 2.6)
        rear, front = -row * U - 0.45, -(row + 1) * U + 0.45
        for i in range(n + 1):
            t = i / n
            z = STEP - 1.5 * (1 - (2 * t - 1) ** 2)
            end = 0.8 if i == (n if s > 0 else 0) else 0.0
            x = a + (b - a) * t
            loops.append([geo.Vector((x, front, -SINK)), geo.Vector((x - s * end, front + 1.5, z)), geo.Vector((x - s * end, rear - 1.1, z)), geo.Vector((x, rear, -SINK))])
        ob = geo.loft("shoulder", loops, m["smooth"])
        geo.shade(ob, math.radians(35))
        out.append(ob)
    return out


def seat(obs):
    """From the plate onto the wedge: rear edge of the tray at y 0, soles on z 0."""
    for ob in obs:
        geo.move(ob, (-X0, -Y0, 0))
        geo.move(ob, (0, 0, REAR + FOOT + 1.3), (SLOPE, 0, 0))
    return obs


def ell(x0, y0, x1, y1, xm, ym, g, r, seg=2):
    """L-shaped outline of RETURN shrunk by g; the notch is at its upper left."""
    import ports

    p = [(x1 - g, -y1 + g), (x1 - g, -y0 - g), (xm + g, -y0 - g), (xm + g, -ym - g), (x0 + g, -ym - g), (x0 + g, -y1 + g)]
    return ports.rounded(p, r, seg)


def ret(m, arts):
    box = (12.75 * U, 2 * U, 14.5 * U, 4 * U, 13.5 * U, 3 * U)

    def lp(g, r, z, back=0.0):
        return geo.xy([(x, y + back) for x, y in ell(*box, g, r)], z)

    ob = geo.loft("caps_ret", [lp(0.45, 0.7, -SINK), lp(2.5, 1.9, HIGH - 0.9 - SINK, 1.0), lp(2.9, 1.7, HIGH - 0.2 - SINK, 1.0), lp(3.35, 1.6, HIGH - SINK, 1.0)], m["key"], False, True)
    lay, me = pl.layer(ob.data, "art").data, ob.data
    dark = arts["keys"]["cap"][:2]
    u0, v0, u1, v1 = arts["ret"]
    w, h = 1.75 * U - TOP[0], U - TOP[1]
    cx, cy = 13.625 * U, -3.5 * U + 1.0
    for lp_ in me.loops:
        lay[lp_.index].uv = dark
    z = HIGH - SINK
    top = geo.decal("caps_word", w, h, (cx, cy, z + 0.04), (1, 0, 0), (0, 1, 0), m["key"], (u0, v0, u1, v1))
    return [ob, top]


def caps(m, arts):
    keys = layout()
    kb.assign(keys, arts["keys"])
    out = []
    sculpt = {0: (1.6, 7), 1: (0.9, 5), 2: (0.2, 1), 3: (0, -3), 4: (0.4, -7)}
    for pad, tone in ((False, "cap"), (True, "pad")):
        some = [k for k in keys if k.pad == pad]
        for k in some:
            if k.w > 5 * U:
                k.dish = 0.0
        out.append(kb.caps("caps", some, {"a": m["key"]}, arts["keys"][tone], TOP, HIGH, 1.0, sculpt, 1.7, True, 2))
    for ob in out:
        geo.move(ob, (0, 0, -SINK))
    return out + ret(m, arts) + shoulders(m)


def field():
    """Outline of the cut-out round the main keys, clockwise corners in key units, then the pad's."""
    g = 0.05
    main = [(11 - g, -g), (15 + g, -g), (15 + g, 2 - g), (15.5 + g, 2 - g), (15.5 + g, 4 + g), (15.25 + g, 4 + g), (15.25 + g, 5 + g), (11.5 + g, 5 + g),
            (11.5 + g, 6 + g), (2.5 - g, 6 + g), (2.5 - g, 5 + g), (0.25 - g, 5 + g), (0.25 - g, 4 + g), (-0.75 - g, 4 + g), (-0.75 - g, 3 - g), (-g, 3 - g),
            (-g, 1 - g), (11 - g, 1 - g)]  # fmt: skip
    pad = [(16.65 - g, 1 - g), (20.65 + g, 1 - g), (20.65 + g, 5 + g), (16.65 - g, 5 + g)]
    return [[(x * U, -y * U) for x, y in p] for p in (main, pad)]


def printed(ob, rect):
    """Flat print of one colour: every corner takes the middle of `rect` in the decal sheet, and it looks up."""
    lay = pl.layer(ob.data, "art").data
    for q in lay:
        q.uv = ((rect[0] + rect[2]) / 2, (rect[1] + rect[3]) / 2)
    if ob.data.polygons[0].normal.z < 0:
        ob.data.flip_normals()
    return ob


def plate(m, arts):
    """Aluminium top, its printed frame and badge, the black pit round the keys."""
    xm = X0
    w, back, front = W - 3.0, Y0 - 1.6, Y0 - D / math.cos(math.radians(SLOPE)) + 1.6

    def lp(g, z):
        return geo.xy(geo.rrect(w - 2 * g, back - front - 2 * g, 2.6, 3, xm, (back + front) / 2), z)

    # one folded sheet, open below: flat, rolled edge and skirt in one skin
    slab = geo.loft("plate", [lp(2.6, -1.4), lp(1.4, -7.5), lp(0, -7.5), lp(0, -2.4), lp(0.35, -1.2), lp(1.2, -0.35), lp(2.4, 0)], m["alu"])
    holes = [geo.prism("s", p, "z", -9, 9, None) for p in field()]
    geo.cut(slab, holes, m["alu"])
    slab.data.materials.append(m["edge"])  # the grain runs over the flat only: on the rolled edge it breaks into teeth
    for p in slab.data.polygons:
        if p.normal.z < 0.995:
            p.material_index = len(slab.data.materials) - 1
    out = [slab]
    for p in field():  # walls of the pit and its floor
        n = len(p)
        out.append(geo.loft("fill_pit", [geo.xy(p[::-1], -1.39), geo.xy(p[::-1], -SINK - 1.2)], m["void"], False, True))
        assert n
    r = 15.0
    fr = geo.rrect(434.0, 131.6, r, 6, 190.2, -58.2)
    inn = geo.rrect(434.0 - 3.2, 131.6 - 3.2, r - 1.6, 6, 190.2, -58.2)
    cream = arts["cream"][0]
    out.append(printed(geo.loft("d_frame", [geo.xy(fr, 0.1), geo.xy(inn, 0.1)], m["decal"], False, False), cream))
    out.append(geo.decal("d_frame", 1.6, 128.6, (306.3, -58.2, 0.1), (1, 0, 0), (0, 1, 0), m["decal"], (*[(cream[0] + cream[2]) / 2, (cream[1] + cream[3]) / 2] * 2,)))
    out.append(geo.decal("d_badge", 74.0, 9.8, (10.2, 38.4, 0.1), (1, 0, 0), (0, 1, 0), m["decal"], arts["badge"][0]))
    out.append(geo.cylinder("lamp", 1.7, -1, STEP - 1.15, "z", m["lamp"], (1.42 * U, -3.5 * U + 0.2), 12, 0.2))
    return out


def tray(m, arts):
    """Folded steel tray with its slit and telephone socket, side catches, screws and feet."""
    t = 1.1
    prof = [(-D, FOOT), (0, FOOT), (0, FOOT + REAR), (-D, FOOT + NOSE)]
    inn = [(-D + t, FOOT + t), (-t, FOOT + t), (-t, FOOT + REAR + 4), (-D + t, FOOT + NOSE + 4)]
    # the plate stands in the tray: the walls end just under its rolled edge
    low = [(y, z - (3.6 if z > FOOT + 10 else 0)) for y, z in prof]
    ob = geo.prism("tray", low, "x", -W / 2, W / 2, m["blue"], 1.6, 3)
    geo.cut(ob, [geo.prism("s", inn, "x", -W / 2 + t, W / 2 - t, None)], m["blue"])
    x, z = JACK[0], JACK[1] + FOOT
    geo.cut(ob, [geo.prism("s", [(x - 7.4, z - 8), (x + 7.4, z - 8), (x + 7.4, z + 8.4), (x + 2.2, z + 8.4), (x + 2.2, z + 60), (x - 2.2, z + 60), (x - 2.2, z + 8.4), (x - 7.4, z + 8.4)],
                             "y", -8, 5, None)], m["blue"])  # fmt: skip
    out = [ob, *socket(m, x, z, PROUD, "beige", 15.8, 22.0), geo.box("sock", (7.6, 8.0, 7.6), (x, -1.4, z + 10.2), m["beige"], 0.6, 1)]
    out.append(geo.box("skirt", (16.0, 0.6, 26.0), (x, -2.4, FOOT + REAR - 30.0), m["alu"], 0))  # the plate's rear flange, seen in the slit
    for s in (-1, 1):
        for y in (-20, -D + 22):
            out.append(foot(m, s * 200, y, FOOT, 8.0, FOOT))
        # catch for the latch of the case, riveted to the side
        a, b0, b = s * (W / 2 - 0.2), s * (W / 2 + 3.0), s * (W / 2 + 7.0)
        c = geo.hull("catch", [(a, -114, FOOT + 18), (b, -110, FOOT + 19), (b0, -84, FOOT + 19), (a, -82, FOOT + 18)],
                     [(a, -114, FOOT + 31), (b, -110, FOOT + 30), (b0, -84, FOOT + 30), (a, -82, FOOT + 31)], m["rubber"], 0.5, 1)
        out.append(c)
        for y in (-30, -D + 26):
            z1 = FOOT + REAR + y * math.tan(math.radians(SLOPE)) - 11
            out += side_screw(m, arts, s, W / 2, y, z1, 2.6)
    return out


def foot(m, x, y, h, r, top):
    """Rubber foot with the washer of its screw; top is the height of the sheet it is fixed to."""
    n = 16
    rings = [(r * 1.0, top), (r * 0.86, top - h), (r * 0.42, top - h), (r * 0.42, top - h * 0.55)]
    ob = geo.loft("foot", [[geo.Vector((x + q * math.cos(2 * math.pi * i / n), y + q * math.sin(2 * math.pi * i / n), z)) for i in range(n)] for q, z in rings], m["rubber"], True, True)
    return ob


def side_screw(m, arts, s, x, y, z, r):
    """Cross-head screw in a side wall; s is the side it looks to."""
    n = 12
    out = [geo.loft("screw", [[geo.Vector((s * (x + d), y + q * math.cos(2 * math.pi * i / n), z + q * math.sin(2 * math.pi * i / n))) for i in range(n)]
                              for q, d in ((r, -0.1), (r * 0.94, 0.5), (r * 0.6, 1.3), (r * 0.25, 1.55))], m["steel"], False, True)]  # fmt: skip
    out.append(geo.decal("d_cross", r * 1.15, r * 1.15, (s * (x + 1.62), y, z), (0, s, 0), (0, 0, 1), m["decal"], arts["cross"][0]))
    return out


def socket(m, x, z, y, mat, w=14.6, h=17.0):
    """Four-way telephone socket, latch slot up, its face at y looking back."""
    ob = geo.box("sock", (w - 0.6, 13, h - 1.4), (x, y - 6.5, z - h / 2 + 0.7), m[mat], 0.3, 1)
    o = [(-4.1, -5.4), (4.1, -5.4), (4.1, 1.6), (2.4, 1.6), (2.4, 3.4), (1.6, 3.4), (1.6, 5.6), (-1.6, 5.6), (-1.6, 3.4), (-2.4, 3.4), (-2.4, 1.6), (-4.1, 1.6)]
    geo.cut(ob, [geo.prism("s", [(x + a, z + b) for a, b in o], "y", y - 11, y + 3, None)], m["void"])
    return [ob] + [geo.box("wire", (0.5, 8, 0.45), (x + (i - 1.5) * 1.15, y - 5.6, z - 5.0), m["gold"], 0) for i in range(4)]


def keyboard(m, arts):
    top = seat(plate(m, arts) + caps(m, arts))
    return tray(m, arts), top


def far(mat):
    f = FOOT
    body = geo.prism("f", [(-D, 1), (0, 1), (0, f + REAR), (-D, f + NOSE)], "x", -W / 2, W / 2, mat)

    def slab(x0, x1, y0, y1, h=11.0):
        ob = geo.hull("f", [(x0 * U, -y1 * U, -1), (x1 * U, -y1 * U, -1), (x1 * U, -y0 * U, -1), (x0 * U, -y0 * U, -1)],
                      [(x0 * U + 2, -y1 * U + 3, h), (x1 * U - 2, -y1 * U + 3, h), (x1 * U - 2, -y0 * U - 1, h), (x0 * U + 2, -y0 * U - 1, h)], mat)  # fmt: skip
        return ob

    k = [slab(11, 15, 0, 1.02), slab(0, 15, 1, 2.02), slab(0, 15.5, 2, 3.02), slab(-0.75, 15.5, 3, 4.02), slab(0.25, 15.25, 4, 5.02), slab(2.5, 11.5, 5, 6), slab(16.65, 20.65, 1, 5)]
    return [body, *seat(k)]
