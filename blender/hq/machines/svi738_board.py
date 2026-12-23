"""Electronics of the opened Spectravideo SVI-738: main board, chips, sockets, modulator, cartridge socket and the power supply board,
in the machine's own frame. Places: svi738_layout.py; pictures: svi738_inart.py; sources: svi738.sources.md, "Inside"."""

import math

import geo
import pipeline as pl
import ports
from bits import Kit
from machines import svi738_layout as lay

ZB = lay.ZB


def sheet_board(name, outline, z0, z1, top, under, edge, uv_top, uv_under, uv_edge):
    """A board: picture on both sides, plain edge. uv_top and uv_under take x, y."""
    ob = geo.prism(name, outline, "z", z0, z1, edge)
    ob.data.materials.append(top)
    ob.data.materials.append(under)
    at = pl.layer(ob.data, "art").data
    for f in ob.data.polygons:
        f.use_smooth = False
        f.material_index = 1 if f.normal.z > 0.5 else 2 if f.normal.z < -0.5 else 0
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            at[li].uv = (uv_edge, uv_top(c.x, c.y), uv_under(c.x, c.y))[f.material_index]
    return ob


def main_board(m, uv):
    w, h = lay.X1 - lay.X0, lay.Y1 - lay.Y0

    def at(x, y):
        return (x - lay.X0) / w, (y - lay.Y0) / h

    return sheet_board("bits_board", lay.OUTLINE, lay.Z0, ZB, m["board"], m["solder"], m["bits"], at, at, uv["pcbedge"])


def solder_tips(k, spots, z=lay.Z0):
    """The lead ends under a board: small open pyramids."""
    k.at()
    for x, y in spots:
        n = k._add(
            [
                (x - 0.75, y - 0.75, z),
                (x + 0.75, y - 0.75, z),
                (x + 0.75, y + 0.75, z),
                (x - 0.75, y + 0.75, z),
                (x, y, z - 1.1),
            ]
        )
        for i in range(4):
            k.poly([n + (i + 1) % 4, n + i, n + 4], "solder")


def mylar(k, x, y, w, h, th, lean, turned, col="mylar", z=ZB):
    """Dipped film capacitor: a cushion on two leads."""
    k.at(x, y, z, turned)
    for s in (-1, 1):
        k.wire([(s * w * 0.3, 0, -0.1), (s * w * 0.3, 0, 1.4)], 0.32)
    k.at(x, y, z + 1.0, turned, 0, -lean)
    prof = [(0.5, -0.5), (0.86, -0.36), (1.0, 0.0), (0.86, 0.36), (0.5, 0.5)]
    rings = []
    for q, d in prof:
        ring = geo.rrect(w * q, h * q, min(w, h) * 0.32 * q, 3)
        rings.append(k._add([(a, d * th, b + h / 2) for a, b in ring]))
    n = 16
    for a, b in zip(rings, rings[1:], strict=False):
        for i in range(n):
            j = (i + 1) % n
            k.poly([a + i, b + i, b + j, a + j], col)
    k.poly([rings[0] + i for i in range(n)], col)
    k.poly([rings[-1] + i for i in reversed(range(n))], col)


def can(k, x, y, dia, h, col, z=ZB, lean=0, turned=0):
    if not lean:
        r = dia / 2
        prof = [
            (r * 0.9, 0.3),
            (r, 0.8),
            (r * 0.94, 1.8),
            (r, 2.6),
            (r, h - 0.4),
            (r * 0.9, h + 0.3, "captop"),
            (r * 0.86, h + 0.1, "captop"),
        ]
        k.at(x, y, z, 160).tube(prof, col, "z", 28 if dia > 12 else 16, "l_" + col)
        return
    k.at(x, y, z, turned)
    for s in (-1, 1):
        k.wire([(s * 1.2, 0, -0.1), (s * 1.2, 0, 1.2), (s * 1.2, -dia / 2 * math.sin(math.radians(lean)), 1.6)], 0.3)
    k.at(x, y, z + (dia / 2 + 0.3) * math.sin(math.radians(lean)) + 0.4, turned, 0, lean).can(
        dia, h, col, "l_" + col, 0.3
    )


def sdip(k, plate):
    """The video chip: 64 pins at a narrower pitch, with a plate of aluminium glued on it as a heat sink."""
    x, y, pins, pitch, wide = lay.VDP
    n = pins // 2
    k.at(x, y, ZB).box(n * pitch, 17.0, 3.9, "chip", z=0.5, taper=0.3, floor=True)
    for s in (-1, 1):
        for i in range(n):
            q = (i - (n - 1) / 2) * pitch
            k.at(x + q, y + s * (wide / 2 + 0.1), ZB).box(0.9, 0.3, 1.5, "pin", z=1.2)
            k.box(0.4, 0.3, 4.2, "pin", z=-2.6)
            k.box(0.9, 1.0, 0.3, "pin", y=-s * 0.5, z=2.5)
    plate.at(x + 3.6, y, ZB + 4.4).box(53.6, 15.0, 1.6, "tin", top="aluminium", floor=True)
    for s in (-1, 1):
        plate.box(53.6, 0.8, 2.6, "tin", y=s * 7.9, z=-1.0, floor=True)


def chips(m, uv, rects):
    """Part name -> objects; "" holds the logic that stays on the board."""
    kits = {}
    for part, _, x, y, pins, wide, lying, socket, lines in lay.CHIPS:
        k = kits.setdefault(part, Kit(uv, rects))
        z = ZB
        if socket:  # the socket stays on the board, the chip lifts out
            b = kits.setdefault("", Kit(uv, rects)).at(x, y, ZB, 90 * lying)
            b.box(wide + 2.2, pins / 2 * 2.54 + 0.6, 3.6, "socket")
            for s in (-1, 1):
                for i in range(pins // 2):
                    b.box(1.5, 0.9, 0.05, "pin", x=s * wide / 2, y=(i - (pins / 2 - 1) / 2) * 2.54, z=3.6)
            z += 3.6
        k.at(x, y, z, 90 * lying).dip(pins, wide, "f_" + "|".join(lines))
        if part == "ic_rom":
            i = {-89.8: 0, -70.0: 1}.get(x, 2)
            k.label(f"rom{i}", 9.6, 24.0, 0, -1.4, 4.26)
    kits["ic_vdp"], plate = Kit(uv, rects), Kit(uv, rects)
    sdip(kits["ic_vdp"], plate)
    out = {n: [k.make("bits_" + (n or "logic"), m["bits"])] for n, k in kits.items()}
    out["ic_vdp"].append(plate.make("bits_plate", m["tinbits"]))
    return out


def small_parts(m, uv, rects):
    """Everything soldered in that is no chip: one mesh."""
    from machines import svi738_inart as pictures

    k = Kit(uv, rects)
    for x, y, turned, d, look in lay.AXIAL:
        k.at(x, y, ZB, 90 * turned)
        k.axial(4.2 if look == "d" else 6.4, 0.95 if look == "d" else 1.15, d, "resistor", "a_" + look, None, 6)
    for x, y, turned, dia, lean in lay.DISCS:
        k.at(x, y, ZB, 90 * turned).disc(dia, lean, 2.2)
    for x, y, dia, h, lean, turned in lay.CANS:
        can(k, x, y, dia, h, "capgrey", ZB, lean, turned)
    for x, y, w, h, th, lean, turned in lay.GREEN:
        mylar(k, x, y, w, h, th, lean, turned)
    for n, x, y, w, h, th in lay.CRYSTALS:
        k.at(x, y, ZB)
        col = "xblue" if n == "x21" else "xtal"
        k.box(w, h, th, col, z=0.5, taper=0.7, floor=True)
        k.label(n, w - 1.6, h - 2.4, 0, 0, th + 0.53)
        for s in (-1, 1):
            k.wire([(s * 2.4, -h / 2, 2.6), (s * 2.4, -h / 2 - 1.4, 2.4), (s * 2.4, -h / 2 - 1.8, -0.1)], 0.3)
    for x, y, col in lay.TRIMMERS:
        k.at(x, y, ZB).box(6.4, 6.4, 4.6, col, z=0.6, taper=0.4)
        k.tube([(2.0, 5.2), (2.0, 5.9), (1.6, 6.1)], "steel", "z", 10)
        k.box(3.0, 0.6, 0.05, "black", z=6.1)
    x, y = lay.POT
    k.at(x, y, ZB).box(9.6, 9.6, 2.0, "white", z=0.6)
    k.tube([(3.8, 2.6), (3.8, 4.8), (3.0, 5.0)], "steel", "z", 14)
    k.box(5.0, 0.9, 0.05, "black", z=5.0)
    x, y = lay.COIL
    k.at(x, y, ZB).tube([(1.2, 0), (3.4, 0.4), (3.4, 6.0), (2.0, 6.4)], "blue", "z", 14)
    k.tube([(1.9, 6.4), (1.9, 6.45)], "void", "z", 12)
    x, y, w, d, h = lay.RELAY
    k.at(x, y, ZB).box(w, d, h, "relay", z=0.3, taper=0.4)
    k.box(w * 0.55, 0.05, h * 0.5, "relaycore", y=-d / 2 - 0.02, z=2.4)
    k.box(w * 0.5, d * 0.5, 0.04, "relaycore", z=h + 0.32)
    for x, y in lay.TO92:
        k.at(x, y, ZB)
        for q in (-1.27, 0, 1.27):
            k.wire([(q, 0, -0.1), (q, 0, 2.4)], 0.28)
        k.tube([(2.3, 2.2), (2.4, 2.4), (2.4, 6.6), (2.2, 6.8)], "transistor", "z", 10)
    x, y = lay.J8
    k.at(x, y, ZB).box(5.0, 43.2, 2.4, "black")
    for i in range(17):
        for s in (-1, 1):
            k.at(x + 1.27 * s, y + (i - 8) * 2.54, ZB).box(0.6, 0.6, 8.0, "pin")
    x, y = lay.J7
    k.at(x, y, ZB).box(3.0, 10.4, 1.8, "nylon")
    x, y = lay.J2
    k.at(x, y - 1, ZB).box(1.0, 1.0, 1.2, "solder")
    x, y, n = lay.J16  # the film's crimped pins, held with a strip of glue
    k.at(x, y, ZB).box(n * 2.54 + 1, 2.4, 2.2, "nylon")
    for i in range(12):
        k.at(x + (i - 5.5) * 4.8, y + 2.0 + 0.3 * math.sin(i * 2.1), ZB, 3 * math.sin(i)).box(
            5.6, 3.6 + 0.6 * math.sin(i * 1.3), 1.7 + 0.3 * math.sin(i * 1.7), "glue", taper=0.8
        )
    # joystick and tape sockets: their bodies on the board; the faces are the closed machine's
    for y0, y1, x0, x1, z1 in (
        (122.6, 139.4, 162.4, 180.0, 31.6),
        (94.2, 114.2, 164.0, 175.2, 26.4),
        (62.6, 82.6, 164.0, 175.2, 26.4),
    ):
        k.at((x0 + x1) / 2, (y0 + y1) / 2, ZB).box(x1 - x0, y1 - y0, z1 - ZB, "black", taper=0.4)
    for y in (104.2, 72.6):
        k.at(171.6, y, ZB).box(16, 26.4, 7.0, "dark", taper=0.3)
        for i in range(5):
            q = (i - 2) * 2.77
            k.at(0, 0, 0).wire([(164.4, y + q, ZB + 9.0), (161.4, y + q, ZB + 7.4), (160.8, y + q, ZB - 0.1)], 0.36)
    for i in range(8):
        y = 126 + i * 1.8
        k.at(0, 0, 0).wire(
            [
                (163.0, y, ZB + 6 + (i % 3) * 3),
                (160.4 + 1.2 * (i % 2), y, ZB + 5),
                (160.0 + 1.2 * (i % 2), y, ZB - 0.1),
            ],
            0.42,
        )
    solder_tips(k, pictures.pads(False))
    return k.make("bits_small", m["bits"])


def board_screws(m, uv, spots, name, z=ZB):
    k = Kit(uv)
    for x, y in spots:
        k.at(x, y, z).tube([(3.6, 0.02), (3.6, 0.5), (3.3, 0.6)], "steel", "z", 16)
        k.at(x, y, z + 0.6).screw(2.9, 0, 1.9)
        k.at(x, y, z - 4.6).tube([(0.3, 0), (1.2, 0.8), (1.4, 4.6)], "steel", "z", 6)
        k.at(x - 2.2, y - 1.6, z).tube(
            [(2.4, 0.03), (2.0, 0.9), (0.8, 1.3)], "lacquer", "z", 9
        )  # the maker's red locking lacquer
    return k.make("bits_" + name, m["bits"])


# --- sockets ------------------------------------------------------------------------------------


def rear_bodies(m, uv):
    """What stands on the board behind the closed machine's connector faces."""
    k = Kit(uv)
    for x, n, half in ((100.1, 13, 27.0), (149.9, 5, 16.0)):
        top = ZB + 2.2
        k.at(x, 269.8, ZB).box(2 * half, 6.0, 2.6, "black")
        inner = n * 2.77 + 2
        k.at(x, 271.6, ZB).box(inner + 1.6, 2.4, 9.6, "blueplastic", z=1.6)
        for i in range(n):
            for s in (-1, 1):
                q = x + (i - (n - 1) / 2) * 2.77 + s * 0.7
                y = 268.4 + s * 1.2
                k.at(0, 0, 0).wire(
                    [
                        (q, 271, top + 5.0 - s * 1.4),
                        (q, y + 0.6, top + 4.6 - s * 1.4),
                        (q, y, top + 3.0 - s * 1.4),
                        (q, y, ZB - 0.1),
                    ],
                    0.36,
                    "gold",
                )
        for s in (-1, 1):  # tinned brackets
            q = x + s * (half - 3.4)
            k.at(q, 268.6, ZB).box(6.4, 7.0, 0.9, "steel", z=2.6)
            k.at(q, 272.0, ZB).box(6.4, 0.9, 10.8, "steel", z=0.6)
            k.at(q, 268.0, ZB + 3.5).screw(1.9, 0, 0.9)
    x = 43.0
    for s in (-1, 1):
        k.at(x + s * 20.4, 268.0, ZB).box(14.0, 9.4, 14.2, "black", taper=0.3)
        k.at(x + s * 20.6, 266.4, ZB + 14.2).box(7.0, 6.0, 0.7, "steel")
        k.at(x + s * 20.6, 266.0, ZB + 14.9).screw(2.0, 0, 0.9)
    k.at(x, 270.6, ZB).box(28.0, 4.0, 14.0, "black")
    k.at(x, 266.0, ZB).box(28.0, 8.6, 3.0, "black")
    for i in range(7):
        for s in (-1, 1):
            q = x + (i - 3) * 2.77 + s * 0.7
            y = 259.6 + s * 1.2
            k.at(0, 0, 0).wire(
                [(q, 269, ZB + 9.6 - s * 1.8), (q, y + 0.8, ZB + 8.6 - s * 1.8), (q, y, ZB + 6.6), (q, y, ZB - 0.1)],
                0.4,
            )
    k.at(10.1, 270.2, ZB).box(13.0, 3.0, 9.0, "black", taper=0.2)  # channel switch
    return k.make("bits_rearsockets", m["bits"])


def audio_bracket(m, uv):
    """Tinned bracket that carries the video and sound sockets."""
    k = Kit(uv)
    side = [(254.0, ZB + 0.1), (254.0, ZB + 2.4), (262.0, ZB + 5.0), (271.8, 27.0), (271.8, ZB + 0.1)]
    obs = [geo.box("bits_bracket", (31.0, 0.8, 18.4), (-92.6, 271.6, ZB + 0.2), m["tinbits"], 0)]
    obs += [geo.prism("bits_bracket", side, "x", x, x + 0.8, m["tinbits"]) for x in (-108.1, -77.9)]
    for o in obs:
        for d in pl.layer(o.data, "art").data:
            d.uv = uv["tin"]
    for x in (-101.4, -84.4):
        k.at(x, 0, 18.2).tube([(4.4, 270.2), (4.4, 271.2)], "steel", "y", 14)
        k.at(0, 0, 0)
        for q in (-0.8, 0.8):
            k.wire(
                [(x + q, 270.4, 18.4), (x + q, 268.2, 17.6), (x + q, 267.0, 10.0), (x + q, 266.4, ZB - 0.1)], 0.6, "tin"
            )
    return [*obs, k.make("bits_contacts", m["tinbits"])]


def modulator(m, uv, rects):
    x0, x1, y0, y1, h = lay.SHIELD
    k = Kit(uv, rects)
    w, d, cx, cy = x1 - x0, y1 - y0, (x0 + x1) / 2, (y0 + y1) / 2
    k.at(cx, cy, ZB).box(w - 0.8, d - 0.8, h - 2.4, "tin", z=0.3, floor=True)
    k.box(w, d, 3.4, "astec", z=h - 3.4, taper=0.5, floor=True)
    k.box(w - 9, d - 8, 0.5, "astec", z=h, taper=0.6)
    for i in range(7):  # bent tongues of the lid along the front
        k.at(x0 + 6 + i * 10.1, y0 - 0.1, ZB + h - 5.4).box(7.6, 0.5, 2.2, "astec")
    for x, y, r in ((-49.0, 262.6, 2.0), (-22.4, 260.4, 2.7), (-65.8, 254.8, 2.0), (-38.6, 243.4, 2.4)):
        k.at(x, y, ZB + h + 0.5).tube([(r + 0.4, 0.0), (r + 0.4, 0.06)], "tin", "z", 14)
        k.tube([(r, 0.07), (r, 0.1)], "void", "z", 14)
    k.at(-19.4, 247.6, ZB + h + 0.56).label("astec", 30.0, 16.4)
    return k.make("bits_modulator", m["tinbits"])


def cartridge_socket(m, uv):
    x, y, n = lay.SLOT
    k = Kit(uv)
    ln = n * 2.54 + 12.6
    k.at(x, y, ZB).box(ln, 9.2, 9.0, "black", floor=True)
    for s in (-1, 1):
        k.at(x, y + s * 3.4, ZB + 9.0).box(ln, 2.4, 6.6, "black")
        k.at(x + s * (ln / 2 - 2.4), y, ZB + 9.0).box(4.8, 4.6, 6.6, "black")
        for i in range(n):
            q = x + (i - (n - 1) / 2) * 2.54
            k.at(q, y + s * 1.9, ZB + 9.0).box(1.1, 0.7, 5.9, "gold", taper=0.1)
            k.at(q, y + s * 2.54, ZB - 1.6).box(0.6, 0.4, 1.8, "solder", floor=True)
    return k.make("bits_slot", m["bits"])


# --- power supply -------------------------------------------------------------------------------------


def torus(k, x, y, z, major, minor, axis, col="copper", squash=1.0, turns=2, n=32, r=10):
    """Coil wound on a ring; `axis` is the direction of its hole."""
    k.at(x, y, z)
    u0, v0, u1, v1 = k.rects["winding"][0]
    idx = []
    for i in range(n):
        a = 2 * math.pi * i / n
        for j in range(r):
            b = 2 * math.pi * j / r
            q, e = major + minor * math.cos(b), minor * squash * math.sin(b)
            p = (e, q * math.cos(a), q * math.sin(a)) if axis == "x" else (q * math.cos(a), -e, q * math.sin(a))
            idx.append(k._add([p]))
    vm = (v0 + v1) / 2
    for i in range(n):
        ua, ub = (u0 + (u1 - u0) * ((i * turns / n) % 1), u0 + (u1 - u0) * ((i * turns / n) % 1 + turns / n))
        for j in range(r):
            i2, j2 = (i + 1) % n, (j + 1) % r
            k.poly(
                [idx[i * r + j], idx[i2 * r + j], idx[i2 * r + j2], idx[i * r + j2]],
                [(ua, vm), (ub, vm), (ub, vm), (ua, vm)],
            )


def supply(m, uv, rects):
    x0, x1, y0, y1 = lay.PSU
    w, h = x1 - x0, y1 - y0
    top = lambda x, y: ((x - x0) / (2 * w), (y - y0) / h)  # noqa: E731
    under = lambda x, y: (0.5 + (x1 - x) / (2 * w), (y - y0) / h)  # noqa: E731
    board = sheet_board(
        "bits_supply",
        geo.rrect(w, h, 1.6, 2, (x0 + x1) / 2, (y0 + y1) / 2),
        lay.Z0,
        ZB,
        m["supply"],
        m["supply"],
        m["bits"],
        top,
        under,
        uv["brownedge"],
    )
    k = Kit(uv, rects)
    for col, x, y, dia, ht in lay.PSU_CANS:
        can(k, x, y, dia, ht, col)
    for q in lay.PSU_GREEN:
        mylar(k, *q)
    torus(k, -137.4, 193.0, ZB + 15.8, 10.2, 5.2, "x", squash=1.25)
    torus(k, -119.6, 165.0, ZB + 7.4, 4.6, 2.5, "y", squash=1.5, turns=1, n=20)
    for x, y in ((-141.6, 243.4), (-138.2, 238.0), (-131.8, 241.0), (-126.4, 242.0)):  # four rectifier diodes on end
        k.at(x, y, ZB).tube([(2.4, 0.8), (2.7, 1.2), (2.7, 9.6), (2.4, 10.0)], "bead", "z", 10)
        k.wire([(0, 0, 10), (0.4, 0, 13), (2.4, 0, 14.4), (4.0, 0, 12.6), (4.2, 0, -0.1)], 0.6)
    k.at(-144.4, 229.0, ZB, 90).axial(6.4, 1.15, 11, "resistor", "a_yvr", None, 6)
    k.at(-119.4, 136.4, ZB).axial(6.4, 1.15, 11, "resistor", "a_gub", None, 6)
    # fuse in two clips
    k.at(-126.6, 260.0, ZB + 5.2).tube(
        [(2.7, -10.4), (2.7, -5.4, "glass"), (2.55, -5.4, "glass"), (2.55, 5.4), (2.7, 5.4), (2.7, 10.4)],
        "steel",
        "x",
        12,
    )
    for x in (-134.6, -118.6):
        for s in (-1, 1):
            k.at(x, 260.0 + s * 2.9, ZB).box(5.4, 0.5, 9.0, "steel")
        k.at(x, 260.0, ZB).box(5.4, 5.8, 1.0, "steel")
    # power switch: steel body over a black base
    k.at(-153.4, 265.0, ZB).box(23.0, 10.4, 3.2, "black")
    k.at(-153.4, 264.6, ZB + 3.2).box(24.4, 8.8, 11.4, "steel", taper=0.3)
    for x in (-160.4, -153.4, -146.4):
        k.at(x, 258.4, ZB).box(3.0, 0.7, 6.4, "steel")
        k.at(x, 259.6, ZB + 5.8).box(3.0, 2.8, 0.6, "steel")
    k.at(-125.5, 268.4, ZB).box(10.0, 6.4, 2.4, "black")
    # heat sink: a back plate with nine fins, the switching regulator and the 12 V regulator on it
    a, b, c, d, ht = lay.SINK
    k.at(b - 1.5, (c + d) / 2, ZB + 1.6).box(3.0, d - c, ht, "sink", floor=True)
    for i in range(9):
        k.at((a + b - 3) / 2, c + 0.9 + i * (d - c - 1.8) / 8, ZB + 1.6).box(
            b - 3 - a, 1.8, ht - 1.0, "sink", taper=0.1, floor=True
        )
    for y in (c + 8, d - 8):
        k.at(b - 1.5, y, ZB - 1.2).box(1.6, 3.0, 2.8, "steel", floor=True)
    k.at(-147.0, 222.4, ZB + 5.0).box(4.4, 20.0, 11.0, "chip", floor=True)
    k.at(-148.6, 222.4, ZB + 16.0).box(1.4, 20.0, 7.0, "steel")
    for i in range(11):
        q = 222.4 + (i - 5) * 1.7
        k.at(0, 0, 0).wire(
            [(-147, q, ZB + 5.4), (-147 + 3 * (i % 2), q, ZB + 3.0), (-147 + 3.4 * (i % 2), q, ZB - 0.1)], 0.36
        )
    k.at(-147.0, 174.6, ZB + 6.0).box(4.4, 10.2, 9.0, "chip", floor=True)
    k.at(-148.7, 174.6, ZB + 15.0).box(1.3, 10.2, 6.6, "steel")
    for i in range(3):
        k.at(0, 0, 0).wire([(-146.6, 172.06 + 2.54 * i, ZB + 6.4), (-146.6, 172.06 + 2.54 * i, ZB - 0.1)], 0.45)
    spots = [(x + q, y) for _, x, y, *_ in lay.PSU_CANS for q in (-2.5, 2.5)] + [
        (x, y) for x, y, _ in lay.PSU_PADS.values()
    ]
    solder_tips(k, spots)
    shell = ports.turned(
        "jackbody",
        [(ports.circle(5.6, 18), 266.0), (ports.circle(6.5, 18), 266.6), (ports.circle(6.5, 18), 273.5)],
        m["black"],
        -125.5,
        16.4,
        True,
        False,
    )
    return [board, k.make("bits_supplyparts", m["bits"]), shell]


def supply_leads(m):
    """Six leads: a loop over the front of the board, along the cartridge frame and down to the main board's rear left."""
    out = []
    for i, (n, (x, y, _)) in enumerate(lay.PSU_PADS.items()):
        lane, z, low = -107.8 - 2.0 * (i % 3), 15.0 + 2.2 * (i // 3) + 0.4 * (i % 3), 117.5 + 1.1 * i
        gx, gy = lay.J9[0], lay.J9[1] + (i - 2.5) * 2.54
        mat = {"+12V": "wyellow", "GND": "wbrown", "-12V": "wblue", "GND ": "wbrown"}.get(n, "wred")
        dx = lane - x
        pts = [(x, y, ZB - 0.2), (x + 0.3, y - 1.0, ZB + 3.4), (x + 0.28 * dx, (y + 2 * low) / 3, 13.0 + 0.5 * i), (x + 0.66 * dx, low, 14.0 + 0.7 * i), (lane - 0.08 * abs(dx), low + 7, z), (lane, low + 20, z), (lane, 160, z),
               (lane, 186, z), (lane + 0.8, 198, z + 1.0), (gx - 1.6, gy - 1.6, 16.0), (gx, gy, 12.0), (gx, gy, ZB + 0.3)]  # fmt: skip
        out.append(geo.tube("lead", pts, 0.85, m[mat], 6, 3))
    return out
