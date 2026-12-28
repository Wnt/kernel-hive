"""Boards of the opened Apollo DN3500, built from the tables of dn3500_board.py. Tops of chips show their own spot of the board's picture."""

from machines import dn3500_board as plan
from machines.dn3500_dim import CARD, slab, slot
from machines.xl1200_boards import Boards


class Kit(Boards):
    def __init__(self, arts):
        super().__init__({"xli_flat": arts["dni_flat"], "xli": arts["dni"]})

    def parts(self, name, w, h, parts):
        for kind, x, y, a, b, t in parts:
            top = self.spot_of(name, w, h, x, y, a, b)
            getattr(self, "q_" + kind)(x, y, a, b, t, top)

    def q_eprom(self, x, y, a, b, t, top):
        self.box(a + 1.6, b + 1, 3.4, "dark", x, y, 0.2)
        self.box(a, b, 3.8, "chip", x, y, 3.6, top)

    q_wide = Boards.q_chip

    def q_gate(self, x, y, a, b, t, top):
        self.box(a + 2, b + 2, 2.6, "dark", x, y, 0.2)
        self.box(a, b, 5.0, "gate", x, y, 2.8, top, 0.6)

    def q_plug(self, x, y, a, b, t, top):
        self.box(a, b, 7.0, "white2", x, y, 0.3)
        self.box(a - 2 if a > b else a + 0.8, b + 0.8 if a > b else b - 2, 7.0, "white2", x, y, 7.6, None, 0.6)

    def q_hdr(self, x, y, a, b, t, top):
        self.p_hdr(x, y, a, b, "white", 9.0)

    def q_delay(self, x, y, a, b, t, top):
        self.box(a, b, 9.0, "delay", x, y, 0.4, None, 0.5)

    def q_led(self, x, y, a, b, t, top):
        self.box(a, b, 6.0, "sipred", x, y, 0.4, None, 0.8)

    def q_dac(self, x, y, a, b, t, top):
        self.box(a, b, 3.0, "purple", x, y, 0.8, None, 0.3)
        self.box(a - 5, b - 4, 0.6, "gold", x, y, 3.8, None, 0.1)

    def q_switch8(self, x, y, a, b, t, top):
        self.box(a, b, 5.0, "sipred", x, y, 0.3, None, 0.2)
        for i in range(8):
            self.box(1.3, 3.0, 0.9, "white2", x + (i - 3.5) * 2.54, y, 5.3)

    def q_power(self, x, y, a, b, t, top):
        """Fifteen-way power plug: white housing on the board, the plug of the loom belongs to the loom."""
        self.box(a + 2, b + 2, 8.0, "resin", x, y, 0.2, None, 0.4)
        self.box(a, b, 9.0, "white2", x, y, 8.2, None, 0.5)

    # --- boards -------------------------------------------------------------------------------------------------------------------------
    def motherboard(self):
        self.frame((-1, 0, 0), (0, -1, 0), plan.AT)
        self.bare("main", plan.W, plan.H, plan.EDGE, under="solderside")
        self.parts("main", plan.W, plan.H, plan.MAIN)
        for u, v, a, b in plan.SOCKETS:
            self.p_slot(u, v, a, b, "black2", 11.0)
        for u, v, a, b in plan.MEM_SOCKETS:
            self.p_slot(u, v, a, b, "black2", 9.0)
        for u, v, a in (plan.CPU, plan.FPU):
            self.box(
                a + 1.5, a + 1.5, 4.0, "dark", u, v, 0.2, self.spot_of("main", plan.W, plan.H, u, v, a + 1.5, a + 1.5)
            )
        # choke in its black sleeve, stood on the board: what it belongs to cannot be seen
        self.rod(145, 152, 0, 10.5, 1, 5, "dark", "z", 18)
        self.rod(145, 152, 0, 7.2, 5, 42, "black2", "z", 18)
        self.rod(145, 152, 0, 7.3, 14, 22, "yellow", "z", 18)
        for u, v in ((173.7, 168.6), (48, 6), (6, 371), (312, 371), (312, 6), (70, 166)):
            self.hex(u, v, 0.1, 2.6, 1.8)
            self.rod(u, v, 0, 2.4, -7.4, -1.6, "bright", "z", 6)

    def chip(self, name):
        u, v, a = getattr(plan, name.upper())
        self.frame((-1, 0, 0), (0, -1, 0), plan.AT)
        self.box(a, a, 3.2, "purple", u, v, 5.0, name)
        self.box(a - 3, a - 3, 0.7, "gold", u, v, 4.3, floor=True)

    def card(self, name, n):
        (w, h), parts = plan.CARDS[name]
        y0, z0 = plan.CARD_AT
        self.frame((0, 1, 0), (0, 0, 1), (slot(n) + plan.PCB, y0, z0))
        t0, t1, t2, t3, e = 186.0, 236.6, 243.0, 327.0, 8.0
        foot = [(0, e), (t0, e), (t0, 0), (t1, 0), (t1, e), (t2, e), (t2, 0), (t3, 0), (t3, e), (w, e), (w, h), (0, h)]
        self.bare(name, w, h, foot, under="cardback")
        for a, b, c, d in ((t0, t1, 0.0, 0.32), (t2, t3, 0.42, 1.0)):
            self.quad([(a, 0.3, 0.12), (b, 0.3, 0.12), (b, e, 0.12), (a, e, 0.12)], self.bit("fingers", (c, 0, d, 1)))
        self.parts(name, w, h, parts)

    def fan_out(self, u0, u1, v, out, cols, to):
        """Coloured wires from a plug to the mouth of their black sleeve."""
        for i, c in enumerate(cols):
            u = u0 + (u1 - u0) * i / (len(cols) - 1)
            mid = ((u + to[0]) / 2 + (i % 3 - 1) * 2.0, v + 1.5 * (i % 3), out + (to[2] - out) * 0.55)
            self.cord([(u, v, out), mid, (to[0] + (i % 3 - 1) * 1.2, to[1] + (i % 2) * 1.6, to[2])], 0.75, c, 4, 3)


RAINBOW = (
    "wgreen",
    "wlime",
    "worange",
    "wred",
    "wwhite",
    "wpink",
    "wyellow",
    "wbrown",
    "wblue",
    "wgreen",
    "worange",
    "wviolet",
    "wwhite",
    "wyellow",
)
MOUTH = {
    "control": (58.0, 92.0, 38.0),
    "data": (88.0, 92.0, 38.0),
    "tail": (318.0, 86.0, 34.0),
}  # ends of the black cables on the disk card: u, v, out of the board


def on_card(n, u, v, out):
    """Place on a card as a point of the machine."""
    return slot(n) + plan.PCB + out, plan.CARD_AT[0] + u, plan.CARD_AT[1] + v


def made(m, arts, name, *what):
    s = Kit(arts)
    for f in what:
        f(s)
    return [s.make("bits_" + name, m["inside"], 40)]


def tab(m, arts, n):
    """Foot of the bracket at the top, screwed to the ledge."""
    x = slot(n)
    s = Kit(arts)
    s.block(x - 9.2, x + 9.2, CARD - 0.9, CARD + 11.5, 131.0, 131.9, "zinc")
    s.screws((x - 1.5, CARD + 6.0, 131.9), r=3.6)
    return [s.make("bits_tab", m["inside"], 40)]


def card(m, arts, name, n, bracket):
    def looms(s):
        if name == "disk":
            s.fan_out(8, 56, 98, 14.4, RAINBOW, MOUTH["control"])
            s.fan_out(64, 88, 98, 14.4, RAINBOW[4:12], MOUTH["data"])
            s.fan_out(316, 320, 88, 14.4, RAINBOW[2:10], MOUTH["tail"])

    x = slot(n)
    blocks = [
        slab("card_block", x + plan.PCB + 0.4, x - 6.0, CARD - 9, CARD - 0.9, z, z + 7, m["steel"])
        for z in (40.0, 118.0)
    ]
    return made(m, arts, name, lambda s: s.card(name, n), looms) + tab(m, arts, n) + blocks + bracket


def blanks(m, arts, brackets):
    return [ob for n in (1, 4, 5) for ob in tab(m, arts, n)] + brackets


def motherboard(m, arts, io):
    return made(m, arts, "main", lambda s: s.motherboard()) + io


def chip(m, arts, name):
    return made(m, arts, name, lambda s: s.chip(name))


def memory(m, arts, i):
    """Memory board on edge with its bent metal rail along the top."""

    def draw(s):
        w, h = plan.MEM
        old = s.frame((0, 1, 0), (0, 0, 1), (plan.MEM_X[i], plan.MEM_AT[0] - w, plan.MEM_AT[1]))
        s.bare("mem", w, h, under="mem")
        s.parts("mem", w, h, plan.MEMCHIPS)
        s.box(150, 9.0, 0.9, "zinc", 78, h - 2.5, 4.6)
        s.box(150, 9.0, 0.9, "zinc", 78, h - 2.5, -5.4)
        s.box(150, 1.0, 10.9, "zinc", 78, h + 2.4, -5.4)
        for u in (22, 78, 134):  # rivets through rail and board
            s.hex(u, h - 5, 5.5, 1.8, 1.0)
        s.m = old

    return made(m, arts, f"mem{i}", draw)
