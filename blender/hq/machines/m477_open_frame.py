"""Frame of the opened M477fdw, and the closed model's own objects shared out among the parts that carry them.
Places as in m477_case.py; sources and estimates: m477.sources.md, "Inside".
"""

import geo
import pipeline as pl
from machines import m477_case as case
from machines.ibm5160_boards import Kit
from machines.m477_case import block
from machines.m477_open_boards import back_sheet, ob, path
from machines.m477_open_units import DRUMS, bar, gear, run

FRAME = {"neck", "floor", "foot", "strip", "power", "powerbase", "d_power"}
BAY = {"bayface", "shelf", "recess", "slot", "pillar"}  # ceiling of the output bay: the scanner's underside
TOP = {"deck", "columnL", "columnR", "outtray", "dot", "rearplate", "usb", "usbback", "usbt", "d_nfc", "d_line"}  # fmt: skip
PANEL = {"arm", "armgap", "face", "panelback", "hair", "neck", "panel_edge", "d_back", "d_home", "d_help"}
# holes of the left cover and the sockets in them: hole x0, x1, z0, z1, socket x0, x1, z0, z1
SOCKETS = ((-189.3, -180.6, 248.4, 265.2, -188.3, -181.7, 249.4, 264.2), (-192.3, -180.4, 230.8, 244.8, -191.8, -181.0, 232.2, 243.4),
           (-195.7, -180.0, 210.0, 226.0, -195.3, -180.5, 210.4, 225.6), (-191.7, -159.4, 304.2, 319.4, -186.9, -162.3, 304.4, 318.2))  # fmt: skip
LX, RX = -166.5, 139.0  # side plates


def shade(m, pts):
    """One dark face behind an opening, seen from outside only; its corners run anticlockwise as seen from there."""
    import bpy

    me = bpy.data.meshes.new("shade")
    me.from_pydata(pts, [], [range(len(pts))])
    me.materials.append(m["shade"])
    o = bpy.data.objects.new("shade", me)
    bpy.context.collection.objects.link(o)
    return o


def shade_material():
    m = pl.material("m477_shade", "#08080a", 0.95)
    m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.2
    m.use_backface_culling, m.blend_method = True, "BLEND"
    return m


def side(m, x, y0, y1, z0, z1, right):
    q = [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)]
    return shade(m, q if right else q[::-1])


def rear(m, y, x0, x1, z0, z1):
    return shade(m, [(x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1)])


def shades(m):
    """The closed model fills its slots and joints with black; here each part brings its own one-sided piece."""
    yb = case.YB
    left = [
        side(m, -206.4, -188.5, -162.5, 211, 237, False),
        side(m, -203.9, -120, -114, 258, 328, False),
        rear(m, yb - 4.6, case.DX0 - 3, case.DX0 + 0.8, 11, 301),
    ]
    for (
        x0,
        x1,
        z0,
        z1,
        a0,
        a1,
        c0,
        c1,
    ) in SOCKETS:  # dark strips between a hole and the socket in it; the cover slides off over them
        y = yb - 16.4
        left += [
            rear(m, y, x0 - 2, x1 + 2, z0 - 2, c0),
            rear(m, y, x0 - 2, x1 + 2, c1, z1 + 2),
            rear(m, y, x0 - 2, a0, c0, c1),
            rear(m, y, a1, x1 + 2, c0, c1),
        ]
    right = [
        side(m, 200.2, -206.4, -129, 2, 246, True),
        side(m, 203.9, -53, -47, 258, 328, True),
        rear(m, yb - 4.6, case.DX1 - 0.8, case.DX1 + 3, 11, 301),
    ]
    from machines.m477_rear import VENTS

    right += [rear(m, yb - 2.6, min(h) - 4, max(h) + 4, z0 - 3, z1 + 3) for z0, z1, h, _ in VENTS]
    y = case.YL + 1.8
    top = [
        shade(m, [(-190, y, z0), (-172.8, y, z0), (-172.8, y, z1), (-190, y, z1)])
        for z0, z1 in ((311.0, 312.7), (303.5, 305.2))
    ]
    lid = [shade(m, [(-190, -89, 365.2), (-73, -89, 365.2), (-73, 200, 365.2), (-190, 200, 365.2)])]
    return {"cover_left": left, "cover_right": right, "top_cover": top, "panel_scanner_lid": lid}


def box_of(o, at):
    p = [v.co for v in o.data.vertices]
    return [(min(q[i] for q in p) - at[i], max(q[i] for q in p) - at[i]) for i in range(3)]


def sort(shut, at):
    """Closed objects by part: told apart by name and place."""
    out = {n: [] for n in ("frame", "cover_left", "cover_right", "top_cover", "formatter", "fax", "supply", "scanner")}
    for o in shut["system"]:
        n = o.name.split(".")[0]
        (x0, x1), (y0, y1), (z0, z1) = box_of(o, at)
        if n == "shell":
            for part, piece in split(o, at).items():
                out[part].append(piece)
            continue
        if n in FRAME:
            part = "frame"
        elif n in BAY:
            part = "scanner"
        elif n in TOP or y1 < -100 and n in ("pin", "d_usb"):
            part = "top_cover"
        elif n in ("catch", "d_toner", "ioplate", "telplate", "d_net", "d_tel", "d_usb"):
            part = "cover_left"
        elif n in ("bar", "blind"):
            part = "cover_right"
        elif n == "rebate":
            part = "cover_left" if x1 < 0 else "cover_right"
        elif n == "roof":
            part = "top_cover" if x1 - x0 > 200 or y1 < -20 else "cover_left" if x1 < 0 else "cover_right"
        elif x0 > 130 and y0 > 180:
            part = "supply"
        elif x1 < -150 and y0 > 180:
            part = "fax" if z0 > 290 else "formatter"
        else:
            print("[hq] m477 unsorted", n, x0, x1, y0, y1, z0, z1)
            part = "frame"
        out[part].append(o)
    arm = next(o for o in shut["scanner"] if o.name.split(".")[0] == "arm")
    # the panel's arm reaches into the scanner's front wall: a recess of its shape, open below
    for o in shut["scanner"]:
        (x0, x1), (y0, y1), _ = box_of(o, at)
        if o.name.split(".")[0] in PANEL or x0 > -76 or x1 < -210 or y0 > -80 or y1 < -100:
            continue
        t = arm.copy()
        t.data = arm.data.copy()
        arm.users_collection[0].objects.link(t)
        geo.cut(o, [geo.move(t, (0.4, 0.4, 0))])
        way = block(-216, -76.3, -112, -82.4, 322, 341)
        geo.cut(o, [geo.move(way, at)])
    # the bay's ceiling runs into the columns and the rear plate: trimmed, so that it lifts out
    for o in shut["system"]:
        if o.name.split(".")[0] in BAY:
            for v in o.data.vertices:
                v.co.x = min(max(v.co.x, at[0] - 148.6), at[0] + 110.6)
                v.co.y = min(v.co.y, at[1] + 201)
                if o.name.startswith("pillar") and v.co.z - at[2] > 320:  # the two pillars carry the ceiling
                    v.co.z = at[2] + 331.4
    for o in shut["scanner"]:
        out["top_cover" if o.name.split(".")[0] in PANEL else "scanner"].append(o)
    return out


def bay(m, arts):
    """Rear of the output bay, seen once the scanner is off: the dark tray runs on down to the delivery rollers."""
    k = Kit(arts["in"])
    k.at()
    x0, x1 = -148.5, 110.5
    bar(
        k,
        [
            (1, 271),
            (9.4, 271),
            (116, 259),
            (120, 259),
            (120, 296),
            (117, 296),
            (117, 262),
            (9.4, 283.6),
            (9.4, 275),
            (1, 275),
        ],
        x0,
        x1,
        "softblack",
    )
    for i in range(9):  # low ribs that carry the sheet
        x = -126 + i * 26.5
        bar(k, [(10, 283.2), (116, 261.8), (116, 263.4), (10, 284.8)], x - 0.8, x + 0.8, "black")
    bar(k, [(120, 291), (213, 291), (213, 303), (128, 303), (120, 297)], x0, x1, "white")
    for i in range(12):
        k.at(-140 + i * 22, 163, 303).box(1.4, 62, 0.8, "white")
    k.at(0, 116, 292).tube([(2.4, x0), (2.4, x1)], "bright", "x", 10)
    for x in (-106, -62, 24, 68):  # delivery rollers, white idlers beside them
        k.at(x, 116, 292).tube([(6, -9), (6.4, -8.4), (6.4, 8.4), (6, 9)], "rubber", "x", 20)
        k.at(x + 16, 116, 292).tube([(4.4, -4), (4.4, 4)], "white", "x", 14)
    return [ob(k, m, "bay")]


def recess(m):
    """Wall and ceiling of the place in the scanner's housing where the panel's arm goes in."""
    white = m["white"]
    return [
        block(-205, -76, -82.1, -81.1, 331.4, 350.9, white, 0, "armwall"),
        block(-205, -76, -96, -82.1, 350.45, 350.9, white, 0, "armwall"),
    ]


def split(shell, at):
    """The closed model has both side covers and the front bars in one moulding; the real covers come off one by one."""

    def tool(s):
        a, b = (185.9, 152.7) if s < 0 else (179.9, 139.1)
        p = [(s * 300, -300), (s * a, -300), (s * a, 0), (s * b, 0), (s * b, 300), (s * 300, 300)]
        t = geo.prism("c", [(x + at[0], y + at[1]) for x, y in p], "z", -20, 400, None)
        if s < 0:  # the edge under the rear door stays with the strip that sits in it
            geo.cut(t, [block(-167.6, -150, 100, 320, -30, 12)])
        return t

    rest, left = geo.part(shell, tool(-1))
    rest, right = geo.part(rest, tool(1))
    return {"frame": rest, "cover_left": left, "cover_right": right}


def plates(m):
    """Two side plates, the sheet that carries the laser scanner, the pan over the paper tray, front beam."""
    z = 262
    left = [
        (-204, 20),
        (199, 20),
        (199, 292),
        (168, 292),
        (160, 276),
        (138, z),
        (112, 240),
        (60, 236),
        (-150, 222),
        (-204, 214),
    ]
    p = geo.prism("sideplate", left, "x", LX - 1.2, LX, m["steel"])
    holes = [
        ((170, 262), 6),
        ((186, 276), 3),
        ((120, 228), 4),
        ((40, 220), 5),
        ((-20, 216), 3),
        ((-70, 214), 5),
        ((-130, 208), 4),
        ((-170, 40), 5),
        ((-120, 32), 4),
        ((150, 34), 4),
        ((80, 32), 5),
        ((-190, 150), 3),
        ((-190, 190), 3),
    ]
    geo.cut(p, [geo.cylinder("c", r, LX - 4, LX + 3, "x", None, q, 18) for q, r in holes])
    geo.cut(
        p,
        [
            geo.prism("c", geo.rrect(w, h, 3, 2, y, zz), "x", LX - 4, LX + 3, None)
            for y, zz, w, h in ((-46, 206, 30, 10), (86, 212, 26, 12), (-186, 74, 10, 40), (0, 30, 60, 8))
        ],
    )
    out = [p]
    right = [(-204, 20), (199, 20), (199, 118), (136, 118), (136, 262), (60, 262), (60, 240), (-150, 236), (-204, 214)]
    p = geo.prism("sideplate", right, "x", RX, RX + 1.2, m["steel"])
    geo.cut(
        p,
        [
            geo.cylinder("c", r, RX - 3, RX + 4, "x", None, q, 18)
            for q, r in (
                ((-50, 200), 8),
                ((23, 200), 8),
                ((95, 234), 8),
                ((-180, 40), 5),
                ((-110, 60), 4),
                ((-20, 50), 6),
                ((60, 70), 5),
                ((150, 90), 4),
                ((-190, 190), 3),
                ((120, 40), 4),
            )
        ],
    )
    geo.cut(p, [geo.cylinder("c", 30, RX - 3, RX + 4, "x", None, (-160, 192), 36)])
    out.append(p)
    # sheet over the cartridges with its four slots and pressed ribs
    a, b = (116, 205.6), (-196, 181.7)
    dz = (a[1] - b[1]) / (a[0] - b[0])

    def zs(y):
        return a[1] + (y - a[0]) * dz

    s = geo.prism(
        "lasersheet",
        [a, b, (b[0], b[1] - 9), (b[0] + 1.2, b[1] - 9), (b[0] + 1.2, b[1] - 1.2), (a[0], a[1] - 1.2)],
        "x",
        LX,
        RX,
        m["steel"],
    )
    geo.cut(s, [geo.box("c", (236, 9, 20), (-14, y + 4, zs(y) - 10), None, 0) for y in DRUMS.values()])
    geo.cut(
        s,
        [
            geo.cylinder("c", 4, 150, 230, "z", None, q, 16)
            for q in ((-120, 52), (86, 52), (-120, -26), (86, -26), (-60, -180), (30, -180))
        ],
    )
    out.append(s)
    for y in (56, -22, -100):
        q = geo.prism("lasersheet", geo.rrect(200, 16, 7, 4, -14, y), "z", 0, 1.4, m["steel"], 0.6, 1)
        for v in q.data.vertices:
            v.co.z += zs(v.co.y) - 0.3
        out.append(q)
    # pan between belt and paper tray, turned down at the front
    pan = geo.prism(
        "pan", [(-196, 61), (-196, 76), (-194.8, 76), (-194.8, 62.2), (70, 62.2), (70, 61)], "x", LX, RX, m["steel"]
    )
    geo.cut(
        pan, [geo.prism("c", geo.rrect(70, 40, 12, 4, x, y), "z", 50, 72, None) for x in (-92, 64) for y in (-140, -60)]
    )
    out.append(pan)
    out.append(geo.box("beam", (RX - LX, 1.2, 14), ((LX + RX) / 2, 119, 196), m["steel"], 0.3, 1))
    out.append(geo.box("beam", (RX - LX, 1.2, 22), ((LX + RX) / 2, 196, 21), m["steel"], 0.3, 1))
    for x0, x1 in ((LX - 14, LX), (RX, RX + 3)):  # rear posts, folded outwards
        out.append(block(x0, x1, 198, 199.2, 21, 118, m["steel"], 0, "post"))
    out.append(block(LX - 9, LX, 198, 199.2, 118, 290, m["steel"], 0, "post"))
    return out


def inner(m, arts):
    k = Kit(arts["in"])
    # dark mouldings on both sides of the cartridge opening, with the rails of the drawer
    bar(k, [(-206.4, 70), (-203.5, 70), (-203.5, 241), (-206.4, 241)], -180.6, -164.5, "black")
    bar(k, [(-206.4, 70), (-203.5, 70), (-203.5, 241), (-206.4, 241)], 138, 173, "black")
    for x0, x1 in ((-185.4, -180.6), (173, 179.4)):  # gaps below take the arms of the front door
        bar(k, [(-206.4, 172), (-203.5, 172), (-203.5, 241), (-206.4, 241)], x0, x1, "black")
        # on the right it stands just outside the power supply fan
        bar(k, [(-166, 70), (-164, 70), (-164, 172), (-166, 172)], max(x0, 176.6) if x0 > 0 else x0, x1, "black")
    # white cross panel under the top cover, black duct at its right end
    bar(k, [(-206.4, 235), (-198, 235), (-198, 241), (-206.4, 241)], -164.5, 138, "black")
    bar(k, [(-206, 174), (-203.5, 172), (-200, 172), (-200, 235), (-206, 235)], -164.5, 97, "white")
    for x in (-120, -40, 40):
        k.at(x, -206, 204, 0, 0, 90).box(46, 26, 0.7, "white", taper=0.4)
    bar(k.at(), [(-206.4, 171), (-198, 171), (-198, 235), (-206.4, 235)], 97, 138, "black")
    for i in range(5):
        k.at(117, -206.4, 176 + i * 11, 0, 0, 90).box(30, 2, 0.8, "softblack")
    k.at()
    for x0, x1 in ((LX, LX + 2.6), (RX - 2.4, RX)):
        bar(
            k,
            [(-203, run(-203) - 3), (150, run(150) - 3), (150, run(150) + 0.8), (-203, run(-203) + 0.8)],
            x0,
            x1,
            "softblack",
        )
        bar(
            k,
            [(-203, run(-203) + 48), (120, run(120) + 48), (120, run(120) + 54), (-203, run(-203) + 54)],
            x0,
            x1,
            "softblack",
        )
    for key, y in DRUMS.items():  # couplings that turn the drums and the developer rollers
        z = run(y) + 10.7
        k.at(0, y, z).tube([(9.5, RX - 2.6), (9.5, RX - 0.1)], "frost", "x", 24)
        k.at(0, y + 26, z + 12).tube([(6.5, RX - 2.4), (6.5, RX - 0.1)], "frost", "x", 18)
        k.at(LX + 1.2, y + 33, z + 30).box(2.2, 14, 5, "white" if key != "k" else "darkgrey")
    # feed roller of tray 1, pickup rollers of tray 2, registration pair
    k.at(0, -196, 87).tube([(3, LX), (3, RX)], "bright", "x", 12)
    k.at(-14, -196, 87).tube([(10.6, -30), (11, -29), (11, 29), (10.6, 30)], "rubber", "x", 24)
    for x in (-60, 32):
        k.at(x, -196, 87).tube([(9.6, -8), (9.6, 8)], "white", "x", 20)
    k.at(-14, -199, 64).box(290, 10, 9, "black")
    for x0, x1 in ((-158, -74), (46, 130)):  # white covers on both sides of the feed roller
        bar(k.at(), [(-205, 78), (-202, 76), (-190, 76), (-190, 96), (-199, 97), (-205, 90)], x0, x1, "white")
    for y, z, r in ((98, 58, 8), (80, 60, 7.4)):
        k.at(0, y, z).tube([(3, -60), (3, 40)], "bright", "x", 12)
        k.at(-14, y, z).tube([(r - 0.4, -19), (r, -18), (r, 18), (r - 0.4, 19)], "rubber", "x", 22)
    for x in (-38, 10):
        bar(k.at(), [(70, 54), (108, 50), (110, 66), (72, 70)], x - 1.5, x + 1.5, "white")
    k.at(0, 138, 64).tube([(6.4, -140), (6.4, 112)], "rubber", "x", 18)
    k.at(0, 131, 51).tube([(6, -140), (6, 112)], "bright", "x", 18)
    bar(k.at(), [(112, 40), (126, 40), (126, 70), (118, 76), (112, 70)], LX, RX, "black")
    for i in range(14):
        k.at(-140 + i * 19.4, 129, 66).box(1.6, 8, 9, "black")
    gear(k, (138, 64), 11, 121, 126, "frost", 22)
    gear(k, (120, 52), 9, 121, 126, "frost", 18)
    # left side: black guide with the bundle of wires between the two boards, sockets behind the controller
    k.at()
    bar(k, [(-120, 176), (190, 177), (190, 180), (-120, 179)], -178.4, LX - 1.2, "black")
    for i in range(9):
        k.at(-172.8, -112 + i * 36, 179).box(9, 3, 11 if i % 2 else 7, "black")
    k.at()
    for i in range(11):
        c = ("wgrey", "wwhite", "wgrey", "wblack", "wpurple")[i % 5]
        z, x = 181.4 + (i % 4) * 1.7, -170.2 - (i // 4) * 1.7
        k.wire(
            path(
                [
                    (x, 193, z - 14),
                    (x, 188, z - 4),
                    (x, 176, z),
                    (x, 60, z + 0.6),
                    (x, -60, z),
                    (x, -116, z - 2),
                    (x + 1, -150 + i * 2, z - 18),
                    (x + 1, -156 + i * 2, z - 44),
                ],
                3,
            ),
            0.8,
            c,
            5,
        )
    k.at(-171.4, -146, 122).box(8, 26, 14, "black", taper=0.4)  # socket the bundle ends in
    for y, z, w, h in (
        (150, 150, 40, 18),
        (96, 128, 30, 26),
        (40, 140, 44, 16),
        (-14, 118, 36, 24),
        (-66, 130, 30, 20),
        (160, 90, 30, 30),
        (90, 70, 40, 14),
        (10, 70, 50, 14),
    ):
        k.at(LX - 2.8, y, z).box(3.0, w, h, "black" if w != 44 else "white")
    k.at()
    # right side: black duct between the two fans, cable guides, wires that run down to the driver board
    bar(k, [(-202, 106), (-122, 106), (-122, 154), (-202, 154)], RX + 1.2, 150, "softblack")
    k.at(0, -162, 130).tube([(17, 142), (17, 168), (15, 170)], "black", "x", 24)
    k.at()
    bar(k, [(-116, 108), (-96, 108), (-96, 238), (-116, 238)], RX + 1.2, 147, "black")
    for z in (120, 150, 186, 222):
        k.at(150, -106, z).box(7, 22, 3, "black")
    for i in range(6):
        y = -112 + i * 2.2
        k.at().wire(
            path([(149, y, 236), (150, y, 200), (149, y, 150), (150, y + 4, 118), (149, y + 14, 104)], 3),
            0.8,
            ("wwhite", "wgrey")[i % 2],
            5,
        )
    k.at()
    for y in (-172, -186):
        bar(
            k,
            [(y - 5, 90), (y + 5, 90), (y + 5, 206), (y - 5, 206)],
            LX - 8,
            LX - 1.2,
            "black" if y < -180 else "softblack",
        )
    return [ob(k, m, "frame")]


def frame(m, arts):
    return [*plates(m), *inner(m, arts), *back_sheet(m)]


def arms(m, arts):
    """White arms on both sides of the front door; ESTIMATE of their outline."""
    k = Kit(arts["in"])
    k.at()
    for x0, x1 in ((-184.4, -181.6), (174, 176.8)):
        bar(k, [(-208, 78), (-196, 76), (-172, 80), (-170, 92), (-190, 128), (-201, 158), (-208, 160)], x0, x1, "white")
    return [ob(k, m, "doorarm")]


def door_unit(m, arts):
    """Inside of the rear door: transfer roller, black carrier, white and black paper guides."""
    k = Kit(arts["in"])
    bar(
        k,
        [(170, 84), (176, 76), (206, 70), (209, 80), (209, 150), (202, 152), (180, 112), (170, 104)],
        -138,
        110,
        "black",
    )
    k.at(0, 161.6, 95).tube(
        [(3, -146), (3, -136, "foam"), (8, -135.9, "foam"), (8, 107.9), (3, 108), (3, 118)], "bright", "x", 24
    )
    for x in (-143, 115):
        bar(k.at(), [(155, 90), (166, 88), (184, 80), (186, 92), (168, 101), (156, 101)], x - 2.4, x + 2.4, "white")
    for i in range(15):
        x = -132 + i * 16.8
        pts = [(181, 113), (184, 113), (205, 151), (209, 156), (209, 200), (207, 200), (204, 156)]
        bar(k, pts, x - (2.6 if i % 3 else 0.8), x + (2.6 if i % 3 else 0.8), "white" if i % 3 else "black")
    return [ob(k, m, "door")]
