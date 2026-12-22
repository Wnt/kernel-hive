"""The ZX81 opened: the RAM pack comes off and apart, the case halves part, the main board leaves the upper half, its large parts
leave the board. The case, the keyboard sheet, the sockets and the pack's connector are the closed machine's own objects
(`openable.closed`). Places: zx81_layout.py; pictures: zx81_inart.py; sources: zx81.sources.md, "Inside".

The machine is held together as the real one: five screws from below pass the board into posts of the UPPER half, and two short ones
hold the board to that half, so the base comes off first and the board stays with the lid.
ESTIMATE: heights of the small parts, the solder side of the RAM pack's board, the lengths of the screws, how the tails fold."""

import math

import bits
import geo
import openable as op
import pipeline as pl
from commodore import swatch
from machines import place
from machines import zx81_case as case
from machines import zx81_inart as pictures
from machines import zx81_layout as lay
from machines import zx81_ram as ram

try:
    import bpy
    from mathutils import Matrix, Vector
except ImportError:
    bpy = Matrix = Vector = None

ZB, X, Y = lay.ZB, lay.X, lay.Y


class Kit(bits.Kit):
    """The kit with leads whose faces look outwards: the shared `wire` turns them inwards, and the baked shade then makes them black."""

    def wire(self, pts, r=0.35, col="pin", n=4):
        rings = []
        for i, p in enumerate(pts):
            d = Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)])
            s = d.cross(Vector((0.31, 0.52, 0.79))).normalized()
            u = d.cross(s).normalized()
            rings.append(
                self._add(
                    [
                        Vector(p) + (s * math.cos(math.tau * k / n) + u * math.sin(math.tau * k / n)) * r
                        for k in range(n)
                    ]
                )
            )
        for a, b in zip(rings, rings[1:], strict=False):
            for i in range(n):
                j = (i + 1) % n
                self.poly([a + i, a + j, b + j, b + i], col)


def open_art(a):
    return pictures.artwork(a)


def stem(o):
    return o.name.split(".")[0]


def take(obs, *names):
    """Remove the objects with these names from the list and return them."""
    out = [o for o in obs if stem(o) in names]
    obs[:] = [o for o in obs if o not in out]
    return out


def materials(a):
    keep = {n: bpy.data.materials[n] for n in ("case", "void", "plate")}
    sheet = {n: pl.material(n, "#ffffff", r, tex=f"{a}/{f}.png") for n, r, f in (
        ("board", 0.42, "zx81_board"), ("under", 0.36, "zx81_under"), ("ramtop", 0.42, "zx81_ramtop"), ("ramunder", 0.36, "zx81_ramunder"), ("bits", 0.46, "zx81_inside"))}  # fmt: skip
    return (
        keep
        | sheet
        | {"tin": pl.material("tin", "#b3aea6", 0.36, 0.8), "sink": pl.material("sink", "#b4b7ba", 0.4, 0.85)}
    )


# --- main board -------------------------------------------------------------------------------


def slab(name, pts, z0, z1, holes, uv, m, top, under, edge):
    """Board with holes; both faces take their picture from the place, seen from above."""
    ob = geo.prism(name, pts, "z", z0, z1, m[top])
    geo.cut(ob, [geo.cylinder("h", r, z0 - 2, z1 + 2, "z", None, (x, y), 12) for x, y, r in holes], m[top])
    ob.data.materials.clear()
    for n in (top, under, "bits"):
        ob.data.materials.append(m[n])
    lay_ = pl.layer(ob.data, "art").data
    for f in ob.data.polygons:
        f.material_index = 0 if f.normal.z > 0.5 else 1 if f.normal.z < -0.5 else 2
        f.use_smooth = False
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            lay_[li].uv = uv(c.x, c.y) if f.material_index < 2 else edge
    return ob


def board(m, uv):
    x0, x1, y0, y1 = X(0), X(lay.W), Y(lay.H), Y(0)
    k0, k1, kd = X(lay.KEY[0]), X(lay.KEY[1]), Y(lay.KEY[2])
    pts = [(x0, y0), (x1, y0), (x1, y1), (k1, y1), (k1, kd), (k0, kd), (k0, y1), (x0, y1)]
    return slab("bits_board", pts, lay.Z0, ZB, [(x, y, 1.8) for x, y in lay.HOLES],
                lambda x, y: (lay.px(x) / lay.W, 1 - lay.py(y) / lay.H), m, "board", "under", uv["pcbedge"])  # fmt: skip


def disc(k, x, y, z, dia, turned, lean, col="disc"):
    was = k.uv["disc"]
    k.uv["disc"] = k.uv[col]
    k.at(x, y, z, 90 * turned).disc(dia, lean, 2.2)
    k.uv["disc"] = was


def loop(k, a, b, z, h):
    """Bent lead from the top of a standing part over to its own hole."""
    top = z + h
    q = [
        (a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s, top + e)
        for s, e in ((0, -0.3), (0.12, 1.0), (0.45, 1.6), (0.82, 0.9), (1, -1.0))
    ]
    k.at().wire([*q, (*b, z - 0.2)], 0.3)


def transistor(k, x, y, z, rz=0):
    k.at(x, y, z, rz)
    pts = [(2.4 * math.cos(t), 2.4 * math.sin(t)) for t in (math.radians(-35 + 250 * i / 8) for i in range(9))]
    for z0, z1 in ((2.4, 7.0),):
        n = k._add([(px, py, q) for q in (z0, z1) for px, py in pts])
        for i in range(9):
            j = (i + 1) % 9
            k.poly([n + i, n + j, n + 9 + j, n + 9 + i], "transistor")
        k.poly([n + 9 + i for i in range(9)], "transistor")
    for q in (-1.27, 0, 1.27):
        k.wire([(q * 1.4, 0, -0.2), (q, 0, 2.6)], 0.25)


def small_parts(m, uv, rects):
    """All that is soldered to the board and stays there."""
    k = Kit(uv, rects)
    for x0, y0, x1, y1, bands in lay.AXIAL:
        a, b = (X(x0), Y(y0)), (X(x1), Y(y1))
        k.at((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, ZB, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
        k.axial(6.4, 1.2, math.dist(a, b), strip="res_" + bands)
    for x, y0, y1 in lay.DIODES:
        k.at(X(x), (Y(y0) + Y(y1)) / 2, ZB, 90).axial(3.8, 0.85, Y(y0) - Y(y1), strip="diode")
    for i, (x0, y0, x1, y1) in enumerate(lay.STANDING):
        a, b = (X(x0), Y(y0)), (X(x1), Y(y1))
        k.at(*a, ZB + 0.6, i * 40).tube(
            [(0.7, 0), (1.2, 0.5), (1.2, 5.9), (0.7, 6.4)], "resistor", "z", 8, "res_" + ("rry", "rrr", "bkr")[i % 3]
        )
        loop(k, a, b, ZB, 6.8)
    for x, y, dia, turned, lean in lay.DISCS:
        disc(k, X(x), Y(y), ZB, dia, turned, lean)
    x, y, dia, turned, lean = lay.GREEN_DISC
    disc(k, X(x), Y(y), ZB, dia, turned, lean, "discgreen")
    for i, (x, y, dia, h, col) in enumerate(lay.CANS):
        k.at(X(x), Y(y), ZB, 200, 0, (7, -4)[i]).can(dia, h, "bluecan" if col == "blue" else "cap", "can_" + col, 1.0)
    for x, y in lay.TRANSISTORS:
        transistor(k, X(x), Y(y), ZB, 180)
    for x, y, ln, turned in lay.SIPS:
        k.at(X(x), Y(y), ZB, 90 * turned)
        k.box(ln, 1.7, 5.4, "sip", z=1.6, taper=0.5, floor=True)
        for i in range(round(ln / 2.54)):
            k.box(0.5, 0.3, 1.8, "pin", x=(i - (round(ln / 2.54) - 1) / 2) * 2.54)
    for ref, x, pins, socket, sy, wide in ((c[1], c[2], c[4], c[6], c[7], c[5]) for c in lay.CHIPS):
        ln, w = max(socket, pins) / 2 * 2.54, 15.24
        k.at(X(x), Y(sy), ZB)
        for s in (-1, 1):
            k.box(3.2, ln + 0.6, 3.6, "socket", x=s * w / 2)
            k.box(w - 3.2, 2.2, 3.0, "socket", y=s * (ln / 2 - 0.8))
            for i in range(round(ln / 2.54)):
                k.box(1.3, 1.5, 0.05, "pin", x=s * w / 2, y=-ln / 2 + 1.27 + i * 2.54, z=3.6)
    for cx, cy, n in (lay.KEYS5, lay.KEYS8):  # sockets for the membrane's tails, open at the top
        w = n * 2.54 + (5.0 if n == 5 else 4.4)
        k.at(X(cx), Y(cy), ZB)
        for s in (-1, 1):
            k.box(w, 1.7, 8.0, "socket", y=s * 1.75)
            k.box(1.4, 1.8, 8.0, "socket", x=s * (w / 2 - 0.7))
        k.box(w - 2.8, 1.8, 3.0, "black")
        for i in range(n):
            k.box(1.3, 0.35, 5.0, "pin", x=(i - (n - 1) / 2) * 2.54, y=0.72, z=2.6)
        for i in range(n + 1):  # ribs on its front
            k.box(0.9, 0.8, 6.6, "socket", x=(i - n / 2) * 2.54, y=-2.9)
    k.at(X(lay.SINK_SCREW[0]), Y(lay.SINK_SCREW[1]), lay.Z0, 0, 180).tube(
        [(4.6, 0), (4.6, 0.5), (3.2, 0.5), (3.2, 2.7), (1.5, 2.7), (1.5, 3.4)], "plate", "z", 6
    )
    done = set()
    for x, y in [*pictures.pads(), *pictures.jack_pads()]:  # solder joints underneath
        if (round(x / 9), round(y / 9)) not in done:
            done.add((round(x / 9), round(y / 9)))
            k.at(X(x), Y(y), lay.Z0, 0, 180).tube([(0.85, 0), (0.6, 0.45), (0.25, 1.0)], "solder", "z", 5)
    return k.make("bits_small", m["bits"])


def chips(m, uv, rects):
    out = {}
    for name, ref, x, y, pins, *_ in lay.CHIPS:
        k = Kit(uv, rects)
        k.at(X(x), Y(y), ZB).dip(pins, 15.24, ref, False, 3.6)
        out[name] = [k.make("bits_" + name, m["bits"])]
    return out


def jacks(m, uv, obs):
    """Behind each threaded collar a black block with two bent springs on top."""
    k = Kit(uv)
    for y in case.JACKS.values():
        k.at(-64.6, y, ZB).box(9.6, 11.2, 8.6, "socket")
        for x in (-4.4, 0, 4.4):
            k.at(-64.6 + x, y, ZB).box(0.9, 11.2, 10.4, "socket")
        for s in (-1, 1):
            k.at(-64.6 + 2.2 * s, y, ZB + 8.6)
            pts = [(-5.0, 0.2), (-2.2, 0.9), (-0.6, 1.5), (0.8, 0.8), (5.2, 1.0)]
            n = k._add([(e, py, pz) for py, pz in pts for e in (-1.35, 1.35)])
            for i in range(len(pts) - 1):
                k.poly([n + 2 * i, n + 2 * i + 1, n + 2 * i + 3, n + 2 * i + 2], "steel")
            k.box(2.7, 0.3, 1.4, "steel", y=5.2, z=-0.4)
    return [*obs, k.make("bits_jacks", m["bits"])]


def modulator(m, uv, rects, obs):
    """ASTEC UM1233: folded tin can with a lid whose edge is cut into tabs."""
    x0, x1, y0, y1, h = lay.CAN
    w, d, cx, cy, z = x1 - x0, y1 - y0, (x0 + x1) / 2, (y0 + y1) / 2, ZB + 0.3
    out = [geo.box("can", (w - 0.8, d - 0.8, h - 0.5), (cx, cy, z), m["tin"], 0.3, 1), geo.box("lid", (w, d, 0.7), (cx, cy, z + h - 0.7), m["tin"], 0.3, 1),
           geo.box("panel", (w - 7.0, d - 9.6, 0.5), (cx - 0.4, cy, z + h - 0.15), m["tin"], 0.24, 2)]  # fmt: skip
    for n, along in ((3, True), (5, False)):
        ln = (w if along else d) / n
        for i in range(n):
            at = (i - (n - 1) / 2) * ln
            for s in (-1, 1):
                size, pos = (
                    ((ln - 1.5, 0.45, 4.6), (cx + at, cy + s * (d / 2 - 0.22)))
                    if along
                    else ((0.45, ln - 1.5, 4.6), (cx + s * (w / 2 - 0.22), cy + at))
                )
                out.append(geo.box("tab", size, (*pos, z + h - 5.0), m["tin"], 0))
    k = Kit(uv, rects)
    top = z + h + 0.5
    k.at(cx - 1.7, cy + 0.6, top).label("astec", 15.2, 30.0)
    k.at(cx + 6.2, cy + 14.2, top - 0.08).tube(
        [(2.6, 0), (2.6, 0.02)], "black", "z", 16
    )  # the tuning hole, half under the label
    k.at(X(263), y0 - 6.0, z + 5.0).tube([(0.5, -1.0), (2.4, 0), (2.5, 4.6), (1.7, 5.0), (1.7, 6.4)], "sleeve", "y", 12)
    k.at().wire([(X(263), y0 - 6.6, z + 5.0), (X(270), y0 - 8.4, z + 3.4), (X(275), y0 - 9.2, ZB - 0.2)], 0.35)
    k.at(X(110), y0 - 0.6, z + 6.0).tube([(4.4, -0.9), (4.6, -0.2), (4.6, 0.8)], "ceramic", "y", 16)
    k.at().wire([(X(150), y0 - 1.4, z + 6.0), (X(160), y0 - 3.2, z + 4.0), (X(160), y0 - 4.0, ZB - 0.2)], 0.35)
    for o in obs:  # the gasket sits on the can, the socket's sleeve reaches back to it
        if stem(o) == "gasket":
            geo.move(o, (x0 + 67.05, 0, 0))
        elif stem(o) == "sleeve":
            for v in o.data.vertices:
                v.co.x = max(v.co.x, 0) if v.co.x > 0 else min(v.co.x, x0 + 0.2)
        elif stem(o) in ("insul", "bore"):
            for v in o.data.vertices:
                v.co.x = min(v.co.x, x0 + 0.2)
    return [*out, k.make("bits_modulator", m["bits"]), *obs]


def regulator(m, uv, rects):
    """7805 screwed flat on the tongue of its heat sink, whose plate lies in front of the board under the keyboard."""
    tx0, tx1, ty = lay.SINK["tongue"]
    px0, px1, py1, py0 = lay.SINK["plate"]
    th = lay.SINK["th"]
    pts = [(px0, py0), (px1, py0), (px1, py1), (tx1, py1), (tx1, ty), (tx0, ty)]
    plate = geo.prism("sink", pts, "z", ZB + 0.05, ZB + 0.05 + th, m["sink"], 0.25, 1)
    k = Kit(uv, rects)
    x, y, z = X(lay.REGULATOR[0]), Y(lay.REGULATOR[1]), ZB + th + 0.05
    sx, sy = X(lay.SINK_SCREW[0]), Y(lay.SINK_SCREW[1])
    k.at((x + sx) / 2 + 1.4, y, z).box(sx - x + 9.0, 10.2, 1.3, "plate", floor=True)
    k.at(x, y, z).box(9.0, 10.2, 4.4, "transistor", top="reg", taper=0.35)
    k.at(sx, sy, z + 1.3).tube([(4.1, 0), (4.1, 1.7), (3.5, 2.2)], "plate", "z", 18)
    k.at(sx, sy, z + 1.3, -28).box(7.4, 0.9, 0.04, "black", z=2.2)
    for q in (-2.54, 0, 2.54):
        k.at(x, y + q, 0).wire([(-4.4, 0, z + 2.4), (-6.4, 0, z + 2.4), (-7.0, 0, ZB + 1.0), (-7.0, 0, ZB - 0.2)], 0.42)
    return [plate, k.make("bits_regulator", m["bits"])]


# --- case ---------------------------------------------------------------------------------------


def post(m, x, y, z0, z1, r, void_at=None, ribs=0.0):
    out = [geo.cylinder("post", r, z0, z1, "z", m["case"], (x, y), 16)]
    if ribs:
        for t in (math.radians(45), math.radians(135)):  # they stand askew to the case
            u, v = (math.cos(t), math.sin(t)), (-math.sin(t), math.cos(t))
            pts = [
                (x + u[0] * a + v[0] * b, y + u[1] * a + v[1] * b)
                for a, b in ((-ribs / 2, -0.5), (ribs / 2, -0.5), (ribs / 2, 0.5), (-ribs / 2, 0.5))
            ]
            out.append(geo.prism("rib", pts, "z", z0 + 1.2, z1, m["case"]))
    if void_at is not None:
        out.append(geo.cylinder("hole", r * 0.45, void_at - 0.03, void_at + 0.03, "z", m["void"], (x, y), 12))
    return out


def upper(m, obs, plain):
    """Screw posts and the slot the tails come in by, under the rear edge of the keyboard sheet."""
    ob = next(o for o in obs if stem(o) == "caps_upper")
    geo.cut(ob, [geo.box("t", (52.4, 3.0, 9), (50.55, 66.0, 15), None, 0)], m["case"])
    case.soften(ob)
    new = []
    for x, y in [*lay.CASE_SCREWS[:3], *lay.BOARD_SCREWS]:
        new += post(m, x, y, ZB + 0.05, case.top(y) - 2.3, 2.3, ZB + 0.03, 6.2)
    for x, y in lay.CASE_SCREWS[3:]:
        new += post(m, x, y, 8.3, case.top(y) - 2.9, 2.2, 8.28, 6.0)
    plain(new)
    return [*obs, *new]


def lower(m, obs, plain):
    """Posts that carry the board, and the holes of the three screws under the feet."""
    ob = next(o for o in obs if stem(o) == "lower")
    geo.cut(ob, [geo.cylinder("t", 2.7, -4, 3.3, "z", None, q, 18) for q in lay.CASE_SCREWS[2:]], m["void"])
    new = []
    for i, (x, y) in enumerate([*lay.CASE_SCREWS, *lay.GUIDES]):
        new += post(
            m,
            x,
            y,
            2.4 if i > 4 else 3.4,
            lay.Z0 - 0.05 if i not in (3, 4) else 8.25,
            3.2,
            (lay.Z0 - 0.02 if i not in (3, 4) else 8.28),
        )
        if i < 5:
            new.append(geo.cylinder("collar", 4.0, 2.4, 3.8, "z", m["case"], (x, y), 16))
    new.append(geo.box("ledge", (58, 8.6, 1.4), (-25.5, 164.0, 2.4), m["case"], 0.2, 1))
    for x, y in ((-59.8, 161.7), (-59.8, 123.8)):
        new += post(m, x, y, 2.4, lay.Z0 - 0.05, 2.4, lay.Z0 - 0.02)
    plain(new)
    return [*obs, *new]


def screws(m, uv, places, z, length, r, name):
    """Black self-tapping screws, heads down."""
    k = Kit(uv)
    for x, y in places:
        k.at(x, y, z).tube(
            [
                (r * 0.8, 0),
                (r, 0.35),
                (r, 0.8),
                (1.25, 1.3),
                *((1.25 if i % 2 else 1.0, 1.3 + i * (length - 3.4) / 12) for i in range(1, 13)),
                (0.2, length),
            ],
            "screwdark",
            "z",
            10,
        )
        k.at(x, y, z, 0, 180)
        for w, d in ((r * 1.3, 0.55), (0.55, r * 1.3)):
            k.box(w, d, 0.02, "void" if "void" in uv else "black")
    return k.make(name, m["bits"])


def membrane(m, uv, rects):
    """The two printed tails: together through the slot, folded once under the lid, then each down into its socket."""
    x0, w = 24.7, 51.7
    way = [
        (66.0, 22.5),
        (66.3, 20.8),
        (68.4, 19.9),
        (72.0, 20.8),
        (78.0, 22.7),
        (85.5, 23.3),
        (89.8, 22.4),
        (91.2, 21.0),
        (90.0, 19.7),
        (86.0, 19.2),
        (79.0, 19.0),
    ]
    ends = [(74.0, 18.9), (72.2, 18.4), (71.5, 17.2), (71.5, 12.4)]
    k = Kit(uv, rects)
    u0, v0, u1, v1 = rects["tails"][0]
    vm = (v0 + v1) / 2

    def ribbon(rows):
        for side in (0.0, 0.16):  # both faces
            for (a, ya, za), (b, yb, zb) in zip(rows, rows[1:], strict=False):
                n = Vector((0, -(zb - za), yb - ya)).normalized() * side
                q = [(a[0], ya, za), (a[1], ya, za), (b[1], yb, zb), (b[0], yb, zb)]
                q = [(p[0], p[1] + n.y, p[2] + n.z) for p in q]
                t = [(u0 + (u1 - u0) * (p[0] - x0) / w, vm) for p in q]
                if not side:
                    q, t = q[::-1], t[::-1]
                i = k._add(q)
                k.poly([i, i + 1, i + 2, i + 3], t)

    ribbon(
        [((x0 + (2.5 if i > 2 else 0.0), x0 + w - (6.0 if i > 2 else 1.5 * i)), y, z) for i, (y, z) in enumerate(way)]
    )
    for a, b in ((x0 + 3.4, x0 + 18.8), (x0 + 21.3, x0 + 44.0)):
        ribbon([((a, b), y, z) for y, z in [way[-1], *ends]])
    return k.make("bits_tails", m["bits"])


# --- 16K RAM pack --------------------------------------------------------------------------------


def pack_board(m, uv, rects):
    """Built lying, parts up, then stood behind the connector: u runs to the left as seen from the front."""
    ob = slab(
        "bits_ramboard",
        lay.ROUT,
        -1.6,
        0,
        [(x, y, 1.6) for x, y in lay.RHOLES],
        lambda x, y: (x / lay.RW, y / lay.RH),
        m,
        "ramtop",
        "ramunder",
        uv["pcbedge"],
    )
    k = Kit(uv, rects)
    for _, x, y, pins, lines, colour in lay.RCHIPS:
        chip = k.uv["chip"]
        if colour == "blue":
            k.uv["chip"] = k.uv["bluechip"]
        k.at(x, y, 0).dip(pins, 7.62, "r_" + lines[0])
        k.uv["chip"] = chip
    for x, y, turned in lay.RAXIAL:
        k.at(x, y, 0, 90 * turned).axial(4.6, 1.3, 9.6, "black")
    for i, (x, y, dia, h) in enumerate(lay.RCANS):
        k.at(x, y, 0, 90 + 50 * i, 0, (-6, 4, 5, -5, 6)[i]).can(dia, h, "bluecan", "can_blue")
    x, y = lay.RCOIL
    k.at(x, y, 0).box(13.0, 11.5, 1.8, "former", taper=0.3)
    k.at(x, y, 0).tube(
        [(3.6, 1.8), (5.6, 1.9), (5.6, 3.0), (4.4, 3.2), (4.4, 6.6), (5.6, 6.8), (5.6, 8.0), (5.0, 8.4)],
        "coil",
        "z",
        20,
    )
    for x, y in ((56.6, 38.0), (60.6, 37.2)):
        transistor(k, x, y, 0, 30)
    for x, y, t in ((54.0, 36.4, 60), (57.4, 34.0, 80), (61.0, 41.4, 20), (43.2, 38.4, 0)):
        k.at(x, y, 0, t).axial(4.0, 0.9, 7.6, strip="res_rrr")
    for i in range(23):
        if i != 2:
            for v in (3.6, 8.4):
                k.at(58.44 - i * 2.54, v, 0).tube([(0.75, 0), (0.35, 0.8)], "solder", "z", 5)
    for _, x, y, pins, _, _ in lay.RCHIPS:
        for q in (-3.81, 3.81):
            for i in range(pins // 2):
                k.at(x + q, y + (i - (pins / 2 - 1) / 2) * 2.54, -1.6, 0, 180).tube(
                    [(0.75, 0), (0.3, 0.8)], "solder", "z", 5
                )
    out = [ob, k.make("bits_ramparts", m["bits"])]
    stand = Matrix(((-1, 0, 0, 35.4), (0, 0, 1, 5.7), (0, 1, 0, 2.4), (0, 0, 0, 1)))
    for o in out:
        o.data.transform(stand)
    return out


def pack_front(m, obs, plain):
    ob = next(o for o in obs if stem(o) == "ramfront")
    geo.cut(ob, [geo.box("t", (60.9, 14.0, 10.6), (ram.CX, 0, 2.1), None, 0)], m["case"])  # the connector passes here
    new = [
        geo.box("notch", (11.6, 1.4, 12.4), (-31.9, 7.7, 0.4), m["case"], 0),
        geo.box("notch", (12.2, 7.6, 1.2), (-32.2, 3.8, ram.FOOT), m["case"], 0),
    ]
    new += [geo.cylinder("post", 3.0, 2.0, 4.0, "y", m["case"], (x, 18.3), 16) for x in (-30.0, 29.8)]
    plain(new)
    return [*obs, *new]


def pack_rear(m, obs, plain):
    new = []
    for x, z, y0 in ((-30.0, 18.3, 6.2), (29.8, 18.3, 6.2), (-32.6, 71.6, 12.2), (32.6, 71.6, 12.2)):
        new.append(geo.cylinder("post", 2.8, y0, ram.D - 2.0, "y", m["case"], (x, z), 16))
        new.append(geo.cylinder("hole", 1.2, y0 - 0.03, y0 + 0.03, "y", m["void"], (x, z), 12))
    plain(new)
    return [*obs, *new]


def pack_screws(m, uv, obs, places, y, sign, length, name):
    """The closed model's screw heads with the shanks they really have."""
    k = Kit(uv)
    for x, z in places:
        k.at(x, y, z, 0, 0, -90 if sign < 0 else 90)
        k.tube(
            [(1.3, 0), *((1.3 if i % 2 else 1.0, 0.6 + i * (length - 2.0) / 12) for i in range(1, 13)), (0.2, length)],
            "screwdark",
            "z",
            10,
        )
    return [*obs, *place([k.make(name, m["bits"])], (0, 0, 0))]


# --- the whole -------------------------------------------------------------------------------------


def open_kit(a, arts):
    from machines import zx81 as machine

    c = op.closed(machine.build(a, arts), "system", "ram")
    m = materials(a)
    uv, rects = {k: tuple(v) for k, v in arts["in_uv"].items()}, arts["in"]
    r = rects["r_SN74LS157N"][0]
    uv["bluechip"] = (r[0] + (r[2] - r[0]) * 0.08, r[1] + (r[3] - r[1]) * 0.05)
    home, away = machine.AT_PC, tuple(-q for q in machine.AT_PC)
    packed, unpacked = machine.AT_RAM, tuple(-q for q in machine.AT_RAM)

    def plain(obs):
        swatch(obs, arts["swatch"], m["plate"])

    base, top = place(c["system"], away), place(c["panel_top"], away)
    front, rear = place(c["ram"], unpacked), place(c["panel_ramback"], unpacked)
    for obs in (take(base, "board", "way", "screw", "cross", "jackbody"), take(front, "ramskirt")):  # made anew
        for o in obs:
            bpy.data.objects.remove(o)
    feet = take(base, "foot")
    mouths = take(base, "jack", "collar")
    phono = take(base, "gasket", "sleeve", "insul", "bore")
    film = take(top, "film")
    plug = take(front, "edgeblock", "key", "way")
    front_screws, rear_screws = take(front, "ramscrew", "cross"), take(rear, "ramscrew", "cross")
    ic = chips(m, uv, rects)

    pc = {
        "base": lower(m, base, plain), "feet": feet, "screws_case": [screws(m, uv, lay.CASE_SCREWS, 2.4, 16.0, 2.4, "bits_screws")],
        "panel_top": upper(m, top, plain), "keyboard": [*film, membrane(m, uv, rects)],
        "screws_board": [screws(m, uv, lay.BOARD_SCREWS, 5.9, 9.0, 2.4, "bits_boardscrews")],
        "mainboard": [board(m, uv), small_parts(m, uv, rects)], "rf_modulator": modulator(m, uv, rects, phono), "connector_jacks": jacks(m, uv, mouths),
        "regulator": regulator(m, uv, rects), **ic,
    }  # fmt: skip
    pack = {
        "panel_ramfront": pack_front(m, front, plain), "panel_ramrear": pack_rear(m, rear, plain), "ram_board": [*pack_board(m, uv, rects), *plug],
        "screws_ramfront": pack_screws(m, uv, front_screws, ((-30.0, 18.3), (29.8, 18.3)), 0.2, -1, 14.0, "bits_ramscrews"),
        "screws_ramrear": pack_screws(m, uv, rear_screws, ((-32.6, 71.6), (32.6, 71.6)), ram.D - 0.8, 1, 24.0, "bits_ramscrews"),
    }  # fmt: skip
    for g in pc.values():
        place(g, home)
    for g in pack.values():
        place(g, packed)

    P, go = op.Part, op.move
    rx, ry, _ = packed
    lift = 62
    parts = [
        P("base", "Base", pc["base"], ao=(1024, 1024), note="Seven posts carry the main board. The slots let the heat of the regulator out."),
        P("feet", "Rubber feet", pc["feet"], [go(3, (0, 0, -46), (0.3, 0.65))], note="Three of the four feet hide a screw."),
        P("screws_case", "Case screws", pc["screws_case"], [go(3, (0, 0, -27), (0.6, 1))], note="Five screws; three of them are under the feet."),
        P("panel_top", "Upper case", pc["panel_top"], [go(4, (0, 0, 88)), go(6, (0, 0, 112), (0, 0.65)), go(6, (0, 112, 0), (0.45, 1))], ao=(1024, 1024),
          note="The main board is screwed to this half, not to the base."),
        P("keyboard", "Membrane keyboard", pc["keyboard"], [], "panel_top", note="A printed sheet glued to the case: forty keys without moving parts, read through two flexible tails."),
        P("mainboard", "Main board", pc["mainboard"], [go(4, (0, 0, 88))], ao=(2048, 2048), note="Issue One. Four chips do the work that took 21 in the ZX80."),
        P("screws_board", "Board screws", pc["screws_board"], [go(5, (0, 0, -34))], "mainboard"),
        P("rf_modulator", "TV modulator", pc["rf_modulator"], [go(7, (0, 0, 40))], "mainboard", note="Turns the picture into an aerial signal for an ordinary television."),
        P("connector_jacks", "Tape and power sockets", pc["connector_jacks"], [go(7, (0, 0, 22), (0, 0.45)), go(7, (-28, 0, 0), (0.4, 1))], "mainboard",
          note="EAR and MIC go to a cassette recorder. The 9 V supply uses the same kind of plug."),
        P("regulator", "Voltage regulator and heat sink", pc["regulator"], [go(7, (0, 0, 20), (0, 0.35)), go(7, (-58, -34, 0), (0.3, 1))], "mainboard",
          note="Makes 5 volts from the 9 volts of the power supply; the plate under the keyboard carries the heat away."),
        P("ic_ula", "ULA", pc["ic_ula"], [go(7, (0, 0, 34), (0, 0.8))], "mainboard", note="Ferranti chip made for Sinclair. It draws the picture together with the processor."),
        P("ic_cpu", "Z80A processor", pc["ic_cpu"], [go(7, (0, 0, 42), (0.1, 0.9))], "mainboard", note="Here NEC's version, the D780C-1, at 3.25 MHz."),
        P("ic_rom", "ROM", pc["ic_rom"], [go(7, (0, 0, 28), (0.15, 1))], "mainboard", note="8 KB: Sinclair BASIC and all the rest of the system."),
        P("ic_ram", "1 KB RAM", pc["ic_ram"], [go(7, (0, 0, 34), (0.2, 1))], "mainboard", note="All the memory of a ZX81 without a RAM pack."),
        P("panel_ramfront", "RAM pack, front", pack["panel_ramfront"], [go(1, (0, 48, 0), (0, 0.55)), go(1, (112, 0, 0), (0.5, 1)), go(3, (0, 0, -lift), (0, 0.4))], ao=(512, 512)),
        P("screws_ramfront", "Front screws", pack["screws_ramfront"], [go(2, (0, -34, 0), (0, 0.3))], "panel_ramfront"),
        P("panel_ramrear", "RAM pack, rear", pack["panel_ramrear"], [go(2, (0, 58, 0), (0.2, 0.45)), go(2, (0, 0, 176), (0.42, 0.72))], "panel_ramfront", ao=(512, 512)),
        P("screws_ramrear", "Rear screws", pack["screws_ramrear"], [go(2, (0, 34, 0), (0, 0.3))], "panel_ramrear"),
        P("ram_board", "16 KB RAM board", pack["ram_board"], [go(2, (0, 38, 0), (0.25, 0.5)), go(2, (0, 0, 88), (0.48, 0.76)), op.hinge(2, (rx, ry + 5, 0), (0, 0, 1), 180, (0.74, 1))],
          "panel_ramfront", ao=(512, 512), note="Eight memory chips of 16 kilobits, sixteen times the memory of the computer itself."),
    ]  # fmt: skip
    return {
        "parts": parts,
        "steps": lay.STEPS,
        "replaces": ["system", "ram"],
        "at": (0, 0, 0),
        "motions": [go(3, (0, 0, lift), (0, 0.4))],
    }
