"""Dell Dimension 8100 taken apart: which object belongs to which part, and the order they come off.
Order after Dell's service manual: cover, front panel, power supply, cards, drives, system board.
Everything here is in the tower's own frame (dim8100_case); the closed objects are brought back into it first."""

import geo
import openable as op
import pipeline as pl

from machines import dim8100_inart as inart
from machines import dim8100_metal as metal
from machines import dim8100_sheets as sheets
from machines.dim8100_boards import Kit, card, cooler, cpu, mainboard, rimm, vrm

STEPS = [
    "Press the release button and swing the cover open",
    "Lift the cover away",
    "Tilt the front panel off",
    "Swing the power supply up",
    "Unplug the cables",
    "Take off the brace and pull the cards",
    "Take off the air duct and the fan",
    "Slide the drives out",
    "Take out the system board",
    "Lift the cooler, processor and memory off",
]
PIVOT = (-96.0, 300.0, 438.0)  # hinge of the power supply along the upper edge
DROP = ("floor", "ctop", "cside", "rail")  # plain sheets of the closed model, made again with their detail


def open_art(a):
    return inart.artwork(a, sheets.pictures())


def limits(ob):
    v = [q.co for q in ob.data.vertices]
    return [(min(c[i] for c in v), max(c[i] for c in v)) for i in range(3)]


def owner(ob):
    """Part that an object of the closed `system` group belongs to."""
    n = ob.name.split(".")[0]
    x, y, z = (sum(e) / 2 for e in limits(ob))
    if n in DROP:
        return None
    if n in ("inlet", "blade", "psuplate"):
        return "psu"
    if n in ("cdface", "tray", "cdeject", "wheel", "led", "cdline", "d_cd"):
        return "drive_optical_1" if z > 356 else "drive_optical_2"
    if n == "blank":  # cover of the free bay: clipped into the front panel
        return "panel_front"
    if n == "fdface":
        return "drive_floppy"
    if (
        n
        in (
            "dshell",
            "dface",
            "ears",
            "insert",
            "bore",
            "pin",
            "mdring",
            "mdface",
            "diag",
            "netled",
            "usb",
            "tongue",
            "rj",
            "rjc",
        )
        and z > 150
    ):
        return "mainboard"
    if (
        n in ("dshell", "dface", "insert", "bore", "slotnotch", "ajack", "ahole", "rj11", "rjc")
        or n.startswith("d_")
        or n == "bracket"
    ):
        if n == "d_dell_press" or y > 400:
            return "chassis"
        return "card_graphics" if z > 121 else "card_modem" if z < 41 else "card_sound" if z < 62 else "chassis"
    return "chassis"


def during(a, b, step, by):
    return op.move(step, by, (a, b))


def turn(a, b, step, at, axis, deg):
    return op.hinge(step, at, axis, deg, (a, b))


def pull(step, target, c, a, b, lift=0):
    """A card leaves its slot, passes the open side, and ends upright with its parts to the viewer, all between a and b."""
    d = [t - q for t, q in zip(target, c, strict=True)]
    at = lambda t: a + (b - a) * t  # noqa: E731
    return [
        during(at(0), at(0.1), step, (-12, -8, 0)),
        during(at(0.1), at(0.4), step, (-190, 0, 0)),
        during(at(0.35), at(0.6), step, (0, 0, lift)),
        during(at(0.4), at(0.85), step, (d[0] + 202, d[1] + 8, 0)),
        during(at(0.8), at(1), step, (0, 0, d[2] - lift)),
        # contacts down and bracket to the left in one turn about a corner-to-corner axis
        turn(at(0.66), at(0.85), step, c, (1, -1, -1), -120),
    ]


def motions():
    cover, bay = (-52, 214, 221), (86, 285, 203)
    return {
        "chassis": [],
        "panel_cover": [
            turn(0, 1, 1, (0, 214, 443), (0, 1, 0), 58), during(0, 0.4, 2, (-160, 0, 160)), turn(0.35, 0.9, 2, (0, 214, 443), (0, 1, 0), -58),
            turn(0.4, 0.95, 2, cover, (0, 0, 1), 90), during(0.4, 1, 2, (-200, 256, -169)),
        ],
        "panel_front": [turn(0, 0.45, 3, (0, 0, 0), (1, 0, 0), 35), during(0.3, 0.6, 3, (0, -120, 60)), turn(0.6, 1, 3, (0, 0, 0), (1, 0, 0), -35), during(0.55, 1, 3, (345, 40, -69)), turn(0.6, 1, 3, (0, 0, 0), (0, 0, 1), -18)],
        # clear of the frame's top rail: out to the side and down while it swings, back at the end
        "psu": [during(0, 0.1, 4, (0, -5, 14)), during(0, 0.1, 4, (-60, -18, -20)), turn(0.3, 1, 4, PIVOT, (0, 1, 0), 180), during(0.85, 1, 4, (60, 18, 20))],
        "cable_power": [during(0.58, 0.76, 5, (-233, 0, 0)), during(0.74, 0.9, 5, (0, -121, 0)), during(0.86, 1, 5, (0, 0, 31)), turn(0.78, 1, 5, (68, 336, 377), (0, 1, 0), 90)],
        # hangs beside the supply; held up while the system board passes below it
        "cable_molex": [during(0, 0.12, 5, (-10, 12, 0)), during(0.12, 0.38, 5, (-310, 0, 0)), during(0.76, 0.9, 5, (150, 0, 0)), during(0.86, 1, 5, (0, -6, 80)), during(0, 0.1, 9, (0, 0, 160)), during(0.7, 1, 9, (0, 0, -160))],
        "cable_drives": [during(0, 0.14, 5, (-14, 12, 0)), during(0.18, 0.5, 5, (-230, 0, 0)), during(0.5, 0.66, 5, (0, -137, -20)), during(0.66, 0.76, 5, (-92, 0, 0)), during(0.3, 0.45, 6, (-60, 0, 0)), during(0.88, 1, 6, (190, 0, 0)), during(0, 0.2, 8, (-130, 0, 0)), during(0.78, 1, 8, (130, 0, 0)), during(0, 0.12, 9, (0, -30, 0)), during(0.7, 1, 9, (0, 30, 0))],
        "brace": [during(0, 0.3, 6, (-90, 0, 0)), during(0.3, 0.7, 6, (-350, -554, -122)), turn(0.35, 0.7, 6, (-30, 224, 141), (0, 0, 1), 90)],
        "card_graphics": pull(6, (-325, -230, 45), (26, 309.5, 139), 0.34, 0.78),
        "card_sound": pull(6, (-492, -230, 44), (27, 321.5, 57.5), 0.46, 0.9, 62),
        "card_modem": pull(6, (-634, -230, 32), (39, 329, 37), 0.57, 1, 72),
        "air_duct": [during(0, 0.4, 7, (-400, 0, 0)), during(0.4, 0.75, 7, (0, -650, 0)), during(0.75, 1, 7, (255, 42, -175))],
        "fan": [during(0.25, 0.32, 7, (0, -3, 0)), during(0.32, 0.4, 7, (-10, -6, 0)), during(0.4, 0.6, 7, (-390, 6, 0)), during(0.6, 0.85, 7, (0, -480, 0)), during(0.85, 1, 7, (364, -25, -178))],
        "drive_optical_1": [during(0, 0.5, 8, (0, -300, 0))],
        "drive_optical_2": [during(0.08, 0.58, 8, (0, -300, 0))],
        "drive_floppy": [during(0.16, 0.66, 8, (0, -230, 0))],
        "drive_bracket": [during(0.18, 0.24, 8, (0, 14, 6)), during(0.24, 0.45, 8, (-142, 0, 0)), during(0.45, 0.7, 8, (0, -444, 0)), during(0.7, 0.86, 8, (212, 60, -164))],
        "drive_disk": [during(0.84, 0.92, 8, (0, -165, 0)), during(0.92, 0.96, 8, (128, 0, 0)), during(0.96, 1, 8, (0, 182, 0))],
        "mainboard": [during(0, 0.12, 9, (0, -22, 0)), during(0.12, 0.22, 9, (0, 0, 8)), during(0.22, 0.65, 9, (-490, 0, 0)), turn(0.65, 1, 9, bay, (0, 0, 1), 90), during(0.65, 1, 9, (0, -200, -22))],
        "heatsink": [during(0, 0.3, 10, (-90, 0, 0)), during(0.3, 0.6, 10, (0, -185, 0))],
        "ic_cpu": [during(0.4, 0.8, 10, (-62, 0, 0))],
        "vrm": [during(0.15, 0.6, 10, (-75, 0, 0))],
        "ram_1": [during(0.3, 0.7, 10, (-78, 0, 0))], "ram_2": [during(0.35, 0.75, 10, (-78, 0, 0))], "rimm_blanks": [during(0.4, 0.8, 10, (-40, 0, 0))],
        "battery": [during(0.6, 1, 10, (-30, 0, 0))],
    }  # fmt: skip


NAMES = {
    "chassis": ("Chassis", "Steel frame. The right half of the cover stays on it.", (1024, 1024)),
    "panel_cover": ("Cover", "Hinges at the top and hooks into slots along the bottom.", (512, 512)),
    "panel_front": ("Front panel", "Hangs on two hooks at the bottom.", (1024, 1024)),
    "psu": ("Power supply", "330 watts. It swings up on a hinge to clear the system board.", (512, 512)),
    "cable_power": ("Board power plugs", "Two plugs feed the system board.", None),
    "cable_molex": ("Drive power leads", "One lead with a plug for each drive.", None),
    "cable_drives": ("Drive cables", "Ribbons for the diskette, disk and CD drives, and a thin sound lead.", None),
    "brace": ("Card brace", "Keeps the graphics card in its slot during transport.", None),
    "card_graphics": ("Graphics card", "GeForce2 MX in the AGP slot.", None),
    "card_sound": ("Sound card", "Creative Sound Blaster Live!", None),
    "card_modem": ("Modem card", "Two telephone sockets: one for the line, one for a phone.", None),
    "air_duct": ("Air duct", "Leads air from the processor's cooler to the fan.", (512, 512)),
    "fan": ("Fan", "Draws warm air out through the rear.", (256, 256)),
    "drive_optical_1": ("Upper CD drive", "Slides forward on two plastic rails.", (512, 512)),
    "drive_optical_2": ("Lower CD drive", "Slides forward on two plastic rails.", (512, 512)),
    "drive_floppy": ("Diskette drive", "3.5-inch diskettes of 1.44 MB.", None),
    "drive_bracket": ("Hard-drive bracket", "Holds up to two hard drives.", (512, 512)),
    "drive_disk": ("Hard drive", "Connected by an IDE ribbon cable.", (256, 256)),
    "mainboard": ("System board", "Intel 850 chipset, one AGP and five PCI slots.", (1024, 1024)),
    "heatsink": ("Processor cooler", "Has no fan of its own. The rear fan pulls air through it.", (256, 256)),
    "ic_cpu": ("Pentium 4 processor", "The first Pentium 4, for Socket 423.", None),
    "vrm": ("Voltage regulator", "Makes the low voltage that the processor needs.", None),
    "ram_1": ("Memory module 1", "Rambus memory, always fitted in pairs.", None),
    "ram_2": ("Memory module 2", "Rambus memory, always fitted in pairs.", None),
    "rimm_blanks": ("Continuity modules", "Empty modules: every Rambus socket must be filled.", None),
    "battery": ("Battery", "Keeps the clock running when the power is off.", None),
}  # fmt: skip
INSIDE_BOARD = ("heatsink", "ic_cpu", "vrm", "ram_1", "ram_2", "rimm_blanks", "battery")


def leads(ends):
    """Live leads from the supply to its two plugs and to the drives."""
    main = [
        "#c41e22",
        "#e8be1e",
        "#1c1c1e",
        "#d67422",
        "#c41e22",
        "#1c1c1e",
        "#d67422",
        "#1c1c1e",
        "#2a62b4",
        "#c41e22",
        "#1c1c1e",
        "#d67422",
    ]
    extra = ["#e8be1e", "#1c1c1e", "#e8be1e", "#1c1c1e", "#e8be1e", "#1c1c1e", "#e8be1e", "#1c1c1e"]
    (small, _), (big, _) = ends
    a = lambda x, z: op.end("psu", (x, 269, z), (0, -1, 0), (1.9, 0, 0.6))  # noqa: E731
    m = metal.MOLEX[0]
    return [
        {"wires": main, "r": 0.95, "a": a(-27, 358), "b": op.end("cable_power", big, (-1, -0.25, 0), (0, 4.1, 0))},
        {"wires": extra, "r": 0.95, "a": a(-27, 350), "b": op.end("cable_power", small, (-1, -0.2, 0), (0, 4.1, 0))},
        {
            "wires": ["#e8be1e", "#1c1c1e", "#1c1c1e", "#c41e22"],
            "r": 1.0,
            "a": a(-27, 344),
            "b": op.end("cable_molex", (m[0], m[1] + 15, m[2]), (0, 1, 0), (3.4, 0, 0)),
        },
    ]


def inner_side(ob, mat, uv):
    """The frame's sheets are bare zinc inside; what the closed machine shows at the rear keeps its own colour."""
    me = ob.data
    if not any(x and x.name == "sheet" for x in me.materials):
        return
    whole = ob.name.startswith("cfront")
    me.materials.append(mat)
    mid = [sum(e) / 2 for e in limits(ob)]
    shell = ob.name.startswith(("well", "iowall"))  # walls of a recess: their far side looks into the case
    art = pl.layer(me, "art").data
    for p in me.polygons:
        if me.materials[p.material_index].name == "sheet" and (
            whole
            or p.normal.y < -0.3
            or (shell and p.normal.x * (p.center.x - mid[0]) + p.normal.z * (p.center.z - mid[2]) > 0)
        ):
            p.material_index = len(me.materials) - 1
            for i in p.loop_indices:
                art[i].uv = uv


def open_kit(a, arts):
    from machines import dim8100 as mac

    shut = op.closed(mac.build(a, arts), "system")
    m = {"inside": pl.material("inside", "#ffffff", 0.52, tex=f"{a}/dim_inside.png")}
    objs = {n: [] for n in NAMES}
    for panel in ("panel_cover", "panel_front"):
        objs[panel] = shut[panel]
    for panel in ("panel_cover", "panel_front"):
        for ob in objs[panel]:
            geo.move(ob, [-c for c in mac.TOWER])
    for ob in shut["system"]:
        geo.move(ob, [-c for c in mac.TOWER])
        part = owner(ob)
        if part:
            objs[part].append(ob)
        if part == "chassis":
            inner_side(ob, m["inside"], arts["dim"]["patch"]["zinc"])

    def add(part, draw, *args):
        k = Kit(arts)
        got = draw(k, *args)
        objs[part].append(k.make("bits_" + part, m["inside"]))
        return got

    add("chassis", metal.chassis)
    add("psu", metal.supply)
    ends = add("cable_power", metal.power_plugs)
    add("cable_molex", metal.drive_plugs)
    add("cable_drives", metal.drive_cables)
    add("brace", metal.brace)
    add("air_duct", metal.duct)
    add("fan", metal.fan)
    add("drive_optical_1", metal.optical, metal.CD_TOP[0], "cd_label")
    add("drive_optical_2", metal.optical, metal.CD_TOP[1], "dvd_label")
    add("drive_floppy", metal.floppy)
    add("drive_bracket", metal.hanger)
    add("drive_disk", metal.disk)
    add("battery", metal.cell)
    objs["card_graphics"].append(card(m, arts, "geforce", 0))
    objs["card_sound"].append(card(m, arts, "sblive", 4))
    objs["card_modem"].append(card(m, arts, "modem", 5))
    objs["mainboard"].append(mainboard(m, arts))
    objs["heatsink"].append(cooler(m, arts))
    objs["ic_cpu"].append(cpu(m, arts))
    objs["vrm"].append(vrm(m, arts))
    objs["ram_1"].append(rimm(m, arts, 0, name="ram_1"))
    objs["ram_2"].append(rimm(m, arts, 1, name="ram_2"))
    objs["rimm_blanks"] += [rimm(m, arts, i, True, f"blank_{i}") for i in (2, 3)]
    way = motions()
    parts = []
    for n, (title, note, ao) in NAMES.items():
        parent = "mainboard" if n in INSIDE_BOARD else "drive_bracket" if n == "drive_disk" else None
        mates = ("vrm",) if n == "mainboard" else ()
        parts.append(op.Part(n, title, objs[n], way[n], parent=parent, ao=ao, mates=mates, note=note))
    return {"parts": parts, "steps": STEPS, "replaces": ["system"], "at": mac.TOWER, "cables": leads(ends)}
