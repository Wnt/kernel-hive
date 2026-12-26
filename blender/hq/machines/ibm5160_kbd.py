"""IBM Model F keyboard of the PC/XT, 83 keys. Local frame: middle of the case at 0, 0; z 0 the desk.

The case is modelled lying flat and then tipped up on its two feet. Sources: ibm5160.sources.md.
"""

import math

import geo
import keyboard as kb
from commodore import plate

from machines import ibm5160_art as print_art

U = kb.U
CW, CD, NOSE, REAR = 462.0, 200.0, 17.0, 20.0  # width, depth, front height, radius of the rear roll
RISE = 5.74  # degrees, on the feet
TOP = (5.6, 5.4)
FX, MX = 0.0, 2 * U + 8.0  # left edges of the function block and the main block
FIELD = MX + 18.75 * U
KY = 23.0  # rear edge of the key field
SLOPE = math.degrees(math.atan((2 * REAR - NOSE) / (CD - REAR - 8.5)))
SINK = 6.4  # skirts of the caps below the panel
BOOT = (-CW / 2 + 83, CD / 2 - 3, REAR + 1)


def ztop(y):
    return NOSE + (y + CD / 2 - 8.5) * math.tan(math.radians(SLOPE))


def keys():
    """(raised caps with legends, low slabs of the stepped keys)."""
    caps, slabs = [], []

    def add(x, r, s, w=1.0, tone="light", h=1):
        px, py = x, r * U
        if w > 1 or h > 1:
            slabs.append(kb.Key(px, py, w * U, h * U, (), tone, 2, 0))
            px += (w - 1) * U / 2
            py += (h - 1) * U / 2
        caps.append(kb.Key(px, py, U, U, print_art.legend(s), tone, r, 0.7))
        return x + w * U

    for i in range(10):
        add(FX + (i % 2) * U, i // 2, f"F{i + 1}", tone="dark")
    x = add(MX, 0, "Esc", tone="dark")
    for s in ("!\n1", "@\n2", "#\n3", "$\n4", "%\n5", "^\n6", "&\n7", "*\n8", "(\n9", ")\n0", "—\n-", "+\n="):
        x = add(x, 0, s)
    x = add(x, 0, "BKSP", 1.75, "dark")
    x = add(x, 0, "Num\nLock", 2, "dark")
    add(x, 0, "Scroll\nLock", 2, "dark")
    x = add(MX, 1, "TAB", 1.5, "dark")
    for s in (*"QWERTYUIOP", "{\n["):
        x = add(x, 1, s)
    ent = add(x, 1, "}\n]", 1.25)
    x = add(ent, 1, "ENTER", 1, "dark", 2)
    for s in ("num:7|Home", "num:8|u", "num:9|PgUp"):
        x = add(x, 1, s)
    pad = x
    add(pad, 1, "num:-|", tone="dark")
    x = add(MX, 2, "Ctrl", 1.75, "dark")
    for s in (*"ASDFGHJKL", ":\n;", "\"\n'", "~\n`"):
        x = add(x, 2, s)
    x = ent + U
    for s in ("num:4|l", "num:5|", "num:6|r"):
        x = add(x, 2, s)
    add(pad, 2, "num:+|", 1, "dark", 3)
    x = add(MX, 3, "SHIFT", 1.25, "dark")
    for s in ("|\n\\", *"ZXCVBNM", "<\n,", ">\n.", "?\n/"):
        x = add(x, 3, s)
    add(x, 3, "SHIFT", 1.5, "dark")
    x = add(ent, 3, "PrtSc\n*", tone="dark")
    for s in ("num:1|End", "num:2|d", "num:3|PgDn"):
        x = add(x, 3, s)
    x = add(MX, 4, "Alt", 2, "dark")
    caps.append(kb.Key(x, 4 * U, 9.75 * U, U, (), "light", 4, 0))
    x = add(x + 9.75 * U, 4, "Caps\nLock", 2, "dark")
    x = add(x, 4, "num:0|Ins", 2)
    add(x, 4, "num:.|Del", 2)
    return caps, slabs


def layout():
    return keys()[0]


def seat(ob):
    """From the flat key plane onto the sloping case top."""
    geo.move(ob, (-FIELD / 2, 0, 0))
    return kb.tilt_onto(ob, SLOPE, KY, ztop(KY) - SINK)


def case(m):
    a = [math.radians(d) for d in (-90, -120, -150, -180, -210, -240, -270 + SLOPE)]
    pts = [(-CD / 2 + 8.5 + 8.5 * math.cos(t), 8.5 + 8.5 * math.sin(t)) for t in a]
    c = CD / 2 - REAR
    a = [math.radians(d) for d in (90 + SLOPE, 72, 54, 36, 18, 0, -18, -36, -54, -72, -90)]
    pts += [(c + REAR * math.cos(t), REAR + REAR * math.sin(t)) for t in a]
    ob = geo.prism("kcase", pts, "x", -CW / 2, CW / 2, m["mon"], 2.4, 3)
    # the panel round the keys sinks towards the ridge behind them
    y0, y1, w = KY + 12.5, KY - 5 * U + 12, FIELD / 2 + 10.5
    prof = [(y1, ztop(y1) - 0.02), (y0, ztop(y0) - 3.4), (y0, ztop(y0) + 20), (y1, ztop(y1) + 20)]
    geo.cut(ob, [geo.prism("s", prof, "x", -w, w, None)], m["mon"])
    caps, slabs = keys()
    every = caps + slabs
    for block in ([k for k in every if k.x < MX - 1], [k for k in every if k.x >= MX - 1]):
        geo.cut(ob, [seat(kb.well(block, -3.0, 40, 1.6, 2.6))], m["dark"])
    e, t = y0 + 4.4, ztop(y0)
    bar = [(e, ztop(e) - 1), (e, ztop(e) + 1.9), (e - 1, t + 2.8), (y0 + 0.5, t + 2.6), (y0, t + 2.0), (y0, t - 2)]
    return [ob, geo.prism("ridge", bar, "x", -w, w, m["mon"], 0.5, 2)]


def feet(m):
    """Tilt knobs at both ends, each turning a foot; they stand fully out."""
    out, y, z = [], CD / 2 - REAR, REAR
    for s in (-1, 1):
        a, b = sorted((s * (CW / 2 - 1), s * (CW / 2 + 2.6)))
        out.append(geo.cylinder("disc", 17.6, a, b, "x", m["lever"], (y, z), 36, 0.7))
        out.append(geo.box("grip", (17, 6, 29), (s * (CW / 2 + 10.4), y - 1, z - 14.5), m["lever"], 1.6, 2))
        x = s * (CW / 2 - 8)
        prof = [(y - 7, z), (y - 6, -13), (y - 3, -17.2), (y + 3, -17.2), (y + 6, -13), (y + 7, z)]
        out.append(geo.prism("foot", prof, "x", x - 3, x + 3, m["lever"], 0.8, 2))
    return out


def rise(ob):
    return geo.move(ob, (0, 0, 0), (RISE, 0, 0), (0, -CD / 2 + 8.5, 0))


def keyboard(m, arts):
    caps, slabs = keys()
    kb.assign(caps, arts["keys"])
    white = arts["keys"]["white"]
    for k in slabs:
        k.rect = white
    mats = {"light": m["key"], "dark": m["keydark"]}
    sculpt = {0: (0.5, 3), 1: (0.2, 1.5), 2: (0, 0), 3: (0, -1.5), 4: (0, -2)}
    low = kb.caps("caps_low", slabs, mats, white, (3.4, 3.2), 7.2, 0.4, {2: (0, 0)}, 1.4, False, 2)
    top = kb.caps("caps", caps, mats, white, TOP, 14.6, 0.9, sculpt, 1.7, True, 2)
    out = case(m) + [seat(low), seat(top)] + feet(m)
    x, y = -CW / 2 + 17.5 + 13, CD / 2 - 24 - 13
    up = geo.Vector((0, 1, math.tan(math.radians(SLOPE)))).normalized()
    n = geo.Vector((0, -up.z, up.y))
    seat_ = geo.box("seat", (27, 27, 1.0), (0, 0, -0.78), m["dark"], 0)  # the joint round the badge
    out.append(geo.move(seat_, (x, y, ztop(y)), (SLOPE, 0, 0)))
    out.append(plate(m, arts, "bkbd", 26, 26, geo.Vector((x, y, ztop(y))) + n * 0.32, (1, 0, 0), up))

    def ring(r, d):
        t = [2 * math.pi * i / 18 for i in range(18)]
        return [geo.Vector((BOOT[0] + r * math.cos(q), BOOT[1] + d, BOOT[2] + r * math.sin(q))) for q in t]

    # moulding joint along the rear, and the legend on the front of the Scroll Lock cap
    out.append(geo.box("kseam", (CW - 7, 0.6, 0.7), (0, CD / 2 - 0.45, 15.6), m["dark"], 0))
    k = next(k for k in caps if k.x > MX + 17 * U and k.row == 0)
    rect, asp = arts["break"]
    a, b = (-(U - 1.1) / 2 + 0.05, 2.0), (-(U - TOP[1] + 1.0) / 2 + 0.9, 14.2)
    t = 0.7
    at = (k.x + U / 2, -(k.y + U / 2) + a[0] + (b[0] - a[0]) * t - 0.12, a[1] + (b[1] - a[1]) * t)
    out.append(seat(geo.decal("d_break", 2.5 * asp, 2.5, at, (1, 0, 0), (0, b[0] - a[0], b[1] - a[1]), m["decal"], rect)))
    out.append(geo.loft("boot", [ring(8.2, 0), ring(7.6, 3), ring(5.4, 15), ring(4.2, 15.2)], m["cable"], False, True))
    return [rise(ob) for ob in out]


def boot_end():
    """Where the cord leaves the boot once the keyboard is tipped up."""
    a = math.radians(RISE)
    y, z = BOOT[1] + 15 + CD / 2 - 8.5, BOOT[2]
    return (BOOT[0], -CD / 2 + 8.5 + y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a))


def far(mat):
    f = KY - 5 * U
    pts = [(-92, 0.5), (-100, 8), (-92, ztop(-92)), (82, ztop(82) - 0.6), (94, 34), (100, 21), (95, 6), (82, 0.5)]
    ob = geo.prism("f", pts, "x", -CW / 2, CW / 2, mat)
    top = [(f, ztop(f) - 3), (f + 1.5, ztop(f) + 8), (KY - 3, ztop(KY) + 7), (KY, ztop(KY) - 3)]
    ob = geo.join([ob, geo.prism("f", top, "x", -FIELD / 2, FIELD / 2, mat)], "f")
    grips = [geo.box("f", (17, 6, 29), (s * (CW / 2 + 9), 79, 5.5), mat, 0) for s in (-1, 1)]
    return [rise(o) for o in (ob, *grips)]
