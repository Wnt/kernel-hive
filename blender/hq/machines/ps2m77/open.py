"""IBM PS/2 Model 77 486DX2 taken apart: the closed model gives the case, the drive fronts and all that shows at the
rear; this file sorts it into real parts, adds the insides and says how they move. The set-up is that of the machines
the closed model follows: planar 39G6086, riser, XGA-2 adapter in slot 1, 2.88 MB diskette drive, one SCSI disk.
Sources, sizes and estimates: sources.md, "Inside".
"""

import commodore as cbm
import openable as op
import pipeline as pl

try:
    import bpy
except ImportError:  # the artwork stage runs without Blender
    bpy = None

from machines.ps2m77 import boards as pcb
from machines.ps2m77 import frame
from machines.ps2m77 import inart as ps2m77_inart

STEPS = ["Loosen the two screws and lift the cover off", "Snap off the rear cover", "Unplug the cables", "Pull out the display adapter and the card guide", "Slide the drives and the control panel out",
         "Lift out the riser card", "Take out the power supply", "Lift out the system board", "Unplug the processor, memory, ROM and battery"]  # fmt: skip


def open_art(a):
    return ps2m77_inart.artwork(a)


def during(a, b, fn, *args):
    return fn(*args, span=(a, b))


def path(step, *moves):
    """Moves one after another within one step: (share of the step, (x, y, z))."""
    out, t, total = [], 0.0, sum(s for s, _ in moves)
    for s, by in moves:
        out.append(op.move(step, by, (round(t / total, 3), round((t + s) / total, 3))))
        t += s
    return out


FAN = ("guard", "duct", "fanplate", "hub", "blade", "inlet", "vswitch", "vslider", "d_volt")
PORTS = ("portplate", "portlip")
DRIVE = ("fdfront", "ejwell", "eject", "d_mb288", "ejlip", "fdlamp", "fdflap")
PANEL = ("strip", "cpanel", "lampsill", "lamp", "d_i_disk", "d_i_power", "button")


def middle(ob):
    v = [q.co for q in ob.data.vertices]
    return [(min(p[i] for p in v) + max(p[i] for p in v)) / 2 for i in range(3)]


def sort(body):
    """The closed machine's one near group, taken apart into the parts it really is."""
    out = {n: [] for n in ("chassis", "psu", "board", "fd", "hd", "blank", "panel", "card", "rim", "thumb", "rest")}
    brackets = 0
    for o in body:
        n = o.name.split(".")[0]
        x, y, z = middle(o)
        y -= pcb.DY
        if n == "thumb":
            out["thumb"].append(o)
        elif (
            n in FAN
            or (n == "blades" or n == "blade")
            or (
                y > 370
                and x > 95
                and z < 60
                and n not in ("ledge", "upturn", "rim", "tray", "skirt", "foot", "panside")
            )
        ):
            out["psu"].append(o)
        elif n == "rim":
            out["rim"].append(o)
        elif n in DRIVE:
            out["fd"].append(o)
        elif n == "rblank":
            out["hd"].append(o)
        elif n in PANEL or (n == "grille" and x > 90):
            out["panel"].append(o)
        elif n in ("blank", "grille"):
            out["blank"].append(o)
        elif n == "bracket":
            out["card" if not brackets else "chassis"].append(o)
            brackets += 1
        elif n in PORTS or (
            y > 380 and 20 < z < 40 and -205 < x < 78 and n not in ("ledge", "tray", "skirt", "rearframe")
        ):
            out["board"].append(o)
        elif (
            y > 368
            and 50 < z < 67
            and abs(x - pcb.rear.X(pcb.rear.VIDEO_U)) < 20
            and n not in ("slotbar", "slotpost", "fold", "rearframe")
        ):
            out["card"].append(o)
        else:
            out["chassis"].append(o)
    print("[hq] sorted", {k: sorted({o.name.split(".")[0] for o in v}) for k, v in out.items()})
    return out


def open_kit(a, arts):
    from machines.ps2m77 import model as closed_machine

    c = op.closed(closed_machine.build(a, arts), "system")
    m = {q.name: q for q in bpy.data.materials}  # the closed machine's own, so that nothing is there twice
    m["inside"] = pl.material("inside", "#ffffff", 0.55, tex=f"{a}/ps2_inside.png")
    s, parts, mv = sort(c["system"]), [], op.move
    frame.notch(m, s["chassis"])

    def add(pid, name, objs, motions, note="", **kw):
        cbm.swatch(objs, arts["swatch"], m["plate"])
        parts.append(op.Part(pid, name, objs, motions, note=note, **kw))

    def made(kit, name):
        return [kit.make("bits_" + name, m["inside"])]

    off = path(1, (0.1, (0, -4, 0)), (0.2, (0, -44, 0)), (0.4, (0, 0, 330)), (0.4, (0, 330, 40)))
    add(
        "chassis",
        "Chassis",
        s["chassis"] + s["rest"] + frame.chassis(m, arts),
        [],
        "Zinc-coated steel pan with the drive cage and the rear wall.",
        ao=(1024, 1024),
    )
    add(
        "panel_cover",
        "Cover",
        c["panel_cover"],
        off,
        "Sheet steel. It comes off together with the front.",
        ao=(512, 512),
    )
    add("panel_front", "Front", c["panel_front"], off, "Plastic front with the key lock.", ao=(512, 512))
    add(
        "screws_cover",
        "Cover screws",
        s["thumb"] + frame.shanks(m),
        [during(0, 0.1, mv, 1, (0, 4, 0))],
        "Turned by hand. They stay in the frame.",
    )
    add(
        "panel_rear",
        "Rear cover",
        c["panel_rear"],
        path(2, (0.4, (0, 60, 0)), (0.6, (0, 130, 90))),
        "Held by snaps only.",
        ao=(512, 512),
    )
    scsi, fd = frame.ribbons(m, arts)
    add(
        "cable_scsi",
        "SCSI cable",
        scsi,
        # first of the cables: up over the power leads, then past the drives and the supply
        path(
            3,
            (0.07, (0, 0, 30)),
            (0.1, (50, -110, 50)),
            (0.09, (110, -10, 0)),
            (0.05, (50, -30, -20)),
            (0.09, (90, -100, -20)),
            (0.6, (0, 0, 0)),
        ),
        "50 wires from the system board to the hard disk.",
    )
    add(
        "cable_diskette",
        "Diskette cable",
        fd,
        # out from under the drive's power lead: sideways and forward, then over
        path(
            3,
            (0.4, (0, 0, 0)),
            (0.02, (0, 0, 10)),
            (0.03, (30, 0, 20)),
            (0.05, (0, -60, 30)),
            (0.09, (180, -10, 0)),
            (0.12, (60, -330, -40)),
            (0.04, (60, 0, 0)),
            (0.25, (0, 0, 0)),
        ),
        "Data only: the drive's power comes on its own lead.",
    )
    add(
        "cable_panel",
        "Control panel lead",
        frame.panel_lead(m, arts),
        path(
            3,
            (0.65, (0, 0, 0)),
            (0.015, (-10, 0, 10)),
            (0.025, (-30, 0, 10)),
            (0.04, (10, 0, 70)),
            (0.035, (30, 0, 40)),
            (0.06, (110, -10, 10)),
            (0.05, (20, -90, -10)),
            (0.125, (300, 0, -120)),
        ),
        "For the power button, the lamps and the loudspeaker.",
    )
    add(
        "card_guide",
        "Card guide",
        frame.guide(m, arts),
        path(4, (0.3, (0, 0, 0)), (0.05, (0, 8, 0)), (0.3, (0, 0, 190)), (0.35, (-60, -300, -170))),
        "Holds the front ends of long adapter cards.",
    )
    add("card_xga", "XGA-2 display adapter", s["card"] + made(pcb.adapter(arts), "xga"), path(4, (0.08, (-9, 0, 0)), (0.07, (0, -14, 0)), (0.45, (-250, 0, 0)), (0.4, (-60, -255, 0))),
        "Micro Channel card, FRU 87F4774. The blue plastic makes it long enough for the card guide.")  # fmt: skip
    add(
        "retainer",
        "Drive retainer",
        frame.retainer(m, arts),
        [during(0, 0.35, mv, 5, (0, 0, 120))],
        "Locks the drives. The blue part is the handle.",
    )
    add(
        "drive_diskette",
        "Diskette drive",
        s["fd"] + frame.diskette(m, arts),
        [during(0.5, 1, mv, 5, (0, -330, 0))],
        "2.88 MB on a 3.5-inch diskette.",
        ao=(512, 512),
    )
    add(
        "drive_disk",
        "Hard disk",
        s["hd"] + frame.hard_disk(m, arts),
        path(5, (0.5, (0, 0, 0)), (0.38, (0, -330, 0)), (0.12, (30, 0, 0))),
        "SCSI, 200 MB.",
        ao=(512, 512),
    )
    add(
        "panel_blank",
        "Blank cover and grille",
        s["blank"] + frame.blank_spring(m),
        path(5, (0.1, (0, 0, 0)), (0.28, (0, -120, 0)), (0.1, (0, 0, -9)), (0.52, (0, 0, 0))),
        "The bay behind it can take a CD-ROM drive.",
    )
    add(
        "control_panel",
        "Control panel",
        s["panel"] + frame.control_back(m, arts),
        path(5, (0.1, (0, 0, 0)), (0.28, (0, -150, 0)), (0.1, (0, 0, -9)), (0.4, (0, 0, 0)), (0.12, (30, 0, 0))),
        "Power button, two lamps and the loudspeaker.",
    )
    add(
        "riser",
        "Riser card",
        pcb.riser(m, arts),
        path(6, (0.44, (0, -5, 180)), (0.31, (-205, -250, 0)), (0.25, (0, 0, -170))),
        "Five Micro Channel slots on one upright board, FRU 87F4836.",
        ao=(512, 512),
    )
    add(
        "battery",
        "Battery",
        made(pcb.battery(arts), "battery"),
        [mv(9, (-34, 0, 0))],
        "A CR2032 cell keeps the clock and the settings.",
        parent="riser",
    )
    add(
        "screws_psu",
        "Power supply screws",
        frame.supply_screws(m),
        [during(0, 0.25, mv, 7, (0, 40, 0))],
        "Four screws at the rear.",
    )
    add(
        "psu",
        "Power supply",
        s["psu"] + frame.supply(m, arts),
        path(7, (0.25, (0, 0, 0)), (0.1, (0, -17.2, 0)), (0.3, (0, 0, 190)), (0.2, (250, 0, 0)), (0.15, (0, 0, -150))),
        "197 watts, with the only fan in the machine.",
        ao=(1024, 512),
    )
    add(
        "cable_power",
        "Power leads",
        frame.power_leads(m, arts),
        path(3, (0.25, (0, 0, 0)), (0.11, (0, 0, 30)), (0.04, (0, 0, 10)), (0.6, (0, 0, 0))),  # after the SCSI cable
        "Two plugs for the system board, one for each drive.",
        parent="psu",
    )
    add("mainboard", "System board", s["board"] + made(pcb.planar(arts), "planar"), path(8, (0.03, (0, 0, 1)), (0.12, (0, -20, 0)), (0.32, (0, 0, 179)), (0.33, (-330, -1.5, 0)), (0.2, (0, 0, -140))),
        "IBM's planar 39G6086 for the 486DX2. All the connectors at the rear sit on it.", ao=(1024, 1024))  # fmt: skip
    add(
        "heatsink",
        "Heat sink",
        made(pcb.heatsink(arts), "heatsink"),
        [during(0, 0.6, mv, 9, (0, 0, 70))],
        "Sits on the processor. It has no fan of its own.",
        parent="mainboard",
    )
    add(
        "ic_cpu",
        "Intel 486DX2 processor",
        made(pcb.cpu(arts), "cpu"),
        [during(0.3, 0.9, mv, 9, (0, 0, 34))],
        "Runs at twice the speed of the board around it.",
        parent="mainboard",
    )
    for i, sock in enumerate(("J9", "J10")):
        add(
            f"ram_{i + 1}",
            f"Memory module {i + 1}",
            made(pcb.memory(arts, sock), f"ram{i}"),
            [mv(9, (0, 0, 42 + 12 * i))],
            "72 contacts. The board has four sockets for them.",
            parent="mainboard",
        )
    add(
        "ic_bios",
        "BIOS ROM",
        made(pcb.bios(arts), "bios"),
        [mv(9, (0, 0, 30))],
        "Part 39G3299, in a socket.",
        parent="mainboard",
    )
    return {"parts": parts, "steps": STEPS, "replaces": ["system"], "at": (0, 0, 0)}
