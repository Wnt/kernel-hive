"""PDP-1, opened: mounting panels with their wiring side to the front, +X, and the modules with their edges to the rear, -X.
Frame and places as in layout_in.py."""

import math

from machines.pdp1 import layout_in as li
from machines.pdp1170_racks import boards as pdp1170_racks_boards

try:
    from mathutils import Matrix, Vector
except ImportError:
    Matrix = Vector = None

F, B = li.FRONT, li.EDGE


class Kit(pdp1170_racks_boards.Kit):
    def front(self, name, x, y0, y1, z0, z1):
        """Picture read from the front of the bays."""
        self.quad([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], name)

    def rear(self, name, x, y0, y1, z0, z1):
        """Picture read from the rear of the bays."""
        self.quad([(x, y1, z0), (x, y0, z0), (x, y0, z1), (x, y1, z1)], name)

    def rope(self, pts, r, name, length=88.0, n=5):
        """Bundle along points, with a picture of twisted wires that repeats every `length` mm."""
        cut = [Vector(pts[0])]
        for q in pts[1:]:
            q, p = Vector(q), cut[-1]
            m = max(1, round((q - p).length / length))
            cut += [p.lerp(q, (i + 1) / m) for i in range(m)]
        rings = []
        for i, p in enumerate(cut):
            d = cut[min(i + 1, len(cut) - 1)] - cut[max(i - 1, 0)]
            s = d.cross(Vector((0.31, 0.52, 0.79))).normalized()
            u = d.cross(s).normalized()
            rings.append(
                self._add([p + (s * math.cos(math.tau * q / n) + u * math.sin(math.tau * q / n)) * r for q in range(n)])
            )
        u0, v0, u1, v1 = self.rects[name][0]
        for ring, turn in ((rings[0], 1), (rings[-1], -1)):  # cut ends
            self.poly([ring + q for q in range(n)][::turn], [((u0 + u1) / 2, (v0 + v1) / 2)] * n)
        for i, (a, b) in enumerate(zip(rings, rings[1:], strict=False)):
            t = min(1.0, (cut[i + 1] - cut[i]).length / length)
            for q in range(n):
                j = (q + 1) % n
                x0, x1 = u0 + (u1 - u0) * (q % 2), u0 + (u1 - u0) * ((q + 1) % 2)
                self.poly(
                    [a + q, a + j, b + j, b + q],
                    [(x0, v0), (x1, v0), (x1, v0 + (v1 - v0) * t), (x0, v0 + (v1 - v0) * t)],
                )

    def lead(self, pts, r=0.75, col="white"):
        """Hook-up wire of three sides."""
        self.wire(pts, r, col, 3)


# --- mounting panels --------------------------------------------------------------------------------------------------


def toggle(k, x, y, z, s=1):
    """Marginal check switch: nut, bush, bat pointing down."""
    k.m = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(90 * s), 4, "Y")
    k.tube([(5.2, 0), (5.2, 1.6), (3.4, 1.8), (3.2, 5.0)], "steel", "z", 8)
    k.m = Matrix.Identity(4)
    k.wire([(x + s * 4, y, z), (x + s * 9, y, z - 4), (x + s * 15, y, z - 9)], 1.7, "alu", 5)


def shell(k, y0, zt, slots=25, name=None, x_front=F, s=1, rear=B, sw=True, flanges=True):
    """One mounting panel: U-shaped box with rails, switch plate, flanges. y0: start of the bay; s = -1 turns it to the rear."""
    zb = zt - li.BOX
    Y = lambda v: y0 + s * v  # noqa: E731
    b = lambda a, c: sorted((Y(a), Y(c)))  # noqa: E731
    end = li.SLOT1 + li.PITCH * (slots - 1) + 18
    ya, yb = b(48, end)
    xa, xb = sorted((x_front, rear - s * 2))
    for z0, z1 in ((zt + 1.4, zt + 2.9), (zb - 2.9, zb - 1.4)):
        k.bar(xa, xb, ya, yb, z0, z1, "goldlow", "x+ x-")
    for q in (48, end):
        a, c = b(q - 0.8, q + 0.8)
        k.bar(xa, xb, a, c, zb, zt, "goldlow", "z+ z-")
    face = k.front if s > 0 else k.rear
    u0, v0, u1, v1 = k.rects["rail"][0]
    part = (end - 48) / 414
    k.rects["rail_cut"] = ((u0, v0, u0 + (u1 - u0) * part, v1), 1)
    for z in (zt, zb + li.RAIL):
        face("rail_cut", x_front + s * 0.4, *((ya, yb) if s > 0 else (ya, yb)), z - li.RAIL, z)
        k.bar(*sorted((x_front - s * 4, x_front + s * 0.2)), ya, yb, z - li.RAIL, z, "goldlow", "x+ x-")
    # the wall behind the connectors, unlit
    face_x = li.CONTACT + 1 if s > 0 else x_front + 14
    k.quad(
        [(face_x, Y(48), zb + 2), (face_x, Y(end), zb + 2), (face_x, Y(end), zt - 2), (face_x, Y(48), zt - 2)],
        (*k.uv["void"], *k.uv["void"]),
    )
    if sw:
        a, c = b(*li.TOGGLE)
        k.bar(
            *sorted((x_front - s * 3, x_front - s * 1)),
            a,
            c,
            zb + li.RAIL,
            zt - li.RAIL,
            "gold",
            "x-" if s > 0 else "x+",
        )
        for d in (24, 57, 90):
            toggle(k, x_front - s * 1, Y(56), zt - d, s)
        if name:
            a, c = b(49, 66)
            face("t_" + name, x_front + s * 0.9, a, c, zt - 10.5, zt - 1.5)
    if flanges:
        for (p, q), left in ((li.FLANGE_L, True), (li.FLANGE_R, False)):
            a, c = b(p, q)
            pic = k.rects["flange"][0]
            if not left:
                pic = (pic[2], pic[1], pic[0], pic[3])
            face(pic, x_front + s * 2.2, a, c, zb, zt)
            k.bar(*sorted((x_front, x_front + s * 2)), a, c, zb, zt, "goldlow", "x+ x-")
            a, c = b(*((q - 1.5, 49) if left else (end - 1, p + 1.5)))
            k.bar(*sorted((x_front - s * 2, x_front)), a, c, zb + 1, zt - 1, "goldlow")


def strips(k, slots, y, zt, x=li.LUGS, s=1, brown=()):
    """Connectors: a black body with its lugs; y(n) gives the middle of slot n."""
    z1 = zt - li.RAIL + 0.4
    z0 = zt - li.BOX + li.RAIL - 0.4
    for n in slots:
        c = y(n)
        name = "stripbrown" if n in brown else "strip"
        a = x - s * 10
        k.bar(*sorted((a, x)), c - 4.8, c + 4.8, z0, z1, "stripbrown" if n in brown else "strip", "z+ z- x+ x-")
        (k.front if s > 0 else k.rear)(name, x + s * 0.05, c - 4.8, c + 4.8, z0, z1)


def web(k, kind, y, zt, a=1, b=25, x=li.LUGS + 0.1, s=1):
    """Painted wiring over the connectors a to b of a panel."""
    u0, v0, u1, v1 = k.rects["web_" + kind][0]
    w, h = (u1 - u0) / 25, li.PITCH / 2
    z = (zt - li.BOX + li.RAIL - 0.4, zt - li.RAIL + 0.4)
    ends = sorted((y(a) - s * h, y(b) + s * h))
    (k.front if s > 0 else k.rear)((u0 + w * (a - 1), v0, u0 + w * b, v1), x, *ends, *z)


def lug_z(zt, i):
    return zt - li.RAIL - 1.0 - 3.96 * (i + 0.5)


def wiring(k, y, slots, zt, rng, across=18, jumps=26, cols=("white",), x=li.LUGS, s=1, lift=(4, 16)):
    """Loose wires over one panel: across from lug to lug, and short jumpers. How many follows figure 2-3, their course is free."""
    lo, hi = min(slots), max(slots)
    for _ in range(across):
        a = rng.randint(lo, max(lo, hi - 4))
        b = min(hi, a + rng.choice((3, 5, 8, 12, 16, 20)))
        i, j = rng.randrange(22), rng.randrange(22)
        z = lug_z(zt, rng.uniform(1.5, 20))
        d = s * rng.uniform(*lift)
        sag = rng.uniform(-2.5, 1.0)
        ya, yb = y(a) + rng.uniform(4, 8), y(b) - rng.uniform(4, 8)
        k.lead(
            [
                (x, y(a), lug_z(zt, i)),
                (x + d, ya, z),
                (x + d, (ya + yb) / 2, z + sag),
                (x + d * 0.9, yb, z),
                (x, y(b), lug_z(zt, j)),
            ],
            0.75,
            rng.choice(cols),
        )
    for _ in range(jumps):
        n = rng.randint(lo, hi - 1)
        i = rng.randrange(20)
        m = n + rng.choice((0, 1, 1))
        j = max(0, min(21, i + rng.choice((-4, -2, 2, 3, 5, 6))))
        k.lead(
            [
                (x, y(n), lug_z(zt, i)),
                (x + s * 5, (y(n) + y(m)) / 2 + 3.5, lug_z(zt, (i + j) / 2)),
                (x, y(m), lug_z(zt, j)),
            ],
            0.7,
            rng.choice(cols),
        )


def column(k, y, z0, z1, rng, name, r=2.9, x=li.LUGS + 1.5):
    """Vertical bundle between two rows of lugs."""
    n = max(1, round((z1 - z0) / 180))
    pts = [(x + rng.uniform(-0.8, 1.6), y + rng.uniform(-0.9, 0.9), z0 + (z1 - z0) * i / n) for i in range(n + 1)]
    k.rope(pts, r, name, n=4)


def module(k, y, zt, kind, x=B, depth=li.DEPTH, slim=True):
    """A module in its slot: what shows between the others is its frame's edge. Component side to the right as seen from the rear, -Y."""
    z1 = zt - (li.BOX - li.MOD_H) / 2
    z0, h = z1 - li.MOD_H, li.MOD_T / 2
    k.bar(x + 0.05, x + (26 if slim else depth), y - h, y + h, z0, z1, "alu", "x+ x-")
    k.rear("e_" + kind, x, y - h, y + h, z0, z1)


def blank(k, i, z1, z0, x=F, col="gold"):
    """Plain panel with its four screws."""
    y = li.bay_y(i)
    k.bar(x - 1, x + 2, y + 11, y + 493, z0, z1, "plate")
    for a in (19, 485):
        for z in (z0 + 24, z1 - 24):
            k.screw_x(x + 2, y + a, z, 5.0, 1, "steel")
