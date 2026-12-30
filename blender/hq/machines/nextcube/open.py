"""NeXTcube N1000A, openable: what comes off, in which order, and what each part is.

The order is that of photographs and a film of the machine being taken apart: rear cover with the fan, boards, then the cage with drives and
supply as one piece. Built in the frame of case.py (front y 0, z up) and moved to the desk at the end. After step 2 the
cube has its back to the viewer: every part of it is a child of the shell, so its moves count in the shell's own axes,
where +y is out of the back, towards the viewer, and +x is to the viewer's left.
"""

import json

import geo
from machines import place
from machines.nextcube import boards as bd, inart as nextcube_inart, layout as lay, units as un
from openable import Part, closed, hinge, move

try:
    import bpy
except ImportError:
    bpy = None

AT = (336, -60, 0)  # as CUBE in model.py
STEPS = (
    "Switch off and pull the cords out at the back",
    "Turn the cube round so that its back faces you",
    "Undo the four hexagon-socket screws and take the rear cover off, with the fan on its inside",
    "Slide the NeXTdimension board out of its slot",
    "Take the two ribbons off and slide the 68040 board out",
    "Pull out the metal cage with both drives and the power supply",
    "Take the hard disk and the optical drive out of the cage",
    "Lift the cage off the power supply",
    "Take out the backplane that joins the boards",
    "Pull the memory modules, and take the fan off the cover",
)
REAR = ("cscrew", "chex", "cwell")


def middle(o):
    return sum((v.co for v in o.data.vertices), geo.Vector()) / len(o.data.vertices)


def sort(system):
    """The closed cube's own objects by the part they belong to."""
    out = {n: [] for n in ("shell", "cover", "cover_screws", "nd", "cpu", "inlet", "mouth")}
    for o in system:
        n, c = o.name.split(".")[0], middle(o)
        if n in REAR:
            out["cover_screws"].append(o)
        elif n in ("mouth", "flap"):
            out["mouth"].append(o)
        elif n == "backing":
            bpy.data.objects.remove(o)
        elif n == "shell" or c.y < 283:
            out["inlet" if c.y > 270 and abs(c.x) < 30 and c.z < 70 else "shell"].append(o)
        elif 82 < c.x < 110:
            out["nd"].append(o)
        elif -110 < c.x < -80:
            out["cpu"].append(o)
        elif abs(c.x) < 30 and c.z < 70 and c.y < 298 and o.data.materials[0].name != "decal":
            out["inlet"].append(o)
        else:
            out["cover"].append(o)
    print("[hq] sorted", {k: sorted({o.name.split(".")[0] for o in v}) for k, v in out.items()}, flush=True)
    return out


def insides(a, arts, kit, loose):
    m = bd.materials(a, kit["materials"])
    ink = arts["inside"]
    for o in kit["system"]:
        geo.move(o, tuple(-c for c in AT))
    q = sort(kit["system"])
    out = {
        "shell": un.shell(m, ink, q["shell"]),
        "cover": un.cover(m, ink, q["cover"]),
        "cover_screws": q["cover_screws"],
        "fan": un.fan(m, ink),
        "nd_board": bd.board(m, ink, "nd", q["nd"]),
        "nd_memory": bd.modules(m, ink, "nd"),
        "cpu_board": bd.board(m, ink, "cpu", q["cpu"]),
        "cpu_memory": bd.modules(m, ink, "cpu"),
        "cage": un.cage(m, ink),
        "optical_drive": un.optical(m, ink, q["mouth"]),
        "cable_optical": un.ribbon(m, ink, "optical"),
        "hard_disk": un.disk(m, ink),
        "cable_disk": un.ribbon(m, ink, "disk"),
        "power_supply": un.supply(m, ink, q["inlet"]),
        "fan_lead": un.fan_lead(m, ink),
        "backplane": bd.backplane(m, ink),
    }
    place([o for obs in out.values() for o in obs], AT)
    return out | {
        "display": kit["monitor"], "screen": kit["screen"], "soundbox": kit["soundbox"], "keyboard": kit["keyboard"], "mouse": kit["mouse"],
        "cable_desk": [o for o in kit["cables"] if o not in loose], "cable_rear": [o for o in kit["cables"] if o in loose],
    }  # fmt: skip


X, Y = AT[0], AT[1]
UP = 490  # the boards end above the display
OUT = 300  # how far the cage slides out
S = "shell"
COVER = ((3, (0, 60, 0), (0.25, 0.45)), (3, (0, 0, 326), (0.45, 0.65)), (3, (-205, 0, 0), (0.65, 0.85)), (3, (0, -370, 0), (0.85, 1)), hinge(3, (X, Y + 295, 0), (0, 0, 1), 180, (0.65, 1)))


def quarter(step, x, y, span):
    """Turn of a board that shows its component side to the viewer."""
    return hinge(step, (X + x, Y + y, 0), (0, 0, 1), 90, span)


# id: name, note, motions (step, by, span), side of its AO map, parent
INFO = {
    "display": ("MegaPixel 21-inch Color Display", "Model N4005, made by Hitachi for NeXT: 1120 by 832 dots.", [], 1024, None),
    "screen": ("Screen", "The picture on the tube.", [], None, "display"),
    "soundbox": ("Sound Box", "Speaker, microphone and headphone sockets. The colour display has none, so the colour cube came with this box.", [], 512, None),
    "keyboard": ("Keyboard", "The keys for power, volume and brightness are on the keyboard itself.", [], 1024, None),
    "mouse": ("Mouse", "Two buttons, with a ball underneath. It plugs into the keyboard.", [], 512, None),
    "cable_desk": ("Keyboard and mouse cords", "The mouse plugs into the keyboard, and the keyboard into the Sound Box.", [], None, None),
    "cable_rear": ("Cords at the back", "Picture from the NeXTdimension, sound and keyboard from the 68040 board, and two mains cords.", [(1, (0, 97, 0), (0, 0.85)), (1, (0, 0, 14), (0.3, 0.45)), (1, (0, 0, -14), (0.85, 1))], None, None),
    "shell": ("Shell", "Cast magnesium, one foot each way, painted outside and bare inside.",
              [(2, (62, 0, 0), (0, 0.2)), hinge(2, (X, Y + 152.5, 0), (0, 0, 1), 180, (0.2, 0.8)), (2, (-28, 0, 0), (0.8, 1))], 2048, None),
    "cover_screws": ("Cover screws", "Four screws with a hexagon socket hold the whole back.", [(3, (0, 25, 0), (0, 0.2)), *COVER], None, S),
    "cover": ("Rear cover", "Cast magnesium. Bright strips close the places without a board.", [*COVER], 1024, S),
    "fan": ("Fan", "One large fan on the rear cover cools the boards and the drives.", [(10, (0, -80, 0))], 512, "cover"),
    "nd_board": ("NeXTdimension board", "32-bit colour board with its own Intel i860 processor. The sockets at its rear edge take video in and give video out.",
                 [(4, (0, OUT, 0), (0, 0.4)), (4, (0, 0, UP), (0.4, 0.65)), (4, (489, -OUT + 147, 0), (0.65, 1)), quarter(4, lay.ND_FACE, 158, (0.65, 1))], 1024, S),
    "nd_memory": ("NeXTdimension memory", "Eight modules, 8 MB, for the i860 alone. The 4 MB for the picture are soldered beside them.", [(10, (60, 0, 0))], 512, "nd_board"),
    "cpu_board": ("68040 board", "Motorola 68040 at 25 MHz, a 56001 signal processor for sound, and NeXT's own gate arrays.",
                  [(5, (0, OUT, 0), (0.45, 0.65)), (5, (0, 0, UP), (0.65, 0.8)), (5, (374, -OUT + 147, 0), (0.8, 1)), quarter(5, lay.CPU_FACE, 158, (0.8, 1))], 1024, S),
    "cpu_memory": ("Main memory", "Eight modules of 4 MB make 32 MB; eight more sockets are free.", [(10, (45, 0, 0))], 512, "cpu_board"),
    "cage": ("Drive cage", "Bright sheet steel around the drives.", [(6, (0, OUT, 0)), (8, (0, 0, 330), (0, 0.4)), (8, (0, -OUT, 0), (0.4, 0.7))], 1024, S),
    "hard_disk": ("Hard disk", "A SCSI disk, 5.25 inches wide and full height, modelled on a Seagate ST41200N found in a cube.",
                  [(6, (0, OUT, 0)), (7, (0, 240, 0), (0, 0.2)), (7, (-275, 0, 0), (0.2, 0.3)), (7, (0, -422, 0), (0.3, 0.42)), (7, (0, 0, -206), (0.4, 0.5))], 1024, S),
    "cable_disk": ("Disk ribbon", "Fifty wires: SCSI between the disk and the 68040 board.", [(5, (24, 0, 0), (0, 0.1)), (5, (0, 100, 0), (0.1, 0.2)), (5, (-285, 0, 0), (0.2, 0.3)), (5, (0, -531, 0), (0.3, 0.42)), (5, (0, 0, -127), (0.42, 0.45))], None, S),
    "optical_drive": ("Optical drive", "Takes 256 MB magneto-optical disks in a cartridge, through the wide slot at the front.",
                      [(6, (0, OUT, 0)), (7, (0, 240, 0), (0.5, 0.7)), (7, (-275, 0, 0), (0.7, 0.82)), (7, (0, -179, 0), (0.82, 0.94)), (7, (0, 0, -117), (0.9, 1))], 1024, S),
    "cable_optical": ("Optical drive ribbon", "Runs to its own controller on the 68040 board.", [(5, (24, 0, 0), (0, 0.1)), (5, (0, 100, 0), (0.1, 0.2)), (5, (-285, 0, 0), (0.2, 0.3)), (5, (0, -572, 0), (0.3, 0.42)), (5, (0, 0, -124), (0.42, 0.45))], None, S),
    "power_supply": ("Power supply", "Made by Sony: 5 volts at 20 amperes, 12 volts at 6. It plugs straight into the backplane.",
                     [(6, (0, OUT, 0)), (8, (0, 0, 110), (0.5, 0.65)), (8, (-275, 0, 0), (0.65, 0.8)), (8, (0, -470, 0), (0.8, 0.95)), (8, (0, 0, -125), (0.95, 1))], 1024, S),
    "fan_lead": ("Fan lead", "Coiled, so that the cover can be laid aside before the plug is pulled.", [hinge(3, (X, Y + 286, 109), (1, 0, 0), -150, (0.85, 1))], None, "power_supply"),
    "backplane": ("Backplane", "Four places for boards, joined by the NeXTbus. The supply plugs in at the bottom.", [(9, (0, 415, 0), (0, 0.7)), (9, (0, 0, -20), (0.7, 1))], 1024, S),
}  # fmt: skip


def open_art(a):
    return nextcube_inart.artwork(a)


def open_kit(a, arts):
    from machines.nextcube import model as desk

    kit = desk.build(a, arts)
    groups, loose = tuple(kit["groups"]), set(kit["leads"])
    mats = {q.name: q for q in bpy.data.materials}
    objs = insides(a, arts, closed(kit, *groups) | {"materials": mats}, loose)
    made = []
    for name, (label, note, moves, size, parent) in INFO.items():
        part = Part(name, label, objs.pop(name), [q if isinstance(q, dict) else move(*q) for q in moves], parent, note=note)
        part.ao = (size, size) if size else None
        made.append(part)
    if objs:
        raise ValueError(f"parts without a row in INFO: {json.dumps(list(objs))}")
    return {"parts": made, "steps": STEPS, "at": (0, 0, 0), "replaces": list(groups)}
