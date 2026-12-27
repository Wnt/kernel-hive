"""What lies on the bottom cover of the ImageWriter: logic board, insulator, transformer, noise filter, power switch, and the small board
under the control panel. Which parts there are, and roughly where, follows figures 1 and 2 of Apple's illustrated parts (May 1984);
sizes, exact places and the layout of the boards are ESTIMATES. Case frame of imagewriter_layout.py."""

import math

import geo
from machines import imagewriter_layout as lay
from machines import imagewriter_mech as mech
from machines.ibm5160_boards import Kit, chips, sheet, small
from machines.ibm5160_layout import Board

BOARD = (128.0, 42.0, 7.2, 212.0, 214.0)  # x, y, upper face, width, depth
TRANS = (84.0, 211.0)
PCB = (354.8, 17.0, 34.4, 42.0, -13.6)  # under the control panel: x, y, width, depth, below the plate


def logic():
    """Components under the cross beams of the frame are low ones: there are 6.8 mm of room."""
    w, h = BOARD[3:]
    b = Board("iwlogic", w, h, [(0, 0, 0, 0), (w, 0, w, 0), (w, h, w, h), (0, h, 0, h)])
    b.dip(40, 92, 40, "", 90)
    b.dip(104, 92, 40, "", 90)
    b.dip(40, 122, 28, "", 90)
    b.dip(90, 122, 28, "", 90)
    b.dip(140, 122, 24, "", 90)
    for i, y in enumerate((146, 164, 182)):
        for c in range(6):
            b.dip(22 + 30 * c, y, 16 if (i + c) % 3 else 14, "", 90)
    for x in (152, 180):
        b.dip(x, 92, 16, "", 90)
    for y in (36, 50):  # SW1 and SW2
        b.dip(176, y, 16, "", 90, 7.62, "switch")
    b.many("trimmer", [(154, 36), (154, 50)])
    b.many("disc", [(37 + 30 * c, y) for c in range(5) for y in (154, 173)], 90)
    b.many("resistor", [(14 + 8 * i, 64) for i in range(14)], 90)
    b.many("resistor", [(14 + 8 * i, 26) for i in range(12)], 90)
    b.many("resistor", [(130 + 7 * i, 66) for i in range(4)], 90, col="blue")
    return b


def panel_board():
    w, h = PCB[2:4]
    return Board("iwpanel", w, h, [(0, 0, 0, 0), (w, 0, w, 0), (w, h, w, h), (0, h, 0, h)])


def mainboard(m, arts):
    x, y, z, w, h = BOARD
    b, k = logic(), Kit(arts, (x, y, z))
    sheet(k, b)
    chips(k, b)
    small(k, b)
    k.at(w / 2, 2.5, 0).box(w - 24, 2.4, 34, "alu", z=0.4)  # the long heat sink on the front edge
    k.at(w / 2, 6.5, 0).box(w - 24, 6, 2, "alu", z=0.4)
    for i in range(8):  # power transistors along it
        k.at(26 + 23 * i, 5.0, 14).box(10, 3, 15, "transistor", y=1.0)
        for d in (-2.5, 0, 2.5):
            k.at(26 + 23 * i + d, 6.2, 0).wire([(0, 0, 0.5), (0, 0, 14.5)], 0.45)
    for q, r, t in ((20, 11, 34), (48, 9, 30), (72, 9, 30), (96, 6.5, 24)):
        k.at(q, 44, 0.4).tube([(r, 0), (r, t - 1), (r - 1, t), (r - 1.6, t, "captop"), (r - 2, t - 0.3)], "cap", "z", 20)
    for i in range(3):  # fuses in their clips
        k.at(118, 34 + 8 * i, 5.2).tube([(2.6, -10), (2.6, -5, "glass"), (2.6, 5), (2.6, 10)], "pin", "x", 10)
        for s in (-7.5, 7.5):
            k.at(118 + s, 34 + 8 * i, 0).box(4, 6.4, 3, "pin")
    for q, r, n in ((8, 100, 26), (202, 70, 20), (202, 118, 14), (8, 182, 20)):  # plugs of the leads
        k.at(q, r, 0).box(6.4, n * 1.3, 6.2, "nylon", z=0.2)
    for q, r in ((6, 14), (206, 14), (6, 208), (206, 200)):
        k.at(q, r, 0).screw(3.0, 0, 1.6)
    return [k.make("bits_logic", m["board"], 35)]


def insulator(m, arts):
    x, y, _, w, h = BOARD
    k = mech.kit(arts)
    k.at(x + w / 2, y + h / 2, 2.8).box(w, h, 0.6, "insul", floor=True)
    return [k.make("bits_insulator", m["bits"], 30)]


def transformer(m, arts):
    x, y = TRANS
    k = mech.kit(arts)
    k.at(x, y, 2.6).box(84, 34, 1.8, "zinc", floor=True)
    k.at(x, y, 4.4).box(64, 32, 54, "lam")
    k.box(65, 20, 55, "zinc", z=-0.2)
    for s in (-1, 1):
        k.box(42, 9, 36, "tape", y=s * 20.4, z=9, floor=True)
        k.at(x + s * 37, y, 4.4).screw(3.4, 0, 2.2)
        k.at(x, y, 4.4)
    for i, c in enumerate(("red", "red", "blue", "blue", "black")):
        k.at(x + 22, y - 10 + 5 * i, 58).wire([(0, 0, 0), (8, 0, 2), (13, 0, 0)], 1.0, c, 6)
    return [k.make("bits_transformer", m["bits"], 30)]


def mains(m, arts):
    """Noise filter behind the inlet and the on/off switch on its tall bracket, straight under the button of the control panel."""
    k = mech.kit(arts)
    k.at(128, 268.4, 2.5).box(44, 11, 20, "zinc", floor=True)
    k.box(20, 0.6, 9, "white", y=-5.7, z=6, floor=True)
    x, y = lay.PANEL[0] + 0.47 * lay.PANEL[2], lay.PANEL[1] + 0.875 * lay.PANEL[3]
    k.at(x, y + 13, 2.5).box(26, 1.6, 76, "zinc", floor=True)
    k.box(26, 14, 1.6, "zinc", y=7, floor=True)
    k.at(x, y + 2, 58).box(18, 20, 24, "black", floor=True)
    k.box(9, 4, 5.4, "white", y=-2, z=24)
    k.at()
    for i, c in enumerate(("black", "white", "darkgreen")):  # leads along the rear and the right side
        q = 2.2 * i
        k.wire([(106, 268 + q, 9), (100, 268 + q, 8), (98, 262, 5 + q)], 1.0, c, 6)
        k.wire([(150, 266 + q, 12), (200, 266 + q, 10), (330, 266 + q, 10), (378 + q, 262, 9), (384 + q, 240, 9), (386 + q, 120, 9), (384 + q, 92, 14), (374 + 3 * i, 88, 40), (370 + 3 * i, 84, 58)], 1.0, c, 6)
    return [k.make("bits_mains", m["bits"], 35)]


def switchboard(m, arts):
    """The board under the control panel: three push switches and three lamps. It is built flat and tilted with the panel."""
    x, y, w, h, z = PCB
    px, py, pw, pd, pz, fall = lay.PANEL
    long = pd / math.cos(math.radians(fall))
    k = Kit(arts, (x - px, y - py, z))
    sheet(k, panel_board())
    for n in ("select", "linefeed", "formfeed"):
        u, v = lay.BUTTONS[n][:2]
        k.at(u * pw - x + px, v * long - y + py, 0).box(7, 7, 5.2, "black")
        k.box(3, 3, 1.0, "wwhite", z=5.2)
    k.at(13, 5, -1.6, ry=180).box(20, 5, 6, "nylon")
    return [geo.move(k.make("bits_panel_board", m["board"], 35), (px, py, pz), (-fall, 0, 0))]
