"""The works in the lid of the Nokia 9300 and the plate under its keyboard, in the frame of the closed phone. Places: nokia9300_inlay.py;
sources: nokia9300.sources.md, "Inside". ESTIMATE: every height, as in nokia9300_works.py."""

import math

import geo
from machines import nokia9300_inlay as inl
from machines import nokia9300_layout as lay
from machines.nokia9300_body import cuts
from machines.nokia9300_works import clip, hole, outline, rect

# --- lid -----------------------------------------------------------------------------------------------------------------------


def lid_chassis(w):
    """Cast frame of the lid with the keypad board on it, and the arms that carry the hinge."""
    x0, y0, x1, y1 = inl.WINDOW
    pts = outline(1.75, -64.0, 64.0)
    low = geo.box("c", (x1 - x0, y1 - y0, 5), ((x0 + x1) / 2, (y0 + y1) / 2, 14), None, 0)
    plate = w.slab(
        "lidframe",
        pts,
        15.62,
        16.0,
        "magnesium",
        "ui",
        None,
        [low, *(hole(x, y, 0.7) for x, y in inl.LID_SCREWS), geo.box("c", (10.4, 13, 5), (-57.4, -36, 14), None, 0)],
    )
    k = w.kit()
    edge = outline(1.8, -64.0, 64.0)
    for i, b in enumerate(edge):  # rim
        a = edge[i - 1]
        n = math.dist(a, b)
        k.at((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
        k.at(0, 0) if n < 1e-6 else k.box(n + 0.3, 0.7, 1.05, "magnesium", z=15.65, floor=True)
    for x, y in inl.LID_SCREWS:
        k.at(x, y).tube([(1.7, 15.7), (1.7, 16.7), (0.8, 16.7)], "magnesium", "z", 14)
    # white sheet over the domes, the domes, lamps
    white = w.slab(
        "bits_uisheet", [(8.6, -5.8), (8.6, -44.4), (-41.6, -41.8), (-41.6, -5.8)], 16.0, 16.18, "dome", "ui"
    )
    for x, y in inl.DOMES:
        k.at(x, y).tube([(2.4, 16.13), (1.6, 16.42), (0.5, 16.5)], "dome", "z", 14)
    for x, y in inl.NAV_DOMES:
        k.at(x, y).tube([(2.1, 16.13), (1.4, 16.4), (0.5, 16.48)], "dome", "z", 14)
    for x, y in inl.LAMPS:
        k.at(x, y).box(2.2, 1.4, 0.45, "gold", z=16.18).box(1.3, 0.9, 0.08, "white", z=16.63)
    for (a, b, c, d), h in inl.LID_PARTS:
        k.at((a + c) / 2, (b + d) / 2).box(c - a, d - b, h, "chip", z=16.0)
    k.at(-41.5, -45.4).tube([(1.45, 16.0), (1.45, 16.55), (0.9, 16.6)], "bead", "z", 10)
    x, y = lay.POWER  # switch of the power key, socket of the outer display
    k.at(x, y).box(3.6, 3.6, 0.35, "steel", z=16.0).tube([(1.3, 16.35), (0.9, 16.6), (0.3, 16.65)], "plate", "z", 14)
    k.at(57.8, -17.6).box(5.2, 5.6, 0.5, "lcdframe", z=16.0)
    # arms down to the hinge
    for a, b in ((29.0, 37.2), (-41.0, -31.5)):
        k.at((a + b) / 2, -2.6).box(b - a, 1.5, 1.0, "magnesium", z=14.7, floor=True)
    # the strip with the four command switches is folded round the end and looks into the lid
    k.at(59.4, -26.5, 15.62, 0, 0, 180).box(6.6, 33.0, 0.15, "flex")
    for y in inl.COMMANDS:
        k.at(59.4, y, 15.47, 0, 0, 180).box(4.4, 4.8, 0.35, "steel").tube(
            [(1.7, 0.35), (1.2, 0.6), (0.4, 0.68)], "gold", "z", 14
        )
    return [plate, white, k.make("bits_lid", w.m)]


def cover_height(x, y, below):
    """`below` mm under the outer face, lower still where the cover rolls down to its rim."""
    fx = 66 - abs(x)
    fy = min(lay.EDGE - y, y - (lay.EDGE - lay.W))
    d = min(fx, fy)
    return lay.crown(x, y) - below - (max(0.0, 5.4 - d) ** 2) * 0.055


def display_shield(w):
    """Steel sheet with round holes over the domes; round the outer display a black frame with room for earpiece and power key."""
    pts = outline(2.5, -63.0, 63.0)
    z0, z1 = 16.86, 17.1
    (cx, cy), side = lay.LCD
    ex, ey = lay.EAR
    px, py = lay.POWER
    x0, y0, x1, y1 = inl.WINDOW
    tools = [hole(x, y, 2.55, n=20) for x, y in inl.DOMES[:6] + inl.DOMES[7:]]
    tools += [
        hole(*inl.DOMES[6], 2.3, n=18),
        *(hole(*p, 2.2 if i in (0, 4) else 2.45, n=18) for i, p in enumerate(inl.NAV_DOMES)),
    ]
    tools += [geo.box("c", (3.2, 2.4, 9), (x, y, 12), None, 0) for x, y in inl.LAMPS]
    tools += [hole(x, y, 0.75) for x, y in inl.LID_SCREWS]
    window = rect(cx - 17.3, cy - 17.6, cx + 17.3, cy + 17.6)
    ends = [rect(ex - 2.8, ey - 5.8, ex + 2.8, ey + 5.8, 0.6), rect(px - 2.7, py - 2.7, px + 2.7, py + 2.7, 0.6)]
    tools += [geo.prism("c", q, "z", 10, 30, None) for q in (window, *ends)]
    # neighbouring holes touch: one cut at a time
    sheet = w.slab("uishield", pts, z0, z1, "steel", "uishield", "uishield", tools, True)
    black = geo.prism("uiframe", lay.ccw(clip(outline(3.4, -99, 62.0), 9.9, 99)), "z", z1, 18.6, None)
    cuts(black, [16, 24, 32, 40, 48, 54, 58], [-45, -40, -34, -26, -18, -11, -6])
    for v in black.data.vertices:
        if v.co.z > 18:
            v.co.z = cover_height(v.co.x, v.co.y, 1.35)
    for q in (rect(cx - 15.0, cy - 15.2, cx + 15.0, cy + 15.2, 0.8), *ends):
        geo.cut(black, [geo.prism("c", q, "z", 10, 30, None)])
    geo.cut(black, [geo.prism("c", window, "z", 10, 18.35, None)])
    for x, y in inl.LID_SCREWS[:2]:
        geo.cut(black, [hole(x, y, 1.9, 17.05, 30)])
    w.dress(black, "plastic")
    k = w.kit()
    for x in (-52, -30, -8, 24, 44):  # spring fingers along both long edges
        for y in (lay.bow(x, -48.6)[1] + 0.3, -3.1):
            k.at(x, y).box(3.4, 0.35, 0.7, "steel", z=z0 - 0.6, floor=True)
    return [sheet, black, k.make("bits_fingers", w.metal)]


def outer_display(w, picture):
    (cx, cy), side = lay.LCD
    top = cover_height(cx, cy, 0) - 1.15
    k = w.kit()
    k.at(cx, cy).box(34.0, 34.6, 1.7, "clear", z=16.2, floor=True)
    k.box(33.0, 33.8, 0.35, "lcdframe", z=17.9)
    k.box(29.4, 29.4, top - 18.25, "lcdframe", z=18.25)
    # its lead: orange, over the edge to the socket beside it
    k.at()
    lead = [
        (cx + 17.0, -23.5, 16.7),
        (cx + 17.0, -12.5, 16.7),
        (54.6, -13.2, 16.62),
        (54.6, -22.0, 16.62),
        (60.0, -14.6, 16.62),
        (60.0, -20.6, 16.62),
    ]
    for face in ((0, 3, 2, 1), (3, 5, 4, 2)):
        for q in (face, face[::-1]):  # seen from both sides
            k.poly([k._add([lead[i]]) for i in q], "flex")
    k.at(57.6, -17.6).box(4.4, 5.0, 0.2, "flexdark", z=16.64)
    return [k.make("bits_lcd", w.m), picture]


def keypad_mat(w, wells):
    """Rubber mat that joins the keys of the phone, with a stud over each dome."""
    pts = [
        (9.3, -6.6),
        (9.3, -43.6),
        (-10, -43.6),
        (-30, -42.8),
        (-38, -39.6),
        (-41.5, -33),
        (-42.5, -25.1),
        (-41.5, -17.2),
        (-38, -10.6),
        (-30, -7.4),
        (-10, -6.6),
    ]
    mat = geo.prism("mat", lay.ccw(lay.rounded(pts, 1.0, 2)), "z", 18.0, 18.6, None)
    w.dress(mat, "clear")
    k = w.kit()
    for x, y in (*inl.DOMES, *inl.NAV_DOMES):
        k.at(x, y).tube([(0.9, 17.0), (1.1, 17.2), (1.3, 18.05)], "clear", "z", 10)
    posts = [w.dress(geo.prism("post", lay.inset(q, 0.35), "z", 18.55, 19.65, None), "rubber") for q in wells]
    return [mat, *posts, k.make("bits_studs", w.m)]


def earpiece(w):
    x, y = lay.EAR
    k = w.kit()
    k.at(x, y).box(4.6, 10.8, 1.1, "steel", z=17.2, taper=0.12, floor=True)
    k.box(3.4, 9.2, 0.12, "chip", z=18.3)
    for d in (-3.4, 3.4):
        k.at(x, y + d).box(2.6, 0.9, 0.35, "gold", z=16.85, floor=True)
    return [k.make("bits_earpiece", w.metal)]


def power_key(w, top):
    x, y = lay.POWER
    k = w.kit()
    k.at(x, y).box(4.8, 4.8, 0.6, "rubber", z=17.15, floor=True)
    k.tube([(2.0, 17.7), (1.9, 19.0), (1.9, 19.6)], "rubber", "z", 20)
    k.tube([(0.8, 16.85), (0.8, 17.2)], "rubber", "z", 12)
    return [*top, k.make("bits_powerkey", w.m)]


SCREEN_BOX = (-53.6, -44.3, 54.2, -7.3)


def wide_display(w, edge):
    """The 640 x 200 module: steel tray behind the glass."""
    x0, y0, x1, y1 = SCREEN_BOX
    k = w.kit()
    k.at((x0 + x1) / 2, (y0 + y1) / 2).box(x1 - x0, y1 - y0, 2.55, "steel", z=12.72, floor=True)
    k.at()
    # its back is seen through the opening of the frame: the label reads from there
    k.quad([(x0, y0, 15.29), (x1, y0, 15.29), (x1, y1, 15.29), (x0, y1, 15.29)], "screen_back")
    gx, gy = lay.GLASS
    e = 1.6
    for q in (
        (x0 + e, y0 + e, x1 - e, gy - 16.4),
        (x0 + e, gy + 16.4, x1 - e, y1 - e),
        (x0 + e, gy - 16.4, gx - 50.4, gy + 16.4),
        (gx + 50.4, gy - 16.4, x1 - e, gy + 16.4),
    ):
        k.at((q[0] + q[2]) / 2, (q[1] + q[3]) / 2, 12.73, 0, 0, 180).box(q[2] - q[0], q[3] - q[1], 0.08, "lcdframe")
    return [edge, k.make("bits_wide", w.m)]


def command_strip(w, keys):
    """The four command keys stand on one moulded strip."""
    k = w.kit()
    ys = inl.COMMANDS
    k.at(59.4, (ys[0] + ys[-1]) / 2).box(7.0, 33.2, 0.6, "case", z=13.32, floor=True)
    for y in ys:
        k.at(59.4, y).box(5.0, 6.2, 0.75, "case", z=12.6, floor=True)
        k.box(1.6, 1.6, 0.8, "rubber", z=13.9)
    return [*keys, k.make("bits_command", w.m)]


def key_mat(w, well):
    """Under the keyboard: steel plate, and the rubber that fills the well under the keys with a pad over every switch."""
    plate = w.slab(
        "kbplate",
        clip(outline(2.7, -58.4, 62.0), -99, -3.95, 1),
        9.12,
        9.5,
        "steel",
        None,
        "kbunder",
        [geo.box("c", (17.0, 17, 9), (54.4, -39.9, 5), None, 0), geo.box("c", (8, 25.6, 9), (-60, -28.25, 5), None, 0)],
        True,
    )
    mat = w.slab("bits_keymat", lay.inset(lay.ccw(well), 0.25), 9.5, 10.52, "rubber")
    k = w.kit()
    for x, y in inl.KEY_DOMES:
        a = 1.7
        for s in (-1, 1):
            k.at(x + s * a * 0.55, y, 9.13, 0, 0, 180).tube([(1.9, 0), (1.7, 0.3), (0.3, 0.34)], "rubber", "z", 10)
    return [plate, mat, k.make("bits_pads", w.m)]
