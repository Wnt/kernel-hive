"""Macintosh 128K, openable: what comes off, in which order, and what each part is.

The order follows three videos of the same machine being taken apart. Places are those of apple.py:
front at y = 0, x right seen from the front, z up; the whole computer then moves to its place on the desk.
"""

import json

import apple
import geo
from machines.mac128k import desk as mac
from machines import place
from machines.mac128k import boards as bd, chassis as ch, inside_art as mac128k_inside_art
from openable import Part, closed, hinge, move

CPU = (0, -60, 0)
STEPS = (
    "Switch off and unplug the mains cord, keyboard and mouse",
    "Undo the five Torx screws and slide the rear case off",
    "Unplug the power harness and the disk ribbon, then slide the logic board out",
    "Pull the socket off the neck of the tube and the red lead off its side, then lift the analog board away",
    "Take the insulating card off the analog board",
    "Undo the screws in the front and draw the chassis out with the disk drive",
    "Slide the disk drive out of its hood",
    "Undo the four nuts and take the picture tube out of the bezel",
)
ANALOG = ("frame", "gap.002", "rocker", "d_i_on", "d_i_off", "inlet", "floor", "throat", "blade")
LOGIC = ("flange", "dshell", "dface", "post", "ajack", "ahole", "sock", "wire")
FRONT = ("bezel", "foot", "arm", "wheel", "gap", "gap.001", "seal", "seal.001", "d_front", "d_i_sun", "d_i_keys")


def _is(ob, names):
    return ob.name in names or ob.name.split(".")[0] in [n for n in names if n not in ("gap", "foot")]


def hollow(shell, mat):
    """The closed machine's rear case is solid: give it walls, and holes where the boards reach through."""
    hw = 118.2
    prof = [(-6, 9), (268.8, 9), (268.8, 39), (272.8, 41), (272.8, 277.4), (246.2, 321.6), (50, 339), (-6, 343)]
    room = geo.prism("s", prof, "x", -hw, hw, None)
    grip = geo.box("s", (110, 220, 120), (0, 234.6, 275), None, 0)
    geo.cut(room, [grip], None)
    geo.cut(shell, [room], mat)
    ways = [
        geo.box("s", (26, 30, 76), (-93.2, 276, 182), None, 0),
        geo.box("s", (15, 30, 31.4), (-93.1, 276, 136.3), None, 0),
        geo.box("s", (24, 34, 31.4), (-93.4, 269, 85.3), None, 0),
    ]
    for tool in ways:
        geo.cut(shell, [tool], mat)
    return shell


def insides(a, arts, kit):
    m = bd.materials(a, apple.materials(a))
    ink = arts["inside"]
    system = kit["computer"]
    edge = [o for o in system if o.name.startswith("tube_edge")]
    front = [o for o in system if o.name in FRONT]
    analog = [o for o in system if _is(o, ANALOG) and o not in front]
    logic = [o for o in system if _is(o, LOGIC) and o not in front]
    rear = [o for o in system if o not in (*edge, *front, *analog, *logic)]
    for o in system:
        geo.move(o, tuple(-c for c in CPU))
    case = m["case"]
    hollow(next(o for o in rear if o.name == "shell"), case)
    bezel, foot, arm = (next(o for o in front if o.name == n) for n in ("bezel", "foot", "arm"))
    # room behind the front for the flange of the tube and the front edge of the logic board
    geo.cut(bezel, [apple.tilt(geo.box("s", (206, 12, 172), (0, 21, apple.OZ - 86), None, 0))], case)
    walls = [geo.box("s", (112, 24, 80), (-61, 17, 73), None, 0), geo.box("s", (120, 20, 80), (57, 21.4, 73), None, 0)]
    geo.cut(bezel, [apple.tilt(o) for o in walls], case)
    for o in front:  # the dark joint is a plate: only its rim shows on the closed machine
        if o.name.startswith("gap"):
            geo.cut(o, [geo.box("s", (236.6, 60, 340), (0, 30, 1), None, 0)], None)
    for o in (arm, foot):
        geo.cut(o, [apple.tilt(geo.box("s", (236, 60, 30), (0, 47.2, 58.2), None, 0))], case)
    geo.cut(foot, [geo.box("s", (236, 24, 90), (0, 48, 8), None, 0)], case)
    foot_at = bd.on_logic(*bd.lay.SOCKET_DISK[:2])
    plug = bd.on_logic(*bd.lay.SOCKET_POWER[:2])
    out = {
        "chassis": ch.chassis(m, ink),
        "disk_drive": ch.drive(m, ink),
        "cable_ribbon": ch.ribbon(m, ink, foot_at),
        "logic_board": bd.logic(m, ink, logic),
        "analog_board": bd.analog(m, ink, analog),
        "insulating_card": bd.shield(m, ink),
        "cable_harness": bd.harness(m, ink, plug),
        "cable_neck": ch.neck_socket(m, ink),
        "cable_anode": ch.anode_lead(m, ink),
        "picture_tube": ch.tube(m, ink, edge),
        "front_bezel": front,
        "rear_case": rear,
    }
    place([o for obs in out.values() for o in obs], CPU)
    cords = kit["cables"]
    mains = [o for o in cords if o.name in ("iecplug", "pc")]
    i = next(i for i, o in enumerate(cords) if o.name == "mplug")
    mouse = [o for o in cords[i:] if o not in mains]
    return out | {
        "keyboard": kit["keyboard"],
        "cable_keyboard": cords[:i],
        "mouse": kit["mouse"],
        "cable_mouse": mouse,
        "cable_mains": mains,
        "screen": kit["screen"],
    }


# id: name, note, motions (step, by, span), side of its AO map, parent
RESTS = {"cable_harness": ("analog_board",)}  # soft or sliding parts that stay in their holder
INFO = {
    "front_bezel": ("Front bezel", "Carries the picture tube and, under its lip, the brightness wheel.", [], 1024, None),
    "keyboard": ("Keyboard", "58 keys and no cursor keys: the pointing was left to the mouse.", [(1, (0, -130, 0))], 1024, None),
    "cable_keyboard": ("Keyboard cord", "A coiled cord with a plug like that of a telephone handset at each end.", [], None, "keyboard"),
    "mouse": ("Mouse", "One button. A rubber-coated ball underneath turns two rollers inside.", [(1, (0, 60, 0), (0, 0.3)), (1, (190, 0, 0), (0.3, 1))], 512, None),
    "cable_mouse": ("Mouse cord", "It ends in a nine-pin plug at the rear of the computer.", [], None, "mouse"),
    "cable_mains": ("Mains cord", "It plugs in at the rear, just below the power switch.", [(1, (0, 110, 0), (0, 0.5)), (1, (-300, 0, 0), (0.5, 1))], None, None),
    "rear_case": ("Rear case", "On the real one the signatures of the design team are moulded inside. Five Torx screws hold it, one of them in the battery compartment.",
                  [(2, (0, 330, 0), (0, 0.45)), (2, (0, 0, 50), (0.45, 0.55)), (2, (440, 0, 0), (0.55, 0.75)), (2, (0, -270, 0), (0.75, 0.9)), (2, (0, 0, -50), (0.9, 1))], 2048, None),
    "logic_board": ("Logic board", "Motorola 68000 at 7.8 MHz, 128 KB of memory in sixteen chips and 64 KB of ROM.", [(3, (0, 330, 0), (0.25, 0.75)), (3, (0, 40, 0), (0.75, 1))], 2048, None),
    "cable_ribbon": ("Disk drive ribbon", "Carries the data, the control signals and the power of the disk drive.", [(3, (0, 0, 9), (0, 0.25)), (7, (0, 0, 48), (0, 0.12))], None, "disk_drive"),
    "cable_harness": ("Power and video harness", "Brings power to the logic board and takes the picture signal back to the analog board.", [hinge(3, (-94, 152, 224), (65, -66, 8), 3, (0, 0.25))], None, "analog_board"),
    "analog_board": ("Analog board", "Power supply, deflection and high voltage for the picture tube. There is no fan: air rises past it.", [(4, (0, 3, 0), (0.35, 0.4)), (4, (-6, 0, 0), (0.4, 0.46)), (4, (0, 0, 48), (0.46, 0.58)), (4, (0, 32, 0), (0.58, 0.64)), (4, (-244, 0, 0), (0.64, 0.88)), (4, (0, 0, -48), (0.88, 1))], 2048, None),
    "cable_neck": ("Socket of the tube", "It sits on the pins at the end of the tube and feeds its electron gun.", [hinge(4, (-98, 175, 205), (0, 0, 1), 11, (0, 0.35))], None, "analog_board"),
    "cable_anode": ("High voltage lead", "Carries about 12,000 volts while the machine runs.", [hinge(4, (-64, 118, 275), (0, 0, 1), 32, (0, 0.35))], None, "analog_board"),
    "insulating_card": ("Insulating card", "Keeps fingers and metal off the solder side of the analog board. The holes give access to the adjusters.", [(5, (-90, 0, 0))], 512, "analog_board"),
    "chassis": ("Chassis", "Steel shelf between the logic board and the drive, with the drive's hood.", [(6, (0, 190, 0))], 1024, None),
    "disk_drive": ("Disk drive", "Sony 3.5-inch, single-sided: 400 KB a disk.", [(7, (0, 129, -8), (0.12, 0.6)), (7, (0, 0, 120), (0.6, 1))], 1024, "chassis"),
    "picture_tube": ("Picture tube", "Samsung 9-inch monochrome, 512 by 342 dots.", [(8, (0, 60, 0), (0, 0.4)), (8, (0, 0, 260), (0.4, 1))], 1024, None),
    "screen": ("Screen", "The picture on the tube: black dots on white, with no greys.", [], None, "picture_tube"),
}  # fmt: skip


def open_art(a):
    return mac128k_inside_art.artwork(a)


def open_kit(a, arts):
    objs = insides(a, arts, closed(mac.mac128k(a, arts), "computer", "keyboard", "mouse", "cables"))
    made = []
    for name, (label, note, moves, size, parent) in INFO.items():
        part = Part(
            name, label, objs.pop(name), [q if isinstance(q, dict) else move(*q) for q in moves], parent, note=note, rests=RESTS.get(name, ())
        )
        part.ao = (size, size) if size else None
        made.append(part)
    if objs:
        raise ValueError(f"parts without a row in INFO: {json.dumps(list(objs))}")
    return {"parts": made, "steps": STEPS, "at": (0, 0, 0), "replaces": ["computer", "keyboard", "mouse", "cables"]}
