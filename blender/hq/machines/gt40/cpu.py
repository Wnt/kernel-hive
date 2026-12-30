"""GT40 processor unit: PDP-11/05 chassis with the KY11-JC "VT40" console in a table-top cabinet.

Same frame as gt40_display: y = 0 is the lower front edge of the display cover, z = 0 the desk. The console's
own section (sheet 191) is (f, z): f mm forward of its mounting plane, z above its lower edge.
"""

import math

import geo
from machines.gt40 import art as gt40_art
from machines.gt40 import live
from machines.gt40.display import bare, corners, head
from parts import mark, wide

BASE = 45.1  # underside of the console
HALF = 241.3  # half its width: 19 in
REAR = 546.0  # 590.6 behind the nose of the switches
BODY = (432.0, 433.0)  # chassis: width, depth of its rear panel
SIDE = 250.8
LOW, KICK = 33.6, 4.0  # underside of the light strip and the sides; lower edge of the kick panel (front photo)


def P(f, z):
    return -f, BASE + z


def cx(px):
    """Pixels of the console front (sheet 191, 0.1944 mm each) -> x."""
    return (px - 1279) * 0.1944


def cz(py):
    return BASE + 86.7 - (py - 46) * 0.1944


def face(z):
    """y of the recessed black panel at desk height z."""
    return -(31.1 - (z - BASE - 31.8) * 0.1667)


TILT = ((1, 0, 0), (0, 0.1644, 0.9864))
CELL = gt40_art.PITCH * 0.995
BANKS = [(cx(227) + (i + 0.5) * CELL) for i in range(16)] + [cx(1438) + (i + 0.5) * 13.72 for i in range(5)] + [cx(1899)]
LOCK = (cx(2317), cz(255))


def console(m, arts):
    prof = [(22, 86.9), (30.6, 86.5), (32.4, 84.6), (35, 67.9), (31.2, 28.8), (37.0, 27.6), (45.2, 22.9), (45.4, 21.8), (44.2, 20.6), (28.9, 18.9), (22, 18.9)]
    body = geo.prism("console", [P(*p) for p in prof], "x", -HALF, HALF, m["case"])
    geo.bevel(body, 0.8, 2, 35)

    def ring(w, z0, z1, r, y):
        return [geo.Vector((x, y(z), z)) for x, z in geo.rrect(w, z1 - z0, r, 5, 0.4, (z0 + z1) / 2)]

    z0, z1 = BASE + 28.2, BASE + 67.6
    cutter = geo.loft("s", [ring(474.5, z0, z1, 8, lambda z: -70), ring(474.5, z0, z1, 8, lambda z: -34.6 + (BASE + 67.9 - z) * 0.0945),
                            ring(468.9, BASE + 30.0, BASE + 60.2, 7.2, lambda z: face(z) - 0.2), ring(468.9, BASE + 30.0, BASE + 60.2, 7.2, lambda z: -23.0)], None)  # fmt: skip
    geo.cut(body, [cutter])
    out = [body]
    # black panel at the bottom of the recess
    pts = geo.rrect(469.7, 31.0, 7.6, 5, 0.4, BASE + 45.1)
    out.append(geo.loft("bpanel", [[geo.Vector((x, face(z) + d, z)) for x, z in pts] for d in (0, 1.6)], m["panel"]))
    back = [(0, 86.9), (23, 86.9), (23, 84.4), (0, 84.4)]
    out.append(geo.prism("ctop", [P(*p) for p in back], "x", -HALF, HALF, m["case"]))
    for s in (-1, 1):
        end = [(0, 86.9), (23, 86.9), (23, 19), (0, 19)]
        a = s * HALF
        out.append(geo.prism("cend", [P(*p) for p in end], "x", min(a, a - s * 2.5), max(a, a - s * 2.5), m["case"]))
    low = [(0, 0.2), (21, 0.2), (26.8, 2.4), (28.4, 18.7), (25, 18.7), (23.8, 5), (20, 2.8), (0, 2.8)]
    out.append(geo.prism("cband", [P(*p) for p in low], "x", -HALF, HALF, m["black"]))
    out += switches(m, body)
    out += prints(m, arts)
    return out


def switches(m, body):
    """22 rocking paddles in three banks, each standing in a slot of the light ledge."""
    slots = ((BANKS[0], BANKS[15], CELL), (BANKS[16], BANKS[20], 13.72), (BANKS[21], BANKS[21], 13.0))
    for a, b, w in slots:
        geo.cut(body, [geo.box("s", (b - a + w + 0.4, 30, 14), ((a + b) / 2, -44.5, BASE + 17.5), None, 0)], m["gap"])
        body.name = "console"
    out = [geo.box("swback", (2 * HALF - 8, 1.2, 14), (0, -28.6, BASE + 17.2), m["gap"], 0)]
    for i, x in enumerate(BANKS):
        w = (CELL if i < 16 else 13.72 if i < 21 else 13.0) - 1.1
        pad = [P(*p) for p in ((29.2, 29.4), (31.4, 30.0), (37.2, 28.0), (45.8, 22.9), (46.0, 21.8), (44.6, 20.6), (31.0, 18.9), (29.2, 19.4))]
        # narrower toward the lower end, so that a dark wedge shows between two of them
        thin = (1, 1, 1, 0.84, 0.82, 0.82, 0.92, 1)
        ob = geo.loft("paddle", [[geo.Vector((x + s * w / 2 * k, *p)) for p, k in zip(pad, thin, strict=True)] for s in (-1, 1)], m["sw"])
        geo.bevel(ob, 0.45, 1, 25)
        out.append(ob)
    return out


def prints(m, arts):
    def on(name, h, x, z, off=0.25):
        return mark(m, arts, name, h, (x, face(z) - off, z), *TILT)

    w, h = gt40_art.GRID
    top = cz(240) + 4.4
    out = [on("grid", h, cx(227) + w / 2 - 0.4, top - h / 2)]
    out.append(on("funcs", 9.6, (BANKS[16] + BANKS[20]) / 2, cz(286) - 4.8))
    out.append(on("dep", 9.6, BANKS[21], cz(286) - 4.8))
    out.append(on("run", 2.2, BANKS[20], cz(196) - 7))
    z = cz(222) - 6
    out += live.spot("lamp_run", BANKS[20], face(z) - 0.1, z, TILT, m["panel"])
    z = top - gt40_art.WINDOW
    for i, name in enumerate(live.BITS):
        out += live.spot(name, BANKS[15 - i], face(z) - 0.4, z, TILT, m["window"])
    a = arts["gt40"][1]
    out.append(on("gt40", 24.0 / a, cx(1866) + 14.5, cz(203) - 6.6))
    lw, lh = gt40_art.LOCK
    out.append(on("lock", lh, LOCK[0] - 7.9 - lw / 2 - 1.0, LOCK[1]))
    out.append(geo.cylinder("lock", 7.6, face(LOCK[1]) - 2.4, face(LOCK[1]) + 1, "y", m["steel"], LOCK, 22, 0.8))
    out.append(geo.cylinder("lock", 5.0, face(LOCK[1]) - 3.2, face(LOCK[1]) - 1, "y", m["steel"], LOCK, 20, 0.5))
    # masthead on the sloping upper edge
    w, h = gt40_art.LABEL
    z = cz(95)
    y = -(32.4 + (84.6 - (z - BASE)) * 0.1557) - 0.15
    out.append(mark(m, arts, "masthead", h, (37.5 - HALF + w / 2, y, z + 1.0), (1, 0, 0), (0, 0.1538, 0.9881)))
    return out + key(m)


def key(m):
    """The key in the lock, turned to POWER (level with the mark), as a flat bow with a hole."""
    x, z = LOCK
    y = face(z) - 3
    n = 32
    out = [geo.box("blade", (2.0, 14, 5.4), (x, y - 6, z - 2.7), m["steel"], 0.4, 1)]
    bow = [geo.Vector((x, y - 21 + 10.5 * math.cos(2 * math.pi * i / n), z + 9.5 * math.sin(2 * math.pi * i / n))) for i in range(n)]
    hole = [geo.Vector((x, y - 25 + 2.6 * math.cos(2 * math.pi * i / n), z + 2.6 * math.sin(2 * math.pi * i / n))) for i in range(n)]
    d = geo.Vector((1.0, 0, 0))
    out.append(geo.loft("bow", [[p - d for p in bow], [p + d for p in bow], [p + d for p in hole], [p - d for p in hole]], m["steel"], closed=True))
    # its twin on a split ring, hanging in front of the ledge as in the photo
    hx, hy, hz = x, y - 26.5, z - 5.5
    ring = [(hx, hy + 6.0 * math.cos(2 * math.pi * i / 12), hz - 4 + 9.5 * math.sin(2 * math.pi * i / 12)) for i in range(13)]
    out.append(geo.tube("keyring", ring, 0.6, m["steel"], 5, 2))
    # its dark tag is a long oval, 16 x 29, with a hole; the marks stamped on it cannot be read and are left out
    kx, kz = x - 2, hz - 25.0
    turn = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
    skin = [[geo.Vector((kx + a * c, hy + d, kz + up + b * q)) for c, q in turn] for a, b, up, d in ((8, 14.5, 0, -0.9), (8, 14.5, 0, 0.9), (2.4, 2.4, 10.4, 0.9), (2.4, 2.4, 10.4, -0.9))]
    out.append(geo.loft("spare", skin, m["bake"], closed=True))
    out.append(geo.box("spare", (5.4, 1.7, 9), (kx, hy, kz - 22), m["steel"], 0.3, 1))
    return out


# --- cabinet ---------------------------------------------------------------------------------------------


def kick_outline(seg):
    """Front view of the kick panel: slanted ends and wide lower bends."""
    return corners([(-247, LOW, 0), (247, LOW, 0), (232, KICK, 22), (-232, KICK, 22)], seg)


def side(m, s):
    """One side panel with the rails of its rear edge."""
    x = s * (SIDE - 1.5)
    prof = [(-33, LOW), (-33, 118), (-27, 132.4), (REAR, 132.4), (REAR, LOW)]
    ob = geo.prism("side", prof, "x", x - 1.5, x + 1.5, m["case"])
    geo.bevel(ob, 1.0, 2)
    out = [ob]
    q = s * (SIDE - 3)
    # dark return of the front edge: the joint beside the console
    out.append(geo.box("return", (6.4, 15, 96.4), (s * (HALF + 2.9), -18.5, LOW + 0.8), m["gap"], 0))
    # extruded rails, open towards the rear: one near the top, one that carries the lower edge
    for z, w, h in ((98, 26, 15), (43, 24, 13)):
        out.append(geo.box("railu", (w, 460, 3), (q - s * w / 2, REAR - 232, z), m["case"], 0.6, 1))
        out.append(geo.box("railu", (3, 460, h), (q - s * (w - 1.5), REAR - 232, z - h + 2), m["case"], 0.6, 1))
        out.append(geo.box("railu", (3, 460, h), (q - s * (w - 11), REAR - 232, z - h + 2), m["case"], 0.6, 1))
    # the lower rail follows the slant of the skirt; its light end shows at the rear
    out.append(geo.prism("raill", [(q - s * 4, 33.6), (q - s * 9, 33.6), (q - s * 27, 7), (q - s * 19, 7), (q - s * 19, 9.5), (q - s * 22, 9.5)], "y", 80, REAR - 2, m["case"]))
    bend = [(x, z) for x, z in kick_outline(4) if x > 0]  # the same bend as the kick panel's end
    skirt = [(s * (x + 0.4), z) for x, z in bend] + [(s * (x - 3), z + 1.5) for x, z in reversed(bend)]
    out.append(geo.prism("skirt", skirt, "y", -26, REAR - 6, m["ochre"]))
    return out


def cabinet(m):
    """Front strip and kick panel, floor, top sheet and feet."""
    lip = [(-13, LOW), (-34.4, LOW), (-35.6, LOW + 1.0), (-35.6, LOW + 4.6), (-34.6, LOW + 5.8), (-15, LOW + 10.6), (-13, LOW + 10.6)]  # slopes to the front
    out = [geo.prism("strip", lip, "x", 3.2 - SIDE, SIDE - 3.2, m["case"])]
    ob = geo.prism("kick", kick_outline(7), "y", -30, -18, m["ochre"])
    geo.bevel(ob, 1.5, 2)
    out.append(ob)
    out.append(geo.box("bracket", (400, 22, 2.4), (0, -9.5, 6), m["black"], 0))  # carries strip and kick panel on the chassis
    for s in (-1, 1):
        out.append(geo.box("bracket", (24, 22, 28), (s * 190, -9.5, 6), m["black"], 0))
    out.append(geo.box("topsheet", (2 * SIDE - 6.4, 529, 1.2), (0, 264.5, 130.8), m["case"], 0))
    for s in (-1, 1):
        for y in (20, 410):
            out.append(geo.box("foot", (26, 26, 2.2), (s * 180, y, 0), m["dark"], 0.5, 1))
    return out


def rx(px):
    """Pixels of the rear view (sheet 80, 0.48 mm each), seen from behind."""
    return -(px - 875) * 0.48


def rz(py):
    return 2 + (535 - py) * 0.48


BACK = ((-1, 0, 0), (0, 0, 1))
CORD, SLOT = (740, 385), (1191, 371)  # places in the rear photo, counted from the screws, which photo and sheet share


def chassis(m, arts):
    w, yb = BODY
    out = [geo.box("floor", (w, yb, 1.4), (0, yb / 2, 2.0), m["black"], 0),
           geo.box("roof", (w, yb, 1.2), (0, yb / 2, 128.4), m["black"], 0)]  # fmt: skip
    for s in (-1, 1):  # corner posts; the card cage is open at the sides
        for y in (6, yb - 8):
            out.append(geo.box("post", (14, 12, 125), (s * (w / 2 - 7), y, 3.2), m["black"], 0))
    out.append(geo.box("cfront", (w, 1.4, 125), (0, -0.2, 3.2), m["black"], 0))
    back = geo.box("back", (w, 1.4, 125.6), (0, yb, 2.8), m["black"], 0)
    tools = []
    for i, (a, b) in enumerate(((485, 520), (527, 577), (585, 635), (643, 692))):
        for j in range(12):
            y = 289 + j * 19.4
            if i == 0 and j > 8:
                continue
            tools.append(geo.box("s", ((b - a) * 0.48, 8, 4.4), ((rx(a) + rx(b)) / 2, yb, rz(y) - 2.2), None, 0))
    geo.cut(back, tools)
    fx, fz = rx(993), rz(405)
    geo.cut(back, [geo.cylinder("s", 53.5, yb - 6, yb + 6, "y", None, (fx, fz), 40)])
    sx, sz = rx(SLOT[0]), rz(SLOT[1])
    geo.cut(back, [geo.box("s", (84, 8, 29), (sx, yb, sz - 8.6), None, 0)])
    out.append(back)
    # fan guard: light behind the punched holes, the ring of the fan dark (rear photo); drawn
    y = yb + 0.7
    out.append(mark(m, arts, "fan", 110, (fx, y + 0.3, fz), *BACK))
    out.append(geo.box("louvback", (110, 1, 112), ((rx(485) + rx(692)) / 2, yb - 5.5, 6), m["void"], 0))
    out.append(geo.box("slotback", (92, 1, 35), (sx, yb - 9, sz - 11.6), m["void"], 0))
    # AC input box: cord grip, breaker, print
    bx = (rx(697) + rx(815)) / 2
    out.append(geo.box("acbox", (57, 3, 76), (bx, yb + 1.5, rz(478)), m["black"], 0.8, 1))
    out.append(wide(m, arts, "power", 37, (53, yb + 3.15, 90), *BACK))
    cxx, czz = rx(CORD[0]), rz(CORD[1])
    out.append(geo.cylinder("grip", 8.5, yb + 2, yb + 11, "y", m["dark"], (cxx, czz), 18, 1.2))
    z = rz(438)
    out.append(geo.cylinder("breaker", 7.8, yb + 2, yb + 5, "y", m["hood"], (cxx, z), 20))
    out.append(geo.cylinder("breaker", 5.4, yb + 4, yb + 12, "y", m["tag"], (cxx, z), 18, 1.0))
    # clamp bar and the small serial connector under it
    out.append(geo.box("bar", (rx(735) - rx(865), 5, 3), ((rx(735) + rx(865)) / 2, yb + 3, rz(505)), m["steel"], 0.5, 1))
    out.append(geo.box("p4", (40, 8, 7), (rx(790), yb + 5, rz(505) - 7.5), m["dark"], 0.5, 1))
    # cable entry of the card cage: the cables lie on the lip under the opening; the plate is below it
    out.append(geo.box("lip", (88, 9, 1.4), (sx, yb + 5, sz - 10.2), m["steel"], 0.3, 1))
    out.append(mark(m, arts, "plate_11", 17, (sx + 2, yb + 0.95, 45.7), *BACK))
    for u, v in ((800, 296), (800, 420), (855, 292), (855, 512), (880, 470), (1118, 512), (1140, 506), (1118, 290), (1140, 290), (1128, 320), (1268, 320)):
        out += head(m, rx(u), rz(v), yb + 0.7, 3.0)
    fill = geo.box("fill_core", (w - 34, yb - 42, 118), (0, yb / 2 - 10, 5), m["void"], 0)
    return [*out, fill]


BAY = ((-198, 12, 8), (198, 412, 126))


def far(m):
    c = m["case"]
    prof = [P(*p) for p in ((0, 86.9), (31.5, 86.3), (35, 67.9), (27.5, 60), (31, 31), (31, 28), (45, 24.8), (28.6, 19), (26, 0), (0, 0))]
    out = [geo.prism("f", prof, "x", -HALF, HALF, c)]
    for s in (-1, 1):
        out.append(bare(geo.box("f", (5, REAR + 33, 98.8), (s * (SIDE - 2.5), (REAR - 33) / 2, LOW), c, 0), (0, 0, -1), (0, 0, 1)))
        q = s * (SIDE - 4)
        out.append(geo.prism("f", [(q, LOW), (q - s * 4, LOW), (q - s * 21, KICK), (q - s * 17, KICK)], "y", -28, REAR - 4, c))
    out.append(geo.prism("f", [(-247, 42), (247, 42), (247, LOW), (241, 18), (232, 8), (218, KICK), (-218, KICK), (-232, 8), (-241, 18), (-247, LOW)], "y", -33, -10, c))
    out.append(bare(geo.box("f", (2 * SIDE, REAR + 5, 1.2), (0, REAR / 2, 131.6), c, 0), (0, 0, -1), (0, -1, 0)))
    out.append(bare(geo.box("f", (BODY[0], BODY[1], 128), (0, BODY[1] / 2, 2), c, 0), (0, 0, -1), (0, 0, 1), (0, -1, 0)))
    return out
