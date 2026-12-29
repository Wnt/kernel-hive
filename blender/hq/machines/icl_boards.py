"""Boards of the ICL TeamServer Hi: main board on its tray, memory and processor cards, two plain adapter cards, the disk backplane and the
cabinet's control board. Sockets, headers and jumpers follow TH99's line drawings; chips and tracks are ESTIMATE (icl.sources.md, "Inside").

Each board is built flat, components up, and then turned into the cabinet's frame (icl_layout.py)."""

import geo
import ports
from bits import Kit
from geo import Matrix

from machines import icl_inart as ink
from machines import icl_layout as lay
from machines.dl380g9_kit import block, rect, sheet

T = 1.6  # thickness of a board
FACE = lay.BOARD_AT[0] + T  # component side of the main board, in x


def frame(x, y, z, at):
    """Matrix with these three axes: along the board, across it, away from it."""
    m = Matrix.Identity(4)
    for i, axis in enumerate((x, y, z)):
        for j in range(3):
            m[j][i] = axis[j]
    return Matrix.Translation(at) @ m


UP, REAR, RIGHT = (0, 0, 1), (0, 1, 0), (1, 0, 0)
MAIN = ((0, 0, 1), (0, -1, 0), RIGHT)
CARD = (UP, RIGHT, REAR)


def kit(art):
    return Kit(art["patch"], art["rects"])


def turned_in(obs, m):
    for ob in obs:
        ob.data.transform(m)
    return obs


def pcb(k, w, h, front, back):
    """Board from (0, 0) to (w, h), its component side at z 0."""
    k.at()
    k.box(w, h, T, "pcbedge", w / 2, h / 2, -T, top=front)
    n = k._add([(w, 0, -T), (0, 0, -T), (0, h, -T), (w, h, -T)])
    u0, v0, u1, v1 = k.rects[back][0]
    k.poly([n, n + 1, n + 2, n + 3], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])


def flat_chip(k, x, y, side, h=3.4):
    """Square chip with legs on four sides, no print."""
    k.at(x, y)
    k.box(side, side, h - 0.4, "chip", z=0.4, taper=0.5)
    e = side / 2 + 0.9
    for s in (-1, 1):
        k.box(1.9, side - 3, 0.5, "pin", x=s * e, z=0.02)
        k.box(side - 3, 1.9, 0.5, "pin", y=s * e, z=0.02)


def small_chip(k, x, y, turn, ln=18.0, w=7.6):
    k.at(x, y, rz=90 * turn)
    k.box(ln, w, 2.4, "chip", z=0.3, taper=0.4)
    for s in (-1, 1):
        k.box(ln - 1.5, 1.6, 0.5, "pin", y=s * (w / 2 + 0.7), z=0.02)


def slot(k, x, y, ln, w, h, col, split=None):
    """Edge connector: body with a groove; `split` = place of the key, from its middle."""
    k.at(x, y)
    k.box(ln, w, h, col)
    parts = [(-ln / 2 + 3, ln / 2 - 3)] if split is None else [(-ln / 2 + 3, split - 1.5), (split + 1.5, ln / 2 - 3)]
    for a, b in parts:
        k.box(b - a, 2.4, 0.08, "void", x=(a + b) / 2, z=h)


def header(k, x, y, n, turn=0):
    """Two rows of pins in a plain black strip."""
    k.at(x, y, rz=90 * turn)
    k.box(n * 2.54, 5.0, 2.4, "socket")
    for i in range(n):
        for s in (-1, 1):
            k.box(0.6, 0.6, 6.0, "gold", x=(i - (n - 1) / 2) * 2.54, y=s * 1.27, z=2.4)


def jumper(k, x, y):
    k.at(x, y)
    k.box(2.5, 7.6, 2.4, "socket")
    for i in (-1, 0, 1):
        k.box(0.6, 0.6, 6.0, "gold", y=i * 2.54, z=2.4)
    k.box(2.4, 5.0, 5.4, "blue", y=1.27, z=2.6)


def simm(k, x, y, filled=True):
    """72-pin SIMM socket, 117 mm, with a module upright in it."""
    k.at(x, y)
    k.box(117, 6.2, 5.6, "slotwhite")
    for s in (-1, 1):
        k.box(5.0, 6.0, 16.0, "slotwhite", x=s * 56.0)
    if filled:
        k.box(107.9, 1.27, 25.4, "pcbback", z=5.6)
        k.box(104, 0.1, 2.0, "gold", y=-0.68, z=5.8)
        for i in range(8):
            k.box(8.6, 2.6, 17.4, "chip", x=(i - 3.5) * 12.6, y=-1.9, z=11)


def main_board(m, art):
    """Board, its tray and the row of slot covers over the card ends."""
    k = kit(art)
    w, h = lay.BOARD
    pcb(k, w, h, "main", "mainback")
    for py in lay.EISA:
        x, y = lay.board(642, py)
        slot(k, x, y, 142.4, 8.4, 15.0, "brown", lay.board(607, py)[0] - x)
    for py in (401, 491):
        x, y = lay.board(519.5, py)
        slot(k, x, y, 74.0, 8.4, 13.0, "slotwhite", lay.board(575, py)[0] - x)
    for py in (419, 436, 452, 469):
        simm(k, *lay.board(284, py))
    for px, py, _ in ink.JUMPERS:
        jumper(k, *lay.board(px, py))
    for px, py, n in ink.HEADERS.values():
        header(k, *lay.board(px, py), n)
    k.at(*lay.board(298, 633), rz=90)
    k.box(2.5, 7.6, 2.4, "socket")
    for a, b, n in ((411, 522, 12), (533, 588, 6)):  # power sockets along the rear edge
        (x0, y), (x1, _) = lay.board(a, 649), lay.board(b, 649)
        k.at((x0 + x1) / 2, y)
        k.box(x1 - x0, 7.6, 9.0, "slotwhite")
        k.box(x1 - x0, 1.6, 12.0, "slotwhite", y=-4.4)
        for i in range(n):
            k.box(2.4, 3.6, 0.1, "void", x=(i - (n - 1) / 2) * (x1 - x0) / n, z=9.0)
    for px, py, side in ink.CHIPS:
        flat_chip(k, *lay.board(px, py), side)
    for px, py, t in ink.SMALL:
        small_chip(k, *lay.board(px, py), t)
    for px, py in ((110, 100), (110, 340), (330, 130), (420, 540), (730, 450)):
        k.at(*lay.board(px, py))
        k.can(8, 12)
    k.at(*lay.board(120, 480))
    k.tube([(9.9, 0), (10, 0.6), (10, 3.4), (9.5, 4)], "steel", "z", 20)  # battery cell
    k.box(3, 24, 0.8, "steel", z=4)
    for u, v in ((6, 6), (w - 12, 6), (6, h - 6), (w - 12, h - 6), (w / 2, 5), (w / 2, h - 5)):
        k.at(u, v)
        k.screw()
    out = turned_in([k.make("bits_main", m["inside"])], frame(*MAIN, (FACE, lay.BOARD_AT[1] + h, lay.BOARD_AT[2])))
    return out + tray(m) + sockets(m, art) + covers(m, art)


def sockets(m, art):
    """Sockets on the upper edge: parallel, serial above serial, mouse above keyboard."""
    top = lay.BOARD_AT[2] + lay.BOARD[0]
    y = [lay.BOARD_AT[1] + (py - 15) * lay.BPY for py in (467, 553)]
    out = ports.dsub(m, {"par": art["rects"]["parface"]}, 25, y[0], FACE + 7.5, top + 0.4, "par")
    for x in (FACE + 7.5, FACE + 21.5):
        out += ports.dsub(m, None, 9, y[1], x, top + 0.4, male=True)
    out.append(geo.box("portbody", (56, 13, 14), (y[0], top - 6.4, FACE + 0.4), m["dark"], 0.4, 1))
    out.append(geo.box("portbody", (32, 13, 28), (y[1], top - 6.4, FACE + 0.4), m["dark"], 0.4, 1))
    for x, my, _ in (lay.KEYS_IN, lay.MOUSE_IN):
        out += ports.minidin(m, {"minidin": art["rects"]["minidin"]}, my, x, top + 0.2)
    out.append(geo.box("portbody", (14.4, 15, 27), (lay.KEYS_IN[1], top - 8.2, FACE + 0.4), m["dark"], 0.4, 1))
    for ob in out:
        ob.data.transform(frame(REAR, UP, RIGHT, (0, 0, 0)))  # built to look to the rear, turned to look up
    return out


def tray(m):
    """Sheet the board stands on, with a folded edge below and in front, on ten pillars."""
    x = lay.BOARD_AT[0] - 7.0
    y0, y1, z0, z1 = 238.0, 566.0, 154.0, 527.0
    k = m["cage"]
    out = [
        sheet(
            "boardtray",
            rect(y0, y1, z0, z1, 3, 2),
            [rect(300, 330, 160, 172, 3, 2), rect(470, 500, 160, 172, 3, 2)],
            x,
            x - 1.2,
            k,
            "x",
            back=True,
        )
    ]
    out.append(block("trayedge", x - 1.2, x + 11, y0, y0 + 1.2, z0 + 2, z1 - 2, k))
    out.append(block("trayedge", x - 1.2, x + 11, y0 + 1, y1 - 2, z0, z0 + 1.2, k))
    for y in (262, 402, 545):
        for z in (172, 340, 505):
            out.append(geo.cylinder("pillar", 3, x, lay.BOARD_AT[0], "x", m["steel"], (y, z), 8, 0))
    return out


def slot_y(i):
    return lay.BOARD_AT[1] + (lay.EISA[i] - 15) * lay.BPY


def covers(m, art):
    """Rail over the card ends; the slots without a card have a blank cover."""
    x0, x1, z = lay.BOARD_AT[0] - 8.2, 112.0, 526.6
    y0, y1 = slot_y(0) - 13, slot_y(7) + 13
    holes = [rect(FACE + 6, 104, slot_y(i) - 6.4 + 5, slot_y(i) + 6.4 + 5) for i in range(8)]
    out = [sheet("slotrail", rect(x0, x1, y0, y1 + 6), holes, z + 1.2, z, m["cage"], "z", back=True)]
    for i in range(8):
        if i not in (5, 7):
            out.append(block("blank", FACE + 1, 109, slot_y(i) - 4.2, slot_y(i) + 14.2, z + 1.25, z + 2.1, m["steel"]))
    return out


def card(m, art, py, face, back, w, h, u0, fill):
    """A card in the slot of row `py`: board, contacts, whatever `fill(kit)` puts on it. `u0`: height of its lower end."""
    k = kit(art)
    pcb(k, w, h, face, back)
    fill(k)
    y = lay.BOARD_AT[1] + (py - 15) * lay.BPY
    return turned_in([k.make("bits_card", m["inside"])], frame(*CARD, (FACE + 5.6, y + T / 2, u0)))


SL_MID = lay.BOARD_AT[2] + (519.5 - 13) * lay.BPX  # middle of SL1 and SL2, in z


def memory_card(m, art):
    """Eight sockets for 72-pin modules in two columns, four of them filled."""
    q = lay.CARD_PX

    def fill(k):
        for i, py in enumerate((67, 84, 101, 119)):
            for px in (243, 560):
                simm(k, (px - 38) * q, 8 + (258 - py) * q, i > 1)
        for j in range(4):
            k.at((402 - 38) * q, 8 + (258 - (67, 84, 101, 119)[j]) * q, rz=90)
            k.box(2.5, 7.6, 2.4, "socket")
        for i in range(5):
            small_chip(k, 60 + 40 * i, 30, 0)

    return card(m, art, 401, "mem", "cardback", 694 * q, 106.0, SL_MID - (531 - 38) * q, fill)


def cpu_card(m, art):
    """Processor in a lever socket at the lower end, under a plain finned heat sink."""
    q = lay.CARD_PX

    def fill(k):
        x, y = (108 - 25) * q, 8 + (260 - 92) * q
        k.at(x, y)
        k.box(52, 56, 7.0, "slotwhite")
        k.box(2.2, 50, 2.2, "steel", x=-28.5, z=4)
        k.box(49.5, 49.5, 3.6, "socket", z=7.0)
        k.box(48, 48, 2.6, "sinkgrey", z=10.6)
        for i in range(9):
            k.box(1.6, 48, 13, "sinkgrey", x=(i - 4) * 5.7, z=13.2)
        for px, py in ((676, 77), (676, 86), (107, 199), (107, 209)):
            k.at((px - 25) * q, 8 + (260 - py) * q)
            k.box(7.6, 2.5, 2.4, "socket")
            for i in (-1, 0, 1):
                k.box(0.6, 0.6, 6, "gold", x=i * 2.54, z=2.4)
        flat_chip(k, 130, 62, 32)
        flat_chip(k, 182, 62, 32)
        for i in range(5):  # cache, ESTIMATE
            small_chip(k, 105 + 26 * i, 26, 0, 20, 8.6)
        for i in range(4):
            small_chip(k, 232 + 12 * i, 50, 1, 20, 7.6)

    return card(m, art, 491, "cpu", "cardback", 702 * q, 106.0, SL_MID - (567 - 25) * q, fill)


def adapter(m, art, i, which):
    """Plain adapter card in slot `i`: "vga" or "scsi". Which cards the machine had is not known."""
    w, h, zb = 168.0, 107.0, 529.0
    k = kit(art)
    pcb(k, w, h, which, "cardback")
    fill_adapter(k, which)
    y = slot_y(i)
    obs = turned_in([k.make("bits_card", m["inside"])], frame(*CARD, (FACE + 7.0, y + T / 2, zb - 2.7 - w)))
    obs.append(block("bracket", FACE + 1, 109, y - 4.2, y + 14.2, zb - 0.9, zb, m["steel"]))
    if which == "vga":
        obs += turned_in(
            ports.dsub(m, {"vga": art["rects"]["vgaface"]}, 9, lay.VGA[1], lay.VGA[0], zb, "vga"),
            frame(REAR, UP, RIGHT, (0, 0, 0)),
        )
    return obs


def fill_adapter(k, which):
    k.at(88, 1)
    k.box(140, 1.8, 7.5, "gold", y=-1, z=-T)
    flat_chip(k, 88, 60, 30)
    for j in range(4):
        small_chip(k, 30, 34 + 18 * j, 0)
    small_chip(k, 128, 34, 0, 34, 14)
    k.at(140, 72)
    k.box(12, 5, 4, "steel", z=0.4)
    if which == "scsi":
        header(k, 60, 100, 25)


def backplane(m, art):
    """Board behind the disks with one connector for each place; power and signal sockets on its rear."""
    k = kit(art)
    w, h = 244.0, 398.0
    pcb(k, w, h, "back", "backback")
    z0 = lay.CAGE[3]
    for z in lay.ROWS:
        for x in lay.COLS:
            k.at(x + w / 2, z - z0)
            k.box(8.0, 62.0, 7.0, "socket")
            k.box(4.4, 58.0, 0.08, "void", z=7.0)
            k.at(x + w / 2 + 11, z - z0)
            small_chip(k, x + w / 2 + 16, z - z0 + 20, 1)
    for x in (12, w - 12):
        for y in (10, h / 2, h - 10):
            k.at(x, y)
            k.screw()
    # front face looks forward: along +x, up, forward
    return turned_in([k.make("bits_back", m["inside"])], frame(RIGHT, UP, (0, -1, 0), (-w / 2, lay.PLANE, z0)))


def control_board(m, art):
    """obServer calls it CCS; beside the disks, where its drawing has it. Its parts are ESTIMATE."""
    x, y0, y1, z0, z1 = lay.CCS
    k = kit(art)
    w, h = y1 - y0, z1 - z0
    pcb(k, w, h, "ccs", "cardback")
    flat_chip(k, 48, 62, 26)
    flat_chip(k, 92, 70, 20)
    for i in range(3):
        small_chip(k, 24 + 28 * i, 26, 0)
    header(k, 60, 104, 13)
    header(k, 116, 40, 8, 1)
    for u, v in ((5, 5), (w - 5, 5), (5, h - 5), (w - 5, h - 5)):
        k.at(u, v)
        k.screw()
    obs = turned_in([k.make("bits_ccs", m["inside"])], frame(REAR, UP, RIGHT, (x + 6 + T, y0, z0)))
    for y in (y0 + 5, y1 - 5):
        for z in (z0 + 5, z1 - 5):
            obs.append(geo.cylinder("pillar", 3, x - 1, x + 6, "x", m["steel"], (y, z), 8, 0))
    return obs
