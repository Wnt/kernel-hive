"""The boards of the opened XL1200, built from the tables of xl1200_board.py. Tops of chips show their own spot of the board's picture, so one
drawing gives print, legs and labels. Frame of a board: x from its rear edge to the front of the machine, y up, z out of its face."""

import math

from geo import Matrix

from machines import xl1200_board as plan
from machines import xl1200_dim as dim
from machines.symbolics3600_inkit import Work

EDGE = dim.CARDS - 10.0  # rear edge of the boards
FACE = 6.0  # the face of a board lies this far from the middle of its slot
RIGHT, UP = (0, -1, 0), (0, 0, 1)
MEM_LIFT = 6.4
CHIP_LIFT = 3.4  # sockets of the two large chips


class Boards(Work):
    legs = False

    def __init__(self, arts):
        super(Work.__mro__[2], self).__init__(arts["xli_flat"], {k: (v[0],) for k, v in arts["xli"].items()})

    def spot_of(self, name, w, h, x, y, a, b):
        """A part's own place in the picture of its board, under the name `box` takes for its top; good until the next call."""
        self.rects["spot"] = [self.bit(name, ((x - a / 2) / w, (y - b / 2) / h, (x + a / 2) / w, (y + b / 2) / h))]
        return "spot"

    def main_board(self, name):
        """A 9U board with everything that is soldered to it."""
        w, h = plan.W, plan.H
        self.bare(name, w, h, under="solder")
        for kind, x, y, a, b, t in plan.BOARDS[name]:
            top = self.spot_of(name, w, h, x, y, a, b)
            getattr(self, "q_" + kind)(x, y, a, b, t, top)
        for x, y in plan.DIN:
            self.plug96(x, y)
        self.box(7.4, 101.6, 9.8, "nylon", -6.4, plan.IMBUS, 0.6, floor=True)
        for i in range(4):  # its contacts look to the bridge
            self.box(0.4, 96, 0.7, "gold", -10.2, plan.IMBUS, 1.9 + i * 2.2)

    def plug96(self, x, y):
        """Edge connector: housing past the edge of the board, screwed on at its ends."""
        self.box(8, 86, 9.6, "dingrey", x - 0.6, y, 0.4, floor=True)
        self.box(12, 95, 3, "dingrey", x - 5.5, y, 0.2)
        self.box(9, 82, 6.6, "tin", x - 9.4, y, 0.2)
        for s in (-1, 1):
            self.hex(x - 7, y + s * 45, 3.2, 2.4, 1.8)

    # --- parts -----------------------------------------------------------------------------------------------------------------------
    def q_chip(self, x, y, a, b, t, top):
        self.box(a, b, 3.6, "chip", x, y, 0.5, top)

    def q_wchip(self, x, y, a, b, t, top):
        self.box(a + 0.8, b + 2.2, 3.0, "dark", x, y, 0.2)
        self.box(a, b, 3.6, "chip", x, y, 3.6, top)

    def q_cap(self, x, y, a, b, t, top):
        self.box(a, b, 5.4, "yellowcap", x, y, 0.6, None, 0.2)

    def q_pack(self, x, y, a, b, t, top):
        self.box(
            a,
            max(b, 2.2) if a > b else b,
            6.6,
            {"r": "sipred", "m": "sipdark", "o": "siporange"}[t],
            x,
            y,
            0.5,
            None,
            0.3,
        )

    def q_can(self, x, y, a, b, t, top):
        r = min(a, b) / 2
        long = max(a, b)
        if a > b:
            self.rod(0, y, r + 0.5, r, x - long / 2, x + long / 2, "bright", "x", 10)
            self.box(long + 7, 0.7, 0.7, "tin", x, y, r)
        else:
            self.rod(x, 0, r + 0.5, r, y - long / 2, y + long / 2, "bright", "y", 10)
            self.box(0.7, long + 7, 0.7, "tin", x, y, r)

    def q_axial(self, x, y, a, b, t, top):
        self.p_res(x, y, a, b)

    def q_osc(self, x, y, a, b, t, top):
        self.box(a, b, 0.9, "tin", x, y, 0.3)
        self.box(a - 1.2, b - 1.2, 5.0, "bright", x, y, 1.2, top, 0.5)

    def q_vic(self, x, y, a, b, t, top):
        self.box(a, b, 4.4, "dark", x, y, 0.3, top)

    q_plcc = q_vic

    def q_spare(self, x, y, a, b, t, top):
        """Only print: nothing was ever soldered there."""

    def q_socket(self, x, y, a, b, t, top):
        self.box(a, b, 4.2, "dark", x, y, 0.2, top)

    def q_strip(self, x, y, a, b, t, top):
        self.box(a, b, 2.0, "dark", x, y, 0.2, top)

    def q_grid(self, x, y, a, b, t, top):
        self.box(a, b, CHIP_LIFT, "dark", x, y, 0.1, top)

    def q_jumper(self, x, y, a, b, t, top):
        self.box(a, b, 2.4, "dark", x, y, 0.1)
        long = max(a, b)
        n = round(long / 3.2)
        for i in range(n):
            u = (i - (n - 1) / 2) * 3.2
            self.box(0.8, 0.8, 6, "gold", x + (u if a > b else 0), y + (0 if a > b else u), 2.4)

    def q_switch(self, x, y, a, b, t, top):
        self.box(a, b, 7.4, "sipred", x, y, 0.3, None, 0.2)
        self.box(a * 0.8, b * 0.7, 0.1, "grey", x, y, 7.8)
        self.rod(0, y, 4.4, 1.7, x - 13.4, x - a / 2, "red", "x", 8)

    def q_sink(self, x, y, a, b, t, top):
        self.box(a * 0.9, b * 0.9, 4.2, "dark", x, y, 0.2)
        self.sink(x - a / 2 - 3, x + a / 2 + 3, y - b / 2, y + b / 2, 4.4, 9.4, 9, "x", "fin")

    def q_bus(self, x, y, a, b, t, top):
        self.box(a if a > b else 1.9, 1.9 if a > b else b, 8.6, "busred", x, y, 0.4)

    # --- what lifts off -----------------------------------------------------------------------------------------------------------------
    def large(self, name, spot):
        x, y, a, b = spot
        self.box(a, b, 3.0, "purple" if name == "weitek" else "dark", x, y, CHIP_LIFT + 0.9, name)
        self.box(a - 3, b - 3, 1.0, "gold", x, y, CHIP_LIFT, floor=True)
        if name == "ivory":
            self.box(18.9, 18.9, 0.9, "lid", x, y, CHIP_LIFT + 3.9, self.spot_of("ivory", 1, 1, 0.5, 0.5, 0.46, 0.465))

    def memory(self, i):
        """Daughter board; the two are alike, the one at the rear is turned half round."""
        w, h = plan.MEM
        cx, cy = plan.MEMORY[i]
        old = self.m
        self.m = (
            old
            @ Matrix.Translation((cx, cy, MEM_LIFT))
            @ Matrix.Rotation(0 if i else math.pi, 4, "Z")
            @ Matrix.Translation((-w / 2, -h / 2, 0))
        )
        self.bare("mem", w, h, under="olive")
        for x, y, a, b in plan.ZIPS:
            self.box(a, b, 9.4, "chip", x, y, 0.8, None, 0.35)
        for x, y, a, b in plan.MEM_PACKS:
            self.box(a, b, 6, "dark", x, y, 0.4)
        for x, y, a, b in plan.MEM_BUS:
            self.box(a, b, 5.4, "busred", x, y, 0.3)
        for x, y, a, b in plan.MEM_CANS:
            self.q_can(x, y, a, b, "", None)
        for x, y, a, b in plan.MEM_ROWS:
            self.box(a, b, 1.6, "dark", x, y, 0.05, self.spot_of("mem", w, h, x, y, a, b))
            self.box(a, b, MEM_LIFT - 4.2, "dark", x, y, -MEM_LIFT + 2.6, floor=True)
        self.m = old


def made(m, arts, i, name, *what):
    """One object of parts that belong to the board in slot i."""
    s = Boards(arts)
    s.frame(RIGHT, UP, (dim.slot(i) + FACE, EDGE, dim.BOARD_Z))
    for f in what:
        f(s)
    return [s.make("bits_" + name, m["inside"], 40)]


def brackets(m, i):
    """Small blocks that hold the panel to the board."""
    x = dim.slot(i) + FACE
    return [
        dim.slab("card_block", x - 9, x, EDGE + 1, dim.CARDS - 2.4, z, z + 9, m["steel"], 0.4, 1)
        for z in (dim.BOARD_Z + 14, dim.BOARD_Z + 344)
    ]


def main_board(m, arts):
    return made(m, arts, 0, "main", lambda s: s.main_board("main")) + brackets(m, 0)


def io_board(m, arts):
    return made(m, arts, 1, "io", lambda s: s.main_board("io")) + brackets(m, 1)


def ivory(m, arts):
    return made(m, arts, 0, "ivory", lambda s: s.large("ivory", plan.IVORY))


def weitek(m, arts):
    return made(m, arts, 0, "weitek", lambda s: s.large("weitek", plan.WEITEK))


def memory(m, arts, i):
    return made(m, arts, 0, f"mem{i}", lambda s: s.memory(i))
