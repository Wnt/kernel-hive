"""Boards and small units inside the PalmPilot Professional: main board, memory card, display, buttons, cells, sounder.
Built in the board's own frame (u to the right seen from behind, z up, w from the board's rear side towards the case) and turned
into palm_unit.py's by `Behind`. Places: palm_layout.py. Sources: palm.sources.md, "Inside"."""

import math

import geo
import pipeline as pl
from bits import Kit
from machines import palm_layout as lay
from machines import palm_unit as unit

try:
    import bpy
    from mathutils import Matrix, Vector
except ImportError:
    bpy = Matrix = Vector = None


class Behind(Kit):
    """A kit whose x is u, y is z and z the height over the rear side of the board."""

    def __init__(self, uv, rects):
        super().__init__(uv, rects)
        self.turn = Matrix(((-1, 0, 0, 0), (0, 0, 1, lay.TOP), (0, 1, 0, 0), (0, 0, 0, 1)))

    def make(self, name, mat, angle=40):
        ob = super().make(name, mat, angle)
        ob.data.transform(self.turn)
        return ob


def slab(name, pts, w0, w1, box, rect, back, uv, mat, holes=()):
    """Printed board: outline in u, z; `rect` is the picture of its rear side over `box`, `back` that of the other or a patch."""
    ob = geo.prism(name, [(-u, z) for u, z in pts], "y", lay.TOP + w0, lay.TOP + w1, mat)
    if holes:
        geo.cut(
            ob,
            [geo.cylinder("h", r, lay.TOP + w0 - 1, lay.TOP + w1 + 1, "y", None, (-u, z), 18) for u, z, r in holes],
            mat,
        )
    at = pl.layer(ob.data, "art").data
    x0, z0, x1, z1 = box
    for f in ob.data.polygons:
        f.use_smooth = False
        side = f.normal.y
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            s, t = (-c.x - x0) / (x1 - x0), (c.z - z0) / (z1 - z0)
            if side > 0.5:
                a = rect
            elif side < -0.5 and not isinstance(back, str):
                a, s = back, 1 - s
            else:
                at[li].uv = uv["pcbedge" if abs(side) < 0.5 else back]
                continue
            at[li].uv = (a[0] + (a[2] - a[0]) * s, a[1] + (a[3] - a[1]) * t)
    return ob


def legs(k, n, pitch, half, reach, wide, h, col="silver"):
    """Two rows of gull-wing legs along y, their feet from `half` outwards."""
    for s in (-1, 1):
        for i in range(n):
            y = (i - (n - 1) / 2) * pitch
            a, b, c = s * (half - 0.05), s * (half + reach * 0.4), s * (half + reach)
            q = [(a, h), (b, h), (b + s * 0.12, 0.14), (c, 0.14)]
            for (x0, z0), (x1, z1) in zip(q, q[1:], strict=False):
                j = k._add(
                    [(x0, y - wide / 2, z0), (x1, y - wide / 2, z1), (x1, y + wide / 2, z1), (x0, y + wide / 2, z0)]
                )
                k.poly([j, j + 1, j + 2, j + 3] if s > 0 else [j + 3, j + 2, j + 1, j], col)


def small_part(k, u, z, ln, w, lying, look, base=0.0):
    k.at(u, z, base, 0 if lying else 90)
    h = 0.55 if look == "res" else 0.85
    k.box(ln * 0.62, w * 0.92, h, look, z=0.05)
    for s in (-1, 1):
        k.box(ln * 0.2, w * 0.92, h + 0.04, "silver", x=s * ln * 0.4, z=0.05)


def processor(m, uv, rects):
    k = Behind(uv, rects)
    cu, cz, side, h = lay.CPU
    for r in (0, 90):
        k.at(cu, cz, 0, r)
        legs(k, 36, 0.5, side / 2, 1.0, 0.24, 0.7, "silver")
        if r:  # the lower row lies under amber tape: it is the row at -x after the turn
            for f in range(len(k.t) - 36 * 6, len(k.t) - 36 * 3):
                k.t[f] = [uv["amber"]] * len(k.t[f])
    k.at(cu, cz)
    k.box(side, side, 0.65, "chip", z=0.1, taper=0.0)
    k.box(side, side, h - 0.75, "chip", z=0.75, taper=0.18, top="f_cpu")
    return k.make("bits_cpu", m["bits"])


def coil(k, u, z, r, dot):
    k.at(u, z)
    k.box(2 * r + 1.0, 2 * r * 0.8, 0.5, "chip", taper=0.2)
    k.tube(
        [
            (r * 0.95, 0.5),
            (r, 0.7),
            (r, 1.2),
            (r * 0.8, 1.25, "winding"),
            (r * 0.8, 2.5),
            (r, 2.55),
            (r, 3.1),
            (r * 0.94, 3.3),
        ],
        "coil",
        "z",
        24,
    )
    if dot:
        k.at(u - 0.2, z + 1.0).tube([(1.5, 3.3), (1.4, 3.36)], "white", "z", 18)
    else:
        k.label("f_coil", r * 1.3, r * 1.3, z=3.32)


def tantal(k, u, z, ln, w, h, col, dark):
    k.at(u, z)
    k.box(ln * 0.78, w, h * 0.5, col, z=0.1)
    k.box(ln * 0.78, w, h * 0.5, col, z=0.1 + h * 0.5, taper=0.14)
    for s in (-1, 1):
        k.box(ln * 0.13, w * 0.62, h * 0.5, "silver", x=s * ln * 0.44, z=0.0, taper=0.05)
    k.box(0.9, w - 0.35, 0.02, "silver" if dark else "winding", x=(-1 if dark else 1) * ln * 0.3, z=0.1 + h)


def memory_socket(k):
    """72 contacts; two arms with the spring latches that hold the card."""
    x0, z0, x1, z1 = lay.CARD
    lo, hi = lay.CARD_Y
    mid = 2.4
    k.at(mid, 83.6)
    k.box(63.0, 5.2, lo - 0.1, "cream", floor=True)
    k.at(mid, 82.45).box(63.0, 2.9, hi + 0.15, "cream", taper=0.05)
    k.at(mid, 83.75).box(63.0, 5.3, 0.95, "cream", z=hi + 0.08, taper=0.12, floor=True)
    for i in range(18):  # slots over the contacts
        k.at(-19 + 2.54 * i, 83.4).box(0.5, 2.8, 0.02, "creamlow", z=hi + 1.03)
    for s, u in ((-1, -29.5), (1, 34.2)):
        k.at(u, 90.8).box(2.3, 24.6, 3.0, "cream", taper=0.08)
        k.box(0.35, 10.0, 0.02, "black", y=5.6, z=3.0)
        k.at(u, 103.6).box(2.6, 4.6, 3.7, "cream", taper=0.25)
        k.at(u + s * 0.5, 105.6).box(1.9, 2.2, 3.4, "cream", taper=0.35)
        k.at((x0 + 0.05) if s < 0 else (x1 - 0.05), 102.4).box(
            1.7, 2.0, 0.75, "cream", z=hi + 0.06, taper=0.3, floor=True
        )
    for i in range(72):
        col = "amber" if i > 23 else "silver"
        k.at(-19.92 + 0.635 * i, 79.7).box(0.3, 2.3, 0.35, col, taper=0.04)


def display_socket(k):
    """P2: pale body, brown lid, twenty legs, open to the left."""
    u, z0, z1 = lay.SOCKET2
    mid, ln = (z0 + z1) / 2, z1 - z0
    k.at(u + 2.7, mid)
    k.box(5.0, ln, 1.45, "cream", taper=0.05)
    k.box(5.6, ln - 1.4, 0.9, "brown", x=0.0, z=2.0, taper=0.08, floor=True)
    k.box(1.0, ln, 1.0, "cream", x=2.3, z=1.4)
    for s in (-1, 1):
        k.box(3.0, 1.7, 2.3, "cream", x=-1.0, y=s * (ln / 2 + 0.75), taper=0.1)
    n, p = lay.P2_PINS
    for i in range(n):
        k.at(u + 6.6, mid + (i - (n - 1) / 2) * p).box(2.8, 0.36, 0.32, "silver", taper=0.03)


def board(m, uv, rects):
    ob = slab(
        "bits_board",
        lay.BOARD,
        -lay.THICK,
        0,
        lay.BOARD_BOX,
        rects["board"][0],
        rects["boardfront"][0],
        uv,
        m["bits"],
        lay.HOLES,
    )
    k = Behind(uv, rects)
    memory_socket(k)
    display_socket(k)
    for q in lay.SMALL:
        small_part(k, *q)
    for u, z, ln, w, h, col in lay.TANTALS:
        tantal(k, u, z, ln, w, h, col, col != "tantal")
    for q in lay.COILS:
        coil(k, *q)
    u, z, r, h = lay.CAN
    k.at(u, z).tube(
        [(r * 0.9, 0.4), (r, 0.8), (r, h - 0.7), (r * 0.93, h - 0.35)], "black", "z", 28
    )  # black sleeve, bare metal lid
    k.tube([(r * 0.84, h - 0.4), (r * 0.82, h - 0.05), (r * 0.76, h)], "silver", "z", 28)
    k.box(2.0, 7.0, 0.25, "silver", y=2.6, z=h)
    k.box(1.7, 0.3, h, "silver", y=6.1, z=0.2)
    k.box(1.7, 2.0, 0.3, "solder", y=7.2)
    k.box(1.7, 3.0, 0.3, "silver", y=-5.6, z=0.05)
    u, z, ln, r = lay.CRYSTAL
    k.at(u, z, r + 0.05).tube(
        [(r * 0.8, -ln / 2), (r, -ln / 2 + 0.3), (r, ln / 2 - 0.25), (r * 0.8, ln / 2)], "silver", "x", 16
    )
    for s in (-1, 1):
        k.at().wire(
            [
                (u - ln / 2, z + s * 0.35, r),
                (u - ln / 2 - 1.2, z + s * 0.6, r * 0.8),
                (u - ln / 2 - 2.0, z + s * 0.6, 0),
            ],
            0.17,
            "silver",
        )
    u, z, a = lay.SWITCH  # reset, behind the small hole in the label
    k.at(u, z).box(a, a, 2.4, "steel", taper=0.15)
    k.box(a - 0.9, a - 0.9, 0.06, "brown", z=2.4)
    k.tube([(1.75, 2.45), (1.75, 2.75), (1.5, 2.95)], "silver", "z", 20)
    for x in (-2.2, 2.2):
        for y in (-3.9, 3.9):
            k.box(1.0, 1.4, 0.3, "silver", x=x, y=y)
    # voltage converter, transistors, diode, the serial line driver
    k.at(-27.3, 21.3, 0, 90)
    legs(k, 4, 1.27, 1.95, 1.1, 0.42, 0.9)
    k.box(3.9, 4.9, 1.5, "chip", z=0.12, taper=0.12)
    k.at(23.9, 13.7, 0, 90)
    legs(k, 10, 0.65, 2.65, 1.2, 0.3, 0.9)
    k.at(23.9, 13.7).box(7.4, 5.2, 1.6, "chip", z=0.12, taper=0.14, top="f_serial")
    for u, z, w, d in (
        (-28.6, 12.2, 1.5, 2.9),
        (31.8, 16.6, 1.6, 2.9),
        (36.2, 17.6, 1.6, 2.4),
        (-29.4, 41.3, 1.6, 2.9),
    ):
        k.at(u, z).box(w, d, 1.0, "chip", z=0.08, taper=0.1)
        for y in (-0.95, 0.95):
            k.box(0.9, 0.45, 0.25, "silver", x=-w / 2 - 0.4, y=y)
        k.box(0.9, 0.45, 0.25, "silver", x=w / 2 + 0.4)
    k.at(-17.8, 34.4).box(4.2, 3.0, 2.0, "chip", z=0.1, taper=0.15)
    for s in (-1, 1):
        k.box(0.7, 1.6, 0.9, "silver", x=s * 2.4)
    # contrast control under its wheel, five legs
    k.at(31.7, 57.7).tube([(1.4, 0.0), (1.4, 0.35)], "chip", "z", 14)
    k.tube([(1.1, 2.7), (0.9, 2.95)], "silver", "z", 14)
    for u, z in lay.VR1:
        k.at(u - 1.4, z).box(2.6, 0.8, 0.28, "silver", taper=0.04)
    for (u, z), c in zip(lay.J1, ("solder", "solder"), strict=True):
        k.at(u, z).tube([(0.85, 0), (0.6, 0.45), (0.2, 0.6)], c, "z", 12)
    # springs' wires to their joints
    for (u, z), zs in zip(lay.SPRINGS, (39.1, 26.5), strict=True):
        k.at().wire(
            [(-13.4, zs + 3.6, 0.7), (-14.4, zs + 3.4, 1.0), (-15.8, z + 1.2, 0.9), (u, z + 1.0, 0.3)],
            0.32,
            "silver",
            6,
        )
        for dz in (-1.3, 1.3):
            k.at(u, z + dz).tube([(1.2, 0), (0.9, 0.45), (0.3, 0.65)], "solder", "z", 12)
    return [ob, k.make("bits_onboard", m["bits"])]


def memory_card(m, uv, rects):
    x0, z0, x1, z1 = lay.CARD
    lo, hi = lay.CARD_Y
    zn, r = lay.NOTCH
    arc = [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in range(-90, 91, 18)]
    n = [(x0 + 1.7, z0), (x1, z0), *((x1 - p, zn + q) for p, q in arc), (x1, z1), (x0, z1)]
    n += [*((x0 + p, zn - q) for p, q in arc), (x0, z0 + 3.9), (x0 + 1.7, z0 + 3.9)]
    ob = slab("bits_card", n, lo, hi, lay.CARD, rects["card"][0], "darkgreen", uv, m["bits"])
    k = Behind(uv, rects)
    z, w, h = lay.RAM
    for _, u in lay.RAMS:
        k.at(u, z, hi)
        legs(k, 16, 1.27, w / 2, 1.0, 0.45, 0.6)
        k.box(w, h, 1.05, "chip", z=0.06, taper=0.1, top="f_ram")
    u, z, w, h = lay.ROM
    k.at(u, z, hi)
    legs(k, 22, 0.8 * 0.93, w / 2, 1.0, 0.32, 0.6)
    k.box(w, h, 1.05, "chip", z=0.06, taper=0.1, top="f_rom")
    for u, z in ((-22.4, 92.4), (-12.8, 92.4), (-7.8, 92.4), (2.0, 92.4), (7.4, 91.4), (-2.0, 92.5)):
        small_part(k, u, z, 2.6, 1.2, 1, "ccap", hi)
    small_part(k, -2.0, 90.7, 2.6, 1.2, 1, "res", hi)
    k.at(-17.4, 91.4, hi).box(2.2, 3.0, 0.8, "chip", z=0.05, taper=0.08)
    for x, y in ((-1.7, -0.95), (-1.7, 0.95), (1.7, -0.95), (1.7, 0), (1.7, 0.95)):
        k.box(1.0, 0.45, 0.2, "silver", x=x, y=y)
    return [ob, k.make("bits_oncard", m["bits"])]


def display(m, uv, rects):
    """Touch glass with its border, the LCD behind its upper part and the driver board on that. Thicknesses: ESTIMATE."""
    k = Kit(uv, rects)  # here in palm_unit's own frame
    x0, z0, x1, z1 = -34.6, 21.5, 36.4, 112.8
    g = geo.prism("bits_glass", [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], "y", -15.8, -14.7, m["bits"])
    at = pl.layer(g.data, "art").data
    r = rects["digitizer"][0]
    for f in g.data.polygons:
        f.use_smooth = False
        for li in f.loop_indices:
            c = g.data.vertices[g.data.loops[li].vertex_index].co
            s, t = (c.x - x0) / (x1 - x0), (c.z - z0) / (z1 - z0)
            at[li].uv = (
                (r[0] + (r[2] - r[0]) * s, r[1] + (r[3] - r[1]) * t)
                if f.normal.y < -0.5
                else uv["lcdside" if f.normal.y > 0.5 else "glassedge"]
            )
    for lo, hi, col in (((-31.5, -14.7, 47.8), (33.5, lay.DRIVER_Y[0], 111.0), "lcdside"),):
        c = [(a + b) / 2 for a, b in zip(lo, hi, strict=True)]
        k.at(c[0], c[1], lo[2]).box(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2], col, floor=True)
    return [g, k.make("bits_lcd", m["bits"]), *driver(m, uv, rects)]


def driver(m, uv, rects):
    """Driver board of the LCD: two chips on brown tape, a row of six parts, three small chips, resistors; the flat lead starts here."""
    pic, w0, w1 = rects["disprear"][0], *(y - lay.TOP for y in lay.DRIVER_Y)
    low = [(-35.8, 22.3), (34.0, 22.3), (34.0, 47.2), (-35.8, 47.2)]
    out = [
        slab("bits_driver", lay.DRIVER, w0, w1, lay.REAR, pic, "lcdside", uv, m["bits"]),
        slab("bits_backing", low, w0 - 1.5, w0 - 1.1, lay.REAR, pic, "lcdside", uv, m["bits"]),
    ]
    k = Behind(uv, rects)
    # upper tape with its chip, folded over the edge; the pale strip is its foot
    k.at(-1.5, 104.6, w1).box(34.6, 14.6, 0.5, "tape", taper=0.05)
    k.box(18.0, 2.0, 0.35, "coil", y=1.6, z=0.5, taper=0.1)
    k.box(23.0, 0.9, 0.05, "silver", y=-3.6, z=0.5)
    k.at(-1.0, 96.2, w1).box(24.6, 2.8, 0.45, "white")
    k.at(25.4, 74.6, w1).box(7.6, 27.4, 0.5, "tape", taper=0.05)
    k.box(1.8, 17.0, 0.35, "coil", x=0.6, z=0.5, taper=0.1)
    k.at(20.4, 75.2, w1).box(2.8, 21.4, 0.45, "white")
    k.at(31.4, 74.6, w1).box(3.6, 27.4, 0.55, "brown", taper=0.05)
    k.at(25.6, 94.6, w1).box(15.6, 3.0, 0.9, "chip", taper=0.1)
    k.at(27.4, 101.0, w1).box(11.4, 5.4, 0.3, "flex")
    for u, z in lay.DRIVES:
        k.at(u, z, w1).box(3.0, 3.4, 1.1, "bead", taper=0.1)
        for s in (-1, 1):
            k.box(2.6, 1.2, 0.3, "silver", y=s * 2.4)
    for u, z, ln, w, n in lay.SOPS:
        k.at(u, z, w1, 90)
        legs(k, n, 1.1, w / 2 - 0.1, 1.2, 0.42, 0.8)
        k.at(u, z, w1).box(ln, w - 0.3, 1.4, "chip", z=0.12, taper=0.12)
    for u, z in lay.PASSIVES:
        small_part(k, u, z, 1.8, 1.1, 1, "res", w1)
    for u in (-31.5, -25.5, -20.0):
        k.at(u, 49.9, w1).box(2.0, 2.2, 0.5, "solder", taper=0.4)
    k.at(-19.6, 63.4, w1).box(2.0, 21.0, 0.6, "cream", taper=0.05)
    k.at(-27.1, 63.4, w1 + 0.12).box(13.8, 20.0, 0.16, "flex")
    return [*out, k.make("bits_driven", m["bits"])]


def flat_lead(m, uv, rects):
    """The white lead from the driver board round the edge of the main board into P2; it passes under the stylus."""
    k = Kit(uv, rects)
    way = [
        (26.4, -5.62),
        (29.6, -5.7),
        (31.7, -6.0),
        (33.0, -6.95),
        (34.5, -8.1),
        (36.0, -9.1),
        (36.7, -10.5),
        (36.0, -11.4),
        (34.8, -11.8),
        (33.8, -11.9),
    ]
    z0, z1 = 53.4, 73.4
    u0, v0, u1, v1 = rects["flex"][0]
    ln = [0.0]
    for a, b in zip(way, way[1:], strict=False):
        ln.append(ln[-1] + math.dist(a, b))
    off = []
    for i in range(len(way)):
        a, b = Vector(way[max(i - 1, 0)]), Vector(way[min(i + 1, len(way) - 1)])
        d = (b - a).normalized()
        off.append((way[i][0] - d.y * 0.16, way[i][1] + d.x * 0.16))
    for pts, back in ((way, 0), (off, 1)):
        for i in range(len(way) - 1):
            a, b = pts[i], pts[i + 1]
            q = [(*a, z0), (*b, z0), (*b, z1), (*a, z1)]
            s, t = (u0 + (u1 - u0) * ln[j] / ln[-1] for j in (i, i + 1))
            w = [(s, v0), (t, v0), (t, v1), (s, v1)]
            j = k._add(q if back == 0 else q[::-1])
            k.poly([j, j + 1, j + 2, j + 3], w if back == 0 else w[::-1])
    return [k.make("bits_flex", m["bits"])]


def keypad(m, uv, rects, buttons):
    """The closed model's buttons on their mat, with rings and black contact pills on its rear. Heights ESTIMATE."""
    k = Kit(uv, rects)
    k.at(-2.6, -8.9, 8.6).box(67.8, 0.9, 11.2, "mat", floor=True)
    k.at(0.9, -8.9, 5.2).box(14.0, 0.88, 4.0, "mat", floor=True)
    pills = [(x, unit.BUTTON_Z) for _, x in unit.BUTTONS]
    for x, z in pills:
        k.at(x, -8.45, z).tube([(4.4, 0.0), (4.3, 0.04)], "matring", "y", 28)
        k.tube([(3.7, 0.04), (3.6, 0.06)], "mat", "y", 28)
    for x, z in (*pills, *((x, z) for x in (-0.6, 2.4) for z in (16.0, 8.3))):
        k.at(x, -8.45, z).tube([(1.15, 0.0), (1.15, 0.09), (0.9, 0.12)], "black", "y", 18)
    new = [k.make("bits_mat", m["bits"])]
    for _, x in unit.BUTTONS:
        new.append(geo.loft("stem", [geo.xz([(x + r * math.cos(i * math.pi / 16), unit.BUTTON_Z + r * math.sin(i * math.pi / 16)) for i in range(32)], y) for r, y in ((4.15, -14.0), (4.15, -10.6), (4.5, -10.2), (4.5, -9.3))], m["button"]))  # fmt: skip
    for cz, up in ((16.0, True), (8.3, False)):
        new.append(geo.prism("stem", unit.arched(cz, up), "y", -14.0, -9.3, m["button"]))
    return [*buttons, *new]


def aaa(m, uv, rects, z, flip):
    """An AAA cell, 44.5 x 10.5 mm by the standard, a little shorter here to clear the springs. Its sleeve is a plain made-up one."""
    k = Kit(uv, rects)
    ob = k.at(-14.2, -6.75, z)
    ob.tube([(4.6, -21.5), (5.05, -21.2), (5.05, 21.2), (4.6, 21.5)], "cellblack", "x", 32, "cell")
    ob.tube([(4.2, -21.75), (4.2, -21.4)], "steel", "x", 24)
    ob.tube([(4.4, 21.4), (4.4, 21.6), (1.9, 21.65), (1.9, 22.3), (1.6, 22.4)], "steel", "x", 24)
    o = k.make("bits_cell", m["bits"])
    if flip:
        geo.move(o, (0, 0, 0), (0, 180, 0), (-14.2, -6.75, z))
    return [o]


def sounder(m, uv, rects):
    """Piezo disc: brass with a pale ceramic layer towards the board, amber film behind."""
    u, z, r = lay.SOUNDER
    k = Behind(uv, rects)
    w = -lay.TOP - 2.62
    k.at(u, z, w, 0, 0, 180)
    k.tube([(r, 0.0), (r, 0.12)], "kapton", "z", 40)
    k.tube([(r - 0.05, 0.12), (r - 0.05, 0.3)], "brass", "z", 40)
    k.tube([(r * 0.7, 0.3), (r * 0.69, 0.42)], "piezo", "z", 36)
    for x, y in ((r - 3.8, 0.8), (r - 1.2, -1.0)):
        k.at(u + x, z + y, w - 0.3, 0, 0, 180).tube([(0.75, 0), (0.55, 0.5), (0.15, 0.65)], "solder", "z", 10)
    return [k.make("bits_sounder", m["bits"])]
