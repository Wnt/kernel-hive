"""IBM PS/ValuePoint 466DX2/D taken apart: which piece belongs to which part, the steps and the motions.

The closed model gives the case, the drive fronts and all that shows at the rear; valuepoint_inparts.py and valuepoint_incase.py add the rest, set up
like the 433DX/D and the 6482 whose open cases the photos show, with this machine's own drives. Additions of the owners are left out.
Order of the steps, sources and estimates: valuepoint.sources.md, "Inside".
"""

import math

import commodore as cbm
import geo
import openable as op
import pipeline as pl

from machines import valuepoint as unit
from machines import valuepoint_case as case
from machines import valuepoint_incase as inc
from machines import valuepoint_inparts as inn
from machines import valuepoint_layout as lay
from machines import valuepoint_rear as rear

try:
    import bpy
except ImportError:  # the artwork is drawn without Blender
    bpy = None

STEPS = ["Unlock the cover and slide it off to the front", "Unplug the power leads and the flat cables", "Slide out the 5.25-inch drive and lift out its tray", "Undo the screw and lift out the tray with the small drives",
         "Pull the riser card and the lamp plugs", "Unscrew the power supply and lift it out", "Lift out the system board", "Unplug the chips and modules, and free the drives"]  # fmt: skip


def open_art(a):
    from machines import valuepoint_inart

    return valuepoint_inart.artwork(a)


def low(ob):
    return min(v.co.z for v in ob.data.vertices)


def rear_parts(m, arts):
    """The closed rear, sorted: what stays, the screws of the supply, the supply's face, the board's connectors."""
    panel = [o for o in rear.panel(m) if not o.name.startswith("fill_")]
    screws = [
        o for o in panel if o.name.startswith(("collar", "hexhead")) or (o.name.startswith("slit") and low(o) < 100)
    ]
    con = rear.connectors(m, arts)  # the shield, the printed strip in two pieces, then the sockets
    face = [o for o in rear.supply(m, arts) if not o.name.startswith("fill_")]
    fixed = [*(o for o in panel if o not in screws), *rear.slots(m), *rear.label(m, arts), *con[1:3]]
    return fixed, screws, face, [con[0], *con[3:]]


def open_kit(a, arts):
    m = unit.materials(a)
    m["spring"] = pl.material("spring", "#b4b5b3", 0.24, 0.85)
    m["bits"] = pl.material("bits", "#ffffff", 0.5, tex=f"{a}/vp_inside.png")

    def real(obs):
        return [o for o in obs if not o.name.startswith("fill_")]

    fixed, screws, face, sockets = rear_parts(m, arts)
    P, mv = op.Part, op.move  # noqa: N806

    def up(s, z, span=(0, 1)):
        return mv(s, (0, 0, z), span)

    aside = 235  # what stands to the right of the case
    # The rear end up first, then back along the slope: so the drives leave the front frame and pass the riser.
    # The player adds up the moves before it turns, so they are given in the tray's own, tilted frame.
    tilt, back, rise = 24.0, 49.0, 160.0
    pivot = (0, 38 + unit.UNIT[1], 135)
    c, s = rise * math.cos(math.radians(tilt)), rise * math.sin(math.radians(tilt))
    lifted = [
        op.hinge(4, pivot, (1, 0, 0), tilt, (0.12, 0.26)),
        mv(4, (0, back, 0), (0.27, 0.4)),
        mv(4, (0, s, c), (0.4, 0.62)),
        op.hinge(4, pivot, (1, 0, 0), -tilt, (0.6, 0.72)),
        mv(4, (160, -430.5 - back - s, 0), (0.66, 0.92)),
        up(4, -60 - c, (0.88, 1)),
    ]
    parts = [
        P("chassis", "Chassis", [*inc.chassis(m, arts), *fixed], ao=(1024, 1024), note="Zinc-plated steel. The five card slots at the rear are empty and covered."),
        P("panel_cover", "Cover", real(case.cover(m)), [mv(1, (0, -445, 0), (0, 0.45)), mv(1, (-480, 0, 0), (0.42, 0.75)), mv(1, (0, 445, 0), (0.72, 1))], ao=(1024, 1024),
          note="The lock in the front holds it. IBM's parts list counts cover and front as one."),
        P("panel_bezel", "Front", real(case.bezel(m, arts)) + case.blank(m), [mv(8, (0, -75, 0))], "panel_cover", ao=(512, 512), note="The plastic front, with openings for the diskette drives and one blank plate."),
        P("cable_diskette", "Diskette drive cable", inc.cable_diskette(m, arts), [up(2, 156, (0, 0.45)), mv(2, (430, -240, 0), (0.45, 0.9)), up(2, -118, (0.88, 1))], note="One flat cable of 34 wires serves both diskette drives."),
        P("cable_disk", "Hard disk cable", inc.cable_disk(m, arts), [up(2, 156, (0.1, 0.5)), mv(2, (310, -240, 0), (0.52, 0.88)), up(2, -118, (0.86, 1))], note="40 wires, straight to the AT bus."),
        P("plugs_board", "System board power plugs", inc.plugs_board(m, arts), [up(2, 66, (0.4, 0.9))], "psu", note="They bring the low voltages from the power supply to the system board."),
        P("plugs_drives", "Drive power plugs", inc.plugs_drives(m, arts), [mv(2, (0, 22, 0), (0.3, 0.45)), up(2, 46, (0.55, 0.85)), mv(2, (40, 52, 0), (0.75, 1))], "psu", note="They bring power from the supply to the disk drives."),
        P("drive_525", "5.25-inch diskette drive", inn.drive525(m, arts, case.drive525(m)), [mv(3, (0, -260, 0), (0, 0.2)), mv(3, (200, 0, 0), (0.2, 0.36)), up(3, 90, (0.34, 0.44)), mv(3, (0, 350, 0), (0.43, 0.56)), up(3, -184.5, (0.55, 0.66))], ao=(512, 512), note="1.2 MB, an option."),
        P("tray_525", "Tray for two large drives", inn.tray525(m), [mv(3, (0, 32, 0), (0.36, 0.45)), up(3, 170, (0.45, 0.64)), mv(3, (aside, 0, 0), (0.66, 0.8)), mv(3, (0, -362, 0), (0.74, 0.9)), up(3, -170, (0.88, 1))], ao=(512, 512), note="Room for two 5.25-inch drives, one above the other. Here one is fitted."),
        P("tray_35", "Drive tray and riser support", inn.tray35(m, arts), lifted, ao=(512, 512), note="Its long rail stiffens the case and holds the riser card upright."),
        P("screw_tray", "Tray screw", inn.tray_screw(m), [up(4, 34, (0, 0.12))], "tray_35", note="One screw at the rear holds the tray with the small drives."),
        P("drive_35", "3.5-inch diskette drive", inn.drive35(m, arts, case.drive35(m)), [up(8, 60)], "tray_35", ao=(512, 512), note="1.44 MB, made by Alps Electric."),
        P("drive_disk", "Hard disk", inn.hard_disk(m, arts), [mv(8, (0, 165, 0), (0.1, 1))], "tray_35", ao=(256, 256), note="Hidden under the diskette drive."),
        P("riser", "Riser card", inn.riser(m, arts), [up(5, 215), op.hinge(8, (lay.RX, 253 + unit.UNIT[1], 0), (0, 0, 1), -90)], ao=(512, 512), note="Lets the adapter cards lie flat: four to the left, one to the right. Its front half brings out the fast local bus."),
        P("cable_lamps", "Lamp plugs", inc.lamp_plugs(m, arts), [up(5, 105, (0, 0.6)), mv(5, (24, -46, 0), (0.5, 1))], note="Power and hard disk lamps."),
        P("screws_psu", "Power supply screws", screws, [mv(6, (0, 46, 0), (0, 0.2))], note="They hold the power supply to the rear of the case."),
        P("psu", "Power supply", [*inn.supply(m, arts), *face], [up(6, 6, (0.14, 0.2)), mv(6, (0, -28, 0), (0.2, 0.34)), up(6, 164, (0.34, 0.6)), mv(6, (aside, 50, 0), (0.56, 0.84)), up(6, -170, (0.82, 1))], ao=(512, 512),
          note="About 200 watts, made by Delta Electronics. It holds the only fan."),
        P("power_switch", "Power switch", inn.power_switch(m, arts), [mv(6, (0, 60, 0), (0.02, 0.18))], "psu", note="Mains voltage runs to the front of the case and back."),
        P("mainboard", "System board", [*inn.board(m, arts), *sockets], [up(7, 2.5, (0, 0.06)), mv(7, (0, -24, 0), (0.06, 0.2)), up(7, 170, (0.2, 0.5)), mv(7, (0, -420, 0), (0.47, 0.88)), up(7, -170, (0.85, 1))], ao=(1024, 1024),
          note="Graphics by S3 are built in, with sockets for more video memory."),
        P("ic_cpu", "Intel 486DX2-66 processor", inn.processor(m, arts), [up(8, 42)], "mainboard", note="Works at 66 MHz inside and 33 MHz outside."),
        P("cache", "Cache module", inn.cache(m, arts), [up(8, 52)], "mainboard", note="128 or 256 KB of fast memory, standard on this model."),
        P("ram_1", "Memory module 1", inn.memory(m, arts, 0), [mv(8, (13, 0, 17), (0, 0.4)), up(8, 40, (0.4, 1))], "mainboard", note="The four 72-pin sockets take 64 MB in all."),
        P("ram_2", "Memory module 2", inn.memory(m, arts, 1), [mv(8, (13, 0, 17), (0.1, 0.5)), up(8, 22, (0.5, 1))], "mainboard", note="The second of two modules. Two of the four sockets are still free."),
        P("battery", "Clock battery", inn.cell(m, arts), [up(8, 30)], "mainboard", note="A CR2032 cell."),
    ]  # fmt: skip
    plain = arts["swatch"]
    for p in parts:
        cbm.swatch(p.objs, plain, m["plate"])
        for o in p.objs:
            geo.move(o, unit.UNIT)
    kept = {o for p in parts for o in p.objs}
    for o in list(bpy.data.objects):
        if o not in kept:
            bpy.data.objects.remove(o)
    return {
        "parts": parts,
        "steps": STEPS,
        "replaces": ["system"],
        "cables": inc.leads(lambda q: unit.desk(q, unit.UNIT)),
        "at": (0, 0, 0),
    }
