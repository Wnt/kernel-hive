"""Logic unit of the VIP7801: plastic box in two halves, the board between them, the plug-in character memory.

After figures 3 to 5 of US patent 4 388 671.  Cabinet frame; places in vip7801_layout.py.  Chip places are ESTIMATE.
"""

import bits
import geo
from inside import plate, smooth
from machines import vip7801_layout as lay
from machines.vip7801_inside import underside

HALF, Y0, Y1, Z0, Z1 = lay.ENC
W = 2.4


def rim(name, m, z0, z1, d=0.0):
    """Four walls."""
    a = geo.rrect(2 * (HALF - d), Y1 - Y0, 3, 2, 0, (Y0 + Y1) / 2)
    b = geo.rrect(2 * (HALF - d - W), Y1 - Y0 - 2 * W, 1, 2, 0, (Y0 + Y1) / 2)
    return geo.loft(name, [geo.xy(a, z0), geo.xy(a, z1), geo.xy(b, z1), geo.xy(b, z0)], m, closed=True)


def notch(ob, x0, x1, z0, z1):
    """Opening at the front edge."""
    geo.cut(ob, [geo.box("s", (x1 - x0, 20, z1 - z0), ((x0 + x1) / 2, Y0, z0), None, 0)], ob.data.materials[0])


def slot(x, y, long=40, wide=7):
    """Tool for a cooling slot; all of them run front to rear, as in figures 3 and 5."""
    return geo.prism("s", geo.rrect(wide, long, wide / 2 - 0.05, 2, x, y), "z", 0, 90, None)


def lower(m, uv, rects):
    """Lower half: ribbed floor, snap latch at the rear, slides along the sides, a boss for the one screw."""
    c = m["rear"]
    floor = geo.box("floor", (2 * HALF - 2, Y1 - Y0 - 2, 2.2), (0, (Y0 + Y1) / 2, Z0), c, 0)
    cy = (Y0 + Y1) / 2
    bay = (Y1 - Y0) / 7
    holes = [slot(s * 152, Y0 + (i + 0.5) * bay, 20 if i == 1 else 34, 5) for s in (-1, 1) for i in range(1, 7)]
    geo.cut(floor, holes, c)
    walls = rim("wall", c, Z0, lay.SPLIT - 0.2)
    notch(walls, lay.TONGUE[0] - 7, -32, 12, 40)  # for the connector in the base; and a second opening beside it
    notch(walls, 31, 120, 12, 40)
    out = [floor, walls]
    for i in range(1, 7):  # ribs
        x = -HALF + i * 2 * HALF / 7
        out.append(geo.box("rib", (1.8, Y1 - Y0 - 4, 8), (x, cy, Z0 + 1), c, 0))
        y = Y0 + i * (Y1 - Y0) / 7
        if i != 3 and i != 4:
            out.append(geo.box("rib", (2 * HALF - 4, 1.8, 8), (0, y, Z0 + 1), c, 0))
        else:
            for s in (-1, 1):
                out.append(geo.box("rib", (HALF - 30, 1.8, 8), (s * (HALF + 26) / 2, y, Z0 + 1), c, 0))
    for s in (-1, 1):
        out.append(geo.box("runner", (5.4, 330, 5.0), (s * (HALF + 2.5), cy, 23.8), c, 0.6, 1))
        for i in range(6):  # gussets under the board's edge
            y = Y0 + 34 + i * 58
            out.append(
                geo.prism(
                    "gusset",
                    [
                        (s * (HALF - 1), Z0 + 1),
                        (s * (HALF - 18), Z0 + 1),
                        (s * (HALF - 9), 21.8),
                        (s * (HALF - 1), 21.8),
                    ],
                    "y",
                    y,
                    y + 1.8,
                    c,
                )
            )
    hx, hy = lay.HOLE
    out.append(
        geo.loft(
            "boss",
            [
                geo.xy(geo.rrect(2 * r, 2 * r, r - 0.05, 4, hx, hy), z)
                for r, z in ((13, Z0 + 1), (9, 20), (6, 21), (6, 29), (3, 29), (3, 14))
            ],
            c,
        )
    )
    k = bits.Kit(uv, rects)
    k.at(hx, hy, 14.2).tube([(2.9, 0), (2.9, 0.1)], "black", "z", 10)
    return [*out, k.make("bits_lower", m["bits"])]


def upper(m):
    """Upper half with its cooling slots, the well of the screw and the window over the character memory.

    Slots read off figure 3: one row side by side along the front; five rows across the middle, with short ones round the
    screw; a narrow groove; two columns on the supply's side of it.
    """
    c = m["rear"]
    top = geo.box("top", (2 * HALF, Y1 - Y0, W), (0, (Y0 + Y1) / 2, Z1 - W), c, 0)
    rx, ry = lay.ROM
    hx, hy = lay.HOLE
    cuts = [slot(-171 + i * 20.5, 98, 26 if i in (0, 7) else 40) for i in range(14)]
    for y, middle in ((154, (-34, 31)), (211, (-34, 33)), (268, (-46, 34)), (325, (-44, -4, 37)), (382, (-44, -4, 37))):
        cuts += [slot(x, y) for x in (-163, -123, -83, *middle, 78)]
    cuts += [slot(x, y, 20) for x, y in ((15, 221), (-23, 279), (16, 279))]
    cuts += [slot(x, 98 + i * 57) for x in (141, 162) for i in range(6)]
    cuts.append(geo.box("s", (3.4, 340, 3), (113, Y0 + 165, Z1 - 1.1), None, 0))
    cuts.append(geo.box("s", (20, 46, 30), (rx, ry, 40), None, 0))
    cuts += [geo.box("s", (13, 13, 30), (x, 420, 40), None, 0) for x in lay.SPRINGS]
    cuts.append(geo.prism("s", geo.rrect(26, 26, 12.9, 4, hx, hy), "z", 40, 90, None))
    geo.cut(top, cuts, c)
    walls = rim("wall", c, lay.SPLIT + 0.2, Z1 - 0.4)
    notch(walls, lay.TONGUE[0] - 7, lay.TONGUE[1] + 7, 10, 36)

    def lp(r, z):
        return geo.xy(geo.rrect(2 * r, 2 * r, r - 0.05, 4, hx, hy), z)

    well = geo.loft(
        "well",
        [lp(14, Z1), lp(13, Z1 - 1), lp(8, 33), lp(3.4, 33), lp(3.4, 31), lp(9.6, 31), lp(14, Z1 - W)],
        c,
        closed=True,
    )
    out = [top, walls, well]
    for i in range(4):  # ribs that show from below
        out.append(geo.box("rib", (2 * HALF - 4, 1.8, 6), (0, (126, 296.5, 353.5, 409)[i], Z1 - W - 6), c, 0))
    return out


def rom_cover(m, uv, rects):
    c = m["rear"]
    x, y = lay.ROM
    out = [geo.box("lid", (26, 52, 1.8), (x, y, Z1 + 0.1), c, 0.5, 1)]
    for s in (-1, 1):
        out.append(geo.box("clip", (12, 1.6, 7), (x, y + s * 21.6, Z1 - 6), c, 0))
    return out


def rom(m, uv, rects):
    """Small upright card, front to rear, with two chips and its socket strip."""
    k = bits.Kit(uv, rects)
    x, y = lay.ROM
    k.at(x, y, 28.6, 90).box(40, 9, 8.6, "chip", taper=0.3, floor=True)
    k.at(x - 1.2, y, 37, 90).box(38, 1.5, 21.5, "edgegreen", floor=True)
    for s in (-1, 1):
        k.at(x - 2.0, y + s * 9.2, 48.4, 90, 0, -90).dip(14, 7.62)
    for i in range(12):
        k.at(x - 0.2, y + (i - 5.5) * 3, 38.4, 90).box(1.2, 0.3, 2.4, "solder")
    return [k.make("bits_rom", m["bits"])]


def screw(m, uv, rects):
    k = bits.Kit(uv, rects)
    k.at(*lay.HOLE, 0).tube([(2.6, 15), (2.6, 33.3), (6.8, 33.3), (6.8, 38), (6, 38.8)], "solder", "z", 14)
    k.box(11, 1.3, 0.08, "black", z=38.8)
    return [k.make("bits_logicscrew", m["bits"])]


def board(m, br, uv, rects):
    x0, x1, y0, y1, top = lay.BRD
    pcb = plate(
        m,
        br | {"under": br["edge_green"], "edge": br["edge_green"]},
        "logic",
        "main",
        x0,
        x1,
        y0,
        y1,
        top,
        thick=lay.THICK,
    )
    underside(pcb, br["main_under"], x0, x1, y0, y1)
    hx, hy = lay.HOLE
    geo.cut(pcb, [geo.prism("s", geo.rrect(28, 28, 13.9, 5, hx, hy), "z", 0, 60, None)])
    k = bits.Kit(uv, rects)
    a, b, f = lay.TONGUE
    k.at((a + b) / 2, (f + y0) / 2, top - lay.THICK).box(b - a, y0 - f, lay.THICK, "edgegreen", floor=True)
    for i in range(20):
        for z in (top, top - lay.THICK - 0.06):
            k.at((a + b) / 2 + (i - 9.5) * 4.2, f + 6, z).box(2.6, 11, 0.06, "gold", floor=True)
    for x, y, pins, wide in lay.chips():
        k.at(x, y, top, -90).dip(pins, wide, socket=pins in (24, 28))
    rx, ry = lay.ROM
    k.at(rx, ry, top, 90).box(40, 9, 2.4, "chip")
    for i in range(12):
        k.box(0.7, 0.7, 4.4, "gold", x=(i - 5.5) * 2.9)
    for i in range(13):  # by-pass capacitors between the rows
        k.at(-151 + i * 27.5, 371.5, top).disc(5, 50, 2)
        if i < 5:
            k.at(76 + i * 26, 110.5, top).disc(5, 50, 2)
            k.at(76 + i * 26, 152.5, top).disc(5, 50, 2)
    for i in range(9):
        k.at(-52 + (i % 3) * 12, 100 + (i // 3) * 22, top, 90).axial(6.4, 1.2, 11, "resistor")
    k.at(-108, 296, top).box(11, 5, 13, "crystal", taper=0.6)  # clock crystal
    for x, y in ((-172, 318), (-150, 300), (-60, 280), (170, 82)):
        k.at(x, y, top).can(9, 15, "blue")
    for x, w in ((-21.6, 50), (-74.4, 37), (-127.3, 50)):  # bodies of the three sockets behind the plate
        k.at(x, y1 - 9, top).box(w, 13, 11, "chip", taper=0.3)
        k.box(w - 6, 5, 5, "chip", y=-8)
    for x in (39.8, 68, 95.6):
        k.at(x, y1 - 6, top).box(24, 7, 11, "chip", taper=0.3)
    k.at(142.4, y1 - 6, top).box(16, 7, 11, "crystal", taper=0.3)
    for x in lay.SPRINGS:  # earth springs on the edge of the plate
        k.at().wire(smooth([(x, y1 - 1, 57), (x, 425, 58), (x, 418, 63), (x, 414, 60), (x, 417, 55)], 4), 0.6, "tin", 4)
        k.at(x, 420.6, 60.6).box(9, 9, 0.6, "tin", z=2.6, taper=1, floor=True)
    return [pcb, k.make("bits_logic", m["bits"])]
