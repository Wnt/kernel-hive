"""Circuit boards of the IBM PS/2 Model 80: system board, disk adapter, memory cards. Places from ps2m80_inlay.py,
pictures from ps2m80_inart.py, in the machine frame of ps2m80_layout.py. Sources: ps2m80.sources.md, "Inside"."""

from machines import ibm5160_boards as xt
from machines import ps2m80_inlay as lay
from machines.ps2m77_boards import chip, header, sheet, small
from machines.ps2m80_layout import AT

WORLD = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
UPRIGHT = ((0, 0, -1), (-1, 0, 0), (0, 1, 0))  # system board: a to the front, h up, parts to the left
CARD = ((0, -1, 0), (1, 0, 0), (0, 0, 1))  # card in a slot: a to the rear, h to the left, parts up
HUNG = ((0, -1, 0), (-1, 0, 0), (0, 0, -1))  # memory card: a to the front, h to the left, parts down

FACE_X = 151.6  # component side of the system board
CARD_X = 146.0  # contacts of a card in its slot
CARD_Y = 178.0  # front end of a card's board


class Kit(xt.Kit):
    """The 5160's kit on this machine's atlas; places are millimetres of the machine frame."""

    def __init__(self, arts, origin=(0, 0, 0), axes=WORLD):
        super().__init__({"xt": arts["m8in"]}, tuple(p + q for p, q in zip(origin, AT, strict=True)), axes)


def slot(k, n):
    a0, a1 = lay.SLOTS[n]
    k.at((a0 + a1) / 2, lay.slot_h(n), 0).box(a1 - a0, 8.6, 14.4, "mca")
    k.label(f"mca{a1 - a0}", a1 - a0, 8.6, z=14.43)


def system_board(arts):
    b = lay.main()
    k = Kit(arts, (FACE_X, lay.REAR_Y, lay.LOW_Z), UPRIGHT)
    sheet(k, b)
    for c in b.chips:
        chip(k, c)
    small(k, b)
    for n in lay.SLOTS:
        slot(k, n)
    # red block for the supply's plug, three rows of five
    k.at(*lay.POWER, 0).box(35, 19, 9.0, "redplug")
    for i in range(5):
        for j in range(3):
            k.box(4.2, 4.2, 0.05, "hole", x=(i - 2) * 6.4, y=(j - 1) * 5.6, z=9.0)
    a, rows = lay.MEMORY
    for h in rows:
        k.at(a, h, 0).box(98, 7.6, 11.0, "socket")
        k.box(90, 1.8, 0.05, "hole", z=11.0)
    header(k, *lay.FLOPPY, 40, 56, 9.0, 9.0, 90, 1)
    # processor with its pins in the board, empty socket for the 387
    k.at(*lay.CPU, 0).box(38, 38, 2.6, "socket", z=0.2)
    k.box(36.8, 36.8, 3.0, "ceramic", z=3.0, top="cpu")
    k.at(*lay.FPU, 0).box(32, 32, 3.8, "socket", z=0.2)
    k.label("pga", 31.6, 31.6, z=4.03)
    k.at(*lay.BATTERY, 0).box(6, 14, 7.0, "wblack")
    for a, h, _ in b.holes:
        k.at(a, h, 0).screw(3.2, 0, 2.0)
    # bodies of the connectors behind the rear plate
    for z, long, high in ((413.4, 14, 13), (393.6, 14, 13), (350.2, 53, 12.4), (290.2, 53, 12.4), (241.8, 31, 12.4)):
        k.at(7.0, z - lay.LOW_Z, 0).box(13.4, long, high, "socket", z=0.2)
    return k


def outline(b, bottom, tops=()):
    """Card with contact tongues: the lower one split by its key, the upper ones between notches."""
    e0, k0, k1, e1 = bottom
    low, top, dip = lay.FOOT, b.h - 1.6, b.h - 9.5
    p = [
        (0, low),
        (e0, low),
        (e0, 0),
        (k0, 0),
        (k0, low),
        (k1, low),
        (k1, 0),
        (e1, 0),
        (e1, low),
        (b.w, low),
        (b.w, top),
    ]
    for a0, a1 in reversed(tops):
        p += [(a1 + 8.0, top), (a1 + 8.0, dip), (a1, dip), (a1, b.h)]
        p += [(a0, b.h), (a0, dip), (a0 - 6.0, dip), (a0 - 6.0, top)]
    return [*p, (0, top)]


def adapter(arts, n=8):
    """The disk adapter in slot n with its blue handles; its bracket is steel and stands apart."""
    b = lay.esdi()
    k = Kit(arts, (CARD_X, CARD_Y, lay.slot_h(n) + lay.LOW_Z), CARD)
    sheet(k, b, outline(b, lay.EDGE, lay.TOPS), "pcbesdi")
    k.at()
    e0, k0, k1, e1 = lay.EDGE
    for a0, a1, y in ((e0, k0, 4.0), (k1, e1, 4.0), *((p, q, b.h - 4.4) for p, q in lay.TOPS)):
        count = int((a1 - a0 - 0.8) / (1.27 if y < 9 else 2.54))
        w = 0.85 if y < 9 else 1.9
        for i in range(count):
            for z in (0.02, -1.66):
                k.box(w, 7.0, 0.04, "goldfin", x=a0 + (i + 0.5) * (a1 - a0) / count, y=y, z=z, floor=True)
    for c in b.chips:
        chip(k, c)
    small(k, b)
    # front handle: plate beside the board with its grip bent over, and the small one at the bracket
    k.at(-8.6, 46, -4.0).box(17.2, 84, 7.4, "blueknob", taper=0.6, floor=True)
    k.at(8, 90.0, -6.6).box(50, 3.0, 17.0, "blueknob", taper=0.4, floor=True)
    k.at(281, 91.0, -5.0).box(18, 3.0, 12.0, "blueknob", taper=0.4, floor=True)
    k.at(288, 81, -2.4).box(5, 16, 5.0, "blueknob", floor=True)
    return k


def memory(arts, i):
    """Memory card i (0 upper, 1 lower) with its black connector."""
    b = lay.mem()
    a, rows = lay.MEMORY
    k = Kit(arts, (FACE_X - 11.3, lay.REAR_Y - a + b.w / 2, lay.LOW_Z + rows[i] + 1.0), HUNG)
    sheet(k, b, None, "pcbmem")
    for c in b.chips:
        chip(k, c)
    small(k, b)
    k.at(b.w / 2, 5.0, 0).box(96, 10, 5.4, "socket", floor=True)
    return k
