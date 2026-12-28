"""Covers of one IBM 3420: frame, top, side sheets, front door with the power window, rear door, operator's panel.

Heights and widths are read off a square-on photo of a 3420 (0.70 mm to a pixel; tape_ibm3420.sources.md). x is from the unit's middle.
"""

from machines import tape_ibm3420_art as art
from machines.ibm7094_kit import mark
from machines.tape_ibm3420_kit import BACK, LEFT, RIGHT

W, F, B, H = 381.0, -374.65, 374.65, 1524.0  # half width, front, back, height without the operator's panel
TOP = 1702.0
DOOR = F + 62  # back of the front door
WINDOW = 320  # travel of the power window
HINGE = (W - 1, F + 0.5, 800)
HINGE_REAR = (-W + 1, B - 0.5, 800)
LAMP_X = [-214 + 105 + 31.7 * i + 13 for i in range(6)]


def frame(k):
    """Black welded frame, the top cover with its grille, the base with four casters, and the black sheets of the sides."""
    for x in (-W + 6, W - 44):
        k.slab(x, x + 38, DOOR + 6, DOOR + 44, 70, 1500, "frame")
        k.slab(x, x + 38, B - 76, B - 38, 70, 1500, "frame")
        for z in (70, 606):  # they start behind the side covers of the deck
            k.slab(x + 2, x + 36, DOOR + 44 + (30 if z > 70 else 0), B - 76, z, z + 38, "frame")
    for x in (-W + 8, W - 24):
        k.slab(x, x + 16, DOOR + 44, B - 76, 1462, 1500, "frame")
    for y, z in ((DOOR + 6, 70), (B - 76, 70), (B - 76, 1462)):
        k.slab(-W + 44, W - 44, y, y + 38, z, z + 38, "frame")
    k.slab(-W + 44, W - 44, DOOR + 44, B - 76, 76, 82, "frame")
    k.slab(-W + 14, W - 14, F + 26, F + 52, 4, 60, "black")
    k.slab(-150, 150, F + 22, F + 26, 14, 56, "frame")
    k.slab(-W + 14, W - 14, B - 60, B - 40, 24, 70, "black")
    for x in (-W + 101.6, W - 101.6):
        for y in (F + 146, B - 121):
            k.rod(x, y, 32, [(32, -14), (32, 14)], "rubber", "x")
            k.slab(x - 20, x + 20, y - 22, y + 22, 58, 76, "steel")
    return [k.out("frame")]


def top(k):
    """Top cover with its grille. The rail above the door belongs to it, so that the deck can go up past it."""
    k.slab(-W + 45, W - 45, DOOR + 6, DOOR + 44, 1474, 1499, "frame")
    k.slab(-W + 1, W - 1, DOOR + 2, B - 1, 1500, 1524, "charcoal", 3)
    k.on((0, 180, 1524.4), (1, 0, 0), (0, 1, 0)).label("louvre", 640, 240)
    k.home()
    k.slab(-W + 40, W - 40, 0, B - 70, 1496, 1500, "black")
    return [k.out("top")]


def sides(k, outer=0):
    """Sheets and boards at the left (x-) and right side. `outer` -1 or 1 adds the charcoal cover of the end of the row."""
    left, right = k, k.new()
    left.slab(-W + 6, -W + 10, DOOR + 44, B - 76, 335, 606, "frame")
    left.slab(-W + 6, -W + 10, DOOR + 44, B - 76, 82, 335, "zinc")
    amplifiers(left)
    right.slab(W - 10, W - 6, DOOR + 44, B - 76, 82, 606, "frame")
    right.slab(W - 10, W - 6, DOOR + 44, 60, 644, 1190, "frame")
    right.show("amp_g", 165, 520, W - 11, 160, 910, LEFT)
    right.show("sol_g", 165, 520, W - 12.6, 160, 910, RIGHT)
    right.slab(W - 12.5, W - 11.1, 77, 243, 649, 1171, "pcb")
    out = [left.out("side_left"), right.out("side_right")]
    if outer:
        c = k.new()
        c.slab(*sorted((outer * (W - 4), outer * W)), DOOR + 2, B - 36, 66, 1499, "charcoal")
        out.append(c.out("side_cover"))
    return out


def amplifiers(k):
    """Reel and capstan amplifier boards, upright in the left side; their soldered faces look into the unit."""
    x = -W + 26
    for y, a, b, edge in ((158, "amp_o", "sol_o", "phenolic"), (-44, "amp_g", "sol_g", "pcb")):
        k.slab(x - 0.8, x + 0.8, y - 82.5, y + 82.5, 650, 1170, edge)
        k.show(a, 165, 520, x - 1, y, 910, LEFT)
        k.show(b, 165, 520, x + 1, y, 910, RIGHT)
        for dy, z in ((-40, 720), (30, 706), (-6, 765), (40, 860), (-40, 860)):  # heat sinks with their transistors
            k.slab(x - 12, x - 1, y + dy - 20, y + dy + 20, z - 15, z + 15, "alu")
            k.rod(x - 14, y + dy, z, [(9, -4), (9, 2)], "can", "x", 8)
        for dy, z in ((-50, 1090), (28, 1100), (52, 1088)):
            k.rod(x, y + dy, z, [(9, -30), (9, -1)], "can", "x", 8)
        for i in range(3):
            k.slab(x + 1, x + 13, y + 60, y + 78, 700 + 34 * i, 726 + 34 * i, "nylon")
    for y in (-130, 57, 244):
        k.slab(-W + 14, -W + 34, y - 4, y + 4, 644, 1180, "frame")
    k.slab(-W + 14, -W + 40, -134, 248, 1172, 1184, "frame")


def front_door(k, glass, n):
    """Door the full width of the unit in an aluminium frame: grey panels at the sides, fixed glass in the middle below."""
    for s in (-1, 1):
        a, b = sorted((s * (W - 1), s * (W - 13)))
        for z0, z1 in ((62, 780), (780, 1522)):  # in two lengths: the shade map does not pack longer ones
            k.slab(a, b, F, DOOR, z0, z1, "alu")
        a, b = sorted((s * (W - 13), s * (W - 22)))
        k.slab(a, b, F + 6, DOOR, 84, 1500, "grey")
        a, b = sorted((s * 159, s * (W - 22)))
        k.slab(a, b, F + 16, F + 19, 84, 1090, "grey")
        k.slab(a, b, DOOR - 6, DOOR - 2, 84, 1086, "grey")
        a, b = sorted((s * 159, s * 163))
        k.slab(a, b, F + 34, DOOR - 6, 84, 1084, "black")  # the pane slides before it
    for a, b in ((-W + 13, 0), (0, W - 13)):
        k.slab(a, b, F, DOOR, 1500, 1522, "alu")
        k.slab(a, b, F, DOOR, 62, 84, "alu")
    k.slab(-W + 22, W - 22, F + 20, DOOR, 1488, 1500, "black")
    k.slab(-159, 159, DOOR - 18, DOOR - 4, 84, 92, "steel")
    for z in (300, 900, 1400):  # latch side
        k.slab(-W + 4, -W + 22, DOOR, DOOR + 5, z, z + 44, "steel")
    k.show("chart_d", 60, 22, 250, DOOR - 1.5, 420, BACK)
    pane = k.pane("door_glass", -159, 159, 92, 1080, DOOR - 16, DOOR - 11, glass)
    return [mark(o, f"door_front_{n}") for o in (k.out("front_door"), pane)]


def window(k, glass, n):
    """Power window: the pane and the coloured bar at its foot, which carries the type plate. It slides down behind the grey panels."""
    k.slab(-170, 170, F + 2, F + 15, 1083, 1173, "blue", 2)
    k.show("plate3420", 92, 18.2, 103, F + 1.6, 1120)
    k.slab(-150, 150, F + 15, F + 28, 1096, 1112, "steel")
    k.slab(-W + 26, W - 26, F + 25, F + 33, 1486, 1492, "rubber")
    pane = k.pane("window_glass", -W + 25, W - 25, 1090, 1488, F + 27, F + 31, glass)
    return [mark(o, f"door_window_{n}") for o in (k.out("window"), pane)]


def rear_door(k, n):
    """Off-white rear cover, lined with strips of brown foam."""
    k.slab(-W + 1, W - 1, B - 6, B, 66, 1499, "white")
    for a, b in ((-W + 1, -W + 5), (W - 5, W - 1)):
        k.slab(a, b, B - 34, B - 6, 66, 1499, "white")
    for z in (66, 1495):
        k.slab(-W + 5, W - 5, B - 34, B - 6, z, z + 4, "white")
    for i in range(4):
        x = -W + 40 + 172 * i
        k.slab(x, x + 142, B - 24, B - 6, 110, 1450, "foam")
    for z in (330, 1240):
        k.slab(W - 42, W - 12, B - 37, B - 26, z, z + 40, "steel")
    return [mark(k.out("rear_door"), f"door_rear_{n}")]


def panel(k, n):
    """Operator's panel on the top: a bent off-white face before a charcoal box. Returns [body], [lamp objects]."""
    back = [(-225, 1524), (-10, 1524), (-10, 1672), (-117, 1698), (-225, 1698)]
    k.ex([(y, z) for y, z in back], -200, 200, "charcoal")
    crease, up, low = (-233, 1625), (-249, TOP), (-252, 1559)
    face = [low, (low[0] + 9, low[1]), (crease[0] + 8, crease[1]), (up[0] + 9, up[1]), up, crease]
    k.ex(face, -214, 214, "white")
    lamps = []
    for i, name in enumerate(art.LAMPS):
        q = k.new()
        facet(q, crease, up)
        q.slab(LAMP_X[i] - 13, LAMP_X[i] + 13, 15.5, 36.5, 0.3, 2.6, "tile")
        q.label(f"lamp_{name}", 26, 21, LAMP_X[i], 26, 2.7)
        lamps.append(mark(q.out(f"lamp_{name}"), f"lamp_{name}_{n}"))
    size = facet(k, crease, up)
    k.label(f"upper_{n}", 428, size, 0, size / 2, 0.25)
    size = facet(k, low, crease)
    for i in range(6):
        k.slab(
            LAMP_X[i] - 13,
            LAMP_X[i] + 13,
            size - 32,
            size - 13,
            0,
            5.5,
            ("keyblue", "keygreen", "keyblue", "keyblue", "keywhite", "keywhite")[i],
            0.8,
        )
        if i < 4:
            k.label(f"key_{i}", 24.2, 17.2, LAMP_X[i], size - 22.5, 5.6)
    k.home()
    return [k.out("panel")], lamps


def facet(k, a, b):
    """Stand on the sloping face between two points (y, z); returns its height."""
    k.on((0, a[0], a[1]), (1, 0, 0), (0, b[0] - a[0], b[1] - a[1]))
    return ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5
