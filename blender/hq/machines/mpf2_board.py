"""The three boards of the MPF-II and all that stands on them, for mpf2_open.py. Places: mpf2_layout.py; pictures: mpf2_inart.py.
Frame of the machine (mm) as in mpf2_case.py. ESTIMATE: heights of the parts, backs of the rear sockets, the speaker's basket."""

import math

import geo
import pipeline as pl
from bits import Kit
from machines import mpf2_inart as pictures
from machines import mpf2_layout as lay

ZB, Z0, X, Y = lay.ZB, lay.Z0, lay.X, lay.Y
SOCKET = 3.6  # height of a chip socket


def slab(name, pts, z0, z1, holes, m, top, under, edge):
    """Board with holes. `top` and `under`: (material, function from x, y to a place on its sheet)."""
    ob = geo.prism(name, pts, "z", z0, z1, m["bits"])
    if holes:
        geo.cut(ob, [geo.cylinder("h", r, z0 - 2, z1 + 2, "z", None, (x, y), 14) for x, y, r in holes], m["bits"])
    ob.data.materials.clear()
    names = list(dict.fromkeys((top[0], under[0], "bits")))
    for n in names:
        ob.data.materials.append(m[n])
    at = pl.layer(ob.data, "art").data
    for f in ob.data.polygons:
        side = top if f.normal.z > 0.5 else under if f.normal.z < -0.5 else None
        f.material_index = names.index(side[0] if side else "bits")
        f.use_smooth = False
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            at[li].uv = side[1](c.x, c.y) if side else edge
    return ob


def on_sheet(rect, x0, x1, y0, y1):
    """Place on a sheet: the picture in `rect` covers x0..x1, y0..y1 of the machine."""
    a, b, c, d = rect
    return lambda x, y: (a + (c - a) * (x - x0) / (x1 - x0), b + (d - b) * (y - y0) / (y1 - y0))


def between(k, x0, y0, x1, y1, fx, fy, z):
    """Origin half way between two pads, x along the line; returns their distance."""
    a, b = (fx(x0), fy(y0)), (fx(x1), fy(y1))
    k.at((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
    return math.dist(a, b)


def bead(k, x, y, z, big=1.0, way=-140):
    """Dipped tantalum capacitor: a drop on two leads that leans over the board."""
    k.at(x + 1.2, y + 1.3, z)
    for s in (0, -2.5):
        k.wire([(0, s, -0.2), (0, s, 1.0), (-0.9 * big, s * 0.4 - 0.4, 2.6)], 0.25)
    k.at(x + 0.9, y + 0.4, z + 2.2, way, 0, 58)
    r = 2.3 * big
    k.tube(
        [
            (r * 0.3, 0),
            (r * 0.62, 0.8 * big),
            (r * 0.95, 2.2 * big),
            (r, 3.2 * big),
            (r * 0.82, 4.5 * big),
            (r * 0.42, 5.3 * big),
        ],
        "bead",
        "z",
        10,
    )


def disc(k, x0, y0, x1, y1, dia, lean, fx, fy, z, col="disc"):
    between(k, x0, y0, x1, y1, fx, fy, z)
    was, k.uv["disc"] = k.uv["disc"], k.uv[col]
    k.disc(dia, lean, 2.3)
    k.uv["disc"] = was


def lying(k, a, b, dia, look):
    """Electrolytic on its side between the points a and b."""
    r, ln = dia / 2, math.dist(a, b)
    k.at((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, a[2] + r + 0.2, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
    h = ln / 2
    k.tube(
        [
            (r * 0.86, -h, "black"),
            (r, 0.3 - h),
            (r, 0.9 - h),
            (r * 0.92, 1.5 - h),
            (r, 2.1 - h),
            (r, h - 0.4),
            (r * 0.88, h, "captop"),
        ],
        "bluecan",
        "x",
        12,
        look,
    )
    for s in (-1, 1):
        k.wire([(s * h, 0, 0), (s * (h + 0.9), 0, 0), (s * (h + 1.3), 0, -r - 0.4)], 0.28)


def transistor(k, x, y, z, rz=0, lean=0):
    """Small plastic transistor; `lean` degrees laid over away from its flat."""
    for q in (-2.6, 0, 2.6):
        k.at(x, y, z, rz).wire([(q, 0, -0.2), (q * 0.7, 0, 1.2), (q * 0.5, 0.3 if lean else 0, 2.6)], 0.24)
    k.at(x, y, z + (2.2 if lean else 2.4), rz, 0, -lean)
    pts = [(2.4 * math.cos(t), 2.4 * math.sin(t)) for t in (math.radians(-35 + 250 * i / 8) for i in range(9))]
    n = k._add([(px, py, q) for q in (0, 4.7) for px, py in pts])
    for i in range(9):
        j = (i + 1) % 9
        k.poly([n + i, n + j, n + 9 + j, n + 9 + i], "transistor")
    k.poly([n + 9 + i for i in range(9)], "transistor")
    k.poly([n + i for i in reversed(range(9))], "transistor")


def axials(k, table, fx, fy, z, big=False):
    for x0, y0, x1, y1, look in table:
        span = between(k, x0, y0, x1, y1, fx, fy, z)
        if look == "diode":
            k.axial(min(3.6, span * 0.6), 0.85, span, strip="a_diode", n=6)
        elif look == "coil":
            k.axial(min(6.4, span * 0.72), 1.35, span, strip="a_coil")
        else:
            k.axial(8.2 if big else min(6.4, span * 0.72), 1.6 if big else 1.15, span, strip="a_" + look)


def joints(k, places, fx, fy, z):
    done = set()
    for x, y in places:
        q = (round(x / 8), round(y / 8))
        if q not in done:
            done.add(q)
            k.at(fx(x), fy(y), z, 0, 180).tube([(0.8, 0), (0.28, 0.9)], "solder", "z", 4)


def cross_screw(k, x, y, z, ln, r=2.7, col="steel"):
    k.at(x, y, z).tube([(r, 0), (r, 0.8), (r * 0.82, 1.6), (r * 0.35, 2.0)], col, "z", 14)
    for w, d in ((r * 1.1, 0.55), (0.55, r * 1.1)):
        k.box(w, d, 0.03, "void", z=1.98)
    k.at(x, y, z, 0, 180).tube(
        [(1.4, 0), *((1.4 if i % 2 else 1.15, i * ln / 11) for i in range(1, 11)), (0.3, ln)], col, "z", 8
    )


def hexagonal(k, x, y, z, h, r=2.9):
    k.at(x, y, z, 15).tube([(r, 0), (r, h), (1.5, h, "void"), (1.45, h - 0.02, "void")], "brass", "z", 6)


# --- main board ---------------------------------------------------------------------------------------


def board(m, uv, sheets):
    x0, x1, y0, y1 = lay.X0, lay.X1, lay.FRONT, lay.REAR
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0 + 5, y1), (x0 + 5, 236.0), (x0, 236.0)]
    holes = [(*c, 3.4) for c in lay.CORNERS] + [(X(x), Y(y), 1.6) for x, y in lay.SCREWS]
    top = lambda x, y: ((lay.px(x) - lay.PX) / lay.W, 1 - (lay.py(y) - lay.PY) / lay.H)  # noqa: E731
    return slab(
        "bits_board",
        pts,
        Z0,
        ZB,
        holes,
        m,
        ("board", top),
        ("cards", on_sheet(sheets["under"], x0, x1, y0 - 0.0, y1)),
        uv["pcbedge"],
    )


def small_parts(m, uv, rects):
    """All that is soldered to the main board and stays there."""
    k = Kit(uv, rects)
    axials(k, lay.AXIAL, X, Y, ZB)
    axials(k, lay.BIG_AXIAL, X, Y, ZB, True)
    for x, y in lay.BEADS:
        bead(k, X(x), Y(y), ZB)
    for x, y in lay.BIGBEADS:
        bead(k, X(x), Y(y), ZB, 1.35, 200)
    for q in lay.DISCS:
        disc(k, *q, X, Y, ZB)
    for x, a, b, dia in lay.LYING:
        lying(k, (X(x), Y(a), ZB), (X(x), Y(b), ZB), dia, "l_can22")
    for x, y, dia, h, way, lean in lay.CANS:
        lift = dia / 2 * math.sin(math.radians(lean)) + 0.4
        k.at(X(x), Y(y), ZB + lift, way, lean).can(dia, h, "bluecan", None, 0)
    for x, y, rz in lay.TRANSISTORS:
        transistor(k, X(x), Y(y), ZB, rz)
    for x, y in lay.SIPS:
        k.at(X(x), Y(y), ZB, 0, 0, -9).box(28.4, 1.9, 8.6, "sip", z=0.9, taper=0.15, floor=True)
        k.quad([(9, 0.97, 4.6), (-9, 0.97, 4.6), (-9, 0.97, 7.6), (9, 0.97, 7.6)], "sip")
        for i in range(11):
            k.box(0.5, 0.3, 1.2, "pin", x=(i - 5) * 2.54, z=-0.2)
    x, y, w, d, turn = lay.CRYSTAL
    k.at(X(x), Y(y), ZB, turn).box(w, d, 3.6, "crystalgrey", z=0.3, top="crystalgrey", taper=0.7, floor=True)
    k.label("xtal", w * 0.8, d * 0.62, z=3.93)
    x, y, n, _ = lay.ROWS[0]  # strip the keyboard's lead ends in
    k.at(X(x), Y(y) - (n - 1) * 1.27, ZB).box(2.4, n * 2.54, 2.6, "cream", taper=0.2)
    x, y, n, _ = lay.ROWS[1]  # socket of the colour card
    k.at(X(x), Y(y) - (n - 1) * 1.27, ZB).box(2.5, n * 2.54, 8.4, "black", taper=0.1)
    for i in range(n):
        k.box(0.9, 0.9, 0.03, "void", y=(i - 4.5) * 2.54, z=8.4)
    for x, y in lay.SPACERS:
        hexagonal(k, x, y, ZB, lay.KZ0 - ZB - 0.02)
    hexagonal(k, X(lay.CARD_POST[0]), Y(lay.CARD_POST[1]), ZB, lay.ZC0 - ZB - 0.02)
    x, y = X(lay.FOOT[0]), Y(lay.FOOT[1])
    k.at(x, y, ZB).tube([(4.8, 0), (4.8, 2.2, "cream"), (4.8, 3.6), (4.4, 8.2), (3.0, 9.0)], "rubber", "z", 18)
    for w, d in ((3.4, 0.7), (0.7, 3.4)):
        k.box(w, d, 0.03, "void", z=9.0)
    for c in lay.CHIPS:  # sockets stay on the board
        if c[7]:
            pins, wide, lie = c[4], 15.24 if c[5] else 7.62, c[6]
            ln, half = pins / 2 * 2.54, wide / 2
            k.at(X(c[2]), Y(c[3]), ZB, -90 * lie)
            for s in (-1, 1):
                k.box(2.6, ln + 0.6, SOCKET, "socket", x=s * half)
                k.box(wide - 2.6, 1.6, SOCKET - 0.5, "socket", y=s * (ln / 2 - 0.5))
                for i in range(pins // 2):
                    k.box(1.3, 1.4, 0.05, "pin", x=s * half, y=-ln / 2 + 1.27 + i * 2.54, z=SOCKET)
    joints(k, pictures.pads(), X, Y, Z0)
    return k.make("bits_small", m["bits"])


def chips(m, uv, rects):
    """{part id: objects}; the chips without an id stay on the board."""
    kits = {}
    plain = uv["chip"]
    for name, _, x, y, pins, wide, across, socket, lines in lay.CHIPS:
        k = kits.setdefault(name, Kit(uv, rects))
        k.uv["chip"] = uv["eprom"] if name == "ic_rom" else uv["ceramic"] if name == "ic_hal" else plain
        z = ZB + (SOCKET if socket else 0.0)
        k.at(X(x), Y(y), z, -90 * across).dip(pins, 15.24 if wide else 7.62, "f_" + "|".join(lines))
        k.uv["chip"] = plain
    return {n: [k.make("bits_" + (n or "logic"), m["bits"])] for n, k in kits.items()}


def lamp_leads(m, uv):
    """The red lamp on its long leads; the dome is the closed model's."""
    k = Kit(uv)
    k.at(76.4, 204.9, 0).tube([(2.9, 25.6), (2.9, 26.5), (2.5, 26.6)], "led", "z", 14)
    for s in (-1.27, 1.27):
        k.at().wire([(76.4 + s, 204.9, 25.7), (76.4 + s, 204.9, 14), (74.0 + s, 203.4, ZB - 0.2)], 0.28)
    return k.make("bits_lamp", m["bits"])


def cartridge(m, uv, rects, obs):
    """Edge socket with its two rows of bent pins. `obs` is the closed model's body and face."""
    k = Kit(uv, rects)
    top = max(v.co.z for o in obs for v in o.data.vertices)
    k.at(-85.4, 197.15, top + 0.03, 90).label("sullins", 60, 3.4)
    k.at(-78.9, 197.15, ZB).box(3.4, 63.4, 9.0, "black", z=0.4, taper=0.3, floor=True)
    for i in range(25):
        y = 197.15 + (i - 12) * 2.54
        for px, z in ((148, 7.4), (120, 3.4)):
            k.at().wire([(-77.4, y, ZB + z), (X(px) - 0.6, y, ZB + z - 1.6), (X(px), y, ZB - 0.2)], 0.24, "goldpin")
    return [*obs, k.make("bits_cartpins", m["bits"])]


def headers(m, uv, obs):
    """The closed model's two pin rows, with the bent pins down to the board."""
    k = Kit(uv)
    for y, _ in lay.HEADS:
        for i in range(8):
            q = y + (i - 3.5) * 2.54
            for px, z in ((71, 10.78), (96, 13.32)):
                k.at().wire([(-81.2, q, z), (X(px), q, z), (X(px), q, ZB - 0.2)], 0.36, "pin")
    return [*obs, k.make("bits_headerpins", m["bits"])]


def rear_sockets(m, uv, rects, obs):
    """Backs of the rear sockets: power, EAR, MIC, the monitor's bracket, and the regulator beside it."""
    k = Kit(uv, rects)
    x, y = 67.7, 230.1
    k.at(x, 237.6, ZB).box(20.3, 15.0, 2.2, "black", floor=True)  # what carries the closed model's shell
    k.at(x + 0.4, 233.4, 20.52).label("qa", 13, 12)
    for i in range(5):
        q = x + (i - 2) * 3.6
        k.at(q, y, ZB).wire([(0, 0, 9.6), (0, -3.4, 8.8), (0, -5.0, 4.6), (0, -5.2, -0.2)], 0.4)
        if i < 4:
            k.at(q + 1.8, y, ZB).wire([(0, 0, 5.4), (0, -1.6, 4.9), (0, -2.4, 2.6), (0, -2.5, -0.2)], 0.4)
    for x in (-26.6, -38.0):  # 3.5 mm sockets: feet, contact spring on top
        k.at(x, 237.0, ZB).box(9.6, 14.0, 1.5, "black")
        k.at(x, 236.6, 18.92).box(6.2, 9.0, 0.35, "tin", y=-2.0)
        k.box(4.8, 4.6, 0.5, "tindark", y=3.8, taper=0.2)
        k.at(x, 235.8, 19.0, 0, 90).tube([(1.9, -2.6), (1.9, 2.6)], "tin", "z", 12)
        k.at(x, 229.7, ZB).box(4.6, 0.4, 12.0, "tin", floor=True)
    x, z = -53.0, 16.5
    y0 = 242.0  # monitor: a bent strip round the socket and the long middle contact
    k.at(x, y0, ZB).box(15.0, 0.6, 17.4, "tin", floor=True)
    for s in (-1, 1):
        a = x + s * 7.5
        k.at()
        for sx in (0.0, -s * 0.5):
            p = [
                (a + sx, y0, ZB + 0.1),
                (a + sx, y0 - 10.5, ZB + 0.1),
                (a + sx, y0 - 10.5, ZB + 6.0),
                (a + sx, y0, ZB + 17.4),
            ]
            n = k._add(p)
            f = [n, n + 1, n + 2, n + 3]
            k.poly(f if (s > 0) == (sx != 0.0) else f[::-1], "tin")
    k.at(x, 0, z).tube([(4.4, y0 - 1.6), (4.4, y0 + 1.0)], "tindark", "y", 18)
    k.at(x, 0, z).tube([(1.3, y0 - 12.5), (1.7, y0 - 11.5), (1.7, y0 - 1.6)], "tin", "y", 8)
    k.at(x, 0, 0).wire(
        [(0, y0 - 12.4, z), (0, y0 - 14.6, z - 2), (0, y0 - 20.5, ZB + 0.6), (0, y0 - 21.2, ZB - 0.2)], 0.6, "tin"
    )
    # regulator: black body, its tab with the hole standing towards the rear plate
    x = -70.6
    k.at(x, 234.6, ZB).box(10.0, 4.5, 9.2, "black", z=3.6, taper=0.3, floor=True)
    k.at(x, 237.2, ZB).box(10.0, 1.3, 15.4, "tan", z=3.6, floor=True)
    k.at(x, 0, ZB + 15.6).tube([(1.8, 236.5), (1.8, 236.54)], "void", "y", 12)
    for q in (-2.54, 0, 2.54):
        k.at(x + q, 234.6, ZB).box(0.8, 0.5, 4.0, "pin", z=-0.2)
    return [*obs, k.make("bits_rear", m["bits"])]


def modulator(m, uv, rects, obs):
    """Tin box with a lid whose skirt is cut into tabs; `obs` is the closed model's aerial socket."""
    x0, x1, y0, y1, h = lay.CAN
    w, d, cx, cy = x1 - x0, y1 - y0, (x0 + x1) / 2, (y0 + y1) / 2
    k = Kit(uv, rects)
    k.at(cx, cy, ZB).box(w - 1.0, d - 1.0, h - 0.6, "tindark", z=0.3, floor=True)
    k.box(w, d, 0.6, "tin", z=h - 0.6, top="canlid", floor=True)
    for n, along in ((7, True), (4, False)):
        ln = (w if along else d) / n
        for i in range(n):
            t = (i - (n - 1) / 2) * ln
            for s in (-1, 1):
                if along:
                    k.box(ln - 1.3, 0.4, 4.2, "tin", x=t, y=s * (d / 2 - 0.2), z=h - 4.8, floor=True)
                else:
                    k.box(0.4, ln - 1.3, 4.2, "tin", x=s * (w / 2 - 0.2), y=t, z=h - 4.8, floor=True)
    for i in range(6):
        k.at(x0 + 7 + i * 10.6, y0 + 1.2, Z0 - 1.2).box(0.7, 0.4, 3.4, "pin", floor=True)
    return [k.make("bits_modulator", m["tinbits"]), *obs]


def speaker(m, uv, rects):
    """Loudspeaker lying on its magnet, cone up."""
    x, y, r = lay.SPEAKER
    top = 25.6
    k = Kit(uv, rects)
    k.at(x, y, 0)
    k.tube(
        [
            (12.6, 11.4),
            (12.6, 13.0, "steel"),
            (13.8, 13.2, "magnet"),
            (13.8, 17.4, "steel"),
            (14.4, 17.5, "steel"),
            (14.4, 18.2, "steel"),
            (21.6, 22.6, "steel"),
            (25.8, 23.8, "rim"),
            (r, 24.0, "rim"),
            (r, top - 0.1, "rim"),
            (r - 0.5, top),
            (25.6, top - 0.6),
            (24.0, top - 1.0),
            (8.0, top - 5.8),
            (0.2, top - 5.9),
        ],
        "steel",
        "z",
        40,
    )
    u0, v0, u1, v1 = rects["speaker"][0]
    cu, cv, hu, hv = (u0 + u1) / 2, (v0 + v1) / 2, (u1 - u0) / 2, (v1 - v0) / 2
    rings = [
        (r - 0.5, top + 0.02),
        (26.0, top - 0.2),
        (25.0, top + 0.15),
        (24.0, top - 0.5),
        (8.2, top - 5.2),
        (7.0, top - 4.2),
        (4.0, top - 2.9),
    ]
    n, loops = 40, []
    for q, z in rings:
        loops.append(
            k._add([(q * math.cos(2 * math.pi * i / n), q * math.sin(2 * math.pi * i / n), z) for i in range(n)])
        )
    at = lambda q, i: (cu + hu * q / r * math.cos(2 * math.pi * i / n), cv + hv * q / r * math.sin(2 * math.pi * i / n))  # noqa: E731
    for (a, qa), (b, qb) in zip(zip(loops, rings, strict=True), zip(loops[1:], rings[1:], strict=True), strict=False):
        for i in range(n):
            j = (i + 1) % n
            k.poly([a + i, a + j, b + j, b + i], [at(qa[0], i), at(qa[0], i + 1), at(qb[0], i + 1), at(qb[0], i)])
    k.poly([loops[-1] + i for i in range(n)], [at(4.0, i) for i in range(n)])
    k.box(9.0, 5.0, 0.8, "tan", y=-21.2, z=20.6, floor=True)  # terminals under the edge: ESTIMATE
    for s in (-1, 1):
        k.box(1.4, 3.4, 0.4, "tin", x=s * 2.6, y=-22.6, z=20.2, floor=True)
    return [k.make("bits_speaker", m["bits"])]


# --- colour card ----------------------------------------------------------------------------------------


def card(m, uv, rects, sheets):
    cx, cy, z = lay.CX, lay.CY, lay.ZC
    x0, x1, y0, y1 = cx(lay.CX0), cx(lay.CX1), cy(lay.CY1), cy(lay.CY0)
    hx, hy, hr = lay.C_HOLE
    post = (X(lay.CARD_POST[0]), Y(lay.CARD_POST[1]))
    ob = slab("bits_card", geo.rrect(x1 - x0, y1 - y0, 1.6, 3, (x0 + x1) / 2, (y0 + y1) / 2), lay.ZC0, z, [(cx(hx), cy(hy), hr / 10.5), (*post, 1.6)], m,
              ("cards", on_sheet(sheets["cardtop"], x0, x1, y0, y1)), ("cards", on_sheet(sheets["cardunder"], x0, x1, y0, y1)), uv["pcbedge"])  # fmt: skip
    k = Kit(uv, rects)
    axials(k, lay.C_AXIAL, cx, cy, z)
    for x, y in lay.C_BEADS:
        bead(k, cx(x), cy(y), z)
    bead(k, cx(lay.C_BIGBEAD[0]) - 0.2, cy(lay.C_BIGBEAD[1]) - 1.4, z, 1.3, 180)
    for *q, col in lay.C_DISCS:
        disc(k, *q, cx, cy, z, col)
    for x, a, b, dia, along in lay.C_LYING:
        p, q = ((cx(a), cy(x), z), (cx(b), cy(x), z)) if along else ((cx(x), cy(a), z), (cx(x), cy(b), z))
        lying(k, p, q, dia, "l_can")
    for x, y, rz, lean in lay.C_TRANSISTORS:
        transistor(k, cx(x), cy(y), z, rz, lean)
    x, y, w, d = lay.C_CRYSTAL
    k.at(cx(x), cy(y), z).box(w, d, 4.6, "koyo", z=0.3, top="koyo", taper=0.8, floor=True)
    for s in (-1, 1):
        k.wire([(w / 2, s * 2.6, 1.4), (w / 2 + 1.6, s * 2.6, 1.4), (w / 2 + 2.0, s * 2.6, -0.2)], 0.25)
    for x, y in lay.C_POTS:
        k.at(cx(x), cy(y), z).tube(
            [(3.0, 0.4, "white"), (3.0, 3.0), (3.4, 3.1), (3.4, 5.6), (3.0, 6.0)], "black", "z", 16
        )
        for w, d in ((3.6, 0.9), (0.9, 3.6)):
            k.box(w, d, 0.03, "void", z=6.0)
    for x, y in lay.C_TRIMMERS:
        k.at(cx(x), cy(y), z).box(6.0, 7.2, 1.4, "white", z=0.4, taper=0.5, floor=True)
        k.tube([(2.9, 1.8), (2.9, 4.2), (2.0, 4.3, "steel"), (2.0, 4.8, "brass"), (1.2, 4.9, "brass")], "tan", "z", 16)
        k.box(2.0, 0.5, 0.03, "void", z=4.9)
    for x, y, pins, lines in lay.C_CHIPS:
        k.at(cx(x), cy(y), z).dip(pins, 7.62, "f_" + "|".join(lines))
    x, a, b = lay.C_ROW
    k.at(cx(x), (cy(a) + cy(b)) / 2, lay.ZC0, 0, 180).box(2.4, 25.4, 1.0, "black", floor=True)
    for i in range(10):
        k.at(cx(x), cy(a + (b - a) * i / 9), lay.ZC0, 0, 180).box(0.6, 0.6, 4.4, "goldpin", floor=True)
    joints(k, pictures.card_pads()[:-22], cx, cy, lay.ZC0)
    return [ob, k.make("bits_cardparts", m["bits"])]


# --- keyboard --------------------------------------------------------------------------------------------


def keyboard(m, uv, rects, sheets, obs):
    """Board, black housing and screws under the closed model's key plate and keys."""
    z = lay.KZ
    x0, x1, y0, y1 = -86.1, 86.1, 8.2, 93.6
    ob = slab(
        "bits_kb",
        lay.KEY_OUT,
        lay.KZ0,
        z,
        [*lay.KEY_HOLES, *((*p, 1.6) for p in lay.SPACERS)],
        m,
        ("cards", on_sheet(sheets["kbtop"], x0, x1, y0, y1)),
        ("cards", on_sheet(sheets["kbunder"], x0, x1, y0, y1)),
        uv["pcbedge"],
    )
    k = Kit(uv, rects)
    k.at(0.27, 50.4, z).box(158.6, 61.0, 7.2, "housing", taper=0.15)
    for x, y in lay.KEY_SCREWS:
        k.at(x, y, lay.KZ0, 0, 180).tube([(1.9, 0), (1.9, 0.5), (1.2, 1.1)], "steel", "z", 10)
        for w, d in ((2.2, 0.4), (0.4, 2.2)):
            k.box(w, d, 0.02, "void", z=1.1)
    x, a, b, n = lay.KEY_ROW
    for i in range(n):
        k.at(x, a + (b - a) * i / (n - 1), z).tube([(0.6, 0), (0.25, 0.9)], "solder", "z", 5)
    return [*obs, ob, k.make("bits_kbparts", m["bits"])]
