"""Black IBM 101-key keyboard with palm rest, and black three-button mouse, as in IBM's photos of the RS/6000 workstations of 1998 to 2000
(RS/6000 Systems Handbook 2000, figures 11, 13 and 14). Each in its own frame: z 0 the desk, the user at -Y.

Keyboard: the photos show the case and the key plan of the KB-7953 (pc300pl/input.py, measured there from a straight photo) with the three
Windows keys left out and a palm rest hooked on in front. The palm rest is SCALED from figures 11 and 13, its section ESTIMATE.
Mouse: the shape of set_p5550q/mouse.py, which figure 11 shows too; the third button instead of the wheel after IBM's text, ESTIMATE.
"""

import math

import geo
import keyboard as kb
from parts import mark, wide

from machines.pc300pl import input as base
from machines.pc300pl import legends as prints
from machines.set_p5550q import mouse as mice
from machines.shared.ibm_live import tag

U = kb.U
MAIN, BACK, KX, KY = base.MAIN, base.BACK, base.KX, base.KY
CORD = base.CORD
SPLIT = 149.0  # the palm rest steps back here, right of the main plate
FOLD, REST = -81.4, 60.0  # crease in front of the case; depth of the palm rest
NOWIN = ((1.5, 1.25), (11.0, 2.5))  # places of the Windows and menu keys in the last row: start and width in keys


def homing(d, x, y, s, ink):
    """The raised bar of F, J and 5, black on black: a dull light along its top."""
    h = s * 0.16
    d.rounded_rectangle((x, y, x + s, y + 2 * h), radius=h, fill=(14, 15, 16))
    d.rounded_rectangle((x, y, x + s, y + h), radius=h * 0.5, fill=(74, 77, 82))


def keys():
    caps, slabs, wells = base.keys()
    signs = {prints.win_key, prints.menu_key}

    def windows(k):
        return any(i[0] == "fn" and i[4] in signs for i in k.items)

    for k in caps:
        k.items = [(*i[:4], homing) if i[0] == "fn" and i[4] is prints.homing else i for i in k.items]
    return [k for k in caps if not windows(k)], slabs, wells


def rest_front(x):
    """Front edge of the palm rest: bowed under the main part, straight and further back under the number pad."""
    if x > SPLIT:
        return FOLD - REST + 13.0 + 0.045 * (x - SPLIT)
    mid = (MAIN[0] + SPLIT) / 2
    return FOLD - REST + 9.0 * ((x - mid) / ((SPLIT - MAIN[0]) / 2)) ** 2


def rest_section(x, inset=0.0, low=0.0):
    """Cut at x: from the crease over the soft back down to the front edge."""
    top, y1 = base.ztop(FOLD) + base.PROUD - 0.8 - low, rest_front(x) + inset
    d = FOLD - y1
    pts = [(FOLD, 2.0), (FOLD, top - 1.6)]
    for t in (0.02, 0.08, 0.2, 0.36, 0.52, 0.68, 0.81, 0.9, 0.96, 0.99):
        pts.append((FOLD - d * t, top + 0.8 * math.sin(math.pi * min(t / 0.6, 1)) - 8.6 * t**3.4 - inset))
    pts += [(y1, top - 11.4), (y1 + 0.8, 3.4), (y1 + 4, 2.0)]
    return geo.yz(pts, x)


def palm(m):
    out = []
    right = BACK[1] - 1.0
    for name, x0, x1, low in (("palm", MAIN[0], SPLIT, 0.0), ("palmpad", SPLIT + 0.6, right, 2.0)):
        n = 14 if name == "palm" else 5
        ends = [(0.0, 2.2), (0.6, 0.9), (2.2, 0.2)]
        xs = [(x0 + a, i) for a, i in ends] + [(x0 + 6 + (x1 - x0 - 12) * i / n, 0.0) for i in range(n + 1)]
        xs += [(x1 - a, i) for a, i in reversed(ends)]
        ob = geo.loft(name, [rest_section(x, i, low) for x, i in xs], m["black"])
        geo.shade(ob, math.radians(34))
        out.append(ob)
    return out


def keyboard(m, arts):
    k = m["black"]

    def plate(name, p, lift, foot):
        x0, x1, y0, y1 = p
        a, b = base.ztop(y0) + lift, base.ztop(y1) + lift
        prof = [(y0, foot), (y0, a - 2.4), (y0 + 0.7, a - 0.7), (y0 + 2.4, a + 0.2), (y1 - 2.4, b - 0.2), (y1 - 0.7, b - 0.8), (y1, b - 2.4), (y1, foot)]  # fmt: skip
        return geo.prism(name, prof, "x", x0, x1, k, 0.9, 2)

    rear, main = plate("krear", BACK, 0, 2.5), plate("kmain", MAIN, base.PROUD, 5.5)
    out = [rear, main, geo.box("kbase", (388, 146, 6), (5, 0, 1.4), k, 1.0, 1), *palm(m)]
    caps, slabs, wells = keys()
    kb.assign(caps, arts["s80keys"])
    plain = arts["s80keys"]["white"]
    for s in slabs:
        s.rect = plain
    for i, w in enumerate(wells):
        geo.cut(main if i != len(wells) - 1 else rear, [base.seat(kb.well(w, -2.0, 40, 0.9, 1.8))], m["well"])
    hollow = geo.box("s", (MAIN[1] - BACK[0] + 5, 130, 60), ((MAIN[1] + BACK[0]) / 2 - 5.5, -10, 8), None, 0)
    geo.cut(rear, [hollow], m["well"])
    for x, w in NOWIN:  # the case is closed where the Windows keys would be
        fill = geo.box("kfill", (w * U - 0.6, U + 0.6, 8.0), ((x + w / 2) * U, -6.0 * U, -1.6), k, 0.6, 1)
        out.append(base.seat(fill))
    mats = {"k": m["key"]}
    sculpt = {0: (0.8, 5), 1: (0.6, 4), 2: (0.1, 1.5), 3: (-0.2, -1), 4: (0.1, -3)}
    low = kb.caps("caps_low", slabs, mats, plain, (3.4, 3.4), 7.4, 0.3, sculpt, 1.2, False, 2, False)
    high = kb.caps("caps", caps, mats, plain, prints.TOP, 14.4, 0.9, sculpt, 1.6, True, 2, False)
    out += [base.seat(low), base.seat(base.light(high))]
    up = geo.Vector((0, 1, base.RISE)).normalized()
    n = geo.Vector((0, -base.RISE, 1)).normalized()

    def on(x, y):
        return geo.Vector((x, y, base.ztop(y))) + n * 0.12

    out.append(wide(m, arts, "ibm_blue", 24.5, on(-165.4, 71.6) + n * 0.1, (1, 0, 0), up))
    for name, x in (("num", 150.0), ("caps", 168.6), ("scroll", 187.0)):
        c = geo.cylinder("kled", 1.5, -0.3, 0.45, "z", m["greenoff"], (0, 0), 12)
        out += tag(f"lamp_{name}", geo.move(c, (x, 46.4, base.ztop(46.4)), (base.SLOPE, 0, 0)))
        out.append(mark(m, arts, f"l_{name}", 2.6, on(x + 1.0, 40.6), (1, 0, 0), up))
    for i in range(4):  # level grooves along the rear edge
        z = 8.5 + 4.6 * i
        rows = [[(x, BACK[3] + 0.05, q) for x in (BACK[1] - 2, BACK[0] + 2)] for q in (z, z + 1.0)]
        out.append(base.slab("kgroove", rows, None, m["void"]))
    for s in (-1, 1):
        for y in (-66, 60):
            out.append(geo.box("kfoot", (22, 6, 1.6), (s * 178, y, 0), m["rubber"], 0.4, 1))
        out.append(geo.box("kfoot", (22, 6, 2.2), (s * 118, -122, 0), m["rubber"], 0.4, 1))
    x, y, z = CORD
    loops = [
        geo.xz([(x + r * math.cos(math.tau * i / 14), z + r * math.sin(math.tau * i / 14)) for i in range(14)], y + d)
        for r, d in ((5.0, -1), (5.0, 0.6), (3.6, 1.0), (3.4, 6))
    ]
    out.append(geo.loft("kboot", loops, m["cord"], False, True))
    return out


def far(k):
    out = base.far_keys(k)
    top = base.ztop(FOLD) + base.PROUD - 0.8
    prof = [(FOLD, 2), (FOLD, top), (FOLD - 0.7 * REST, top - 2), (FOLD - REST + 4, 5), (FOLD - REST + 4, 2)]
    return [*out, geo.prism("f", prof, "x", MAIN[0], BACK[1] - 1, k)]


def mouse(m, arts):
    """The body, dark sides and joints of the later IBM mouse without its wheel and badge; the strip between the buttons is the third."""
    drop = ("mlip", "mwell", "mwheel", "d_setibm")
    out = []
    for ob in mice.mouse(m, arts):
        if not ob.name.startswith(drop):
            out.append(ob)
    line = [(9.8 * (i / 5 - 1), mice.JOINT + 1.2) for i in range(11)]
    out.append(mice.seam(line, 0.7, m["void"]))
    return out
