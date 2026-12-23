"""What the opened CRAY X-MP shows: module columns between their cold bars, one module in its layers, the bays of twisted pairs, the power
wedge under a seat. Small things go into a bits.Kit that samples the sheet of crayxmp_inside_art.py. Column frame: phi = 0, front -Y.
What each thing was drawn from: crayxmp.sources.md, "Inside"."""

import math
import random

import bits
import geo
import inside
from machines import crayxmp_layout as lay
from machines import crayxmp_slots as sl
from machines import crayxmp_wedge as wedge


def turned(k, phi, x=0.0, y=0.0, z=0.0, flip=False):
    """Set the kit's frame: column phi, then a place in it. `flip` turns the parts over about the y axis."""
    R, T = bits.Matrix.Rotation, bits.Matrix.Translation
    k.m = R(math.radians(phi), 4, "Z") @ T((x, y, z))
    if flip:
        k.m = k.m @ R(math.pi, 4, "Y")


def sub(rect, u0, v0, u1, v1):
    a, b, c, d = rect
    return (a + (c - a) * u0, b + (d - b) * v0, a + (c - a) * u1, b + (d - b) * v1)


def up(k, x0, x1, y0, y1, z, rect):
    """Printed face looking up."""
    k.quad([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], rect)


def ahead(k, x0, x1, z0, z1, y, rect):
    """Printed or plain face looking to the front."""
    if isinstance(rect, str):
        u, v = k.uv[rect]
        rect = (u, v, u, v)
    k.quad([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], rect)


def slab(k, x0, x1, y0, y1, z0, z1, col, floor=True):
    k.box(x1 - x0, y1 - y0, z1 - z0, col, (x0 + x1) / 2, (y0 + y1) / 2, z0, floor=floor)


# --- the module ----------------------------------------------------------


def copper(k, arts):
    """One cooling plate: copper sheet, tab in front with two rivets, step at one rear corner, the two contact arms."""
    w, y0, y1 = sl.PLATE
    h = sl.THICK / 2
    r = arts["in_copper"]
    slab(k, -w / 2, w / 2, y0, y1 - 5, -h, h, "xi_copper")
    slab(k, -w / 2, w / 2 - 5, y1 - 5, y1, -h, h, "xi_copper")
    slab(k, -sl.TAB / 2, sl.TAB / 2, 0, y0, -h, h, "xi_copper")
    for z in (h + 0.05, -h - 0.05):
        q = ((-w / 2, y0, z), (w / 2, y0, z), (w / 2, y1 - 5, z), (-w / 2, y1 - 5, z))
        t = ((-sl.TAB / 2, 0, z), (sl.TAB / 2, 0, z), (sl.TAB / 2, y0, z), (-sl.TAB / 2, y0, z))
        k.quad(q if z > 0 else q[::-1], r)
        k.quad(t if z > 0 else t[::-1], sub(r, 0, 0, 0.6, 0.1))
    for x in (-25, 25):
        s = k.m
        k.m = s @ bits.Matrix.Translation((x, 5.5, 0))
        k.tube([(2.2, -h - 0.7), (2.2, h + 0.7)], "xi_bright", n=8)
        k.m = s
    arms(k)


def arms(k):
    """The black arm at the left and the white one at the right, each with a metal lug at its end."""
    a, b = sl.ARM
    for s, col in ((-1, "xi_black"), (1, "xi_cream")):
        slab(k, *sorted((s * a, s * (a + 7))), 3, 21, -1.7, 1.7, col)
        slab(k, *sorted((s * (a + 7), s * b)), 3, 10, -1.7, 1.7, col)
        slab(k, *sorted((s * (b - 9), s * (b + 3))), 7, 14, -0.5, 2.1, "xi_bright")
        for x in (a + 4, a + 15, a + 26):
            up(k, s * x - 1.1, s * x + 1.1, 5.4, 7.6, 1.78, _dot(k, "xi_bright"))


def _dot(k, c):
    u, v = k.uv[c]
    return (u, v, u, v)


def circuit(k, arts, which, fine=0):
    """A board lying on the plane z = 0, face up, in the module's frame. fine 0: picture only; 1: chips stand on it; 2: leads and nuts too."""
    bw, bd = sl.BOARD
    r = arts["in_board_" + which]
    slab(k, -bw / 2, bw / 2, sl.B0, sl.B0 + bd, 0, sl.LAM, "xi_lam")
    up(k, -bw / 2, bw / 2, sl.B0, sl.B0 + bd, sl.LAM + 0.05, r)
    z = sl.LAM + 0.05
    cw, ch, ct = sl.CHIP
    if fine:
        for u, v in sl.chips(which):
            x, y = u - bw / 2, sl.B0 + bd - v
            x0, x1, y0, y1 = x - cw / 2, x + cw / 2, y - ch / 2, y + ch / 2
            n = k._add(
                [
                    (x0, y0, z + 0.3),
                    (x1, y0, z + 0.3),
                    (x1, y1, z + 0.3),
                    (x0, y1, z + 0.3),
                    (x0, y0, z + ct),
                    (x1, y0, z + ct),
                    (x1, y1, z + ct),
                    (x0, y1, z + ct),
                ]
            )
            for i in range(4):
                j = (i + 1) % 4
                k.poly([n + i, n + j, n + 4 + j, n + 4 + i], "xi_chip")
            t = sub(r, (x0 + bw / 2) / bw, (y0 - sl.B0) / bd, (x1 + bw / 2) / bw, (y1 - sl.B0) / bd)
            up(k, x0, x1, y0, y1, z + ct + 0.02, t)
            if fine < 2:
                continue
            for s, m in ((1, 4), (-1, 8)):
                for i in range(m):
                    px = x0 + 0.7 + (i * 2 if m == 4 else i) * (cw - 1.4) / 7
                    e = 1.9 if m == 4 or i % 2 == 0 else 1.0
                    ya = y1 if s > 0 else y0
                    q = [
                        (px - 0.22, ya, z + 1.1),
                        (px + 0.22, ya, z + 1.1),
                        (px + 0.22, ya + s * e, z + 0.1),
                        (px - 0.22, ya + s * e, z + 0.1),
                    ]
                    k.quad(q if s > 0 else q[::-1], _dot(k, "xi_lead"))
    if fine > 1:
        s = k.m
        for u, v in sl.NUTS:
            k.m = s @ bits.Matrix.Translation((u - bw / 2, sl.B0 + bd - v, z))
            k.tube([(2.0, 0), (2.0, 1.6)], "xi_bright", n=6)
            k.tube([(0.9, 1.6), (0.9, 2.6)], "xi_lead", n=6)
        k.m = s
    # connectors: black over the front edge, cream with gold pins at the rear
    slab(k, -57, 56, 10, 23.5, -0.2, 3.0, "xi_black")
    up(k, -57, 56, 10, 23.5, 3.05, arts["in_front"])
    slab(k, -bw / 2, bw / 2, 222.4, 230.6, -0.2, 3.0, "xi_cream")
    up(k, -bw / 2, bw / 2, 222.4, 230.6, 3.05, arts["in_rear"])
    for i in range(96):
        if i % 32 in (15, 31):
            continue
        x = -bw / 2 + 8 + i * (bw - 16) / 95
        k.quad(
            [(x - 0.4, 230.6, 1.5), (x + 0.4, 230.6, 1.5), (x + 0.4, 235.6, 1.5), (x - 0.4, 235.6, 1.5)],
            _dot(k, "xi_gold"),
        )


def plate_side(k, arts, phi, x, y, z, which, fine, under=False):
    """The board on one face of a copper plate whose middle lies at (x, y, z) of column phi."""
    keep = k.m
    turned(k, phi, x, y, z - sl.THICK / 2 if under else z + sl.THICK / 2, under)
    circuit(k, arts, which, fine)
    k.m = keep


def spacers(k):
    """Black posts between the two copper plates and the block that joins their boards."""
    g = sl.EDGE - sl.THICK
    for x, y in ((-82, 60), (82, 60), (-82, 200), (82, 200)):
        s = k.m
        k.m = s @ bits.Matrix.Translation((x, y, sl.THICK / 2))
        k.tube([(2.4, 0), (2.4, g)], "xi_black", n=8)
        k.m = s


# --- a column ------------------------------------------------------------


def lead(k, side, e, rng, red=True):
    """The red plug of the chassis lead on one arm: a sleeve on the lug and the wire that runs back into the column."""
    z = sl.edge_z(e)
    x = -116.5 if side < 0 else 84.0
    c = rng.choice(("xi_red", "xi_red", "xi_dred"))
    d = rng.uniform(-0.8, 0.8)
    slab(k, x + d, x + 9.5 + d, -713.5, -707.5, z - 2.1, z + 2.7, c)
    x1 = x - 2.5 if side < 0 else x + 12
    slab(k, min(x1, x + 4), max(x1, x + 4), -711.5, -709.5, z - 0.8, z + 0.8, "xi_white")


def column(k, i, arts, phi, pulled):
    """Everything fixed in an open column but its painted strips: cold bars, tabs of the plates, arms, plugs, shelves, foot plate."""
    rng = random.Random(100 + i)
    bare = sl.EMPTY[i] * sl.SHELF
    turned(k, phi)
    x0, x1 = sl.CELL
    z0, z1 = lay.STACK0, lay.STACK0 + sl.EDGES * sl.EDGE
    for a, b in ((x0 - 3, x0), (x1, x1 + 3)):
        slab(k, a, b, -703, sl.BACK, z0, z1, "xi_dim")
    ahead(k, x0, x1, z0, z1, sl.BACK, "xi_void")
    full = [e for e in range(bare, sl.EDGES) if e not in pulled]
    runs = []
    for e in full:
        if runs and runs[-1][1] == e:
            runs[-1][1] = e + 1
        else:
            runs.append([e, e + 1])
    for a, b in runs:  # closed faces of the stack, and the boards one sees through a gap
        za, zb = z0 + a * sl.EDGE, z0 + b * sl.EDGE
        ahead(k, x0, x1, za, zb, -699.0, "xi_void")
        turned(k, phi, sl.MID, sl.FRONT, 0)
        w, y0, y1 = sl.PLATE
        if b < sl.EDGES:
            up(k, -w / 2, w / 2, y0, y1, zb - 0.4, _dot(k, "xi_copper"))
            up(k, -76.2, 76.2, y0, 222, zb - 0.2, arts["in_board_a"])
        if a:
            q = arts["in_board_d"]
            k.quad([(76.2, y0, za + 0.2), (-76.2, y0, za + 0.2), (-76.2, 222, za + 0.2), (76.2, 222, za + 0.2)], q)
        turned(k, phi)
    m = sl.MID
    for e in full:
        z = sl.edge_z(e)
        h = sl.THICK / 2
        slab(k, m - sl.TAB / 2, m + sl.TAB / 2, sl.FRONT, -699, z - h, z + h, "xi_edge")
        slab(k, m - 56, m + 56, -709, -699, z + h + 0.5, z + sl.EDGE - h - 0.5, "xi_black", False)
        for x in (m - 25, m + 25):
            slab(k, x - 1.6, x + 1.6, sl.FRONT - 0.7, -712, z - 2.5, z + 2.5, "xi_bright", False)
        a, b = sl.ARM
        for s, col in ((-1, "xi_black"), (1, "xi_cream")):
            dz = rng.uniform(-1.2, 1.2)
            k.wire(
                [
                    (m + s * (a - 1), -701, z),
                    (m + s * (a + 5), -714, z),
                    (m + s * (a + 20), -714.5, z + dz),
                    (m + s * b, -711, z),
                ],
                1.9,
                col,
                3,
            )
        for s in (-1, 1):
            if (e * (3 if s < 0 else 5) + s) % 11 not in (2, 5, 9):
                lead(k, s, e, rng)
    for e in pulled:  # connectors of the chassis at the back of the slot
        slab(k, m - 76, m + 76, sl.BACK - 5, sl.BACK, sl.edge_z(e) - 4, sl.edge_z(e) + 4, "xi_black")
    for j in range(
        sl.EMPTY[i]
    ):  # cold plates of the empty shelves, open in the middle, with finger blocks at both sides
        z = z0 + j * sl.SHELF * sl.EDGE + 1
        slab(k, x0, x1, -703, -676, z, z + 2, "xi_alu")
        slab(k, x0, x1, -704.5, -702, z - 1.5, z + 4.5, "xi_alu")
        slab(k, x0, x1, sl.BACK - 22, sl.BACK - 2, z, z + 2, "xi_dim")
        slab(k, x0, -82, -676, sl.BACK - 22, z, z + 2, "xi_dim")
        slab(k, 40, x1, -676, sl.BACK - 22, z, z + 2, "xi_dim")
        for e in range(sl.SHELF):
            c = z0 + (j * sl.SHELF + e) * sl.EDGE
            slab(k, 57, x1, -697, -640, c + 6.6, c + 9.0, "xi_alu")
            slab(k, x0, x0 + 13, -697, -640, c + 6.6, c + 9.0, "xi_alu")
            slab(k, m - 76, m + 76, sl.BACK - 5, sl.BACK - 0.5, c + 2, c + 8, "xi_black", False)
            if e % 2:
                slab(k, 88, 93, -712, -703, c + 3, c + 7, "xi_red", False)
    # head and sill of the chassis
    slab(k, -128, 128, -705, -702, z1, lay.DOOR[1] - 10, "xi_alu", False)
    slab(k, -37, 37, -710, -705, lay.DOOR[1] - 30, lay.DOOR[1] - 18, "xi_black")
    for x, c in ((-80, "xi_red"), (-52, "xi_red"), (-12, "xi_grey"), (42, "xi_red"), (72, "xi_black")):
        slab(k, x - 3.5, x + 3.5, -711, -705, z1 + 20, z1 + 27, c)
    slab(k, -128, 128, -704, -701, lay.DOOR[0], z0, "xi_alu", False)
    slab(k, -124, 124, -712, -701, 455, 470, "xi_black")
    if not bare:  # the hung plate at the foot with its warning label
        slab(k, -126, 126, -723, -721.4, 472, 566, "xi_alu")
        ahead(k, -40, 40, 498, 538, -723.1, arts["in_foot"])


def strips(m, arts):
    """The painted strips at both sides of the stack, from the closed model's own picture of an open column."""
    out = []
    r, h = arts["stack"], lay.MODULES * lay.PITCH / 4
    for i in range(4):
        z = lay.STACK0 + h * (i + 0.5)
        for a, b in ((-128, sl.CELL[0]), (sl.CELL[1], 128)):
            q = sub(r, (a + 128) / 256, 0, (b + 128) / 256, 1)
            out.append(geo.decal("print", b - a, h, ((a + b) / 2, -703.4, z), (1, 0, 0), (0, 0, 1), m["print"], q))
    return out


# --- the bays of wiring inside the C -------------------------------------

RM = 314.0  # the mat, from the axis
LADDER = (284.0, 292.0, 338.0)  # front rail of a web and the depth of its openings


def strand(k, pts, r, rect, n=6, tile=70.0):
    """Round bundle through points, wrapped with one tile of rope every `tile` mm."""
    p = inside.smooth(pts, 5)
    u0, v0, u1, v1 = rect
    rings = []
    side = None
    for i, q in enumerate(p):
        d = (p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]).normalized()
        side = side or d.cross(geo.Vector((0.3, 0.9, 0.2))).normalized()
        side = (side - d * side.dot(d)).normalized()
        w = d.cross(side)
        rings.append(
            k._add(
                [q + (side * math.cos(2 * math.pi * j / n) + w * math.sin(2 * math.pi * j / n)) * r for j in range(n)]
            )
        )
    for i, (a, b) in enumerate(zip(rings, rings[1:], strict=False)):
        ln = min(1.0, (p[i + 1] - p[i]).length / tile)
        s = 0.0 if i % 2 == 0 else 1.0 - ln
        for j in range(n):
            q = (j + 1) % n
            t0, t1 = v0 + (v1 - v0) * (j % 3) / 3, v0 + (v1 - v0) * (j % 3 + 1) / 3
            ua, ub = u0 + (u1 - u0) * s, u0 + (u1 - u0) * (s + ln)
            k.poly([a + j, a + q, b + q, b + j], [(ua, t0), (ua, t1), (ub, t1), (ub, t0)])


def bay(k, arts, i, n):
    """Wire mat of the bay behind column i, seen from the axis: a bulging painted sheet with bundles, ties and cables on it."""
    rng = random.Random(40 + n)
    turned(k, lay.phi(i))
    z0, z1 = lay.DOOR[0] + 2, 1915.0
    t = math.tan(math.radians(lay.STEP / 2))
    nx, nz = 6, 30
    hump = [[rng.uniform(0, 11) for _ in range(nx + 1)] for _ in range(nz + 1)]
    u0, v0, u1, v1 = arts[f"in_mat{n}"]

    def at(a, b):
        """Point on the mat; a 0..1 across as seen from the axis (left is +x), b 0..1 upward."""
        ja, jb = min(nx - 1, int(a * nx)), min(nz - 1, int(b * nz))
        fa, fb = a * nx - ja, b * nz - jb
        lift = (hump[jb][ja] * (1 - fa) + hump[jb][ja + 1] * fa) * (1 - fb) + (
            hump[jb + 1][ja] * (1 - fa) + hump[jb + 1][ja + 1] * fa
        ) * fb
        r = RM - 6 * math.sin(math.pi * a) - lift
        return ((1 - 2 * a) * (r * t - 3.0), -r, z0 + (z1 - z0) * b)

    idx = k._add([at(a / nx, b / nz) for b in range(nz + 1) for a in range(nx + 1)])
    for b in range(nz):
        for a in range(nx):
            q = [
                idx + b * (nx + 1) + a,
                idx + b * (nx + 1) + a + 1,
                idx + (b + 1) * (nx + 1) + a + 1,
                idx + (b + 1) * (nx + 1) + a,
            ]
            uv = [
                (u0 + (u1 - u0) * (a + p) / nx, v0 + (v1 - v0) * (b + s) / nz)
                for p, s in ((0, 0), (1, 0), (1, 1), (0, 1))
            ]
            k.poly(q, uv)

    def on(a, b, out):
        x, y, z = at(a, b)
        return (x * 0.985, y + out, z)

    # real bundles over the painted ones
    groups = [(rng.uniform(0.15, 0.85), rng.uniform(0.03, 0.66)) for _ in range(6)]
    for j in range(15):  # in threes that keep together
        a, b0 = groups[j % 6]
        a, b0 = a + rng.uniform(-0.09, 0.09), b0 + rng.uniform(-0.03, 0.03)
        ln = rng.uniform(0.1, 0.24)
        kind = "in_rope_warm" if b0 < 0.2 and j % 2 else "in_rope_white" if b0 < 0.4 and j % 3 else "in_rope_blue"
        pts = [
            on(min(0.92, max(0.08, a + 0.05 * math.sin(2.1 * q + j))), b0 + ln * q / 5, -1.5 if q in (0, 5) else 1.6)
            for q in range(6)
        ]
        strand(k, pts, rng.uniform(1.8, 2.7), arts[kind], 5, 50.0)
    for b in (0.055, 0.1, 0.16, 0.205, 0.3):  # cable ties
        b += rng.uniform(-0.012, 0.012)
        for a in range(5):
            p, q = on(0.05 + 0.18 * a, b + 0.0015 * a, 5.0), on(0.05 + 0.18 * (a + 1), b + 0.0015 * (a + 1), 5.0)
            k.quad([p, q, (q[0], q[1], q[2] + 3.2), (p[0], p[1], p[2] + 3.2)], _dot(k, "xi_white"))
    slab(k, -48, 48, -RM - 6, -RM + 14, z1, 1950, "xi_alu")  # head plate of the bay


def ladders(k, joints):
    """Inner end of the webs between the open bays: a bright rail with rungs back to the solid web."""
    r0, r1, r2 = LADDER
    for phi in joints:
        turned(k, phi)
        slab(k, -2.6, 2.6, -r1, -r0, lay.DOOR[0] + 1, lay.DOOR[1] - 6, "xi_alu")
        for i in range(17):
            slab(k, -1.6, 1.6, -r2 - 2, -r1, 492 + 90 * i, 500 + 90 * i, "xi_dim")


def coax_loop(k, i):
    """Black cables that leave the foot of a bay and return in a loop."""
    turned(k, lay.phi(i))
    for j in range(3):
        r = 34 - 5 * j
        pts = [(-24 + 4 * j, -296, 456), (-r - 3, -291, 520)]
        pts += [(r * math.cos(q), -290 + 1.2 * j, 545 + 1.35 * r * math.sin(q)) for q in (2.6, 2.0, 1.4, 0.8, 0.2)]
        pts += [(r - 1, -291, 510), (20 - 4 * j, -296, 456)]
        inside.cable(k, pts, 2.2, "xi_black", 6, 4)


# --- the power wedge under a seat ----------------------------------------


NARROW = 0.945  # a gap at both sides, as between the boxes in the photos, so that the seat can come out


def power(m, arts):
    """The clear wedge's insides once more, with a blue fan box where one supply stood, low enough to fit under the seat. -> parts, wires"""
    rows = tuple(q for q in wedge.SUPPLIES if q[:2] != (1, 22) or q[3] != 244)
    obs = [o for o in wedge.shell(m) if not o.name.startswith("black")]
    obs += wedge.supplies(m, arts, rows) + wedge.plumbing(m) + wedge.manifold(m) + wedge.terminals(m)
    obs.append(wedge.tilted(1, 24, 132, 22, 330, 256, 392, m["xi_blue"], "fan", 2))
    wedge.fit(obs)
    for o in obs:
        o.data.transform(geo.Matrix.Diagonal((NARROW, 1, 0.982, 1)))
    thin = [o for o in obs if o.name.split(".")[0] in ("capillary", "w")]
    return [o for o in obs if o not in thin], thin


def grille(k, arts, phi):
    """Honeycomb front of the blue fan box, in the frame of the wedge scaled as wedge.fit does."""
    q = lay.RW / wedge.BOX
    turned(k, phi)
    pts = [wedge.spot(1, u, 21.4, z) for u, z in ((27, 259), (129, 259), (129, 389), (27, 389))]
    k.quad([(x * q * NARROW, y * q, z * 0.982) for x, y, z in pts], arts["in_hexes"])
