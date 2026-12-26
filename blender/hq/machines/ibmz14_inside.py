"""Insides of the IBM z14, drawn on a second sheet (ibmz14_inart). The processor drawer is laid out after IBM's photograph from above
(SG24-8451, figure 2-5), scaled on the 656 mm width of its front. The bodies of the other drawers are plain boxes: their depth is an
ESTIMATE, half of the frame less the space behind the doors."""

from bits import Kit

from machines import ibmz14_layout as lay
from machines.ibmz14_shape import Sheet

D = lay.RECESS
BODY = 520.0
CP = (142, 235, 331, 426, 519, 612)  # middles of the six processor modules, x in the frame
CP_D, SC, SC_D = (369, 469), (328, 428), (282, 362)
MANIFOLD = (521, 543)
DIMMS = [c + (i - 2) * 14.6 for c in (219, 324, 434, 545, 640) for i in range(5)]
DIMM_D = (491, 691)
FLOOR = 24.0  # the board over the drawer's lower edge


class Inner(Sheet):
    def __init__(self, arts):
        Kit.__init__(self, arts["z14_in_flat"], {k: (v,) for k, v in arts["z14_in"].items()})

    def lie(self, name, x0, x1, d0, d1, z, up=1):
        """Picture lying flat, its lower edge towards the front."""
        p = [(x0, d0, z), (x1, d0, z), (x1, d1, z), (x0, d1, z)]
        self.quad(p, self.rects[name][0]) if up > 0 else self.quad(p[::-1], self.rects[name][0])

    def flanks(self, name, x0, x1, d0, d1, z0, z1):
        self.quad([(x0, d1, z0), (x0, d0, z0), (x0, d0, z1), (x0, d1, z1)], self.rects[name][0])
        self.quad([(x1, d0, z0), (x1, d1, z0), (x1, d1, z1), (x1, d0, z1)], self.rects[name][0])


def body(s, x0, x1, z0, z1, top="lid", d0=D + 60.5, deep=BODY):
    """Closed sheet-metal box behind a front."""
    s.lie(top, x0, x1, d0, d0 + deep, z1)
    s.lie("lid", x0, x1, d0, d0 + deep, z0, -1)
    s.flanks("flank", x0, x1, d0, d0 + deep, z0, z1)
    s.quad([(x1, d0 + deep, z0), (x0, d0 + deep, z0), (x0, d0 + deep, z1), (x1, d0 + deep, z1)], s.rects["flank"][0])


def drawer(s, z):
    """The open processor drawer without water line, one processor module and one memory module, which are parts of their own."""
    x0, w, h = lay.CPC_X, *lay.CPC
    d = D + 14
    f = z + FLOOR
    s.lie("cage", x0, x0 + w, d + 30, d + 210, z + h - 2)
    s.block(x0 + 2, x0 + w - 2, d + 209, d + 262, z + 40, z + h - 8, "in_steel")
    s.block(x0, x0 + w, d + 205, d + 209, z + 2, z + h - 2, "in_steel")
    s.lie("board", x0, x0 + w, d + 262, d + 494, f)
    s.block(x0, x0 + w, d + 494, d + 700, f - 6, f, "in_black")
    s.lie("lid", x0, x0 + w, d + 47, d + 700, z + 1, -1)
    for a, b in ((x0, x0 + 2.5), (x0 + w - 2.5, x0 + w)):
        s.block(a, b, d + 47, d + 700, z + 1, z + h, "in_steel")
    s.block(x0, x0 + w, d + 700, d + 703, z + 1, z + h, "in_steel")
    a, b = SC
    s.block(a, b, d + SC_D[0], d + SC_D[1], f, f + 26, "in_copper")  # storage controller under its nickel-grey plate
    s.block(a + 3, b - 3, d + SC_D[0] + 4, d + SC_D[1] - 4, f + 26, f + 31, "in_steel")
    for x in (a + 14, b - 14):
        for y in (12, 40, 68):
            s.rod(x, d + SC_D[0] + y, 0, 3, f + 31, f + 33, "in_copper", "z", 8)
    for x in CP[:-2] + CP[-1:]:
        module(s, x, z)
    for i, x in enumerate(DIMMS):
        if i != 12:
            memory(s, x, z)
        else:
            s.block(x - 4, x + 4, d + DIMM_D[0], d + DIMM_D[1], f, f + 8, "in_black")
    s.block(CP[-2] - 40, CP[-2] + 40, d + CP_D[0] + 6, d + CP_D[1] - 6, f, f + 5, "in_dark")  # the empty socket
    s.block(76, 146, d + 500, d + 680, f, z + h - 47, "in_black")


def module(s, x, z):
    """A processor module under its copper cold plate, held by a black clamp with one screw in its middle."""
    d, f = D + 14 + CP_D[0], z + FLOOR
    s.block(x - 40, x + 40, d + 4, d + 96, f + 5, f + 20, "in_steel")
    s.block(x - 36, x + 36, d + 8, d + 92, f + 20, f + 40, "in_copper")
    n = s._add(
        [(x - 44, d + 50, q) for q in (f + 40, f + 50)]
        + [(x, d + 28, q) for q in (f + 40, f + 50)]
        + [(x + 44, d + 50, q) for q in (f + 40, f + 50)]
        + [(x, d + 72, q) for q in (f + 40, f + 50)]
    )
    for i in range(4):
        j = (i + 1) % 4
        s.poly([n + 2 * i, n + 2 * j, n + 2 * j + 1, n + 2 * i + 1], "in_black")
    s.poly([n + 1, n + 3, n + 5, n + 7], "in_black")
    s.rod(x, d + 50, 0, 5, f + 50, f + 54, "in_steel", "z", 8)
    for y in (14, 86):
        s.rod(x + 14, d + y, 0, 7, f + 40, f + 62, "in_copper", "z", 8)


def memory(s, x, z, clear=0.0):
    a, b = D + 14 + DIMM_D[0], D + 14 + DIMM_D[1]
    z0 = z + FLOOR + 8 + clear
    s.quad([(x - 4, b, z0), (x - 4, a, z0), (x - 4, a, z0 + 60), (x - 4, b, z0 + 60)], "dimm")
    s.quad([(x + 4, a, z0), (x + 4, b, z0), (x + 4, b, z0 + 60), (x + 4, a, z0 + 60)], "dimm")
    s.quad(
        [(x - 4, a, z0 + 60), (x + 4, a, z0 + 60), (x + 4, b, z0 + 60), (x - 4, b, z0 + 60)],
        s.bit("dimm", (200, 60), (8, 0, 192, 5)),
    )
    s.quad(
        [(x - 4, a, z0), (x + 4, a, z0), (x + 4, a, z0 + 60), (x - 4, a, z0 + 60)],
        s.bit("dimm", (200, 60), (0, 0, 4, 60)),
    )


def card(s, i, z):
    """Board of one I/O card behind its bracket."""
    x = lay.CARDS[i] + 8
    a, b = D + 28, D + 268
    s.quad([(x, b, z + 34), (x, a, z + 34), (x, a, z + 194), (x, b, z + 194)], "card")
    s.quad([(x + 1.6, a, z + 34), (x + 1.6, b, z + 34), (x + 1.6, b, z + 194), (x + 1.6, a, z + 194)], "card")
    s.block(x + 1.6, x + 12, a + 90, a + 160, z + 94, z + 158, "in_black")


def radiator(s, rear_depth=330.0):
    """The heat exchanger behind the blowers; in the rear frame coordinates."""
    y = rear_depth
    s.picture("fins", (620, 520), 64, 180, y)
    s.block(64, 684, y + 0.5, y + 90, 180, 700, "in_steel")


__all__ = ["BODY", "Inner", "body", "card", "drawer", "memory", "module", "radiator"]
