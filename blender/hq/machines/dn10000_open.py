"""The DN10000 taken apart. No service manual was found: the order is an ESTIMATE from how the parts lie over one another in the photos,
and from the maker's own picture, in which a lid stands up and a side is off. Sources: dn10000.sources.md."""

import commodore as cbm
import openable as op
import pipeline as pl

STEPS = [
    "Lift the two lids; they hang on one long hinge",
    "Unhook the side panels and draw off the plastic front",
    "Take off the hood of the two fans at the rear",
    "Lift out the flat cable, the floppy drive, the AT card and the VME cage",
    "Draw out the processor I/O board and the four processors",
    "Draw out the two graphics boards and the memory",
    "Pull the cables off the disks and take the four disks out",
    "Draw out the power supply",
]
L, B, S = (2048, 2048), (1024, 1024), (512, 512)
ONE = "One of four alike, with Apollo's own PRISM processor spread over several chips. The two square chips in the front corner do floating-point arithmetic."
NAMES = {
    "frame": ("Chassis", "Plated steel on four casters. Three fans in the rear sheet draw the air in through the louvres of the front.", L),
    "lid_right": ("Right lid", "Half of the top and a strip of the side in one piece.", B),
    "lid_left": ("Left lid", "Alike.", B),
    "side_right": ("Right side", "Hangs on four pressed hooks.", B),
    "side_left": ("Left side", "Alike.", B),
    "front": ("Front", "Plastic, with 32 louvres, the floppy flap and the control panel.", L),
    "hood": ("Fan hood", "Turns the air of the two lower fans down and out through its louvres.", B),
    "ribbon": ("Flat cable", "Folded over the card cage; three wide plugs join it to the board below.", S),
    "floppy": ("Floppy drive", "5.25-inch. It stands behind the flap of the front.", S),
    "at_card": ("AT card", "The machine takes four cards made for the IBM PC AT.", S),
    "vme": ("VME cage", "Room for six cards. Here it holds a network card and two disk controllers; the faces of the cards are our estimate.", B),
    "io": ("Processor I/O board", "The top board of the cage in Apollo's own plan. Its face is our estimate.", S),
    "cpu3": ("Processor 3", ONE, S), "cpu2": ("Processor 2", ONE, S), "cpu1": ("Processor 1", ONE, S), "cpu4": ("Processor 4", ONE, S),
    "gfx1": ("Graphics board 1", "With its twin it holds the 80 planes of the graphics.", S),
    "gfx2": ("Graphics board 2", "Alike; whether the two really looked the same we do not know.", S),
    "mem": ("Memory", "A carrier with four boards of memory chips, 128 MB in all. It takes up two slots.", S),
    "cables_right": ("Right disk cables", "Flat cables for control and data, and the power leads.", None),
    "cables_left": ("Left disk cables", "Alike, on the left.", None),
    "disk1": ("Disk 1", "Full-height 5.25-inch hard disk by Maxtor.", S), "disk2": ("Disk 2", "Alike.", S),
    "disk3": ("Disk 3", "Alike. That the third and fourth stood here is our estimate.", S), "disk4": ("Disk 4", "Alike.", S),
    "supply": ("Power supply", "Made by Power Components. A flat box under the processors.", S),
}  # fmt: skip
FLAT = ("io", "cpu3", "cpu2", "cpu1", "cpu4", "gfx1", "gfx2", "mem")


def ways(box):
    from machines.h500_open import way

    def w(n, step, a, b, first, to, turns=(), **k):
        return way(n, step, a, b, box[n], first, to, turns, **{"high": 0.0, **k})

    axis = (0, 1, 0)
    out = {
        "frame": [],
        "lid_right": [op.hinge(1, (1.0, 0, 622), axis, -89, (0, 0.6))],
        "lid_left": [op.hinge(1, (-1.0, 0, 622), axis, 89, (0.35, 1))],
        "side_right": w("side_right", 2, 0, 0.5, [(0, 0, 9), (90, 0, 0)], (760, 800), [((0, 0, 1), 90)]),
        "side_left": [
            op.move(2, (0, 0, 9), (0.1, 0.18)),
            op.move(2, (-24, 0, 0), (0.18, 0.26)),
            op.move(2, (0, -800, 0), (0.26, 0.5)),
            op.move(2, (-300, 0, 0), (0.48, 0.6)),
            op.move(2, (0, 0, 0 - box["side_left"][2][0] - 9), (0.58, 0.64)),
        ],
        "front": w("front", 2, 0.45, 1, [(0, -80, 0)], (0, -1130)),
        "hood": w("hood", 3, 0, 1, [(0, 60, 0)], (0, 640)),
        "ribbon": w("ribbon", 4, 0.28, 0.55, [(0, 0, 180)], (140, -470)),
        "floppy": w("floppy", 4, 0, 0.26, [(0, -240, 0)], (-130, -485)),
        "at_card": w("at_card", 4, 0.5, 0.75, [(0, 0, 180)], (205, -790), [((0, 1, 0), 90)]),
        "vme": w("vme", 4, 0.72, 1, [(0, 0, 175)], (-129, -830)),
        "cables_right": w("cables_right", 7, 0, 0.3, [(90, 0, 0)], (1200, -790)),
        "cables_left": [
            op.move(7, (-90, 0, 0), (0, 0.2)),
            op.move(7, (0, -560, 0), (0.18, 0.45)),
            op.move(7, (-20, 0, -20), (0.43, 0.5)),
        ],
        "disk1": w("disk1", 7, 0.25, 0.65, [(225, 0, 0)], (1200, -560)),
        "disk2": w("disk2", 7, 0.4, 0.8, [(225, 0, 0)], (1200, -380)),
        "supply": w("supply", 8, 0, 1, [(360, 0, 0)], (1180, 0)),
    }
    for i, n in enumerate(("disk3", "disk4")):
        low = box[n][2][0]
        out[n] = [
            op.move(7, (-250, 0, 0), (0.5 + 0.15 * i, 0.8 + 0.15 * i)),
            op.move(7, (0, 0, -low), (0.8 + 0.12 * i, 0.86 + 0.14 * i)),
        ]
    spots = [(x, y) for x in (820, 450) for y in (-560, -200, 160, 520)]
    for i, n in enumerate(FLAT):
        step, k, many = (5, i, 5) if i < 5 else (6, i - 5, 3)
        a, span = (0.165 * k, 0.33) if many == 5 else (0.31 * k, 0.36)
        out[n] = w(n, step, a, a + span, [(365, 0, 0)], spots[i])
    return out


def open_art(a):
    from machines import dn10000_inart as inart

    return inart.artwork(a)


def open_kit(a, arts):
    from machines import dn10000 as mac
    from machines import dn10000_boards as boards
    from machines import dn10000_inside as inside
    from machines.h500_open import limits

    m = mac.materials(a)
    m["inside"] = pl.material(
        "dnx_inside", "#ffffff", 0.5, tex=f"{a}/dnx_inside.png", shine=f"{a}/dnx_inside_shine.png"
    )
    m["open"] = True
    p = mac.parts(m, arts)
    for ob in p.pop("fill"):
        ob.name = "fill_gone"
    objs = {
        "frame": p["base"] + p["casters"] + p["rear"] + p["fan"] + p["fans"] + p["cards"] + inside.frame(m, arts) + inside.at_bus(m, arts),
        "front": p["front"] + p["flap"], "hood": p["hood"], "side_right": p["side_right"], "side_left": p["side_left"],
        "lid_right": p["lid_right"] + inside.lid_label(m, arts, 1), "lid_left": p["lid_left"] + inside.lid_label(m, arts, -1),
        "ribbon": inside.ribbon(m, arts), "floppy": p["drive"] + p["bay"] + inside.floppy_body(m, arts), "at_card": inside.at_card(m, arts), "vme": inside.vme(m, arts), "supply": inside.supply(m, arts),
        "cables_right": inside.disk_cables(m, arts, True), "cables_left": inside.disk_cables(m, arts, False), **{n: inside.disk(m, arts, n) for n in inside.DISKS}, **{n: boards.board(m, arts, n) for n in FLAT},
    }  # fmt: skip
    for obs in objs.values():
        cbm.swatch(obs, arts["swatch"], m["print"])
    move = ways({n: limits(obs) for n, obs in objs.items()})
    parts = [op.Part(n, title, objs[n], move[n], None, ao=ao, note=note) for n, (title, note, ao) in NAMES.items()]
    return {"parts": parts, "steps": STEPS, "replaces": ["case", "rear", "fill"], "at": (0, 0, 0), "cables": []}
