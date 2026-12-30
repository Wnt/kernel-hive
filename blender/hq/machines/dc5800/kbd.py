"""HP USB standard keyboard KU-0316 of the dc5800, in its own frame: z 0 the desk, the user at -Y, x 0 the middle.

Plan and key places SCALED from HP's own drawing (hardware guide, figure 1-5) and compared with video frames and
photographs of a KU-0316, size MEASURED 458 x 163 x 25 mm; the slope of the top is an ESTIMATE. Sources: sources.md.
"""

import math

import geo
import keyboard as kb
from parts import mark
from machines.ultra20.ports import usb_plug

from machines.dc5800.live import tag

U = kb.U
W, D = 458.0, 162.0
KX, KY = -218.2, 54.1  # left edge of the keys, rear edge of the function row
RISE, NOSE = 0.082, 10.6  # slope of the top, its height at the front edge
SLOPE = math.degrees(math.atan(RISE))
SINK = 5.6
BAND = 28.6  # front edge of the silver band
CORD = (0.0, D / 2, 13.0)


def ztop(y):
    return NOSE + (y + D / 2) * RISE


def keys():
    """(keys with legends, low step of the Caps Lock key, clusters for the wells)."""
    from machines.dc5800.art import legend as leg

    caps, slabs, wells = [], [], []

    def run(x, y, spec, row, well=True):
        n = len(caps)
        for ent in spec:
            s, w, h = (*((ent,) if isinstance(ent, str) else ent), 1, 1)[:3]
            tw = w
            if s == "Caps Lock":
                slabs.append(kb.Key(x * U, y * U, w * U, U, (), "k", row, 0))
                tw = 1.45
            caps.append(kb.Key(x * U, y * U, tw * U, h * U, leg(s) if s else (), "k", row, 0.7 if s else 0))
            x += w
        if well:
            wells.append(caps[n:])

    run(0, 0, ["Esc"], 0)
    for x, a in ((2, 1), (6.5, 5), (11, 9)):
        run(x, 0, [f"F{a + i}" for i in range(4)], 0)
    run(15.5, 0, ["Print\nScreen\nSysRq", "Scroll\nLock", "Pause\nBreak"], 0)
    n, r = len(caps), 1.57
    run(0, r, ["~\n`", "!\n1", "@\n2", "#\n3", "$\n4", "%\n5", "^\n6", "&\n7", "*\n8", "(\n9", ")\n0", "—\n-", "+\n=", ("BKSP", 2)], 1, False)
    run(0, r + 1, [("TAB", 1.5), *"QWERTYUIOP", "{\n[", "}\n]", ("¦\n\\", 1.5)], 2, False)
    run(0, r + 2, [("Caps Lock", 1.75), *"ASDFGHJKL", ":\n;", "\"\n'", ("ENTER", 2.25)], 3, False)
    run(0, r + 3, [("SHIFT", 2.25), *"ZXCVBNM", "<\n,", ">\n.", "?\n/", ("SHIFT", 2.75)], 4, False)
    run(0, r + 4, [("Ctrl", 1.5), ("WIN", 1.25), ("Alt", 1.25), ("", 5.75), ("Alt", 1.25), ("WIN", 1.25), ("MENU", 1.25), ("Ctrl", 1.5)], 4, False)
    wells.append(caps[n:])
    n = len(caps)
    run(15.5, r, ["Insert", "Home", "Page\nUp"], 1, False)
    run(15.5, r + 1, ["Delete", "End", "Page\nDown"], 2, False)
    wells.append(caps[n:])
    run(16.5, r + 3, ["arr:u"], 4)
    run(15.5, r + 4, ["arr:l", "arr:d", "arr:r"], 4)
    n, x = len(caps), 19.05
    run(x, r, ["Num\nLock", "/", "*", "-"], 1, False)
    run(x, r + 1, ["num:7|Home", "num:8|u", "num:9|PgUp", ("+", 1, 2)], 2, False)
    run(x, r + 2, ["num:4|l", "num:5|", "num:6|r"], 3, False)
    run(x, r + 3, ["num:1|End", "num:2|d", "num:3|PgDn", ("Enter", 1, 2)], 4, False)
    run(x, r + 4, [("num:0|Ins", 2), "num:.|Del"], 4, False)
    wells.append(caps[n:])
    return caps, slabs, wells


def seat(ob):
    geo.move(ob, (KX, 0, 0))
    return kb.tilt_onto(ob, SLOPE, KY, ztop(KY) - SINK)


def plan(inset, z, y0=-D / 2, y1=D / 2, r0=5.0, r1=13.0):
    """Outline of the case: widest at the rear corners, 3.5 mm narrower a side at the front."""
    pts = geo.rrect(W - 2 * inset, y1 - y0 - 2 * inset, (max(r0 - inset, 0.4), max(r1 - inset, 0.4), max(r1 - inset, 0.4), max(r0 - inset, 0.4)), 5, 0, (y0 + y1) / 2)
    return geo.xy([(x - math.copysign(3.5 * (D / 2 - y) / D, x), y) for x, y in pts], z)


def keyboard(m, arts):
    k = m["black"]

    def up(d):
        return lambda _x, y: ztop(y) - d

    low = geo.loft("kbase", [plan(3.0, 1.8), plan(1.0, 2.6), plan(0.6, up(6.6)), plan(1.4, up(6.0))], k)
    top = geo.loft("ktop", [plan(1.4, up(6.4)), plan(0.3, up(5.7)), plan(0, up(3.4)), plan(0.5, up(1.3)), plan(1.8, up(0.3)), plan(3.6, up(0))], k)
    band = geo.loft("kband", [plan(1.9, up(1.0), BAND - 1.9), plan(1.9, up(-0.25), BAND - 1.9), plan(2.4, up(-0.5), BAND - 1.9)], m["silver"])
    caps, slabs, wells = keys()
    kb.assign(caps, arts["keys"])
    white = arts["keys"]["white"]
    for s in slabs:
        s.rect = white
    for w in wells:
        geo.cut(top, [seat(kb.well(w, -2.0, 40, 0.8, 1.8))], m["well"])
        if w[0].y == 0:
            geo.cut(band, [seat(kb.well(w, -2.0, 40, 0.8, 1.8))], m["silver"])
    mats = {"k": m["key"]}
    sculpt = {0: (0.8, 5), 1: (0.6, 4), 2: (0.1, 1.5), 3: (-0.2, -1), 4: (0.1, -3)}
    from machines.dc5800.art import TOP

    out = [low, top, band]
    out.append(seat(kb.caps("caps_low", slabs, mats, white, (3.4, 3.4), 7.4, 0.3, sculpt, 1.2, False, 2, False)))
    out.append(seat(kb.caps("caps", caps, mats, white, TOP, 13.0, 0.9, sculpt, 1.1, True, 1, False, True)))
    for x, name in ((166.2, "num"), (185.4, "caps"), (204.6, "scroll")):
        c = geo.cylinder("kled", 1.7, -0.4, 0.75, "z", m["kledoff"], (0, 0), 10, 0)
        out += tag("lamp_" + name, geo.move(c, (x, 40.4, ztop(40.4)), (SLOPE, 0, 0)))
    for s in (-1, 1):
        for y in (-66, 62):
            out.append(geo.box("kfoot", (24, 7, 2.2), (s * 180, y, 0), m["rubber"], 0))
    lean = (0, 1, RISE)
    out.append(mark(m, arts, "hpkeys", 9.0, (0, 72.4, ztop(72.4) + 0.56), up=lean))
    out.append(mark(m, arts, "lamps", 4.0, (185.4, 47.6, ztop(47.6) + 0.56), up=lean))
    q = KY - (1.57 + 2.38) * U
    out.append(mark(m, arts, "notice", 13.6, (KX + 17 * U, q, ztop(q) + 0.06), up=lean))
    x, y, z = CORD
    st = [(4.4, -1.5), (4.4, 1.0), (3.2, 1.4), (3.0, 9), (2.4, 9.4)]
    ring = [geo.xz([(x + r * math.cos(math.tau * i / 14), z + r * math.sin(math.tau * i / 14)) for i in range(14)], y + d) for r, d in st]
    out.append(geo.loft("kboot", ring, m["cord"], False, True))
    return out


def plug(m, arts):
    """Black moulded USB plug, mating face at the origin, body to the rear."""
    return usb_plug(m, arts, 2.1, "cord")


def far_keys(k):
    out = [geo.prism("f", [(-D / 2, 2), (-D / 2, ztop(-D / 2) - 0.6), (D / 2, ztop(D / 2) - 0.6), (D / 2, 2)], "x", -W / 2 + 1, W / 2 - 1, k)]
    f = KY - 6.57 * U
    low, row = KY - 1.57 * U, KY - U
    for x0, x1, y0, y1 in ((0, 15, f, low), (15.5, 18.5, low - 2 * U, low), (15.5, 18.5, f, low - 3 * U), (19.05, 23.05, f, low), (0, 1, row, KY), (2, 6, row, KY), (6.5, 10.5, row, KY), (11, 15, row, KY), (15.5, 18.5, row, KY)):
        prof = [(y0, ztop(y0)), (y0 + 3.5, ztop(y0) + 7.4), (y1 - 2, ztop(y1) + 7.4), (y1, ztop(y1))]
        out.append(geo.prism("f", prof, "x", KX + x0 * U, KX + x1 * U, k))
    return out
