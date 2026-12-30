"""The Amiga 3000 comes apart: cover, disk drives, power supply, slot board, drive shelf and the main board, revision 9.03.

The order follows two filmed strip-downs and photographs of opened machines (sources.md, "Inside").
Boards: board.py, metal and drives: metal.py, places: layout.py, artwork: inart.py.
"""

import bits
import geo
import openable as op
import pipeline as pl
from commodore import swatch

from machines.a3000 import board as a3000_board, metal as a3000_metal, model as a3000
from machines.a3000 import layout as lay
from machines.a3000 import rear
from machines.a3000 import unit

AT = a3000.UNIT
ZB = lay.ZB


def open_art(a):
    from machines.a3000 import inart as a3000_inart

    return a3000_inart.artwork(a)


def stem(o):
    return o.name.split(".")[0]


def middle(o):
    v = [c.co for c in o.data.vertices]
    return [(min(p[i] for p in v) + max(p[i] for p in v)) / 2 for i in range(3)]


def materials(a, obs):
    """Those of the closed model, found on its objects, and the ones only the inside needs."""
    m = {}
    for o in obs:
        for x in o.data.materials:
            m.setdefault(x.name.split(".")[0], x)
    return m | {
        "board": pl.material("board", "#ffffff", 0.4, tex=f"{a}/a3000_board.png"),
        "solder": pl.material("solder", "#ffffff", 0.38, tex=f"{a}/a3000_solder.png"),
        "daughter": pl.material("daughter", "#ffffff", 0.4, tex=f"{a}/a3000_daughter.png"),
        "bits": pl.material("bits", "#ffffff", 0.45, tex=f"{a}/a3000_inside.png"),
        "chinon": pl.material("chinon", "#a49d89", 0.42, 0.45),
        "cast": pl.material("cast", "#b9bbbc", 0.42, 0.6),
        "fish": pl.material("fish", "#74471f", 0.6),
        "sheet": pl.material("sheet", "#a8abac", 0.45),
        "pit": pl.material("pit", "#17171a", 0.7),
    }


PORT = (
    "oval",
    "dshell",
    "dface",
    "pin",
    "jack",
    "standoff",
    "jackbore",
    "neck",
    "nut",
    "bat",
    "rca",
    "rcacore",
    "rcahole",
)
SUPPLY = (
    "inlet",
    "inletback",
    "blade",
    "ear",
    "fanframe",
    "fanhub",
    "fanlabel",
    "fanblade",
    "guard",
    "strut",
    "eye",
    "gap",
)


def sort_system(obs):
    """The closed chassis split into what stays with the pan, the ports of the main board and the back of the supply."""
    base, ports, psu = [], [], []
    for o in obs:
        n, (x, y, z) = stem(o), middle(o)
        if n in ("wall", "panfront"):  # stand-ins, never seen on the closed machine; a3000_metal.pan has the real ones
            geo.bpy.data.objects.remove(o)
        elif x > 160 and 215 < y < 312 and z < 36 and n != "rail":
            ports.append(o)
        elif n in SUPPLY:
            psu.append(o)
        elif n in ("screw", "d_cross") and (
            abs(x - rear.X(rear.IEC[0])) < 1
            and abs(z - rear.IEC[1]) < 20
            or abs(abs(x - rear.X(rear.FAN[0])) - 35.8) < 1
            and abs(abs(z - rear.FAN[1]) - 35.8) < 1
        ):
            psu.append(o)
        elif (
            y > 376
            and z < 47
            and n not in ("rearpanel", "trimmer", "dash", "pan", "slotfloor", "slotwall", "blank", "foot")
            and not n.startswith("d_")
            and not n.startswith("p_")
        ):
            ports.append(o)
        else:
            base.append(o)
    return base, ports, psu


def rear_plates(base, m):
    """Holes for the ports in the rear panel, and the two plates of the supply sawn out of it."""
    panel = next(o for o in base if stem(o) == "rearpanel")
    cuts = []
    for v, z, w in (
        (51.6, 14.4, 47.04),
        (112.7, 14.5, 44.3),
        (179.6, 14.6, 47.04),
        (178.4, 39.3, 47.04),
        (238.4, 14.8, 44.3),
        (282.2, 15.0, 25.0),
    ):
        cuts.append(rear.stadium(w + 9.5, 14.7, rear.X(v), z, unit.REAR - 5, rear.F + 5, None))
    for c in cuts:
        geo.cut(panel, [c], m["galv"])
    out = []
    for x, z, w, h in ((rear.X(rear.FAN[0]), rear.FAN[1], 82.0, 83.0), (rear.X(rear.IEC[0]), rear.IEC[1], 21.4, 47.0)):
        box = geo.box("c", (w, 12, h), (x, unit.REAR + 0.5, z - h / 2), None, 0)
        _, plate = geo.part(panel, box, m["galv"])
        plate.name = "supplyplate"
        out.append(plate)
    return out


def kit(uv, rects):
    return bits.Kit(uv, rects)


def side_threads(k, s):
    for y in (57.0, 365.0):
        prof = []
        for i in range(5):
            prof += [(1.45, i * 1.3), (1.95, i * 1.3 + 0.65)]
        k.at(s * (unit.BW / 2 - 7.4), y, 18.5, 0 if s > 0 else 180).tube([*prof, (1.5, 7.4)], "solder", "x", 8)


def open_kit(a, arts):
    c = op.closed(a3000.build(a, arts), "system")
    for o in [o for o in c["system"] if o.name.startswith("eject")]:  # the drives bring their own fronts
        c["system"].remove(o)
        geo.bpy.data.objects.remove(o)
    for obs in c.values():
        for o in obs:
            geo.move(o, (0, -AT[1], 0))
    m, uv, rects = materials(a, [o for obs in c.values() for o in obs]), arts["in_uv"], arts["in"]
    base, ports, back = sort_system(c["system"])
    back += rear_plates(base, m)
    k = {
        n: kit(uv, rects)
        for n in (
            "base",
            "shelf",
            "supply",
            "disk",
            "floppies",
            "left",
            "right",
            "power",
            "drives",
            "guides",
            "scsi",
            "floppy",
        )
    }
    a3000_metal.paint_inside(c["panel_cover"], m["sheet"])
    a3000_metal.rear_inside(base, m["sheet"])
    board, chips = a3000_board.mainboard(m, uv, rects)
    side_threads(k["left"], -1)
    side_threads(k["right"], 1)
    a3000_metal.plug_power(k["power"])
    a3000_metal.plug_drives(k["drives"])
    a3000_metal.guides(k["guides"])
    a3000_metal.plug_ribbon(k["scsi"], lay.SCSI)
    a3000_metal.plug_ribbon(k["floppy"], lay.FLOPPY)
    parts = {
        "base": base + a3000_metal.pan(m, k["base"]),
        "screws_left": c["panel_screws_l"], "screws_right": c["panel_screws_r"], "panel_cover": c["panel_cover"],
        "hard_disk": a3000_metal.hard_disk(m, k["disk"]), "cable_scsi": [],
        "floppy_drives": a3000_metal.floppies(m, k["floppies"]), "cable_floppy": [],
        "psu": a3000_metal.supply(m, k["supply"], back), "cable_power": [], "cable_drives": [],
        "card_guides": [], "slot_board": a3000_board.slotboard(m, uv, rects), "shelf": a3000_metal.shelf(m, k["shelf"]),
        "screws_board": [a3000_board.screws(uv, rects, m["bits"])], "mainboard": [*board, *ports], **chips,
    }  # fmt: skip
    for q, n in (("base", "base"), ("screws_left", "left"), ("screws_right", "right"), ("card_guides", "guides"), ("cable_drives", "drives"), ("hard_disk", "disk"), ("cable_scsi", "scsi"),
                    ("floppy_drives", "floppies"), ("cable_floppy", "floppy"), ("psu", "supply"), ("cable_power", "power"), ("shelf", "shelf")):  # fmt: skip
        parts[q].append(k[n].make("bits_" + n, m["bits"]))
    for obs in parts.values():
        for o in obs:  # a part's node takes its id: no object may hold that name already
            if not o.name.startswith(("bits", "caps")):
                o.name = "x_" + o.name
        swatch(obs, arts["swatch"], m["plate"])
    return {
        "parts": [part(i, obs) for i, obs in parts.items()],
        "steps": STEPS,
        "replaces": ["system"],
        "cables": cables(),
        "at": AT,
    }


STEPS = ["Take out the four side screws", "Slide the cover forward and lift it away", "Lift out the hard disk", "Take out the two disk drives",
         "Unplug the power supply and lift it out", "Pull out the slot board and the card guides", "Lift out the drive shelf", "Unscrew the main board and lift it out", "Lift the socketed chips"]  # fmt: skip

NAMES = {
    "base": ("Bottom pan and rear panel", "The brown sheet keeps the solder joints of the main board off the steel."),
    "screws_left": ("Cover screws, left", "They hold the cover on the left side."), "screws_right": ("Cover screws, right", "They hold the cover on the right side."),
    "panel_cover": ("Cover", "One sheet of steel with the plastic front. The power button works the switch at the back through a long rod."),
    "cable_drives": ("Power plugs of the drives", "They feed the hard disk and the floppy drives."), "card_guides": ("Card guides", "Hold the front edge of the expansion cards."),
    "hard_disk": ("Hard disk", "A 3.5 inch Quantum ProDrive on the SCSI bus."), "cable_scsi": ("SCSI cable plug", "50 wires."),
    "floppy_drives": ("Two 3.5 inch disk drives", "Each disk holds 880 KB."), "cable_floppy": ("Disk drive cable plug", "34 wires."),
    "psu": ("Power supply", "Gives 135 watts. The black cap at its front is the switch."), "cable_power": ("Main power plug", "Brings the voltages of the power supply to the main board."),
    "slot_board": ("Slot board", "Turns the expansion cards on their side, so four of them fit in a low case."),
    "shelf": ("Drive shelf", "Carries the drives and the power supply above the main board."),
    "screws_board": ("Main board screws", "They hold the main board to the bottom of the case."), "mainboard": ("Main board", "Revision 9.03. Its designers signed it B2."),
    "ic_cpu": ("68030 processor and maths chip", "Both are soldered to the board; the maths chip handles decimal numbers."),
    "ic_agnus": ("Fat Agnus", "Shares out the graphics memory and holds the blitter, which moves picture blocks without the processor."),
    "ic_denise": ("Denise", "Makes the picture, sprites and colours."), "ic_paula": ("Paula", "Plays four channels of sampled sound and reads the disks."),
    "ic_amber": ("Amber", "Doubles the lines of the picture, so that an ordinary VGA monitor shows it without flicker."),
    "ic_cia": ("Two 8520 interface chips", "Timers and the ports for keyboard, printer and drive control."),
    "ic_rom": ("Kickstart ROM", "Two chips hold the core of the operating system."), "ic_dmac": ("Hard disk chips", "The SCSI controller and the chip that moves its data straight to memory."),
    "ic_gary": ("Gary, Buster and Ramsey", "Address logic, control of the expansion slots, and control of the fast memory."), "ram": ("Graphics memory", "Sixteen chips that the picture and sound chips can reach."),
}  # fmt: skip
AO = {
    "base": (1024, 1024), "panel_cover": (1024, 1024), "shelf": (1024, 1024), "mainboard": (1024, 1024), "psu": (512, 512), "hard_disk": (512, 512), "floppy_drives": (512, 512), "slot_board": (512, 512),
}  # fmt: skip
CHIPS = ("ic_cpu", "ic_agnus", "ic_denise", "ic_paula", "ic_amber", "ic_cia", "ic_rom", "ic_dmac", "ic_gary", "ram")
MATES = {"mainboard": CHIPS}
PARENT = {"cable_drives": "psu", "cable_power": "psu", "screws_board": "mainboard", **dict.fromkeys(CHIPS, "mainboard")}
TIP, LAY = ((0, 197, 60), (1, 0, 0)), ((lay.DX, 214, 64), (0, 1, 0))
AWAY = (-319, -553, 0)  # hard disk, with the plug of its cable
MOVES = {
    "screws_left": [op.move(1, (-45, 0, 0), (0, 0.7)), op.move(1, (0, 0, -12.4), (0.6, 1))],
    "screws_right": [op.move(1, (30, 0, 0), (0, 0.7)), op.move(1, (0, 0, -12.4), (0.6, 1))],
    # the cover ends on its rear edge behind the machine, its inside to the viewer
    "panel_cover": [op.move(2, (0, -430, 0), (0, 0.35)), op.move(2, (0, 0, 400), (0.3, 0.6)), op.move(2, (0, 725, 0), (0.55, 0.9)), op.hinge(2, *TIP, -90, (0.55, 0.9)), op.move(2, (0, 0, -263), (0.85, 1))],
    # both slide off their power plugs, which stay with the supply: the hard disk to the rear, the others to the front
    "hard_disk": [op.move(3, (0, 7, 0), (0, 0.12)), op.move(3, (0, 0, 130), (0.12, 0.38)), op.move(3, AWAY, (0.65, 0.92)), op.move(3, (0, 0, -181), (0.86, 1))],
    # out from under the shelf, up through its opening, then after the disk
    "cable_scsi": [op.move(3, (0, 0, 9), (0.34, 0.4)), op.move(3, (-3, -95, 0), (0.39, 0.53)), op.move(3, (0, 0, 145), (0.52, 0.68)), op.move(3, (-316, -606, 0), (0.67, 0.92)), op.move(3, (0, 0, -170), (0.86, 1))],
    "floppy_drives": [op.move(4, (0, -13, 0), (0, 0.12)), op.move(4, (0, 0, 130), (0.12, 0.38)), op.move(4, (-373, -173, 0), (0.64, 0.9)), op.move(4, (0, 0, -177), (0.84, 1))],
    "cable_floppy": [op.move(4, (0, 0, 9), (0.34, 0.4)), op.move(4, (0, -88, 0), (0.39, 0.53)), op.move(4, (0, 0, 165), (0.52, 0.66)), op.move(4, (-345, -212, 0), (0.64, 0.9)), op.move(4, (0, 0, -190), (0.84, 1))],
    "cable_power": [op.move(5, (0, 0, 60), (0, 0.22)), op.move(5, (138, -62, -50), (0.6, 1))],
    "cable_drives": [op.move(5, (0, 0, 20), (0, 0.2)), op.move(5, (0, -70, 0), (0.45, 0.68)), op.move(5, (100, 0, -47.5), (0.66, 1))],
    "psu": [op.move(5, (0, -14, 0), (0.22, 0.34)), op.move(5, (0, 0, 130), (0.34, 0.56)), op.move(5, (150, -386, 0), (0.54, 0.86)), op.move(5, (0, 0, -158), (0.82, 1))],
    # it lies down on the desk with its connectors up
    "slot_board": [op.move(6, (0, 0, 122), (0, 0.4)), op.move(6, (-264, 0, 0), (0.38, 0.8)), op.hinge(6, *LAY, 90, (0.55, 0.85)), op.move(6, (0, 0, -181), (0.8, 1))],
    "card_guides": [op.move(6, (0, 5, 0), (0.3, 0.4)), op.move(6, (0, 0, 100), (0.4, 0.6)), op.move(6, (-196, 0, 0), (0.6, 0.85)), op.move(6, (0, 0, -129), (0.8, 1))],
    "shelf": [op.move(7, (0, 0, 135), (0, 0.4)), op.move(7, (262, 0, 0), (0.38, 0.8)), op.move(7, (0, 0, -150.4), (0.78, 1))],
    # its ports stand in the rear panel: first forward, then up
    "screws_board": [op.move(8, (0, 0, 46), (0, 0.24))],
    "mainboard": [op.move(8, (0, -27, 0), (0.24, 0.38)), op.move(8, (0, 0, 130), (0.38, 0.6)), op.move(8, (0, -373, 0), (0.56, 0.84)), op.move(8, (0, 0, -131.5), (0.84, 1))],
    **{i: [op.move(9, (0, 0, 34), (j * 0.06, 0.46 + j * 0.06))] for j, i in enumerate(("ic_agnus", "ic_denise", "ic_paula", "ic_amber", "ic_cia", "ic_rom", "ic_dmac", "ic_gary", "ram"))},
}  # fmt: skip


def part(i, obs):
    name, note = NAMES[i]
    return op.Part(i, name, obs, MOVES.get(i, []), PARENT.get(i), AO.get(i), MATES.get(i, ()), (), note)


BLUE, YELLOW, ORANGE = "#2f7fc0", "#d9b92e", "#d9772c"
MAIN = [
    BLUE,
    BLUE,
    BLUE,
    "#2c8a63",
    "#2c8a63",
    YELLOW,
    YELLOW,
    YELLOW,
    ORANGE,
    "#c8432e",
    "#dedcd2",
    "#8a4e34",
    "#6d4a86",
    BLUE,
    YELLOW,
]


def cables():
    """Loose leads: one bundle from the supply to each plug, a 50-way and a 34-way ribbon."""
    x, y, _ = lay.SCSI
    fx, fy, _ = lay.FLOPPY
    hx, hy, hz = (a3000_metal.HDD[0] + a3000_metal.HDD[1]) / 2, a3000_metal.HDD[2], a3000_metal.HDD[4]
    gy = a3000_metal.PSU[2] - 5.6
    f0, f1 = a3000_metal.FD
    fz = a3000_metal.FZ[0]
    four = [ORANGE, BLUE, BLUE, YELLOW]
    grey = "#a3a5aa"

    def grommet(dx, dz, out):
        return op.end("psu", (104.4 + dx, gy, 99 + dz), out, (0.75, 0, 0.3))

    out = [
        {"wires": MAIN, "r": 0.95, "a": op.end("cable_power", (lay.POWER[0], lay.POWER[1], ZB + 22), (0.35, -0.55, 0.75), (0.2, 1.25, 0)), "b": grommet(0, 0, (0, -1, -0.1))},
        {"wires": four, "r": 0.85, "a": op.end("cable_drives", (hx + 38.4, hy - 14.8, hz + 11.3), (0.1, -1, 0.25), (3.6, 0, 0)), "b": grommet(-4, -2, (-0.3, -1, 0))},
        {"wires": four, "r": 0.85, "a": op.end("cable_drives", (f0 - 36, 171.0, fz + 6), (0.3, 1, 0.5), (2.6, 0, 0)), "b": grommet(-3, 3, (-0.6, -1, 0.1))},
        {"wires": four, "r": 0.85, "a": op.end("cable_drives", (f1 - 36, 171.0, fz + 6), (0, 1, 0.5), (2.6, 0, 0)), "b": grommet(3, 2, (0, -1, -0.2))},
        {"wires": ["#b0453c"] + [grey] * 49, "r": 0.5, "flat": True, "reach": [24, 122], "a": op.end("hard_disk", (hx - 11, hy - 15.4, hz + 11.2), (0, -1, -0.2), (1.27, 0, 0)),
         "b": op.end("cable_scsi", (x, y - 3, ZB + 12.4), (0, -1, 0.12), (1.27, 0, 0))},
        {"wires": ["#b0453c"] + [grey] * 33, "r": 0.5, "flat": True, "reach": [26, 104], "a": op.end("floppy_drives", (f0 + 20, 170.8, fz + 5.8), (0, 1, -0.1), (1.27, 0, 0)),
         "b": op.end("cable_floppy", (fx, fy - 3, ZB + 11.6), (0, -1, 0.06), (1.27, 0, 0))},
        {"wires": ["#b0453c"] + [grey] * 33, "r": 0.5, "flat": True, "reach": [34, 34], "a": op.end("floppy_drives", (f0 + 20, 170.8, fz + 6.6), (0.5, 1, 0.5), (1.27, 0, 0)),
         "b": op.end("floppy_drives", (f1 + 20, 170.8, fz + 6.6), (-0.5, 1, 0.5), (1.27, 0, 0))},
    ]  # fmt: skip
    return out


__all__ = ["open_art", "open_kit"]
