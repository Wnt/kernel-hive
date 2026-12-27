"""The inside of one thin node, part by part as IBM's parts catalogue takes it apart (assemblies 26 and 27). Places come from IBM's top view
(volume 3, figures 1-10 and 1-12), read at 285 x 684 mm: x from its left wall, y from its face inwards, z from its floor. Sources: deepblue.sources.md, "Inside"."""

from machines import deepblue_incard as card
from machines import deepblue_inlay as plan
from machines.deepblue_inkit import SLOT, X0, Z0, H, Inner, L, W

FLOOR, MEMORY, SLOTS, CARD, MEMCARD = plan.FLOOR, plan.MEMORY, plan.SLOTS, plan.CARD, plan.MEMCARD
FOOT = FLOOR + 5  # lower edge of a card in its slot
DISKS = (246.0, 452.0)  # y of the two disks
LEADS = ("red", "cord", "cord", "yellow")
__all__ = ["Inner", "SLOT", "X0", "Z0"]


def shell(s):
    """Floor, walls and inner fronts; its printed face and back are on the other sheet."""
    s.node()
    s.block(0, W, 2, L - 1, 0, 1.4, "zinc")
    for x, i in ((0, 1), (W - 1.4, -1)):
        s.block(x, x + 1.4, 2, L - 1, 1.4, H, "zinc")
        a, b = sorted((x + (1.4 if i > 0 else 0), x + (1.4 if i > 0 else 0) + i * 7))
        s.block(a, b, 214, L - 2, H - 1.4, H, "zinc")  # folded edge
    s.block(1.4, W - 1.4, 2.2, 3.2, 1.4, H, "zinc2")
    s.block(1.4, W - 1.4, L - 2.6, L - 1.6, 1.4, H, "zinc2")
    for a, b in ((1.4, 112), (216, W - 1.4)):  # open over the cards
        s.block(a, b, L - 12, L - 2.6, H - 1.4, H, "zinc")
    for y in (60, 230, 330, 430, 530, 630):  # rivets of the runners
        for x in (1.4, W - 1.4):
            for z in (30, 120):
                s.rod(0, y, z, 2.6, x - 0.9, x + 0.9, "bright", "x", 8)
    for y in range(230, 670, 60):  # posts under the planar
        for x in (11, 272):
            s.rod(x, y, 0, 3, 1.4, FLOOR - 1.7, "steel2", "z", 6)
    for x in SLOTS:  # the wall with the places of the four cards: guides and the ground springs of the connector plate
        s.block(x - 8, x - 6.6, L - 16, L - 2.6, FOOT + 8, 124, "zinc")
    s.quad([(W - 14, L - 2.7, 6), (W - 132, L - 2.7, 6), (W - 132, L - 2.7, 36), (W - 14, L - 2.7, 36)], "bulkhead")
    for i in range(5):
        s.block(150 + i * 24, 164 + i * 24, L - 7, L - 2.6, 38, 41, "chromate")
    fan_bracket(s, 4, 632, 92)
    s.fan(6, 640, 40, 92)
    s.cord([(94, 650, 48), (102, 640, 40), (108, 620, 30), (106, 600, 20)], 1.4, "red", 5, 4)
    s.cord([(96, 650, 46), (105, 641, 38), (111, 620, 29), (109, 600, 20)], 1.4, "cord", 5, 4)
    s.block(103, 113, 592, 602, 16, 27, "white")
    for x in (13, 90, 180, 271):  # posts of the supervisor card
        for y in (11, 169):
            s.rod(x, y, 0, 3, 1.4, FLOOR - 1.7, "steel2", "z", 6)
    # disk bay: a long bracket on a shelf, with rubber feet
    s.block(222, 223.2, 236, 612, 21, 60, "zinc")
    s.block(222, 254, 236, 612, 20, 21.4, "zinc")
    s.block(252.8, 254, 236, 612, 21, 118, "zinc")
    for y in (244, 420, 604):
        for x in (227, 249):
            s.rod(x, y, 0, 4, FLOOR, 20, "black2", "z", 10)


def fan_bracket(s, x, y, a):
    """Sheet that holds a fan, with the wide lip on the floor."""
    s.block(x, x + 1.4, y, y + 38, FLOOR, 40 + a, "zinc")
    s.block(x, x + a + 4, y, y + 1.4, 34, 40, "zinc")
    s.block(x, x + a + 4, y, y + 1.4, 36 + a, 44 + a, "zinc")
    s.block(x, x + a + 4, y, y + 38, 41 + a, 42.4 + a, "zinc")


def guides(s):
    """Fans 2 and 4 in the bracket that also carries the slotted fingers for the four Micro Channel cards."""
    s.node()
    for x, a in ((10, 80), (96, 90)):
        s.fan(x, 178, 38, a)
        s.loom([(x + a - 4, 206, 44), (x + a - 2, 214, 34), (x + a - 10, 212, 26), (x + a - 18, 196, 24)], ("red", "cord"), 1.3, 2.7, per=4)  # fmt: skip
        s.block(x + a - 24, x + a - 12, 184, 196, 19, 29, "white")
    s.block(6, 188, 206, 207.4, 128, 138, "zinc")
    s.block(6, 188, 176, 207.4, 137, 138.4, "zinc")
    s.block(6, 7.4, 176, 207.4, 34, 137, "zinc")
    s.block(186.6, 188, 176, 340, 60, 138.4, "zinc")  # arm along to the guides
    s.block(114, 214, 322, 323.4, 40, 142, "zinc")
    s.block(114, 214, 322, 336, 141, 142.4, "zinc")
    for x in SLOTS:  # fingers with a slot
        for a in (-5.4, 1.4):
            s.block(x + a, x + a + 3.2, 323.4, 341, 44, 140, "guide")
        s.block(x - 5.4, x + 4.6, 323.4, 328, 44, 140, "guide")
    for x in (124, 160, 204):
        s.rod(x, 0, 60, 2.6, 320.6, 322, "bright", "y", 8)


def fan_part(s):
    """Fan 3 on its bracket, with four rubber isolators and a plug of two leads."""
    s.node()
    s.fan(193, 178, 36, 88)
    s.block(189.4, 282, 206.5, 208, 24, 36, "zinc")
    s.block(189.4, 282, 206.5, 208, 124, 132, "zinc")
    s.block(189.4, 190.8, 176, 208, 24, 132, "zinc")
    s.block(189.4, 282, 176, 208, 130.6, 132, "zinc")
    for x in (199, 275):
        for z in (42, 118):
            s.rod(x, 0, z, 4.6, 203.4, 212, "black2", "y", 10)
    s.loom([(202, 180, 40), (196, 174, 34), (192, 173, 48), (184, 173, 58)], ("red", "cord"), 1.3, 2.7, (0, 0, 1))
    s.block(174, 186, 169, 177, 53, 63, "white")


def planar(s):
    s.node()
    x, y, w, d = plan.PLANAR
    old = s.inset(x, y, FLOOR)
    s.populated("planar")
    s.screws(*((u, v, 0) for u in (5, w - 5) for v in (5, d - 5)), (100, 130, 0), (238, 230, 0), (104, 330, 0))
    s.m = old
    # the card on edge at the right rear: Ethernet riser, one corner cut
    old = s.inset(258, 590, FLOOR + 4, True)
    s.bare("riser", 76, 86, [(0, 0), (76, 0), (76, 70), (62, 86), (0, 86)])
    for u, v, a, b in ((24, 28, 22, 22), (54, 30, 12, 20), (26, 60, 16, 9), (54, 60, 22, 14)):
        s.p_qfp(u, v, a, b)
    s.block(66, 82, 8, 24, 0, 13, "steel2")
    s.m = old
    s.block(254, 264, 596, 660, FLOOR, FLOOR + 10, "slot")


def cpu(s):
    """Processor module under a tall block of fins, at U21 of the planar."""
    s.node()
    x, y = plan.gif(92, 50, 151, 112)[:2]
    x, y = x + plan.PLANAR[0], y + plan.PLANAR[1]
    s.block(x - 25, x + 25, y - 25, y + 25, FLOOR, FLOOR + 4.4, "dark")
    s.block(x - 22, x + 22, y - 22, y + 22, FLOOR + 4.4, FLOOR + 9, "ceramic")
    s.sink(x - 31, x + 31, y - 30, y + 28, FLOOR + 9, 78, 17, "y", "alu")
    for q in (-1, 1):  # spring bar over the fins
        s.block(x + q * 3 - 1, x + q * 3 + 1, y - 36, y + 33, FLOOR + 20, FLOOR + 22, "bright")
        s.rod(x + q * 24, y - 27, 0, 2.4, FLOOR, FLOOR + 14, "bright", "z", 8)


def memory(s, x):
    """Memory card: eight memory modules leaning in their sockets, three controllers at the foot."""
    s.node()
    w, h, y = MEMCARD
    s.inset(x, y, FOOT, True)
    s.carded("memory", "memback", w, h, plan.TONGUE["memory"])
    u0, v0, u1, v1 = s.rects["simm"][0]
    for u, v in plan.SIMMS:
        s.box(126, 6.4, 5.4, "cream", u, v - 5, 0)
        for q in (-1, 1):
            s.box(4, 6, 11, "cream", u + q * 61, v - 3, 0, None, 0.5)
        a, b = (v - 5, 4.6), (v + 6.4, 13.4)  # foot and head of the module in the plane across the card
        n = s._add([(u - 54, a[0], a[1]), (u + 54, a[0], a[1]), (u + 54, b[0], b[1]), (u - 54, b[0], b[1])])
        s.poly([n, n + 1, n + 2, n + 3], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        n = s._add([(u + 54, a[0] + 0.8, a[1] - 1.2), (u - 54, a[0] + 0.8, a[1] - 1.2), (u - 54, b[0] + 0.8, b[1] - 1.2), (u + 54, b[0] + 0.8, b[1] - 1.2)])  # fmt: skip
        s.poly([n, n + 1, n + 2, n + 3], "board")
        n = s._add([(u - 54, b[0], b[1]), (u + 54, b[0], b[1]), (u + 54, b[0] + 0.8, b[1] - 1.2), (u - 54, b[0] + 0.8, b[1] - 1.2)])  # fmt: skip
        s.poly([n, n + 1, n + 2, n + 3], "edge")
        dy, dz = b[0] - a[0], b[1] - a[1]
        for i in range(9):
            c = u - 54 + 11 + i * 10.7
            p = [(a[0] + dy * t - 1.2 * k, a[1] + dz * t + 1.9 * k) for t, k in ((0.34, 0), (0.88, 0), (0.88, 1), (0.34, 1))]  # fmt: skip
            e = [s._add([(c + g, *q) for q in p]) for g in (-4, 4)]
            s.poly([e[0] + 3, e[1] + 3, e[1] + 2, e[0] + 2], "chip")
            s.poly([e[0], e[1], e[1] + 3, e[0] + 3], "chip")
            s.poly([e[0] + 2, e[1] + 2, e[1] + 1, e[0] + 1], "chip")
            s.poly([e[0], e[0] + 3, e[0] + 2, e[0] + 1], "chip")
            s.poly([e[1] + 3, e[1], e[1] + 1, e[1] + 2], "chip")


def channel_card(s, x, name):
    """A long Micro Channel card: holder at its front end, tie bar and bracket at the rear."""
    s.node()
    w, h, y = CARD
    s.inset(x, y, FOOT, True)
    s.carded(name, "cardback", w, h, plan.TONGUE["card"])
    s.box(9, h - 16, 5, "guide", 3.5, h / 2 + 4, -3.4)  # blue holder at the front end
    s.box(12, 20, 9, "guide", 5, h - 16, -4)
    s.box(3, 12, 2, "guide", 13, h - 16, 1)
    # bracket: steel strip with spring fingers at the rear
    s.box(1.4, 124, 21, "chromate", w + 1, h / 2 - 1, -6)
    for v in (24, h - 14):
        s.box(12, 9, 1.4, "chromate", w - 5, v, 0.1)
        s.screws((w - 6, v, 1.4))
    for i in range(8):
        for z in (-6.8, 14.6):
            s.box(3.6, 9, 0.5, "bright", w + 0.2, 14 + i * 14, z)


def adapter(s):
    """Switch adapter in slot 4, with the plug for its cable at the rear."""
    channel_card(s, SLOTS[3], "adapter")
    s.box(20, 32, 14, "steel2", CARD[0] - 9, 70, 1)


def chess(s, k):
    """Two of them to a node, eight chips each, after IBM's film of an earlier one."""
    channel_card(s, SLOTS[2 - k], "chess")
    card.parts(s, k == 0)


def disk(s, y):
    """Drive on edge, lid to the right, with its board at the left and the plugs at the rear end."""
    s.node()
    x, z, w, h = 226.4, 23.0, 147.0, 102.0
    s.block(x + 1, x + 24, y, y + w, z, z + h, "fin")
    old = s.inset(x + 24.05, y, z, True)
    s.label("disk", w - 1, h - 1, w / 2, h / 2, 0.02)
    s.rod(56, 51, 0, 16, 0, 0.9, "steel2", "z", 24)
    s.m = old
    s.quad([(x + 0.95, y + w, z), (x + 0.95, y, z), (x + 0.95, y, z + h), (x + 0.95, y + w, z + h)], "diskback")
    for v, u, a, b in ((34, 34, 26, 26), (70, 34, 18, 18), (62, 74, 28, 20), (28, 76, 16, 10), (72, 108, 14, 14)):
        s.block(x - 0.8, x + 0.9, y + w - u - a / 2, y + w - u + a / 2, z + v - b / 2, z + v + b / 2, "chip")
    s.block(x + 4, x + 14, y + w, y + w + 3, z + 8, z + 68, "dark")
    s.block(x + 4, x + 14, y + w, y + w + 3, z + 74, z + 96, "white")
    for q in (22, 125):
        s.rod(x + 12, y + q, 0, 3, z + h, z + h + 1.4, "bright", "z", 8)


def scsi(s):
    """Flat cable from J24 to both disks, with the four-wire power lead beside it."""
    s.node()
    x, y = 215.5, 423.0
    s.block(x - 4, x + 4, y - 34, y + 34, 25.4, 37, "dark")
    s.ribbon([(x, y - 32, 36), (x - 1, y - 32, 80), (x + 2, y - 32, 126), (x + 12, y - 32, 139), (x + 26, y - 32, 137)], (0, 64, 0))  # fmt: skip
    for d in DISKS:
        e = d + 147
        s.block(231, 240, e + 3.2, e + 13, 31, 91, "dark")
        s.ribbon([(235, e + 13, 29), (235, e + 24, 29), (236, e + 27, 29)], (0, 0, 62))
        s.ribbon([(236, e + 27, 29), (242, e + 30, 40), (243, e + 24, 60)], (0, 0, 56))
        s.block(231, 240, e + 3.2, e + 14, 98, 118, "white")
        s.loom([(236, e + 13, 108), (237, e + 28, 112), (246, e + 26, 132), (248, e - 20, 136), (249, 420, 137)], LEADS, 1.4, 2.8, (0.3, 0, 1), 4)  # fmt: skip
    s.ribbon([(243, 393 + 24, 60), (243, 430, 120), (244, 440, 137), (243, 480, 138), (243, 560, 138), (243, 610, 120), (243, 620, 62)], (-14, 0, 0))  # fmt: skip


def supervisor(s):
    """Node supervisor card on the floor of the front bay."""
    s.node()
    x, y, w, d = plan.SUPER
    old = s.inset(x, y, FLOOR)
    s.populated("supervisor")
    s.screws(*((u, v, 0) for u in (5, w - 5) for v in (5, d - 5)))
    s.m = old
    x, y, w, d = plan.DAUGHTER
    for u, v in ((6, 6), (w - 6, 6), (6, d - 6), (w - 6, d - 22)):
        s.rod(x + u, y + v, 0, 2.8, FLOOR, FLOOR + plan.LIFT - 1.7, "steel2", "z", 6)


def daughter(s):
    """Its power card on posts, one corner cut: makes the voltages of the node from 48 volts."""
    s.node()
    x, y, w, d = plan.DAUGHTER
    s.inset(x, y, FLOOR + plan.LIFT)
    s.populated("daughter", outline=[(0, 0), (w, 0), (w, d - 18), (w - 18, d), (0, d)])
    s.screws((6, 6, 0), (w - 6, 6, 0), (6, d - 6, 0), (w - 6, d - 22, 0), (76, 6, 0), (76, d - 6, 0), (6, 60, 0))
    s.box(11, 26, plan.LIFT - 16, "white", 63 - 24, 88, 3 - plan.LIFT + 12)


def harness(s):
    """48 volts from the rear along the right wall to the breaker, which comes with it, and on to the power card; the lead of the lamps; the flat supervisory cable."""
    s.node()
    z = FLOOR + plan.LIFT
    s.loom([(272, 668, 40), (271, 640, 62), (270.6, 560, 128), (270.6, 430, 142), (270.6, 300, 142), (270.6, 225, 145), (262, 196, 146), (240, 120, 142), (222, 62, 132), (204, 58, 128)], ("cord", "red"), 2.6, 5, (0, 0, 1), 4, (4, 5, 7))  # fmt: skip
    s.block(192, 200, 52, 64, 106, 150, "dark")
    s.loom([(196, 60, 112), (190, 72, 118), (184, 84, 108), (182, 96, z + 13)], ("red", "cord", "cord"), 1.8, 3.4)
    s.block(177, 187.6, 82.4, 109.6, z + 11.4, z + 21, "white")
    # supervisory flat cable along the left wall to J7A at the rear
    s.block(15.4, 29, 14, 77, 25.4, 34, "dark")
    s.ribbon([(18, 45, 34), (14, 60, 60), (11, 110, 110), (11, 168, 143), (11, 300, 146), (11, 520, 146), (11, 600, 142)], (22, 0, 0))  # fmt: skip
    # breaker and the little card with the lamps, behind the face
    s.block(184, 206, 4, 44, 108, 146, "black")
    s.block(181, 209, 3.5, 5, 104, 150, "zinc")
    for z in (114, 140):
        s.rod(195, 0, z, 3.4, 44, 50, "copper", "y", 8)
    s.block(146, 176, 6, 7.4, 122, 152, "board")
    s.block(154, 168, 7.4, 13, 124, 132, "white")
    for z in (131 + 6, 143 + 6):
        s.block(153, 158, 3.6, 6, z - 2.5, z + 2.5, "chip")

    # lamp lead
    s.loom([(161, 12, 128), (161, 24, 124), (140, 40, 104), (112, 66, 98), (86, 78, 74), (79, 82, 36)], ("white", "yellow", "blue"), 1.0, 2.1, per=3)  # fmt: skip
    s.block(74.6, 83.4, 61, 97, 23.4, 33, "white")


def power_lead(s):
    """Supply of the planar, from the wide connector of the supervisor card to J3P, under fan 4."""
    s.node()
    s.loom([(103, 54, 40), (103, 58, 58), (101, 90, 68), (101, 138, 60), (105, 164, 42), (107, 184, 31), (132, 189, 30), (150, 193, 30)], ("yellow", "red", "red", "cord", "cord", "cord", "green"), 1.7, 3.3, (1, 0, 0), 4, (3,))  # fmt: skip
    s.block(92, 115, 31, 76, 27.4, 38, "white")
    x, y, a, b = plan.gif(4, 179, 20, 267)
    x, y = x + plan.PLANAR[0], y + plan.PLANAR[1]
    s.block(x - a / 2, x + a / 2, y - b / 2, y + b / 2, FLOOR + 11.4, FLOOR + 21, "white")


def lid(s):
    """Top cover with six captive screws; under it two channel bars with eight sprung holders for the cards, and strips of foam."""
    s.node()
    s.block(-0.8, W + 0.8, 3, L - 3, H + 0.2, H + 1.6, "zinc")
    for x in (-0.8, W - 0.4):
        s.block(x, x + 1.2, 3, L - 3, H - 12, H + 0.2, "zinc")
    for x in (12, W - 12):
        for y in (20, L / 2, L - 20):
            s.rod(x, y, 0, 5.4, H + 1.6, H + 3, "steel2", "z", 14)
            s.rod(x, y, 0, 4.2, H + 3, H + 6.4, "bright", "z", 12)
            s.block(x - 3.6, x + 3.6, y - 0.4, y + 0.4, H + 6.4, H + 6.5, "dark")
    for x0, x1, y in ((12, 108, 380), (12, 108, 540), (118, 208, 400), (118, 208, 600)):
        s.block(x0, x1, y - 9, y + 9, H - 1.2, H + 0.2, "zinc2")
        for q in (-9, 7.8):
            s.block(x0, x1, y + q, y + q + 1.2, H - 7, H - 1.2, "zinc2")
        for x in MEMORY if x0 < 100 else SLOTS:
            s.block(x - 5, x + 6, y - 6, y + 6, H - 10, H - 1.2, "black2")
    s.block(10, W - 10, 206, 216, H - 6, H + 0.2, "foam")
