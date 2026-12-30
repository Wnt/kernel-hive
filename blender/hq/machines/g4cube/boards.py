"""Boards of the Power Mac G4 Cube as solids. Each is built lying down, in the frame of its picture, then stood up in the core.

Frame of the logic board: x as in the core, y down the core, z to the rear. See `g4cube_layout`.
"""

import geo
from machines.indy import boards as ib
import pipeline as pl
from machines.g4cube import layout as lay
from machines.o2.boards import picture, pin_sink, plate

BACK = ((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1))  # stands upright, parts to the rear
SIDE = ((0, 0, -1, 0), (1, 0, 0, 0), (0, -1, 0, 0), (0, 0, 0, 1))  # stands upright, parts to the left
Z = lay.FACE


def stand(obs, m=BACK):
    for o in obs:
        o.data.transform(geo.Matrix(m))
    return obs


def materials(a):
    m = {"ink": pl.material("cubeink", "#ffffff", 0.5, tex=f"{a}/g4cube_inside.png", shine=f"{a}/g4cube_inside_mr.png")}
    m["print"] = m["ink"]
    m["zinc"] = pl.material("cubezinc", "#d2d3d1", 0.3, 0.8, grain=a, normal=0.03)
    m["satin"] = pl.material("cubesatin", "#c9c6c0", 0.38, 0.75, grain=a, normal=0.02)
    m["black"] = pl.material("cubeblack", "#17181a", 0.5, 0.2, grain=a, normal=0.07)
    m["drive"] = pl.material("cubedrive", "#96a6b0", 0.38, 0.35, grain=a, normal=0.05)
    return m


def cans(k, f):
    for px, py, r in lay.CANS:
        x, y = lay.page(px, py)
        tall = 10 if r > 4 else 6
        k.at(*f.b.place(x, y), f.z)
        k.tube([(r, 1), (r, tall - 1.6), (r * 0.93, tall - 1.2), (r, tall - 0.8), (r, tall - 0.02)], "silver", n=16)
        k.box(2 * r + 0.6, 2 * r + 0.6, 1.2, "chip")
        k.at()
        q, e = r * 0.96, r * 0.7
        pts = [(q, 0), (e, -e), (0, -q), (-e, -e), (-q, 0), (-e, e), (0, q), (e, e)]
        f.quad([(x + a, y + b, tall) for a, b in pts], [(x + a, y + b) for a, b in pts])


def logic_board(m, arts):
    f, u = ib.Face(arts, lay.MAIN, "main"), ib.Face(arts, lay.MAIN, "mainb", True)
    k = f.k
    w, h = lay.MAIN.size
    low = 213.7 - 73
    out = [plate(f, m, u, [(0, 0), (0, h), (19.5, h), (19.5, low), (153.8, low), (153.8, h), (w, h), (w, 0)])]
    f.smalls("g4cube_main")
    x, y, s, lid = lay.CHIP
    f.block(x, y, s, s, 1.6)
    f.block(x, y, lid, lid, 3.6, 0, 0.3)
    f.parts(lay.PARTS)
    cans(k, f)
    for x in lay.DIMMS:
        a, b = lay.DIMM_Z
        for e in (-1, 1):
            k.box(2.6, b - a + 4, 7.6, "slate", x + e * 2.3, -(a + b) / 2, Z)
        k.box(2.2, b - a + 4, 2.4, "black", x, -(a + b) / 2, Z)
        for z, e in ((a, -1), (b, 1)):
            k.box(7.2, 6, 8.4, "slate", x, -z - e * 3.6, Z)
            k.box(4.4, 3.4, 16, "ivory", x, -z - e * 3.4, Z + 4)
            k.box(5.6, 6.4, 3.4, "ivory", x, -z - e * 4.6, Z + 18)
    x, a, b = lay.SLOT
    for e in (-1, 1):
        k.box(3.2, b - a, 8.6, "ivory", x + e * 2.6, -(a + b) / 2, Z)
    k.box(2.2, b - a, 2.6, "black", x, -(a + b) / 2, Z)
    for z in (a, b):
        k.box(8.4, 4, 8.6, "ivory", x, -z, Z)
    x, a, b = lay.INLET
    for e in (-1, 1):
        k.box(3.4, b - a, 6.4, "ivory", x + e * 4.3, -(a + b) / 2, Z)
    k.box(5.4, b - a, 1.6, "header", x, -(a + b) / 2, Z)
    for q in lay.SPRINGS:  # screws that pull the processor to the heat sink
        gold = q == lay.SPRINGS[0]
        x, y = f.b.place(*lay.page(*q))
        k.at(x, y, Z)
        for i in range(4):
            k.tube([(3.4, 0.5 + i * 2), (3.4, 1.2 + i * 2)], "silver", n=12)
        k.tube([(2.6, 0), (2.6, 8.6), (4, 8.6), (4, 9.6), (3, 10.6)], "golden" if gold else "silver", n=14)
        k.tube([(1.5, 10.6), (1.5, 10.65)], "chip", n=6)
        k.at()
    for q in lay.RINGS[:2]:
        ib.screw(k, *f.b.place(*lay.page(*q)), Z)
    x, y = f.b.place(*lay.page(*lay.RINGS[2]))
    k.at(x, y, Z)
    k.tube([(3, 0), (3, 10.6), (1.4, 10.6), (1.4, 9)], "silver", n=6)
    k.at()
    # sockets that show through the bottom plate, and the plugs of the power button and the wireless card
    for x, w, d, c in (
        (-56.7, 16, 12, "tin"),
        (-38, 9, 9, "tin"),
        (-27, 9, 9, "tin"),
        (-10.5, 13, 7, "tin"),
        (6.6, 13, 7, "tin"),
        (28, 12, 10, "header"),
    ):
        k.box(w, 12, d, c, x, -79.4, Z)
    k.box(9, 7, 7, "header", 70, -208, Z)
    k.box(6, 21, 3.6, "header", 30, -144.5, Z)
    # connector of the processor, on the front
    k.box(74, 8, 6.4, "tan", 2, -205, Z - 1.6 - 6.4, floor=True)
    k.box(62, 8, 7, "header", 40, -88, Z - 8.6, floor=True)  # ribbon of the two drives
    return stand([*out, f.make(m)])


def processor(m, arts):
    """Processor board with its two heat spreaders; it rides on the front of the logic board."""
    k = ib.loose(arts)
    w, h = lay.CPU.size
    x0, z0 = 2 - w / 2, 104.0
    a, b = 36.4, 38.0  # its two faces
    k.box(w, h, b - a, "cubemain", 2, -(z0 + h / 2), a, floor=True)
    picture(k, "cpu", (x0, -(z0 + h), b), (w, 0, 0), (0, h, 0), 0.02)
    picture(k, "cpu", (x0 + w, -(z0 + h), a), (-w, 0, 0), (0, h, 0), 0.02)
    for x in (-21, 25):
        k.box(41, 78, 4.4, "spreader", x, -156, 29, floor=True)
        k.box(20, 20, 3, "chip", x, -150, 33.4, floor=True)
    for z in (120, 192):
        k.box(10, 4, 5.6, "alloy", 2, -z, 28.8, floor=True)
    k.box(8, 9, 3, "coppery", 2, -156, 33.4, floor=True)
    for i in range(9):
        k.box(4.3, 7.2, 2.8, "tant", -38 + i * 10, -208, b)
    return stand([k.make("bits", m["print"])])


def ethernet(m, arts):
    """Small upright board of the Ethernet port."""
    k = ib.loose(arts)
    k.box(50, 56, 1.4, "cubemain", -51, -100, 39.6, floor=True)
    for x, z, w, h, t, c in (
        (-52, 100, 12, 12, 1.6, "chip"),
        (-70, 110, 9, 12, 3, "chip"),
        (-70, 88, 13, 12, 5, "header"),
        (-45, 118, 8, 4, 2, "tin"),
        (-40, 86, 5, 8, 2, "chip"),
    ):
        k.box(w, h, t, c, x, -z, 39.6 - t, floor=True)
    for i in range(14):
        k.box(1.6, 0.9, 0.7, ("tan", "chip", "tin")[i % 3], -74 + (i * 5) % 44, -(76 + (i * 11) % 48), 38.9, floor=True)
    for x, z in ((-72, 76), (-30, 76)):
        ib.nut(k, x, -z, 41)
    return stand([k.make("bits", m["print"])])


def memory(m, arts):
    k = ib.loose(arts)
    ln, h = lay.DIMM
    a, foot = sum(lay.DIMM_Z) / 2 - ln / 2, Z + 3
    for x in lay.DIMMS:
        k.box(1.2, ln, h, "cubedimm", x, -(a + ln / 2), foot, floor=True)
        for s in (-1, 1):
            o, u = ((x + 0.6, -(a + ln), foot), (0, ln, 0)) if s > 0 else ((x - 0.6, -a, foot), (0, -ln, 0))
            picture(k, "dimm", o, u, (0, 0, h), 0.02)
            for i in range(8):
                t = 9.4 + i * 13 + (12 if i > 3 else 0)
                y = -(a + ln) + t if s > 0 else -a - t
                k.box(1.1, 10, 22, "chip", x + s * 1.15, y, foot + h - 23.4, floor=True)
                part = ((t - 5) / ln, (h - 23.4) / h, (t + 5) / ln, (h - 1.4) / h)
                picture(k, "dimm", (x + s * 1.7, y - s * 5, foot + h - 23.4), (0, s * 10, 0), (0, 0, 22), 0.02, part)
    return stand([k.make("bits", m["print"])])


def graphics(m, arts):
    """Graphics card on its riser, with the green clip that holds the two together."""
    f, u = ib.Face(arts, lay.GFX, "gfx"), ib.Face(arts, lay.GFX, "gfxb", True)
    k = f.k
    w, h = lay.GFX.size
    gx, gy, z = lay.GFX.at
    out = [f.plate(m, u)]
    f.smalls("g4cube_gfx")
    f.parts(lay.GFX_PARTS)
    x, y, s = lay.GFX_SINK
    k.box(s, s, 3, "header", gx + x, gy - y, z + 1)
    pin_sink(k, gx + x, gy - y, z + 2, s, s, 11, 11, 9, "header", 2, 0.62)
    for i in range(18):  # pins of the lead to the display socket
        for u in (73.3, 75.8):
            k.box(0.6, 0.6, 3, "gold", gx + u, gy - (9.3 + i * 2.69), z - 4.6, floor=True)
    for x, a in ((-3, 44), (38.2, 31)):  # the two sockets for displays stand on the foot of the card
        k.box(a, 6, 9.4, "header", x, gy - 2.6, z)
    # the riser: a board on edge
    rx, z0, ln, t = lay.RISER_X, 81.5, 141.0, 0.8
    foot, tall = Z + 1.8, 38.4
    k.box(1.6, ln, tall, "cubecard", rx, -(z0 + ln / 2), foot, floor=True)
    for s in (-1, 1):
        o, u = ((rx + t, -(z0 + ln), foot), (0, ln, 0)) if s > 0 else ((rx - t, -z0, foot), (0, -ln, 0))
        picture(k, "riser", o, u, (0, 0, tall), 0.03)
    k.box(11, 98, 8.6, "header", rx + 6.4, -171, z - 5, floor=True)  # slot of the card
    k.box(12, 94, 1.4, "cubecard", gx - 5.6, -171, z - 1.5, floor=True)
    for a, b, c in ((82, 92, "chip"), (96, 102, "plug"), (106, 118, "chip")):
        k.box(
            15 if c == "chip" else 7, b - a, 12, c, rx + (8.4 if c == "chip" else 4.4), -(a + b) / 2, z + 1, floor=True
        )
    k.box(9, 9, 2, "jred", rx + 9, -83, z + 13.2)
    for i in range(16):
        k.box(
            1.4, 2.2, 1.6, ("tan", "tin", "chip")[i % 3], rx - 1.4, -(92 + i * 8), foot + 8 + (i * 7) % 24, floor=True
        )
    # green clip
    k.box(12, 76, 6, "clipgreen2", -29, -(120 + 38), z + 4.4, floor=True)
    k.box(8.4, 21, 5, "clipgreen2", -27.6, -(196 + 10.5), z + 4.4, floor=True)
    for a in (127, 188):
        k.box(5, 4, 4, "clipgreen2", -36.6, -a, z + 5, floor=True)
    # steel arm that ties the free corner to the logic board
    for q in ([(55, 211), (62, 211), (62, 219), (55, 219)], [(60, 213), (75, 207), (75, 210.6), (62, 218)]):
        n = k._add([(a, -b, z + 1.2) for a, b in q[::-1]])
        k.poly([n, n + 1, n + 2, n + 3], "alloy")
        n = k._add([(a, -b, z + 0.4) for a, b in q])
        k.poly([n, n + 1, n + 2, n + 3], "alloy")
    k.box(1.2, 9, 14, "alloy", 75, -212, z - 13, floor=True)
    ib.screw(k, 58.7, -215.6, z + 1.2, 2.8, 1.6)
    # lead of the display power, black and white
    from machines.fuel.units import _smooth

    way = [
        (-32, -88, z + 7),
        (-20, -88, z + 7),
        (-11, -90, z + 8),
        (-10, -83, z + 9),
        (-18, -76, z + 9),
        (-34, -76, z + 7),
    ]
    for i, c in enumerate(("black", "white", "black")):
        k.wire(_smooth([(x, y + i * 1.6, v + i * 0.6) for x, y, v in way], 3), 0.8, c, 6)
    return stand([*out, f.make(m)])


def modem(m, arts):
    """56K modem in its black sheet, over the row of sockets."""
    k = ib.loose(arts)
    (w, h), (x, z0), z = lay.MODEM, lay.MODEM_AT, 58.0
    k.box(w, h, 1.4, "modemgreen", x + w / 2, -(z0 + h / 2), z - 1.5, floor=True)
    picture(k, "modem", (x, -(z0 + h), z), (w, 0, 0), (0, h, 0), 0.02)
    k.box(24, 12, 1.4, "chip", x + 36, -(z0 + 36), z)
    picture(
        k,
        "modem",
        (x + 24, -(z0 + 42), z + 1.4),
        (24, 0, 0),
        (0, 12, 0),
        0.02,
        (24 / w, 1 - 42 / h, 48 / w, 1 - 30 / h),
    )
    k.box(16, 5, 4.4, "header", x + 30, -(z0 + 50), z - 6, floor=True)
    for a, b in ((4, 34), (w - 4, 52)):
        ib.screw(k, x + a, -(z0 + b), z, 2.4, 1.6)
    return stand([k.make("bits", m["print"])])


def converter(m, arts):
    """DC-to-DC board: it makes every voltage from the 28 volts of the outside supply."""
    f, u = ib.Face(arts, lay.DC, "dc"), ib.Face(arts, lay.DC, "dcb", True)
    k = f.k
    w, h = lay.DC.size
    ax, ay, z = lay.DC.at
    out = [f.plate(m, u)]
    f.smalls("g4cube_dc")
    f.parts(lay.DC_PARTS)
    u.smalls("g4cube_dcb")
    u.parts(lay.DC_UNDER)

    def at(y, up):
        return y + 0.0, -up

    for y, a in ((68, 88), (66, 142)):  # chokes: grey blocks with a copper band
        x, v = at(y, a)
        k.box(13, 13, 9, "chokecore", x, v, z + 1)
        k.box(5, 14.4, 5, "coppery", x, v, z + 3)
    for y, a in ((71, 156), (71, 167)):
        k.at(*at(y, a), z)
        k.box(10.4, 10.4, 1.2, "chip")
        k.tube([(4.8, 1), (4.8, 8.4), (4.5, 8.8), (4.8, 9.2), (4.8, 9.8), (4, 10)], "silver", n=16)
        k.at()
    k.at(*at(70, 181), z)
    k.tube([(6, 0), (6, 1), (3.4, 1), (3.4, 8), (6, 8), (6, 9)], "chokecore", n=18)
    k.at()
    k.box(3, 11, 11, "polyfuse", *at(57, 178), z)
    k.box(5, 58, 8, "ivory", *at(56.6, 102), z)  # its row of contacts
    k.box(6, 58, 9.4, "ivory", *at(56.2, 102), z - 1.6 - 9.4, floor=True)
    k.box(18, 15, 6, "plug", *at(55, 203), z - 1.6 - 6, floor=True)
    for i in range(4):
        k.box(2, 1.6, 0.4, "silver", *at(64.6, 197 + i * 4), z - 2, floor=True)
    obs = [*out, k.make("bits", m["print"]), u.make(m)]
    return stand(obs, SIDE)
