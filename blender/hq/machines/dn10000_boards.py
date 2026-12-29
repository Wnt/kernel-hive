"""Boards of the opened Apollo DN10000, built from the tables of dn10000_board.py. Tops of chips show their own spot of the board's picture."""

from machines import dn10000_board as plan
from machines import dn3500_boards as near

EDGE_X = 245.0  # outer face of the edge bars
ROW = [443.0 - 22.25 * i for i in range(9)]  # middle of each edge bar
FRONT_Y = -218.0
CLIPS = (57.0, 147.0, 210.0, 277.0)  # hooks on the edge bar, u
SLOTS = {"io": 0, "cpu3": 1, "cpu2": 2, "cpu1": 3, "cpu4": 4, "gfx1": 5, "gfx2": 6, "mem": 7}


class Kit(near.Kit):
    def q_pga(self, x, y, a, b, t, top):
        self.box(a - 2, b - 2, 2.4, "dark", x, y, 0.2)
        self.box(a, b, 2.8, "pga", x, y, 2.6, top)

    def q_sink(self, x, y, a, b, t, top):
        self.q_pga(x, y, a, b, t, top)
        r = a * (0.27 if t == "black" else 0.37)
        self.rod(x, y, 0, r, 5.4, 15.0 if t == "black" else 13.0, "fanblk" if t == "black" else "alu", "z", 22)

    def q_fp(self, x, y, a, b, t, top):
        self.box(a, b, 4.4, "chip" if t == "dark" else "rose", x, y, 0.4, top)

    def q_ram(self, x, y, a, b, t, top):
        self.box(a, b, 3.6, "chip2", x, y, 0.2, top)

    def q_dip40(self, x, y, a, b, t, top):
        self.box(a, b, 4.2, "brown", x, y, 0.4, top)

    def q_plcc(self, x, y, a, b, t, top):
        self.box(a, b, 4.0, "dark", x, y, 0.2, top)

    def q_tant(self, x, y, a, b, t, top):
        self.box(a, b, 3.6, "tant", x, y, 0.1)

    def q_label(self, x, y, a, b, t, top):
        self.box(a, b, 0.6, "white2", x, y, 0.1, top)

    def q_grid(self, x, y, a, b, t, top):
        self.box(a, b, 1.4, "dark", x, y, 0.1, top)

    def q_bar(self, x, y, a, b, t, top):
        """Stiffener across the board, with its screws."""
        self.box(a, b, 8.0, "alu", x, y, 0.2)
        self.screws(*[(x + q * a * 0.47, y, 8.2) for q in (-1, 0, 1)], r=1.9)

    def q_redplug(self, x, y, a, b, t, top):
        self.box(a, b, 9.0, "conred", x, y, 0.2)
        for i in range(10):
            self.box(1.6, b + 2, 3.0, "guidered", x + (i - 4.5) * a / 10.6, y, 9.2)

    def q_greyplug(self, x, y, a, b, t, top):
        self.box(a, b, 8.0, "dark", x, y, 0.2)
        self.box(a - 8, b * 0.4, 0.8, "bright", x, y, 8.2)

    def q_socket8(self, x, y, a, b, t, top):
        self.box(a, b, 4.0, "white2", x, y, 0.2)

    def q_cap(self, x, y, a, b, t, top):
        self.box(a * 0.8, b * 0.8, 3.0, "yellowcap", x, y, 0.4)

    def q_pack(self, x, y, a, b, t, top):
        self.box(max(a, 2.2), max(b, 2.2), 4.6, "siporange", x, y, 0.3)

    def q_dark(self, x, y, a, b, t, top):
        self.box(a, b, 9.0, "chip2", x, y, 0.2)

    def bar(self):
        """Edge bar that closes the cage: its four hooks and the two black levers that pull the board."""
        self.box(plan.W + 10, 5.0, 3.0, "zinc2", plan.W / 2, 2.5, 8.6, floor=True)
        self.box(plan.W + 10, 1.2, 13.0, "alu", plan.W / 2, 0.4, -1.4, floor=True)
        for u in CLIPS:
            self.box(17, 1.0, 21.4, "alu", u, -0.6, -6.6, floor=True)
            self.box(11, 0.5, 7.6, "void", u, -1.2, 1.6, floor=True)
            self.box(9, 1.6, 2.2, "steel2", u, -1.6, 1.2, floor=True)
        for u in (-1.0, plan.W + 1.0):
            self.box(5, 26, 4.0, "fin", u, 10, 2.0, floor=True)

    def main(self, name):
        self.bare(name, plan.W, plan.H, under="solderside")
        self.parts(name, plan.W, plan.H, plan.BOARDS[name])
        for w in plan.WIRES.get(name, []):
            pts = [(u, v, 5.4) for u, v in w]
            self.cord(pts, 0.55, "bodge", 4, 2)
        for u in (52, 165, 278):  # sockets that take the pins of the backplane
            self.box(84, 9, 9, "dark", u, plan.H - 1.5, 0.2, floor=True)
        self.bar()


def at(row):
    """Frame of a board in the cage: u to the rear, v into the machine, its parts up."""
    return (0, 1, 0), (-1, 0, 0), (EDGE_X, FRONT_Y, ROW[row] - 4.0)


def made(m, arts, name, what):
    s = Kit(arts)
    what(s)
    return [s.make("bits_" + name, m["inside"], 40)]


def board(m, arts, part):
    name = part.rstrip("1234")

    def draw(s):
        s.frame(*at(SLOTS[part]))
        s.main(name)
        if name == "mem":
            memory(s)

    return made(m, arts, part, draw)


def memory(s):
    """Four boards of memory chips over the carrier. One place is as in the photo, the other three alike: ESTIMATE."""
    w, h = plan.DW, plan.DH
    for turn, u, v in ((0, 165, 4.2), (0, 0.6, 4.2), (1, 165, 345 - 4), (1, 330, 345 - 4)):
        old = s.frame(*(((-1, 0, 0), (0, -1, 0)) if turn else ((1, 0, 0), (0, 1, 0))), (u, v, 11.0))
        s.bare("daughter", w - 0.8, h, under="solderside")
        s.parts("daughter", w - 0.8, h, plan.BOARDS["daughter"])
        s.m = old
    # the second of its two slots is closed by a bar of its own
    old = s.frame((1, 0, 0), (0, 1, 0), (0, 0, -22.25))
    s.bar()
    s.m = old


def vme_card(s, row, cut):
    """6U card in the VME cage, seen from the left: u to the front, v into the machine. `cut` is the height of its cage slot."""
    old = s.frame((0, -1, 0), (1, 0, 0), (-232.0, 152.0, cut))
    s.bare("vme", plan.VW, plan.VH, under="solderside")
    s.parts("vme", plan.VW, plan.VH, plan.VME)
    s.box(plan.VW + 2, 1.6, 18.6, "alu", plan.VW / 2, -1.0, -4.0, floor=True)
    for u in (6, plan.VW - 6):
        s.box(8, 3.0, 12, "black2", u, -3.0, -1.0, floor=True)
    s.m = old
