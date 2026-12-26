"""Dell Enhanced QuietKey (PS/2) SK-8100 in black: 104 keys and four round hot keys. Local frame: x 0 the middle, y 0 the front edge, z 0 the desk.
`layout` also runs in the art stage. Key pitch 19.05 mm; the case's outer sizes are estimates (dim8100.sources.md)."""

import math

import keyboard as kb

try:
    import geo
    import ports
    from parts import mark

    from machines import dim8100_live as live
except ImportError:
    geo = ports = mark = live = None

U = kb.U
TOP = (6.0, 4.6)
W, FRONT, REAR = 452.0, 15.0, 32.0  # width and the height of the top face at both edges
DEPTH, BACK_BOW, FRONT_BOW = 150.0, 20.0, 5.0
TILT = math.degrees(math.atan((REAR - FRONT) / DEPTH))
KX, KY = -22.5 * U / 2, 140.0  # left end of the keys, rear edge of the function row


def t(s, x=1.8, y=5.2, h=3.3):
    return ("t", x, y, h, s)


def two(a, b):
    return [t(a, 1.8, 4.6, 2.9), t(b, 1.8, 10.6, 2.9)]


def small(s):
    return [t(s, 1.4, 4.0, 2.1 if "\n" in s else 2.3)]


def way(*lines, arrow=None):
    out = [t(lines[0], 1.8, 4.8, 3.2)] if lines and lines[0] else []
    if len(lines) > 1:
        out.append(t(lines[1], 1.7, 10.4, 2.1))
    if arrow:
        out.append(("a", 2.0, 7.4 if lines else 4.0, 3.8, arrow))
    return out


def flag(d, x, y, s, ink):
    """Windows key: four waving panes with the broken tail to the left."""

    def wave(u):
        return -0.07 * s * math.sin(u * 2 * math.pi)

    def cell(a, b, c, e):
        us = [a + (b - a) * i / 6 for i in range(7)]
        d.polygon([(x + s * u, y + s * c + wave(u)) for u in us] + [(x + s * u, y + s * e + wave(u)) for u in reversed(us)], fill=ink)

    for a, b in ((0.34, 0.63), (0.70, 1.0)):
        for c, e in ((0.08, 0.42), (0.50, 0.84)):
            cell(a, b, c, e)
    for a, b in ((0.0, 0.10), (0.15, 0.27)):
        for c in (0.10, 0.27, 0.44, 0.61, 0.78):
            cell(a, b, c, c + 0.08)


def tabs(d, x, y, s, ink):
    """Tab: an arrow to the left and one to the right, each against its bar."""
    q = max(1, round(s * 0.036))
    for row, left in ((0.11, True), (0.3, False)):
        yy, a, b = y + s * row, x, x + s
        d.line((a, yy, b, yy), fill=ink, width=q)
        tip, back, bar = (a + q, a + s * 0.13, a) if left else (b - q, b - s * 0.13, b)
        d.polygon([(tip, yy), (back, yy - s * 0.06), (back, yy + s * 0.06)], fill=ink)
        d.line((bar, yy - s * 0.075, bar, yy + s * 0.075), fill=ink, width=q)


def long(d, x, y, s, ink):
    """Long arrow to the left under a word."""
    d.line((x + s * 0.05, y, x + s, y), fill=ink, width=max(1, round(s * 0.04)))
    d.polygon([(x, y), (x + s * 0.17, y - s * 0.07), (x + s * 0.17, y + s * 0.07)], fill=ink)


def hollow(d, x, y, s, ink):
    """Shift: an outlined arrow."""
    p = [(0.5, 0.0), (1.0, 0.5), (0.74, 0.5), (0.74, 0.9), (0.26, 0.9), (0.26, 0.5), (0.0, 0.5), (0.5, 0.0), (1.0, 0.5)]
    d.line([(x + s * a, y + s * b) for a, b in p], fill=ink, width=max(1, round(s * 0.09)), joint="curve")


def menu(d, x, y, s, ink):
    d.rectangle((x, y, x + s * 0.8, y + s), outline=ink, width=max(1, round(s * 0.08)))
    for i in range(3):
        d.line((x + s * 0.18, y + s * (0.26 + 0.24 * i), x + s * 0.62, y + s * (0.26 + 0.24 * i)), fill=ink, width=max(1, round(s * 0.08)))


def layout():
    keys = []

    def add(x, y, spec, **kw):
        keys.extend(kb.row(x * U, y * U, spec, **kw)[0])

    add(0, 0, [(1, small("Esc")), (0.4, None), *((1, small(f"F{i}")) for i in range(1, 5)), (0.28, None), *((1, small(f"F{i}")) for i in range(5, 9)), (0.28, None), *((1, small(f"F{i}")) for i in range(9, 13))], row=0)
    add(15.25, 0, [(1, small("Print\nScreen\nSysRq")), (1, small("Scroll\nLock")), (1, small("Pause\nBreak"))], row=0)
    num = [two(a, b) for a, b in zip("~!@#$%^&*()_+", "`1234567890-=", strict=True)]
    add(0, 1.5, [*((1, n) for n in num), (2, [t("Backspace", 1.6, 4.0, 2.3), ("fn", 1.8, 7.4, 11.0, long)])], row=0)
    add(0, 2.5, [(1.5, [t("Tab", 1.6, 4.0, 2.4), ("fn", 1.7, 5.0, 12.0, tabs)]), *((1, [t(c, 1.9, 5.6, 3.8)]) for c in "QWERTYUIOP"), (1, two("{", "[")), (1, two("}", "]")), (1.5, two("|", "\\"))], row=1)
    add(0, 3.5, [(1.4, small("Caps Lock")), (0.35, None), *((1, [t(c, 1.9, 5.6, 3.8)]) for c in "ASDFGHJKL"), (1, two(":", ";")), (1, two('"', "'")), (2.25, [t("Enter", 1.6, 4.0, 2.4), ("fn", 1.8, 7.4, 11.0, long)])], row=2)
    shift = [t("Shift", 1.6, 4.0, 2.4), ("fn", 1.7, 5.4, 4.0, hollow)]
    add(0, 4.5, [(2.25, shift), *((1, [t(c, 1.9, 5.6, 3.8)]) for c in "ZXCVBNM"), (1, two("<", ",")), (1, two(">", ".")), (1, two("?", "/")), (2.75, shift)], row=3)
    win, ctx = [("fn", 2.4, 2.6, 4.6, flag)], [("fn", 2.4, 2.2, 4.4, menu)]
    add(0, 5.5, [(1.25, small("Ctrl")), (1.25, win), (1.25, small("Alt")), (6.25, [], "b"), (1.25, small("Alt")), (1.25, win), (1.25, ctx), (1.25, small("Ctrl"))], row=4)
    add(15.25, 1.5, [(1, small("Insert")), (1, small("Home")), (1, small("Page\nUp"))], row=0)
    add(15.25, 2.5, [(1, small("Delete")), (1, small("End")), (1, small("Page\nDown"))], row=1)
    add(16.25, 4.5, [(1, way(arrow="u"))], row=3)
    add(15.25, 5.5, [(1, way(arrow="l")), (1, way(arrow="d")), (1, way(arrow="r"))], row=4)
    add(18.5, 1.5, [(1, small("Num\nLock")), (1, [t("/")]), (1, [t("*", 1.8, 6.6, 4.4)]), (1, [t("-")])], row=0)
    add(18.5, 2.5, [(1, way("7", "Home")), (1, way("8", arrow="u")), (1, way("9", "PgUp"))], row=1)
    add(18.5, 3.5, [(1, way("4", arrow="l")), (1, way("5")), (1, way("6", arrow="r"))], row=2)
    add(18.5, 4.5, [(1, way("1", "End")), (1, way("2", arrow="d")), (1, way("3", "PgDn"))], row=3)
    add(18.5, 5.5, [(2, way("0", "Ins")), (1, way(".", "Del"))], row=4)
    keys.append(kb.Key(21.5 * U, 2.5 * U, U, 2 * U, [t("+")], row=2, dish=0.7))
    keys.append(kb.Key(21.5 * U, 4.5 * U, U, 2 * U, [t("Enter", 1.4, 4.0, 2.3)], row=3, dish=0.7))
    for k in keys:
        if k.tone == "b":  # the space bar is not dished
            k.tone, k.dish = "a", -0.5
    return keys


def top(y):
    return FRONT + (REAR - FRONT) * y / DEPTH


TURN = [math.pi / 2 * i / 6 for i in range(7)]  # a corner in six steps


def plan(d, n=10):
    """Outline seen from above, moved in by d: bowed rear edge, slightly bowed front edge, round corners."""
    hw, r = W / 2 - d, 9.0
    out = []
    for i in range(n + 1):  # front edge, left to right
        x = -hw + r + 2 * (hw - r) * i / n
        out.append((x, -FRONT_BOW * (1 - (x / hw) ** 2) + FRONT_BOW + d))
    out += [(hw - r + r * math.sin(a), FRONT_BOW + d + r * (1 - math.cos(a))) for a in TURN[1:]]
    out += [(hw - r + r * math.cos(a), DEPTH - d - r + r * math.sin(a)) for a in TURN[:-1]]
    for i in range(n + 1):
        x = hw - r - 2 * (hw - r) * i / n
        out.append((x, DEPTH - d + BACK_BOW * (1 - (x / hw) ** 2)))
    out += [(-hw + r - r * math.sin(a), DEPTH - d - r + r * math.cos(a)) for a in TURN[1:]]
    out += [(-hw + r - r * math.cos(a), FRONT_BOW + d + r - r * math.sin(a)) for a in TURN[:-1]]
    return out


BLOCKS = ((0, 0, 1, 1), (1.4, 0, 5.4, 1), (5.68, 0, 9.68, 1), (9.96, 0, 13.96, 1), (15.25, 0, 18.25, 1), (0, 1.5, 15, 6.5), (15.25, 1.5, 18.25, 3.5), (18.5, 1.5, 22.5, 6.5))


def flat(ob):
    """From the key plane, x right and y towards the rear with 0 at the rear edge of the keys, to the sloping top."""
    geo.move(ob, (KX, 0, 0))
    return kb.tilt_onto(ob, TILT, KY, top(KY))


def keyboard(m, arts):
    k = m["case"]

    def ring(d, dz, z=None):
        return [geo.Vector((x, y, top(y) + dz if z is None else z)) for x, y in plan(d)]

    body = geo.loft("kcase", [ring(9, 0, 2.0), ring(5.5, -11.5), ring(5.5, -7.0), ring(1.2, -6.6), ring(0, -5.0), ring(0.5, -2.2), ring(3.4, -0.3), ring(7, 0)], k)
    geo.shade(body, math.radians(35))
    wells = [geo.prism("s", geo.rrect((x1 - x0) * U + 1.6, (y1 - y0) * U + 1.6, 1.2, 2, (x0 + x1) * U / 2, -(y0 + y1) * U / 2), "z", -7.5, 12, None) for x0, y0, x1, y1 in BLOCKS]
    a, b = (geo.prism("s", geo.rrect(w * U + 1.6, h * U + 1.6, 1.2, 2, cx * U, -cy * U), "z", -7.5, 12, None) for w, h, cx, cy in ((3, 1, 16.75, 6.0), (1, 1, 16.75, 5.0)))
    for tool in ([flat(q) for q in wells], [flat(a)], [flat(b)]):
        geo.cut(body, tool, m["black"])
    keys = layout()
    kb.assign(keys, arts["keys"])
    caps = kb.caps("caps", keys, {"a": m["key"]}, arts["keys"]["white"], TOP, 9.6, 0.8, seg=1, skirt=False, plain=True)
    geo.move(caps, (0, 0, -4.4))
    # Caps Lock is stepped: a low shelf to the right of its raised part
    x0, x1, yc = 1.12 * U, 1.74 * U, -4.0 * U
    low, high = ([(x0, yc - d, z), (x1 - q, yc - d, z), (x1 - q, yc + d, z), (x0, yc + d, z)] for d, q, z in ((U / 2 - 0.8, 0.0, -6.0), (U / 2 - 2.9, 1.4, 3.0)))
    shelf = geo.hull("capstep", low, high, m["capdark"], 0.6, 1)
    out = [body, flat(caps), flat(shelf)]
    s = math.sin(math.radians(TILT))
    up = (0, math.cos(math.radians(TILT)), s)

    def on(x, y, dz=0.15):
        return (x, y, top(y) + dz)

    def dome(name, x, y, r, h, mat, n=16):
        """Round button or lamp standing on the sloping top."""
        ob = geo.loft(name, [[geo.Vector((px, py, dz)) for px, py in ports.circle(q, n)] for q, dz in ((r, -1.0), (r, h * 0.55), (r * 0.86, h * 0.9), (r * 0.4, h))], mat, False, True)
        geo.shade(ob, math.radians(60))
        return geo.move(ob, (x, y, top(y)), (TILT, 0, 0))

    rect, asp = arts["dell_dark"]  # the name is moulded in, not printed
    out.append(geo.decal("d_kdell", 32, 32 / asp, on(-131.0, KY + 11.5), (1, 0, 0), up, m["decal"], rect))
    for x, n in zip(LAMPS, ("knum", "kcaps", "kscroll"), strict=True):
        out.append(mark(m, arts, n, 5.0, on(x, KY + 5), (1, 0, 0), up))
        out.append(mark(m, arts, "ledwell", 12.0, on(x, KY - 5.6), (1, 0, 0), up))
        out += live.tag("lamp_" + n[1:], dome("kled", x, KY - 8.2, 2.1, 1.0, m["lampgrey"], 12))
    for x, dy, r, n in HOT:
        ring = geo.cylinder("kring", r + 0.7, -0.05, 0.12, "z", m["black"], (0, 0), 20)
        out.append(geo.move(ring, (x, KY + dy, top(KY + dy)), (TILT, 0, 0)))
        out.append(dome("khot", x, KY + dy, r, 1.6, m["capdark"]))
        out.append(mark(m, arts, n, 3.2, on(x, KY + dy + r + 4.2), (1, 0, 0), up) if n else mark(m, arts, "h_moon", 6.5, on(x, KY + dy, 1.75), (1, 0, 0), up))
    for sx in (-1, 1):
        out += [geo.box("kpad", (30, 10, 2.2), (sx * 170, y, 0), m["rubber"], 0.6, 1) for y in (22, 136)]
    x, y, z = CORD
    out.append(geo.loft("kboot", [geo.xz(geo.rrect(w, w, w * 0.49, 3, x, z), y + d) for w, d in ((9, -6), (9, 2), (7.4, 3), (6.4, 11), (4.6, 11.4))], m["cable"], False, True))
    return out


LAMPS = (147.0, 167.8, 188.6)
HOT = ((-40.0, 9.5, 3.8, "h_mail"), (1.0, 10.5, 5.8, "h_home"), (41.0, 9.5, 3.8, "h_find"), (63.0, -10.5, 5.8, None))  # x, distance behind the keys, radius, sign
CORD = (-94.0, DEPTH + BACK_BOW * 0.83, 15.0)


def far(k):
    o = geo.hull("f", [(-W / 2 + 5, 8, 2), (W / 2 - 5, 8, 2), (W / 2 - 5, DEPTH, 2), (-W / 2 + 5, DEPTH, 2)], [(-W / 2, 3, FRONT), (W / 2, 3, FRONT), (W / 2, DEPTH, REAR), (-W / 2, DEPTH, REAR)], k)
    caps = geo.hull("f", [(KX, 21, 14), (-KX, 21, 14), (-KX, 146, 28), (KX, 146, 28)], [(KX + 3, 25, 25.5), (-KX - 3, 25, 25.5), (-KX - 3, 143, 39), (KX + 3, 143, 39)], k)
    back = geo.prism("f", [(-W / 2, DEPTH), (-W / 4, DEPTH + BACK_BOW * 0.75), (0, DEPTH + BACK_BOW), (W / 4, DEPTH + BACK_BOW * 0.75), (W / 2, DEPTH)], "z", 4, REAR, k)
    return [o, caps, back]
