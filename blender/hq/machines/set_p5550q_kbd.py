"""Black IBM USB keyboard of the p5 550Q set, 104 keys with a fixed palm rest, in its own frame: z 0 the desk, the user at -Y, x 0 the
middle. Only IBM's small press picture of a sister set shows it: palm rest, IBM mark at its left, blue-grey Enter keys SCALED by eye from
that, all sizes ESTIMATE. The key plan and the legends are those of dc5800_kbd, which are any US keyboard's.
"""

import math

import geo
import keyboard as kb
from parts import mark

from machines import dc5800_kbd as hp
from machines.dim8100_live import tag

W, REAR, FOLD, NOSE = 460.0, 82.0, -74.0, -133.0  # width; rear edge, crease before the palm rest, front edge
KX, KY = hp.KX, hp.KY
CORD = (-60.0, REAR + 8.0, 14.0)
BLUE = ("ENTER", "Enter")


def ztop(y):
    if y >= FOLD:
        return hp.ztop(y) + 1.4
    t = (FOLD - y) / (FOLD - NOSE)
    return hp.ztop(FOLD) + 1.4 - 1.2 * t - 4.6 * t**2.6


def keys():
    """(dark keys, blue keys, low step of Caps Lock, wells)."""
    from machines.dc5800_art import legend

    caps, slabs, wells = hp.keys()
    names = {str(legend(n)) for n in BLUE}
    blue = [k for k in caps if str(k.items) in names]
    return [k for k in caps if k not in blue], blue, slabs, wells


def seat(ob):
    geo.move(ob, (KX, 0, 0))
    return kb.tilt_onto(ob, hp.SLOPE, KY, ztop(KY) - hp.SINK)


def section(x, inset=0.0):
    """Cut through the case at x: up the front edge, over the top, down the rear."""
    q = abs(x) / (W / 2)
    nose = NOSE + 7.0 * q * q + inset
    back = REAR - (9.0 * max(0.0, (q - 0.955) / 0.045) ** 2) - inset
    y = [
        nose,
        nose + 1.2,
        nose + 4.0,
        nose + 12,
        nose + 25,
        nose + 40,
        FOLD - 5,
        FOLD,
        -40,
        20,
        back - 12,
        back - 3.5,
        back - 0.8,
        back,
    ]
    z = [0.0, *(ztop(v) for v in y[1:-1])]
    z[1] -= 2.4
    z[-1] -= 1.4
    top = [(a, b - inset) for a, b in zip(y[1:-1], z[1:], strict=True)]
    pts = [(nose + 2, 1.8), (nose, 3.6), *top, (back, ztop(back) - 5.0), (back, 4.0), (back - 3, 1.8)]
    return geo.yz(pts, x)


def keyboard(m, arts):
    k = m["black"]
    xs = [-W / 2 + 0.0, -W / 2 + 0.7, -W / 2 + 2.4, -W / 2 + 6, -W / 2 + 14, -170, -110, -50, 0]
    xs = [*xs, *(-x for x in reversed(xs[:-1]))]
    case = geo.loft(
        "kcase",
        [section(x, i) for x, i in zip(xs, [2.2, 0.8, 0.1] + [0] * (len(xs) - 6) + [0.1, 0.8, 2.2], strict=True)],
        k,
    )
    geo.shade(case, math.radians(32))
    dark, blue, slabs, wells = keys()
    rects = arts["setkeys"]
    for ks, name in ((dark, "dark"), (blue, "blue")):
        kb.assign(ks, rects[name])
    for s in slabs:
        s.rect = rects["dark"]["white"]
    for w in wells:
        geo.cut(case, [seat(kb.well(w, -2.0, 40, 0.8, 1.8))], m["well"])
    from machines.dc5800_art import TOP

    mats = {"k": m["key"]}
    sculpt = {0: (0.8, 5), 1: (0.6, 4), 2: (0.1, 1.5), 3: (-0.2, -1), 4: (0.1, -3)}
    out = [
        case,
        seat(
            kb.caps("caps_low", slabs, mats, rects["dark"]["white"], (3.4, 3.4), 7.4, 0.3, sculpt, 1.2, False, 2, False)
        ),
    ]
    for ks, name in ((dark, "dark"), (blue, "blue")):
        out.append(
            seat(kb.caps("caps", ks, mats, rects[name]["white"], TOP, 13.0, 0.9, sculpt, 1.1, True, 1, False, True))
        )
    lean = (0, 1, hp.RISE)
    for x, name, letter in ((166.2, "num", "l_num"), (185.4, "caps", "l_caps"), (204.6, "scroll", "l_scroll")):
        lens = geo.cylinder("kled", 1.6, -0.4, 0.5, "z", m["greenoff"], (0, 0), 10, 0)
        out += tag("lamp_" + name, geo.move(lens, (x, 41.0, ztop(41.0)), (hp.SLOPE, 0, 0)))
        out.append(mark(m, arts, letter, 3.4, (x, 47.6, ztop(47.6) + 0.06), up=lean))
    y = FOLD - 13.0
    rise = (ztop(y + 5) - ztop(y - 5)) / 10
    out.append(mark(m, arts, "setibm", 9.4, (-196.0, y, ztop(y) + 0.14), up=(0, 1, rise)))
    for s in (-1, 1):
        for q in (-112, 62):
            out.append(geo.box("kfoot", (24, 7, 2.0), (s * 180, q, 0), m["rubber"], 0))
    x, y, z = CORD
    st = [(4.4, -9.5), (4.4, -7.0), (3.4, -6.6), (3.0, 1), (2.3, 1.6)]
    out.append(
        geo.loft(
            "kboot",
            [
                geo.xz(
                    [(x + r * math.cos(math.tau * i / 14), z + r * math.sin(math.tau * i / 14)) for i in range(14)],
                    y + d,
                )
                for r, d in st
            ],
            m["cord"],
            False,
            True,
        )
    )
    return out


def far(k):
    prof = [(NOSE + 3, 2), (NOSE + 1, ztop(NOSE + 1)), (FOLD, ztop(FOLD)), (REAR, ztop(REAR)), (REAR, 2)]
    out = [geo.prism("f", prof, "x", -W / 2 + 0.5, W / 2 - 0.5, k)]
    u, low, row = hp.U, KY - 1.57 * hp.U, KY - hp.U
    f = KY - 6.57 * u
    for x0, x1, y0, y1 in (
        (0, 15, f, low),
        (15.5, 18.5, low - 2 * u, low),
        (15.5, 18.5, f, low - 3 * u),
        (19.05, 23.05, f, low),
        (0, 1, row, KY),
        (2, 6, row, KY),
        (6.5, 10.5, row, KY),
        (11, 15, row, KY),
        (15.5, 18.5, row, KY),
    ):
        p = [(y0, ztop(y0) - 1), (y0 + 3.5, ztop(y0) + 7.4), (y1 - 2, ztop(y1) + 7.4), (y1, ztop(y1) - 1)]
        out.append(geo.prism("f", p, "x", KX + x0 * u, KX + x1 * u, k))
    return out
