"""Main board of the Kaypro II with its chips, connectors and the ribbon to the drives; case frame, see kaypro_layout.py."""

import bits
import geo
import pipeline as pl

from machines import kaypro_case as kc
from machines import kaypro_layout as lay
from machines import kaypro_rear as kr
from machines.kaypro_leads import smooth

UNDER = 1.6  # thickness of the board
SHEET = 1.2  # insulating sheet, under a gap of 1.4 mm
Z = lay.TOP


def picture(ob, x0, x1, y0, y1, under):
    """Lay a board's picture on its upper face; the other faces take one point of it."""
    uvs = pl.layer(ob.data, "art").data
    for f in ob.data.polygons:
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            uvs[li].uv = ((c.x - x0) / (x1 - x0), (c.y - y0) / (y1 - y0)) if f.normal.z > 0.5 else under
    return ob


def at_px(k, px, py, dz=0.0, rz=0.0, ry=0.0, rx=0.0):
    return k.at(lay.bx(px), lay.by(py), Z + dz, rz, ry, rx)


def board(m, uv, rects):
    x0, x1, y0, y1 = lay.X0, lay.X1, lay.Y0, lay.Y1
    ob = geo.prism(
        "bits_board", geo.rrect(x1 - x0, y1 - y0, 1, 2, (x0 + x1) / 2, (y0 + y1) / 2), "z", Z - UNDER, Z, m["board"]
    )
    picture(ob, x0, x1, y0, y1, (0.5, 0.022))
    k = bits.Kit(uv, rects)
    # solder side: joints on the green, behind the insulating sheet
    k.at((x0 + x1) / 2, (y0 + y1) / 2, Z - UNDER - 1.4 - SHEET).box(x1 - x0 - 1.0, y1 - y0 - 1.0, SHEET, "sheetwhite")
    n = k._add(
        [(s * (x1 - x0 - 1.0) / 2, t * (y1 - y0 - 1.0) / 2, -0.02) for s, t in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
    )
    k.poly([n, n + 1, n + 2, n + 3], "brown")
    for i, (x, y) in enumerate(lay.DISCS):
        at_px(k, x, y + 6, 0, (i * 53) % 80 - 40 + 180 * (i % 3 == 0))
        disc(k, 7.4, 18 + i * 37 % 62)
    for x, y, up, c in lay.RES:
        at_px(k, x, y, 0, 90 * up).axial(6.4, 1.2, 12, strip=f"res{c}")
    for _, x, y, dia, h in lay.CANS:
        at_px(k, x, y).can(dia, h, "cap")
    for name, x, y, w, d in lay.CRYSTALS:
        at_px(k, x, y).box(w / lay.PXMM, d / lay.PXMM, 4.2, "crystalcase", z=0.4, taper=0.5, top=name)
    for _, x, y, pins in lay.EMPTY:
        for i in range(pins // 2):
            for s in (-1, 1):
                at_px(k, x, y).box(0.6, 0.6, 0.3, "solder", (i - (pins / 2 - 1) / 2) * 2.54, s * 3.81)
    x, y, w, d = lay.STICKER
    at_px(k, x, y).box(w / lay.PXMM, d / lay.PXMM, 0.12, "sheetwhite")
    for x, y in (*lay.SCREWS, lay.BOLT):
        at_px(k, x, y).screw(3.2, 0, 2.0)
    sockets(k)
    connectors(k)
    return [ob, k.make("bits_fixed", m["bits"])]


def disc(k, dia, lean):
    """Ceramic disc as in bits.py with fewer faces: the board has 44."""
    r, keep = dia / 2, k.m
    for s in (-1, 1):
        k.wire([(s * 2.5, 0, -0.2), (s * 2.1, 0.3, 1.9)], 0.3, "pin", 3)
    k.m = (
        keep
        @ bits.Matrix.Translation((0, 0, 1.6))
        @ bits.Matrix.Rotation(-0.01745 * lean, 4, "X")
        @ bits.Matrix.Translation((0, 0, dia * 0.45))
    )
    k.tube([(r * 0.7, -1.3), (r, 0), (r * 0.7, 1.3)], "disc", "y", 10)
    k.m = keep


def sockets(k):
    """The low black sockets the chips stand in; they stay when a chip is pulled."""
    for _, ref, x, y, pins, _ in lay.CHIPS:
        wide = 15.24 if ref in lay.WIDE else 7.62
        at_px(k, x, y).box(pins / 2 * 2.54 + 0.6, wide + 2.2, 3.4, "socket")
        for s in (-1, 1):  # contacts
            a, y0, y1 = pins / 2 * 1.27 - 0.6, s * wide / 2 - 0.4, s * wide / 2 + 0.4
            n = k._add([(-a, y0, 3.44), (a, y0, 3.44), (a, y1, 3.44), (-a, y1, 3.44)])
            k.poly([n, n + 1, n + 2, n + 3], "bead")


def leads(k, x0, y0, x1, y1, col, sag=8.0, r=0.6, z0=6.0, z1=6.0):
    """A short lead over the board, from one place in the photograph to another."""
    a, b = (lay.bx(x0), lay.by(y0)), (lay.bx(x1), lay.by(y1))
    k.at(0, 0, Z)
    pts = [
        (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z0 + (z1 - z0) * t + sag * 4 * t * (1 - t))
        for t in (0, 0.25, 0.5, 0.75, 1)
    ]
    k.wire(pts, r, col, 5)


def connectors(k):
    rear = -5.0  # the sockets stand a little over the edge of the board
    # J2 and J4: black bodies on the board behind the sockets of the panel; J3 hangs under it
    x, z = kr.J2[0], kr.J2[1] - Z
    k.at(x, rear - 11.0, Z).box(65.0, 20.0, z + 8.6, "black", taper=0.4)
    k.at(x, rear - 22.5, Z).box(52.0, 3.4, 7.0, "chip")
    for i in range(18):
        k.at(x + (i - 8.5) * 2.7, rear - 24.8, Z).box(0.8, 2.6, 4.0, "gold", taper=0.2)
    for s in (-1, 1):
        k.at(x + s * 30.2, rear - 11.0, Z + z + 8.6).tube([(2.6, 0), (2.6, 2.4)], "solder", "z", 6)
    x, z = kr.J4[0], kr.J4[1] - Z
    k.at(x, rear - 9.5, Z).box(53.0, 17.0, z + 7.4, "black", taper=0.4)
    k.at(x, rear - 18.8, Z + z + 1.0).quad([(-21, 0, -5.4), (21, 0, -5.4), (21, 0, 5.4), (-21, 0, 5.4)], "amp")
    for i in range(13):
        k.at(x + (i - 6) * 2.76, rear - 20.0, Z).box(0.7, 2.6, 2.6, "pin", taper=0.15)
    # J1: header of the brightness control, its pins towards the rear panel; J3: black body under the board, two posts through it
    k.at(lay.bx(lay.J1[0]), -14.6, Z).box(12.0, 2.4, 9.0, "black", taper=0.2)
    for i in range(3):
        k.at(lay.bx(lay.J1[0]) + (i - 1) * 3.4, -11.4, Z + 5.0).box(0.8, 5.0, 0.8, "pin", floor=True)
    x = lay.bx(937)
    k.at(x, lay.by(66), Z).box(13.6, 7.0, 1.4, "black")
    for s in (-1, 1):
        k.at(x + s * 4.2, lay.by(66), Z).tube([(2.7, 0), (2.7, 3.2), (1.3, 3.2, "bead"), (1.2, 2.2)], "black", "z", 14)
    # J5: power, white shell; J6: 34 pins of the ribbon; J7: front lamp. All pins lie flat towards the right edge
    at_px(k, *lay.J5).box(6.0, 24.6, 3.4, "white")
    for i in range(6):
        at_px(k, 1179, 162 + i * 13.4, 3.4).box(1.1, 1.1, 4.4, "pin")
        at_px(k, 1179, 162 + i * 13.4, 6.8).box(7.4, 1.0, 1.0, "pin", x=3.4, floor=True)
    y = lay.by(lay.J6[1])
    k.at(lay.J6X - 1.4, y, Z).box(2.8, 47.6, 9.0, "black")
    for i in range(17):
        for dz in (3.0, 5.6):
            k.at(lay.J6X + 1.3, y + (i - 8) * 2.54, Z + dz).box(2.8, 0.7, 0.7, "gold", floor=True)
    y = lay.by(lay.J7[1])
    k.at(lay.J7X - 1.6, y, Z).box(3.2, 12.0, 8.4, "black", taper=0.2)
    for i in range(3):
        k.at(lay.J7X + 1.3, y + (i - 1) * 3.6, Z + 5.0).box(2.8, 0.8, 0.8, "pin", floor=True)
    at_px(k, *lay.U76).box(2.4, 20.6, 6.4, "skyblue", taper=0.2)
    for i in range(3):  # wires of the change to U87, as on the photographed boards
        leads(k, 1004 + i * 4, 700, 1040 - i * 4, 716, "wwhite", 2.0, 0.45, 8.4, 8.4)


def chips(m, uv, rects):
    kits = {}
    for name, ref, x, y, pins, _ in lay.CHIPS:
        k = kits.setdefault(name, bits.Kit(uv, rects))
        # `dip` has its pins along y and its notch at +y: turned, the notch is at the left
        at_px(k, x, y, 3.68, 90).dip(pins, 15.24 if ref in lay.WIDE else 7.62, ref)
    return {n: [k.make("bits_" + n, m["bits"])] for n, k in kits.items()}


def ribbon(m, uv, rects):
    """Grey 34-way ribbon: from J6 over the drive cage to its right half, folded forward, back over the rear edge as a second layer,
    down into drive A and in one big loop into drive B. Photographs 07 and 08; the red edge is the one towards the front, then the right."""
    k = bits.Kit(uv, rects)
    y, w = lay.by(lay.J6[1]), 43.2
    k.at(lay.J6X + 3.4, y, Z + 1.0).box(6.0, 48.0, 10.6, "ribbon", taper=0.3, floor=True)
    top, right, grip = lay.CAGE[4] + 1.6, 188.0, -118.4
    lo, hi, a, b = right - w / 2, right + w / 2, y - w / 2, y + w / 2
    u0, v0, u1, v1 = rects["p_ribbon"][0]
    v0, v1 = v0 + (v1 - v0) * 0.3, v1 - (v1 - v0) * 0.3  # clear of the dark ground of the atlas
    k.at()

    def strip(rows):
        """rows: (red edge, other edge) across the ribbon; 0.9 mm thick, seen from both sides."""
        rows = [(bits.Vector(p), bits.Vector(q)) for p, q in rows]
        off = []
        for i, (p, q) in enumerate(rows):
            d = (
                rows[min(i + 1, len(rows) - 1)][0]
                + rows[min(i + 1, len(rows) - 1)][1]
                - rows[max(i - 1, 0)][0]
                - rows[max(i - 1, 0)][1]
            )
            off.append(d.cross(q - p).normalized() * 0.45)
        tex = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        for i in range(len(rows) - 1):
            (p, q), (r, s) = rows[i], rows[i + 1]
            for f, idx in ((1, (0, 1, 2, 3)), (-1, (3, 2, 1, 0))):
                pts = [p + off[i] * f, q + off[i] * f, s + off[i + 1] * f, r + off[i + 1] * f]
                n = k._add([pts[j] for j in idx])
                k.poly([n, n + 1, n + 2, n + 3], [tex[j] for j in idx])

    def tri(z):
        for f in (1, -1):
            pts = [(lo, a, z + 0.45 * f), (hi, a, z + 0.45 * f), (lo, b, z + 0.45 * f)]
            uvs = [(u0, v0), (u0, v1), (u1, v0)]
            n = k._add(pts[::f])
            k.poly([n, n + 1, n + 2], uvs[::f])

    strip(
        [
            ((q, a, z), (q, b, z))
            for q, z in (
                (63.6, Z + 10.6),
                (64.6, Z + 12.4),
                (65.0, top - 0.4),
                (66.2, top + 1.6),
                (69.0, top + 2.2),
                (84.0, top),
                (lo, top),
            )
        ]
    )
    tri(top)  # the fold: half a square, turned over on itself
    tri(top + 1.1)
    far = -224.0
    run = [(a, top + 1.1), (far + 6, top + 1.1), (far, top + 1.4), (far - 3, top + 3.6), (far - 1.6, top + 6.6), (far + 5, top + 6.4), (-190, top + 3.8), (-150, top + 3.2),
           (-120, top + 3.6), (-112.6, top + 1.6), (-110.6, top - 4)]  # fmt: skip
    up, down = DRIVE_PLUG
    run += [(-114, up + 2.6), (grip, up + 1.2), (grip, up - 2.4), (-112, up - 9), (-96, up - 22), (-82, up - 36), (-76, up - 50), (-78, up - 66), (-87, up - 82), (-99, up - 94),
            (-109, up - 97.4), (-116, up - 94), (grip, down - 1.6), (grip, down + 2.4)]  # fmt: skip
    run = [run[0], *(tuple(v)[1:] for v in smooth([(0, *q) for q in run[1:]], 2))]
    strip([((hi, q, z), (lo, q, z)) for q, z in run])
    for z in DRIVE_PLUG:
        k.at(right, grip - 9.4, z - 5.0).box(48.0, 17.0, 10.0, "black", taper=0.5, floor=True)
    return [k.make("bits_ribbon", m["bits"], 25)]


DRIVE_PLUG = (177.4, 91.4)  # height of the edge connectors of drives A and B; kaypro_drive.py keeps to it


def bracket(m, uv, rects):
    """What carries the main board: two nylon pillars on the floor and an angle on the rear panel."""
    k = bits.Kit(uv, rects)
    low = Z - UNDER - 1.4 - SHEET
    for x, y in lay.PILLARS:
        k.at(x, y, 1.6).tube([(6.0, 0), (6.0, low - 1.8)], "nylon", "z", 16)
    x, y = lay.bx(lay.BOLT[0]), lay.by(lay.BOLT[1])
    k.at(x, (y - 6.0 + kr.FACE - kc.T) / 2, low - 1.4).box(13.0, kr.FACE - kc.T - y + 6.0, 1.2, "steel", floor=True)
    k.at(x, kr.FACE - kc.T - 0.7, low - 12.0).box(13.0, 1.2, 11.6, "steel", floor=True)
    k.at(x, kr.FACE - kc.T - 1.3, low - 7.0, rx=90).screw(2.8, 0, 2.0)
    return [k.make("bits_pillars", m["bits"])]
