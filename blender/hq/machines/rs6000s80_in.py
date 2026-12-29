"""Inside of the system rack of the RS/6000 S80: frame, shelves, backplane, shields, operator panel and cables. Shapes from the exploded drawings of
the service guide; colours and cable routes are ESTIMATE. What slides out is in rs6000s80_cards."""

import math

from machines import rs6000s80_inlay as plan
from machines import rs6000s80_layout as lay
from machines.rs6000s80_kit import Sheet, plane, wall

D = lay.DEEP["cec"]


class Inner(Sheet):
    def __init__(self, arts):
        super(Sheet, self).__init__(arts["s80i_flat"], {k: (v[0],) for k, v in arts["s80i"].items()})

    def poly(self, idx, col):
        """Wide faces of plated sheet carry its picture, not one flat colour."""
        if col == "steel" and len(idx) == 4:
            a, b, c = (self.v[i] for i in idx[:3])
            if min((b - a).length, (c - b).length) > 60:
                u0, v0, u1, v1 = self.rects["sheet"][0]
                col = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
                if (b - a).length < (c - b).length:
                    col = col[1:] + col[:1]
        super().poly(idx, col)

    def corners(self, name):
        """Corners of a picture for `turned`, from its lower left one round."""
        u0, v0, u1, v1 = self.rects[name][0]
        return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]

    def level(self, x0, x1, y0, y1, z, name):
        """Level picture that looks up; its foot lies at y0."""
        self.quad([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], self.rects[name][0])

    def circle(self, x, y, z, r, wide=0.9, col="guard", n=24):
        """Ring of round wire lying level."""
        p = [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n), z) for i in range(n + 1)]
        self.wire(p, wide, col, 4)

    def plate(self, polys, thick=1.4):
        """Upright sheet with holes, both faces."""
        for pts, *_ in polys:
            self.turned(pts, (0, -1, 0), "steel")
            self.turned([(p[0], p[1] + thick, p[2]) for p in pts], (0, 1, 0), "steel2b")


def frame(m):
    """The open box of the rack: skin, posts with their openings, inner walls."""
    w, y0, y1, z0, z1 = lay.CEC - 1.5, lay.COVER + 1, D - lay.COVER - 1, lay.SIDE_Z, lay.TOP - 1.5
    a, lo, hi = plan.POST, *plan.OPEN_Z
    skin = [([(s * w, y0, z0), (s * w, y1, z0), (s * w, y1, z1), (s * w, y0, z1)], (s, 0, 0)) for s in (-1, 1)]
    skin += [([(-w, y0, z), (w, y0, z), (w, y1, z), (-w, y1, z)], (0, 0, s)) for z, s in ((z0, -1), (z1, 1))]
    slots = [(s * 269 - 3, s * 269 + 3, z, z + 11) for s in (-1, 1) for z in range(150, 1320, 90)]
    for d, k in ((y0, -1), (y1, 1)):
        skin += plane(-w, w, z0, z1, d, [(-a, a, lo, hi), *slots], 1, (0, k, 0))
        skin += plane(-w + 2, w - 2, z0 + 2, z1 - 2, d - 24 * k, [(-a - 0.5, a + 0.5, lo - 1, hi + 1)], 1, (0, k, 0))
    skin += [([(s * a, y0, lo), (s * a, y1, lo), (s * a, y1, hi), (s * a, y0, hi)], (-s, 0, 0), 2) for s in (-1, 1)]
    skin += [([(-a, y0, z), (a, y0, z), (a, y1, z), (-a, y1, z)], (0, 0, s), 2) for z, s in ((lo, 1), (hi, -1))]
    return wall("cec_frame", "cec", skin, [m["paint"], m["rack"], m["steel"]])


def shelves(s):
    """Backplane, card guides and the roof of the power subframe; `s` looks at the front."""
    w = plan.CAGE_W / 2
    a, b = plan.PLANE_Y
    top = plan.CARD_Z[1] + 11
    s.front(-w, w, plan.SHELF_LOW, top, a, "plane_front")
    s.sides(-w, w, a, b, plan.SHELF_LOW, top, "edge", False)
    r0, r1 = D - plan.REAR_CARD_Y, b
    guides = [
        (plan.SHELF_CARDS, plan.CARD_Y, a),
        (top - 2, plan.CARD_Y, a),
        (plan.SHELF_LOW + 8, plan.CARD_Y + 30, a),
        (plan.SHELF_CARDS, r1, r0),
        (top - 2, r1, r0),
    ]
    for z, y0, y1 in guides:
        s.level(-w, w, y0, y1, z, "shelf")
        e = y0 if y1 == a else y1
        s.block(-w, w, e - 5, e + 5, z - (8 if z > 1000 else 10), z + 1, "steel")
    # the box of the power subframe: a roof with openings over the blowers, the shelf under them, the wall in the middle
    z = plan.BLOW_Z[1] + 12
    y0, y1, mid = plan.LOW_Y - 1, D - plan.LOW_Y + 1, D / 2
    deep = (plan.LOW_Y, D - plan.LOW_Y - plan.BLOW_D)
    hole = [(p + 40, q - 40, y + 45, y + 215) for p, q in plan.BLOWERS for y in deep]
    for pts, *_ in plane(-w, w, y0, y1, 0, hole):
        for up in (0, 1.5):
            s.turned([(x, q, z - up) for x, _, q in pts], (0, 0, -1 if up else 1), "steel")
    s.block(-w, w, y0, y1, plan.BLOW_Z[0] - 8, plan.BLOW_Z[0] - 5, "steel")
    s.block(-w, w, mid - 2, mid + 2, plan.OPEN_Z[0], z - 2, "steel")
    for p, q in plan.BULKS:  # sockets of the supplies on that wall
        x = (p + q) / 2
        s.block(x - 16, x + 16, mid - 14, mid - 2, 190, 262, "slotb")
        s.block(x - 12, x + 12, mid - 14.6, mid - 14, 196, 256, "void")
    for p, q in plan.BLOWERS:
        c = (p + q) / 2
        s.block(c - 40, c + 40, mid - 8, mid - 2, 400, 470, "shade")
        s.block(c + 60, c + 78, mid - 16, mid - 2, 420, 450, "slotw")
    for x, col in ((-150, "bwire"), (-118, "wwire")):  # the leads that feed the backplane
        for k in (0, 14):
            q = x + k
            s.cord([(q, mid - 6, z - 4), (q, mid - 6, z + 14), (q - 6, mid - 12, z + 40), (q - 20, mid - 24, z + 62), (q - 34, b + 22, 650), (q - 34, b + 3, 656)], 6.2, col, 8)  # fmt: skip


def rear_plane(s):
    """The other face of the backplane; `s` looks at the rear."""
    w = plan.CAGE_W / 2
    s.front(-w, w, plan.SHELF_LOW, plan.CARD_Z[1] + 11, D - plan.PLANE_Y[1], "plane_rear")


def posts(s):
    """The handle on the left post and the screws the covers hang on."""
    s.handle(-270, 700, 796, 45, 15, 4, "guard")
    for x in (-271, 271):
        for z in (1290, 1030, 610, 350, 135):
            s.bolt(x * 0.985, z, 45, 4, 2.2, "zinc")


def shield(s, zone, holes=()):
    """EMC shield: a flat plate with folded edges and screws along its upper edge."""
    z0, z1 = plan.SHIELDS[zone]
    y, w = plan.SHIELD_Y, 250
    s.plate(plane(-w, w, z0, z1, y, holes))
    s.sides(-w, w, y, y + 7, z0, z1, "steel2b", False)
    for x in (-228, 0, 228):
        s.bolt(x, z1 - 11, y, 4.4, 2.4, "zinc")
    if zone == "power":
        s.block(-w, w, y - 3, y, 490, 494, "steel2b")


def operator_box(s):
    """The box behind the face of the operator panel with its cover and sockets."""
    x0, x1, z0, z1 = lay.PANEL
    s.sides(x0, x1, 25.4, 62, z0, z1, "case")
    s.block(x0 - 8, x1 + 8, 62, 63.6, z0 - 3, z1 + 3, "steel")
    s.block(x0 + 24, x1 - 40, 63.6, 65, z0 + 60, z1 - 40, "steel2b")
    s.block(x0 + 6, x0 + 20, 63.6, 64.2, z0 + 90, z1 - 60, "void")
    for z in (z0 + 80, z0 + 210):
        s.rod(x0 + 36, 0, z, 5, 65, 76, "zinc", n=12)
    for z in (z0 + 22, z1 - 22):  # thumbscrews
        s.rod(x0 - 4, 0, z, 6, 62, 50, "case2", n=14)
    s.block(x1 - 30, x1 - 12, 63.6, 74, z0 + 16, z0 + 52, "zinc2")
    s.block(x1 + 2, x1 + 15, 58, 62, z0 + 10, z1 - 10, "rack")


def rear_cords(s):
    """From the hub, the clock card and the SPCN card to the way out under the cover; `s` looks at the rear. Routes are ESTIMATE."""
    y = plan.REAR_CARD_Y
    a, b = next(q[1:3] for q in plan.REAR if q[0] == "M17")
    m = (a + b - 9) / 2
    for i in range(4):
        for k in (0, 1):
            x, z = m - 7 + 12 * k, plan.CARD_Z[0] + 111 + i * 60 - 4 * k
            s.block(x - 5, x + 5, y - 30, y - 3, z - 20, z + 20, "rio")
            lane = -50 + 11 * (2 * i + k)
            out = 64 - 6 * k
            s.cord([(x, y - 28, z), (x, 160, z - 4), ((x + lane) / 2, 84, z - 26), (lane, out + 4, z - 80), (lane, out, 700), (lane - 6, out, 420), (lane, out, 170), (lane, out + 6, 118)], 4.4, "rio", 6)  # fmt: skip
    x = (plan.SPCN[0] + plan.SPCN[1]) / 2
    for k, z in enumerate((700, 652)):
        s.block(x - 6, x + 6, y - 20, y - 2, z - 16, z + 16, "cord2")
        s.cord([(x, y - 18, z), (x, 150, z - 4), (x - 4, 80, z - 14), (x - 30, 62, z - 70), (90 - 8 * k, 64, 440), (62 - 8 * k, 64, 170), (60 - 8 * k, 68, 118)], 2.6, "cord2", 6)  # fmt: skip
