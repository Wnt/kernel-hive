"""Main board and memory boards of the open Atari TT030 with everything on them. Places: tt030_layout.py; pictures: tt030_inart.py.
ESTIMATE: heights of the parts, what is behind the bodies of the sockets, the solder side."""

import math

import bits
import geo
import pipeline as pl
from machines import tt030_inart as pictures
from machines import tt030_layout as lay
from machines.atarist_board import lead_part, pad

try:
    import bpy
    from mathutils import Matrix, Vector
except ImportError:
    bpy = Matrix = Vector = None

Y, ZT, ZU = lay.Y, lay.ZT, lay.ZU


def seat(k, x, d, turn=0, z=ZT):
    return k.at(x, Y(d), z, turn)


def plate(name, pts, z0, z1, face, m, uv, place, holes=(), under=None):
    """A circuit board: upright outline (x, d), its upper picture placed by `place(x, d)`; the lower one is `under`."""
    ob = geo.prism(name, [(x, Y(d)) for x, d in pts][::-1], "z", z0, z1, m["bits"])
    if holes:
        geo.cut(ob, [geo.cylinder("k", r, z0 - 5, z1 + 5, "z", None, (x, Y(d)), 14) for x, d, r in holes])
    ob.data.materials.clear()
    for q in ("bits", face, under or face):
        ob.data.materials.append(m[q])
    lay_ = pl.layer(ob.data, "art").data
    for f in ob.data.polygons:
        f.use_smooth = False
        f.material_index = 1 if f.normal.z > 0.5 else 2 if f.normal.z < -0.5 else 0
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            lay_[li].uv = place(c.x, Y(c.y)) if f.material_index else uv["pcbedge"]
    return ob


def main(m, uv):
    holes = [(x, d, r) for x, d, r, _ in lay.HOLES] + [(lay.POST[0], lay.POST[1], lay.POST[2] + 1.0)]
    return plate(
        "bits_board",
        lay.OUTLINE,
        ZU,
        ZT,
        "board",
        m,
        uv,
        lambda x, d: ((x - lay.X0) / pictures.W, 1 - d / pictures.H),
        holes,
        "under",
    )


def insulator(m, uv):
    ob = geo.prism(
        "bits_sheet", [(x * 0.99 + 0.04, Y(d * 0.98 + 2.5)) for x, d in lay.OUTLINE][::-1], "z", 7.0, 7.4, m["fibre"]
    )
    holes = [
        (*lay.POST[:2], lay.POST[2] + 1.6),
        *((x, d, 5.4) for x, d in lay.BOARD_SCREWS),
        *((x, lay.REAR - y, 4.6) for x, y in lay.SCREWS if abs(x) < 220),
    ]
    geo.cut(ob, [geo.cylinder("k", r, 0, 20, "z", None, (x, Y(d)), 14) for x, d, r in holes])
    return [ob]


# --- parts ----------------------------------------------------------------------------------------


def square(k, n, pitch, body, label, turn=0, z=0.0, fine=False):
    """Chip with leads on four sides, standing on the place the kit is set to."""
    keep = k.m
    b, out, h, lead = body / 2, 1.7 if fine else 0.75, 3.4 if fine else 4.2, pitch * 0.42
    k.m = keep @ Matrix.Rotation(turn * math.pi / 2, 4, "Z")
    z1 = z + (0.4 if fine else 0.9)
    k.box(body, body, (h - 0.5) / 2, "quad", z=z1, taper=-0.25, floor=True)
    k.box(body + 0.5, body + 0.5, (h - 0.5) / 2, "quad", z=z1 + (h - 0.5) / 2, taper=0.25, top=label)
    k.m = keep
    mid = z1 + h * 0.42
    for s in range(4):
        k.m = keep @ Matrix.Rotation(s * math.pi / 2, 4, "Z")
        for i in range(n):
            a = (i - (n - 1) / 2) * pitch
            q = k._add(
                [
                    (b, a - lead / 2, mid),
                    (b + out * 0.7, a - lead / 2, mid if not fine else mid - 0.8),
                    (b + out, a - lead / 2, z),
                    (b, a + lead / 2, mid),
                    (b + out * 0.7, a + lead / 2, mid if not fine else mid - 0.8),
                    (b + out, a + lead / 2, z),
                ]
            )
            k.poly([q, q + 1, q + 4, q + 3], "pin")
            k.poly([q + 1, q + 2, q + 5, q + 4], "pin")
    k.m = keep


def square_socket(k, n, pitch, body):
    w = body / 2 + 1.5
    for s in range(4):
        keep = k.m
        k.m = keep @ Matrix.Rotation(s * math.pi / 2, 4, "Z")
        k.box(3.2, 2 * w + 6.4, 7.0, "socket", x=w + 1.6, taper=0.25)
        for i in range(n):
            k.box(0.5, pitch * 0.45, 4.6, "pin", x=w - 0.35, y=(i - (n - 1) / 2) * pitch, z=1.4)
        k.m = keep
    k.box(2 * w, 2 * w, 1.0, "socket")


def small(k, w, h, n, label=None, pitch=1.27, tall=2.5):
    """Small outline chip, leads on its two long sides, along x."""
    k.box(w, h, tall, "chip", z=0.2, taper=0.25, top=label)
    for i in range(n // 2):
        for s in (-1, 1):
            k.box(0.5, 0.9, 1.3, "pin", x=(i - (n / 2 - 1) / 2) * pitch, y=s * (h / 2 + 0.4))


def din96(k, x, d, stud=True):
    seat(k, x, d).box(95.0, 6.0, 3.0, "din96", y=-3.4)
    k.box(85.0, 9.4, lay.TTRAM_Z - ZT - 4.0, "din96", taper=0.2)
    top = lay.TTRAM_Z - ZT - 4.0
    for i in range(32):
        for j in range(3):
            pad(k, 1.2, 1.2, "hole", (i - 15.5) * 2.54, (j - 1) * 2.54, top + 0.04)
    if stud:
        for s in (-1, 1):
            seat(k, x + s * 45.4, d).tube(
                [(2.9, 0), (2.9, lay.TTRAM_Z - ZT - 0.05), (1.4, lay.TTRAM_Z - ZT - 0.05)], "brass", "z", 6
            )


def network(k, x, d, z=ZT):
    """White moulded resistor network, 16 legs."""
    seat(k, x, d, 0, z).box(20.6, 7.0, 4.6, "white", z=0.6, top="white", taper=0.2)
    for i in range(8):
        for s in (-1, 1):
            k.box(0.5, 0.35, 1.6, "pin", x=(i - 3.5) * 2.54, y=s * 3.7)


def standing(k, dia, h, col):
    r = dia / 2
    k.tube(
        [(r * 0.9, 0.3), (r, 0.8), (r * 0.93, 1.6), (r, 2.2), (r, h - 0.5), (r * 0.86, h, "captop")],
        col,
        "z",
        10,
        "can_" + col,
    )


def lying(k, x, d, along, ln, dia, col):
    seat(k, x, d, 90 * along, ZT + dia / 2 + 0.3)
    r, h = dia / 2, ln / 2
    k.tube(
        [(r * 0.86, -h, "captop"), (r, -h + 0.5), (r, h - 2.2), (r * 0.93, h - 1.6), (r, h - 1), (r * 0.86, h)],
        col,
        "x",
        12,
        "can_" + col,
    )
    for s in (-1, 1):
        k.wire([(s * h, 0, 0), (s * (h + 3), 0, 0), (s * (h + 3.4), 0, -r - 0.5)], 0.35)


def rear_bodies(k):
    """Black bodies on the board behind the metal shells of the rear sockets, which are the closed machine's own."""
    for x, w in lay.SOCKETS.values():
        n = round((w - 14) / 1.38 / 2)
        k.at(x, 272.0, ZT).box(w - 14, 13.6, 14.4, "din", taper=0.2)
        k.at(x, 277.6, ZT).box(w, 2.4, 13.0, "din")
        for s in (-1, 1):
            k.at(x + s * (w / 2 - 3.4), 270.6, ZT).box(6.4, 11.4, 1.2, "tin")
            k.box(6.4, 1.2, 12.4, "tin", y=5.4)
            k.at(x + s * (w / 2 - 3.4), 275.6, ZT + 6.6, 0, 0, 90).tube([(2.3, 0), (2.3, 2.6)], "solder", "z", 6)
        for i in range(n):
            a = (i - (n - 1) / 2) * 2.76
            k.at().wire([(x + a, 265.6, ZT + 5), (x + a, 263.0, ZT + 4.2), (x + a, 262.4, ZT - 0.2)], 0.35, "gold", 3)
    k.at(101, 269, ZT).box(20.4, 17, 23.0, "din", taper=0.3)
    for x in (-197, -211):
        k.at(x, 270, ZT).box(10.6, 11.6, 13.4, "din", taper=0.3)


def left_bodies(k):
    for y, w, top in ((191.9, 20.4, 30.5), (170.9, 20.4, 30.5), (211.6, 14.4, 25)):
        k.at(-224.6, y, ZT + 0.1).box(34, w, top - ZT, "din", taper=0.3)
        k.at(-206.6, y, ZT).box(1.2, 6.0, 9, "copper")
    k.at(-220.5, 74.8, ZT + 0.1).box(22, 15.6, 16.2, "din", taper=0.2)
    k.at(-226, 226.6, ZT + 0.1).box(13, 12.0, 9.0, "tin", taper=0.2)
    k.at(-235.5, 226.6, 14.4).box(6.4, 3.4, 3.4, "white", floor=True)
    k.at(-215.4, 119.1, 11.6).box(
        18.6, 56.0, 13.0, "black", taper=0.3, floor=True
    )  # cartridge socket with its bent pins
    for i in range(20):
        y = 119.1 + (i - 9.5) * 2.0
        for j, x in enumerate((-202.4, -199.4)):
            k.at().wire(
                [(-206.2, y, 21.5 - 4 * j), (x - 2.0, y, 20.6 - 4 * j), (x, y, 17 - 3 * j), (x, y, ZT - 0.2)],
                0.34,
                "pin",
                3,
            )


def fixed(m, uv, rects):
    """All that stays on the board when the named chips are drawn."""
    k = bits.Kit(uv, rects)
    for ref, x, d, pins, wide, sock, lines in lay.CHIPS:
        seat(k, x, d, 90)
        if sock:
            for s in (-1, 1):
                k.box(3.4, pins * 1.27 + 0.6, 3.6, "socket", x=s * wide / 2)
                for i in range(pins // 2):
                    pad(k, 1.3, 1.4, "pin", s * wide / 2, (i - (pins // 2 - 1) / 2) * 2.54, 3.65)
        else:
            k.dip(pins, wide, "ic_" + ref if lines else None)
    drawn = {r for refs in lay.PARTS.values() for r in refs}
    for ref, x, d, n, pitch, body, sock, lines, turn in lay.SQUARES:
        seat(k, x, d)
        if sock:
            square_socket(k, n, pitch, body)
        if ref not in drawn:
            square(
                k, n, pitch, body, ("sq_funnel1" if ref.startswith("funnel") else "sq_" + ref) if lines else None, turn
            )
    for x, d in lay.SMALL:
        small(seat(k, x, d), 12.8, 7.6, 20)
    for x, d, along, look, ln, r, span in lay.AXIAL:
        lead_part(seat(k, x, d, 90 * along), ln, r, span, look)
    for x, d, ln, look in lay.PACKS:
        seat(k, x, d).box(ln, 2.2, 5.6, look, z=0.9, taper=0.5, floor=True)
        for i in range(round(ln / 2.54)):
            k.box(0.5, 0.3, 1.1, "pin", x=(i - (round(ln / 2.54) - 1) / 2) * 2.54)
    for x, d in lay.WHITE:
        network(k, x, d)
    for x, d, dia, h, col in lay.CANS:
        standing(seat(k, x, d), dia, h, col)
    for c in lay.LYING:
        lying(k, *c)
    for x, d in lay.TRANSISTORS:
        seat(k, x, d).tube([(2.3, 1.6), (2.3, 6.2)], "transistor", "z", 8)
        for q in (-1.3, 1.3):
            k.box(0.5, 0.5, 1.8, "pin", x=q)
    for x, d, w, h, name in lay.METAL:
        seat(k, x, d).box(w, h, 0.7, "steelcan", z=0.3)
        k.box(w - 1.0, h - 1.0, 5.0, "steelcan", z=1.0, taper=0.5, top="y_" + name)
    for x, d in lay.FILTERS:
        seat(k, x, d).box(2.2, 5.6, 6.6, "filter", z=0.8, taper=0.6)
    for x, d in lay.BLOBS:
        seat(k, x, d).box(6.8, 3.4, 6.0, "filter", z=0.8, taper=0.9)
    for x, d in lay.BEADS:
        seat(k, x, d).tube([(0.4, 0), (1.3, 1.0), (1.5, 3), (1.3, 5.4), (0.4, 6.2)], "resistor", "z", 6)
        k.wire([(0, 0, 6), (0, -1.4, 7), (0, -2.6, 6), (0, -2.8, 0)], 0.3, "pin", 3)
    for x, d in lay.DIN96.values():
        din96(k, x, d)
    for x, d, c, r in lay.HEADERS:
        seat(k, x, d).box(c * 2.54, r * 2.54, 2.5, "socket")
        for i in range(r):
            for j in range(c):
                k.box(0.64, 0.64, 8.6, "gold", x=(j - (c - 1) / 2) * 2.54, y=(i - (r - 1) / 2) * 2.54)
    for x, d, c, r in lay.HEADERS:  # plugs of the two ribbons, which stay on the board
        k.at(x, Y(d), ZT + 3.0).box(c * 2.54 + 1.2, r * 2.54 + 5, 9.4, "black", taper=0.3, floor=True)
        k.box(c * 2.54 - 1.5, r * 2.54 + 4, 2.2, "socket", z=9.4)
    x, d, n = lay.POWER
    seat(k, x, d).box(3.0, n * 3.96 + 2, 9.5, "header", x=-3.6)
    k.box(9.0, n * 3.96 + 2, 3.2, "header")
    for i in range(n):
        k.box(1.1, 1.1, 11.0, "pin", y=(i - (n - 1) / 2) * 3.96, x=1.0)
    x, d = lay.SWITCHES
    seat(k, x, d).box(21.6, 9.6, 5.0, "dipblue", z=0.4, top="dip8")
    for i in range(8):
        k.box(1.3, 1.6, 0.9, "white", x=(i - 3.5) * 2.54, y=0.9 if i % 3 else -0.7, z=5.35)
    x, d = lay.BATTERY
    seat(k, x, d).box(56, 16.6, 15.5, "black", taper=0.5)
    k.label("battery", 50, 13, z=15.55)
    seat(k, -8.4, 64.7).box(12.5, 14, 6, "rpack", z=0.6, taper=0.8)  # small red trimmer block
    # screws and washers in the ground rings that stay on the board
    for x, d, r, _ in lay.HOLES:
        if r > 1.85:
            seat(k, x, d).tube([(4.0, 0.02), (4.0, 0.5), (r + 0.4, 0.5)], "tin", "z", 14)
    rear_bodies(k)
    left_bodies(k)
    return k.make("bits_fixed", m["bits"], 65)


def chips(m, uv, rects):
    """{part id: [object]} of the chips a visitor draws from the board."""
    out, by = {}, {q[0]: q for q in lay.SQUARES}
    for part, refs in lay.PARTS.items():
        k = bits.Kit(uv, rects)
        for r in refs:
            _, x, d, n, pitch, body, sock, _, turn = by[r]
            square(seat(k, x, d), n, pitch, body, "sq_" + r, turn, 1.6 if sock else 0.0, pitch < 1)
        out[part] = [k.make("bits_" + part, m["bits"], 65)]
    k = bits.Kit(uv, rects)
    for ref, x, d, pins, wide, *_ in lay.CHIPS:
        if ref in lay.ROMS:
            seat(k, x, d, 90).dip(pins, wide, "ic_" + ref, False, 3.6)
    out["rom"] = [k.make("bits_rom", m["bits"], 65)]
    k = bits.Kit(uv, rects)
    for _, x, d, pins, wide, *_ in lay.RAM:
        seat(k, x, d, 90).dip(pins, wide, "ic_U1")
    out["ram"] = [k.make("bits_ram", m["bits"], 65)]
    return out


# --- memory boards --------------------------------------------------------------------------------

Z = lay.TTRAM_Z
CARD = 1.6


def plug(k, x, d):
    """Pin side of a 96-way plug under a memory board."""
    seat(k, x, d, 0, Z - 3.9).box(88.0, 9.4, 3.85, "din96", floor=True)
    for s in (-1, 1):
        seat(k, x + s * 45.4, d, 0, Z + CARD).tube(
            [(3.0, 0.02), (3.0, 0.5), (2.4, 0.6), (2.4, 1.9), (1.7, 2.4)], "solder", "z", 12
        )


def st_ram(m, uv, rects):
    x0, d0, w, h = pictures.ST
    pts = [(x0, d0), (x0 + w, d0), (x0 + w, d0 + h), (x0, d0 + h)]
    out = [plate("bits_stram", pts, Z, Z + CARD, "cards", m, uv, lambda x, d: pictures.card_uv("st", x, d))]
    k, zt = bits.Kit(uv, rects), Z + CARD
    for x, d in pictures.ST_CHIPS:
        small(seat(k, x, d, 90, zt), 17.2, 7.4, 20, tall=3.2)
        lead_part(seat(k, x, d + 11.2, 0, zt), 4.0, 1.35, 7.0, "ceramic")
    for _, x, d, pins, wide, *_ in pictures.ST_DIPS:
        seat(k, x, d, 90, zt).dip(pins, wide, "ic_D0")
        lead_part(seat(k, x + 15.2, d, 90, zt), 4.0, 1.35, 7.0, "ceramic")
    for x, d in pictures.ST_WHITE:
        network(k, x, d, zt)
    square(seat(k, *pictures.ST_MCU, 0, zt), 36, 0.65, 27.6, "sq_stmcu", 1, 0, True)
    for x, d, a in ((153.5, 159, 0), (131.5, 184, 1), (176, 170, 1)):
        lead_part(seat(k, x, d, 90 * a, zt), 4.0, 1.35, 7.6, "ceramic")
    for x in (110.7, 198.4):
        seat(k, x, 184.8, 90, zt + 3.4).tube([(2.6, -8), (3, -7.6), (3, 7.6), (2.6, 8)], "capgrey", "x", 12)
    for x, d in (lay.DIN96["st_rear"], lay.DIN96["st_front"]):
        plug(k, x, d)
    out.append(k.make("bits_strparts", m["bits"], 65))
    return out


def tt_ram(m, uv, rects):
    x0, d0, w, h = pictures.TT
    x1, d1 = x0 + w, d0 + h
    pts = [(x0, d0), (-63, d0), (-63, d0 + 19), (x1, d0 + 19), (x1, d1), (x0, d1)]
    out = [plate("bits_ttram", pts, Z, Z + CARD, "cards", m, uv, lambda x, d: pictures.card_uv("tt", x, d))]
    k, zt = bits.Kit(uv, rects), Z + CARD
    for d in pictures.TT_BARS:  # four memory bars soldered on edge
        seat(k, -140.5, d, 0, zt).box(88.0, 1.3, 23.0, "pcbedge", z=1.0, floor=True)
        for i in range(30):
            k.box(0.5, 0.3, 2.4, "pin", x=1.5 + (i - 14.5) * 2.54, y=0.8)
        for i in range(8):
            k.box(8.4, 2.4, 16.0, "chip", x=(i - 3.5) * 10.4, y=1.9, z=4.4, taper=0.2, floor=True)
    square_socket(seat(k, *pictures.TT_CHIP, 0, zt), 21, 1.27, 29.3)
    square(k, 21, 1.27, 29.3, "sq_ttmcu", 2, 1.6)
    for q in pictures.TT_WHITE:
        network(k, *q, zt)
    for i in range(3):
        for j in range(2):
            seat(k, -81 + 2.54 * i, 194 + 2.54 * j, 0, zt).box(0.64, 0.64, 6.0, "gold")
    for x, d in ((-72, 186), (-72, 213), (-21, 223)):
        lead_part(seat(k, x, d, 90, zt), 4.0, 1.35, 7.6, "ceramic")
    standing(seat(k, -167, 167, 0, zt), 6.3, 9, "bluecan")
    plug(k, *lay.DIN96["tt_ram"])
    out.append(k.make("bits_ttrparts", m["bits"], 65))
    return out
