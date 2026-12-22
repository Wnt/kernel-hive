"""Keyboard, graphics tablet and pen of the PERQ. Sources: perq.sources.md.

Keyboard frame: x 0 in the middle, y 0 at the front edge, z 0 the desk. The light top tray is built lying flat, `seat` tips it
up on its brown wedge. The arrangement of the keys is the one Three Rivers' own KeyTest program draws. The outline of the keys is
read by perq_art outside Blender too.
"""

import math

import geo
import keyboard as kb

from machines import perq_art as print_art

U = kb.U
KW, KD, KT = 375.0, 180.0, 17.0  # tray: width, length along the slope, thickness
SLOPE, NOSE = 15.0, 10.0  # degrees; height of the tray's lower front edge
TOP = (6.4, 5.2)
KX, KY = -8.25 * U, 124.2  # left end of the key field, its rear edge along the tray
SPACE = (3.75, 9.25)  # start and width of the space bar
DIGITS = "1! 2@ 3# 4$ 5% 6^ 7& 8* 9( 0) -_ =+".split()


def pair(s):
    return s if len(s) == 1 else f"{s[1]}\n{s[0]}"


def blocks():
    """(caps, low slabs of the stepped keys) as (x, row, width, rows, legend) in key units."""
    caps, low = [], []

    def add(x, r, w, s, h=1, step=None):
        if step:
            low.append((x, r, w, h, ""))
            caps.append((x + step[0], r, step[1], h, s))
        else:
            caps.append((x, r, w, h, s))

    add(0, 0, 1, "INS")
    for i, s in enumerate(DIGITS):
        add(2 + i, 0, 1, pair(s))
    add(14, 0, 1.5, "BACK\nSPACE")
    add(15.5, 0, 1, "OOPS")
    add(0, 1, 1, "DEL")
    add(1, 0, 1, "", 2)  # Tab is an L: a tall key and a wide one in one piece
    add(1, 1, 1.5, "TAB")
    for i, s in enumerate([*"QWERTYUIOP", "[{", "]}"]):
        add(2.5 + i, 1, 1, pair(s))
    add(14.5, 1, 1, "", 2)  # Return: tall at the right, wide below
    add(13.75, 2, 1.75, "RETURN")
    add(15.5, 1, 1, pair("\\|"))
    add(0, 2, 1, "HELP")
    add(1, 2, 1.75, "SHIFT\nLOCK", step=(0.0, 1.25))
    for i, s in enumerate([*"ASDFGHJKL", ";:", "'\""]):
        add(2.75 + i, 2, 1, pair(s))
    add(15.5, 2, 1, pair("`~"))
    add(0, 3, 1, "CTRL")
    add(1, 3, 2.25, "SHIFT", step=(0.45, 1.3))
    for i, s in enumerate([*"ZXCVBNM", ",<", ".>", "/?"]):
        add(3.25 + i, 3, 1, pair(s))
    add(13.25, 3, 2.25, "SHIFT", step=(0.45, 1.3))
    add(15.5, 3, 1, "LF")
    add(SPACE[0], 4, SPACE[1], "")
    return caps, low


def keys():
    """Keycaps with their legends, for the artwork and for `keyboard`."""
    out = []
    for x, r, w, h, s in blocks()[0]:
        out.append(kb.Key(x * U, r * U, w * U, h * U, print_art.legend(s) if s else (), "a", 1 if h == 2 and x < 5 else r if h == 1 else 2, 0.7 if s and w < 1.4 else 0.0))
    return out


def seat(ob, z=0.0):
    """From the flat frame of the tray (y along the slope, z 0 its lower face) to the desk."""
    return kb.tilt_onto(geo.move(ob, (0, 0, z)), SLOPE, 4.4, NOSE)


def tray(m):
    """Light top part: a rib runs round its lower edge."""
    c = m["cream"]

    def lp(i, z, r=11.0):
        return geo.xy(geo.rrect(KW - 2 * i, KD - 2 * i, r - i * 0.6, 6, 0, KD / 2), z)

    loops = [lp(3, 0.0), lp(0.6, 0.0), lp(0, 0.7), lp(0, 4.6), lp(0.6, 5.4), lp(2.2, 5.9), lp(2.6, 6.6)]
    loops += [lp(2.6 + i, KT - a) for i, a in reversed(geo.edge_arc(3.4, 4))]
    ob = geo.loft("ktray", loops, c)
    geo.cut(ob, [geo.prism("s", [(137, KT + 0.05), (168.6, KT - 3.2), (169.2, KT - 2.6), (169.2, KT + 9), (137, KT + 9)], "x", -157, 157, None)], c)
    x0, x1 = KX - 1.6, KX + 16.5 * U + 1.6
    a, b = KY - 4 * U - 1.4, KY + 1.4
    geo.cut(ob, [geo.prism("s", geo.rrect(x1 - x0, b - a, 1.6, 2, (x0 + x1) / 2, (a + b) / 2), "z", KT - 8, KT + 9, None)], m["pit"])
    s0, s1 = KX + SPACE[0] * U - 2.0, KX + sum(SPACE) * U + 2.0
    geo.cut(ob, [geo.prism("s", geo.rrect(s1 - s0, U + 6, 1.6, 2, (s0 + s1) / 2, a - U / 2 + 1.6), "z", KT - 8, KT + 9, None)], m["pit"])
    return seat(ob)


def keyboard(m, arts):
    white = arts["keys"]["white"]
    caps = keys()
    kb.assign(caps, arts["keys"])
    low = [kb.Key(x * U, r * U, w * U, h * U, (), "a", 2, 0) for x, r, w, h, _ in blocks()[1]]
    for k in low:
        k.rect = white
    mats = {"a": m["key"]}
    sculpt = {0: (1.2, 5), 1: (0.5, 3), 2: (0, 0), 3: (0, -2), 4: (-0.6, -4)}
    top = kb.caps("caps", caps, mats, white, TOP, 13.4, 0.8, sculpt, 1.7, True, 2, False)
    # a colour of its own: the keys' shadows are baked from above, where these lie under the caps
    steps = kb.caps("caps_low", low, {"a": m["keylow"]}, white, (3.0, 2.8), 7.6, 0.3, {2: (0, 0)}, 1.4, False, 1, False)
    out = [tray(m)]
    for ob in (top, steps):
        geo.move(ob, (KX, KY, 0))
        out.append(seat(ob, KT - 4.4))
    t = math.tan(math.radians(SLOPE))
    wedge = geo.prism("kwedge", [(9, 3.4), (150, 3.4), (166, NOSE + 165 * t - 1.2), (9, NOSE + 8 * t - 0.8)], "x", -181, 181, m["brown"], 1.4, 2)
    out.append(wedge)
    for x in (-160, 160):
        for y in (22, 138):
            out.append(geo.cylinder("kpad", 6.5, 0.2, 4.4, "z", m["black"], (x, y), 14, 0.8))
    out.append(geo.cylinder("kboot", 4.2, 154, 170, "y", m["black"], (KCORD[0], KCORD[2]), 12, 0.8))
    return out


KCORD = (60.0, 168.0, 20.0)  # where the cord leaves the rear of the wedge

# --- tablet: own frame, middle of the slab at 0, 0 --------------------------------------------------
TW, TZ, TT = 395.0, 40.0, 13.0  # size, height of the surface, thickness of the slab
TIP, TAIL = (-101.0, -22.0), (-42.5, 120.0)  # pen point and the end where its cord leaves
TCORD = (120.0, 170.0, 14.0)


def tablet(m):
    c = m["white"]

    def lp(i, z, r=5.0):
        return geo.xy(geo.rrect(TW - 2 * i, TW - 2 * i, max(r - i, 0.8), 4), z)

    slab = geo.loft("tslab", [lp(1.2, TZ - TT), lp(0, TZ - TT + 1.2), *(lp(i, TZ - a) for i, a in reversed(geo.edge_arc(1.8, 3)))], c)
    x, y = -TW / 2 + 57, TW / 2 - 55
    e = 0.9
    line = [(x, y - 310), (x + e, y - 310), (x + e, y - 7), *[(x + 7 - (7 - e) * math.cos(a), y - 7 + (7 - e) * math.sin(a)) for a in (0.5, 1.05)], (x + 7, y - e), (x + 303, y - e), (x + 303, y),
            (x + 7, y), *[(x + 7 - 7 * math.cos(a), y - 7 + 7 * math.sin(a)) for a in (1.05, 0.5)], (x, y - 7)]  # fmt: skip
    out = [slab, geo.face("tline", [(a, b, TZ + 0.12) for a, b in line], (0, 0, 1), m["fan"])]
    out.append(geo.box("tbase", (TW - 50, TW - 50, TZ - TT - 2), (0, 0, 3.0), m["black"], 2.0, 2))
    for sx in (-150, 150):
        for sy in (-150, 150):
            out.append(geo.cylinder("tpad", 9, 0.2, 4, "z", m["black"], (sx, sy), 12, 0.8))
    out.append(geo.cylinder("tboot", 4.0, 170, 186, "y", m["black"], (TCORD[0], TCORD[2]), 12, 0.8))
    return out + pen(m)


def pen(m):
    """Stylus lying on the tablet, its thin cord in the arc of the advertisement, over the right edge and away behind."""
    a, b = geo.Vector((*TIP, TZ + 1.0)), geo.Vector((*TAIL, TZ + 5.4))
    d = b - a
    ln = d.length
    prof = [(0, 0.5), (2.2, 0.8), (3, 1.5), (13, 3.4), (22, 4.9), (30, 5.2), (ln - 22, 5.0), (ln - 10, 4.0), (ln - 1, 2.6), (ln, 1.4)]
    loops = [[geo.Vector((r * math.cos(2 * math.pi * i / 14), q, r * math.sin(2 * math.pi * i / 14))) for i in range(14)] for q, r in prof]
    ob = geo.loft("pen", loops, m["pen"])
    pitch = math.degrees(math.asin(d.z / ln))
    geo.move(ob, (0, 0, 0), (pitch, 0, 0))
    geo.move(ob, a, (0, 0, math.degrees(math.atan2(-d.x, d.y))))
    r = TW / 2
    x, y, z = b
    pts = [b - d.normalized() * 2, b + d.normalized() * 10, (-22, 148, z), (25, 177, z), (75, 193, z), (118, 194, z), (152, 180, z), (184, 154, z - 1), (204, 126, TZ + 0.5), (213, 92, TZ - 3), (213, 50, TZ - 14), (202, 4, 13), (190, -14, 4), (184, 6, 2.2), (184, 90, 2.2), (182, 160, 2.4), (168, 196, 5), (146, 200, 11), (134, 180, 14)]
    return [ob, geo.tube("pencord", pts, 1.4, m["pencord"], 6, 7), geo.cylinder("tboot", 2.6, 170, 184, "y", m["black"], (134, 14), 10, 0.5)]


def far_keyboard(mat):
    t = math.tan(math.radians(SLOPE))
    k = KT / math.cos(math.radians(SLOPE))
    d = KD * math.cos(math.radians(SLOPE))
    body = geo.prism("f", [(0, NOSE), (0, NOSE + k), (d, NOSE + k + d * t), (d + 4, NOSE + d * t), (150, 3), (9, 3)], "x", -KW / 2, KW / 2, mat)
    a, b = KY - 4 * U, KY
    keys_ = geo.prism("f", [(a, KT - 1), (a + 2, KT + 8), (b - 3, KT + 9), (b, KT - 1)], "x", KX, KX + 16.5 * U, mat)
    bar = geo.prism("f", [(a - U, KT - 1), (a - U + 2, KT + 8), (a, KT + 8), (a, KT - 1)], "x", KX + SPACE[0] * U, KX + sum(SPACE) * U, mat)
    return [body, seat(keys_), seat(bar)]


def far_tablet(mat):
    a, b = TW / 2, TW / 2 - 25

    def sq(q, z):
        return geo.xy([(-q, -q), (q, -q), (q, q), (-q, q)], z)

    return [geo.loft("f", [sq(b, 1), sq(b, TZ - TT), sq(a, TZ - TT), sq(a, TZ)], mat, False, True)]
