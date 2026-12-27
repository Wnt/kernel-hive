"""The inside of the SP Switch and of the frame's power unit, after IBM's parts catalogue (assemblies 4, 5 and 61 to 63) and service volume 3. In the
switch x runs from its middle, y from its face inwards, z from the foot of its face. Sources: deepblue.sources.md, "Inside"."""

from machines import deepblue_inlay as plan
from machines import deepblue_layout as lay

Z = 14.0  # top of the boards in the tray
FANS = (-262, -160, -58, 44)  # and the fifth, which comes out
FAN5, SIDE = 146, 74
CARDS = (-262.0, 92.0)  # the two supply cards
PAIR = ("red", "cord")


def slat(s, x0, x1, y0, y1, z0, z1):
    """Bar between two rails, open at the ends that they cover."""
    n = s._add([(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))])
    for i in range(4):
        j = (i + 1) % 4
        s.poly([n + i, n + j, n + 4 + j, n + 4 + i], "zinc2")


def tray(s):
    """Inner chassis that slides out: box with the fans in front, perforated cross rails, rear plate with the places of the cables."""
    s.tray()
    s.block(-280, 280, 2, 700, 4, 5.4, "zinc")
    for x, i in ((-280, 1), (278.6, -1)):
        s.block(x, x + 1.4, 2, 700, 5.4, 60, "zinc")
        a, b = sorted((x + (1.4 if i > 0 else 0), x + (1.4 if i > 0 else 0) + 8 * i))
        s.block(a, b, 236, 696, 58.6, 60, "zinc")
        for y in (260, 400, 540, 670):
            s.rod(0, y, 40, 3, x - 0.8, x + 2.2, "bright", "x", 8)
    s.block(-280, 280, 2.1, 3.4, 5.4, 82, "zinc2")
    for x in (*FANS, FAN5):
        if x != FAN5:
            s.fan(x, 10, 6.5, SIDE, 25)
            s.loom([(x + 70, 36, 14), (x + 64, 46, 10), (x + 50, 54, 9)], PAIR, 1.2, 2.5, per=3)
        for q in (3, 71):  # shock mounts
            for z in (10, 77):
                s.rod(x + q, 0, z, 3.4, 3.4, 9, "black2", "y", 8)
    # front harness along the fans, its plugs and the connector to the supervisor card
    s.loom([(-250, 58, 9), (-120, 60, 9), (0, 60, 9), (120, 60, 9), (214, 58, 9)], ("red", "cord", "yellow", "cord", "white"), 1.3, 2.7, (0, 1, 0), 3, (1, 2, 3))  # fmt: skip
    for x in FANS:
        s.block(x + 42, x + 56, 50, 58, 5.4, 15, "white")
    s.loom([(10, 60, 11), (8, 76, 18), (2, 96, 32), (0, 104, 36)], ("red", "cord", "yellow", "cord", "white"), 1.3, 2.7)
    s.block(-12, 14, 102, 116, 28, 38, "white")
    # breaker and lamp card at the left end
    s.block(-259, -236, 38, 62, 22, 60, "black")
    s.block(-279, -270, 4, 34, 36, 66, "board")
    s.loom([(-246, 62, 34), (-246, 72, 30), (-262, 82, 24), (-268, 130, 14), (-268, 220, 12)], PAIR, 2, 3.8)
    for i, x in enumerate(CARDS):
        old = s.inset(x, 82, Z)
        s.populated("psboard")
        s.screws(*((u, v, 0) for u in (5, 165) for v in (5, 145)))
        for a, b, z in ((66, 158, 0.05),):  # the white outline round the block of fins
            s.block(a - 1, b + 1, 48, 49, 0, z, "white")
        s.m = old
        x1 = -14 if i == 0 else 14
        e = x + (170 if i == 0 else 0)
        s.loom([(x + 24, 144, 26), (x + 24, 130, 34), (e - (30 if i == 0 else -40), 96, 36), (x1 * 3, 90, 30), (x1 * 3, 100, 20)], ("yellow", "cord", "red"), 1.4, 2.8)  # fmt: skip
    old = s.inset(-77, 82, Z)
    s.populated("watchboard")
    s.screws(*((u, v, 0) for u in (5, 149) for v in (5, 145)))
    s.m = old
    # cross rail with holes between the cards and the board
    s.block(-278.6, 278.6, 238, 239.4, 5.4, 12, "zinc2")
    s.block(-278.6, 278.6, 238, 239.4, 28, 34, "zinc2")
    for i in range(29):
        slat(s, -278.6 + i * 19.6, -270 + i * 19.6, 238, 239.4, 12, 28)
    s.block(-278.6, 278.6, 239.4, 247, 33, 34, "zinc2")
    for y in (262, 400, 520, 640):  # posts under the board
        for x in (-258, -90, 90, 258):
            s.rod(x, y, 0, 3, 5.4, Z - 1.7, "steel2", "z", 6)
    # rear plate: 34 places for the cables to the nodes, and the supply connector
    s.block(-280, 280, 698.6, 700, 5.4, 14, "zinc2")
    s.block(-280, 280, 698.6, 700, 46, 60, "zinc2")
    for i in range(36):
        slat(s, -280 + i * 15.4, -274 + i * 15.4, 698.6, 700, 14, 46)
    s.block(244, 268, 690, 703, 22, 40, "dark")
    s.loom([(262, 694, 30), (272, 693, 32), (275.6, 670, 40), (275.6, 420, 44), (275.6, 260, 40), (264, 214, 32), (252, 206, 26)], ("cord",) * 3, 2.2, 4.2, (0, 0, 1), 4, (3,))  # fmt: skip


def tray_fan(s):
    s.tray()
    s.fan(FAN5, 10, 6.5, SIDE, 25)
    s.loom([(216, 36, 14), (210, 46, 10), (196, 54, 9)], PAIR, 1.2, 2.5, per=3)
    s.block(188, 202, 50, 58, 5.4, 15, "white")


def switchboard(s):
    """Board with eight switch chips in a chevron, 34 upright cable connectors along its rear edge, three edge connectors in front."""
    s.tray()
    x, y, w, d = plan.SWITCH
    s.inset(x, y, Z)
    s.populated("switchboard")
    for i in range(34):
        u = 14 + i * 15.4
        s.trough(u, d - 15, 8.4, 27, 25, "black2", "c_dark", 1.2, 0.5)
        for q in (-1, 1):
            s.box(6, 2.4, 28, "steel2", u, d - 15 + q * 14.8, 0)
    s.box(w - 8, 2, 3, "zinc", w / 2, d - 33, 0)
    s.screws(*((u, v, 0) for u in (5, 180, 360, w - 5) for v in (22, 210 if u in (5, w - 5) else 22, d - 40)))


def baffle(s):
    """Folded sheet over the chips that leads the air of the fans across them; six feet."""
    s.tray()
    a, b, c = 300.0, 352.0, 590.0
    for z0, z1, y0, y1 in ((66, 48, a, b), (48, 48, b, c), (48, 62, c, c + 18)):
        for t, flip in ((0, False), (-1.2, True)):
            q = [(-266, y0, z0 + t), (266, y0, z0 + t), (266, y1, z1 + t), (-266, y1, z1 + t)]
            n = s._add(q[::-1] if flip else q)
            s.poly([n, n + 1, n + 2, n + 3], "zinc")
    for x in (-262, 0, 262):
        for y in (372, 576):
            s.block(x - 6, x + 6, y - 5, y + 5, Z + 1, Z + 2.2, "zinc2")
            s.block(x - 6, x + 6, y - 5, y - 3.8, Z + 2.2, 47, "zinc2")
            s.rod(x, y + 1, 0, 2.6, Z + 2.2, Z + 4, "bright", "z", 8)
    for x in (-190, 190):
        s.rod(x, 470, 0, 4, 48, 50, "bright", "z", 10)


# --- the power unit -----------------------------------------------------------------------------------------------------------------
def module(s, front):
    """One of the three power modules; `front` is a sheet with the printed faces."""
    w, h = lay.POWER
    x0, z0 = -w / 2 + 12, lay.POWER_Z + 8
    x1, z1 = x0 + 138, lay.POWER_Z + h - 8
    front.face("left").front(x0, x1, z0, z1, 24, front.bit("power", (12 / w, 8 / h, 150 / w, 1 - 8 / h)))
    s.face("left").sides(x0, x1, 24, 560, z0, z1, "zinc")
    s.quad([(x0 - 0.1, 560, z0), (x0 - 0.1, 24, z0), (x0 - 0.1, 24, z1), (x0 - 0.1, 560, z1)], "side")
    s.quad([(x1 + 0.1, 24, z0), (x1 + 0.1, 560, z0), (x1 + 0.1, 560, z1), (x1 + 0.1, 24, z1)], "side")
    front.handle(x0 + 18, z0 + 70, z1 - 80, 24, 30, 4)
    # round grille of the fan, breaker, a blank label, a thumbscrew at the top and at the bottom
    c = (x0 + 77, z0 + 110)
    s.front(c[0] - 46, c[0] + 46, c[1] - 46, c[1] + 46, 22.6, "grille")
    s.sides(c[0] - 46, c[0] + 46, 22.6, 24, c[1] - 46, c[1] + 46, "zinc2")
    for q in (-1, 1):
        for r in (-1, 1):
            s.rod(c[0] + q * 41, 0, c[1] + r * 41, 2.6, 21, 22.6, "bright", "y", 8)
    for z in (z0 + 13, z1 - 13):
        s.rod(x0 + 69, 0, z, 7, 14, 24, "steel2", "y", 16)
        s.rod(x0 + 69, 0, z, 5.4, 11, 14, "bright", "y", 16)
    s.block(x0 + 84, x0 + 124, 23.4, 24, z0 + 32, z0 + 46, "white")
    s.block(x0 + 92, x0 + 110, 19.5, 24, z0 + 189, z0 + 217, "black2")
    s.block(x0 + 95, x0 + 107, 16, 19.5, z0 + 204, z0 + 212, "grey")
    # rear: blind connector with its guide pins, and the way out of the air
    s.block(x0 + 30, x1 - 30, 560, 584, z0 + 40, z0 + 76, "dark")
    n = s._add([(x1 - 30, 584.1, z0 + 40), (x0 + 30, 584.1, z0 + 40), (x0 + 30, 584.1, z0 + 76), (x1 - 30, 584.1, z0 + 76)])  # fmt: skip
    u0, v0, u1, v1 = s.rects["c_dark"][0]
    s.poly([n, n + 1, n + 2, n + 3], [(u0, v0), (u0, v1), (u1, v1), (u1, v0)])
    for x in (x0 + 18, x1 - 18):
        s.rod(x, 0, z0 + 58, 4, 560, 596, "bright", "y", 10)
    for i in range(3):
        s.block(x0 + 40 + i * 22, x0 + 50 + i * 22, 560, 590, z0 + 110, z0 + 140, "copper")


def bay(s):
    """The empty place of that module: walls, runners, the rear wall with bus bars and the other half of the connector."""
    w, h = lay.POWER
    x0, z0 = -w / 2 + 11, lay.POWER_Z + 7
    s.face("left")
    s.block(x0 + 140, x0 + 141, 25, 800, z0, z0 + h - 14, "zinc2")
    s.block(x0, x0 + 140, 640, 642, z0, z0 + h - 14, "zinc2")
    s.block(x0 + 24, x0 + 116, 610, 640, z0 + 36, z0 + 82, "plug")
    s.block(x0 + 32, x0 + 108, 609.6, 610, z0 + 42, z0 + 76, "void")
    for i in range(3):
        x = x0 + 40 + i * 22
        s.block(x, x + 12, 606, 640, z0 + 100, z0 + 154, "copper")
        for z in (112, 142):
            s.rod(x + 6, 0, z0 + z, 3.4, 603, 606, "bright", "y", 6)
    for z in (z0 + 0.5, z0 + h - 18):
        for x in (x0 + 2, x0 + 126):
            s.block(x, x + 12, 40, 600, z, z + 3, "zinc")


def air_filter(s):
    """Foam in a frame, in front of the power modules."""
    s.face("left")
    s.block(-294, 294, -14, 10, 158, 338, "foam")
    for x0, x1, z0, z1 in ((-301, 301, 153, 162), (-301, 301, 334, 343), (-301, -291, 162, 334), (291, 301, 162, 334)):
        s.block(x0, x1, -16, 12, z0, z1, "black2")
    for x in (-150, 0, 150):
        s.block(x - 2, x + 2, 10, 12, 162, 334, "steel2")
    for z in (205, 250, 295):
        s.block(-291, 291, 10.4, 11.6, z - 1.5, z + 1.5, "steel2")


def plugs(sheet, frame, apart=None):
    """Hoods with thumbscrews on the ends of the leads behind the frame: at the switch adapter and J5 of each node, at the switch and at the power unit."""
    d, top = lay.BACK, lay.SWITCH_Z + 42
    for k, (slot, kind, x, z) in enumerate(lay.nodes(frame)):
        s = sheet("node_cords" if slot == apart else f"cables_{frame}").face(frame, True)
        c = -x + (8 if x > 0 else -8)
        sw, pw = (c - 45, c - 107) if kind == "thin" else (-20, 40)
        side = -1 if x > 0 or kind == "wide" and k % 2 else 1
        s.box(13, 30, 40, "cord2", sw, d - 15, z + 42, None, 2)
        s.box(34, 24, 15, "dark", pw, d - 12, z + 14, None, 2)
        for q in (-1, 1):
            s.rod(sw, 0, z + 62 + q * 24, 2.6, d - 20, d, "bright", "y", 8)
            s.rod(pw + q * 20, 0, z + 21.5, 2.4, d - 18, d, "bright", "y", 8)
        e = side * (18 + 14 * k)
        s.box(9, 26, 40, "cord2", e, 105, top - 20, None, 1.6)
        p = -240 + 19 * (k % 11)
        a, b, h = (10, 14, 11) if slot == apart else (12, 24, 34)  # that one must pass between its neighbours
        s.box(a, b, h, "dark", p, 60 - b / 2, lay.POWER_Z + 60 - h / 2, None, 1.5)
