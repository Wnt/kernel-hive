"""IBM Enhanced Keyboard, Model M 1391401: 101 keys, US layout, detachable coiled cord.

Local frame: middle of the case at 0, 0; the front edge -Y; z 0 the desk. The case is modelled lying flat
and then tipped up on its two feet. Material keys: pearl, key, keydark, plate, decal, dark, void. Used by
valuepoint.py; other IBM sets may import it. Sources: valuepoint.sources.md.
"""

import math

import commodore as cbm
import art
import geo
import keyboard as kb
from commodore import plate

U = kb.U
CW, CD = 492.0, 210.0  # width, depth
TOP = (6.4, 5.0)  # how much narrower the printed top is than the pitch
FX = -CW / 2 + 27.0  # left edge of the key field
KY = 13.0  # rear edge of the number row (y); the function row sits FGAP further back
FGAP = 41.5
RISE = 4.1  # degrees, on the feet
NOSE, RIDGE, YR = 17.0, 39.0, 64.0  # height at the front edge and at the rear edge of the key deck
SAG = 5.0  # how far the deck is hollowed in the middle
SINK = 5.2  # skirts of the caps below the deck
CORD = (-CW / 2 + 141.0, CD / 2, 8.6)  # its plug sits in a recess under the rear edge
Y0 = -CD / 2 + 14.0  # front edge of the deck


def line(y):
    """Top of the case beside the deck."""
    return NOSE + (y + CD / 2) * (RIDGE - NOSE) / (YR + CD / 2)


def deck(y):
    t = (y - Y0) / (YR - Y0)
    return line(y) - 0.6 - SAG * 4 * t * (1 - t)


def slope(y):
    return math.degrees(math.atan((deck(y + 1) - deck(y - 1)) / 2))


def txt(s, x=1.2, y=8.6, size=2.8):
    """Legend at x, y (its baseline) with capitals `size` mm high, in the medium weight of the photo."""

    def fn(d, px, py, sz, ink):
        for i, line in enumerate(s.split("\n")):
            d.text((px, py + i * sz * 1.3), line, font=art.font("Nimbus Sans", sz * 1.372), fill=ink, anchor="ls", stroke_width=max(1, round(sz * 0.017)), stroke_fill=ink)

    return ("fn", x, y, size, fn)


def shift_arrow(d, x, y, s, ink):
    q = ((0.5, 0), (1, 0.52), (0.7, 0.52), (0.7, 1), (0.3, 1), (0.3, 0.52), (0, 0.52))
    p = [(x + a * s, y + b * s) for a, b in q]
    d.line([*p, p[0], p[1]], fill=ink, width=round(s * 0.09), joint="curve")


def tab_arrows(d, x, y, s, ink):
    w = round(s * 0.075)
    for yy, f in ((y, -1), (y + s * 1.05, 1)):
        x0, x1 = (x, x + s) if f > 0 else (x + s, x)
        d.line((x0, yy, x1, yy), fill=ink, width=w)
        d.polygon([(x1 - f * w, yy), (x1 - f * s * 0.36, yy - s * 0.19), (x1 - f * s * 0.36, yy + s * 0.19)], fill=ink)
        d.line((x1, yy - s * 0.26, x1, yy + s * 0.26), fill=ink, width=w)


def back_arrow(d, x, y, s, ink):
    d.line((x, y, x + s, y), fill=ink, width=round(s * 0.11))
    d.polygon([(x, y), (x + s * 0.42, y - s * 0.32), (x + s * 0.42, y + s * 0.32)], fill=ink)


def enter_arrow(d, x, y, s, ink):
    back_arrow(d, x, y, s, ink)
    d.line((x + s, y + 1, x + s, y - s * 0.4), fill=ink, width=round(s * 0.11))


def small_arrow(way):
    """Short arrow with a broad head, as on the keypad and the cursor keys."""

    def fn(d, x, y, s, ink):
        dx, dy = {"l": (-1, 0), "r": (1, 0), "u": (0, -1), "d": (0, 1)}[way]
        cx, cy, r = x + s / 2, y + s / 2, s / 2
        d.line((cx - dx * r, cy - dy * r, cx + dx * r * 0.4, cy + dy * r * 0.4), fill=ink, width=round(s * 0.16))
        tip, neck = (cx + dx * r, cy + dy * r), (cx - dx * r * 0.05, cy - dy * r * 0.05)
        d.polygon([tip, (neck[0] - dy * r * 0.72, neck[1] + dx * r * 0.72), (neck[0] + dy * r * 0.72, neck[1] - dx * r * 0.72)], fill=ink)

    return fn


def legend(s):
    """Items for one keycap, from a short code."""
    if s == "Tab":
        return [txt("Tab", 1.2, 9.4), ("fn", 8.6, 4.6, 5.0, tab_arrows)]
    if s == "Shift":
        return [("fn", 1.2, 5.6, 4.0, shift_arrow), txt("Shift", 6.0, 9.0)]
    if s == "Backspace":
        return [("fn", 1.8, 7.9, 3.4, back_arrow), txt("Backspace", 6.0, 8.9)]
    if s == "Enter|":
        return [("fn", 1.8, 7.9, 4.6, enter_arrow), txt("Enter", 9.8, 8.9)]
    if s in ("^u", "^d", "^l", "^r"):
        return [("fn", 1.9, 5.6, 3.6, small_arrow(s[1]))]
    if s.startswith("n:"):  # keypad: figure above, its second function below
        a, b = s[2:].split("|")
        it = [txt(a, 1.3, 5.2, 3.9)]
        if b in ("l", "r", "u", "d"):
            it.append(("fn", 1.9, 8.2, 2.5, small_arrow(b)))
        elif b:
            it.append(txt(b, 1.5, 10.8, 2.4))
        return it
    if s.startswith("op:"):
        return [txt(s[3:], 1.8, 8.8, 2.8)]
    if "\n" in s:
        a, b = s.split("\n")
        if len(a) == 1:
            return [txt(a, 1.2, 4.6, 3.2), txt(b, 1.2, 12.2, 3.3)]
        return [txt(a, 0.8, 6.2, 2.5), txt(b, 0.8, 9.8, 2.5)]
    if len(s) == 1:
        return [txt(s, 1.1, 5.2, 3.9)]
    return [txt(s, 0.8, 9.0, 2.5 if len(s) > 4 else 2.8)]


def keys():
    """Six rows, rear to front, as (caps, low steps) with y measured from the row's own rear edge."""
    rows = [([], []) for _ in range(6)]

    def add(r, x, s, w=1.0, tone="light", h=1.0, low=0.0):
        k = kb.Key(FX + x * U, 0, (w - low) * U, h * U, legend(s) if s else (), tone, 2, 0.75 if w < 6 else 0)
        rows[r][0].append(k)
        if low:  # Caps Lock: a step at its right end
            rows[r][1].append(kb.Key(FX + (x + w - low) * U - 2, 0, low * U + 2, U, (), tone, 2, 0))
        return x + w

    x = add(0, 0, "Esc", tone="dark") + 1
    for i in range(12):
        add(0, x + i + 0.5 * (i // 4), f"F{i + 1}", tone="dark" if 4 <= i < 8 else "light")
    for i, s in enumerate(("Print\nScreen", "Scroll\nLock", "Pause")):
        add(0, 15.5 + i, s, tone="dark")
    x = 0
    for s in ("~\n`", "!\n1", "@\n2", "#\n3", "$\n4", "%\n5", "^\n6", "&\n7", "*\n8", "(\n9", ")\n0", "—\n-", "+\n="):
        x = add(1, x, s)
    add(1, x, "Backspace", 2, "dark")
    x = add(2, 0, "Tab", 1.5, "dark")
    for s in (*"QWERTYUIOP", "{\n[", "}\n]"):
        x = add(2, x, s)
    add(2, x, "|\n\\", 1.5)
    x = add(3, 0, "Caps Lock", 1.75, "dark", low=0.45)
    for s in (*"ASDFGHJKL", ":\n;", "\"\n'"):
        x = add(3, x, s)
    add(3, x, "Enter|", 2.25, "dark")
    x = add(4, 0, "Shift", 2.25, "dark")
    for s in (*"ZXCVBNM", "<\n,", ">\n.", "?\n/"):
        x = add(4, x, s)
    add(4, x, "Shift", 2.75, "dark")
    for x, s, w, t in ((0, "Ctrl", 1.5, "dark"), (2.5, "Alt", 1.5, "dark"), (4, "", 7, "light"), (11, "Alt", 1.5, "dark"), (13.5, "Ctrl", 1.5, "dark")):
        add(5, x, s, w, t)
    for r, names in ((1, ("Insert", "Home", "Page\nUp")), (2, ("Delete", "End", "Page\nDown")), (4, (None, "^u")), (5, ("^l", "^d", "^r"))):
        for i, s in enumerate(names):
            if s:
                add(r, 15.5 + i, s, tone="dark")
    for r, names in ((1, ("Num\nLock", "op:/", "op:*", "op:-")), (2, ("n:7|Home", "n:8|u", "n:9|PgUp")), (3, ("n:4|l", "n:5|", "n:6|r")),
                     (4, ("n:1|End", "n:2|d", "n:3|PgDn"))):  # fmt: skip
        for i, s in enumerate(names):
            add(r, 19 + i, s, tone="dark" if r == 1 else "light")
    add(2, 22, "op:+", 1, "dark", 2)
    add(4, 22, "Enter", 1, "dark", 2)
    add(5, 19, "n:0|Ins", 2)
    add(5, 21, "n:.|Del", 1)
    return rows


def layout():
    return [k for caps, _low in keys() for k in caps]


def row_y(r):
    """Rear edge of row r."""
    return KY + FGAP if r == 0 else KY - (r - 1) * U


def seat(ob, r, tall=1.0):
    """From the flat key plane onto the hollow deck; `tall` keys take the slope of their own middle."""
    y = row_y(r) - tall * U / 2
    ob.data.transform(geo.Matrix.Translation(geo.Vector((0, tall * U / 2, 0))))
    return kb.tilt_onto(ob, slope(y), y, deck(y) - SINK)


def case(m):
    rear = CD / 2
    pts = [(-rear + 3.4, 0.6), (-rear + 0.6, 3.6), (-rear, 7), (-rear, NOSE - 6), (-rear + 1.2, NOSE - 2.2), (-rear + 4, NOSE + 0.2), (-rear + 8, line(-rear + 8)),
           (YR, line(YR)), (YR + 10, RIDGE + 1.0), (rear - 8, RIDGE + 1.0), (rear - 3.0, RIDGE - 4), (rear - 0.6, RIDGE - 14), (rear, 18), (rear, 4), (rear - 3, 0.6)]  # fmt: skip
    ob = geo.prism("kcase", pts, "x", -CW / 2, CW / 2, m["pearl"], 2.6, 2)
    x = CORD[0]
    recess = [[(x + s * w, y, z) for s, z in ((-1, -5), (1, -5), (1, 17.5), (-1, 17.5))] for w, y in ((25, rear - 27), (30, rear + 5))]
    geo.cut(ob, [geo.hull("s", *recess, None)], m["pearl"])
    geo.shade(ob, math.radians(34))
    # the key deck: a shallow hollow between the two straight ends of the case
    n = 14
    ys = [Y0 + (YR - Y0) * i / n for i in range(n + 1)]
    prof = [*[(y, deck(y)) for y in ys], (YR, 80), (Y0, 80)]
    half = CW / 2 - 18.5
    geo.cut(ob, [geo.prism("s", prof, "x", -half, half, None)], m["pearl"])
    geo.shade(ob, math.radians(24))
    wells = [(0, 1), (2, 6), (6.5, 10.5), (11, 15), (15.5, 18.5)]
    cuts = [box_well(a, b, KY + FGAP, KY + FGAP - U) for a, b in wells]
    cuts += [box_well(15.5, 18.5, KY, KY - 2 * U), box_well(19, 23, KY, KY - 5 * U)]
    a = [(0, 0), (15, 0), (15, 5), (13.5, 5), (13.5, 4), (12.5, 4), (12.5, 5), (2.5, 5), (2.5, 4), (1.5, 4), (1.5, 5), (0, 5)]
    b = [(16.5, 3), (17.5, 3), (17.5, 4), (18.5, 4), (18.5, 5), (15.5, 5), (15.5, 4), (16.5, 4)]
    cuts += [shaped_well(a), shaped_well(b)]
    geo.cut(ob, cuts, m["dark"])
    return ob


def box_well(x0, x1, y1, y0, g=2.0):
    a, b = FX + x0 * U - g, FX + x1 * U + g
    return geo.prism("s", geo.rrect(b - a, y1 - y0 + 2 * g, 3, 2, (a + b) / 2, (y0 + y1) / 2), "z", 7, 90, None)


def shaped_well(p, g=1.9):
    """Well round keys whose outline (in key units, clockwise from above) has corners."""
    out, n = [], len(p)
    for i in range(n):
        a, b, c = p[i - 1], p[i], p[(i + 1) % n]
        d0, d1 = (b[0] - a[0], b[1] - a[1]), (c[0] - b[0], c[1] - b[1])
        off = [(math.copysign(1, d[1]) if d[1] else 0, -math.copysign(1, d[0]) if d[0] else 0) for d in (d0, d1)]
        ox, oy = off[0][0] + off[1][0], off[0][1] + off[1][1]
        out.append((FX + b[0] * U + g * ox, KY - (b[1] * U + g * oy)))
    import ports

    return geo.prism("s", ports.rounded(out, 2.6, 2), "z", 7, 90, None)


def rise(ob):
    return geo.move(ob, (0, 0, 0), (RISE, 0, 0), (0, -CD / 2 + 3.4, 0.6))


def keyboard(m, arts):
    """All parts, standing on the feet; the cord starts at cord_end()."""
    rows = keys()
    kb.assign([k for caps, _low in rows for k in caps], arts["vp_keys"])
    white = arts["vp_keys"]["white"]
    mats = {"light": m["key"], "dark": m["keydark"]}
    out = [case(m)]
    lift = {0: 1.4, 1: 1.0, 2: 0.4, 3: 0.0, 4: 0.0, 5: 0.6}
    for r, (caps, low) in enumerate(rows):
        for tall in (1.0, 2.0):
            some = [k for k in caps if abs(k.h - tall * U) < 1]
            if some:
                ob = kb.caps("caps", some, mats, white, TOP, 14.2 + lift[r], 0.9, {2: (0, 0)}, 1.7, True, 2, False, True)
                out.append(seat(ob, r, tall))
        for k in low:
            k.rect = white
        if low:
            out.append(seat(kb.caps("caps_low", low, mats, white, (3.0, 5.0), 10.4, 0.9, {2: (0, 0)}, 1.2, False, 2), r))
    for x in (4.75, 7.75):  # raised marks of F and J
        dot = geo.box("caps_mark", (5.0, 1.2, 0.7), (FX + (x + 0.5) * U, -4.1, 13.55), m["key"], 0.3, 1)
        uv(dot, white)
        y = row_y(3) - U / 2
        out.append(kb.tilt_onto(dot, slope(y), y, deck(y) - SINK))
    out += panel(m, arts) + marks(m, arts) + under(m, arts)
    return [rise(ob) for ob in out]


def uv(ob, white):
    import pipeline as pl

    for d in pl.layer(ob.data, "art").data:
        d.uv = white[:2]


def on_deck(y, d=0.0, top=deck):
    """Point height, the direction up the slope there."""
    a = math.atan((top(y + 1) - top(y - 1)) / 2)
    return top(y) + d, (0, math.cos(a), math.sin(a)), math.degrees(a)


def panel(m, arts):
    """Lamp panel over the keypad: dark frame, printed insert with three windows."""
    x, y = FX + 21 * U, row_y(0) - U / 2
    z, up, a = on_deck(y)
    fr = geo.box("kframe", (81, 25.6, 3), (0, 0, -2.1), m["dark"], 1.6, 2)
    geo.move(fr, (x, y, z), (a, 0, 0))
    return [fr, plate(m, arts, "vp_locks", 76, 21.5, (x, y - math.sin(math.radians(a)) * 1.0, z + 1.0), (1, 0, 0), up)]


def marks(m, arts):
    x, y = -CW / 2 + 55.5, CD / 2 - 19.6
    z, up = RIDGE + 1.0, (0, 1, 0)  # on the level strip behind the keys
    ring = geo.prism("kseat", geo.rrect(27.7, 19.7, 9.75, 5, x, y), "z", z - 1.4, z + 0.04, m["mseat"])
    return [ring, cbm.rounded(m, arts, "vp_kbadge", 27, 19, 9.4, (x, y, z + 0.12), (1, 0, 0), up)]


def under(m, arts):
    """Feet (standing out), label, loudspeaker slits and the recess with the cord's plug."""
    out = []
    for s in (-1, 1):
        x = s * (CW / 2 - 26)
        out.append(geo.hull("kfoot", [(x - 14, 80, 1), (x + 14, 80, 1), (x + 14, 88, 1), (x - 14, 88, 1)], [(x - 13, 82, -13.4), (x + 13, 82, -13.4), (x + 13, 86.4, -13.4), (x - 13, 86.4, -13.4)], m["pearl"], 0.8, 1))
        out.append(geo.cylinder("kpad", 5.2, 0.2, 1.4, "z", m["blank"], (s * (CW / 2 - 28), -CD / 2 + 22), 16))
    out.append(plate(m, arts, "vp_klabel", 105, 50, (-18, 6, 0.5), (-1, 0, 0), (0, 1, 0)))
    for i in range(11):
        w = 2 * math.sqrt(max(0, 16.5**2 - (3 * (i - 5)) ** 2))
        out.append(geo.box("kslit", (1.3, w, 0.3), (CW / 2 - 90 + 3 * (i - 5), 45, 0.42), m["void"], 0))
    x, y, z = CORD
    clip = [geo.xz(geo.rrect(w, h, 1, 1, x, z), y + d) for w, h, d in ((23, 9, -28), (23, 9, -17), (11, 7.5, -11), (8, 7, -2))]
    out.append(geo.loft("kclip", clip, m["steel"]))
    return out


def cord_end():
    """Where the cord leaves the plug once the keyboard stands on its feet."""
    a, py, pz = math.radians(RISE), -CD / 2 + 3.4, 0.6
    y, z = CORD[1] - 2 - py, CORD[2] - pz
    return (CORD[0], py + y * math.cos(a) - z * math.sin(a), pz + y * math.sin(a) + z * math.cos(a))


def far(mat):
    rear = CD / 2
    pts = [(-rear + 3, 0.6), (-rear, 8), (-rear + 3, NOSE), (Y0 + 6, line(Y0 + 6)), (-20, deck(-20)), (YR, RIDGE), (rear - 14, RIDGE), (rear, 22), (rear - 3, 0.6)]
    ob = geo.prism("f", pts, "x", -CW / 2, CW / 2, mat)
    out = [ob]
    for x0, x1, y1, y0 in ((0, 1, 0, 0), (2, 6, 0, 0), (6.5, 10.5, 0, 0), (11, 15, 0, 0), (15.5, 18.5, 0, 0), (0, 15, 1, 5), (15.5, 18.5, 1, 2), (19, 23, 1, 5), (15.5, 18.5, 5, 5), (16.5, 17.5, 4, 4)):
        a, b = row_y(y1) - 1, row_y(y0) - U + 1
        mid = (a + b) / 2
        prof = [(b, deck(b) - 3), (b + 2, deck(b) + 8.2), (mid, deck(mid) + 8.6), (a - 2, deck(a) + 8.4), (a, deck(a) - 3)]
        out.append(geo.prism("f", prof, "x", FX + x0 * U + 1, FX + x1 * U - 1, mat))
    return [rise(o) for o in out]
