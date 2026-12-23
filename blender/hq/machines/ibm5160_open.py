"""IBM 5160 taken apart: what is under the cover. The closed model gives the case, the drive fronts and all
that shows at the rear; this file adds the rest, set up as in the machine the closed model follows:
Tandon TM100-2 diskette drive, Seagate ST-412 fixed disk, 130 W supply, 64-256KB system board, and
Color/Graphics, fixed disk, diskette and asynchronous communications adapters in slots 2, 5, 6 and 8.
Sources, sizes and estimates: ibm5160.sources.md, "Inside".
"""

import math

import commodore as cbm
import geo
import openable as op
import pipeline as pl

from machines import ibm5160_layout as lay
from machines import ibm5160_rear as rear
from machines import ibm5160_unit as unit
from machines.ibm5160_boards import BX, BY, BZ, FINGER, SLOTS, TIP, Kit, adapter, blank_top, system_board
from machines.ibm5160_drives import (
    STX,
    STY,
    diskette_drive,
    fixed_disk,
    fixed_disk_cover,
    power_leads,
    power_supply,
)

try:
    from mathutils import Matrix
except ImportError:
    Matrix = None

# --- chassis --------------------------------------------------------------------------------


def chassis(m, arts):
    blk = m["black"]
    out = unit.base(m) + rear.sheet(m, arts) + rear.recess(m)
    for i in range(8):
        if i not in SLOTS.values():
            out += [rear.bracket(m, i), *blank_top(m, i)]
    y0 = 40.4
    front = geo.box("frontsheet", (478, 1.2, 126), (0, y0, 8), blk, 0)
    geo.cut(
        front,
        [geo.box("s", (w, 9, 91), (x, y0, 33.6), None, 0) for x, w in ((unit.U0 + 235, 152), (unit.U0 + 391, 152))],
        blk,
    )
    out.append(front)
    out += [
        geo.box("lip", (478, 9, 1.2), (0, y0 + 4, 133), blk, 0),
        geo.box("sill", (432, 4, 6), (0, y0 + 2, 3.2), blk, 0),
    ]
    for s in (-1, 1):  # bare ears that the cover's front slides over
        out.append(geo.box("ear", (12, 1.0, 70), (s * 240, y0, 30), m["bracket"], 0))
    # floor of the drive bay on two side plates, with the partition between the drives
    xs = (unit.U0 + 159, unit.U0 + 313.2, unit.U0 + 467.2)
    shelf = geo.box("shelf", (xs[2] - xs[0], 172, 1.2), ((xs[0] + xs[2]) / 2, y0 + 88, 34.0), blk, 0)
    windows = [
        geo.prism("s", geo.rrect(34, 24, 3, 3, x, y), "z", 30, 40, None)
        for x, y in ((-40, 100), (118, 100), (118, 170))
    ]
    geo.cut(shelf, [*windows, geo.cylinder("s", 14, 30, 40, "z", None, (-12, 172), 24)], blk)
    out.append(shelf)
    for n, x in enumerate(xs):
        top = 122.0 if n == 1 else 60.0
        pts = [
            (y0 + 2, 6),
            (y0 + 174, 6),
            (y0 + 174, 58),
            (y0 + 150, top),
            (y0 + 60, top),
            (y0 + 2, 128 if n != 2 else top),
        ]
        if n == 0:  # the plate beside the cards is low, so that the board can pass under it
            pts = [(y0 + 2, 30), (y0 + 174, 30), (y0 + 174, 46), (y0 + 96, 46), (y0 + 40, 112), (y0 + 2, 128)]
        p = geo.prism("bayside", pts, "x", x - 0.6, x + 0.6, blk)
        if n == 0:
            geo.cut(p, [geo.cylinder("s", 14, x - 9, x + 9, "x", None, (y0 + 30, 84), 20)], blk)
        out.append(p)
    k = Kit(arts)
    # perforated field in front of the loudspeaker, seen from both sides
    for y, s in ((y0 - 0.65, 1), (y0 + 0.65, -1)):
        k.at()
        x0, x1 = (-226, -97) if s > 0 else (-97, -226)
        k.quad([(x0, y, 20), (x1, y, 20), (x1, y, 76), (x0, y, 76)], "holes")
    for x, y in ((70, 262), (180, 262)):  # tabs that hold the power supply
        k.at(x, y, 4.4).box(26, 10, 1.0, "sheetblack", z=6)
        k.box(26, 1.2, 6, "sheetblack", y=-4.6)
    k.at().quad(
        [(8, 262, 4.5), (214, 262, 4.5), (214, 402, 4.5), (8, 402, 4.5)], (*k.uv["zinc"], *k.uv["zinc"])
    )  # bare metal under the supply
    for i in range(5):  # card guides
        x = rear.slot_x(i + 3) - 7
        for s in (-1, 1):  # above the loudspeaker; a real groove, so that the long cards can come forward in it
            k.at(x + s * 2.0, y0 + 7, 82).box(1.0, 13, 34, "wblack")
        k.at(x, y0 + 3.4, 82).box(3.0, 5.8, 34, "wblack")
        k.at(x, y0 + 6.4, 84).box(2.8, 0.4, 30, "chip")
    out.append(k.make("bits_chassis", m["inside"]))
    return out


# --- loose parts ----------------------------------------------------------------------------


def loudspeaker(arts):
    k = Kit(arts)
    x, z = -202.0, 46.0  # its magnet stands clear of the long card in slot 2
    k.at(x, 47, z, rx=90)  # its axis runs front to back, the magnet to the rear
    k.m = k.m @ Matrix.Rotation(math.pi, 4, "X")
    k.tube(
        [(28.5, 0), (28.5, 1.2), (25, 2.0), (17, 12), (12.5, 12.2, "crystal"), (12.5, 22), (11.5, 23)], "rim", "z", 28
    )
    k.at(x, 46.9, z, rx=90).tube([(26, 0), (26, 0.05), (9, 0.1, "chip"), (8, 1.5)], "cone", "z", 28)
    k.at(x, 46, 17).box(30, 9, 4, "wblack")
    a, h = lay.system_board().bits[-1][1:3]
    tip = (BX + h, BY - a, BZ + 8)
    for s, c in ((-1, "wyellow"), (1, "wblack")):
        k.at().lead(
            [
                (x + 10 * s, 56, z - 14),
                (x + 6 * s, 64, 30),
                (x + 14, 76, 22),
                (tip[0] + s, tip[1] - 6, tip[2] + 9),
                (tip[0] + s, tip[1], tip[2] + 1),
            ],
            0.6,
            c,
            5,
        )
    k.at(tip[0], tip[1], BZ + 2.6).box(5, 11, 8, "wblack")
    return k


def ribbons(arts):
    """Flat cables: diskette drive to its adapter, fixed disk to the two headers of its own."""
    fd, hd = Kit(arts), Kit(arts)
    # diskette: blue edge connector on the drive's board, folded over to the adapter's front end
    x1 = unit.U0 + 161.5 + 146
    cx, y = x1 - 7.5 - 27, 244.0
    fx = rear.slot_x(SLOTS["fdc"]) - 7.0
    fy = FINGER + 1.27 - 230.5
    fz = TIP + 62
    fd.at(cx, y, 104).box(53, 14, 13, "connblue")
    fd.at(fx, fy - 9, fz - 26).box(9, 11, 52, "wblack")
    fd.at().ribbon([(cx, y + 7, 110), (cx, y + 10, 113), (cx, y + 12, 121.6)], 44, (1, 0, 0), 3)
    fd.at().ribbon(
        [(cx + 22, y - 9, 122.2), (cx - 30, y - 9, 123.0), (cx - 84, y - 11, 123.4), (fx + 15, y - 18, 121)],
        40,
        (0.1, 1, 0.0),
        4,
    )
    fd.at().ribbon(
        [
            (fx + 13, y - 30, 104),
            (fx + 12, y - 60, 98),
            (fx + 10, fy + 20, fz + 6),
            (fx + 9, fy - 6, fz + 2),
            (fx + 6, fy - 17, fz),
            (fx, fy - 15, fz),
        ],
        44,
        (0, 0.12, 1),
        4,
    )
    # fixed disk: from the rear of the drive under the supply's front edge to the far ends of the card
    hx = rear.slot_x(SLOTS["xebec"]) - 6.2
    for w, x, a, hh, up in ((44, STX - 98, 15.5, 74, 4.0), (26, STX - 47, 16, 25, 0.0)):
        hy = FINGER + 1.27 - 318.5 + a
        hd.at(x, STY + 190, 38).box(w + 9, 13, 9, "connblue" if w > 30 else "conngrey")
        hd.at(hx + 9, hy - 7, TIP + hh - w / 2 - 3).box(7, 7, w + 6, "conngrey")
        hd.at().ribbon([(x, STY + 196, 42), (x, STY + 203, 44 + up), (x - 8, STY + 206, 52 + up)], w, (1, 0, 0), 3)
        mid = 48 + up
        hd.at().ribbon(
            [(x - 14, STY + 207, mid), (0, STY + 209, mid + 4), (-70, STY + 207, mid + 8), (-104, STY + 196, mid + 14)],
            10,
            (0, 0, 1),
            4,
        )
        z = TIP + hh
        hd.at().ribbon(
            [
                (-106, STY + 194, mid + 14),
                (hx + 17, STY + 150, (mid + z) / 2 + 8),
                (hx + 16, STY + 90, z),
                (hx + 15, hy + 14, z),
                (hx + 13, hy - 6, z),
            ],
            w,
            (0, 0, 1),
            4,
        )
    return fd, hd


# --- the whole ------------------------------------------------------------------------------

STEPS = ["Undo the cover screws", "Slide the cover off to the front", "Unplug the cables", "Pull the adapter cards", "Slide the drives out",
         "Lift out the power supply", "Take out the system board", "Unplug the chips and open the fixed disk"]  # fmt: skip


def during(a, b, fn, *args):
    return fn(*args, span=(a, b))


def materials(m, a):
    m["inside"] = pl.material("inside", "#ffffff", 0.55, tex=f"{a}/xt_inside.png")
    return m


def card_motion(x, dx, dy, dz, pivot, back, turn=0.4):
    """Up out of the slot and `back` mm towards the front, clear of the lip over the rear panel, then round so that the parts face
    the visitor, from `turn` of the step on."""
    return [
        during(0, 0.05, op.move, 4, (0, 0, 10)),
        during(0.05, 0.1, op.move, 4, (0, -back, 0)),
        during(0.1, 0.4, op.move, 4, (0, 0, 165)),
        during(turn, 1, op.hinge, 4, (x, pivot, 80), (0, 0, 1), -90),
        during(turn, 1, op.move, 4, (dx, dy + back, dz)),
    ]


def open_kit(m, arts, at):
    rows = lambda d: d[2] == 16 and d[5].startswith("IMS")  # noqa: E731
    cpu = lambda d: d[5] == "P8088-2"  # noqa: E731
    rom = lambda d: d[5] in ("5000027", "1501512")  # noqa: E731
    parts = []

    def add(pid, name, objs, motions, note="", **kw):
        cbm.swatch(objs, arts["swatch"], m["plate"])
        parts.append(op.Part(pid, name, objs, motions, note=note, **kw))

    mv = op.move
    add("chassis", "Chassis", chassis(m, arts), [], "Steel pan with the drive bay and the rear panel.", ao=(1024, 1024))
    add("panel_cover", "Cover", unit.bezel(m, arts) + unit.cover(m, arts),
        [during(0, 0.6, mv, 2, (0, -420, 0)), during(0.6, 1, mv, 2, (-470, 0, 0)), during(0.85, 1, mv, 2, (0, 45, 0))], "Front moulding and sheet steel in one piece.", ao=(1024, 1024))  # fmt: skip
    add("screws_cover", "Cover screws", rear.cover_screws(m), [mv(1, (0, 45, 0))], "Five hexagon screws at the rear.")
    fd, hd = ribbons(arts)
    add(
        "cable_diskette",
        "Diskette drive cable",
        [fd.make("bits_fdcable", m["inside"])],
        [during(0.18, 0.45, mv, 3, (0, 0, 190)), during(0.45, 0.68, mv, 3, (-330, 240, 0))],
        "34 wires from the adapter to the drive.",
    )
    add(
        "cable_disk",
        "Fixed disk cables",
        [hd.make("bits_hdcable", m["inside"])],
        # after its drive and the leads
        [
            during(0.45, 0.52, mv, 3, (0, 0, 3)),
            during(0.52, 0.75, mv, 3, (0, 0, 187)),
            during(0.75, 1, mv, 3, (-150, 330, 130)),
        ],
        "34 wires for control, 20 for data.",
    )
    cards = (
        (
            "card_async",
            "async",
            "Asynchronous communications adapter",
            "Serial port with an INS8250 chip.",
            (330, -330, 60),
        ),
        (
            "card_diskette",
            "fdc",
            "Diskette adapter",
            "NEC D765 controller, room for two more drives outside the case.",
            (150, -330, 60),
        ),
        (
            "card_disk",
            "xebec",
            "Fixed disk adapter",
            "Made by Xebec around a Z80 processor. Its own ROM starts the machine from the disk.",
            (215, -250, 190),
        ),
        (
            "card_video",
            "cga",
            "Color/Graphics Monitor Adapter",
            "Motorola 6845 and 16 KB of memory: 320 x 200 dots in four colours.",
            (-200, -250, 190),
        ),
    )
    for pid, key, name, note, by in cards:
        x = rear.slot_x(SLOTS[key]) - 6.2
        # the fixed disk's stays between the card guides and turns last, clear of its neighbour
        back, turn = {"xebec": (3, 0.5)}.get(key, (7, 0.4))
        add(pid, name, adapter(m, arts, key), card_motion(x, *by, 230, back, turn), note)
    add(
        "drive_diskette",
        "Diskette drive",
        diskette_drive(m, arts),
        [during(0, 0.18, mv, 3, (0, -60, 0)), mv(5, (0, -270, 0))],  # forward a little, off its plugs
        "Tandon TM100-2, 360 KB on a 5.25-inch diskette.",
        ao=(512, 512),
    )
    add(
        "drive_disk",
        "Fixed disk",
        fixed_disk(m, arts),
        [during(0, 0.18, mv, 3, (0, -60, 0)), during(0, 0.75, mv, 5, (0, -270, 0)), during(0.75, 1, mv, 5, (45, 0, 0))],
        "Seagate ST-412, 10 MB on two discs.",
        ao=(512, 512),
    )
    add(
        "panel_disk",
        "Fixed disk lid",
        fixed_disk_cover(m, arts),
        # over the lip of the drive's front
        [
            during(0, 0.08, mv, 8, (0, 0, 1.5)),
            during(0.08, 0.2, mv, 8, (0, 4, 0)),
            during(0.2, 1, mv, 8, (0, -4, 68.5)),
        ],
        "Keeps dust off the discs. It is never opened in use.",
        parent="drive_disk",
    )
    add(
        "psu",
        "Power supply",
        power_supply(m, arts),
        [
            during(0, 0.25, mv, 6, (0, -14, 0)),
            during(0.25, 0.45, mv, 6, (0, 0, 30)),
            during(0.45, 1, mv, 6, (130, 0, 160)),
        ],
        "130 watts, with the only fan in the machine.",
        ao=(512, 512),
    )
    add(
        "cable_power",
        "Power leads",
        power_leads(m, arts),
        # the plugs come forward: the fixed disk cables then rise behind the drives' leads and in front of the board's
        [
            during(0.18, 0.3, mv, 3, (0, 0, 26)),
            during(0.3, 0.45, mv, 3, (0, -35.5, 0)),
            during(0.8, 1, mv, 3, (0, 35.5, 0)),
        ],
        "Two plugs for the system board, one for each drive.",
        parent="psu",
    )
    k = loudspeaker(arts)
    add(
        "speaker",
        "Loudspeaker",
        [k.make("bits_speaker", m["inside"])],
        # back past the lip of the front and the card guides, up, then out
        [
            during(0, 0.08, mv, 7, (0, 0, 5)),
            during(0.08, 0.25, mv, 7, (0, 14, 0)),
            during(0.25, 0.6, mv, 7, (0, 0, 105)),
            during(0.6, 1, mv, 7, (-110, -14, 0)),
        ],
        "Beeps, driven straight from the timer chip.",
    )
    dx, dz = rear.X(274), rear.Z(21)
    board = [
        system_board(m, arts, "bits_board", lambda d: not (rows(d) or cpu(d) or rom(d)), True),
        *rear.din_socket(m, dx, dz),
    ]
    add("mainboard", "System board", board, [during(0, 0.12, mv, 7, (0, -12, 4)), during(0.12, 0.7, mv, 7, (-330, 0, 0)), during(0.7, 1, mv, 7, (0, 0, 60))],
        "Eight expansion slots, three more than in the first IBM PC.", ao=(1024, 1024))  # fmt: skip
    add(
        "ic_cpu",
        "Intel 8088 processor",
        [system_board(m, arts, "bits_cpu", cpu)],
        [mv(8, (0, 0, 45))],
        "4.77 MHz. The empty socket beside it takes an 8087.",
        parent="mainboard",
    )
    add(
        "ic_rom",
        "ROM chips",
        [system_board(m, arts, "bits_rom", rom)],
        [mv(8, (0, 0, 60))],
        "BIOS and Cassette BASIC.",
        parent="mainboard",
    )
    add(
        "ram",
        "Memory",
        [system_board(m, arts, "bits_ram", rows)],
        [mv(8, (0, 0, 30))],
        "Four banks of nine 64-kilobit chips: 256 KB with parity.",
        parent="mainboard",
    )
    # the whole machine makes room at the left: its cover has to lie on the same table
    aside = [during(0.6, 1, mv, 2, (160, 0, 0))]
    return {"parts": parts, "steps": STEPS, "replaces": ["system"], "at": at, "motions": aside}
