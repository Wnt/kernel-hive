"""The inside of one thin node, of the switch and of the power unit. Places in the node come from IBM's top view (volume 3, figures 1-10
and 1-12), read at 285 x 684 mm: x from its left wall, y from its face inwards, z from its floor. Sources: deepblue.sources.md, "Inside"."""

from machines import deepblue_layout as lay
from machines.deepblue_shape import Sheet

SLOT = 7  # the node that comes apart: left column of the fifth drawer from the top
W, H, L = lay.BODY
X0 = -lay.THIN[0] / 2 - 0.4 + 8 - W / 2
Z0 = lay.ROWS[4] + 6
MEMORY = (16, 41, 65, 90)
SLOTS = (201, 177, 151, 119)  # Micro Channel 1 to 4
CARD = (340.0, 118.0, 338.0)  # length, height, depth where it starts
FLOOR = 14.0  # top of the planar


class Inner(Sheet):
    def __init__(self, arts):
        super(Sheet, self).__init__(arts["dbi_flat"], {k: (v[0],) for k, v in arts["dbi"].items()})

    def node(self):
        return self.at(lay.FRAMES["left"] + X0, lay.Y0 - lay.FACE, Z0)

    def flat(self, name, x0, x1, y0, y1, z, t=1.6):
        """Board lying down, its picture on top (its lower edge towards the front)."""
        self.block(x0, x1, y0, y1, z - t, z - 0.05, "edge")
        self.quad([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], name)

    def card(self, name, x, y0, y1, z0, z1, t=1.6, back="board"):
        """Card standing along the depth; its picture looks to the left."""
        self.block(x, x + t, y0, y1, z0, z1, back)
        self.quad([(x - 0.05, y1, z0), (x - 0.05, y0, z0), (x - 0.05, y0, z1), (x - 0.05, y1, z1)], name)
        b = x + t + 0.05
        self.quad([(b, y0, z0), (b, y1, z0), (b, y1, z1), (b, y0, z1)], "memory")  # solder side

    def sink(self, x0, x1, y0, y1, z, h, n, along="y", col="fin"):
        """Heat sink with n fins."""
        self.block(x0, x1, y0, y1, z, z + 4, col)
        for i in range(n):
            if along == "y":
                x = x0 + (x1 - x0 - 1.6) * i / (n - 1)
                self.block(x, x + 1.6, y0, y1, z + 4, z + h, col)
            else:
                y = y0 + (y1 - y0 - 1.6) * i / (n - 1)
                self.block(x0, x1, y, y + 1.6, z + 4, z + h, col)


def shell(s):
    """Floor, walls and inner fronts of the node; its printed face and back are on the other sheet."""
    s.node()
    s.block(0, W, 2, L - 1, 0, 1.4, "zinc")
    for x in (0, W - 1.4):
        s.block(x, x + 1.4, 2, L - 1, 1.4, H, "zinc")
    s.block(1.4, W - 1.4, 2.2, 3.2, 1.4, H, "zinc2")
    s.block(1.4, W - 1.4, L - 2.6, L - 1.6, 1.4, H, "zinc2")
    s.block(1.4, W - 1.4, 178, 180, 1.4, 60, "zinc")
    for x, y in ((10, 175), (100, 175), (191, 175)):
        if x != 191:
            fan(s, x, y)
    fan(s, 4, 640, True)
    s.block(110, 214, 228, 231, FLOOR, 130, "zinc2")  # card guides
    s.block(110, 214, 297, 300, FLOOR, 130, "zinc2")
    for x in SLOTS:
        s.block(x - 5, x + 6, 231, 297, 120, 130, "plug")
    s.block(220, 222, 240, 650, 1.4, 120, "zinc2")  # disk bay
    s.block(250, 252, 240, 650, 1.4, 120, "zinc2")
    s.cord([(246, 640, 60), (258, 610, 64), (260, 520, 70), (258, 420, 66), (250, 400, 40)], 3.2, "cord2")
    s.cord([(60, 160, 60), (120, 176, 30), (240, 190, 26), (262, 300, 24), (262, 420, 22)], 3, "cord2")


def fan(s, x, y, rear=False):
    """92 mm fan, its face to the front."""
    a = 88
    s.block(x, x + a, y + 1, y + 32, 32, 32 + a, "black")
    s.front(x, x + a, 32, 32 + a, y, "fan")
    s.quad([(x + a, y + 33, 32), (x, y + 33, 32), (x, y + 33, 32 + a), (x + a, y + 33, 32 + a)], "fan")


def fan_part(s):
    """Fan 3 with its bracket."""
    s.node()
    fan(s, 191, 176)
    s.block(189, 281, 209.5, 211, 24, 132, "zinc")
    s.block(189, 281, 174, 211, 122, 123.4, "zinc")
    s.cord([(200, 178, 34), (192, 172, 28), (186, 168, 40)], 1.6, "cord")
    s.block(181, 190, 162, 172, 36, 46, "plug")


def planar(s):
    s.node()
    s.flat("planar", 7, 277, 184, 672, FLOOR)
    for x in MEMORY:
        s.block(x - 4, x + 4, 330, 470, FLOOR, FLOOR + 9, "dark")
    for x in SLOTS:
        s.block(x - 4, x + 5, 402, 580, FLOOR, FLOOR + 12, "slot")
    s.block(228, 244, 430, 510, FLOOR, FLOOR + 10, "dark")
    s.block(100, 128, 236, 246, FLOOR, FLOOR + 9, "plug")
    s.block(96, 104, 210, 222, FLOOR, FLOOR + 12, "plug")
    for x, y in ((262, 360), (262, 300), (262, 250)):
        s.block(x - 5, x + 5, y, y + 44, FLOOR, FLOOR + 10, "plug")
    for i, (x, y) in enumerate(
        ((108, 400), (134, 380), (108, 350), (160, 350), (186, 390), (108, 630), (150, 628), (190, 630))
    ):
        s.block(x, x + 20, y, y + (20 if i < 5 else 26), FLOOR, FLOOR + 3, "chip")
    s.card("bulkhead", 266, 540, 640, FLOOR, 120, back="board")


def cpu(s):
    """Processor module under a block of fins."""
    s.node()
    s.block(14, 84, 224, 294, FLOOR, FLOOR + 6, "dark")
    s.block(17, 81, 227, 291, FLOOR + 6, FLOOR + 13, "ceramic")
    s.sink(11, 87, 220, 296, FLOOR + 13, 84, 15, "y", "alu")


def memory(s, x):
    s.node()
    s.card("memory", x, 304, 604, FLOOR + 4, FLOOR + 108)
    for k in range(2):
        for i in range(9):
            y = 314 + i * 32
            for a, b in ((x - 3, x - 0.05), (x + 1.65, x + 4.6)):
                s.block(a, b, y, y + 19, FLOOR + 22 + 42 * k, FLOOR + 52 + 42 * k, "chip")


def bracket(s, x):
    s.block(x - 8, x + 10, L - 4, L - 2.6, FLOOR - 6, 116, "alu")


def adapter(s):
    """Switch adapter in slot 4, with its connector to the rear."""
    s.node()
    x, (l, h, y) = SLOTS[3], CARD
    s.card("adapter", x, y, y + l, FLOOR + 5, FLOOR + 5 + h)
    for a, b, c, d in (
        (36, 60, 34, 34),
        (90, 60, 34, 34),
        (150, 64, 26, 26),
        (196, 64, 26, 26),
        (240, 62, 30, 18),
        (240, 88, 30, 18),
        (40, 22, 22, 22),
    ):
        s.block(x - 4, x - 0.05, y + a, y + a + c, FLOOR + b, FLOOR + b + d, "chip")
    s.block(x - 9, x - 1, y + l - 24, y + l + 30, 52, 88, "alu")
    bracket(s, x)


def chess(s, k):
    """ESTIMATE: Micro Channel card with eight chess chips; two of them to a node."""
    s.node()
    x, (l, h, y) = SLOTS[2 - k], CARD
    s.card("chess", x, y, y + l, FLOOR + 5, FLOOR + 5 + h)
    for j in range(2):
        for i in range(4):
            a, b = y + 26 + i * 50, FLOOR + 22 + j * 48
            s.block(x - 3.4, x - 0.05, a, a + 40, b, b + 40, "ceramic")
            s.block(x - 4.4, x - 3.4, a + 10, a + 30, b + 10, b + 30, "gold")
    for b in (28, 62):
        s.block(x - 3.6, x - 0.05, y + 238, y + 268, FLOOR + b, FLOOR + b + 28, "chip")
    for i in range(6):
        s.block(
            x - 2.6,
            x - 0.05,
            y + 278 + 17 * (i % 2),
            y + 290 + 17 * (i % 2),
            FLOOR + 24 + 28 * (i // 2),
            FLOOR + 46 + 28 * (i // 2),
            "chip",
        )
    bracket(s, x)


def disk(s, y):
    s.node()
    s.block(224, 249, y, y + 147, 16, 118, "fin")
    s.quad([(223.9, y + 147, 16), (223.9, y, 16), (223.9, y, 118), (223.9, y + 147, 118)], "disk")
    s.block(226, 247, y + 147, y + 152, 30, 100, "dark")


def supervisor(s):
    """Node supervisor card over the front bay, with the daughter card that makes the node's voltages from 48 volts."""
    s.node()
    z = 92
    s.flat("supervisor", 9, 277, 6, 172, z)
    s.flat("daughter", 122, 270, 10, 130, z + 14)
    s.sink(126, 150, 38, 96, z + 14, 34, 14, "x")
    s.sink(196, 258, 66, 94, z + 14, 34, 18, "y")
    for a, b, c, d, h, col in ((14, 16, 10, 46, 12, "plug"), (12, 78, 12, 30, 5, "chip"), (12, 156, 42, 10, 12, "plug"), (68, 90, 8, 36, 12, "plug"), (68, 134, 10, 34, 12, "plug"),
                               (86, 18, 24, 34, 14, "plug"), (40, 40, 22, 22, 4, "chip"), (40, 100, 20, 20, 4, "chip"), (92, 90, 14, 24, 12, "plug")):  # fmt: skip
        s.block(a, a + c, b, b + d, z, z + h, col)
    for x in (112, 118):
        s.rod(x + 60, 116, 0, 6, z + 14, z + 34, "copper", "z", 10)
    for x, y in ((14, 10), (272, 10), (14, 166), (272, 166), (120, 166)):
        s.rod(x, y, 0, 2.6, 1.4, z - 1.6, "bright", "z", 6)


def lid(s):
    """Top cover with six captive screws."""
    s.node()
    s.block(-0.8, W + 0.8, 3, L - 3, H + 0.2, H + 1.6, "zinc")
    for x in (-0.8, W - 0.4):
        s.block(x, x + 1.2, 3, L - 3, H - 12, H + 0.2, "zinc")
    for x in (12, W - 12):
        for y in (20, L / 2, L - 20):
            s.rod(x, y, 0, 4.4, H + 1.6, H + 4.6, "bright", "z", 12)


# --- the switch ---------------------------------------------------------------------------------------------------------------------
def tray(s):
    """Inner chassis of the SP Switch behind its face: two supply cards and the switch supervisor card, fans, cross bars."""
    s.at(lay.FRAMES["left"], lay.Y0 - lay.FACE, lay.SWITCH_Z)
    s.block(-280, 280, 2, 700, 4, 5.4, "zinc")
    for x in (-280, 278.6):
        s.block(x, x + 1.4, 2, 700, 5.4, 60, "zinc")
    s.block(-280, 280, 2.1, 3.4, 5.4, 82, "zinc2")
    s.block(-280, 280, 698.6, 700, 5.4, 30, "zinc2")
    for x in (-262, 92):
        s.flat("psboard", x, x + 170, 78, 228, 14)
        s.sink(x + 40, x + 130, 110, 190, 14, 46, 16, "y")
        for y in (90, 206):
            s.rod(x + 20, y, 0, 8, 14, 38, "dark", "z", 10)
    s.flat("daughter", -78, 78, 92, 214, 14)
    for a, b in ((-50, 120), (-10, 120), (30, 120), (-30, 164), (14, 164)):
        s.block(a, a + 24, b, b + 24, 14, 18, "chip")
    s.block(-278, 278, 240, 243, 5.4, 34, "zinc2")
    for x in (-262, -156, -50, 56):
        small_fan(s, x)


def small_fan(s, x):
    s.block(x, x + 74, 6, 32, 6, 80, "black")
    s.front(x, x + 74, 6, 80, 5.9, "fan")
    s.quad([(x + 74, 32.1, 6), (x, 32.1, 6), (x, 32.1, 80), (x + 74, 32.1, 80)], "fan")


def tray_fan(s):
    s.at(lay.FRAMES["left"], lay.Y0 - lay.FACE, lay.SWITCH_Z)
    small_fan(s, 162)
    s.cord([(170, 34, 16), (160, 44, 12), (140, 48, 12)], 1.6, "cord")
    s.block(130, 140, 44, 52, 8, 16, "plug")


def switchboard(s):
    """Eight switch chips under heat sinks: five in a row, three across, as the catalogue draws them; connectors along the rear."""
    s.at(lay.FRAMES["left"], lay.Y0 - lay.FACE, lay.SWITCH_Z)
    s.flat("switchboard", -210, 210, 330, 630, 16)
    for x, y in ((-170, 540), (-104, 540), (-38, 540), (28, 540), (94, 540), (94, 474), (94, 408), (94, 342)):
        s.block(x, x + 46, y, y + 46, 16, 20, "ceramic")
        s.sink(x + 1, x + 45, y + 1, y + 45, 20, 22, 9)
    for i in range(34):
        x = -204 + i * 12.2
        s.block(x, x + 7, 600, 628, 16, 38, "plug")
    s.block(-160, -60, 336, 346, 16, 26, "plug")


# --- the power unit -----------------------------------------------------------------------------------------------------------------
def module(s, front):
    """One of the three power modules; `front` is a sheet with the printed faces."""
    w, h = lay.POWER
    x0, z0 = -w / 2 + 12, lay.POWER_Z + 8
    x1, z1 = x0 + 138, lay.POWER_Z + h - 8
    front.face("left").front(x0, x1, z0, z1, 24, front.bit("power", (12 / w, 8 / h, 150 / w, 1 - 8 / h)))
    s.face("left").sides(x0, x1, 24, 560, z0, z1, "zinc")
    s.block(x0 + 30, x1 - 30, 560, 584, z0 + 40, z1 - 60, "dark")
    front.handle(x0 + 22, z0 + 70, z1 - 80, 24, 30, 4)


def bay(s):
    """The empty place of that module."""
    w, h = lay.POWER
    x0, z0 = -w / 2 + 11, lay.POWER_Z + 7
    s.face("left")
    s.block(x0 + 140, x0 + 141, 25, 800, z0, z0 + h - 14, "zinc2")
    s.block(x0, x0 + 140, 640, 642, z0, z0 + h - 14, "zinc2")
    s.block(x0 + 40, x0 + 100, 600, 640, z0 + 45, z0 + 180, "dark")


def air_filter(s):
    """Foam in a frame, in front of the power modules."""
    s.face("left")
    s.block(-294, 294, -14, 10, 158, 338, "foam")
    for x0, x1, z0, z1 in ((-301, 301, 153, 162), (-301, 301, 334, 343), (-301, -291, 162, 334), (291, 301, 162, 334)):
        s.block(x0, x1, -16, 12, z0, z1, "black2")
