"""ICL PC keyboard of about 1990-94: the 102-key layout, pale case, blue-violet panel round the function keys.

One photo of its top, straightened on the 19.05 mm pitch, gives the plan; heights, underside and the British legends are ESTIMATE
(icl_set.sources.md). Frame: middle of the case at 0, 0; front -y; z 0 the table.
"""

import math

import geo
import keyboard as kb
import ports

from machines import icl_set_art as print_art
from machines.dim8100_live import tag

U = kb.U
CW, CD = 457.0, 199.0
X0, KY = -217.5, 23.0  # left edge of the main block; top of the number row
FY = -40.5  # function row, in key coordinates (down is positive)
NAV, PAD = 294.3, 357.4  # from the left edge of the main block
FROW = ((40.0, 0), (126.3, 4), (211.0, 8))
SLOPE, NOSE = 5.4, 17.0
SINK = 4.4
TOP = (6.4, 5.2)
CORD = (62.0, CD / 2, 15.0)
PANEL_LOW = KY - 1.0  # lower edge of the blue panel


def ztop(y):
    return NOSE + (y + CD / 2 - 14) * math.tan(math.radians(SLOPE))


def keys():
    """(caps with legends, low slabs beside stepped caps, wells as closed outlines in key coordinates)."""
    caps, slabs = [], []

    def add(x, r, s, w=1.0, tone="light", h=1, y=None):
        y = r * U if y is None else y
        caps.append(kb.Key(X0 + x, y, w * U, h * U, print_art.legend(s) if s else (), tone, r, 0.75 if w < 6 else 0.0))
        return x + w * U

    def run(x, r, names, tone="light", y=None):
        for s in names:
            x = add(x, r, s, 1.0, tone, y=y)
        return x

    add(0, -1, "Esc", tone="dark", y=FY)
    for x, i in FROW:
        run(x, -1, [f"F{i + n}" for n in (1, 2, 3, 4)], "dark", FY)
    run(NAV, -1, ("Print", "Scroll/Lock", "Pause"), "dark", FY)
    x = run(0, 0, ("¬|`", "!|1", '"|2', "£|3", "$|4", "%|5", "^|6", "&|7", "*|8", "(|9", ")|0", "_|-", "+|="))
    add(x, 0, "BKSP", 2, "dark")
    x = run(add(0, 1, "TAB", 1.5, "dark"), 1, (*"QWERTYUIOP", "{|[", "}|]"))
    slabs.append(kb.Key(X0 + x, U, 0.4 * U, U, (), "dark", 2, 0))
    add(x + 0.25 * U, 1, "ENTER", 1.25, "dark", 2)
    slabs.append(kb.Key(X0 + 1.1 * U, 2 * U, 0.65 * U, U, (), "dark", 2, 0))
    add(0, 2, "Caps/Lock", 1.25, "dark")
    run(1.75 * U, 2, (*"ASDFGHJKL", ":|;", "@|'", "~|#"))
    x = run(add(0, 3, "SHIFT", 1.25, "dark"), 3, ("¦|\\", *"ZXCVBNM", "<|,", ">|.", "?|/"))
    add(x, 3, "SHIFT", 2.75, "dark")
    for x, s, w in ((0, "Ctrl", 1.5), (2.5, "Alt", 1.5), (4, "", 7), (11, "Alt Gr", 1.5), (13.5, "Ctrl", 1.5)):
        add(x * U, 4, s, w, "dark" if s else "light")
    run(NAV, 0, ("Insert", "Home", "Page/Up"), "dark")
    run(NAV, 1, ("Delete", "End", "Page/Down"), "dark")
    add(NAV + U, 3, "u", tone="dark")
    run(NAV, 4, "ldr", "dark")
    run(PAD, 0, ("Num/Lock", "/", "*", "-"), "dark")
    for r, names in enumerate(
        (
            ("num:7|Home", "num:8|u", "num:9|PgUp"),
            ("num:4|l", "num:5|", "num:6|r"),
            ("num:1|End", "num:2|d", "num:3|PgDn"),
        )
    ):
        run(PAD, r + 1, names)
    add(PAD + 3 * U, 1, "+", 1, "dark", 2)
    add(PAD + 3 * U, 3, "Entr", 1, "dark", 2)
    add(PAD, 4, "num:0|Ins", 2)
    add(PAD + 2 * U, 4, "num:.|Del")

    def box(x, y, w, h):
        return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]

    f = [box(0, FY, U, U), *[box(x, FY, 4 * U, U) for x, _ in FROW], box(NAV, FY, 3 * U, U)]
    e = [
        (0, 0),
        (15, 0),
        (15, 5),
        (13.5, 5),
        (13.5, 4),
        (12.5, 4),
        (12.5, 5),
        (2.5, 5),
        (2.5, 4),
        (1.5, 4),
        (1.5, 5),
        (0, 5),
    ]
    low = [[(a * U, b * U) for a, b in e], box(NAV, 0, 3 * U, 2 * U), box(PAD, 0, 4 * U, 5 * U)]
    low.append([(NAV + a * U, b * U) for a, b in ((1, 3), (2, 3), (2, 4), (3, 4), (3, 5), (0, 5), (0, 4), (1, 4))])
    return caps, slabs, f, low


def layout():
    return keys()[0]


def seat(ob, dz=0.0):
    """From the flat key plane onto the sloping case top."""
    return kb.tilt_onto(ob, SLOPE, KY, ztop(KY) - SINK + dz)


def on(x, y, dz=0.0):
    return geo.Vector((x, y, ztop(y) + dz))


def outline(pts, g):
    """`pts`, clockwise in key coordinates, moved out by g; as points of the case."""
    out = []
    for i, p in enumerate(pts):
        a, b = pts[i - 1], pts[(i + 1) % len(pts)]
        d = [(p[0] - a[0], p[1] - a[1]), (b[0] - p[0], b[1] - p[1])]
        n = [(v / math.hypot(u, v), -u / math.hypot(u, v)) for u, v in d]
        out.append((X0 + p[0] + g * (n[0][0] + n[1][0]), -(p[1] + g * (n[0][1] + n[1][1]))))
    return out


def wells(pts, m, g=0.9):
    return seat(geo.prism("well", ports.rounded(outline(pts, g), 0.8, 2), "z", -5.0, 30, None))


def case(m, upper, low):
    """Case with a rounded front lip and a groove above it, the wells cut in; the blue panel is a sheet of its own on top."""
    front = -CD / 2
    prof = [(front + 5, 0.0), (front + 1.2, 1.6), (front, 5.0), (front + 0.4, 9.0), (front + 3.2, 12.6), (front + 9.5, 15.0), (front + 11.0, 14.6), (front + 12.2, 15.4), (front + 16, ztop(front + 16)),
            (front + 40, ztop(front + 40)), (CD / 2 - 3, ztop(CD / 2 - 3)), (CD / 2 - 0.8, ztop(CD / 2) - 1.2), (CD / 2, ztop(CD / 2) - 4), (CD / 2, 8), (CD / 2 - 2.5, 0)]  # fmt: skip
    ends = [(-CW / 2, 3.0), (-CW / 2 + 0.9, 0.9), (-CW / 2 + 3, 0)]

    def sect(x, i):
        cy, cz = 0.0, 9.0
        return [
            geo.Vector(
                (x, y - math.copysign(min(i, abs(y - cy)), y - cy), z - math.copysign(min(i, abs(z - cz)), z - cz))
            )
            for y, z in prof
        ]

    loops = [sect(x, i) for x, i in ends] + [sect(-x, i) for x, i in reversed(ends)]
    ob = geo.loft("kcase", loops, m["kcase"], True, True)
    geo.cut(ob, [wells(w, m) for w in [*upper, *low]], m["dark"])
    geo.shade(ob, math.radians(24))
    y1 = CD / 2 - 2.6
    pts = [(-CW / 2 + 1.6, PANEL_LOW), (CW / 2 - 1.6, PANEL_LOW), (CW / 2 - 3.2, y1), (-CW / 2 + 3.2, y1)]
    pts = ports.rounded(pts, 5.0, 4)
    skin = geo.loft("kpanel", [[on(x, y, d) for x, y in pts] for d in (-0.6, 0.35)], m["blue"], False, True)
    geo.cut(skin, [wells(w, m) for w in upper], m["dark"])
    return [ob, skin]


def keyboard(m, arts):
    caps, slabs, upper, low = keys()
    kb.assign(caps, arts["keys"])
    white = arts["keys"]["white"]
    for k in slabs:
        k.rect = white
    mats = {"light": m["key"], "dark": m["keydark"]}
    sculpt = {-1: (0.9, 7), 0: (0.9, 7), 1: (0.2, 4), 2: (0, 0), 3: (0.2, -4), 4: (0.4, -6)}
    top = kb.caps("caps", caps, mats, white, TOP, 11.4, 0.9, sculpt, 1.7, True, 2, plain=True)
    step = kb.caps("caps_low", slabs, mats, white, (1.6, 3.0), 5.6, 0.3, {2: (0, 0)}, 1.2, False, 1, False)
    out = [*case(m, upper, low), seat(top), seat(step)]
    up = geo.Vector((0, 1, math.tan(math.radians(SLOPE)))).normalized()
    rect, _ = arts["iclplate"]
    out.append(geo.decal("kplate", 58, 18, on(X0 + 26.4, KY + 61.4, 0.5), (1, 0, 0), up, m["print"], rect))
    for n, x in (("Num", 381.0), ("Caps", 399.4), ("Scroll", 417.6)):
        rect, asp = arts[f"lock_{n}"]
        out.append(
            geo.decal("ktext", 8.0 * asp, 8.0, on(X0 + x + 4.0 * asp, KY + 50.0, 0.45), (1, 0, 0), up, m["decal"], rect)
        )
        lamp = geo.box("klamp", (1.5, 4.0, 0.6), (0, 0, -0.2), m["ledoff"], 0.15, 1)
        geo.move(lamp, (0, 0, 0), (SLOPE, 0, 0))
        out += tag(f"lamp_{n.lower()}", geo.move(lamp, on(X0 + x + 12.6, KY + 51.0, 0.4)))
    out += [geo.box("kpad", (34, 9, 1.4), (s * 175, y, -0.6), m["rubber"], 0.3, 1) for s in (-1, 1) for y in (-80, 84)]
    out.append(geo.cylinder("grommet", 4.0, CD / 2 - 1, CD / 2 + 7, "y", m["cable"], (CORD[0], CORD[2]), 14, 0.8))
    return out


def far(mat):
    front = -CD / 2
    pts = [
        (front + 3, 0),
        (front, 6),
        (front + 9, 15),
        (front + 16, ztop(front + 16)),
        (CD / 2 - 1, ztop(CD / 2)),
        (CD / 2, 0),
    ]
    out = [geo.prism("f", pts, "x", -CW / 2, CW / 2, mat)]
    a, b, f = KY - 5 * U, KY, KY - FY

    def block(x0, x1, y0, y1):
        p = [(y0, ztop(y0) - 1), (y0 + 2, ztop(y0) + 6.4), (y1 - 2, ztop(y1) + 7), (y1, ztop(y1) - 1)]
        out.append(geo.prism("f", p, "x", X0 + x0, X0 + x1, mat))

    block(0, 15 * U, a, b)
    block(PAD, PAD + 4 * U, a, b)
    block(NAV, NAV + 3 * U, b - 2 * U, b)
    block(NAV, NAV + 3 * U, a, a + U)
    for x, w in ((0, U), *[(x, 4 * U) for x, _ in FROW], (NAV, 3 * U)):
        block(x, x + w, f - U, f)
    return out
