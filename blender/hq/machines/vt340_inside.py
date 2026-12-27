"""Inside of the VT-340: steel frame, logic cage with its wired backplane, supply, boards, and the insides of the keyboard.
Machine frame of vt340_case.py. What a picture shows and what is an ESTIMATE: vt340_layout.py and vt340.sources.md."""

import math

import bits
import geo
import pipeline as pl
from inside import smooth
from machines import vt340_case as c
from machines import vt340_keys as vk
from machines import vt340_layout as lay
from machines.vt100_boards import axial, stand
from machines.vt340_tube import EAR_D, EARS
from machines.vt52_boards import pcb

T = 1.5


def metals(a):
    return {
        **c.materials(a),
        "boards": pl.material("boards", "#ffffff", 0.5, tex=f"{a}/vt340_boards.png"),
        "bits": pl.material("bits", "#ffffff", 0.46, tex=f"{a}/vt340_inside.png"),
        "frame": pl.material("frame", "#c6c6be", 0.5, 0.1),
        "coat": pl.material("coat", "#17181b", 0.36),
        "cone": pl.material("cone", "#cdd0d2", 0.3, 0.45),
        "rimglass": pl.material("rimglass", "#0a0b0c", 0.12),
        "gilt": pl.material("gilt", "#a89d68", 0.4, 0.75),
    }


# --- frame ------------------------------------------------------------------------------------------


def frame(m):
    """Floor rails, holed plates beside the panel, rails to the rear, and the arms that carry the tube."""
    f = m["frame"]
    out = []
    for s in (-1, 1):
        front = [c.on_panel(0, q, -6)[1:] for q in (4.0, 222.0)]
        ob = geo.prism("sideplate", [(53, 22), (128, 22), (112, front[1][1]), front[1], front[0], (53, 114)], "x", s * 188.5, s * 187.0, f)
        holes = [geo.cylinder("s", 12, s * 180, s * 195, "x", None, (y, z), 20) for y, z in ((90, 58), (72, 142), (78, 212), (82, 282))]
        geo.cut(ob, holes, f)
        out.append(ob)
        out.append(geo.box("rail", (10, 446, 10), (s * 183, 282, 22), f, 0.6, 1))
        out.append(geo.box("rail", (10, 394, 10), (s * 183, 308, 323), f, 0.6, 1))
        out.append(geo.box("upright", (10, 10, 291), (s * 183, 500, 32), f, 0.6, 1))
    out.append(geo.box("rail", (356, 9, 9), (0, 500, 324), f, 0.6, 1))
    out.append(geo.box("sill", (356, 8, 8), (0, 57, 22), f, 0.6, 1))
    # arms behind the ears of the tube: short ones at the left plate, long ones across to the right plate
    for sz in (-1, 1):
        q = c.CQ + sz * (EARS[1] - 6)
        for x0, x1 in ((-187, c.CX - EARS[0] + 8), (c.CX + EARS[0] - 13, 187)):
            out.append(c.lean(geo.box("arm", (x1 - x0, 2, 14), ((x0 + x1) / 2, EAR_D + 2.2, q - 7), f, 0.4, 1)))
    out.append(geo.box("videoposts", (6, 8, 8), (-184.6, 215, 300), f, 0.4, 1))
    out.append(geo.box("videoposts", (6, 8, 8), (-184.6, 465, 300), f, 0.4, 1))
    return out


def back_of_panel(m, uv, rects):
    """Behind the lamp plate: lamp holders, brightness control, mains switch and their wires; tube posts at the corners."""
    k = bits.Kit(uv, rects)
    for i, (x, q, _, _) in enumerate(c.LAMPS.values()):
        k.at(x, 0, q).tube([(7.6, 3.4), (7.6, 9), (5.2, 9.2), (5.2, 22), (3, 22.4)], "black", "y", 14)
        for s in (-1, 1):
            k.at().wire(smooth([(x + s * 2, 22, q), (x + s * 2, 27, q - 4), (152 + s + i * 0.6, 30, q - 18), (153 + s + i * 0.6, 27, 20 + i)], 5), 0.8, ("wred", "wblack", "wgreen", "wyellow", "wblue", "wwire")[(i + (s > 0)) % 6], 5)
    x, q = c.KNOB
    k.at(x, 0, q).tube([(6, 3.4), (12, 3.6), (12, 15), (10.5, 16)], "zincs", "y", 20)
    x, q = c.POWER
    k.at(x, 0, q).box(28, 40, 17, "black", y=24, z=-8.5, floor=True)
    for s in (-1, 1):
        k.box(3, 9, 1, "silver", x=s * 7, y=48)
    out = [c.lean(k.make("bits_panel", m["bits"], 50))]
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, q = c.CX + sx * (EARS[0] - 6), c.CQ + sz * (EARS[1] - 6)
            out.append(c.lean(geo.cylinder("post", 4.0, 3.2, EAR_D - 5.2, "y", m["black"], (x, q), 12, 0)))
    return out


# --- logic cage ------------------------------------------------------------------------------------------


def cage(m, br, uv, rects):
    f = m["frame"]
    x0, x1 = lay.CAGE
    y0, z0, z1 = lay.BACKPLANE
    out = []
    for x in (x0, x1):
        ob = geo.box("cageside", (T, 312, z1 - 22), (x, y0 + 156, 22), f, 0)
        geo.cut(ob, [geo.box("s", (9, 34, 12), (x, y, z), None, 0) for y in (140, 200, 260, 320) for z in (44, 68)], f)
        out.append(ob)
    out.append(geo.box("cagetie", (x1 - x0, 12, T), ((x0 + x1) / 2, y0 + 304, z1 - T), f, 0))
    k = bits.Kit(uv, rects)
    for z in lay.LEVELS:
        for x in (x0 + 2.6, x1 - 2.6):
            k.at(x, y0 + 164, z - 5.2).box(3.6, 290, 3.4, "nylonold", floor=True)
        k.at((x0 + x1) / 2, y0 + 7.6, z - 5.4).box(208, 7.4, 9, "canblue", floor=True)
        k.box(200, 0.1, 2.4, "black", y=3.75, z=3.3)
    out.append(k.make("bits_cage", m["bits"]))
    w, h = 222.0, z1 - z0
    plane = pcb(m, br | {"none": br["backplane"]}, "backplane", "none", w, h)
    out += stand([plane], (1, 0, 0), (0, 0, 1), (0, -1, 0), (lay.BOARD_X, y0 + 1.6, z1))
    lead = bits.Kit(uv, rects)
    for i in range(10):  # the bundle that hangs over the wiring in the factory photo
        x = -40 + i * 2.2
        lead.at().wire(smooth([(x, y0 - 0.5, 98), (x + 6, y0 - 9, 92), (x - 20 - i, y0 - 11, 66), (x - 66 - i * 2, y0 - 9, 42), (x - 96 - i * 2, y0 - 0.5, 34)], 5), 0.9, ("wwire", "wgrey", "wyellow", "wwire", "wblue")[i % 5], 5)
    # loom from the backplane along the left rail to the video board, laced: no photo shows its way
    for i, c_ in enumerate(("wred", "wwire", "wyellow", "wgreen", "wblue", "wgrey", "wblack")):
        u, q = (1.5 * math.cos(i * 1.047), 1.5 * math.sin(i * 1.047)) if i < 6 else (0, 0)
        way = [(-164 + i * 2, y0 - 0.3, 98), (-168, y0 - 5 + u, 100 + q), (-180.5 + u, y0 + 1, 104 + q), (-181 + u, 140, 104 + q), (-181 + u, 300, 100 + q), (-181 + u, 478, 104 + q), (-181 + u, 489 + q, 122), (-181 + u, 489 + q, 250)]
        lead.at().wire(smooth(way, 5), 0.85, c_, 5)
    for i in range(9):
        lead.at(-181, 150 + i * 38, 103.4 - 1.6 * math.sin(math.pi * i / 8), 0, 0, 90).tube([(2.6, -0.8), (2.8, 0), (2.6, 0.8)], "lace", "z", 8)
    lead.at(-181, 489, 250).box(8, 12, 22, "nylonold", taper=0.4)
    return [*out, lead.make("bits_cagewires", m["bits"])]


def logic(m, br, uv, rects, i):
    w, h = lay.BOARD
    k = bits.Kit(uv, rects)
    for x, y, n, wd in lay.logic(i):
        k.at(x, -y).dip(n, wd, f"t{n}")
    for x, y in lay.discs(i):
        k.at(x, -y, 2.4).box(5.4, 2.2, 5.0, "terracotta", taper=0.5)
    r = 1.9
    for j in range(8 if i else 5):
        axial(k, 24 + j * 9, -(h - 12), (6.4, r * 0.62, 10.0, f"band{j % 5}", True))
    for j in range(2):
        k.at(150 + j * 16, -(h - 12)).axial(18, 4.2, 24, "canblue")
    for s in (0, 1):  # ejector handles at the rear edge
        k.at(6 + s * (w - 12), -h + 5, 0.1).box(8, 14, 7, "nylonold", taper=0.6)
    ob = pcb(m, br, f"logic{i}", f"logic{i}_under", w, h)
    parts = [ob, k.make(f"bits_logic{i}", m["bits"])]
    return stand(parts, (-1, 0, 0), (0, -1, 0), (0, 0, 1), (lay.BOARD_X + w, lay.BOARD_Y, lay.LEVELS[i]))


# --- supply ------------------------------------------------------------------------------------------------


def supply(m, uv, rects):
    """Mains transformer, three big capacitors, rectifiers and the regulators' heat sink on one plate."""
    x0, x1, y0, y1 = lay.SUPPLY
    f = m["frame"]
    mid = (x0 + x1) / 2
    out = [geo.box("supplyplate", (x1 - x0, y1 - y0, 1.6), (mid, (y0 + y1) / 2, 22.4), f, 0), geo.box("supplylip", (x1 - x0, 1.6, 12), (mid, y1 - 0.8, 22.4), f, 0)]
    k = bits.Kit(uv, rects)
    for x, y in lay.CANS:
        k.at(x, y, 24).tube([(17.6, 0), (17.6, 5), (16.2, 5.2), (16.2, 70), (15, 71.4), (14, 70.6), (13.6, 70.4)], "alucan", "z", 28)
        for s in (-1, 1):
            k.box(5, 5, 4, "silver", x=s * 5, z=70.4)
    for x in (x0 + 24, x0 + 58):  # bridge rectifiers
        k.at(x, 142, 24).box(24, 24, 9, "black", taper=0.6)
        for sx in (-1, 1):
            for sy in (-1, 1):
                k.box(1, 5, 7, "silver", x=sx * 7, y=sy * 7, z=9)
    # transformer: stack of plates, bobbin with windings
    ty = 218.0
    k.at(mid, ty, 24).box(92, 40, 74, "steelgrey", z=1)
    for s in (-1, 1):
        k.quad([(-46 * -s, s * 20.1, 1), (46 * -s, s * 20.1, 1), (46 * -s, s * 20.1, 75), (-46 * -s, s * 20.1, 75)], "lamin")
    k.box(46, 66, 44, "tapey", z=16, taper=0.8, floor=True)
    k.box(50, 34, 1, "bakelite", y=0, z=75.2)
    for i in range(7):
        k.box(3, 6, 5, "silver", x=(i - 3) * 6.6, z=76)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.at(mid + sx * 40, ty + sy * 21.6, 24).box(14, 9, 2, "zincs")
            k.tube([(3.6, 2), (3.6, 5)], "silver", "z", 6)
    # heat sink with two power transistors
    sy = 330.0
    k.at(mid, sy, 24).box(104, 34, 6, "finblack", floor=True)
    for i in range(14):
        k.box(2, 34, 46, "finblack", x=-50 + i * 100 / 13, z=6)
    k.at(mid, sy - 24, 24).box(104, 4, 62, "finblack")
    for s in (-1, 1):
        k.at(mid + s * 26, sy - 26, 62, 0, 0, 90).tube([(13, 0), (13, 1.6), (10, 1.8), (10, 7), (9, 8)], "zincs", "z", 20)
    k.at(x0 + 18, 366, 24).tube([(9, 0), (9, 30), (8, 31)], "canblue", "z", 18)
    k.at(x0 + 40, 366, 24).tube([(9, 0), (9, 30), (8, 31)], "canblue", "z", 18)
    for i, col in enumerate(("wred", "wblack", "wyellow", "wblue")):  # leads tied along the plate
        k.at().wire(smooth([(mid - 10 + i * 6.6, ty, 104), (mid - 14 + i * 6, ty + 10, 107), (x0 + 6 + i * 3, ty + 44, 80), (x0 + 6 + i * 3, sy - 34, 40), (mid - 20 + i * 9, sy - 29, 34)], 5), 1.2, col, 6)
        k.at().wire(smooth([(mid - 24 + i * 7, 142, 40), (mid - 24 + i * 7, 128, 60), (80 + i * 22, 112, 100), (80 + i * 22 + 5, 97, 95)], 5), 1.2, col, 6)
    return [*out, k.make("bits_supply", m["bits"], 45)]


# --- video and deflection board ------------------------------------------------------------------------


def video(m, br, uv, rects):
    w, h = lay.VIDEO
    k = bits.Kit(uv, rects)
    for i in range(4):
        k.at(40 + 34 * i, -24).dip(14, 7.62, "t14")
    # line output transformer: core, coil, high voltage winding
    k.at(218, -118).box(44, 14, 40, "ferrite", z=0.4)
    k.at(218, -118, 20, 0, 0, 90).tube([(17, -13), (19, -12), (19, 12), (17, 13)], "seleniumred", "z", 24)
    for x, y, d, t in ((40, 66, 16, 26), (62, 66, 16, 26), (90, 72, 12, 20), (40, 100, 20, 30), (180, 60, 12, 20), (150, 150, 16, 26), (60, 146, 12, 18), (100, 150, 10, 16)):
        k.at(x, -y).can(d, t, "canblue")
    for x, y in ((120, 104), (166, 106)):  # power transistors on angles of sheet metal
        k.at(x, -y).box(34, 2, 30, "alucan", z=0.3)
        k.at(x, -y - 1.2, 16, 0, 0, 90).tube([(10, 0), (10, 1.4), (7.6, 1.6), (7.6, 6), (7, 6.6)], "zincs", "z", 18)
    for i in range(5):  # presets
        k.at(30 + i * 15, -166).box(10, 5, 10, "bluecap", taper=0.4)
        k.tube([(2.6, 10), (2.6, 11)], "nylonold", "z", 10)
    for i in range(26):
        axial(k, 18 + (i % 13) * 13.6, -(44 if i < 13 else 128), (6.4, 1.2, 10.0, f"band{i * 3 % 5}", True))
    for x, y in ((120, 60), (134, 60), (206, 64), (230, 60), (24, 122)):
        k.at(x, -y).box(9, 4, 9, "terracotta", taper=0.6)
    k.at(250, -40).box(8, 40, 9, "nylonold", taper=0.5)
    k.at(256, -156).box(8, 26, 9, "nylonold", taper=0.5)
    ob = pcb(m, br, "video", "video_under", w, h)
    # x of the drawing runs to the rear, its upper edge is up, parts look into the machine
    x, y, z = lay.VIDEO_AT
    parts = stand([ob, k.make("bits_video", m["bits"], 45)], (0, 1, 0), (0, 0, 1), (1, 0, 0), (x, y, z + h))
    return parts


# --- keyboard --------------------------------------------------------------------------------------------


def key_unit(m, br, uv, rects):
    """Switch board with 73 black switches, rails front and rear, grey combs at the ends. Flat frame of vt340_keys, laid at the end."""
    from machines import vt340_art

    w, h = lay.KEYS
    mid, half = vk.X0 + vk.FRAME / 2, w / 2
    v0 = (7 * vk.U - h) / 2
    board = pcb(m, br, "keyboard", "keyboard", w, h)
    geo.move(board, (mid - half, v0 + h, -22.4))
    k = bits.Kit(uv, rects)
    for key in vt340_art.keys():
        n = 1 if key.w < 100 else 3
        for i in range(n):
            x = vk.X0 + key.x + key.w * (i + 0.5) / n
            k.at(x, -key.y - vk.U / 2, -22.4).box(6.4, 6.4, 6.8, "black", z=10.5)
    # black tiles fill the whole frame, also where no key stands
    k.at(mid, 3.5 * vk.U, -22.4).box(17 * vk.U + 3, 7 * vk.U + 3, 9.7, "black")
    for row in range(7):
        for col in range(17):
            k.at(vk.X0 + (col + 0.5) * vk.U, (row + 0.5) * vk.U, -12.7).box(18.5, 18.5, 0.8, "tile", taper=0.2)
    out = [board, k.make("bits_switches", m["bits"])]
    for v in (v0 + 1.4, v0 + h - 1.4):
        out.append(geo.box("keyrail", (w + 8, 2.0, 15), (mid, v, -21.6), m["gilt"], 0.3, 1))
    combs = bits.Kit(uv, rects)
    for s in (-1, 1):
        for i in range(7):
            combs.at(mid + s * (half + 1.4), (i + 0.5) * vk.U, -21.5).box(3.6, 13, 12, "comb", taper=0.4, floor=True)
    out.append(combs.make("bits_combs", m["bits"]))
    return [vk.lay(o) for o in out]


def key_logic(m, br, uv, rects):
    """Logic board of the keyboard on the floor of the tray: twelve chips, red resistors, the cord's connector."""
    w, h = lay.KEYS
    k = bits.Kit(uv, rects)
    for x, y, n, wd in lay.KEY_CHIPS:
        k.at(x, -y, 0, 90).dip(n, wd, f"t{n}")
    for x, y in lay.KEY_RES:
        axial(k, x, -y, (8.0, 1.7, 13, "redres", True))
    k.at(212, -134).axial(13, 3.4, 18, "zincs")
    k.at(100, -120, 0.4).tube([(4.2, 0), (4.2, 5), (3.6, 5.6)], "silver", "z", 14)
    for i, (x, y) in enumerate(lay.KEY_LEADS):  # cut from the board above, which lifts away
        k.at().wire([(x, -y, 0), (x, -y, 3), (x + 0.5, -y - 1.5, 5.6), (x + (i % 3 - 1) * 0.6, -y - 4.5, 6.4)], 0.65, "black", 5)
    ink = ("wred", "wwire", "wyellow", "wgreen", "wblue", "worange", "wblack")
    for i, c_ in enumerate(ink):  # the laced loom along the edge
        u, q = 0.95 * math.cos(i * 1.047), 0.95 * math.sin(i * 1.047)
        if i == 6:
            u = q = 0
        k.at().wire(smooth([(200 - i, -5, 0), (196, -6 + u, 3 + q), (150, -5 + u, 2.8 + q), (104, -6 + u, 2.8 + q), (92 - i * 7, -7, 2.4), (84 - i * 7.5, -7, 0)], 4), 0.55, c_, 5)
    for i in range(8):
        k.at(190 - i * 12, -5.5, 2.9, 0, 90).tube([(1.75, -0.6), (1.9, 0), (1.75, 0.6)], "lace", "z", 8)
    for x in (6, w - 6):
        for y in (6, h - 6):
            k.at(x, -y, -9.6).tube([(3, 0), (3, 8), (2.6, 12)], "alucan", "z", 8)
    board = pcb(m, br, "keylogic", "keylogic_under", w, h)
    mid, v0 = vk.X0 + vk.FRAME / 2, (7 * vk.U - h) / 2
    n = -vk.COVER - vk.TRAY + 5 + 9.6
    return [vk.lay(geo.move(o, (mid - w / 2, v0 + h, n))) for o in (board, k.make("bits_keylogic", m["bits"]))]


def flat_height():
    """(pivot on the front lower edge of the cover, its height above the table)."""
    p = vk.point(0, vk.VF, -vk.COVER)
    return p, p[2], math.radians(vk.SLOPE)
