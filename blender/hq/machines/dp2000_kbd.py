"""Compaq RT101-type keyboard (PS/2, 101 keys) and the Compaq M-S34 mouse.

Keyboard frame: middle of the case at 0, 0, z 0 the desk, front -Y. Sources: dp2000.sources.md.
"""

import math

import commodore as cbm
import geo
import keyboard as kb
import panels
from geo import Vector

U = kb.U
CW, CD = 492.1, 196.8  # MEASURED outside
FRONT, SLOPE = 15.0, 6.4  # height of the front edge; slope of the top, degrees
TOP = (4.9, 5.0)
KY = 68.0  # rear edge of the key field
NAV, PAD = 15.25 * U, 18.5 * U
FIELD = 22.5 * U
SINK = 7.0
BIG, MID, SMALL = 3.3, 3.0, 2.6


def ztop(y):
    return FRONT + (y + CD / 2 - 6) * math.tan(math.radians(SLOPE))


def shift_arrow(d, x, y, s, ink):
    q = ((0.5, 0), (1, 0.5), (0.7, 0.5), (0.7, 1), (0.3, 1), (0.3, 0.5), (0, 0.5), (0.5, 0))
    d.line([(x + a * s, y + b * s) for a, b in q], fill=ink, width=max(1, round(s * 0.09)), joint="curve")


def rule(d, x, y, s, ink):
    d.line([(x, y), (x + s, y)], fill=ink, width=max(1, round(s * 0.04)))


def flat_arrow(way, bar=False):
    """Long thin arrow with a slim head, as on the keypad; `bar` adds the stop of the Tab key."""

    def draw(d, x, y, s, ink):
        w = max(1, round(s * 0.09))
        dx, dy = {"l": (-1, 0), "r": (1, 0), "u": (0, -1), "d": (0, 1)}[way]
        cx, cy, k = x + s / 2, y, s / 2
        tip = (cx + dx * k, cy + dy * k)
        neck = (cx + dx * k * 0.1, cy + dy * k * 0.1)
        d.line([(cx - dx * k, cy - dy * k), neck], fill=ink, width=w)
        px, py = -dy * k * 0.34, dx * k * 0.34
        d.polygon([tip, (neck[0] + px, neck[1] + py), (neck[0] - px, neck[1] - py)], fill=ink)
        if bar:
            d.line([(tip[0], tip[1] - k * 0.5), (tip[0], tip[1] + k * 0.5)], fill=ink, width=w)

    return draw


def legend(s):
    """Items for one keycap, from a short code: pairs with a line break are shifted / plain."""
    if s.startswith("num:"):
        n, t = s[4:].split("|")
        it = [("t", 1.9, 4.6, BIG, n)]
        if t in ("l", "r", "u", "d"):
            it.append(("fn", 2.0, 8.6, 4.4, flat_arrow(t)))
        elif t:
            it.append(("t", 1.9, 10.4, SMALL, t))
        return it
    if s == "Pause\nBreak":  # a line parts the two
        return [("t", 1.3, 4.2, SMALL, "Pause"), ("fn", 1.3, 5.7, 8.6, rule), ("t", 1.3, 9.4, SMALL, "Break")]
    if s.startswith("arrow:"):
        return [("fn", 3.4, 5.4, 5.4, flat_arrow(s[6:]))]
    if s == "Tab":
        return [("t", 1.8, 4.2, SMALL, "Tab"), ("fn", 1.8, 7.4, 4.6, flat_arrow("l", True)), ("fn", 1.8, 9.8, 4.6, flat_arrow("r", True))]
    if s == "Shift":
        return [("fn", 1.6, 2.2, 3.2, shift_arrow), ("t", 6.0, 5.2, SMALL, "Shift")]
    if s in ("/", "*", "–", "+"):
        return [("t", 5.4, 7.8, BIG, s)]
    if s == "PadEnter":
        return [("t", 1.9, 16.5, SMALL, "Enter")]
    if s in ("Enter", "Backspace"):
        return [("t", 1.8, 4.4, SMALL, s), ("fn", 1.8, 7.8, 5.2, flat_arrow("l"))]
    if len(s) == 1:
        return [("t", 1.9, 4.8, BIG, s)]
    if "\n" in s:
        a, b = s.split("\n")
        if len(a) == 1:
            return [("t", 1.9, 4.2, MID, a), ("t", 1.9, 10.2, MID, b)]
        return [("t", 1.3, 4.2, SMALL, a), ("t", 1.3, 7.8, SMALL, b)]
    return [("t", 1.4, 4.6, SMALL if len(s) > 3 else MID - 0.2, s)]


def keys():
    out = []

    def add(x, y, s, w=1.0, row=2, h=1.0):
        out.append(kb.Key(x, y * U, w * U, h * U, legend(s) if s else (), "key", row, 0.7 if w < 3 else 0.0))
        return x + w * U

    add(0, 0, "Esc", 1, 0)
    for i in range(12):
        add((2 + i + (i // 4) * 0.5) * U, 0, f"F{i + 1}", 1, 0)
    for i, s in enumerate(("Print\nScreen", "Scroll\nLock", "Pause\nBreak")):
        add(NAV + i * U, 0, s, 1, 0)
    x = 0.0
    for s in ("~\n`", "!\n1", "@\n2", "#\n3", "$\n4", "%\n5", "^\n6", "&\n7", "*\n8", "(\n9", ")\n0", "_\n-", "+\n="):
        x = add(x, 1.5, s, 1, 0)
    add(x, 1.5, "Backspace", 2, 0)
    x = add(0, 2.5, "Tab", 1.5, 1)
    for s in (*"QWERTYUIOP", "{\n[", "}\n]"):
        x = add(x, 2.5, s, 1, 1)
    add(x, 2.5, "|\n\\", 1.5, 1)
    x = add(0, 3.5, "Caps Lock", 1.75, 2)
    for s in (*"ASDFGHJKL", ":\n;", "\"\n'"):
        x = add(x, 3.5, s, 1, 2)
    add(x, 3.5, "Enter", 2.25, 2)
    x = add(0, 4.5, "Shift", 2.25, 3)
    for s in (*"ZXCVBNM", "<\n,", ">\n.", "?\n/"):
        x = add(x, 4.5, s, 1, 3)
    add(x, 4.5, "Shift", 2.75, 3)
    add(0, 5.5, "Ctrl", 1.5, 4)
    add(2.5 * U, 5.5, "Alt", 1.5, 4)
    add(4 * U, 5.5, "", 7, 4)
    add(11 * U, 5.5, "Alt", 1.5, 4)
    add(13.5 * U, 5.5, "Ctrl", 1.5, 4)
    for j, line in enumerate((("Insert", "Home", "Page\nUp"), ("Delete", "End", "Page\nDown"))):
        for i, s in enumerate(line):
            add(NAV + i * U, 1.5 + j, s, 1, j)
    add(NAV + U, 4.5, "arrow:u", 1, 3)
    for i, s in enumerate("ldr"):
        add(NAV + i * U, 5.5, "arrow:" + s, 1, 4)
    for i, s in enumerate(("Num\nLock", "/", "*", "–")):
        add(PAD + i * U, 1.5, s, 1, 0)
    pad = (("7|Home", "8|u", "9|Pg Up"), ("4|l", "5|", "6|r"), ("1|End", "2|d", "3|Pg Dn"))
    for j, line in enumerate(pad):
        for i, s in enumerate(line):
            add(PAD + i * U, 2.5 + j, "num:" + s, 1, 1 + j)
    add(PAD, 5.5, "num:0|Ins", 2, 4)
    add(PAD + 2 * U, 5.5, "num:.|Del", 1, 4)
    add(PAD + 3 * U, 2.5, "+", 1, 2, 2)
    add(PAD + 3 * U, 4.5, "PadEnter", 1, 3, 2)
    return out


def seat(ob):
    """From the flat key plane onto the sloping case top."""
    geo.move(ob, (-FIELD / 2, 0, 0))
    return kb.tilt_onto(ob, SLOPE, KY, ztop(KY) - SINK)


def case(m):
    """Upper and lower halves with the joint between them, wells for the four key blocks."""
    k = m["kcase"]
    a, b = -CD / 2, CD / 2
    up = [(a + 1.0, 8.6), (a + 0.2, 9.6), (a + 0.4, 12.4), (a + 2.4, 14.2), (a + 6, ztop(a + 6)), (b - 12, ztop(b - 12)), (b - 6.4, ztop(b - 12) - 0.7), (b - 2.4, ztop(b - 12) - 4), (b - 0.6, ztop(b - 12) - 10), (b, 14), (b - 0.4, 8.6)]
    ob = geo.prism("kcase", up, "x", -CW / 2, CW / 2, k, 1.7, 3)
    every = keys()
    f = [c for c in every if c.y < U]
    blocks = [f[:1], f[1:5], f[5:9], f[9:13], f[13:]]
    low = [c for c in every if c.y > U]
    blocks += [[c for c in low if c.x < NAV - 1 and c.y < 5 * U], [c for c in low if c.x < NAV - 1 and c.y > 5 * U][:1], [c for c in low if c.x < NAV - 1 and c.y > 5 * U][1:4], [c for c in low if c.x < NAV - 1 and c.y > 5 * U][4:], [c for c in low if NAV - 1 < c.x < PAD - 1 and c.y < 4 * U],
               [c for c in low if NAV - 1 < c.x < PAD - 1 and c.y > 5 * U], [c for c in low if NAV - 1 < c.x < PAD - 1 and 4 * U < c.y < 5 * U], [c for c in low if c.x > PAD - 1]]  # fmt: skip
    for bl in blocks:
        geo.cut(ob, [seat(kb.well(bl, -2.6, 40, 1.3, 2.2))], m["dark"])
    for s in (-1, 1):  # shallow line that sets off both ends
        ln = [(y, ztop(y) - 0.7) for y in (a + 8, b - 14)] + [(y, ztop(y) + 5) for y in (b - 14, a + 8)]
        geo.cut(ob, [geo.prism("s", ln, "x", s * (CW / 2 - 13.6), s * (CW / 2 - 13.0), None)], k)
    base = geo.box("kbase", (CW - 3, CD - 3, 6.2), (0, 0, 2.0), k, 1.2, 2)
    joint = geo.box("kjoint", (CW - 5, CD - 5, 2), (0, 0, 7.4), m["dark"], 0)
    pads = [geo.box("kpad", (22, 10, 2.4), (x, y, 0), m["rubber"], 0.8, 1) for x in (-205, 205) for y in (-84, 84)]
    return [ob, base, joint, *pads]


EXIT = (0.0, CD / 2 - 1.0, 19.0)


def boot(m, at, n=4, r=4.6, r1=3.2, step=3.4):
    """Ribbed strain relief pointing back."""
    x, y, z = at
    loops = []

    def rg(q, d):
        return [Vector((x + q * math.cos(2 * math.pi * i / 14), y + d, z + q * math.sin(2 * math.pi * i / 14))) for i in range(14)]

    for i in range(n):
        q = r + (r1 - r) * i / n
        loops += [rg(q, i * step), rg(q, i * step + 2.2), rg(q * 0.8, i * step + 2.4), rg(q * 0.8, i * step + 3.3)]
    ob = geo.loft("boot", loops, m["cord"], False, True)
    geo.shade(ob, math.radians(40))
    return ob


def weld_caps(ob, n, rings):
    """Corners are round where they show; at the hidden foot and in the dish one point does."""
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(ob.data)
    for ring in (0, rings - 1):
        for v in [v for v in bm.verts if v.index // n % rings == ring and v.index % 3 != 1]:
            v.tag = True
    pairs = {}
    bm.verts.ensure_lookup_table()
    lay = bm.loops.layers.uv.active
    for v in bm.verts:
        if v.tag:
            to = pairs[v] = bm.verts[v.index - v.index % 3 + 1]
            for lp in v.link_loops:  # the print stays where it was
                lp[lay].uv = to.link_loops[0][lay].uv
    bmesh.ops.weld_verts(bm, targetmap=pairs)
    bm.to_mesh(ob.data)
    bm.free()


def keyboard(m, arts):
    ks = keys()
    kb.assign(ks, arts["keys"])
    white = arts["keys"]["white"]
    sculpt = {0: (0.8, 4), 1: (0.4, 2), 2: (0, 0), 3: (0, -2), 4: (0.2, -4)}
    top = kb.caps("caps", ks, {"key": m["key"]}, white, TOP, 14.4, 0.9, sculpt, 1.7, True, 2, True, True)
    weld_caps(top, 12, 5)
    out = [*case(m), seat(top)]
    up = Vector((0, 1, math.tan(math.radians(SLOPE)))).normalized()
    n = Vector((0, -up.z, up.y))
    x, y = -FIELD / 2 + PAD + 2 * U, KY - U + 9.4
    at = Vector((x, y, ztop(y)))
    out.append(cbm.rounded(m, arts, "kbdlabel", 74, 21, 1.2, at + n * 0.1, (1, 0, 0), up))
    out.append(boot(m, EXIT))
    return out


def kbd_far(mat):
    a, b = -CD / 2, CD / 2
    pts = [(a + 1, 1), (a, 12), (a + 6, ztop(a + 6)), (b - 12, ztop(b - 12)), (b, ztop(b - 12) - 12), (b, 1)]
    ob = geo.prism("f", pts, "x", -CW / 2, CW / 2, mat)
    f = KY - 6.5 * U
    obs = [ob]
    for x0, x1, y0, y1 in ((0, 15 * U, f, KY - 1.5 * U), (NAV, 18.25 * U, KY - 3.5 * U, KY - 1.5 * U), (NAV, 18.25 * U, f, f + U), (PAD, FIELD, f, KY - 1.5 * U), (2 * U, 18.25 * U, KY - U, KY)):
        prof = [(y0 + 1, ztop(y0) - 2), (y0 + 3, ztop(y0) + 6.6), (y1 - 3, ztop(y1) + 7.2), (y1 - 1, ztop(y1) - 2)]
        obs.append(geo.prism("f", prof, "x", x0 - FIELD / 2 + 1, x1 - FIELD / 2 - 1, mat))
    return obs


# --- mouse: front (cord end) at +y, middle of its length at 0 ----------------------------------

ML, MW, MH = 116.0, 65.0, 36.0


def plan(grow=0.0, n=40):
    """Outline from above: rounded heel, sides drawing in to the narrower, slightly bowed front."""
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        c, s = math.cos(t), math.sin(t)
        p = 2.4 + 5.6 * max(0.0, s) ** 0.6  # the heel is a broad, full curve
        r = (abs(c) ** p + abs(s) ** p) ** (-1 / p)
        x, y = c * r, s * r
        w = MW / 2 * (1 - 0.23 * max(0.0, y) ** 1.5)
        out.append((x * (w + grow), y * (ML / 2 + grow)))
    return out


def dome(x, y):
    """Height of the back: highest over the palm, falling to the buttons."""
    q = (y + 12) / 60.0
    lift = MH - (11.5 * q * q if q > 0 else 13.0 * (q / 0.8) ** 2 * 0.72)
    return lift - 6.0 * (2 * x / MW) ** 2


def mouse(m, arts):
    k = m["kcase"]

    def lp(z, s):
        return [Vector((x * s, (y - 0) * s, z(x * s, y * s) if callable(z) else z)) for x, y in plan()]

    low = geo.loft("mlow", [lp(1.2, 0.9), lp(1.2, 0.93), lp(3.4, 0.975), lp(9.6, 0.995), lp(10.4, 0.99)], k)
    joint = geo.loft("mjoint", [lp(9, 0.975), lp(12, 0.975)], m["dark"], False, False)

    def mix(q):
        return lambda x, y: 11.0 + (dome(x, y) - 11.0) * q

    top = geo.loft("mtop", [lp(11.0, 0.97), lp(11.0, 0.992), lp(11.6, 1.0), lp(mix(0.42), 0.995), lp(mix(0.68), 0.965), lp(mix(0.85), 0.91), lp(mix(0.95), 0.83), lp(mix(0.99), 0.72), lp(mix(1), 0.55), lp(mix(1), 0.36), lp(mix(1), 0.18)], k)
    split = ML / 2 - 36.0
    geo.cut(top, [geo.box("s", (90, 0.45, 40), (0, split, 13.2), None, 0)], m["seam"])
    geo.cut(top, [geo.box("s", (0.45, 50, 40), (0, split + 25.2, 13.2), None, 0)], m["seam"])
    geo.shade(top, math.radians(42))
    rect, _ = arts["compaqmouse"]
    tree = panels.BVHTree.FromPolygons([v.co for v in top.data.vertices], [p.vertices for p in top.data.polygons])

    def at(a, b):
        x, y = 16.4 + 17.2 * a, split - 4.2 + 3.7 * b
        return tree.ray_cast(Vector((x, y, 80)), Vector((0, 0, -1)))[0] + Vector((0.12, 0, 0.3))

    out = [low, joint, top, geo.wrap_decal("compaqm", at, m["decal"], rect, 14, 4)]
    out.append(cbm.plate(m, arts, "mouselabel", 40, 26, (0, 28, 1.14), (-1, 0, 0), (0, 1, 0)))
    out.append(geo.cylinder("ballring", 15, 0.9, 1.3, "z", k, (0, -6), 28))
    out.append(geo.cylinder("ball", 5.6, 0.7, 1.4, "z", m["ball"], (0, -6), 18))
    out.append(geo.box("mpad", (30, 6, 1.2), (0, 47, 0.2), m["pad"], 0.5, 1))
    out.append(geo.box("mpad", (30, 6, 1.2), (0, -44, 0.2), m["pad"], 0.5, 1))
    out.append(boot(m, MEXIT, 3, 3.6, 2.6))
    return out


MEXIT = (0.0, ML / 2 - 1.0, 10.8)


def mouse_far(mat):
    lps = []
    for z, s in ((1, 0.93), (11, 1.0), (None, 0.9), (None, 0.5)):
        lps.append([Vector((x * s, y * s, z if z else dome(x * s, y * s) - (6 if s > 0.8 else 0))) for x, y in plan(0, 16)])
    return [geo.loft("f", lps, mat)]
